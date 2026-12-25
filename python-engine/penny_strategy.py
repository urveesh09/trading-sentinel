"""[PENNY-ONE 2026-12-25] Which Penny books run (owner's order): one strategy, one shadow.

  - The strategy: EDGE overnight (``edge_overnight_paper``). Buys the EDGE picks at 15:20 at the asks
    on display, sells in the next opening auction.
  - The shadow: EDGE_SHADOW (``penny_auction_forward``). The same picks with the V2 rules, bought after
    the close, only with shares that were really for sale.

Both are paper books. Every other Penny book takes no new entries; what it still holds is closed by its
own exit job. This module answers what follows from that for the jobs, alarms and messages.
"""
from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from datetime import datetime
from typing import Optional

from config import settings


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
