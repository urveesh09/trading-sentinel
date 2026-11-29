"""EN582 SENSEX direction stage. No order, fill, fee or money.

    python -B score582.py d0     <out.json>   dry run of the same code on NIFTY Day 0
    python -B score582.py freeze              write freeze582.json (then commit it)
    python -B score582.py count  <out.json>   support gate: no move is computed
    python -B score582.py stamp  <out.json>   stamp test (b): no forward move
    python -B score582.py score  <out.json>   the one SENSEX score

count, stamp and score refuse to run unless every frozen file is unchanged and
the freeze is committed. score also needs the two passed receipts, committed.

The estimand, placebo, pullback control and secondaries are EN575's frozen code,
imported unchanged. New here: the two-reading pass rule and the year split.
"""
from pathlib import Path
import platform
import sys

HERE = Path(__file__).resolve().parent
EN574 = HERE.parent / "2026-11-28-expiry-en574"
GATE = HERE.parent / "2026-11-29-expiry-en582-gate"
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT), str(EN574), str(HERE)]

import numpy  # noqa: E402

from boundary574 import STAMP_MINUTES, correlation, stamp_pairs  # noqa: E402
from cpf import EXACT, IEEE  # noqa: E402
from estimand import Day, day_side, directional, excess, pullback, report  # noqa: E402
from score575 import DRAWS, PERIODS, SUPPORT, count_gate, decide, headline, load, parity_versus_cash  # noqa: E402
from sessions574 import PLAN, REGISTER  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new  # noqa: E402

COHORT = "SX"
YEARS = {"SX": ("2025", "2026"), "D0": ("2026",)}
FREEZE, STAMP_A = HERE / "freeze582.json", HERE / "stamp-a-582.json"
COUNT_RECEIPT, STAMP_B = HERE / "count582.json", HERE / "stamp-b-582.json"
D0_RUN, D0_CHECK = HERE / "d0-582.json", HERE / "recompute582-d0.json"
SCRIPTS = [HERE / name for name in ("score582.py", "recompute582.py", "stamp582.py")] + [
    EN574 / name for name in ("estimand.py", "score575.py", "recompute575.py", "boundary574.py", "gates574.py",
                              "cpf.py", "s1_policy.py", "sessions574.py")]

RULES = dict(
    cohort="SX: the 63 SENSEX dates of S1_SENSEX_replication. No other date is scored. C1 is not opened.",
    estimand="PROPOSAL-R2 sections 4.2-4.5 and EN575's frozen code, unchanged: CPF counter-day returns; y at"
             " 480 s on the SENSEX one-minute index; every-minute same-date null; per-date upper-median setup"
             " ATR; T; circular-shift placebo random.Random(20261128), 10000 draws; quintile 120 s T_pb.",
    arithmetic="IEEE (K + CE) - PE doubles are primary. Exact integer paise is computed in full with its own"
               " placebo.",
    support=f"At least {SUPPORT} SX dates with a counter-day cue under the IEEE source, else UNDERPOWERED"
            " and no score. The exact-paise count is reported.",
    stamp_a="Passed before this freeze: stamp-a-582.json (A1 G1 with resolution B2).",
    stamp_b="Per calendar year (2025, 2026) over all SX dates, pooled over minute starts 13:00-15:07 as in"
            " EN575 C2, IEEE U: close(s)-close(s-60) must correlate more with U(s+60)-U(s) than with"
            " U(s)-U(s-60). Both years, else the score stays blocked. A failure is not rescued by changing"
            " the window, dates or minutes (B1).",
    reading_label="EN575 rule under each arithmetic: FALSIFIED if T <= 0; PULLBACK_ONLY if T > 0 and"
                  " T_pb <= 0; TRANSFERRED if T > 0, p <= .05, T without its two largest dates > 0 and"
                  " T_pb > 0; otherwise SIGN_ONLY.",
    verdict="SENSEX_PASS only if both readings are TRANSFERRED. ARITHMETIC_DISAGREEMENT if exactly one is."
            " Otherwise the IEEE label, with the exact-paise label beside it.",
    consequence="Anything but SENSEX_PASS, or UNDERPOWERED: the S1 line closes for this round, no S1 order is"
                " priced and C1 stays sealed. SENSEX_PASS: G6 safeguard, then batch J; EN575's label does not"
                " change. A blocked stamp test closes nothing and returns to the planner.",
    secondaries="None can pass or rescue the verdict: EN575's predeclared set (decile and 300 s-window T_pb,"
                " points, 180 s and 900 s, periods with empty ones shown, probe side, paid population, U share"
                " >= 0.80, seconds 0-5 excluded, parity versus cash) and T and T_pb for 2025 and for 2026,"
                " each with cue dates, t and the value without its two largest dates, under both readings.",
    bounds="No order, fill, fee or money. No pooling with T1. One score. A defect found later needs a new"
           " versioned freeze and keeps the old output.")


def verdict(primary_label, exact_label):
    if primary_label == exact_label == "TRANSFERRED":
        return "SENSEX_PASS"
    if "TRANSFERRED" in (primary_label, exact_label):
        return "ARITHMETIC_DISAGREEMENT"
    return primary_label


def numbers(block):
    """The four gate numbers of one reading, from a headline() block."""
    primary = block["primary"]["atr"]
    return dict(T=primary["mean"], p_one_sided=block["placebo"]["p_one_sided"],
                T_without_top2=primary["without_top2"], T_pb=block["pullback"]["atr"]["mean"],
                dates=primary["dates"], cues=block["primary"]["cues"], t=primary["t"],
                dates_positive=primary["positive"])


def label_of(values):
    return decide(values["T"], values["p_one_sided"], values["T_without_top2"], values["T_pb"])


def by_year(days, years):
    out = {}
    for year in years:
        subset = [d for d in days if d.date.startswith(year)]
        out[year] = dict(dates_in_year=len(subset), primary=report(excess(subset, Day.counter)),
                         pullback=report(pullback(subset)[0]))
    return out


def probe_rows(day):
    return [[p["break"], p["side"], p["returned"], p["day_direction"], p["counter_day"]] for p in day.probes]


def counts(cohort):
    primary = count_gate(cohort)
    exact_days, _, _ = load(cohort, EXACT)
    primary["exact_paise"] = dict(
        dates_with_counter_day_cue=sum(bool(d.counter()) for d in exact_days),
        totals=dict(probes=sum(len(d.probes) for d in exact_days),
                    returns=sum(len(d.returns) for d in exact_days),
                    counter_day=sum(len(d.counter()) for d in exact_days)))
    primary["dates_with_counter_day_cue_by_year"] = {
        year: sum(row["counter_day"] > 0 for day, row in primary["per_date"].items() if day.startswith(year))
        for year in YEARS[cohort]}
    return primary


def stamp_b(cohort):
    days, _, _ = load(cohort)
    pooled = {}
    for day in days:
        start, end = stamp_pairs(day)
        year = pooled.setdefault(day.date[:4], ([], [], set()))
        year[0].extend(start)
        year[1].extend(end)
        if start:
            year[2].add(day.date)
    rows = {}
    for year, (start, end, dates) in sorted(pooled.items()):
        a, b = correlation(start), correlation(end)
        rows[year] = dict(stamp_is_start=dict(correlation=a, minutes=len(start)),
                          stamp_is_end=dict(correlation=b, minutes=len(end)),
                          dates_with_minutes=len(dates), passed=a > b)
    return dict(test="EN582 stamp test (b)", cohort=cohort,
                scope="Contemporaneous minute changes only; no forward move",
                minute_starts=[STAMP_MINUTES[0], STAMP_MINUTES[-1]], years=rows,
                passed=set(rows) == set(YEARS[cohort]) and all(r["passed"] for r in rows.values()))


def evaluate(cohort):
    days, extra, paid = load(cohort, with_paid=True)
    contrasts = directional(days, DRAWS, paid=paid)
    primary = {key: contrasts[key] for key in ("primary", "placebo", "pullback")}
    exact_days, _, _ = load(cohort, EXACT)
    exact = headline(exact_days)
    readings = {IEEE: numbers(primary), EXACT: numbers(exact)}
    labels = {name: label_of(values) for name, values in readings.items()}
    result = verdict(labels[IEEE], labels[EXACT])
    matched = pullback(exact_days)[0]
    exact_per_date = {date: row | dict(pullback_atr=matched.get(date, {}).get("atr"))
                      for date, row in excess(exact_days, Day.counter).items()}
    periods = {name: report(excess([d for d in days if low <= d.date <= high], Day.counter))
               for name, low, high in PERIODS}
    covered = [d for d in days if extra[d.date]["u_share"] >= 0.80]
    exact_by_date = {d.date: d for d in exact_days}
    return dict(
        family="EN582", stage="direction", cohort=cohort, verdict=result,
        sensex_pass=result == "SENSEX_PASS", labels=labels, readings=readings,
        scope="Direction only: no order, fill, fee or money. Rule-unseen, calendar-exposed SENSEX dates,"
              " mostly 2026; not an independent market.",
        by_year={IEEE: by_year(days, YEARS[cohort]), EXACT: by_year(exact_days, YEARS[cohort])},
        contrasts=contrasts,
        exact_paise=exact | dict(
            per_date=exact_per_date,
            totals=dict(breaks=sum(len(d.probes) for d in exact_days),
                        returns=sum(len(d.returns) for d in exact_days),
                        counter_day=sum(len(d.counter()) for d in exact_days)),
            counter_day_side=day_side(exact_days)),
        periods=periods,
        coverage_at_least_80pct=dict(dates_in_subset=len(covered), primary=report(excess(covered, Day.counter)),
                                     pullback=report(pullback(covered)[0])),
        excluding_seconds_0_to_5=report(excess(days, lambda d: [(t, s) for t, s in d.counter() if t % 60 > 5])),
        parity_versus_cash=parity_versus_cash(days),
        dates={d.date: extra[d.date] | dict(atr_scale=d.scale, null_mean_points=d.null_mean(),
                                            probes=probe_rows(d),
                                            probes_exact_paise=probe_rows(exact_by_date[d.date]))
               for d in days})


def frozen_files():
    paths = list(SCRIPTS)
    paths += sorted((HERE.parent / "expiry_replay").glob("*.py"))
    paths += [REGISTER, PLAN / "PROPOSAL-R2.md", PLAN / "REVIEW_RESOLUTION.md", PLAN / "cohort-register.json",
              GATE / "AMENDMENT-A1-R2.md", GATE / "REVIEW_RESOLUTION.md", STAMP_A, D0_RUN, D0_CHECK]
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}


def runtime():
    return dict(python=platform.python_version(), numpy=numpy.__version__)


def day0_agreement(mine, earlier):
    """The Day-0 T and T_pb must equal EN575's committed Day-0 receipt."""
    result = earlier["result"]
    return (mine["readings"][IEEE]["T"] == result["primary"]["atr"]["mean"]
            and mine["readings"][IEEE]["T_pb"] == result["pullback"]["atr"]["mean"])


def freeze():
    stamp, dry, check = read(STAMP_A), read(D0_RUN), read(D0_CHECK)
    if not stamp["passed"] or stamp["cohort"] != "SX" or stamp["script_sha256"] != digest(HERE / "stamp582.py"):
        raise ValueError("Stamp test (a) must have passed with the current script")
    if not dry["matches_en575_day0"] or check["mismatches"] or check["compared_sha256"] != digest(D0_RUN):
        raise ValueError("The Day-0 dry run and its second calculation must agree before a freeze")
    write_new(FREEZE, dict(family="EN582", rules=RULES, files=frozen_files(), runtime=runtime()))
    print("freeze written; commit it with its files before count")


def verify_freeze():
    sealed = read(FREEZE)
    current = frozen_files()
    if sealed["files"] != current or sealed["rules"] != RULES or sealed["runtime"] != runtime():
        changed = sorted(set(sealed["files"].items()) ^ set(current.items()))
        raise ValueError(f"A frozen file, rule or runtime changed: {changed[:4]}")
    committed(FREEZE)
    for path in SCRIPTS + [STAMP_A]:
        committed(path)
    return digest(FREEZE)


def score():
    identity = verify_freeze()
    for name, path in (("count", COUNT_RECEIPT), ("stamp (b)", STAMP_B)):
        receipt = read(path)
        if receipt["freeze_sha256"] != identity or not receipt["passed"] or receipt["cohort"] != COHORT:
            raise ValueError(f"The {name} gate has not passed under this freeze")
        committed(path)
    return dict(freeze_sha256=identity) | evaluate(COHORT)


def brief(values):
    return {k: round(v, 4) if isinstance(v, float) else v for k, v in values.items()}


def main(mode, out=None):
    if mode == "freeze":
        return freeze()
    out = Path(out).resolve()
    if out.exists():
        raise FileExistsError(out)
    if mode == "d0":
        result = dict(run="Code-path dry run on the derivation dates; not evidence",
                      count=counts("D0"), stamp_b=stamp_b("D0"), **evaluate("D0"))
        result["matches_en575_day0"] = day0_agreement(result, read(EN574 / "d0-575.json"))
    elif mode in ("count", "stamp"):
        result = dict(freeze_sha256=verify_freeze()) | (counts if mode == "count" else stamp_b)(COHORT)
    elif mode == "score":
        result = score()
    else:
        raise SystemExit("d0, freeze, count, stamp or score")
    write_new(out, result)
    if mode == "count":
        print("SX dates with a counter-day cue", result["dates_with_counter_day_cue"], "of", result["dates"],
              result["dates_with_counter_day_cue_by_year"], "| IEEE", result["totals"], "| exact",
              result["exact_paise"], "| passed", result["passed"])
    elif mode == "stamp":
        for year, row in result["years"].items():
            print(year, row)
        print("stamp (b) passed", result["passed"])
    else:
        print("verdict", result["verdict"], "| labels", result["labels"])
        for name, values in result["readings"].items():
            print(" ", name, brief(values))
        if mode == "d0":
            print("matches EN575 Day 0:", result["matches_en575_day0"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
