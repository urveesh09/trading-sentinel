"""Bind family result commits, local audit evidence and frozen inputs."""
from dataclasses import asdict
import sys

from audit49 import verify as financial
from study49 import EXITS, HERE, OPTIONS, ROOT, SOURCES, fees, git, guard, oid, read, write
from quotes46 import receipt

FAMILIES = {
    "EN553": "e14a684e",
    "EN522": "a23e164c",
    "EN524": "1be7d5a2",
    "EN525": "23f670ea",
    "EN527": "2f3ba4f2",
    "EN529": "5999b269",
    "EN536": "0880a7a0",
    "EN538": "699e93b1",
    "EN541": "e7e9a254",
    "EN542": "c7001c4c"
}
FREEZES = {"entry":"7ebbd524","exit":"9538b6c3"}
FINAL = ("CHECKPOINT.md","REPORT.md","attribution.json","compare49.py","witness.json","witness49.py","deliver49.py")

def path_in_git(path):
    return path.relative_to(ROOT).as_posix()

def check_files():
    result={}
    for family, revision in FAMILIES.items():
        commit=git("rev-parse",revision+"^{commit}").decode().strip()
        bound={}
        for name in (family + ".md",family + "-Q.json"):
            file=HERE/name
            expected=oid(file)
            f=path_in_git(file)
            assert git("rev-parse",f"{commit}:{f}").decode().strip()==expected
            assert git("rev-parse",f"HEAD:{f}").decode().strip()==expected
            bound[name]=expected
        result[family]={"commit":commit,"files":bound}
    return result

def manifest():
    settings=OPTIONS | dict(inputs=receipt(),tariff={k:asdict(v) for k,v in fees().items()})
    for stage,rev in FREEZES.items():
        path=HERE/f"{stage}-freeze.json"
        guard(stage,settings)
        assert oid(path)==git("rev-parse",f"{rev}:{path_in_git(path)}").decode().strip()
    families=check_files()
    reconciliation=financial(list(families))
    for k,v in reconciliation.items():
        families[k]["audit"]=v
    return dict(proposal="12922aa4", settings=settings, freezer_commits=FREEZES, families=families,
                summary_files={name:oid(HERE/name) for name in FINAL}, tests={"prior":95,"new":6},
                model_scope="One exposed received-depth expiry. Offline Dev only.")

def main(command):
    path=HERE/"delivery49.json"
    reviewed=manifest()
    if command=="seal":
        write(path,reviewed)
    elif command=="verify":
        assert read(path)==reviewed
        for name in [*FINAL,path.name]:
            source=HERE/name
            assert oid(source)==git("rev-parse",f"HEAD:{path_in_git(source)}").decode().strip()
    else:
        raise ValueError(command)
    print("Verified",len(reviewed["families"]),"family commits and",
          sum(v["audit"]["orders"] for v in reviewed["families"].values()),"order rows")

if __name__=="__main__":
    main(*sys.argv[1:])
