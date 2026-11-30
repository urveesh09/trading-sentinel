"""Shared paths and small helpers for the EN627-EN635 work."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
ROOT = HERE.parents[3]
LOCAL = HERE / "_local"
EN615 = SIM / "2026-11-29-expiry-en615"
EN618 = SIM / "2026-11-30-expiry-en618"
PLAN630 = SIM / "2026-11-30-expiry-en630-plan"
PLAN625 = SIM / "2026-11-29-expiry-en625-plan"
PLAN615 = SIM / "2026-11-29-expiry-en615-plan"
GOVERNING = [p / n for p in (PLAN630, PLAN625, PLAN615)
             for n in ("REVIEW_RESOLUTION.md", "CLAUDE_REVIEW_R1.md", "PROPOSAL.md")]
HISTORY = Path.home() / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
STEP = dict(NIFTY=50, SENSEX=100)
MARK = dict(NIFTY=6, SENSEX=20)
INDICES = ("NIFTY", "SENSEX")


def relative(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def hashes(paths):
    """{repo-relative path: SHA256} for committed inputs."""
    from docs.research.simulation.expiry_replay.workflow import digest
    return {relative(p): digest(p) for p in sorted({Path(p).resolve() for p in paths})}
