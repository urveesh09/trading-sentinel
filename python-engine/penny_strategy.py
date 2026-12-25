"""[PENNY-ONE 2026-12-25] Which Penny books run (owner's order): one strategy, one shadow.

  - The strategy: EDGE overnight (``edge_overnight_paper``). Buys the EDGE picks at 15:20 at the asks
    on display, sells in the next opening auction.
  - The shadow: EDGE_SHADOW (``penny_auction_forward``). The same picks with the V2 rules, bought after
    the close, only with shares that were really for sale.

Both are paper books. Every other Penny book takes no new entries; what it still holds is closed by its
own exit job. This module answers what follows from that for the jobs, alarms and messages.
"""
from __future__ import annotations

import json
import logging
import os
import sqlite3
from contextlib import closing
from datetime import datetime, time
from typing import Optional

from config import settings

logger = logging.getLogger(__name__)
ENTRY_RUN = time(15, 25)        # by now the 15:20 run (it scans for up to a few minutes) has its receipt


def scan_needed() -> bool:
    """Whether any book still lives on the per-minute daytime scan."""
    return bool(settings.PENNY_CLASSIC_MIS_ENTRIES_ENABLED or settings.PENNY_SMART_SHADOW_ENABLED
                or settings.PENNY_SHADOW_ENABLED)


def edge_daytime_enabled() -> bool:
    return not (settings.PENNY_EDGE_DISABLE_PAPER and settings.PENNY_EDGE_DISABLE_LIVE)


def zero_accept_legs() -> list[str]:
    """The legs that may still accept an entry: only their silence is worth an alarm."""
    return [leg for leg, on in (("MIS", settings.PENNY_CLASSIC_MIS_ENTRIES_ENABLED),
                                ("CNC", settings.PENNY_CLASSIC_CNC_ENTRIES_ENABLED),
                                ("EDGE", edge_daytime_enabled())) if on]


def last_run_at(db_path: str) -> Optional[datetime]:
    """When the strategy last completed an entry or exit run (its newest receipt), else None."""
    from edge_overnight_paper import overnight_db_path
    path = overnight_db_path(db_path)
    if not os.path.exists(path):
        return None
    try:
        with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=2.0)) as conn:
            stamps = [datetime.fromisoformat(r[0]) for r in conn.execute(
                "SELECT created_at FROM edge_overnight_paper_runs WHERE phase IN ('ENTRY','EXIT') "
                "ORDER BY run_date DESC LIMIT 4")]
    except (sqlite3.Error, ValueError, TypeError):
        return None
    return max(stamps) if stamps else None


def classic_enabled() -> bool:
    return bool(settings.PENNY_CLASSIC_MIS_ENTRIES_ENABLED or settings.PENNY_CLASSIC_CNC_ENTRIES_ENABLED)


# ---- what the two books hold and made (read-only; the messages use these lines) ------------------

def _strategy_book(db_path: str, day: str) -> dict:
    from edge_overnight_paper import overnight_db_path
    path = overnight_db_path(db_path)
    if not os.path.exists(path):
        return {"trades": 0, "net": 0., "sold_today": 0, "net_today": 0., "holds": [], "bought": False}
    with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=2.0)) as conn:
        trades, net, sold, net_today = conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(net_pnl), 0), COALESCE(SUM(exit_date=?), 0), "
            "COALESCE(SUM(CASE WHEN exit_date=? THEN net_pnl END), 0) "
            "FROM edge_overnight_paper_trades WHERE status='CLOSED'", (day, day)).fetchone()
        holds = conn.execute("SELECT ticker, trade_date FROM edge_overnight_paper_trades WHERE status='OPEN' "
                             "ORDER BY trade_date, ticker").fetchall()
        entry = conn.execute("SELECT summary FROM edge_overnight_paper_runs WHERE run_date=? AND phase='ENTRY'",
                             (day,)).fetchone()
    return {"trades": trades, "net": net, "sold_today": sold, "net_today": net_today, "holds": holds,
            "bought": bool(entry) and json.loads(entry[0]).get("status") != "DATA_UNAVAILABLE"}


def _shadow_book(db_path: str, day: str) -> dict:
    from penny_auction_forward import SHADOW, rows, store_path
    path = store_path(db_path)
    mine = []
    if os.path.exists(path):
        with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=2.0)) as conn:
            mine = [r for r in rows(conn) if r["variant"] == SHADOW]
    closed = [r for r in mine if r["status"] == "CLOSED"]
    today = [r for r in closed if str(r["exit_at"])[:10] == day]
    return {"trades": len(closed), "net": sum(r["net"] for r in closed), "sold_today": len(today),
            "net_today": sum(r["net"] for r in today),
            "holds": [(r["ticker"], r["day"]) for r in mine if r["status"] == "OPEN"],
            "refused": sum(r["status"] == "REFUSED" for r in mine)}


def books(db_path: str, now: datetime) -> dict:
    """Both running books at ``now`` (IST). One that cannot be read is None, never zero."""
    day, out = now.date().isoformat(), {}
    for name, read in (("strategy", _strategy_book), ("shadow", _shadow_book)):
        try:
            out[name] = read(db_path, day)
        except (sqlite3.Error, OSError, ValueError, KeyError, TypeError) as exc:
            logger.warning("penny_book_unreadable book=%s error=%s", name, type(exc).__name__)
            out[name] = None
    return out


def _count(n: int, one: str) -> str:
    return f"{n} {one}" + ("" if n == 1 else "s")


def _line(name: str, book: Optional[dict], day: str) -> str:
    if book is None:
        return f"{name}: cannot be read right now."
    parts = []
    if book["sold_today"]:
        parts.append(f"sold {book['sold_today']} today, Rs {book['net_today']:+,.0f}")
    old = [t for t, bought in book["holds"] if bought < day]
    new = [t for t, bought in book["holds"] if bought >= day]
    if old:
        parts.append(f"still holds {', '.join(old)} from before")
    if new:
        parts.append(f"bought {', '.join(new)} today")
    if not book["holds"]:
        parts.append("holds nothing")
    total = (f"Total Rs {book['net']:+,.0f} over {_count(book['trades'], 'trade')}" if book["trades"]
             else "No trade finished yet")
    return f"{name}: {'; '.join(parts)}. {total}."


def status_lines(db_path: str, now: datetime) -> list[str]:
    """Two or three short lines: the strategy, the shadow, and a missed 15:20 run if there was one."""
    both, day = books(db_path, now), now.date().isoformat()
    lines = [_line("EDGE overnight", both["strategy"], day), _line("Shadow (buys after the close)", both["shadow"], day)]
    if both["strategy"] and not both["strategy"]["bought"]:
        lines.append("Next buy 15:20." if now.time() < ENTRY_RUN else "WARNING: today's 15:20 buying run is missing.")
    return lines


def message(db_path: str, now: datetime) -> str:
    return "\n".join([f"Penny {now:%H:%M} (paper)", *status_lines(db_path, now)])
