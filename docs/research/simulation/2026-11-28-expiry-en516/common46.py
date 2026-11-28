"""Frozen lineage and immutable offline study outputs."""
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PRODUCTION = ROOT.with_name("Production_Trading-sentinel")
ROUND45 = HERE.with_name("2026-11-27-expiry-en501")
ROUND44 = HERE.with_name("2026-11-27-expiry-en486")
PROPOSAL = HERE.with_name("2026-11-27-expiry-en516-plan")
AMENDMENT = HERE.with_name("2026-11-28-expiry-budget-amendment")
sys.path[:0] = list(map(str,(ROUND45, ROUND44, AMENDMENT, PROPOSAL)))
from common44 import git, read, sha, write

def oid(path):
    return git("hash-object", "--", path.relative_to(ROOT).as_posix()).decode().strip()

def freeze(name, files, settings):
    sources = [Path(__file__), HERE/"PLAN.md", PROPOSAL/"FAMILIES46.md",
               PROPOSAL/"PROTOCOL46.md", AMENDMENT/"AMENDMENT47.md",
               AMENDMENT/"families47.json", ROUND45/"delivery45.json", *files]
    write(HERE/f"{name}-freeze.json",dict(proposal="c67cefae", amendment="3c6da18f",
          python=sys.version.split()[0], dependencies={p.relative_to(ROOT).as_posix():oid(p) for p in sources},
          settings=settings))

def guard(name):
    seal=HERE/f"{name}-freeze.json"
    data=read(seal)
    hashes=data["dependencies"] | {seal.relative_to(ROOT).as_posix():oid(seal)}
    for file, expected in hashes.items():
        if git("rev-parse",f"HEAD:{file}").decode().strip()!=expected or oid(ROOT/file)!=expected:
            raise ValueError(f"Uncommitted or altered freeze input: {file}")
    if data["python"] != sys.version.split()[0]:
        raise ValueError("Frozen Python version differs")
    return data["settings"]

def production_head():
    return subprocess.check_output(["git","-C",str(PRODUCTION),"rev-parse","HEAD"],text=True).strip()
