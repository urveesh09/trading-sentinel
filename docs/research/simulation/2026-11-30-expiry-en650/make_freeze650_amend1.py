"""Write freeze650-amend1.json: the separate rebuild now checks every picked BASE draw, not a sample (made after the score, before the checker was re-run).

    python -B make_freeze650_amend1.py

freeze650.json stays as it was. Only check650.py and test_check650.py changed: the first pass of the checker (check_results650_first_pass.json) compared the burst list,
the BASE minutes, every pick and every drop60, and fully checked the asks of every burst and of 31 picked BASE draws (every twelfth picked draw, not the 50 the plan names);
this version fully checks the asks of all picked BASE draws. No study code, rule, constant, measure or result changed, and the results file is byte for byte the one scored.
"""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent
sys.path.insert(0, str(HERE.parent / "2026-11-30-expiry-en643"))
import common643 as C  # noqa: E402


def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def main():
    out = HERE / "freeze650-amend1.json"
    if out.exists():
        raise FileExistsError(out)
    original = C.read_json(HERE / "freeze650.json")
    name = "docs/research/simulation/2026-11-30-expiry-en650/"
    changed = (name + "check650.py", name + "test_check650.py")
    unchanged = {k: v for k, v in original["hashes"].items() if k not in changed}
    for k, v in unchanged.items():
        assert sha(REPO / k) == v, f"changed since the freeze: {k}"
    C.write_json(out, dict(
        amends="freeze650.json (commit 1814fde7)", written="2026-11-30, after the score and before the checker was re-run",
        reason="the plan names 50 BASE measures; the first pass fully checked 31 (every twelfth picked draw); every picked draw is now checked",
        changed=["check650.py (full check of every picked BASE draw)", "test_check650.py (one assertion)"],
        unchanged="en650.py and every other frozen file (hashes below equal the freeze); results650.json is the scored file",
        results650_sha256=sha(HERE / "results650.json"), first_pass_check_sha256=sha(HERE / "check_results650_first_pass.json"),
        git_head_at_amendment=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        original_freeze_sha256=sha(HERE / "freeze650.json"), unchanged_frozen_hashes_still_equal=unchanged,
        hashes={name + n: sha(HERE / n) for n in ("check650.py", "test_check650.py", "make_freeze650_amend1.py")}))
    print("freeze650-amend1.json written")


if __name__ == "__main__":
    main()
