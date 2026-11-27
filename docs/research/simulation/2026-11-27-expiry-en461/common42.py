"""Content-addressed inputs and run receipts for isolated expiry research."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("2026-11-27-expiry-en446")
PROPOSAL = HERE.with_name(HERE.name + "-plan")
LOCAL = HERE / "_local"
OUT = LOCAL / "receipts"
sys.path.insert(0, str(OLD))
import common41 as old
from common41 import A, ARMS, F, R, ROOT, committed_hashes, digest, path_hashes, sha, tapes
from core40 import books

GRID = R.read(PROPOSAL / "grid42.json")["families"]
CELLS = {family["id"]: family["cells"] for family in GRID}
BASE_INPUTS = ("learn-freeze.json", "learn-index.json", "deterministic-freeze.json",
               "deterministic-index.json", "verification.json", "components-verification.json")


def archive_check():
    receipts = {}
    for filename, key in (("verification.json", "files"), ("components-verification.json", "file_hashes")):
        meta = R.read(OLD / filename)
        archive = OLD / "_local" / meta["archive"]
        assert sha(archive) == meta["sha256"], archive
        mapped = meta[key]
        with ZipFile(archive) as z:
            assert set(z.namelist()) == {h + ".json.gz" for h in mapped.values()}
            for name in z.namelist():
                data = z.read(name)
                assert hashlib.sha256(data).hexdigest() == name.split(".")[0]
                json.loads(gzip.decompress(data))
        receipts[archive.name] = dict(names=len(mapped), members=len(set(mapped.values())), sha256=meta["sha256"])
    return receipts


def freeze(stage, names, spec, counts):
    path = HERE / f"{stage}-freeze.json"
    assert not path.exists(), path
    manifest = PROPOSAL / "MANIFEST42.json"
    upstream = R.read(OLD / "learn-freeze.json")["files"] | R.read(OLD / "deterministic-freeze.json")["files"]
    proposal = path_hashes(PROPOSAL / n for n in R.read(manifest)["files"])
    assert list(proposal.values()) == list(R.read(manifest)["files"].values())
    files = path_hashes([HERE / "common42.py", *(HERE / n for n in names), manifest,
                         *(OLD / n for n in BASE_INPUTS)]) | upstream | proposal
    R.atomic(path, dict(spec=spec, counts=counts, files=files, tapes=old.parent(),
                        python=sys.version, arms=F.C.ARMS, mandates=A.MANDATES,
                        tariff="NORMALIZED_M; dated tariff/lot not established"))


def guard(stage):
    path = HERE / f"{stage}-freeze.json"
    config = R.read(path)
    committed_hashes(config["files"] | path_hashes([path]))
    assert config["tapes"] == old.parent()
    OUT.mkdir(parents=True, exist_ok=True)
    return config


def record(stage, key, payload):
    path = OUT / f"{stage}-{digest(key)[:24]}.json.gz"
    if not path.exists():
        R.atomic(path, payload)
    else:
        assert R.read(path) == R.clean(payload), path
    return dict(file=path.name, sha256=sha(path))


def prior_lead(u, horizon):
    note = R.read(OLD / "learn-index.json")[f"{u}|CTL450_DIRECT_{horizon}"]
    path = old.OUT / note["file"]
    assert sha(path) == note["sha256"], path
    return R.read(path)
