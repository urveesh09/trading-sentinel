"""Seal or read-only validate the review, receipts and proposal registry."""
from hashlib import sha256
from pathlib import Path
from urllib.parse import unquote
import argparse
import json
import re

HERE=Path(__file__).resolve().parent
MANIFEST=HERE/"MANIFEST44.json"


def sha(p): return sha256(p.read_bytes()).hexdigest()


def validate():
    registry=json.loads((HERE/"families44.json").read_text(encoding="utf-8"))
    assert registry["status"]=="PROPOSAL_NOT_SCORED" and registry["new_trading_policies_scored"]==0
    assert [f["id"] for f in registry["families"]]==[f"EN{n}" for n in range(486,501)]
    cells=[c for f in registry["families"] for c in f["cells"]]
    assert len(cells)==len({c["id"] for c in cells})==registry["maximum_primary_contrasts"]==45
    assert all(len(f["cells"])==3 for f in registry["families"])
    spec=(HERE/"FAMILIES44.md").read_text(encoding="utf-8")
    assert all(f"## EN{n} " in spec for n in range(486,501))
    review=json.loads((HERE/"review44.json").read_text())
    native=json.loads((HERE/"native-check44.json").read_text())
    assert review["native_schema"]["positive_volume_exact_matches"]==native["matched_observations"]==20
    assert native["unique_contract_action_clocks"]==8 and len(native["dates"])==3
    assert sha(HERE/"native-matches44.json")==native["matched_receipt_sha256"]
    links=0
    for path in HERE.glob("*.md"):
        for raw in re.findall(r"\]\(([^)]+)\)",path.read_text(encoding="utf-8")):
            target=unquote(raw.split("#")[0].strip("<>"))
            if not target or "://" in target: continue
            assert (path.parent/target).exists(),(path.name,target)
            links+=1
    if MANIFEST.exists():
        saved=json.loads(MANIFEST.read_text())
        assert set(saved["files"])=={p.name for p in HERE.iterdir() if p.is_file() and p!=MANIFEST}
        for name,h in saved["files"].items(): assert sha(HERE/name)==h,name
    print(f"15 families; maximum 45 primary contrasts; {links} local links; twenty recovered matches consistent; sealed hashes checked when present")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--seal",action="store_true")
    args=parser.parse_args()
    if args.seal:
        assert not MANIFEST.exists()
        validate()
        MANIFEST.write_text(json.dumps(dict(baseline="4f109aea",scope="DEV_REVIEW_AND_PROPOSAL_NO_CANDIDATE_SCORE",
            files={p.name:sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p!=MANIFEST}),indent=2)+"\n",
            encoding="utf-8",newline="\n")
    validate()
