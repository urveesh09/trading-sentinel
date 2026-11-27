"""Bind all registered contrasts, accepted family commits and delivered files."""
from collections import Counter
import sys

from common43 import HERE, PROPOSAL, ROOT, R, committed_hashes, git, sha, write_once
from verify43 import ARCHIVE, final

STATUS = {
    "EN476": ("NORMALIZED_REFERENCE","EXCHANGE_CHARGE_PROXY","DATED_LOT_PROXY","COMBINED_M_PROXY"),
    "EN477": ("SYNTHETIC","SYNTHETIC","SYNTHETIC","SYNTHETIC"),
    "EN478": ("MATCHED_M","MATCHED_M","MATCHED_M","MATCHED_M"),
    "EN479": ("GATE_DIAGNOSTIC","GATE_DIAGNOSTIC","GATE_DIAGNOSTIC","GATE_DIAGNOSTIC"),
    "EN480": ("DATA_BLOCKED",)*4,
    "EN481": ("DATA_BLOCKED",)*4,
    "EN482": ("DATA_BLOCKED",)*4,
    "EN483": ("DATA_BLOCKED",)*4,
    "EN484": ("PREREQUISITE_BLOCKED",)*4,
    "EN485": ("MODELED_REFERENCE","PREREQUISITE_BLOCKED","PREREQUISITE_BLOCKED","PREREQUISITE_BLOCKED"),
}
RECEIPTS = {
    "EN476": ("economics-coverage43.json","sources43.json"),
    "EN477": ("pipeline43.json",),
    "EN478": ("cross-NIFTY.json","cross-SENSEX.json"),
    "EN479": ("gate-power43.json","gate-history43.json"),
    "EN480": ("received43.json","native-support43.json"),
    "EN481": ("received43.json",),
    "EN482": ("received43.json",),
    "EN483": ("received43.json",),
    "EN484": ("EN482.md","EN483.md"),
    "EN485": ("EN476.md","EN478.md","EN480.md"),
}


def build():
    verification=final()
    families={}
    all_status=[]
    registry=R.read(PROPOSAL/"families43.json")
    for family in registry["families"]:
        key=family["id"]
        name=key+".md"
        found=git("log","--format=%H","--grep=^research: record "+key+" ")
        matches=found.decode().splitlines()
        assert len(matches)==1,(key,matches)
        commit=matches[0]
        path=(HERE/name).relative_to(ROOT).as_posix()
        assert git("show",commit+":"+path)==(HERE/name).read_bytes()
        cells={cell["id"]:status for cell,status in zip(family["cells"],STATUS[key],strict=True)}
        all_status.extend(cells.values())
        families[key]=dict(result_commit=commit,report=name,cells=cells,receipts=RECEIPTS[key])
    assert len(families)==10 and len(all_status)==registry["maximum_primary_contrasts"]==40
    files={p.relative_to(ROOT).as_posix():sha(p) for p in HERE.iterdir()
           if p.is_file() and p.name!="delivery43.json"}
    write_once(HERE/"delivery43.json",dict(families=families,status_counts=dict(Counter(all_status)),
        files=files,archive=verification["archive"]["sha256"],mechanics_tests=41,
        successor=None,prospective_observations=0,pushed=False,deployed=False))


def verify():
    doc=R.read(HERE/"delivery43.json")
    committed_hashes(doc["files"])
    assert doc["archive"]==sha(ARCHIVE)
    assert final()["archive"]["sha256"]==doc["archive"]
    for family,note in doc["families"].items():
        git("merge-base","--is-ancestor",note["result_commit"],"HEAD")
        assert note["report"]==family+".md"
        assert all((HERE/r).is_file() for r in note["receipts"])
    print(len(doc["families"]),"family commits;",sum(doc["status_counts"].values()),
          "registered contrasts;",len(doc["files"]),"committed file hashes")


if __name__=="__main__":
    {"build":build,"verify":verify}[sys.argv[1]]()
