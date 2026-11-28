"""Bind the tested-family commits and retained evidence without duplicating data."""
from pathlib import Path
import sys

from common46 import HERE, ROOT, AMENDMENT, ROUND45, git, oid, read, sha, write

TESTED=("EN516","EN517","EN518","EN519","EN520","EN521","EN523","EN537",
        "EN546","EN547","EN548","EN549","EN550","EN551")
STAGES=("anatomy","reactive","seconds","budget","budget-v2","budget-v3",
        "controls","expression","second-exit","distinct")

def commit(path):
    value=git("log","-1","--format=%H","--",path.relative_to(ROOT).as_posix()).decode().strip()
    if len(value)!=40:
        raise ValueError(f"No verified commit for {path}")
    return value

def build():
    dispositions=read(HERE/"dispositions46.json")
    registry=read(AMENDMENT/"families47.json")
    expected={row["id"] for row in registry["families"]}
    assert expected==dispositions.keys() and len(expected)==37
    assert {"DIAGNOSTIC","SCOPED_REPLAY","SCOPED_PILOT"}=={dispositions[id]["status"] for id in TESTED}
    assert all(id in TESTED or r["status"] not in ("DIAGNOSTIC","SCOPED_REPLAY","SCOPED_PILOT")
               for id,r in dispositions.items())
    families={p:dict(dispositions[p],result_commit=commit(HERE/f"{p}.md") if p in TESTED else None)
              for p in sorted(dispositions)}
    assert len({families[p]["result_commit"] for p in TESTED})==len(TESTED)
    raw={}
    for index in ("NIFTY","SENSEX"):
        file=HERE/"_local"/f"budget-{index}.json"
        raw[index]=sha(file)
        assert raw[index]==read(HERE/f"budget-{index}-summary.json")["raw_sha256"]
    artifacts=sorted(p for p in HERE.iterdir() if p.is_file() and p.name!="delivery46.json")
    return dict(study="EN516-552", test_commit_count=len(TESTED), families=families,
                proposal_contrast_max=sum(len(z["contrasts"]) for z in registry["families"]),
                stage_commits={stage:commit(HERE/f"{stage}-freeze.json") for stage in STAGES},
                raw_budget_sha256=raw, files={p.name:oid(p) for p in artifacts},
                prior_delivery_file_sha256=sha(ROUND45/"delivery45.json"),
                installed_agent_sha256=sha(ROOT/".codex/agents/family-tester.toml"),
                reserved_not_scored=["NIFTY|2026-11-23","SENSEX|2026-11-19"],
                prospective_nominees=[],production_edit=False, runtime_edit=False, pushed=False, deployed=False)

if __name__=="__main__":
    delivery=HERE/"delivery46.json"
    result=build()
    if sys.argv[1]=="build":
        write(delivery,result)
    elif sys.argv[1]=="verify":
        assert result==read(delivery)
        for name,h in result["files"].items():
            file=(HERE/name).relative_to(ROOT).as_posix()
            assert git("rev-parse",f"HEAD:{file}").decode().strip()==h
        assert git("rev-parse",f"HEAD:{delivery.relative_to(ROOT).as_posix()}").decode().strip()==oid(delivery)
    else:
        raise ValueError(sys.argv[1])
    print({k:result[k] for k in ("study","test_commit_count","proposal_contrast_max")})
