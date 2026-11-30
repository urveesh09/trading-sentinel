"""Write freeze648-amend2.json: EN648's book-age description (amendment 2), made before any forward day exists.

    python -B make_freeze648_amend2.py

freeze648.json (registration, cbcc4b08) and freeze648-amend1.json stay as they were. en648.py gained `book_age_s` in `measure` and the
`amendment2_book_age` block in `judge`; test_en648.py gained 7 tests. No rule, constant, measure or verdict changed.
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
    out = HERE / "freeze648-amend2.json"
    if out.exists():
        raise FileExistsError(out)
    original = C.read_json(HERE / "freeze648.json")
    unchanged = {k: v for k, v in original["hashes"].items() if k.startswith("python-engine/")}
    for name, was in unchanged.items():
        assert sha(REPO / name) == was, f"{name} changed since the registration"
    names = ["en648.py", "test_en648.py", "synth648.py", "common643.py", "make_freeze648_amend2.py", "EN648.md"]
    C.write_json(out, dict(
        amends="freeze648.json (registration commit cbcc4b08) and freeze648-amend1.json", written="2026-11-30, before any forward day exists",
        reason="EN650 plan section 6: record the age of the picked book at T and describe the figures without books older than 20 s",
        changed=["en648.py (book_age_s in measure, amendment2_book_age in judge)", "test_en648.py (7 tests)", "EN648.md (Amendment 2)"],
        unchanged="every rule, constant, measure and the verdict in EN648.md; the E03.2 and recorder modules it imports",
        git_head_at_amendment=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        original_freeze_sha256=sha(HERE / "freeze648.json"), amend1_freeze_sha256=sha(HERE / "freeze648-amend1.json"),
        engine_hashes_equal_to_registration=unchanged,
        plan_sha256=sha(REPO / "docs/research/simulation/2026-11-30-expiry-en650-plan/PROPOSAL.md"),
        hashes={n: sha(HERE / n) for n in names}))
    print("freeze648-amend2.json written")


if __name__ == "__main__":
    main()
