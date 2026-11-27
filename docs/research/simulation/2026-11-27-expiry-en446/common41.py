"""Sealed input routing for the Dev-only EN446–EN460 study."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("2026-11-27-expiry-en436")
PROPOSAL = HERE.with_name(HERE.name + "-plan")
LOCAL = HERE / "_local"
ROOT = HERE.parents[3]
sys.path.insert(0, str(OLD))
import forecast40 as F
from core40 import A, R
from run39 import digest

GRID = R.read(PROPOSAL / "grid41.json")["families"]
CELLS = {family["id"]: family["cells"] for family in GRID}
ARMS = ("ordinary", "adverse")
OUT = LOCAL / "receipts"


def sha(path):
    return hashlib.file_digest(path.open("rb"), "sha256").hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def path_hashes(paths):
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}


def committed_hashes(files):
    for name, value in files.items():
        assert sha(ROOT / name) == value, name
        assert hashlib.sha256(git("show", f"HEAD:{name}")).hexdigest() == value, name


def tapes():
    return {(u, t.day): t for u, book in F.C.books().items() for t in book}


def parent():
    from run39 import guard
    guard(F.C.PRIOR / "explicit-exit-freeze.json")
    entry = F.Entry.guard(F.Entry.FREEZE)
    F.Entry.guard(F.FREEZE)
    for name, value in R.read(PROPOSAL / "MANIFEST41.json")["files"].items():
        assert R.sha(PROPOSAL / name) == value, name
    assert A.run37.evidence() == R.read(A.run37.HERE / "phase0.json")["coverage"]
    actual = {u: {t.day: A.run37.tape_receipt(t)["sha256"] for t in rows}
              for u, rows in F.C.books().items()}
    assert entry["tapes"] == actual
    return actual


def freeze(stage, names, specs, counts):
    path = HERE / f"{stage}-freeze.json"
    assert not path.exists()
    sources = [HERE / name for name in names]
    parents = [OLD / name for name in ("entry-freeze-v2.json", "forecast-freeze-v2.json",
                                       "entry-index.json", "forecast-index.json", "parity40.json")]
    parents += [PROPOSAL / "MANIFEST41.json", PROPOSAL / "grid41.json"]
    R.atomic(path, dict(stage=stage, files=path_hashes([HERE / "common41.py", *sources, *parents]),
                        specs=specs, counts=counts, tapes=parent(),
                        python=sys.executable, version=platform.python_version(), arms=F.C.ARMS,
                        mandates=A.MANDATES, label="historical development on exposed dates",
                        no_money_in_preflight=True))


def verify(stage, specs):
    f = R.read(HERE / f"{stage}-freeze.json")
    committed_hashes(f["files"])
    name = (HERE / f"{stage}-freeze.json").relative_to(ROOT).as_posix()
    committed_hashes({name: sha(ROOT / name)})
    assert f["specs"] == R.clean(specs) and f["tapes"] == parent()
    OUT.mkdir(parents=True, exist_ok=True)
    return f


def record(stage, key, payload):
    path = OUT / f"{stage}-{digest(key)[:24]}.json.gz"
    if path.exists():
        assert R.read(path) == R.clean(payload), f"existing immutable receipt differs: {path.name}"
    else:
        R.atomic(path, payload)
    return dict(file=path.name, sha256=sha(path))


def drive(prepare, score):
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "score"))
    args = parser.parse_args()
    (prepare if args.phase == "prepare" else score)()
