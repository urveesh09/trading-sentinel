"""Write freeze650.json: EN650's rules, code, checker and parity inputs, sealed before any quote record, ask or option price is read.

    python -B make_freeze650.py

Names are repo-relative (common643.check_freeze resolves names with a "/" from the repository root). EN650.md is appended to after the score, so its
hash is recorded but not checked later.
"""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent
sys.path.insert(0, str(HERE.parent / "2026-11-30-expiry-en643"))
import common643 as C  # noqa: E402

NAME = "docs/research/simulation/2026-11-30-expiry-en650/"
CODE = ["en650.py", "test_en650.py", "check650.py", "test_check650.py", "synth650.py", "make_freeze650.py", "bursts650.json", "cue_parity650.json"]
OTHER = ["docs/research/simulation/2026-11-30-expiry-en650-plan/PROPOSAL.md", "docs/research/simulation/2026-11-30-expiry-en650-plan/AMENDMENT.md",
         "docs/research/simulation/2026-11-30-expiry-en650-plan/evidence/evidence650.json", "docs/research/simulation/2026-11-30-expiry-en650-plan/evidence/evidence650.py",
         "docs/research/simulation/2026-11-30-expiry-en643/en648.py", "docs/research/simulation/2026-11-30-expiry-en643/common643.py",
         "docs/research/simulation/2026-11-27-expiry-en476/economics43.py", "docs/research/simulation/expiry_replay/protection.py",
         "docs/research/simulation/expiry_replay/protected-sessions.json", "docs/research/simulation/2026-11-29-expiry-en584/benchmark-counts.json",
         "python-engine/expiry_e02.py", "python-engine/expiry_paper.py"]


def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def main():
    out = HERE / "freeze650.json"
    if out.exists():
        raise FileExistsError(out)
    bursts = C.read_json(HERE / "bursts650.json")
    parity = C.read_json(HERE / "cue_parity650.json")
    assert bursts["equal"] and bursts["total"] == 61, "the burst recount must equal the plan"
    assert parity["equal_on_en584_days"] and parity["en584_days"] == 7, "the cue parity must hold on the 7 EN584 days"
    C.write_json(out, dict(
        family="EN650 (do real asks fall a minute after an E03.2-style move?)", frozen="2026-11-30, before any quote record, ask or option price was read",
        git_head_at_freeze=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        owner_sentence="S650 in EN650.md (word for word); no other day, no copy, no other use",
        read_before_freeze="index and front-future one-minute rows of the ten S650 afternoons (burst recount, cue parity); no option row, no quote record, no ask, no price of any option",
        before_freeze=dict(bursts=bursts["total"], sides=bursts["sides"], per_day={d: len(v["bursts"]) for d, v in bursts["days"].items()},
                           cue_parity_equal_on_en584_days=parity["equal_on_en584_days"], en584_days=parity["en584_days"],
                           cues_on_en584_days=parity["cues_on_en584_days"]),
        constants=dict(draws_per_day=30, base_seed=650, bootstrap_seed=6501, resamples=10_000, threshold_rupees=23.60, alpha=0.05, min_bursts=30, min_days=6,
                       burst=dict(min_move_bp=3.0, min_efficiency=0.4, bars=12, spacing_minutes=3), first_T="13:00", last_T="14:57", budget=30_000, tick=0.05),
        rule_note="EN650.md", rule_note_sha256_at_freeze=sha(HERE / "EN650.md"),
        hashes={**{NAME + n: sha(HERE / n) for n in CODE}, **{n: sha(REPO / n) for n in OTHER}}))
    print("freeze650.json written")


if __name__ == "__main__":
    main()
