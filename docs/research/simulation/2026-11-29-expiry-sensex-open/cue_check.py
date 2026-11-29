"""May E03.2 and P21 cues be filled at the decision minute's open? Cues only.

For each frozen EN584 cue at second T the signal is rebuilt from raw rows whose
bar started before T (and, for NIFTY P21, open-interest rows cut the same way).
The cue must appear with the same side. Control: also hide the bar that ends at T;
the cue must vanish. P21 cues that cannot be rebuilt from rows are ARCHIVE_ONLY.
No price is scored. (CROSS has the same check in EN604's check-cross.json.)

    python -B cue_check.py <new-receipt.json>
"""
from contextlib import closing
import sqlite3
import sys
from pathlib import Path

import numpy as np

import cross_open as O
import minute_inputs as M
import preflight
from docs.research.simulation.expiry_replay.workflow import read, write_new

HERE = Path(__file__).resolve().parent
EN584 = HERE.parent / "2026-11-29-expiry-en584"
SOURCES = ("E03.2_RAW", "P21_ARCHIVED_THESIS")


def truncated(index, day, cut):
    """Rebuild one admitted tape from rows whose bar started before second `cut`."""
    M.admission(index, day)
    local_year = index == "NIFTY" and day[:4] in ("2024", "2025")
    path = M.DATA / "_local" / (day[:4] + ".sqlite") if local_year else M.D4.EXPORT
    M.checked(path, M.inputs()[path])
    stamp = f"{day} {cut // 3600:02d}:{cut % 3600 // 60:02d}:00"
    window = f"datetime>='{day} 09:15:00' AND datetime<'{stamp}'"
    view = (f"SELECT *, 'NIFTY' AS underlying FROM main.candles WHERE {window}" if local_year
            else f"SELECT * FROM main.candles WHERE underlying='{index}' AND {window}")
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("CREATE TEMP VIEW candles AS " + view)
        tape = M.D4.build(conn, index, day, M.D4._D())
    M.data15.attach(tape)
    hidden = np.asarray(tape.minute) * 60 > cut
    if np.isfinite(tape.x[hidden]).any() or np.isfinite(tape.f[hidden]).any() or np.isfinite(tape.q[hidden]).any():
        raise AssertionError("Truncated tape still holds later bars")
    return tape


def e032_side(tape, signal, clock):
    """The production E03.2 verdict at second `clock`, from the bars ending by then."""
    bars = []
    for i, now in enumerate(tape.now):
        bars.append(dict(end=now.isoformat(), s=tape.x[i].tolist(), f=tape.f[i].tolist()))
        if int(tape.minute[i]) * 60 == clock:
            seen = {}
            verdict = signal(bars, seen)
            return int(verdict.direction) if next(iter(seen["signal"])) == "passed" else 0
    return 0


def p21_sides(tape, spec, threshold, cut):
    """Rebuilt P21 plans {second: side}. Open interest is cut like the price rows."""
    original = M.data8.attach

    def cut_open_interest(target, source):
        original(target, source)
        panel = np.array(target.oi8, copy=True)
        panel[np.asarray(target.minute) * 60 > cut] = np.nan
        target.oi8 = panel
        return target

    M.data8.attach = cut_open_interest
    try:
        M.state(tape, threshold)
        return {int(tape.minute[i]) * 60: int(plan["d"]) for i, plan in M.raw_plans(tape, spec).items()}
    finally:
        M.data8.attach = original


def full_walk(index, wanted):
    """One untruncated pass: the dated spec, causal threshold and full-data cues of each date."""
    kept, thresholds = {}, {}
    original = M.state

    def record(tape, threshold):
        thresholds[tape.day] = threshold
        return original(tape, threshold)

    M.state = record
    try:
        for tape, spec, exact in M.panels(index):
            if tape.day in wanted:
                plans = {int(tape.minute[i]) * 60: int(p["d"]) for i, p in M.raw_plans(tape, spec).items()}
                kept[tape.day] = (spec, bool(exact), plans, tape)
    finally:
        M.state = original
    return {day: row + (thresholds[day],) for day, row in kept.items()}


def run():
    counts = read(EN584 / "benchmark-counts.json")
    signal = preflight.isolated_signal()
    rows = []
    for index, panel in counts.items():
        cues = {day: row["clocks"] for day, row in panel["sessions"].items() if any(row["clocks"].values())}
        walked = full_walk(index, set(cues))
        if set(walked) != set(cues):
            raise AssertionError("A cue date is missing from the full walk")
        for day, clocks in sorted(cues.items()):
            spec, exact, plans, full, threshold = walked[day]
            for source in SOURCES:
                for clock, side in clocks[source]:
                    row = dict(index=index, day=day, source=source, clock=clock, side=side)
                    if source == "E03.2_RAW":
                        if e032_side(full, signal, clock) != side:
                            raise AssertionError(f"Full-data E03.2 differs: {index} {day} {clock}")
                        seen = e032_side(truncated(index, day, clock), signal, clock)
                        control = e032_side(truncated(index, day, clock - 60), signal, clock)
                    else:
                        if plans.get(clock) != side:
                            if exact or clock >= 870 * 60:
                                raise AssertionError(f"Rebuildable P21 cue differs: {index} {day} {clock}")
                            rows.append(row | dict(status="ARCHIVE_ONLY"))
                            continue
                        seen = p21_sides(truncated(index, day, clock), spec, threshold, clock).get(clock, 0)
                        early = p21_sides(truncated(index, day, clock - 60), spec, threshold, clock - 60)
                        control = max((abs(v) for k, v in early.items() if k >= clock), default=0)
                    good = seen == side and control == 0
                    rows.append(row | dict(status="PASS" if good else "FAIL", seen=seen, control=control))
        print(index, "cues checked so far", len(rows), flush=True)
    table = {}
    for row in rows:
        cell = table.setdefault(row["index"] + "|" + row["source"], {})
        cell[row["status"]] = cell.get(row["status"], 0) + 1
    return dict(check="Raw-prefix timing of E03.2 and P21 cues; no money", table=table, cues=rows,
                limit="Same data and builders; shows no later row is used, not that bars arrived on time")


if __name__ == "__main__":
    value = run()
    write_new(HERE / sys.argv[1], value)
    print(value["table"])
