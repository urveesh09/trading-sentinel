"""EN594-603 shared contracts: admitted roster, isolated Production signal and its window clones."""
import ast
from collections import namedtuple
from datetime import datetime, timedelta
import hashlib
import math
from pathlib import Path
import sys
from typing import Optional

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
ROOT = HERE.parents[3]
EN584 = SIM / "2026-11-29-expiry-en584"
PROD = ROOT.with_name("Production_Trading-sentinel") / "python-engine" / "expiry_e02.py"
PROD_SHA = "fcc24174ecf7746ea55aad6a2ef1e78bf24eed1089220a61d591a4052420ad47"
LOCAL = HERE / "_local"
for entry in (str(ROOT), str(EN584)):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from docs.research.simulation.expiry_replay.protection import protected  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new  # noqa: E402,F401

# Half-open windows on completed-bar END clocks (minutes after midnight).
WINDOWS = (("0915_0930", 556, 570), ("0930_1200", 570, 720), ("1200_1300", 720, 780),
           ("1300_1430", 780, 870), ("1430_1500", 870, 900), ("1500_CLOSE", 900, 931))
INDICES = ("NIFTY", "SENSEX")
VALIDITY = ("warmup", "bar_gap", "session_boundary", "invalid_bar")
SOFT = ("efficiency", "extension", "pullback", "resume", "futures")


def window_of(clock):
    for name, lo, hi in WINDOWS:
        if lo <= clock < hi:
            return name
    raise ValueError(f"Clock outside the dated minute grid: {clock}")


def source_counts():
    """EN584's admitted roster, bound to the hash EN584 froze."""
    path = EN584 / "source-counts.json"
    sealed = read(EN584 / "benchmark-freeze.json")["files"]["2026-11-29-expiry-en584/source-counts.json"]
    if digest(path) != sealed:
        raise ValueError("EN584 source receipt differs from its freeze")
    out = read(path)["indices"]
    if {i: len(out[i]["dates"]) for i in INDICES} != {"NIFTY": 76, "SENSEX": 63}:
        raise ValueError("Admitted roster changed")
    for index in INDICES:
        for day in out[index]["dates"]:
            if protected(index, day):
                raise PermissionError(f"Protected date in roster: {index} {day}")
    return out


def _functions(window=None):
    """Production's two pure functions; optionally with ONLY the window constants replaced."""
    data = PROD.read_bytes()
    if hashlib.sha256(data).hexdigest() != PROD_SHA:
        raise ValueError("Production source differs from the planned identity")
    parsed = ast.parse(data.decode("utf-8"))
    functions = [node for node in parsed.body
                 if isinstance(node, ast.FunctionDef) and node.name in ("_count", "signal")]
    if sorted(f.name for f in functions) != ["_count", "signal"]:
        raise ValueError("Expected exactly the two pure functions")
    if window is not None:
        low, high = window
        found = 0
        for node in ast.walk(next(f for f in functions if f.name == "signal")):
            if (isinstance(node, ast.Compare) and isinstance(node.left, ast.Constant) and node.left.value == 780
                    and len(node.comparators) == 2 and isinstance(node.comparators[1], ast.Constant)
                    and node.comparators[1].value == 900
                    and [type(op) for op in node.ops] == [ast.LtE, ast.Lt]):
                node.left = ast.Constant(low)
                node.comparators[1] = ast.Constant(high)
                found += 1
        if found != 1:
            raise ValueError("The source must hold exactly one window gate")
        ast.fix_missing_locations(ast.Module(body=functions, type_ignores=[]))
    module = ast.Module(body=functions, type_ignores=[])
    scope = dict(Optional=Optional, math=math, datetime=datetime, timedelta=timedelta,
                 Reading=namedtuple("Reading", "direction spot atr minute efficiency"))
    exec(compile(module, str(PROD), "exec"), scope)
    identity = hashlib.sha256("".join(ast.dump(f) for f in functions).encode()).hexdigest()
    return scope["signal"], identity


def pure_signal():
    return _functions()


def cloned_signal(low, high):
    """A separately identified window amendment of the same predicate math."""
    return _functions((low, high))


def bars_of(tape):
    return [dict(end=tape.now[i].isoformat(), s=tape.x[i].tolist(), f=tape.f[i].tolist()) for i in range(tape.n)]


def verdict(signal, bars, i):
    """(first refusal or 'passed', Reading|None) for the clock at bar i."""
    diag = {}
    reading = signal(bars[max(0, i - 11):i + 1], diag)
    (reason, count), = diag["signal"].items()
    assert count == 1
    return reason, reading


def episodes(events):
    """EN584 group(): consecutive-minute same-side cues count once. events: [(minute, side)]."""
    total, previous = 0, None
    for clock, side in sorted(events):
        total += previous != (clock - 1, side)
        previous = clock, side
    return total
