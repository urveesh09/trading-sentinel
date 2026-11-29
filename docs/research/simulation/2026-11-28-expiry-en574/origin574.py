"""EN574 probe origin. Day 0 only, exploratory, no orders.

Runs the same source over the native 1 s index closes and matches its breaks to
parity breaks: same side, at most 15 s apart, one to one, nearest first (over all
breaks). Parity counter-day cues split into matched and parity-only; unmatched
native counter-day cues are a third class. All three use the parity date's null
and ATR scale; native-only is also shown against its own. It cannot filter S1.

    python -B origin574.py <out.json>
"""
from collections import Counter
from pathlib import Path
from statistics import mean, median
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]), str(HERE)]

from cpf import run_series  # noqa: E402
from estimand import Day, continuation, day_side, excess, load_day, quantiles, report, summary  # noqa: E402
from gates574 import index_rows, sealed_native  # noqa: E402
from sessions574 import PLAN, manifests  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new  # noqa: E402

WINDOW = 15


def match(parity, native):
    """Greedy one-to-one pairs {parity index: native index}; ties go to the earlier clocks."""
    candidates = sorted((abs(a["break"] - b["break"]), a["break"], b["break"], i, j)
                        for i, a in enumerate(parity) for j, b in enumerate(native)
                        if a["side"] == b["side"] and abs(a["break"] - b["break"]) <= WINDOW)
    pairs, used = {}, set()
    for *_, i, j in candidates:
        if i not in pairs and j not in used:
            pairs[i] = j
            used.add(j)
    return pairs


def cue(probe):
    return probe["returned"], probe["day_direction"]


def counter(probe):
    return probe["returned"] is not None and probe["counter_day"]


def class_report(days, cues):
    unscaled = {d.date: len(cues[d.date]) for d in days if d.scale is None and cues.get(d.date)}
    days = [d for d in days if d.scale is not None]     # no return probe means no ATR scale
    rows = excess(days, lambda day: cues.get(day.date, []))
    result = report(rows) if rows else dict(cues=0, points=dict(dates=0), atr=dict(dates=0))
    short = result["cues"] < 10 or result["atr"]["dates"] < 3
    ys = [y for day in days for t, d in cues.get(day.date, []) if (y := day.signed(t, d)) is not None]
    return result | dict(status="UNDERPOWERED" if short else "REPORTED",
                         cues_left_out_on_dates_without_a_scale=unscaled,
                         share_day_direction=sum(y > 0 for y in ys) / len(ys) if ys else None,
                         mean_day_direction_points=mean(ys) if ys else None)


def run():
    parity_days, native_days, lags = [], [], []
    classes = {name: {} for name in ("parity_with_native_break", "parity_only", "native_only")}
    totals = Counter()
    for date, path in manifests("D0"):
        parity, tape = load_day(date, path)
        rows = index_rows(sealed_native(f"NIFTY-{date}"), date, "1second")
        series = {start + 1: row[3] for start, row in sorted(rows.items())}
        native = Day(date, series, parity.opening, 1, parity.minutes, run_series(series, parity.opening))
        parity_days.append(parity)
        native_days.append(native)
        pairs = match(parity.probes, native.probes)
        taken = set(pairs.values())
        totals.update(parity_breaks=len(parity.probes), native_breaks=len(native.probes), matched=len(pairs))
        lags += [native.probes[j]["break"] - parity.probes[i]["break"] for i, j in pairs.items()]
        for i, probe in enumerate(parity.probes):
            if counter(probe):
                name = "parity_with_native_break" if i in pairs else "parity_only"
                classes[name].setdefault(date, []).append(cue(probe))
        classes["native_only"][date] = [cue(p) for j, p in enumerate(native.probes)
                                        if j not in taken and counter(p)]
    # The planner's "native_close" excess matches only when native cues are set against
    # the parity date's null, so that reading is checked here beside the native one.
    by_date = {day.date: day for day in native_days}
    points = []
    for parity in parity_days:
        ys = [y for t, d in by_date[parity.date].counter() if (y := parity.signed(t, d)) is not None]
        if ys:
            points.append(mean(ys) - parity.null_mean())
    planner = read(PLAN / "derivation-results.json")["D_parity"]["native_close"]
    source = dict(
        counter_day_excess_against_native_null=report(excess(native_days, Day.counter)),
        counter_day_excess_points_against_parity_null=summary(points) | dict(
            upper_median=sorted(points)[len(points) // 2]),
        counter_day_side=day_side(native_days), all_returns=continuation(native_days))
    return dict(
        scope="D0 only; exploratory; no orders; cannot filter S1 or rescue a failed transfer",
        breaks=dict(totals, recall_of_native=totals["matched"] / totals["native_breaks"],
                    precision_of_parity=totals["matched"] / totals["parity_breaks"]),
        lead_lag_seconds_native_minus_parity=dict(
            pairs=len(lags), native_earlier=sum(x < 0 for x in lags), same_second=sum(x == 0 for x in lags),
            native_later=sum(x > 0 for x in lags), mean=mean(lags), median=median(lags),
            quantiles=quantiles(lags), counts=dict(sorted(Counter(lags).items()))),
        classes={name: class_report(parity_days, cues) for name, cues in classes.items()},
        native_only_against_native_null=class_report(native_days, classes["native_only"]),
        native_source_all_cues=source, comparison=compare(totals, source, planner),
        planner_results_sha256=digest(PLAN / "derivation-results.json"))


def compare(totals, source, planner):
    """Planner references at their printed precision. 378 pairs follows from 40.8% and 54.6%."""
    side, every = source["counter_day_side"], source["all_returns"]
    excess_row = planner["counter_day"]["480"]["excess_points"]
    rows = [("parity breaks", 692, totals["parity_breaks"]), ("native breaks", 927, totals["native_breaks"]),
            ("recall", 0.408, round(totals["matched"] / totals["native_breaks"], 3)),
            ("precision", 0.546, round(totals["matched"] / totals["parity_breaks"], 3)),
            ("counter-day cues", planner["counter_day"]["480"]["cues"], side["cues"]),
            ("day-side mean", planner["counter_day"]["480"]["day_direction_mean"], round(side["mean_points"], 2)),
            ("day-side share", planner["counter_day"]["480"]["day_direction_share"], round(side["share_positive"], 3)),
            ("returns", planner["all_returns_continuation"]["480"]["cues"], every["cues"]),
            ("continuation share", planner["all_returns_continuation"]["480"]["share"],
             round(every["share_continuing"], 3)),
            ("continuation mean", planner["all_returns_continuation"]["480"]["mean"], round(every["mean_points"], 2))]
    mine = source["counter_day_excess_points_against_parity_null"]
    # With 42 dates the planner's "median" is the upper of the two middle values.
    rows += [(f"excess vs parity null: {name}", value, round(
        mine["upper_median" if name == "median" else name], len(str(value).partition(".")[2])))
             for name, value in excess_row.items()]
    return dict(numbers_checked=len(rows),
                mismatches=[dict(field=f, planner=a, tester=b) for f, a, b in rows if a != b])


if __name__ == "__main__":
    result = run()
    write_new(Path(sys.argv[1]).resolve(), result)
    print("breaks", {k: round(v, 3) for k, v in result["breaks"].items()})
    lead = result["lead_lag_seconds_native_minus_parity"]
    print("lead-lag native-parity: earlier", lead["native_earlier"], "same", lead["same_second"],
          "later", lead["native_later"], "mean", round(lead["mean"], 2), "median", lead["median"])
    print("left out for no scale:", {n: r["cues_left_out_on_dates_without_a_scale"]
                                     for n, r in result["classes"].items()})
    for name, row in list(result["classes"].items()) + [("native_only(native null)",
                                                           result["native_only_against_native_null"])]:
        print(f"{name}: cues {row['cues']} dates {row['atr']['dates']} T_atr {row['atr'].get('mean', 0):.3f}"
              f" t {row['atr'].get('t') or 0:.2f} points {row['points'].get('mean', 0):.2f}"
              f" share_day {row['share_day_direction']:.3f} {row['status']}")
    source = result["native_source_all_cues"]
    for name in ("counter_day_excess_against_native_null",):
        print("native excess against its own null:", {k: round(v, 3) for k, v in source[name]["points"].items()
                                                    if k in ("dates", "mean", "t", "without_top2")})
    print("planner numbers checked", result["comparison"]["numbers_checked"], "| mismatches",
          result["comparison"]["mismatches"])
