"""EN582 stamp test (a): native 1 s index OHLC against the stored 1-minute index bars.

Rule: amendment A1-R2 G1 with resolution B2. No probe, return or move is computed.

    python -B stamp582.py sx <out.json>    the SENSEX test
    python -B stamp582.py d0 <out.json>    code calibration on NIFTY Day 0

The 1 s rows come from the EN564 sealed snapshots and the minute bars from the
mixed snapshots the scorer reads. Both are hash-checked first.
"""
from contextlib import closing
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EN574 = HERE.parent / "2026-11-28-expiry-en574"
sys.path[:0] = [str(HERE.parents[3]), str(EN574), str(HERE)]

from gates574 import readonly, sealed_native, second_of  # noqa: E402
from sessions574 import REGISTER, manifests  # noqa: E402
from docs.research.simulation.expiry_replay.evidence import File, RESERVED  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new  # noqa: E402

UNDERLYING = {"sx": ("SX", "SENSEX"), "d0": ("D0", "NIFTY")}
SX_NATIVE_DATES = 8
MINIMUM, START_SHARE, END_SHARE, TOLERANCE = 300, 0.999, 0.05, 1e-9
READINGS = (("stamp_is_start", 0), ("stamp_is_end", -60))


def built(seconds, first):
    """OHLC of the 60 one-second rows starting at first..first+59, or None if any is missing."""
    if any(t not in seconds for t in range(first, first + 60)):
        return None
    rows = [seconds[t] for t in range(first, first + 60)]
    return rows[0][0], max(r[1] for r in rows), min(r[2] for r in rows), rows[-1][3]


def tally(seconds, minutes):
    """One date. {reading: [complete minutes compared, all four equal]}."""
    out = {name: [0, 0] for name, _ in READINGS}
    for start, bar in minutes.items():
        for name, shift in READINGS:
            window = built(seconds, start + shift)
            if window is not None:
                out[name][0] += 1
                out[name][1] += all(abs(a - b) < TOLERANCE for a, b in zip(window, bar))
    return out


def incomplete(seconds, minutes):
    """Minute labels holding 1 to 59 one-second rows: reported, never gated."""
    held = {}
    for t in seconds:
        held.setdefault(t // 60 * 60, []).append(t)
    partial = [start for start, found in held.items() if len(found) < 60]
    equal = compared = 0
    for start in partial:
        if start in minutes:
            rows = [seconds[t] for t in sorted(held[start])]
            window = rows[0][0], max(r[1] for r in rows), min(r[2] for r in rows), rows[-1][3]
            compared += 1
            equal += all(abs(a - b) < TOLERANCE for a, b in zip(window, minutes[start]))
    return dict(minute_labels=len(held), incomplete=len(partial), incomplete_with_stored_bar=compared,
                incomplete_all_four_equal=equal)


def decide(start, end):
    """start and end are [compared, equal]."""
    if start[0] < MINIMUM or end[0] < MINIMUM:
        return "STAMP_UNAVAILABLE"
    passed = start[1] / start[0] >= START_SHARE and end[1] / end[0] <= END_SHARE
    return "PASS" if passed else "FAIL"


def index_rows(path, underlying, day, interval):
    with closing(readonly(path)) as db:
        found = db.execute(
            "SELECT datetime, open, high, low, close FROM candles WHERE kind='index' AND underlying=?"
            " AND interval=? AND datetime BETWEEN ? AND ?",
            (underlying, interval, f"{day} 00:00:00", f"{day} 23:59:59")).fetchall()
    rows = {second_of(stamp): tuple(row) for stamp, *row in found}
    if len(rows) != len(found):
        raise ValueError(f"Repeated index clock on {day} {interval}")
    return rows


def run(which):
    cohort, underlying = UNDERLYING[which]
    register = read(REGISTER)["sessions"]
    total = {name: [0, 0] for name, _ in READINGS}
    per_date = {}
    for day, path in manifests(cohort):
        if (underlying, day) in RESERVED:
            raise PermissionError(f"Reserved date {day}")
        key = f"{underlying}-{day}"
        database = path.with_suffix(".sqlite")
        File(database, register[key]["database_sha256"]).verify()
        seconds = index_rows(sealed_native(key), underlying, day, "1second")
        if not seconds:
            continue
        minutes = index_rows(database, underlying, day, "1minute")
        counts = tally(seconds, minutes)
        for name, pair in counts.items():
            total[name] = [a + b for a, b in zip(total[name], pair)]
        per_date[day] = {name: dict(compared=a, all_four_equal=b) for name, (a, b) in counts.items()}
        per_date[day] |= incomplete(seconds, minutes)
    if which == "sx" and len(per_date) != SX_NATIVE_DATES:
        raise ValueError(f"The plan names {SX_NATIVE_DATES} SENSEX dates with a 1 s index; found {len(per_date)}")
    result = decide(total["stamp_is_start"], total["stamp_is_end"])
    return dict(
        test="EN582 stamp test (a)", cohort=cohort, scope="Index aggregation only; no probe, return or move",
        rule=dict(minimum_complete_minutes_each_reading=MINIMUM, start_share_at_least=START_SHARE,
                  end_share_at_most=END_SHARE, tolerance=TOLERANCE),
        pooled={name: dict(compared=a, all_four_equal=b, share=b / a if a else None)
                for name, (a, b) in total.items()},
        incomplete={k: sum(row[k] for row in per_date.values())
                    for k in ("minute_labels", "incomplete", "incomplete_with_stored_bar",
                              "incomplete_all_four_equal")},
        dates_with_one_second_index=len(per_date), per_date=per_date, script_sha256=digest(Path(__file__)),
        result=result, passed=result == "PASS")


if __name__ == "__main__":
    mode, out = sys.argv[1], Path(sys.argv[2]).resolve()
    if out.exists():
        raise FileExistsError(out)
    report = run(mode)
    write_new(out, report)
    print(report["cohort"], "dates", report["dates_with_one_second_index"], "| pooled", report["pooled"])
    print("incomplete (reported only)", report["incomplete"])
    print("result", report["result"])
