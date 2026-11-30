"""Causal check of both cue builders from raw rows, and of the contract picks. No result is read.

    python -B causal618.py <new-receipt.json>

Each exposed day is rebuilt from its raw source rows with the panel's own builder
(`D4.build`) plus the volatility it attaches. First, the untouched rebuild must
give the panel's cues. Then, at every cue second T, all rows of bars starting at T
or later are (a) removed and (b) replaced by random rows: every cue and class up
to T must be unchanged. Control: replacing the bar that ended at T must change the
cues at T. The money picks use causal615's cut and corrupt check on the money tape.
"""
from contextlib import closing
import random
import sqlite3
import sys

import numpy as np

import causal615
import cues618 as C
import data13
import lab_run
import money618 as M
import study618 as Study
from common618 import HERE, INDICES, STEP
from docs.research.simulation.expiry_replay.workflow import write_new

S = C.S
FIELDS = ("kind", "underlying", "expiry", "strike", "opt", "datetime", "open", "high", "low", "close", "volume")


def raw_rows(index, day):
    """The day's rows as the panel loader would read them, from its sealed source."""
    source = S.M
    source.admission(index, day)
    local_year = index == "NIFTY" and day[:4] in ("2024", "2025")
    path = source.DATA / "_local" / (day[:4] + ".sqlite") if local_year else source.D4.EXPORT
    source.checked(path, source.inputs()[path])
    columns = ", ".join("'NIFTY' AS underlying" if local_year and f == "underlying" else f for f in FIELDS)
    where = "" if local_year else f"underlying='{index}' AND "
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        return conn.execute(f"SELECT {columns} FROM candles WHERE {where}datetime>=? AND datetime<=?"
                            " ORDER BY datetime", (day + " 09:15:00", day + " 15:29:00")).fetchall()


def rebuild(index, day, rows):
    with closing(sqlite3.connect(":memory:")) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute(f"CREATE TABLE candles({', '.join(FIELDS)})")
        conn.executemany(f"INSERT INTO candles VALUES ({', '.join('?' * len(FIELDS))})", rows)
        tape = S.M.D4.build(conn, index, day, S.M.D4._D())
    tape.noise13 = np.full(tape.n, np.nan)
    for i in range(31, tape.n):
        tape.noise13[i] = data13.sigma(tape.f[i - 31:i, 3], 30)
    return tape


def cues_of(tape, settings, step, upto=None):
    history = C.crossings(tape, step)
    found = {"CROSS13": C.cross13(tape, settings),
             "LATTICE": [dict(e, **{"class": C.classify(tape, history, e)}) for e in C.lattice(tape, settings)]}
    return {name: Study.plain([e for e in events if upto is None or e["clock"] <= upto])
            for name, events in found.items()}


def stamp(day, second):
    return f"{day} {second // 3600:02d}:{second % 3600 // 60:02d}:00"


def scrambled(rng, row):
    value = round(row[9] * rng.uniform(.2, 3), 2) if row[9] and row[9] > 0 else round(rng.uniform(1, 500), 2)
    return row[:6] + (value, value, value, value, rng.choice((0, rng.randrange(1, 100000))))


def check_index(index, cues, settings, rng):
    step = STEP[index]
    out = dict(days=0, identical_to_panel=0, cue_seconds=0, cuts=0, corruptions=0,
               control_cues={"CROSS13": 0, "LATTICE": 0}, control_changed={"CROSS13": 0, "LATTICE": 0})
    for day, row in sorted(cues[index].items()):
        rows = raw_rows(index, day)
        full = cues_of(rebuild(index, day, rows), settings, step)
        wanted = {name: row[name] for name in full}
        if full != wanted:
            raise AssertionError(f"The raw rebuild differs from the panel {index} {day}")
        out["days"] += 1
        out["identical_to_panel"] += 1
        for second in sorted({e["clock"] for events in wanted.values() for e in events}):
            at = stamp(day, second)
            before = {n: [e for e in v if e["clock"] <= second] for n, v in wanted.items()}
            cut = [r for r in rows if r[5] < at]
            noisy = [r if r[5] < at else scrambled(rng, r) for r in rows]
            if len(cut) == len(rows):
                raise AssertionError(f"There was nothing after the cue to remove {index} {day} {second}")
            for name, other in (("cut", cut), ("corrupted", noisy)):
                if cues_of(rebuild(index, day, other), settings, step, upto=second) != before:
                    raise AssertionError(f"Later rows changed a cue ({name}) {index} {day} {second}")
            out["cue_seconds"] += 1
            out["cuts"] += 1
            out["corruptions"] += 1
            signal = stamp(day, second - 60)
            moved = [scrambled(rng, r) if r[5] == signal else r for r in rows]
            seen = cues_of(rebuild(index, day, moved), settings, step, upto=second)
            for name, events in wanted.items():
                here = [e for e in events if e["clock"] == second]
                if here:
                    out["control_cues"][name] += 1
                    out["control_changed"][name] += [e for e in seen[name] if e["clock"] == second] != here
    if not all(out["control_changed"].values()):
        raise AssertionError("A control never changed anything " + index)
    return out


def main(target):
    settings, rng = lab_run.cross_settings(), random.Random(618)
    cues = Study.build_cues()
    Study.frozen_cues(cues)
    builders = {}
    for index in INDICES:
        builders[index] = check_index(index, cues, settings, rng)
        print(index, builders[index], flush=True)
    source = M.Source(Study.lists_of(cues))
    picks = {}
    for index in INDICES:
        for arm in ("CROSS13", "INCR"):          # every lattice contract is in one of these two lists
            picks[f"{arm}|{index}"] = causal615.check_list(source, arm, index, rng)
            print(arm, index, picks[f"{arm}|{index}"], flush=True)
    if not all(r["cues_checked"] and r["control_changed"] for r in picks.values()):
        raise AssertionError("A pick check compared nothing, or its control never failed")
    write_new(HERE / target, dict(check="Cut and corrupted rows from the cue second change no cue, class or pick",
                                  cue_builders_from_raw_rows=builders, money_tape_picks=picks,
                                  changed_by_later_rows=0, results_read=False))


if __name__ == "__main__":
    main(sys.argv[1])
