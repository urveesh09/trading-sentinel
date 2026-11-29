"""Shared study contracts; retained exposed inputs only, no provider/runtime imports."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
ROOT = HERE.parents[3]
PRE = SIM / "2026-11-29-expiry-en594"
BASE = SIM / "2026-11-29-expiry-en584"
LOCAL = HERE / "_local"
for path in (ROOT, BASE, PRE):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
import common594 as C
import entries594 as E
import minute_inputs as M
import benchmark as B
from table594 import own_signal_scope
from docs.research.simulation.expiry_replay.protection import allow_session
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new
from docs.research.simulation.expiry_replay.bars import BarTape


def admitted(index, day):
    from types import SimpleNamespace
    allow_session(SimpleNamespace(underlying=index, date=day, exposure="EXPOSED"))
    if day not in C.source_counts()[index]["dates"]:
        raise PermissionError(f"Not in the affirmative exposed roster: {index} {day}")


def snapshot_spec(index, day):
    admitted(index, day)
    row = read(BASE / "benchmark-counts.json")[index]["sessions"][day]
    if row["disposition"] != "COVERED":
        raise ValueError("No supported minute expression tape")
    return E.sidecar(index, day, row["database_sha256"], (780, 900))


def make_tape(index, day, extra=0):
    spec = snapshot_spec(index, day)
    return BarTape(replace(spec, tariff=replace(spec.tariff, fixed=spec.tariff.fixed + extra)))


def result(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    write_new(path, value)
    return value


def hash_json(value):
    return sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def scopes():
    return {i: sorted(p["dates"]) for i, p in C.source_counts().items()}


def bound_files():
    files = list(HERE.glob("*.py")) + [HERE / "AMENDMENT_A1.md",
            SIM / "2026-11-29-expiry-en604-plan/PROPOSAL.md", B.COVERAGE]
    files += [BASE / n for n in ("benchmark.py", "benchmark-counts.json", "source-counts.json", "minute_inputs.py")]
    files += [PRE / n for n in ("common594.py", "clock597.py", "table594.py", "entries594.py")]
    files += list((SIM / "expiry_replay").glob("*.py"))
    files += [SIM / "expiry_replay/protected-sessions.json"]
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(set(files))}


def archive_summary(books):
    return E.summary(books)
