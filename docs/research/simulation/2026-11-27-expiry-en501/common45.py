"""Commit-bound inputs and durable receipts for EN501–EN515."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
LOCAL = HERE / "_local"
ROUND44 = HERE.with_name("2026-11-27-expiry-en486")
PLAN = HERE.with_name(HERE.name + "-plan")
CADENCE = HERE.with_name("2026-11-27-expiry-en476") / "cadence43.json"
sys.path.insert(0, str(ROUND44))
from common44 import git, read, sha, write


def relative(path):
    return Path(path).relative_to(ROOT).as_posix()


def hash_file(path):
    return git("hash-object", "--", relative(path)).decode().strip()


def freeze(stage, paths, settings):
    files = [Path(__file__), HERE / "PLAN.md", PLAN / "FAMILIES45.md",
             PLAN / "PROTOCOL45.md", PLAN / "families45.json", *paths]
    write(HERE / f"{stage}-freeze.json",
          dict(proposal="da56f407", python=sys.version.split()[0],
               files={relative(p): hash_file(p) for p in files}, settings=settings))


def guard(stage):
    path = HERE / f"{stage}-freeze.json"
    sealed = read(path)
    for name, oid in (sealed["files"] | {relative(path): hash_file(path)}).items():
        if oid != git("rev-parse", f"HEAD:{name}").decode().strip() or oid != hash_file(ROOT / name):
            raise ValueError(f"Freeze mismatch: {name}")
    return sealed["settings"]
