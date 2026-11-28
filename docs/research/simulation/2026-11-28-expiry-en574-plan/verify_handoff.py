"""Verify review provenance, proposal identity, evidence hashes and local links. Opens no market data."""
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys

here = Path(__file__).resolve().parent
root = here.parents[3]
sys.path.insert(0, str(root / "docs/agents/family-research"))
from check_agents import validate_packets  # noqa: E402
from save_claude_review import extract  # noqa: E402

for n, packet, turns in ((1, "packet.json", 32), (2, "packet-r2.json", 15)):
    review = here / f"claude-review-r{n}.json"
    check = validate_packets(here / packet, review)
    meta = json.loads((here / f"claude-verifier-run-r{n}.json").read_text(encoding="utf-8"))
    assert meta["status"] == "completed" and meta["readOnly"] is True and meta["readOnlyViolation"] is False
    assert meta["model"] == "claude-opus-5-5" and meta["effort"] == "high" and meta["numTurns"] == turns
    assert meta["sessionId"] == "6286b6c6-1a92-432c-8e4c-aad5d79a4a77"
    source = Path(meta["relay_result"])
    if source.exists():                      # the relay output lives in a temporary folder
        raw = json.loads(source.read_text(encoding="utf-8"))
        assert raw["exitCode"] == 0 and raw["toolSurface"] == ["Read", "Glob", "Grep"]
        assert (here / f"CLAUDE_REVIEW_R{n}.md").read_text(encoding="utf-8") == extract(raw["finalMessage"], "REVIEW_MD")
        assert json.loads(review.read_text(encoding="utf-8")) == json.loads(extract(raw["finalMessage"], "REVIEW_JSON"))
        source_note = "verbatim against relay result"
    else:
        source_note = "relay temp result no longer present; verbatim check skipped"
    verdicts = [f["verdict"] for f in json.loads(review.read_text(encoding="utf-8"))["families"]]
    print(f"R{n}: {check['families']} families bound to {check['proposal_sha256'][:12]}; {source_note}; {verdicts}")

expected = {
    "PROPOSAL.md": "3d012d8baa51b5b2e7992f8791674ee4a3eb8fbda9a301dba7a03804cb448bfa",
    "PROPOSAL-R2.md": "dc49caa4695d4409bdbac82a5efd6af23e07bc8d9158712c1ba57fc2f15a5fd9",
    "derivation-results.json": "a806dbd34e4dd5f93b14781f212a6b6f3436731c2866f28cc44ba4c542ff3ce3",
    "derivation-episodes.json": "079d5c3fd580e8d4576f225f0eeea45fc5cbb99db5473f873f91bdc8582b2215",
    "cohort-register.json": "788eb8d9a3e8c93b2561dd7ccd4585b6cbdfb84984b7945118d24b5347a1bfc2",
    "boundary-check.json": "e6555764a4c8249d4a25dc7fcadbf01a1f12df35df17fa494d5cd7a4328de5ab",
}
for name, digest in expected.items():
    assert sha256((here / name).read_bytes()).hexdigest() == digest, name

register = json.loads((here / "cohort-register.json").read_text(encoding="utf-8"))["cohorts"]
t1, c1 = set(register["T1_NIFTY_transfer"]), set(register["C1_NIFTY_sealed_confirmation"])
assert len(t1) == len(c1) == 52 and not t1 & c1 and not (t1 | c1) & set(register["D0_NIFTY_derivation"])
assert "2026-11-23" not in t1 | c1 and len(register["S1_SENSEX_replication"]) == 63
episodes = json.loads((here / "derivation-episodes.json").read_text(encoding="utf-8"))["dates"]
flat = [e for v in episodes.values() for e in v["episodes"]]
assert (len(flat), sum(e["return"] is not None for e in flat), sum(bool(e.get("counter_day")) for e in flat)) == (692, 490, 213)

missing = [(f.name, t) for f in here.glob("*.md") for t in re.findall(r"\]\(([^)]+)\)", f.read_text(encoding="utf-8"))
           if "://" not in t and not t.startswith("#") and not (f.parent / t.split("#")[0].strip("<>")).exists()]
assert not missing, missing

if "--committed" in sys.argv:
    files = [p for p in sorted(here.iterdir()) if p.is_file()]
    for p in files:
        rel = p.relative_to(root).as_posix()
        assert subprocess.check_output(["git", "show", f"HEAD:{rel}"], cwd=root) == p.read_bytes(), rel
    assert not subprocess.check_output(["git", "diff", "--cached", "--name-only"], cwd=root).strip()
    print(f"{len(files)} plan files: committed Git blobs equal the worktree; index empty")
print("Hashes, cohort register, witness counts and local links verified; no market or profit claim")
