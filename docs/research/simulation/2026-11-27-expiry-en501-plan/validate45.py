"""Validate this review/proposal without scoring or changing prior research."""
import hashlib
import json
from pathlib import Path
import re
import sys

from registry45 import registry

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    declared = json.loads((HERE / "families45.json").read_text(encoding="utf-8"))
    assert declared == registry()
    assert len(declared["families"]) == 15
    assert sum(len(r["cells"]) for r in declared["families"]) == 45
    assert all(r["state"] == "PROPOSED_NOT_RUN" for r in declared["families"])
    note = json.loads((HERE / "review45.json").read_text(encoding="utf-8"))
    for name, expected in note["independently_reopened_inputs"].items():
        assert sha(ROOT / name) == expected, name
    links = []
    for path in sorted(HERE.glob("*.md")):
        for match in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if "://" in match or match.startswith("#"):
                continue
            target = (path.parent / match.split("#")[0]).resolve()
            assert target.exists(), (path.name, match)
            links.append(match)
    assert not any(v["campaign_threshold_attainable"] for v in note["gate_capacity"].values())
    manifest_path = HERE / "MANIFEST45.json"
    payload = {p.name: sha(p) for p in sorted(HERE.iterdir())
               if p.is_file() and p.name != manifest_path.name}
    if manifest_path.exists():
        assert json.loads(manifest_path.read_text(encoding="utf-8"))["files"] == payload
    elif "--seal" in sys.argv:
        manifest_path.write_text(json.dumps(dict(files=payload, baseline="4a27b175",
            kind="REVIEW_AND_CONDITIONAL_PROPOSAL", strategies_scored=0),
            sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        raise ValueError("Manifest absent: seal only after review is complete")
    print(f"15 families; 45 maximum contrasts; {len(links)} local links; {len(payload)} payload hashes; no strategy score")


if __name__ == "__main__":
    verify()
