"""EN575: does the probe-failure sign transfer to T1? Direction only, no orders.

    python -B score575.py d0     <out.json>   reproduce the planner's Day-0 numbers
    python -B score575.py freeze              write freeze575.json (then commit it)
    python -B score575.py count  <out.json>   support gate: no move is computed
    python -B score575.py c2     <out.json>   condition C2: no forward move
    python -B score575.py score  <out.json>   the one T1 score
    python -B score575.py smoke  <out.json>   run the count, C2 and score code on D0 only

count, c2 and score refuse to run unless every frozen file is unchanged and the
freeze is committed. score also needs the passed count and C2 receipts.
"""
from copy import deepcopy
from pathlib import Path
from statistics import mean, median
import platform
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT), str(HERE)]

import numpy  # noqa: E402

from boundary574 import STAMP_MINUTES, compare, correlation, stamp_pairs  # noqa: E402
from cpf import EXACT, IEEE, day_direction  # noqa: E402
from estimand import (CLOCKS, Day, affordable, continuation, day_side, directional, excess, load_day,  # noqa: E402
                      placebo, pullback, quantiles, report)
from sessions574 import PLAN, REGISTER, manifests  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new  # noqa: E402

FREEZE = HERE / "freeze575.json"
COUNT_RECEIPT, C2_RECEIPT = HERE / "count575.json", HERE / "c2-575.json"
DRAWS, D0_DRAWS, SUPPORT = 10000, 5000, 30
PERIODS = (("before_2024-11-20", "0000", "2024-11-19"), ("2024-11-20_to_2025-08-31", "2024-11-20", "2025-08-31"),
           ("from_2025-09-01", "2025-09-01", "9999"))
SCRIPTS = ("score575.py", "recompute575.py", "estimand.py", "boundary574.py", "cpf.py", "s1_policy.py",
           "sessions574.py")

RULES = dict(
    cohort="T1: the 52 NIFTY dates of T1_NIFTY_transfer. No other date is scored. C1 is not opened.",
    underlying="Engine parity tape, section 4.2.",
    source="CPF, section 4.3, in IEEE (K + CE) - PE doubles: the only form that reproduces the Day-0 witness.",
    cue="Every counter-day first return, affordable or not.",
    move="y = D * (c_end - c_ref); c_ref closes the minute bar starting ceil(t/60)*60-60; c_end closes the"
         " bar starting 480 s later. A missing bar drops the clock.",
    null="Every clock 13:00:01+60k with U(t-1), same y with D at that clock.",
    scale="a = upper median (sorted[n//2]) of setup ATR over all return probes of the date.",
    primary="T = mean over dates with a cue of (mean cue y - mean null y) / a.",
    placebo="random.Random(20261128), 10000 draws; per draw, dates ascending, one randrange(7199) per date with"
            " a counter-day cue, added to all its cue clocks mod 7199 inside [13:00:01, 14:59:59]; D at the"
            " shifted clock; missing values dropped, and a date with none left skips that draw.",
    pullback="T_pb, section 4.5: r = D*(U(t-1)-U(t-121)); quintile cuts at sorted[n*q//5]; bisect_right bins;"
             " matched = mean y of same-bin pool clocks more than 60 s from the cue; per-date mean over a.",
    support=f"At least {SUPPORT} T1 dates with a counter-day cue, else UNDERPOWERED and no score.",
    condition_c2="Per calendar year over T1, pooled over minute starts 13:00-15:07: close(s)-close(s-60) must"
                 " correlate more with U(s+60)-U(s) than with U(s)-U(s-60). Both years, else no score. The"
                 " window is the one that reproduces the Day-0 minute counts.",
    decision="UNDERPOWERED if support fails. FALSIFIED if T <= 0: retire the premise, no EN576-583, C1 sealed."
             " TRANSFERRED if T > 0, p <= .05, T without its two largest dates > 0 and T_pb > 0."
             " PULLBACK_ONLY if T > 0 and T_pb <= 0. SIGN_ONLY for any other T > 0 with T_pb > 0.",
    secondaries="None can replace T or T_pb: decile and 300 s-window T_pb; points; 180 s and 900 s; periods;"
                " probe side; paid population (fresh day leg at the cue and one lot admitted by a fresh wallet"
                " at the ceiling); dates with U share >= 0.80; the condition C3 exclusion of seconds 0-5;"
                " exact-paise source, direction and pullback bins (with its own 10000-draw p).",
    parity_vs_cash="U(s+60)-close(s) at minute ends 13:00-15:00. D_index = +1 if the last minute close with"
                   " s+60 <= t-1 exceeds O, else -1. Report the share of cues where it equals D, and T with"
                   " the same cue clocks signed by D_index in both cues and null. A labelled sensitivity.",
    bounds="No order, fill, fee or money. One score. A defect found later needs a new versioned freeze and"
           " keeps the old output.")


class IndexDay(Day):
    """Same cues and scale; the day direction comes from the last completed index minute close."""

    def direction(self, clock):
        close = self.minutes.get((clock - 1) // 60 * 60 - 60)
        return None if close is None else day_direction(close, self.opening)


def load(cohort, arithmetic=IEEE, *, with_paid=False):
    """Days plus per-date availability extras. The tapes are not kept."""
    days, extra, paid = [], {}, {}
    for date, path in manifests(cohort):
        day, tape = load_day(date, path, arithmetic)
        parity = tape.coverage()["parity"]
        extra[date] = dict(strike=parity["strike"], u_share=parity["underlying_seconds"] / parity["entry_seconds"])
        if with_paid:
            for probe in day.returns:
                if probe["counter_day"]:
                    paid[date, probe["returned"]] = affordable(tape, probe)
        days.append(day)
    return days, extra, paid


def day0():
    days, _, paid = load("D0", with_paid=True)
    result = directional(days, D0_DRAWS, paid=paid)
    planner = read(PLAN / "derivation-results.json")["D_parity"]
    mine, target, misses, checked = {}, {}, [], 0

    def upper(rows, key):
        """The planner's median is the upper of two middle values."""
        values = sorted(r[key] for r in rows.values())
        return values[len(values) // 2]

    def block(rows):
        out = report(rows)
        for key in ("points", "atr"):
            out[key]["median"] = upper(rows, key)
        return out

    def add(name, ours, theirs):
        nonlocal misses, checked
        found, count = compare(ours, theirs, name)
        misses, checked = misses + found, checked + count

    primary = block(excess(days, Day.counter))
    theirs = deepcopy(planner["primary_estimand_atr"])
    shuffle = theirs.pop("circular_shift_placebo")
    add("primary_atr", primary["atr"], theirs)
    add("placebo", dict(draws=D0_DRAWS, seed=result["placebo"]["seed"],
                        p_one_sided=result["placebo"]["p_one_sided"],
                        placebo_mean=result["placebo"]["placebo_mean"],
                        placebo_q95=result["placebo"]["placebo_quantiles"][0.95]), shuffle)
    for h in ("180", "480", "900"):
        horizon = int(h)
        for name, cues_of in (("counter_day", Day.counter), ("with_day", Day.with_day)):
            ys = [y for d in days for t, side in cues_of(d) if (y := d.signed(t, side, horizon)) is not None]
            add(f"{name}/{h}", dict(cues=len(ys), day_direction_mean=mean(ys),
                                    day_direction_share=sum(y > 0 for y in ys) / len(ys),
                                    excess_points=block(excess(days, cues_of, horizon))["points"]),
                planner["parity"][name][h])
        every = continuation(days, horizon)
        add(f"all_returns/{h}", dict(cues=every["cues"], mean=every["mean_points"], share=every["share_continuing"]),
            planner["parity"]["all_returns_continuation"][h])
    for label, bins, lag in (("lag=120s", 5, 120), ("lag=120s_deciles", 10, 120), ("lag=300s", 5, 300)):
        for h in ("180", "480", "900"):
            rows, gaps = pullback(days, bins=bins, lag=lag, horizon=int(h))
            theirs = deepcopy(planner["trailing_move_matched"][label][h])
            theirs.pop("cue_percentile_in_date_pool_p10_25_50_75_90")       # definition not stated
            moved = theirs.pop("cue_change_minus_matched_bin_mean_points_p10_25_50_75_90")
            out = block(rows)
            add(f"pullback/{label}/{h}", out, theirs)
            ranked = sorted(gaps)       # planner's percentile: sorted[floor(q*(n-1))], no interpolation
            add(f"pullback_gap/{label}/{h}",
                [ranked[int(q * (len(ranked) - 1))] for q in (0.1, 0.25, 0.5, 0.75, 0.9)], moved)
    for mine_name, wanted, theirs_name in (("paid", True, "fresh_at_t_minus_1_and_affordable"),
                                           ("refused", False, "refused_by_that_rule")):
        rows = excess(days, lambda d: [(p["returned"], p["day_direction"]) for p in d.returns
                                       if p["counter_day"] and paid[d.date, p["returned"]] == wanted])
        add(mine_name, block(rows), planner["paid_population"][theirs_name])
    return dict(scope="Day-0 reproduction of the planner's direction numbers; not evidence",
                target_sha256=digest(PLAN / "derivation-results.json"),
                numbers_checked=checked, mismatches=[dict(field=f, planner=a, tester=b) for f, a, b in misses],
                not_compared="cue_percentile_in_date_pool (definition not stated)", result=result)


def frozen_files():
    paths = [HERE / name for name in SCRIPTS]
    paths += sorted(p for p in (HERE.parent / "expiry_replay").glob("*.py"))
    paths += [REGISTER, PLAN / "PROPOSAL-R2.md", PLAN / "REVIEW_RESOLUTION.md", PLAN / "cohort-register.json",
              HERE / "witness574.json", HERE / "gates574.json", HERE / "d0-575.json"]
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}


def runtime():
    return dict(python=platform.python_version(), numpy=numpy.__version__)


def freeze():
    reproduction = read(HERE / "d0-575.json")
    if reproduction["mismatches"] or not read(HERE / "gates574.json")["passed"]:
        raise ValueError("Day-0 reproduction and both stamp gates must pass before a freeze")
    write_new(FREEZE, dict(family="EN575", rules=RULES, files=frozen_files(), runtime=runtime(),
                           day0_numbers_reproduced=reproduction["numbers_checked"]))
    print("freeze written; commit it with its files before count")


def verify_freeze():
    sealed = read(FREEZE)
    current = frozen_files()
    if sealed["files"] != current or sealed["rules"] != RULES or sealed["runtime"] != runtime():
        changed = sorted(set(sealed["files"].items()) ^ set(current.items()))
        raise ValueError(f"A frozen file, rule or runtime changed: {changed[:4]}")
    committed(FREEZE)
    for name in SCRIPTS:
        committed(HERE / name)
    return digest(FREEZE)


def count_gate(cohort):
    days, extra, _ = load(cohort)
    rows = {d.date: dict(probes=len(d.probes), returns=len(d.returns), counter_day=len(d.counter()),
                         u_share=extra[d.date]["u_share"], strike=extra[d.date]["strike"]) for d in days}
    supported = sum(r["counter_day"] > 0 for r in rows.values())
    return dict(cohort=cohort, scope="Counts only; no move computed", dates=len(rows),
                dates_with_counter_day_cue=supported, minimum=SUPPORT, passed=supported >= SUPPORT,
                totals={k: sum(r[k] for r in rows.values()) for k in ("probes", "returns", "counter_day")},
                per_date=rows)


def c2_gate(cohort):
    days, _, _ = load(cohort)
    years = {}
    for day in days:
        start, end = stamp_pairs(day)
        pooled = years.setdefault(day.date[:4], ([], []))
        pooled[0].extend(start)
        pooled[1].extend(end)
    rows = {}
    for year, (start, end) in sorted(years.items()):
        a, b = correlation(start), correlation(end)
        rows[year] = dict(stamp_is_start=dict(correlation=a, minutes=len(start)),
                          stamp_is_end=dict(correlation=b, minutes=len(end)), passed=a > b)
    return dict(cohort=cohort, scope="Contemporaneous minute changes only; no forward move",
                minute_starts=[STAMP_MINUTES[0], STAMP_MINUTES[-1]], years=rows,
                passed=set(rows) == {"2024", "2025"} and all(r["passed"] for r in rows.values()))


def decide(primary_t, p, without_top2, pullback_t):
    if primary_t <= 0:
        return "FALSIFIED"
    if pullback_t <= 0:
        return "PULLBACK_ONLY"
    return "TRANSFERRED" if p <= 0.05 and without_top2 > 0 else "SIGN_ONLY"


def headline(days, draws=DRAWS):
    primary = report(excess(days, Day.counter))
    return dict(primary=primary, placebo=placebo(days, draws, primary["atr"]["mean"]),
                pullback=report(pullback(days)[0]))


def parity_versus_cash(days):
    gaps, same, compared = [], 0, 0
    index_days = [IndexDay(d.date, d.series, d.opening, d.unit, d.minutes, d.probes) for d in days]
    for day, other in zip(days, index_days):
        for end in range(13 * 3600, 15 * 3600 + 1, 60):
            if end in day.series and end - 60 in day.minutes:
                gaps.append(day.series[end] - day.minutes[end - 60])
        for clock, direction in day.counter():
            cash = other.direction(clock)
            if cash is not None:
                compared += 1
                same += cash == direction
    rows = excess(index_days, lambda d: [(t, side) for t, _ in d.counter() if (side := d.direction(t))])
    return dict(
        u_minus_index_close_points=dict(minute_ends=len(gaps), mean=mean(gaps), median=median(gaps),
                                        median_absolute=median(map(abs, gaps)), quantiles=quantiles(gaps)),
        cue_direction_agreement=dict(cues=compared, same=same, share=same / compared),
        index_direction_estimand=report(rows))


def score():
    identity = verify_freeze()
    counted, stamps = read(COUNT_RECEIPT), read(C2_RECEIPT)
    for name, receipt in (("count", counted), ("C2", stamps)):
        if receipt["freeze_sha256"] != identity or not receipt["passed"]:
            raise ValueError(f"The {name} gate has not passed under this freeze")
        committed(COUNT_RECEIPT if name == "count" else C2_RECEIPT)
    return dict(freeze_sha256=identity) | evaluate("T1")


def evaluate(cohort):
    days, extra, paid = load(cohort, with_paid=True)
    result = directional(days, DRAWS, paid=paid)
    primary, shift, matched = result["primary"]["atr"], result["placebo"], result["pullback"]["atr"]
    label = decide(primary["mean"], shift["p_one_sided"], primary["without_top2"], matched["mean"])
    periods = {name: report(excess([d for d in days if low <= d.date <= high], Day.counter))
               for name, low, high in PERIODS}
    covered = [d for d in days if extra[d.date]["u_share"] >= 0.80]
    exact_days, _, _ = load(cohort, EXACT)
    exact = headline(exact_days)
    return dict(
        family="EN575", cohort=cohort, decision=label,
        scope="Direction only: no order, fill, fee or money. Rule-unseen, calendar-exposed backward transfer.",
        headline=dict(T=primary["mean"], p_one_sided=shift["p_one_sided"], T_without_top2=primary["without_top2"],
                      T_pb=matched["mean"], dates=primary["dates"], cues=result["primary"]["cues"]),
        contrasts=result, periods=periods,
        coverage_at_least_80pct=dict(dates_in_subset=len(covered), primary=report(excess(covered, Day.counter)),
                                     pullback=report(pullback(covered)[0])),
        excluding_seconds_0_to_5=report(excess(days, lambda d: [(t, s) for t, s in d.counter() if t % 60 > 5])),
        exact_paise_sensitivity=exact | dict(
            totals=dict(breaks=sum(len(d.probes) for d in exact_days),
                        returns=sum(len(d.returns) for d in exact_days),
                        counter_day=sum(len(d.counter()) for d in exact_days)),
            counter_day_side=day_side(exact_days)),
        parity_versus_cash=parity_versus_cash(days),
        dates={d.date: extra[d.date] | dict(atr_scale=d.scale, null_mean_points=d.null_mean(),
                                            probes=[[p["break"], p["side"], p["returned"], p["day_direction"],
                                                     p["counter_day"]] for p in d.probes]) for d in days})


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "freeze":
        freeze()
        raise SystemExit
    out = Path(sys.argv[2]).resolve()
    if out.exists():
        raise FileExistsError(out)
    if mode in ("count", "c2"):
        result = dict(freeze_sha256=verify_freeze()) | (count_gate if mode == "count" else c2_gate)("T1")
    elif mode == "smoke":
        if "_local" not in out.parts:
            raise ValueError("A D0 smoke run is a scratch output under _local")
        result = dict(scope="Code-path dry run on the derivation dates; not evidence",
                      count=count_gate("D0"), c2=c2_gate("D0"), score=evaluate("D0"))
    else:
        result = {"d0": day0, "score": score}[mode]()
    write_new(out, result)
    if mode == "d0":
        print("Day-0 numbers checked", result["numbers_checked"], "| mismatches", len(result["mismatches"]))
        for miss in result["mismatches"][:25]:
            print(" ", miss)
    elif mode == "count":
        print("T1 dates with a counter-day cue", result["dates_with_counter_day_cue"], "of", result["dates"],
              "| totals", result["totals"], "| gate passed", result["passed"])
    elif mode == "smoke":
        c2 = result["c2"]["years"]["2026"]
        print("count", result["count"]["dates_with_counter_day_cue"], result["count"]["totals"])
        print("c2 D0", c2["stamp_is_start"], c2["stamp_is_end"])
        print("evaluate", result["score"]["decision"], {k: round(v, 4) if isinstance(v, float) else v
                                                    for k, v in result["score"]["headline"].items()})
    elif mode == "c2":
        for year, row in result["years"].items():
            print(year, "start", row["stamp_is_start"], "end", row["stamp_is_end"], row["passed"])
        print("C2 passed", result["passed"])
    else:
        print("decision", result["decision"], {k: round(v, 4) if isinstance(v, float) else v
                                               for k, v in result["headline"].items()})
