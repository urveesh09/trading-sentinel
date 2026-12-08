"""[PS01 2026-12-08] /ps: the partner's status for the owner, on demand.

The code form of the ``sentinel-partner-status`` skill: the same sources (this process's broker login, and a
read-only SQLite view of the watch's and the broker sync's tables) and the same reading rules, in fixed words:

  - the closed result is the watch's fully closed round trips after estimated charges, not the account's whole P&L:
    open trades and their part-sales are left out;
  - no data is said as no data, never as a zero day: a day on which no watch check read the partner's book (no
    login) has an unknown result, not an empty one;
  - what is open is bought minus sold;
  - the day is final only once Zerodha's reconciliation for it is complete with a positions read;
  - an alert is named with its own time; it says nothing about the protection now.

Nothing is written, no broker is called, no order exists here and the partner is told nothing.
"""
from __future__ import annotations

import asyncio
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

import structlog

import partner_broker_sync as zerodha
import partner_watch as pw

logger = structlog.get_logger()

# Messages in the watch's outbox that are not warnings about the partner's day.
NOT_WARNINGS = ("PLAN", "CHECK", "GAMEPLAN", "WATCH_ON", "PROMPT", "RECONNECT", "BACK", "MORE", "GOOD",
                "SENTINEL", "SENTINEL_EXIT")
# The watch saves its tick record every minute (TICK_STATS_EVERY); this much older during the session is not fresh.
STALE_AFTER = timedelta(minutes=3)
MAX_ROWS = 8
ALERT_CHARS = 160

# What the last /ps said, to report the change: {day: (closed net, closed count, when)}. Memory only.
_last: dict = {}


def read_day(db_path: str, day: str) -> dict:
    """One consistent read-only look at ``day``. A key is missing when its read failed (named in ``errors``)."""
    out: dict = {"errors": []}
    marks = ",".join("?" * len(NOT_WARNINGS))
    queries = (
        ("closed", "SELECT COUNT(*) AS count, SUM(realised>0) AS wins, SUM(realised<0) AS losses, "
                   "ROUND(SUM(realised),2) AS net, SUM(carried<>0) AS carried, "
                   "SUM(exact IS NULL OR exact<>1) AS inexact FROM partner_watch_trips "
                   "WHERE session_date=? AND closed_at IS NOT NULL AND bought=sold", (day,)),
        ("open", "SELECT tradingsymbol, product, bought, sold, updated_at FROM partner_watch_trips "
                 "WHERE session_date=? AND (closed_at IS NULL OR bought<>sold) ORDER BY first_at", (day,)),
        ("alerts", f"SELECT kind, created_at, sent_at, text FROM partner_watch_messages WHERE session_date=? "
                   f"AND sent=1 AND kind NOT IN ({marks}) ORDER BY created_at DESC LIMIT 1", (day, *NOT_WARNINGS)),
        ("broker_day", "SELECT synced_at, complete, positions_read_at FROM partner_broker_days "
                       "WHERE session_date=?", (day,)),
        ("positions", "SELECT tradingsymbol, product, quantity FROM partner_broker_positions "
                      "WHERE session_date=? AND quantity<>0 ORDER BY tradingsymbol, product", (day,)),
        # One row for each engine start of the day.
        ("tick", "SELECT updated_at, value FROM partner_watch_state WHERE key LIKE ? "
                 "ORDER BY updated_at DESC", (f"ticks:{day}:%",)),
    )
    try:
        uri = Path(db_path).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True, timeout=3)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA query_only=ON")
            db.execute("BEGIN")
            for label, sql, args in queries:
                try:
                    out[label] = [dict(row) for row in db.execute(sql, args)]
                except sqlite3.Error:
                    out["errors"].append(label)
    except sqlite3.Error:
        out["errors"].append("database")
    return out


def _at(value) -> str:
    return pw._hhmm(pw._dt(value))


def _named(row: dict, rows: list) -> str:
    """The option, with its product when the same option is listed under two."""
    name = pw._option(row["tradingsymbol"])
    twice = sum(r["tradingsymbol"] == row["tradingsymbol"] for r in rows) > 1
    return f"{name} {row['product']}" if twice else name


def _more(rows: list) -> str:
    return f"; and {len(rows) - MAX_ROWS} more" if len(rows) > MAX_ROWS else ""


def _checks(data: dict) -> dict:
    """The day's watch checks by outcome, over every engine start; {} when none can be read."""
    total: dict = {}
    for row in data.get("tick") or []:
        try:
            for name, count in (json.loads(row["value"]).get("counts") or {}).items():
                total[name] = total.get(name, 0) + count
        except (ValueError, TypeError, AttributeError):
            continue
    return total


def _closed_line(data: dict, connected: bool, previous: Optional[tuple]) -> str:
    if "closed" not in data:
        return "• Closed trades: could not be read."
    closed = data["closed"][0]
    count = closed["count"]
    if not count:
        read_the_book = bool(_checks(data).get("COMPLETED"))
        if not connected and not read_the_book and not data.get("open") and not data.get("broker_day"):
            return "• No trade data today and no Zerodha login: result unknown (not a zero day)."
        return "• No closed trades recorded today."
    wins, losses = closed["wins"] or 0, closed["losses"] or 0
    flat = count - wins - losses
    line = (f"• Closed trades: {pw._signed(closed['net'])} after estimated charges ({count} closed: {wins} won, "
            f"{losses} lost" + (f", {flat} flat" if flat else "") + ").")
    if closed["carried"]:
        line += f" Includes {closed['carried']} bought on an earlier day."
    if closed["inexact"]:
        line += f" {closed['inexact']} not matched to the trade book yet (approximate)."
    if previous is not None:
        net, before, at = previous
        change = round(closed["net"] - net, 2)
        if abs(change) < 0.5 and count == before:
            line += f" Unchanged since {pw._hhmm(at)}."
        else:
            line += f" Since {pw._hhmm(at)}: {pw._signed(change)}."
    return line


def _open_line(data: dict) -> str:
    if "open" not in data:
        return "• Open trades: could not be read."
    rows = data["open"]
    if not rows:
        return "• No open trades in the watch's records."
    parts = []
    for row in rows[:MAX_ROWS]:
        part = f"{_named(row, rows)}: {row['bought'] - row['sold']} left"
        if row["sold"]:
            part += f" ({row['bought']} bought, {row['sold']} sold)"
        parts.append(f"{part}, last change {_at(row['updated_at'])}")
    return "• Open (P&L and part-sales not in the figure above): " + "; ".join(parts) + _more(rows) + "."


def _reconciled_line(data: dict) -> Optional[str]:
    if "broker_day" not in data:
        return None                                    # named in the "could not read" line
    broker = data["broker_day"][0] if data["broker_day"] else None
    traded = bool(data.get("open")) or bool(data.get("closed") and data["closed"][0]["count"])
    if broker is None:
        return "• Provisional: not yet reconciled with Zerodha." if traded else None
    if not broker["complete"] or not broker["positions_read_at"] or "positions" not in data:
        return "• Provisional: Zerodha's reconciliation of the day is not complete."
    rows = data["positions"]
    read = _at(broker["positions_read_at"])
    if not rows:
        return f"• Reconciled with Zerodha (positions read {read}): nothing open."
    held = "; ".join(f"{_named(row, rows)} {row['quantity']}" for row in rows[:MAX_ROWS])
    return f"• Reconciled with Zerodha (positions read {read}): still open {held}{_more(rows)}."


def _watch_line(data: dict, connection: dict, now: datetime, trading_day: bool) -> str:
    if connection["connected"]:
        line = f"• Zerodha connected since {_at(connection['login_at'])}."
    elif not connection["configured"]:
        return "• Partner's Zerodha is not configured."
    else:
        line = "• Zerodha not connected now."
    if "tick" not in data:
        return line + " Watch checks could not be read."
    minute = now.hour * 60 + now.minute
    watching = trading_day and connection["connected"] and pw.OPEN_MIN <= minute <= zerodha.close_min(now)
    if not data["tick"]:
        return line + " No watch checks recorded today." + (" ⚠️ Expected by now." if watching and
                                                             minute > pw.OPEN_MIN + 3 else "")
    seen = pw._dt(data["tick"][0]["updated_at"])
    age = int((now - seen).total_seconds() // 60) if seen else None
    counts = _checks(data)
    good = counts.get("COMPLETED", 0)
    failed = sum(n for name, n in counts.items() if name.startswith("FAILED"))
    if not good and counts.get("SKIPPED:not_connected") and not failed:
        line += f" The watch has had no login to read today (last ran {pw._hhmm(seen)})."
    else:
        line += f" Last watch check recorded {pw._hhmm(seen)}" + (f" ({age} min ago)." if age is not None else ".")
    if watching and (seen is None or now - seen > STALE_AFTER):
        line += " ⚠️ Not fresh."
    if failed:
        line += f" {failed} failed checks against {good} good ones."
    return line


def _alert_line(data: dict) -> Optional[str]:
    if not data.get("alerts"):
        return None
    alert = data["alerts"][0]
    first = next((line.strip() for line in str(alert["text"] or "").splitlines() if line.strip()), alert["kind"])
    if len(first) > ALERT_CHARS:
        first = first[:ALERT_CHARS - 1].rstrip() + "…"
    return f"• Latest warning sent {_at(alert['sent_at'] or alert['created_at'])}: {first}"


def render(data: dict, connection: dict, now: datetime, previous: Optional[tuple] = None,
           trading_day: bool = True) -> str:
    """The owner's update from one ``read_day`` and the broker login's ``status``. Pure."""
    lines = [f"🤝 Partner status · {now:%a %d %b, %H:%M} IST"]
    if "database" in data["errors"]:
        lines.append("• The partner's records could not be read: no figures.")
        lines.append("• Zerodha connected." if connection["connected"] else "• Zerodha not connected now.")
        return "\n".join(lines)
    lines.append(_closed_line(data, connection["connected"], previous))
    lines.append(_open_line(data))
    lines.append(_reconciled_line(data))
    lines.append(_watch_line(data, connection, now, trading_day))
    lines.append(_alert_line(data))
    if data["errors"]:
        lines.append(f"• Could not read: {', '.join(data['errors'])}.")
    return "\n".join(line for line in lines if line)


async def _trading_day(db_path: str, now: datetime) -> bool:
    """Whether the watch is due today, from the calendar itself (not the watch's cached answer, which /ps must not
    set). Unknown counts as no: it only decides whether an old watch check is called not fresh."""
    try:
        from market_calendar import is_trading_day
        return bool(await is_trading_day(now.date(), db_path))
    except Exception as exc:
        logger.warning("partner_status_calendar_failed err=%s", type(exc).__name__)
        return False


async def status_reply(db_path: str, now: Optional[datetime] = None) -> str:
    """The /ps reply for today. Never raises: the owner is told what failed."""
    try:
        now = (now or datetime.now(pw.IST)).astimezone(pw.IST)
        day = now.date().isoformat()
        data = await asyncio.to_thread(read_day, db_path, day)
        text = render(data, zerodha.status(now), now, _last.get(day), await _trading_day(db_path, now))
        if data.get("closed") and data["closed"][0]["count"]:
            _last.clear()
            _last[day] = (data["closed"][0]["net"], data["closed"][0]["count"], now)
        return text
    except Exception as exc:
        logger.warning("partner_status_failed err=%s", type(exc).__name__)
        return f"Partner status could not be built ({type(exc).__name__}). Check the engine log."
