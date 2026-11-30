"""Shared paths for session 2 (EN618, EN619)."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
ROOT = HERE.parents[3]
LOCAL = HERE / "_local"
EN615 = SIM / "2026-11-29-expiry-en615"
PLAN_DIR = SIM / "2026-11-29-expiry-en615-plan"
GOVERNING = [PLAN_DIR / n for n in ("REVIEW_RESOLUTION.md", "CLAUDE_REVIEW_R1.md", "PROPOSAL.md")]
STEP = dict(NIFTY=50, SENSEX=100)
INDICES = ("NIFTY", "SENSEX")
