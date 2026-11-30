"""Write freeze642.json: the EN642 rule, roster and file hashes, before any EN642 figure exists.

    python -B make_freeze642.py
"""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data636 as D  # noqa: E402
import en642 as X  # noqa: E402

FILES = ["en642.py", "test_en642.py", "check642.py", "EN642.md", "est636.py", "data636.py", "common636.py", "fit636.json",
         "sessions636.json", "freeze636.json", "results636.json", "gate637.json"]


def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def main():
    out = HERE / "freeze642.json"
    if out.exists():
        raise FileExistsError(out)
    kept = [d for d in D.kept() if d[:4] in ("2025", "2026")]
    record = dict(
        family="EN642 (extra run, description only)", written="2026-11-30, before any EN642 figure was read",
        git_head_at_freeze=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=HERE, text=True).strip(),
        authorised_by="owner: read the 56 NIFTY 2025-26 evaluation dates for this description only; they then count as seen for EN638",
        dates=kept, n_dates=len(kept), clocks=[f"15:{c:02d}" for c in X.CLOCKS],
        constants=dict(window_minutes=X.WINDOW, strike_step=X.STEP, min_common_dates=X.MIN_DATES, lead_points=X.LEAD_POINTS,
                       decision_clocks=list(X.DECISION_CLOCKS), bootstrap=X.BOOT),
        decision=dict(CLOSE="rms(market) <= rms(frozen) and <= rms(blend) at 15:20 and 15:25, on dates where the market exists",
                      LEAD="for frozen or blend: rms(market) - rms(it) >= 1.0 at 15:20 and 15:25",
                      UNCLEAR="otherwise, or fewer than 30 common dates at either clock"),
        read_before_freeze="structure only: one 2024 fit-date snapshot (option bars with zero volume: 0 of 13,134; stored bars exist only for traded minutes); "
                           "no EN642 figure and no evaluation-date option price was read for this run",
        hashes={name: sha(HERE / name) for name in FILES})
    out.write_bytes((json.dumps(record, indent=1) + "\n").encode("utf-8"))
    print("freeze642 written", len(record["hashes"]), "hashes", len(kept), "dates")


if __name__ == "__main__":
    main()
