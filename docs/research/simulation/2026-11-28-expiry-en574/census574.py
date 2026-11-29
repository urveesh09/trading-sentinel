"""EN574 availability census. No probe, day direction or forward move is computed.

D0, T1 and SX are read through the engine's parity tape, and each result is
compared with the frozen cohort register. C1 is never opened: its rows come from
the committed session register's counts.

    python -B census574.py <out.json>
"""
from collections import Counter
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]), str(HERE)]

from sessions574 import COHORTS, PLAN, REGISTER, manifests  # noqa: E402
from docs.research.simulation.expiry_replay.cp_underlying import ParityBarTape, ParitySession  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new  # noqa: E402

HALF_STEP = {"NIFTY": 25, "SENSEX": 50}


def tape_row(key, path, planned):
    tape = ParityBarTape(ParitySession.read(path))
    coverage, spec = tape.coverage(), tape.spec
    parity = coverage["parity"]
    legs = [tape.raw[tape.parity[side]] for side in ("ce", "pe")]
    minute_rows = sum(12 * 3600 + 49 * 60 <= bar.start <= 15 * 3600 + 14 * 60 for bar in tape.raw[tape.minute])
    found = dict(lot=spec.lot_units, tick=spec.tick_paise, option_series=len(tape.options),
                 complete_strikes=parity["eligible_strikes"], minute_index_rows_1249_1514=minute_rows,
                 weaker_leg_rows_1300_1500=min(sum(13 * 3600 <= b.start < 15 * 3600 for b in leg) for leg in legs),
                 both_legs_have_1513_1514_rows=all(
                     any(15 * 3600 + 13 * 60 <= b.start < 15 * 3600 + 15 * 60 for b in leg) for leg in legs))
    differences = {name: dict(register=planned[name], tape=value)
                   for name, value in found.items() if planned[name] != value}
    gap = abs(parity["strike"] - parity["open"])
    if gap > HALF_STEP[spec.underlying]:
        differences["strike_within_half_step_of_open"] = dict(register=True, tape=False, gap=gap)
    return found | dict(
        strike=parity["strike"], open_paise=parity["open_paise"], strike_gap_points=round(gap, 2),
        u_seconds=parity["underlying_seconds"], entry_seconds=parity["entry_seconds"],
        u_share=parity["underlying_seconds"] / parity["entry_seconds"], period=planned["period"],
        last_leg_row_start=min(leg[-1].start for leg in legs),
        option_series_with_tail=coverage["option_series_with_tail"]), differences


def cohort_summary(rows):
    shares = [r["u_share"] for r in rows.values()]
    return dict(dates=len(rows), u_share_median=median(shares), u_share_min=min(shares),
                dates_at_least_80pct=sum(s >= 0.80 for s in shares),
                lots=dict(Counter(str(r["lot"]) for r in rows.values())),
                periods=dict(Counter(r["period"] for r in rows.values())),
                minute_index_rows_min=min(r["minute_index_rows_1249_1514"] for r in rows.values()),
                no_u_between_13_and_15={d: dict(last_leg_row_start=r["last_leg_row_start"])
                                        for d, r in rows.items() if r["u_seconds"] == 0})


def run():
    planned = read(PLAN / "cohort-register.json")["sessions"]
    sealed = read(REGISTER)["sessions"]
    out, mismatches = {}, {}
    for cohort in ("D0", "T1", "SX"):
        underlying, rows = COHORTS[cohort][0], {}
        for date, path in manifests(cohort):
            key = f"{underlying}-{date}"
            rows[date], differences = tape_row(key, path, planned[key])
            if differences:
                mismatches[key] = differences
        out[cohort] = dict(summary=cohort_summary(rows), dates=rows)
    counts = {key: row for key, row in sealed.items() if row["cohort"] == "C1"}
    for key, row in counts.items():
        series = row["availability"]["option"]["series"]
        if (series, row["lot_units"], row["tick_paise"]) != (
                planned[key]["option_series"], planned[key]["lot"], planned[key]["tick"]):
            mismatches[key] = dict(register=planned[key], counts=row["availability"])
    out["C1"] = dict(
        source="session-register.json counts only; no tape, U, probe or move",
        summary=dict(dates=len(counts), exposure=dict(Counter(r["exposure"] for r in counts.values())),
                     option_series=dict(Counter(str(r["availability"]["option"]["series"])
                                                for r in counts.values())),
                     option_rows_min=min(r["availability"]["option"]["rows"] for r in counts.values()),
                     minute_index_rows_min=min(r["availability"]["index"]["rows"] for r in counts.values())),
        dates={key.split("-", 1)[1]: row["availability"] for key, row in sorted(counts.items())})
    return dict(scope="Availability only; no outcomes", session_register_sha256=digest(REGISTER),
                cohort_register_sha256=digest(PLAN / "cohort-register.json"),
                register_mismatches=mismatches, cohorts=out)


if __name__ == "__main__":
    result = run()
    write_new(Path(sys.argv[1]).resolve(), result)
    for name, row in result["cohorts"].items():
        print(name, row["summary"])
    print("register mismatches", len(result["register_mismatches"]),
          list(result["register_mismatches"].items())[:3])
