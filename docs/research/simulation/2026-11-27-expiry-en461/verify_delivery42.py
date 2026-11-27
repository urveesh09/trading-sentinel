"""Bind and verify the compact, restorable EN461–EN475 delivery."""
import gzip
import hashlib
import json
from zipfile import ZipFile

from common42 import CELLS, HERE, LOCAL, R, ROOT, committed_hashes, sha
from common41 import git

MANIFEST=HERE/"delivery42.json"
TIERS={**{n:"HISTORICAL_REPLAY" for n in (461,462,463,464,465,466,467,473)},
       **{n:"DATA_BLOCKED" for n in (468,469,470,471)},
       472:"PARTIAL_NATIVE",474:"PENDING_FRESH_EVIDENCE"}


def assemble():
    assert not MANIFEST.exists()
    entries={}
    for n in range(461,476):
        family=f"EN{n}"
        commits=git("log","--format=%H","--grep=^research: record "+family+" ","3992bf60..HEAD").decode().splitlines()
        assert len(commits)==1,(family,commits)
        tiers=[TIERS[n]]*4 if n!=475 else ["EXACT_REFERENCE"]+["PREREQUISITE_NOT_MET"]*3
        entries[family]=dict(commit=commits[0],receipt=family+".md",
                             variants={r["id"]:tier for r,tier in zip(CELLS[family],tiers,strict=True)})
    files={}
    for p in HERE.iterdir():
        if p.is_file():
            files[p.relative_to(ROOT).as_posix()]=sha(p)
    assert len(entries)==15 and sum(len(z["variants"]) for z in entries.values())==60
    R.atomic(MANIFEST,dict(parent="3992bf60",families=entries,files=files,status="DEV_HISTORICAL_RESEARCH",
                            qualification="NO_CANDIDATE_NOMINATED",prospective_observations=0,deployed=False,pushed=False))


def verify():
    d=R.read(MANIFEST)
    committed_hashes(d["files"] | {MANIFEST.relative_to(ROOT).as_posix():sha(MANIFEST)})
    assert len({r["commit"] for r in d["families"].values()})==15
    for n,r in d["families"].items():
        assert set(r["variants"])=={c["id"] for c in CELLS[n]}
        git("cat-file","-e",r["commit"]+":"+str((HERE/r["receipt"]).relative_to(ROOT).as_posix()))
    for freeze in sorted(HERE.glob("*-freeze.json")):
        committed_hashes(R.read(freeze)["files"])
    audit=R.read(HERE/"verification42.json")
    archive=LOCAL/audit["archive"]
    assert sha(archive)==audit["sha256"]
    hashes={h+".json.gz" for h in audit["file_hashes"].values()}
    with ZipFile(archive) as z:
        assert set(z.namelist())==hashes
        for n in sorted(hashes):
            raw=z.read(n)
            assert hashlib.sha256(raw).hexdigest()==n.split(".")[0]
            json.loads(gzip.decompress(raw))
    print(len(d["families"]),"family commits, 60 cells,",len(d["files"]),"files,",len(hashes),"archived members verified")


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("assemble","verify"))
    (assemble if p.parse_args().phase=="assemble" else verify)()
