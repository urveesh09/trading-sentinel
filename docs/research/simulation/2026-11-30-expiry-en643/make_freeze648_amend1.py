"""Write freeze648-amend1.json: EN648's day-name hardening, made after the validator's questions and before any forward day.

    python -B make_freeze648_amend1.py

The original registration (freeze648.json, commit cbcc4b08) stays as it was. Only en648.py and test_en648.py changed: a day
folder must be named YYYY-MM-DD and be on or after 2026-12-08 (the folder command and judge both check). No rule, constant,
measure or judgement changed.
"""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent
sys.path.insert(0, str(HERE))
import common643 as C  # noqa: E402


def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def main():
    out = HERE / "freeze648-amend1.json"
    if out.exists():
        raise FileExistsError(out)
    original = C.read_json(HERE / "freeze648.json")
    names = ["en648.py", "test_en648.py", "synth648.py", "common643.py", "make_freeze648_amend1.py"]
    C.write_json(out, dict(
        amends="freeze648.json (registration commit cbcc4b08)", written="2026-11-30, before any forward day exists",
        reason="validator question 2: the date refusal compared the folder name as text, so a prefixed name could pass; judge did not re-check record dates",
        changed=["en648.py (check_day_name, used by `day` and `judge`)", "test_en648.py (3 tests)"],
        unchanged="every rule, constant, measure and the judgement in EN648.md",
        git_head_at_amendment=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        original_freeze_sha256=sha(HERE / "freeze648.json"),
        original_hashes_of_unchanged_files={k: v for k, v in original["hashes"].items() if k not in ("en648.py", "test_en648.py")},
        hashes={n: sha(HERE / n) for n in names}))
    print("freeze648-amend1.json written")


if __name__ == "__main__":
    main()
