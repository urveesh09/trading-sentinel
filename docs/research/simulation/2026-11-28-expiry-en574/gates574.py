"""EN574 minute-stamp gates, both blocking for EN575. No returns are computed.

1. D0 index: native 1 s OHLC over [s, s+60) equals the minute bar stamped s.
2. D0 calibration, then T1 per calendar year: the last positive-volume 1 s close
   of each strike-K leg over [s, s+60) against the archive 1-minute option bar
   stamped s with volume, s from 13:00 to 15:07.

Each is also measured under the end-stamp reading, [s-60, s). The archive is
opened read-only, only for dates in the D0 and T1 rosters.

    python -B gates574.py <out.json>
"""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]), str(HERE)]

from sessions574 import EN564, PLAN, manifests  # noqa: E402
from docs.research.simulation.expiry_replay.cp_underlying import ParityBarTape, ParitySession  # noqa: E402
from docs.research.simulation.expiry_replay.evidence import File, RESERVED  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import read, write_new  # noqa: E402

FIRST, LAST = 13 * 3600, 15 * 3600 + 7 * 60
ONE_TICK = 0.05 + 1e-9


def readonly(path):
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)


def second_of(stamp):
    hour, minute, second = map(int, stamp[11:19].split(":"))
    return hour * 3600 + minute * 60 + second


def sealed_native(key):
    """The EN564 sealed D0 snapshot, after both of its recorded hashes verify."""
    manifest = EN564 / "_local" / "sessions" / f"{key}.json"
    File(manifest, read(EN564 / "session-index.json")[key]).verify()
    database = manifest.with_suffix(".sqlite")
    File(database, read(manifest)["database"]["sha256"]).verify()
    return database


def index_rows(path, day, interval):
    with closing(readonly(path)) as db:
        return {second_of(stamp): tuple(row) for stamp, *row in db.execute(
            "SELECT datetime, open, high, low, close FROM candles WHERE kind='index' AND underlying='NIFTY'"
            " AND interval=? AND datetime BETWEEN ? AND ?", (interval, f"{day} 00:00:00", f"{day} 23:59:59"))}


def index_gate():
    tally = {"stamp_is_start": [0, 0], "stamp_is_end": [0, 0]}
    hours = [0, 0]              # start-stamp reading, minutes stamped 09:15 to 15:29 only
    unequal = []
    for day, path in manifests("D0"):
        seconds = index_rows(sealed_native(f"NIFTY-{day}"), day, "1second")
        for s, minute in index_rows(path.with_suffix(".sqlite"), day, "1minute").items():
            for name, shift in (("stamp_is_start", 0), ("stamp_is_end", -60)):
                window = [seconds[t] for t in range(s + shift, s + shift + 60) if t in seconds]
                if not window:
                    continue
                built = (window[0][0], max(r[1] for r in window), min(r[2] for r in window), window[-1][3])
                same = all(abs(a - b) < 1e-9 for a, b in zip(built, minute))
                tally[name][0] += 1
                tally[name][1] += same
                if name == "stamp_is_start":
                    if 9 * 3600 + 15 * 60 <= s <= 15 * 3600 + 29 * 60:
                        hours[0] += 1
                        hours[1] += same
                    if not same:
                        unequal.append(dict(date=day, minute_start=s, seconds_present=len(window)))
    result = {name: dict(minutes=n, share_all_ohlc_equal=same / n) for name, (n, same) in tally.items()}
    result |= dict(stamp_is_start_0915_to_1529=dict(minutes=hours[0], equal=hours[1]),
                   unequal_start_stamp_minutes=unequal)
    return result | dict(passed=result["stamp_is_start"]["share_all_ohlc_equal"] >= 0.999)


def option_tally(cohort, archive, forbidden, empty):
    """{year: {reading: [leg minutes compared, within one tick]}} for one allowed cohort."""
    out = {}
    for day, path in manifests(cohort):
        if day in forbidden or ("NIFTY", day) in RESERVED:
            raise PermissionError(f"Archive access refused for {day}")
        tape = ParityBarTape(ParitySession.read(path))
        year = out.setdefault(day[:4], {"stamp_is_start": [0, 0], "stamp_is_end": [0, 0]})
        compared = sum(row[0] for row in year.values())
        for side in ("CE", "PE"):
            closes = {bar.start: bar.close for bar in tape.raw[tape.parity[side.lower()]]
                      if bar.volume is not None and bar.volume > 0}
            rows = archive.execute(
                "SELECT datetime, close FROM candles WHERE kind='option' AND underlying='NIFTY' AND expiry=?"
                " AND strike=? AND opt=? AND interval='1minute' AND datetime BETWEEN ? AND ? AND volume>0",
                (day, tape.parity["strike"], side, f"{day} 13:00:00", f"{day} 15:07:00"))
            for stamp, minute_close in rows:
                s = second_of(stamp)
                if not FIRST <= s <= LAST:
                    continue
                for name, shift in (("stamp_is_start", 0), ("stamp_is_end", -60)):
                    last = next((closes[t] for t in range(s + shift + 59, s + shift - 1, -1) if t in closes),
                                None)
                    if last is not None:
                        year[name][0] += 1
                        year[name][1] += abs(last - minute_close) <= ONE_TICK
        if sum(row[0] for row in year.values()) == compared:
            empty.append(day)
    return out


def shares(tally):
    return {name: dict(minutes=n, share_close_within_one_tick=near / n if n else None)
            for name, (n, near) in tally.items()}


def run():
    source = Path(read(EN564 / "roster.json")["source"])
    forbidden = set(read(PLAN / "cohort-register.json")["cohorts"]["C1_NIFTY_sealed_confirmation"])
    first = index_gate()
    with closing(readonly(source)) as archive:
        empty = {"D0": [], "T1": []}
        calibration = option_tally("D0", archive, forbidden, empty["D0"])
        pooled = {name: [sum(year[name][i] for year in calibration.values()) for i in (0, 1)]
                  for name in ("stamp_is_start", "stamp_is_end")}
        transfer = option_tally("T1", archive, forbidden, empty["T1"])
    years = {}
    for year, tally in sorted(transfer.items()):
        row = shares(tally)
        start, end = (row[n]["share_close_within_one_tick"] for n in ("stamp_is_start", "stamp_is_end"))
        years[year] = row | dict(passed=bool(start is not None and end is not None
                                             and start >= 0.60 and start >= 3 * end))
    planner = read(PLAN / "derivation-results.json")
    return dict(
        scope="Minute-stamp convention only; no returns. C1 dates were never queried.",
        gate1_d0_index=first,
        gate1_planner=planner["E_minute_stamp_convention"],
        gate2_d0_calibration=shares(pooled), gate2_planner_calibration=planner["E_option_stamp_calibration"],
        gate2_t1_by_year=years, gate2_dates_without_minute_option_bars=empty,
        passed=first["passed"] and set(years) == {"2024", "2025"} and all(r["passed"] for r in years.values()))


if __name__ == "__main__":
    result = run()
    write_new(Path(sys.argv[1]).resolve(), result)
    for name in ("stamp_is_start", "stamp_is_end"):
        a, b = result["gate1_d0_index"][name], result["gate2_d0_calibration"][name]
        print(f"{name}: D0 index {a['minutes']} min equal {a['share_all_ohlc_equal']:.4f} | D0 options"
              f" {b['minutes']} within tick {b['share_close_within_one_tick']:.4f}")
    for year, row in result["gate2_t1_by_year"].items():
        print("T1", year, "start", row["stamp_is_start"], "end", row["stamp_is_end"], "pass", row["passed"])
    print("both gates pass", result["passed"])
