"""Shared paths and the approved NIFTY roster for EN636-EN640 (run 1: NIFTY only).

The roster is the planner's presence file (`../2026-11-30-expiry-en636-plan/evidence/
presence636.json`, counts only), re-checked here against the seals. Nothing in this
module reads a price.
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
ROOT = HERE.parents[3]
PLAN = SIM / "2026-11-30-expiry-en636-plan"
PRESENCE = PLAN / "evidence" / "presence636.json"
HISTORY = Path.home() / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
LOCAL = HERE / "_local"
CAS_START = "2026-08-03"        # closing-auction (CAS 1.0) rule starts; the old 30-minute rule ends before it
STEP = dict(NIFTY=50)
MARK = dict(NIFTY=6)            # entry/exit mark in ticks (plan section 3)

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from docs.research.simulation.expiry_replay import protection  # noqa: E402


def nifty_roster():
    """The 83 approved exposed NIFTY expiries, sealed dates removed again."""
    group = json.loads(PRESENCE.read_text(encoding="utf-8"))["groups"]["NIFTY_roster_pre_CAS"]
    days = sorted(group["per_date"])
    keep = [d for d in days if "2024-01-04" <= d < CAS_START and not d.startswith("2023")
            and not protection.protected("NIFTY", d)]
    if keep != days or len(keep) != 83:
        raise ValueError(f"Roster differs from the planner's 83 usable dates: {len(keep)} of {len(days)}")
    return keep


def fit_days(days):
    return [d for d in days if d.startswith("2024")]


def eval_days(days):
    return [d for d in days if d[:4] in ("2025", "2026")]
