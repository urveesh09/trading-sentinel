"""EN623: fit the cheapness cuts from ratios, then one score. METHOD623.md.

    python -B cheap623.py fit <fit623.json>     # fit dates only, no return
    python -B cheap623.py freeze                # commit before run
    python -B cheap623.py run <results623.json>
"""
import copy
from math import sqrt
import platform
import random
import sys

import numpy as np

import study604 as S          # puts the panel modules, data13 included, on the path
import data13
from common615 import boot_p, tstat, without_best_two
from common630 import GOVERNING, HERE, INDICES, MARK, SIM, hashes
from docs.research.simulation.expiry_replay.bar_replay import price_proxy
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

FIT = HERE / "fit623.json"
FREEZE = HERE / "freeze623.json"
RESULTS = HERE / "results623.json"
FIT_YEARS = dict(NIFTY=("2024", "2025"), SENSEX=("2025",))
TEST_YEAR = "2026"
FIRST, END = 780, 880                      # decision minutes 13:00 .. 14:39
CELLS = ((780, 810), (810, 840), (840, 870), (870, 880))
HOLDS = (8, 30)
PRIMARY_HOLD = 8
SEED, ALPHA, MIN_PER_GROUP, MIN_DATES = 623, .025, 5, 20
CLOSE_MINUTE = 930                         # 15:30


def cell_of(minute):
    for n, (low, high) in enumerate(CELLS):
        if low <= minute < high:
            return n
    raise ValueError(minute)


def pairs_listed(tape):
    columns = {}
    for j, (strike, kind) in enumerate(zip(tape.strikes, tape.kinds)):
        columns.setdefault(float(strike), {})[int(kind)] = j
    return {k: (v[1], v[-1]) for k, v in columns.items() if 1 in v and -1 in v}


def ratio_at(tape, listed, i):
    """(facts, None) or (None, why the minute is skipped); reads slots <= i only."""
    close = tape.close[i]
    if not np.isfinite(close):
        return None, "NO_INDEX"
    strike = min(listed, key=lambda k: (abs(k - close), k))
    columns = listed[strike]
    legs = [tape.q[i, j] for j in columns]
    if not all(np.isfinite(leg[3]) and np.isfinite(leg[4]) and leg[4] > 0 for leg in legs):
        return None, "LEG_NOT_TRADED"
    sigma = data13.sigma(tape.close[i - 30:i + 1], 30)
    if not np.isfinite(sigma) or sigma <= 0:
        return None, "NO_SIGMA"
    minute = int(tape.minute[i])
    ratio = float((legs[0][3] + legs[1][3]) / (sigma * sqrt(CLOSE_MINUTE - minute)))
    return dict(minute=minute, slot=int(i), strike=strike, ratio=ratio, sigma=float(sigma),
                ce=float(legs[0][3]), pe=float(legs[1][3])), None


def minutes_of(tape):
    listed = pairs_listed(tape)
    out, skipped = [], {}
    for i in range(30, tape.n):
        if not FIRST <= tape.minute[i] < END:
            continue
        facts, why = ratio_at(tape, listed, i)
        if facts is None:
            skipped[why] = skipped.get(why, 0) + 1
        else:
            out.append(facts)
    return out, skipped


def panels(index, years):
    """The panel tapes of these years only (the same dates `minute_inputs.panels` yields).

    `panels` there loads every year; here a date outside `years` is never loaded.
    """
    S.M.data8.L7.L5.install()
    out = []
    for day, row in sorted(S.M.roster()[index].items()):
        if (day[:4] not in years or day < "2024-01-01" or S.M.protected(index, day)
                or row["tariff_component_proxy"] is None):
            continue
        out.append((day, S.M.session(index, day)))
    return out


def causal(days, seed=623, per_day=12):
    """Corrupting every slot after T must not change T; corrupting slot T must."""
    rng = random.Random(seed)
    checked = changed_by_later = control_changed = 0
    for _, tape in days:
        listed = pairs_listed(tape)
        found, _ = minutes_of(tape)
        for facts in rng.sample(found, min(per_day, len(found))):
            i = facts["slot"]
            other = copy.copy(tape)
            other.q, other.close = tape.q.copy(), tape.close.copy()
            other.q[i + 1:] *= rng.uniform(.3, 2.5)
            other.close[i + 1:] *= rng.uniform(.9, 1.1)
            changed_by_later += ratio_at(other, listed, i)[0] != facts
            other.q, other.close = tape.q.copy(), tape.close.copy()
            other.q[i, :, 3] *= 1.37
            control_changed += ratio_at(other, listed, i)[0] != facts
            checked += 1
    return dict(minutes_checked=checked, changed_by_later_rows=int(changed_by_later),
                control_changed=int(control_changed))


def cuts_of(ratios):
    return [float(np.quantile(ratios, 1 / 3)), float(np.quantile(ratios, 2 / 3))]


def fit(target):
    out = dict(family="EN623", stage="FIT_RATIOS_ONLY", returns_read=False, indices={})
    for index in INDICES:
        days = panels(index, FIT_YEARS[index])
        cells = [[] for _ in CELLS]
        skipped, per_day = {}, {}
        for day, tape in days:
            found, why = minutes_of(tape)
            per_day[day] = found
            for k, v in why.items():
                skipped[k] = skipped.get(k, 0) + v
            for facts in found:
                cells[cell_of(facts["minute"])].append(facts["ratio"])
        check = causal(days)
        if check["changed_by_later_rows"] or not check["control_changed"]:
            raise AssertionError("The ratio is not causal, or its control never fired")
        out["indices"][index] = dict(
            dates=len(days), fit_years=list(FIT_YEARS[index]), minutes=sum(map(len, cells)), skipped=skipped,
            cuts=[cuts_of(c) for c in cells], cell_minutes=[len(c) for c in cells],
            median_ratio=[float(np.median(c)) for c in cells], causal=check, minute_ratios=per_day)
        print(index, "fit dates", len(days), "minutes", out["indices"][index]["minutes"], "skipped", skipped,
              "cuts", [[round(x, 4) for x in c] for c in out["indices"][index]["cuts"]], "causal", check)
    write_new(HERE / target, out)


# ---------------------------------------------------------------- returns
def tokens(money_tape):
    return {(float(m["strike"]), m["type"]): t for t, m in money_tape.options.items()}


def open_at(money_tape, token, second):
    """The open of the bar starting exactly at `second`, if it traded."""
    for _, bar in money_tape.openings(token, second, second):
        return bar.open
    return None


def leg(money_tape, token, minute, hold, ticks):
    """(premium paid, net) in paise, or None when a bar is missing."""
    spec = money_tape.spec
    entry = open_at(money_tape, token, minute * 60)
    leave = open_at(money_tape, token, (minute + hold) * 60)
    if entry is None or leave is None:
        return None
    paid = price_proxy(entry, spec.tick_paise, ticks, True) * spec.lot_units
    fee = spec.tariff.all(paid, True)
    price = price_proxy(leave, spec.tick_paise, ticks, False)
    if price <= 0:
        return paid, -paid - fee
    gross = price * spec.lot_units
    return paid, gross - spec.tariff.all(gross, False) - paid - fee


def straddle(money_tape, lookup, facts, hold, ticks):
    legs = []
    for right in ("CE", "PE"):
        token = lookup.get((facts["strike"], right))
        found = None if token is None else leg(money_tape, token, facts["minute"], hold, ticks)
        if found is None:
            return None
        legs.append(found)
    paid = sum(p for p, _ in legs)
    return sum(n for _, n in legs) / paid


def priced_days(index, cuts):
    """Every decision minute of every exposed date with its tercile and returns."""
    out = {}
    for day, tape in panels(index, ("2024", "2025", "2026")):
        found, skipped = minutes_of(tape)
        money = S.make_tape(index, day)
        lookup = tokens(money)
        rows = []
        for facts in found:
            low = facts["ratio"] <= cuts[cell_of(facts["minute"])][0]
            rows.append(dict(facts, cheap=bool(low), returns={
                str(h): straddle(money, lookup, facts, h, MARK[index]) for h in HOLDS}))
        out[day] = dict(minutes=rows, skipped=skipped)
    return out


def date_differences(days, years, hold):
    """{date: (cheap mean - other mean, cheap mean, other mean)} for qualifying dates."""
    out = {}
    for day, row in sorted(days.items()):
        if day[:4] not in years:
            continue
        cheap = [m["returns"][str(hold)] for m in row["minutes"]
                 if m["cheap"] and m["returns"][str(hold)] is not None]
        other = [m["returns"][str(hold)] for m in row["minutes"]
                 if not m["cheap"] and m["returns"][str(hold)] is not None]
        if len(cheap) >= MIN_PER_GROUP and len(other) >= MIN_PER_GROUP:
            out[day] = (float(np.mean(cheap) - np.mean(other)), float(np.mean(cheap)), float(np.mean(other)))
    return out


def summary(differences):
    values = [d[0] for d in differences.values()]
    cheap = [d[1] for d in differences.values()]
    other = [d[2] for d in differences.values()]
    if not values:
        return dict(dates=0)
    return dict(dates=len(values), mean_difference=float(np.mean(values)), t=tstat(values),
                p_one_sided=boot_p(values, SEED), mean_without_best_two=without_best_two(values),
                share_of_dates_positive=float(np.mean([v > 0 for v in values])),
                cheap_mean_return=float(np.mean(cheap)), cheap_t=tstat(cheap),
                cheap_mean_without_best_two=without_best_two(cheap),
                other_mean_return=float(np.mean(other)))


def index_pass(row):
    checks = dict(p_below_alpha=row["dates"] > 0 and row["p_one_sided"] < ALPHA,
                  mean_positive=row["dates"] > 0 and row["mean_difference"] > 0,
                  at_least_20_dates=row["dates"] >= MIN_DATES,
                  positive_without_best_two=row["dates"] > 2 and row["mean_without_best_two"] > 0)
    return dict(passes=all(checks.values()), checks=checks)


def verdict(tests):
    passed = all(tests[i]["passes"] for i in INDICES)
    cheap = tests["SENSEX"]["cheap_mean_return"]
    return dict(verdict="PASS" if passed else "FAIL",
                sensex_2026_cheap_mean_return=cheap,
                en633_test_j_opens=bool(passed and cheap is not None and cheap > 0))


def inputs():
    here = [HERE / n for n in ("METHOD623.md", "cheap623.py", "check623.py", "common630.py", "PLAN.md",
                               "fit623.json", "test_623.py", "REGISTRATION628-ADDENDUM-623.md")]
    other = [SIM / "2026-11-29-expiry-en615" / "common615.py", SIM / "2026-11-29-expiry-en604" / "study604.py",
             SIM / "2026-11-29-expiry-en584" / "minute_inputs.py",
             SIM / "2026-11-29-expiry-en584" / "benchmark-counts.json",
             SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json",
             SIM / "2026-11-20-expiry-en146" / "data13.py"]
    other += sorted(p for p in (SIM / "expiry_replay").glob("*.py") if not p.name.startswith("test_"))
    return here + other + list(GOVERNING)


def binding():
    return dict(family="EN623", files=hashes(inputs()), marks=MARK, holds=list(HOLDS), seed=SEED, alpha=ALPHA,
                cuts={i: read(FIT)["indices"][i]["cuts"] for i in INDICES},
                python=platform.python_version(), numpy=np.__version__)


def run(target):
    committed(FREEZE)
    if read(FREEZE) != binding():
        raise ValueError("Frozen inputs or method differ")
    if RESULTS.exists():
        raise FileExistsError("EN623 was already scored")
    fitted = read(FIT)["indices"]
    out = {}
    for index in INDICES:
        days = priced_days(index, fitted[index]["cuts"])
        for day, found in fitted[index]["minute_ratios"].items():
            mine = [{k: m[k] for k in found[0]} for m in days[day]["minutes"]] if found else []
            if mine != found:
                raise AssertionError("Fit-period ratios differ from the committed fit " + day)
        parts = {}
        for label, years in (("test_2026", (TEST_YEAR,)), ("fit_period_in_sample", ("2024", "2025"))):
            for hold in HOLDS:
                found = date_differences(days, years, hold)
                row = summary(found)
                row["minutes_cheap"] = sum(m["cheap"] and m["returns"][str(hold)] is not None
                                           for d, r in days.items() if d[:4] in years for m in r["minutes"])
                row["minutes_priced"] = sum(m["returns"][str(hold)] is not None
                                            for d, r in days.items() if d[:4] in years for m in r["minutes"])
                parts[f"{label}|{hold}m"] = dict(summary=row, by_date={d: list(v) for d, v in found.items()})
        test = parts[f"test_2026|{PRIMARY_HOLD}m"]["summary"]
        out[index] = dict(parts=parts, test=dict(index_pass(test), cheap_mean_return=test.get("cheap_mean_return")),
                          unpriced_minutes=sum(m["returns"][str(PRIMARY_HOLD)] is None
                                               for r in days.values() for m in r["minutes"]),
                          skipped_minutes={k: sum(r["skipped"].get(k, 0) for r in days.values())
                                           for k in ("NO_INDEX", "LEG_NOT_TRADED", "NO_SIGMA")},
                          days=days)
    value = dict(family="EN623", freeze_sha256=digest(FREEZE), units="return = net / premium paid",
                 indices=out, result=verdict({i: out[i]["test"] for i in INDICES}),
                 note="Exposed dates. A map, not an account. No trading rule follows from it alone.")
    write_new(HERE / target, value)
    for index in INDICES:
        row = out[index]["parts"][f"test_2026|{PRIMARY_HOLD}m"]["summary"]
        print(index, {k: row[k] for k in ("dates", "mean_difference", "p_one_sided", "cheap_mean_return")})
    print(value["result"])


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        fit(sys.argv[2])
    elif sys.argv[1] == "freeze":
        write_new(FREEZE, binding())
        print("freeze written")
    elif sys.argv[1] == "run":
        run(sys.argv[2])
    else:
        raise ValueError(sys.argv[1])
