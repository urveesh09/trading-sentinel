"""
[PENNY-HOURLY 2026-06-21] Per-hour penny subsystem status report (spec §9.4).

Fires at PENNY_HOURLY_REPORT_START_HOUR through PENNY_HOURLY_REPORT_END_HOUR
IST (default 10:00 - 14:00, five reports per trading day).

Mandatory heartbeat rule: the report fires EVERY hour within the window
regardless of activity. A missing report is itself an alert.

Delivery:
  - Always logged at INFO level (key: penny_hourly_report)
  - Optional webhook POST when PENNY_HOURLY_REPORT_WEBHOOK is configured
  - Webhook failures are logged but never raised

Hard architectural rule (enforced by tests/test_penny_isolation.py):
  this module MUST NOT import from engine, regime, risk_engine, portfolio,
  evaluate_signal, or evaluate_momentum_signal.
  Allowed: penny_models, penny_signal_log, penny_risk, config, stdlib.
  (Uses stdlib urllib for webhook delivery -- the codebase does not
  have the 'requests' package; httpx is also available but stdlib is
  the minimum-dependency choice for a non-critical heartbeat.)
"""
import asyncio
import json
import logging
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta
from typing import Optional

logger = logging.getLogger(__name__)
IST = timezone(timedelta(hours=5, minutes=30))


def is_in_report_window(now: datetime) -> bool:
    """
    True iff now is at the top of an hour within the report window.

    Window: [PENNY_HOURLY_REPORT_START_HOUR, PENNY_HOURLY_REPORT_END_HOUR]
    inclusive at both ends, but the report only fires at minute=0 (the
    top of each hour). This matches the spec §9.4 contract of "every
    :00 IST from 10:00 through 14:00" — 14:00 is in, 14:01 is out.
    """
    from config import settings
    # Aware timestamps may originate from a UTC-configured container. Always
    # evaluate the configured report hours in IST. Naive timestamps are kept
    # as IST wall-clock values for backwards-compatible callers and tests.
    now_ist = now.astimezone(IST) if now.tzinfo is not None else now
    if now_ist.minute != 0:
        return False
    return (settings.PENNY_HOURLY_REPORT_START_HOUR
            <= now_ist.hour
            <= settings.PENNY_HOURLY_REPORT_END_HOUR)


class PennyHourlyReport:
    def __init__(self, db_path: str):
        self.db_path = db_path

    @staticmethod
    async def _matched_fill(db, entry: dict) -> Optional[float]:
        """The fill of exactly this signal's execution attempt, else None
        (no journal, no position yet, or more than one attempt)."""
        try:
            async with db.execute(
                "SELECT DISTINCT attempt_id FROM penny_execution_events "
                "WHERE scan_id=? AND ticker=? AND leg=? AND event_type='CANDIDATE_ACCEPTED'",
                (entry.get("scan_id"), entry["ticker"], entry["leg"]),
            ) as cur:
                attempts = [row[0] for row in await cur.fetchall()]
            if len(attempts) != 1:
                return None
            async with db.execute(
                "SELECT entry_price FROM positions WHERE penny_attempt_id=?", (attempts[0],),
            ) as cur:
                rows = await cur.fetchall()
        except Exception:  # noqa: BLE001 - a missing journal/table just means unknown
            return None
        return float(rows[0][0]) if len(rows) == 1 and rows[0][0] else None

    async def build_report(
        self,
        now: datetime,
        regime: str,
        open_positions: list,
        deployed_capital: float,
        unrealised_pnl: Optional[float],
        kill_switch_active: bool,
        circuit_blocks: int,
        universe_size: int = 0,
        data_quality_audit: Optional[dict] = None,
        universe_as_of: Optional[str] = None,
        universe_age_days: Optional[int] = None,
    ) -> str:
        """
        Build the report body (markdown, <= 15 lines, < 1000 chars).

        universe_size (2026-06-24 diagnostic add): how many tickers the
        scanner saw this hour. Used in the no-action path to surface
        "Scanned: N | top rejects: ..." so the operator can see WHY no
        trade fired (was the universe empty? did strategies reject?).
        Defaults to 0 (unknown) -- older callers stay backwards-compatible.

        data_quality_audit (2026-06-25): optional dict from
        PennyUniverse.quality_audit(). When universe_size is 0 OR the
        universe is >50% degraded, this is surfaced in the diagnostic
        tail so the operator can immediately tell "we have a data
        problem" vs "the market just isn't giving us setups".

        universe_as_of + universe_age_days (2026-06-25): when the
        penny universe JSON is older than 1 day, this is surfaced in
        the report body so the operator can spot the staleness BEFORE
        it manifests as missed setups. The Pydantic surface wires
        these from PennyUniverse.as_of / .age_days.
        """
        from penny_signal_log import init_penny_signal_db
        await init_penny_signal_db(self.db_path)
        import aiosqlite

        # Normalize now to a UTC ISO string so it matches the format
        # used by penny_signal_log.log_penny_signal (which calls
        # datetime.now(timezone.utc).isoformat() -- always has +00:00
        # suffix). A naive `now` would produce a string without the
        # suffix and break the lex comparison (a tz-aware row string
        # sorts BEFORE a naive boundary string of the same wall-clock
        # time because '+' < '0' in ASCII).
        if now.tzinfo is None:
            now_utc = now.replace(tzinfo=timezone.utc)
        else:
            now_utc = now.astimezone(timezone.utc)
        hour_start = (now_utc - timedelta(hours=1)).isoformat()
        query_now = now_utc.isoformat()
        entries = []
        rejections_count = 0
        reject_reasons = {}

        try:
            async with aiosqlite.connect(self.db_path) as db:
                async with db.execute(
                    "SELECT ticker, leg, close, stop_loss, target_1, shares, "
                    "  scanned_at, reject_reason, scan_id "
                    "FROM penny_signals "
                    "WHERE scanned_at >= ? AND scanned_at <= ?",
                    (hour_start, query_now),
                ) as cur:
                    rows = await cur.fetchall()
            for row in rows:
                ticker, leg, close, sl, t1, shares, scanned_at, reject_reason, scan_id = row
                if reject_reason:
                    rejections_count += 1
                    reject_reasons[reject_reason] = reject_reasons.get(reject_reason, 0) + 1
                else:
                    entries.append({
                        "ticker": ticker, "leg": leg, "close": close,
                        "stop_loss": sl, "target_1": t1, "shares": shares,
                        "scan_id": scan_id, "fill": None,
                    })
            if entries:
                # [O13 2026-10-15] Show the paper fill, not the signal bar's
                # close: Oct 13 reported UNITEDPOLY "@ 52.92" while the
                # position was filled at 51.92. [review F5] The fill is
                # joined by trade identity only: signal (scan_id, ticker,
                # leg) -> execution attempt -> position.penny_attempt_id.
                # Ticker-and-hour matching borrowed an unrelated EDGE fill.
                async with aiosqlite.connect(self.db_path) as db:
                    for entry in entries:
                        entry["fill"] = await self._matched_fill(db, entry)
        except Exception as e:
            logger.error("penny_hourly_query_failed error=%s", str(e))

        has_activity = bool(entries) or kill_switch_active or circuit_blocks > 0

        if not has_activity:
            suffix = f" (regime: {regime}, open: {len(open_positions)}/5, deployed: Rs {deployed_capital:.0f})"
            head = f"No action in Penny this hour.{suffix}"
            if unrealised_pnl is None:
                head += "\nUnrealised: UNAVAILABLE (incomplete/stale quotes)"
            # Diagnostic tail (2026-06-24): when the universe had N>0
            # tickers but none triggered an entry, tell the operator
            # WHY. Renders as a second line; keeps <1000 char limit.
            diag = self._build_diag_tail(
                reject_reasons, universe_size,
                data_quality_audit=data_quality_audit,
                universe_as_of=universe_as_of,
                universe_age_days=universe_age_days,
            )
            if diag:
                return head + "\n" + diag
            return head

        lines = [f"Penny hourly report ({now.strftime('%H:%M IST')})", f"Regime: {regime}"]

        if entries:
            lines.append(f"Entries ({len(entries)}):")
            for e in entries[:5]:
                if e.get("fill") is None:
                    price = f"signal {e['close']:.2f}, fill n/a"
                elif abs(e["fill"] - e["close"]) >= 0.005:
                    price = f"@ {e['fill']:.2f} (signal {e['close']:.2f})"
                else:
                    price = f"@ {e['fill']:.2f}"
                lines.append(
                    f"  {e['ticker']} {e['leg']} x{e['shares']} {price} "
                    f"sl={e['stop_loss']:.2f} t1={e['target_1']:.2f}"
                )

        if rejections_count:
            top = sorted(reject_reasons.items(), key=lambda x: -x[1])[:3]
            reasons_str = ", ".join(f"{r}: {c}" for r, c in top)
            lines.append(f"Rejections: {rejections_count} (top: {reasons_str})")

        if kill_switch_active:
            lines.append("KILL-SWITCH ACTIVE - no new entries today")

        if circuit_blocks:
            lines.append(f"Circuit blocks: {circuit_blocks}")

        # [AUDIT-FIX-2.4] Surface universe staleness. When the penny
        # universe JSON is older than 1 day (or in the future due to
        # clock skew), warn so the operator notices BEFORE it manifests
        # as missed setups. We don't block, just inform.
        if universe_age_days is not None and universe_age_days > 1:
            lines.append(
                f"⚠ Universe stale (as_of={universe_as_of}, age={universe_age_days}d). "
                f"Run run_penny_universe_refresh() to refresh."
            )
        elif universe_as_of is None and universe_size > 0:
            # We have a universe but no as_of -- generation bug.
            lines.append(
                "⚠ Universe JSON missing as_of field (regenerate penny_static.json)."
            )

        lines.append(
            f"Open: {len(open_positions)}/5, deployed: Rs {deployed_capital:.0f}, "
            f"unrealised: {'UNAVAILABLE (incomplete/stale quotes)' if unrealised_pnl is None else f'Rs {unrealised_pnl:+.0f}'}"
        )
        return "\n".join(lines)

    @staticmethod
    def _build_diag_tail(
        reject_reasons: dict,
        universe_size: int,
        top_n: int = 3,
        data_quality_audit: Optional[dict] = None,
        universe_as_of: Optional[str] = None,
        universe_age_days: Optional[int] = None,
    ) -> str:
        """
        Build the diagnostic tail for the no-action case.

        Returns a sentinel "No scan activity this hour" when universe
        size is 0 AND no rejections logged -- this is the explicit
        signal that the scanner ran but found no eligible tickers
        (previously the hourly report just said "No action" with no
        clue why, which led to the 2026-06-25 silent-empty-universe
        incident).

        Examples:
          universe_size=0, no rejections, no audit    -> "⚠ No scan activity this hour (universe_size=0)"
          universe_size=87, no rejections             -> "Scanned: 87 | (no rejection rows logged)"
          universe_size=87, rejections present        -> "Scanned: 87 | top rejects: foo (×42), bar (×18)"
          universe_size=100, degraded_pct=100         -> "Scanned: 100 | ⚠ degraded universe: 100% missing corp data (promoter+pb null)"

        Top-N defaults to 3 to keep the line short. Reasons are sorted
        by descending count so the biggest filter bottleneck is first.

        data_quality_audit (2026-06-25): optional dict from
        PennyUniverse.quality_audit() with null_promoter, null_pb,
        degraded_pct, etc. Surfaced when degraded_pct > 50% so the
        operator immediately sees the data-quality problem.
        """
        # CRITICAL (2026-06-25): distinguish "no scan activity" from
        # "scanned but nothing passed". Previously these rendered the
        # same message, hiding the silent-empty-universe failure.
        if universe_size == 0 and not reject_reasons:
            extra = ""
            if data_quality_audit:
                extra = (
                    f" | data quality: {data_quality_audit.get('degraded_pct', 0):.0f}% "
                    f"degraded (null_promoter={data_quality_audit.get('null_promoter', 0)}, "
                    f"null_pb={data_quality_audit.get('null_pb', 0)}, "
                    f"corp_source={data_quality_audit.get('corp_source', 'unknown')})"
                )
            return (
                f"⚠ No scan activity this hour (universe_size=0)"
                f"{extra}"
            )

        # Nothing to say if both inputs are empty/unknown (e.g. the
        # very first hourly before any scan has run).
        if universe_size <= 0 and not reject_reasons:
            return ""

        parts = [f"Scanned: {universe_size}"] if universe_size > 0 else []

        if reject_reasons:
            top = sorted(reject_reasons.items(), key=lambda x: -x[1])[:top_n]
            # Truncate any single reason string to 50 chars to keep the
            # line bounded (the strategy engines sometimes embed prices
            # like "RSI(2)=14.3 not below threshold" -- still short, but
            # others like "volume too low (dead stock)" are fine).
            top_str = ", ".join(
                f"{r[:50]}{'…' if len(r) > 50 else ''} (×{c})"
                for r, c in top
            )
            parts.append(f"top rejects: {top_str}")
        elif universe_size > 0:
            parts.append("(no rejection rows logged)")

        # Data-quality surfacing (2026-06-25): when most of the universe
        # is degraded (missing promoter/PB), the operator should know
        # immediately that the eligibility filter is running in degraded
        # mode. Only emit when degraded_pct > 50 to avoid noise on
        # partial-data days.
        if data_quality_audit and data_quality_audit.get("degraded_pct", 0) > 50:
            parts.append(
                f"⚠ degraded universe: {data_quality_audit['degraded_pct']:.0f}% "
                f"missing corp data (promoter={data_quality_audit.get('null_promoter', 0)}, "
                f"pb={data_quality_audit.get('null_pb', 0)})"
            )

        # [AUDIT-FIX-2.4-EXT 2026-06-26] Surface universe staleness in
        # the no-action path too. The active path adds the stale
        # warning only when entries/kill-switch fire; the no-action
        # path is the more common case for penny, and "no signals +
        # stale universe" is the question the operator needs answered
        # first. Don't block, just inform.
        if universe_age_days is not None and universe_age_days > 1:
            parts.append(
                f"⚠ Universe stale (as_of={universe_as_of}, age={universe_age_days}d). "
                f"Run run_penny_universe_refresh()."
            )
        elif universe_as_of is None and universe_size > 0:
            parts.append("⚠ Universe JSON missing as_of field.")

        return " | ".join(parts)

    @staticmethod
    def _post_json(url: str, payload_bytes: bytes, timeout: float = 5.0):
        """
        Synchronous POST with JSON body. Returns the response object
        (caller is responsible for closing it via context manager or
        .close()) or raises urllib errors.

        Wrapped in a static method so the async send() can run it via
        asyncio.to_thread() without blocking the event loop.
        """
        req = urllib.request.Request(
            url, data=payload_bytes,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        return urllib.request.urlopen(req, timeout=timeout)

    async def send(
        self,
        body: str,
        webhook_url: str,
        telegram_token: str = "",
        telegram_chat_id: str = "",
    ) -> None:
        """Deliver the report via a 3-tier fallback chain.

        Order (per Uru 2026-06-23):
          1. Always log locally (penny_hourly_report body=...).
          2. Try Telegram (if telegram_token + telegram_chat_id are both set).
             Validate Telegram's JSON response ({"ok": true} on success).
          3. Fall back to the urllib webhook (if webhook_url is set).
          4. If both fail, the local log is the source of truth.

        All transports are best-effort: failures are logged but never
        raised. The local log line is the mandatory heartbeat (spec §9.4).

        Network calls are dispatched via asyncio.to_thread() so the
        event loop is not blocked by synchronous HTTP.

        URLs are NEVER logged (they may contain embedded credentials
        for Slack/Discord webhooks or Telegram bot tokens).
        """
        # Tier 1: local log (mandatory heartbeat)
        logger.info("penny_hourly_report body=%s", body)

        # Tier 2: Telegram (preferred). Validate {ok: bool} in response.
        if telegram_token and telegram_chat_id:
            try:
                url = f"https://api.telegram.org/bot{telegram_token}/sendMessage"
                payload = json.dumps({
                    "chat_id": telegram_chat_id,
                    "text": body,
                    "disable_web_page_preview": True,
                }).encode("utf-8")
                resp = await asyncio.to_thread(
                    self._post_json, url, payload, 5.0,
                )
                try:
                    body_bytes = resp.read()
                finally:
                    resp.close()
                tg_resp = json.loads(body_bytes.decode("utf-8", errors="replace"))
                if tg_resp.get("ok") is True:
                    logger.info(
                        "penny_hourly_telegram_sent chat_id=%s",
                        telegram_chat_id,
                    )
                    return  # Telegram succeeded; skip webhook fallback
                # 200 with ok=false: treat as failure, fall back.
                logger.warning(
                    "penny_hourly_telegram_rejected description=%s -- falling back to webhook",
                    tg_resp.get("description", "ok=false"),
                )
            except (urllib.error.URLError, urllib.error.HTTPError, Exception) as e:
                logger.warning(
                    "penny_hourly_telegram_failed error=%s -- falling back to webhook",
                    type(e).__name__ + ": " + str(e)[:200],
                )

        # Tier 3: webhook (urllib fallback). Accept any 2xx as success.
        if webhook_url:
            try:
                payload = json.dumps({"text": body, "source": "penny_hourly_report"}).encode("utf-8")
                resp = await asyncio.to_thread(
                    self._post_json, webhook_url, payload, 5.0,
                )
                try:
                    # Drain to allow connection reuse, then check status.
                    resp.read()
                finally:
                    resp.close()
                # 2xx is success, anything else is failure.
                if 200 <= resp.status < 300:
                    logger.info("penny_hourly_webhook_sent status=%d", resp.status)
                else:
                    logger.warning(
                        "penny_hourly_webhook_non_2xx status=%d -- body delivered via local log only",
                        resp.status,
                    )
            except (urllib.error.URLError, urllib.error.HTTPError, Exception) as e:
                logger.error(
                    "penny_hourly_webhook_failed error=%s",
                    type(e).__name__ + ": " + str(e)[:200],
                )
        else:
            logger.info(
                "penny_hourly_no_transport body delivered via local log only"
            )


async def run_hourly_report(db_path: str, regime: str, open_positions: list,
                             deployed_capital: float, unrealised_pnl: Optional[float],
                             kill_switch_active: bool, circuit_blocks: int,
                             universe_size: int = 0,
                             data_quality_audit: Optional[dict] = None,
                             universe_as_of: Optional[str] = None,
                             universe_age_days: Optional[int] = None,
                             now: Optional[datetime] = None,
                             book_lines: Optional[list] = None) -> None:
    """
    Top-level entry point for the scheduler job.

    universe_size (2026-06-24 diagnostic add): number of tickers the
    scanner observed in the most recent scan. Plumbed through from
    main.run_penny_hourly_report so the no-action case can show
    "Scanned: N | top rejects: ...". Defaults to 0 (unknown) so
    older callers / tests stay backwards-compatible.

    data_quality_audit (2026-06-25): optional dict from
    PennyUniverse.quality_audit(). Plumbed through to _build_diag_tail
    so degraded-universe conditions surface in the operator's report.

    universe_as_of + universe_age_days (2026-06-26 fix): plumbed from
    main.run_penny_hourly_report so stale-universe conditions are
    visible in the report body. Without these kwargs on the signature
    the scheduler job has been throwing TypeError every hour since
    commit efe91b5 (the kwargs were added to the caller but never to
    the callee). Defaults to None so older callers / tests stay
    backwards-compatible.
    """
    from config import settings
    if now is None:
        now = datetime.now(timezone.utc).astimezone(IST)
    if not is_in_report_window(now):
        return
    rpt = PennyHourlyReport(db_path=db_path)
    body = await rpt.build_report(
        now=now, regime=regime,
        open_positions=open_positions, deployed_capital=deployed_capital,
        unrealised_pnl=unrealised_pnl,
        kill_switch_active=kill_switch_active, circuit_blocks=circuit_blocks,
        universe_size=universe_size,
        data_quality_audit=data_quality_audit,
        universe_as_of=universe_as_of,
        universe_age_days=universe_age_days,
    )
    if book_lines:          # [PENNY-ONE 2026-12-25] the overnight strategy and its shadow
        body = "\n".join([body, *book_lines])
    await rpt.send(
        body=body,
        webhook_url=settings.PENNY_HOURLY_REPORT_WEBHOOK,
        telegram_token=settings.TELEGRAM_BOT_TOKEN,
        telegram_chat_id=settings.TELEGRAM_CHAT_ID,
    )
