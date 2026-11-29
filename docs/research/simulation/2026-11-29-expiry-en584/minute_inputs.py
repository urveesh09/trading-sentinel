"""EN584–589 guarded access to the original minute builders and causal P21 state."""
from collections import deque
from contextlib import closing
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
import sqlite3
import sys
from unittest.mock import patch

import numpy as np

from docs.research.simulation.expiry_replay.protection import allow_session, protected
from docs.research.simulation.expiry_replay.workflow import digest, read

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
OLD = SIM / "2026-11-28-expiry-en516"
ECON = SIM / "2026-11-27-expiry-en476"
COVERAGE = ECON / "economics-coverage43.json"
sys.path.insert(0, str(OLD))
import budget46 as B
import data8
import data13
import data15
import families10
import families14
import prep7
import signals9 as S9

E = B.E
D4 = data8.L7.L5.D4
DATA = SIM / "2026-11-03-expiry-e02"


@lru_cache(maxsize=1)
def roster():
    return read(COVERAGE)["days"]


def admission(index, day, *, dated=False):
    allow_session(SimpleNamespace(underlying=index, date=day, exposure="EXPOSED"))
    row = roster().get(index, {}).get(day)
    if row is None or (dated and row["tariff_component_proxy"] is None):
        raise PermissionError(f"Input has no registered exposed minute evidence: {index} {day}")
    return row


@lru_cache(maxsize=1)
def inputs():
    return {
        (DATA / "_local/2024.sqlite"): read(DATA / "dataset.json")["years"]["2024"]["sha256"],
        (DATA / "_local/2025.sqlite"): read(DATA / "dataset.json")["years"]["2025"]["sha256"],
        D4.EXPORT: read(D4.BINDING)["export_sha256"],
    }


@lru_cache(maxsize=None)
def checked(path, expected=None):
    value = digest(path)
    if expected and value != expected:
        raise ValueError(f"Sealed source differs: {path.name}")
    return value


def session(index, day):
    row = admission(index, day)
    local_year = index == "NIFTY" and day[:4] in ("2024", "2025")
    path = DATA / "_local" / (day[:4] + ".sqlite") if local_year else D4.EXPORT
    checked(path, inputs()[path])
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        if local_year:
            conn.execute("CREATE TEMP VIEW candles AS SELECT *, 'NIFTY' AS underlying FROM main.candles")
        tape = D4.build(conn, index, day, D4._D())
    data15.attach(tape)
    if E.A.run37.tape_receipt(tape)["sha256"] != row["symbol_hash"]:
        raise ValueError(f"Minute tape does not match EN476 input: {index} {day}")
    return tape


def state(tape, threshold):
    index, day = tape.und, tape.day
    tape.e03 = S9.e03_dirs(tape, data8.L7.E03_ENV)
    tape.e032 = S9.e03_dirs(tape, data8.L7.E032)
    key = families10.F9.skey(S9.REF_REP)
    series = np.full(tape.n, np.nan)
    if index == "NIFTY":
        path = prep7.SEALED[day[:4]]
        data8.attach(tape, data8.Source(path, True, checked(path)))
        tape.frame8 = {"components": data8.oi_series(tape)}
        series = S9.rep_series(tape, S9.REF_REP)
    tape.S9, tape.q9 = {key: series}, {"REF": threshold}
    tape.sig11 = {"B0": families10.en87_dirs(tape), "B1": families10.e03w(tape, 870)}
    data13.attach(tape)
    from round14 import prefix14
    tape.base14 = dict(N=prefix14.signal_for_prefix(tape, families14.native()),
                       S=tape.base13["S"], T=tape.base13.get("T", np.zeros(tape.n, np.int8)),
                       B1=tape.base13["B1"])
    for level in (14, 16, 17):
        setattr(tape, f"cache{level}", {})
    return series


def panels(index):
    # Any unknown previous session could have entered the old last-20-covered
    # threshold. Recover it only once 20 actually covered observations follow
    # the most recent seal, without loading its rows or the whole-book pickle.
    history = S9.Threshold(20, 80)
    unknown = deque([True] * 20, maxlen=20)
    data8.L7.L5.install()
    for day, row in sorted(roster()[index].items()):
        if protected(index, day) or day < "2024-01-01":
            unknown.append(True)
            continue
        tape = session(index, day)
        certain = index == "SENSEX" or not any(unknown)
        threshold = history.value() if certain and index == "NIFTY" else np.nan
        values = state(tape, threshold)
        if index == "NIFTY" and history.update(tape, values):
            unknown.append(False)
        if row["tariff_component_proxy"] is not None:
            sp = E.spec_for(tape, "DATED", "DATED_PROXY")
            if sp is None:
                raise ValueError(f"Missing registered dated spec: {index} {day}")
            fallback = not (index == "SENSEX" or np.isfinite(threshold))
            yield tape, sp, not fallback


def raw_plans(tape, spec):
    return B.thesis(tape, spec)


def branch(tape, plan):
    sleeve = plan["meta"].get("sleeve15")
    if tape.und == "NIFTY" and (sleeve, plan["tag"]) in (("EARLY", "S"), ("LATE", "N_LATE")):
        return sleeve
    if tape.und == "SENSEX" and sleeve is None and plan["tag"] == "CROSS":
        return "CROSS"
    raise ValueError(f"Unexpected P21 branch: {tape.und} {plan['tag']} {sleeve}")
