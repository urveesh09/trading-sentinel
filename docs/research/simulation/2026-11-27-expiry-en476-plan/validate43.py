"""Seal or read-only validate the review/proposal package."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
from urllib.parse import unquote

HERE=Path(__file__).resolve().parent
MANIFEST=HERE/"MANIFEST43.json"


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def validate():
    g=json.loads((HERE/"families43.json").read_text(encoding="utf-8"))
    assert [f["id"] for f in g["families"]]==[f"EN{n}" for n in range(476,486)]
    assert g["status"]=="PROPOSAL_NOT_SCORED" and g["maximum_primary_contrasts"]==40
    cells=[c for f in g["families"] for c in f["cells"]]
    assert len(cells)==len({c["id"] for c in cells})==40
    assert all(len(f["cells"])==4 for f in g["families"])
    spec=(HERE/"FAMILIES43.md").read_text(encoding="utf-8")
    assert all(f"## EN{n} " in spec for n in range(476,486))
    links=0
    for p in HERE.glob("*.md"):
        content=p.read_text(encoding="utf-8")
        for raw in re.findall(r"\]\(([^)]+)\)",content):
            target=unquote(raw.split("#")[0].strip("<>"))
            if not target or "://" in target:
                continue
            assert (p.parent/target).exists(),(p.name,target)
            links+=1
    if MANIFEST.exists():
        manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
        actual={p.name for p in HERE.iterdir() if p.is_file() and p!=MANIFEST}
        assert actual==set(manifest["files"])
        for name,h in manifest["files"].items():
            assert sha(HERE/name)==h,name
    print(f"10 families; maximum 40 contrasts; {links} local links; package hashes verified when sealed")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--seal",action="store_true")
    args=parser.parse_args()
    if args.seal:
        assert not MANIFEST.exists()
        validate()
        MANIFEST.write_text(json.dumps(dict(baseline="da24b3c1",scope="DEV_REVIEW_AND_PROPOSAL_NO_CANDIDATE_SCORE",
            files={p.name:sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p!=MANIFEST}),indent=2)+"\n",
            encoding="utf-8",newline="\n")
    validate()
