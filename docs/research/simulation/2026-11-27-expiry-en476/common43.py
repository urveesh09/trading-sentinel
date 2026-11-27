"""Bindings and immutable local results for the EN476–EN485 study."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.with_name("2026-11-27-expiry-en461")
PROPOSAL = HERE.with_name(HERE.name + "-plan")
LOCAL = HERE / "_local"
sys.path.insert(0, str(PREVIOUS))
from common42 import A, ARMS, R, ROOT, books, committed_hashes, path_hashes, sha, tapes
from common41 import git

PROPOSAL_COMMIT = "10375456"


def freeze(stage, files, setup, dependencies=()):
    path = HERE / f"{stage}-freeze.json"
    assert not path.exists(), path
    proposal = R.read(PROPOSAL / "MANIFEST43.json")["files"]
    sources = [HERE / "common43.py", *(HERE / f for f in files)]
    for name, value in proposal.items():
        assert sha(PROPOSAL / name) == value, name
    refs = [PREVIOUS / n for n in ("delivery42.json", "verification42.json", "evidence-freeze.json")]
    inherited = R.read(PREVIOUS / "delivery42.json")["files"]
    # The delivery index binds the accepted ancestor. Each runner adds its direct dependencies.
    R.atomic(path, dict(proposal=PROPOSAL_COMMIT, setup=setup,
                        files=path_hashes(sources + refs + list(dependencies) + [PROPOSAL / n for n in proposal]),
                        parent_files=len(inherited), python=sys.version))


def guard(stage):
    path = HERE / f"{stage}-freeze.json"
    frozen = R.read(path)
    committed_hashes(frozen["files"] | path_hashes([path]))
    return frozen["setup"]


def write_once(path, data):
    if path.exists():
        assert R.read(path) == R.clean(data), path
    else:
        R.atomic(path, data)
