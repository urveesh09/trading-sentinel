"""Read-only proposal validation, optional first manifest seal."""
import hashlib
import json
from pathlib import Path
import re
import sys

from registry46 import registry

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    spec=json.loads((HERE/"families46.json").read_text(encoding="utf-8"))
    assert spec==registry() and len(spec["families"])==30
    assert sum(len(row["contrasts"]) for row in spec["families"])==90
    assert all(row["status"]=="PROPOSED_NOT_RUN" for row in spec["families"])
    note=json.loads((HERE/"review46.json").read_text(encoding="utf-8"))
    assert note["new_strategies_scored"]==0
    for name,fingerprint in note["predecessor_sha256"].items():
        assert sha(ROOT/name)==fingerprint,name
    for name,fingerprint in note["production_source_sha256"].items():
        assert sha(Path(name))==fingerprint,name
    for index,counts in note["production_source_diagnostic"].items():
        assert counts["checks"]==sum(counts["first_failure_or_pass"].values())==120*counts["dates"]
        assert len(counts["pass_dates"])==counts["dates_with_raw_signal"]
        assert sum(sum(day.values()) for day in counts["per_date"].values())==counts["checks"]
    links=[]
    for doc in HERE.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)",doc.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("#"):
                continue
            assert (doc.parent/target.split("#")[0]).resolve().exists(),(doc.name,target)
            links.append(target)
    manifest=HERE/"MANIFEST46.json"
    payload={p.name:sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p!=manifest}
    if manifest.exists():
        assert json.loads(manifest.read_text(encoding="utf-8"))["files"]==payload
    elif "--seal" in sys.argv:
        manifest.write_text(json.dumps(dict(baseline="e43e83d9",kind="REVIEW_AND_PROPOSAL",
            new_strategies_scored=0,files=payload),sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
    else:
        raise ValueError("Manifest absent; first seal only after the package is complete")
    print(f"30 proposed families; 90 maximum contrasts; {len(links)} local links; {len(payload)} payload hashes verified")


if __name__=="__main__":
    main()
