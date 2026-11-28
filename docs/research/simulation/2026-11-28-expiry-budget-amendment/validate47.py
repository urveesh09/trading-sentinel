"""Verify the owner amendment without changing old evidence or scoring policies."""
import hashlib
import json
from pathlib import Path
import re
import sys

from registry47 import registry

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def main():
    spec=json.loads((HERE/"families47.json").read_text(encoding="utf-8"))
    assert spec==registry()
    assert len(spec["families"])==37
    assert sum(len(f["contrasts"]) for f in spec["families"])==111
    assert spec["candidate"]["fixed_ticket_cap_paise"] is None
    assert spec["candidate"]["permanent_wallet_floor_paise"] is None
    assert spec["new_strategies_scored"]==0
    note=json.loads((HERE/"inventory47.json").read_text(encoding="utf-8"))
    assert len(note["request_complete_expiry_cases"])==6
    assert len(note["partial_expiry_cases"])==2
    for snapshot in note["snapshots"]:
        assert sha(ROOT/snapshot["manifest"])==snapshot["manifest_sha256"]
        assert sha(ROOT/snapshot["db"])==snapshot["db_sha256"]
    links=[]
    for doc in HERE.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)",doc.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("#"):
                continue
            assert (doc.parent/target.split("#")[0]).resolve().exists(),(doc.name,target)
            links.append(target)
    manifest=HERE/"MANIFEST47.json"
    payload={p.name:sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p!=manifest}
    if manifest.exists():
        assert json.loads(manifest.read_text(encoding="utf-8"))["files"]==payload
    elif "--seal" in sys.argv:
        manifest.write_text(json.dumps(dict(baseline="c67cefae",kind="OWNER_CAPITAL_AND_S_DATA_AMENDMENT",
            new_strategies_scored=0,files=payload),sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
    else:
        raise ValueError("Manifest absent: seal after review")
    print(f"37 proposed families; 111 maximum contrasts; six S expiry cases; {len(links)} links; {len(payload)} payload hashes verified")


if __name__=="__main__":main()
