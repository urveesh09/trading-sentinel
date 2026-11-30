"""Write freeze648.json: the EN648 registration (rules, constants, code hashes) before any forward date exists.

    python -B make_freeze648.py
"""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent
sys.path.insert(0, str(HERE))
import common643 as C  # noqa: E402
import en648 as X  # noqa: E402

LOCAL = ["en648.py", "synth648.py", "test_en648.py", "common643.py", "make_freeze648.py"]
REPO_FILES = ["python-engine/expiry_e02.py", "python-engine/expiry_paper.py", "python-engine/tick_recorder.py",
              "docs/research/simulation/2026-11-30-expiry-en643-plan/PROPOSAL.md",
              "docs/research/simulation/2026-11-30-expiry-en643-plan/AMENDMENT.md"]


def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def main():
    out = HERE / "freeze648.json"
    if out.exists():
        raise FileExistsError(out)
    C.write_json(out, dict(
        family="EN648 (forward record of E03.2's cue from the TR01 recorder)", registered="2026-11-30, before any forward date was read",
        git_head_at_freeze=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        owner_sentence_R2="I register EN648: for each NIFTY expiry from 2026-12-08 until EN648 has 20 cues or 2027-12-31, whichever comes first, "
                          "I will export that day's TR01 recorder data within 35 days, and I authorise reading those exports for EN648 only. "
                          "No other rows and no changes to Production.",
        constants=dict(start_date=X.START_DATE, first_minute=X.FIRST_MINUTE, last_minute=X.LAST_MINUTE, cadence_seconds=X.CADENCE,
                       draws_per_day=X.DRAWS, baseline_seed=X.SEED, bootstrap_seed=X.BOOT_SEED, bootstrap_resamples=X.BOOT,
                       judge_cues=X.JUDGE_CUES, fee_rupees=X.FEE_RUPEES, alpha=X.ALPHA, touch_ticks=list(X.TOUCH_TICKS),
                       budget=X.BUDGET, gap_before_seconds=X.GAP_BEFORE, gap_after_seconds=X.GAP_AFTER, flat_seconds=X.FLAT),
        rule_note="EN648.md", rule_note_sha256_at_freeze=sha(HERE / "EN648.md"),
        read_before_freeze="the recorder and E03.2 source code only; no recorder export, no forward date, not the Nov 16-17 export",
        hashes={**{n: sha(HERE / n) for n in LOCAL}, **{n: sha(REPO / n) for n in REPO_FILES}}))
    print("freeze648.json written")


if __name__ == "__main__":
    main()
