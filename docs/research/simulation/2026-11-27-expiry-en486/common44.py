"""Local study identity, commit-bound stages and immutable receipts."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
LOCAL = HERE / "_local"
OLD = HERE.with_name("2026-11-27-expiry-en476")
PROPOSAL = HERE.with_name(HERE.name + "-plan")
START = "200a787a"
SOURCES = ("B", "L", "P21")
ARMS = ("ordinary", "adverse")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    rendered = json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if path.exists():
        if read(path) != json.loads(rendered):
            raise ValueError(f"Receipt already exists with different content: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(rendered, encoding="utf-8", newline="\n")
    temp.replace(path)


def freeze(stage, paths, setup):
    files = [Path(__file__), PROPOSAL / "families44.json", PROPOSAL / "PROTOCOL44.md", *paths]
    hashes = {file.relative_to(ROOT).as_posix(): git("hash-object", str(file)).decode().strip()
              for file in files}
    write(HERE / f"{stage}-freeze.json", dict(proposal=START, python=sys.version, files=hashes, setup=setup))


def guard(stage):
    path = HERE / f"{stage}-freeze.json"
    note = read(path)
    files = note["files"] | {path.relative_to(ROOT).as_posix(): git("hash-object", str(path)).decode().strip()}
    for name, expected in files.items():
        if git("rev-parse", f"HEAD:{name}").decode().strip() != expected:
            raise ValueError(f"Frozen file differs from HEAD: {name}")
        if git("hash-object", str(ROOT / name)).decode().strip() != expected:
            raise ValueError(f"Frozen working file differs from HEAD: {name}")
    return note["setup"]


def ancestors():
    if str(OLD) not in sys.path:
        sys.path.insert(0, str(OLD))
    import common43
    return common43
