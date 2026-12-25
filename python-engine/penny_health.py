"""
[HEALTH-CHECK 2026-06-25] Real /health + cross-subsystem /regime for the
operator console.

Replaces the no-op `def health_check(): return {"status": "ok"}` with a
comprehensive diagnostic that the operator can pull via Telegram
(/health) or hit directly via HTTP (GET /health).

WHAT IT REPORTS:

  Penny subsystem:
    - last_scan_at: timestamp of the most recent scan_once() call
    - last_regime_at: timestamp of the most recent regime compute
    - last_hourly_report_at: timestamp of the most recent hourly msg
    - regime: PR1_CALM / PR2_ELEVATED / PR3_HOT / UNKNOWN
    - open_position_count: positions table WHERE source='PENNY'
    - is_stale: True if last_scan_at > 24h ago OR None

  Nifty subsystem:
    - last_swing_scan_at: from main.last_run (shared between swing+momentum)
    - last_momentum_scan_at: (separate timestamp we add)
    - market_regime: BULL / CAUTION / BEAR_RS_ONLY / UNKNOWN
    - open_position_count: positions WHERE source IN ('SYSTEM','MOMENTUM')
    - is_stale: True if last_swing_scan_at > 24h ago OR None

  Aggregate:
    - overall_status: OK / DEGRADED / DOWN
        OK = both subsystems recently computed + no halts
        DEGRADED = at least one subsystem stale or halted
        DOWN = python-engine can't read required state
    - bankroll_per_pool: dict {penny, nifty} from performance
    - halted: any subsystem halted
    - halt_reasons: union of halt reasons

FAIL-OPEN: any error reading state becomes a None / "unknown" value
in the report. We never raise from this module -- the operator must
ALWAYS get a response, even if degraded.

Telegram surface:
  /health  -> cmd_health(db_path) returns a multi-line compact report
  /regime  -> cmd_regime_all() returns penny + nifty regimes side by side
"""
import logging
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


# ---- staleness threshold ---------------------------------------------

STALE_THRESHOLD_HOURS = 24.0


# ---- data accessors --------------------------------------------------

def _penny_open_count(db_path: str, source: str = "PENNY") -> int:
    try:
        with sqlite3.connect(db_path) as con:
            cur = con.execute(
                "SELECT COUNT(*) FROM positions "
                "WHERE source=? AND status IN ('OPEN', 'CLOSED_T1')",
                (source,),
            )
            return int(cur.fetchone()[0])
    except Exception:
        return -1  # -1 = error


def _nifty_open_count(db_path: str) -> int:
    try:
        with sqlite3.connect(db_path) as con:
            cur = con.execute(
                "SELECT COUNT(*) FROM positions "
                "WHERE source IN ('SYSTEM', 'MOMENTUM') "
                "AND status IN ('OPEN', 'CLOSED_T1')"
            )
            return int(cur.fetchone()[0])
    except Exception:
        return -1


def _is_stale(ts: Optional[datetime], now: datetime) -> bool:
    """True if ts is None OR more than STALE_THRESHOLD_HOURS ago."""
    if ts is None:
        return True
    # Normalize naive -> UTC
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    age_hours = (now - ts).total_seconds() / 3600
    return age_hours > STALE_THRESHOLD_HOURS


def _age_str(ts: Optional[datetime], now: datetime) -> str:
    """Human-readable age: '5 min ago' / '3 hours ago' / '2 days ago' / 'never'."""
    if ts is None:
        return "never"
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    age_h = (now - ts).total_seconds() / 3600
    if age_h < 1 / 60:
        return "just now"
    if age_h < 1:
        return f"{int(age_h * 60)} min ago"
    if age_h < 24:
        return f"{age_h:.1f} hours ago"
    return f"{age_h / 24:.1f} days ago"


# ---- main health snapshot -------------------------------------------

async def build_health_snapshot(db_path: str, penny_source: str = "PENNY") -> Dict[str, Any]:
    """Build the full health snapshot. Pure data, no formatting.

    ASYNC: this function uses async DB and engine reads. The HTTP
    handler (`async def health_check`) calls it with `await`. The
    synchronous Telegram command handler (`cmd_health`) wraps it in
    `asyncio.run` only when called from a sync context (e.g. tests).

    Returns a dict with structure:
      {
        "overall_status": "OK" | "DEGRADED" | "DOWN",
        "penny": {
          "regime": str,
          "last_scan_at": str (ISO) | None,
          "last_scan_age": str,
          "last_scan_attempted_at": str (ISO) | None,
          "last_scan_attempted_age": str,
          "last_scan_outcome": "NEVER" | "IN_FLIGHT" | "COMPLETED" | "TIMED_OUT" | "FAILED" | "CANCELLED",
          "last_regime_at": str | None,
          "last_regime_age": str,
          "open_positions": int,
          "is_stale": bool,
        },
        "nifty": {
          "market_regime": str,
          "last_swing_scan_at": str | None,
          "last_swing_scan_age": str,
          "open_positions": int,
          "is_stale": bool,
        },
        "halted": bool,
        "halt_reasons": list[str],
        "bankroll": {"penny": float | None, "nifty": float | None},
      }
    """
    import asyncio
    now = datetime.now(timezone.utc)
    snap: Dict[str, Any] = {
        "penny": {
            "regime": "UNKNOWN",
            "last_scan_at": None,
            "last_scan_age": "never",
            "last_scan_attempted_at": None,
            "last_scan_attempted_age": "never",
            "last_scan_outcome": "NEVER",
            "last_regime_at": None,
            "last_regime_age": "never",
            "open_positions": 0,
            "is_stale": True,
        },
        "nifty": {
            "market_regime": "UNKNOWN",
            "last_swing_scan_at": None,
            "last_swing_scan_age": "never",
            "open_positions": 0,
            "is_stale": True,
        },
        "halted": False,
        "halt_reasons": [],
        "bankroll": {"penny": None, "nifty": None},
    }

    # Penny: lazy-import main to access the regime engine singleton.
    try:
        import main as _main
        pre = getattr(_main, "_penny_regime_engine", None)
        if pre is not None:
            snap["penny"]["regime"] = (
                pre.today_regime.value if pre.today_regime is not None else "UNKNOWN"
            )
            # as_of is a date string ('YYYY-MM-DD'); we don't have the
            # full timestamp. Mark stale as unknown (None) -- the
            # hourly report / scan loop will surface real timestamps
            # via the penny scanner module if we want to upgrade.
            as_of = getattr(pre, "as_of", None)
            snap["penny"]["last_regime_at"] = as_of
            snap["penny"]["last_regime_age"] = (
                "today" if as_of == now.date().isoformat() else f"set to {as_of}"
            )
        last_penny_scan = getattr(_main, "_last_penny_scan_at", None)
        last_penny_scan_attempt = getattr(_main, "_last_penny_scan_attempt_at", None)
        if last_penny_scan is not None:
            snap["penny"]["last_scan_at"] = (
                last_penny_scan.isoformat()
                if hasattr(last_penny_scan, "isoformat")
                else str(last_penny_scan)
            )
        snap["penny"]["last_scan_age"] = _age_str(last_penny_scan, now)
        snap["penny"]["is_stale"] = _is_stale(last_penny_scan, now)
        if last_penny_scan_attempt is not None:
            snap["penny"]["last_scan_attempted_at"] = (
                last_penny_scan_attempt.isoformat()
                if hasattr(last_penny_scan_attempt, "isoformat")
                else str(last_penny_scan_attempt)
            )
        snap["penny"]["last_scan_attempted_age"] = _age_str(last_penny_scan_attempt, now)
        snap["penny"]["last_scan_outcome"] = getattr(
            _main, "_last_penny_scan_outcome", "NEVER"
        )
        from penny_strategy import last_run_at, scan_needed
        if not scan_needed():
            # [PENNY-ONE 2026-12-25] The daytime scan is retired; Penny is alive
            # when the overnight strategy completes its 09:17 and 15:20 runs.
            ran = last_run_at(db_path)
            snap["penny"].update(
                last_scan_at=ran.isoformat() if ran else None, last_scan_age=_age_str(ran, now),
                is_stale=_is_stale(ran, now), last_scan_outcome="RETIRED",
            )
    except Exception as e:
        logger.warning("health_penny_section_failed error=%s", str(e))

    # Nifty: read from main module globals
    try:
        import main as _main
        snap["nifty"]["market_regime"] = getattr(_main, "market_regime", "UNKNOWN")
        last_run = getattr(_main, "last_run", None)
        if last_run is not None:
            snap["nifty"]["last_swing_scan_at"] = (
                last_run.isoformat() if hasattr(last_run, "isoformat") else str(last_run)
            )
        snap["nifty"]["last_swing_scan_age"] = _age_str(last_run, now)
        snap["nifty"]["is_stale"] = _is_stale(last_run, now)
    except Exception as e:
        logger.warning("health_nifty_section_failed error=%s", str(e))

    # Open position counts
    snap["penny"]["source"] = penny_source
    snap["penny"]["open_positions"] = _penny_open_count(db_path, source=penny_source)
    snap["nifty"]["open_positions"] = _nifty_open_count(db_path)

    # Halt / circuit-breaker state
    try:
        from performance import check_circuit_breakers
        halted, reasons = await check_circuit_breakers(db_path)
        snap["halted"] = halted
        snap["halt_reasons"] = reasons or []
    except Exception as e:
        logger.warning("health_circuit_query_failed error=%s", str(e))

    # Bankroll per pool
    try:
        from performance import nifty_bankroll
        snap["bankroll"]["nifty"] = float(await nifty_bankroll(db_path))
    except Exception as e:
        logger.warning("health_nifty_bankroll_failed error=%s", str(e))

    try:
        from performance import division_equity
        snap["bankroll"]["penny"] = float(
            await division_equity(db_path, penny_source)
        )
    except Exception as e:
        logger.warning("health_penny_bankroll_failed error=%s", str(e))

    # Overall status
    stale_something = (
        snap["penny"]["is_stale"]
        or snap["nifty"]["is_stale"]
        or snap["halted"]
    )
    # [AUDIT-FIX-2.2 2026-06-25] Surface INTERNAL_API_SECRET configuration
    # in /health. Pre-fix the operator had to read container logs to
    # know the secret was unset. Now /health reports it as a security
    # field, and the overall_status flips to DEGRADED if unset (since
    # internal endpoints refuse requests with 503).
    from config import settings as _health_settings
    secret_configured = bool(_health_settings.INTERNAL_API_SECRET)
    snap["security"] = {
        "internal_api_secret_configured": secret_configured,
    }

    if snap["halted"]:
        snap["overall_status"] = "DEGRADED"
    elif stale_something or not secret_configured:
        # [AUDIT-FIX-2.2] Empty secret is now a DEGRADED trigger.
        # Read-only endpoints and the scanner still work, but the
        # operator should fix the configuration as soon as possible.
        snap["overall_status"] = "DEGRADED"
    else:
        snap["overall_status"] = "OK"

    return snap


def build_health_snapshot_sync(
    db_path: str, penny_source: Optional[str] = None
) -> Dict[str, Any]:
    """Synchronous wrapper for tests + Telegram command handlers.

    Use this from sync contexts (tests, sync callers). FastAPI/async
    callers should use the async build_health_snapshot directly.
    """
    import asyncio
    if penny_source is None:
        try:
            import main as _main
            penny_source = _main._classic_penny_source()
        except Exception:
            from config import settings
            penny_source = "PENNY" if settings.PENNY_LIVE_TRADING else "PENNY_PAPER"
    return asyncio.run(build_health_snapshot(db_path, penny_source=penny_source))


# ---- formatted outputs (Telegram-friendly) ---------------------------

def format_health(snap: Dict[str, Any]) -> str:
    """Format the snapshot as a multi-line Telegram message (< 1500 chars)."""
    lines = [f"System health: {snap['overall_status']}"]
    if snap["halted"]:
        reasons = "; ".join(snap["halt_reasons"][:3])
        more = f" (+{len(snap['halt_reasons'])-3} more)" if len(snap["halt_reasons"]) > 3 else ""
        lines.append(f"  HALTED: {reasons}{more}")

    p = snap["penny"]
    lines.append(
        f"Penny: regime={p['regime']}, last_scan={p['last_scan_age']}, "
        f"attempt={p.get('last_scan_attempted_age', 'never')}, "
        f"outcome={p.get('last_scan_outcome', 'UNKNOWN')}, "
        f"last_regime={p['last_regime_age']}, "
        f"open={p['open_positions']}"
    )
    if p["is_stale"]:
        lines.append("  ⚠ penny last_scan is stale")

    n = snap["nifty"]
    lines.append(
        f"Nifty: regime={n['market_regime']}, last_scan={n['last_swing_scan_age']}, "
        f"open={n['open_positions']}"
    )
    if n["is_stale"]:
        lines.append("  ⚠ nifty last_scan is stale")

    # [AUDIT-FIX-2.2] Surface security status in /health Telegram view.
    sec = snap.get("security", {})
    if not sec.get("internal_api_secret_configured", True):
        lines.append(
            "  🚨 SECURITY: INTERNAL_API_SECRET not configured -- "
            "internal endpoints returning 503. Scanner + read-only "
            "endpoints OK. Set INTERNAL_API_SECRET in .env."
        )

    b = snap["bankroll"]
    if b["nifty"] is not None:
        lines.append(f"Bankroll (nifty pool): Rs {b['nifty']:.0f}")
    if b["penny"] is not None:
        lines.append(f"Bankroll (penny pool): Rs {b['penny']:.0f}")

    return "\n".join(lines)


def format_regime_all(snap: Dict[str, Any]) -> str:
    """Cross-subsystem regime: penny + nifty side by side."""
    lines = ["Regimes:"]
    lines.append(
        f"  Penny: {snap['penny']['regime']} (last: {snap['penny']['last_regime_age']})"
    )
    lines.append(
        f"  Nifty: {snap['nifty']['market_regime']} (last: {snap['nifty']['last_swing_scan_age']})"
    )
    if snap["halted"]:
        lines.append("⚠ nifty halted (reasons above)")
    if snap["penny"]["is_stale"] or snap["nifty"]["is_stale"]:
        lines.append("⚠ at least one subsystem is stale")
    return "\n".join(lines)


# ---- public command surface -----------------------------------------

def cmd_health(db_path: str) -> str:
    """Telegram /health command. Returns a formatted health snapshot."""
    try:
        snap = build_health_snapshot_sync(db_path)
        return format_health(snap)
    except Exception as e:
        return f"Health: error reading ({type(e).__name__})"


def cmd_regime_all(db_path: str) -> str:
    """Telegram /regime command (no prefix). Returns cross-subsystem regimes."""
    try:
        snap = build_health_snapshot_sync(db_path)
        return format_regime_all(snap)
    except Exception as e:
        return f"Regime: error reading ({type(e).__name__})"
