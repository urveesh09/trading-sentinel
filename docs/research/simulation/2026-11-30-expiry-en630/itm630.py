"""EN630: one strike in the money, paired with the signal's own contract. METHOD630.md.

    python -B itm630.py spread <spread630.json>   # D from quotes only, before any ITM money
    python -B itm630.py freeze                    # commit before run
    python -B itm630.py run <results630.json>     # stage 1, exposed dates, report only
"""
from math import ceil, sqrt
import platform
import sys

import numpy as np
from scipy import stats

import money606 as MONEY
import money618 as M
import promptfill as PF
import score615 as E
import spread616 as Q
import study604 as S
from common615 import boot_p, tstat
from common630 import GOVERNING, HERE, SIM, hashes
from docs.research.simulation.expiry_replay.engine import reserve
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

SPREAD = HERE / "spread630.json"
FREEZE = HERE / "freeze630.json"
RESULTS = HERE / "results630.json"
EN615_RESULTS = SIM / "2026-11-29-expiry-en615" / "results615.json"
EN616_FREEZE = SIM / "2026-11-29-expiry-en615" / "freeze616.json"
INDEX, STEP, BASE_MARK, SEED = "SENSEX", 100, 20, 630
CUE_LEVELS = (1, 20, 40)
GATE_PAIRS, GATE_DATES = 30, 15
POWER_DATES = 38


# ---------------------------------------------------------------- the contracts
def other(right):
    return "PE" if right == "CE" else "CE"


def itm_events(events):
    """Same side and right, one strike further in the money."""
    return [dict(e, strike=float(e["strike"]) - STEP * e["side"]) for e in events]


def mirror_events(events):
    """The mirrored in-the-money option of the other right."""
    return [dict(e, side=-e["side"], right=other(e["right"]), strike=float(e["strike"]) + STEP * e["side"])
            for e in events]


def itm_policy(tape, events, side):
    """`money606.entry` with a CROSS name: the event's own strike and right are forced."""
    if side == "CHOSEN":
        return MONEY.entry(tape, "CROSS_ITM", itm_events(events))
    return MONEY.entry(tape, "CROSS_ITM_MIRROR", mirror_events(events))


def wanted_contracts(event):
    return dict(CHOSEN=itm_events([event])[0], OPPOSITE=mirror_events([event])[0])


def itm_levels(extra):
    return tuple(sorted({1 + extra, BASE_MARK + extra, 40 + extra, 1, BASE_MARK, 40}))


def bought(tape, result):
    if result.get("token") is None:
        return None
    meta = tape.options[result["token"]]
    return f"{meta['strike']:g}-{meta['type']}"


def single(tape, enter, clock, ticks, wanted):
    """One cue alone; the bought contract must be exactly the wanted one."""
    result = E.isolated(tape, enter, clock, ticks)
    if result["filled"] and bought(tape, result) != f"{wanted['strike']:g}-{wanted['right']}":
        raise AssertionError(f"Bought {bought(tape, result)}, wanted {wanted}")
    intent = E.intent_at(tape, PF.widened(enter, ticks - 1), clock)
    result["reserved"] = None if intent is None else reserve(1, intent.limit, tape.spec.tariff)
    return result


def score_signals(source_tape, events_by_day, extra, cue_levels=CUE_LEVELS):
    """ITM chosen/mirrored and cue-contract chosen/opposite for every usable signal.

    `source_tape(day)` returns the money tape. Returns (cue rows, ITM rows, excluded).
    """
    cue_rows, rows, excluded = [], [], []
    for day, events in sorted(events_by_day.items()):
        tape = source_tape(day)
        for event in sorted(events, key=lambda e: e["clock"]):
            wanted = wanted_contracts(event)
            status = {side: M.contract_status(tape, w) for side, w in wanted.items()}
            if any(v != "USABLE" for v in status.values()):
                excluded.append(dict(day=day, clock=event["clock"], status=status))
                continue
            clock = event["clock"]
            cue_enter = {s: M.policy(tape, events, s) for s in M.SIDES}
            cue_wanted = {s: M.rows([event], s)[0] for s in M.SIDES}
            itm_enter = {s: itm_policy(tape, events, s) for s in M.SIDES}
            cue_row = dict(day=day, clock=clock, side=event["side"], isolated={}, contracts={})
            itm_row = dict(day=day, clock=clock, side=event["side"], isolated={}, contracts={})
            for s in M.SIDES:
                cue_row["contracts"][s] = f"{cue_wanted[s]['strike']:g}-{cue_wanted[s]['right']}"
                itm_row["contracts"][s] = f"{wanted[s]['strike']:g}-{wanted[s]['right']}"
            for ticks in cue_levels:
                cue_row["isolated"][str(ticks)] = {
                    s: single(tape, cue_enter[s], clock, ticks, cue_wanted[s]) for s in M.SIDES}
            for ticks in itm_levels(extra):
                itm_row["isolated"][str(ticks)] = {
                    s: single(tape, itm_enter[s], clock, ticks, wanted[s]) for s in M.SIDES}
            cue_rows.append(cue_row)
            rows.append(itm_row)
    return cue_rows, rows, excluded


# ---------------------------------------------------------------- the paired comparison
def date_stats(by_day):
    values = np.array([by_day[d] for d in sorted(by_day)], float)
    if len(values) < 2:
        return dict(dates=len(values), total=float(values.sum()))
    t = tstat(values)
    return dict(dates=len(values), total=float(values.sum()), mean_per_date=float(values.mean()),
                sd=float(values.std(ddof=1)), t=t,
                p_t_one_sided=None if t is None else float(stats.t.sf(t, len(values) - 1)),
                p_bootstrap=boot_p(values, SEED), total_without_best_two=float(np.sort(values)[:-2].sum()),
                share_of_dates_positive=float(np.mean(values > 0)))


def paired(cue_rows, itm_rows, cue_ticks, itm_ticks, *, unfilled_zero=False):
    """d = ITM net - cue-contract net on the same signals; dates are the unit."""
    d_by_day, ratio_by_day, used = {}, {}, []
    for cue, itm in zip(cue_rows, itm_rows):
        a = cue["isolated"][str(cue_ticks)]["CHOSEN"]
        b = itm["isolated"][str(itm_ticks)]["CHOSEN"]
        if not unfilled_zero and not (a["filled"] and b["filled"]):
            continue
        cue_net, itm_net = (a["net"] if a["filled"] else 0), (b["net"] if b["filled"] else 0)
        cue_ratio = a["net"] / a["premium"] if a["filled"] else 0.0
        itm_ratio = b["net"] / b["premium"] if b["filled"] else 0.0
        d_by_day[cue["day"]] = d_by_day.get(cue["day"], 0) + itm_net - cue_net
        ratio_by_day.setdefault(cue["day"], []).append(itm_ratio - cue_ratio)
        used.append((a, b))
    if not used:
        return dict(signals=0, dates=0)
    out = dict(signals=len(used), **date_stats(d_by_day))
    out["mean_d_per_signal"] = out["total"] / len(used)
    out["per_premium_date_mean"] = float(np.mean([np.mean(v) for v in ratio_by_day.values()]))
    for label, at in (("cue", 0), ("itm", 1)):
        filled = [pair[at] for pair in used if pair[at]["filled"]]
        out[f"{label}_mean_premium"] = float(np.mean([r["premium"] for r in filled]))
        out[f"{label}_mean_reserved"] = float(np.mean([r["reserved"] for r in filled]))
    out["by_year"] = {y: sum(v for d, v in d_by_day.items() if d[:4] == y)
                      for y in sorted({d[:4] for d in d_by_day})}
    return out


def itm_direction(itm_rows, ticks):
    """Chosen ITM against its mirrored option: edge, cost and chosen net."""
    pairs, chosen_net, fills = [], 0, 0
    for row in itm_rows:
        c, o = (row["isolated"][str(ticks)][s] for s in M.SIDES)
        if c["filled"]:
            chosen_net += c["net"]
            fills += 1
        if c["filled"] and o["filled"]:
            pairs.append((row["day"], c["net"], o["net"]))
    return dict(edge=E.edge(pairs), cost=None if not pairs else
                -float(np.mean([(c + o) / 2 for _, c, o in pairs])), chosen_net=chosen_net, chosen_fills=fills,
                opposite_net=sum(r["isolated"][str(ticks)]["OPPOSITE"]["net"] for r in itm_rows
                                 if r["isolated"][str(ticks)]["OPPOSITE"]["filled"]))


def test_i(found, itm_chosen_net, alpha):
    """The plan's PASS for test (i); `found` is `paired` at the marks."""
    support = found["signals"] >= GATE_PAIRS and found["dates"] >= GATE_DATES
    if not support:
        return dict(verdict="SUPPORT_BLOCKED", alpha=alpha, checks=dict(support=False))
    checks = dict(support=True,
                  t_p_below_alpha=found["p_t_one_sided"] is not None and found["p_t_one_sided"] < alpha,
                  bootstrap_p_below_alpha=found["p_bootstrap"] < alpha,
                  d_positive_without_best_two=found["total_without_best_two"] > 0,
                  itm_chosen_net_positive=itm_chosen_net > 0,
                  per_premium_positive=found["per_premium_date_mean"] > 0)
    verdict = "REJECTED" if found["total"] <= 0 else "PASS" if all(checks.values()) else "NOT_SHOWN"
    return dict(verdict=verdict, alpha=alpha, checks=checks)


def power_half(found, dates=POWER_DATES):
    """Power of the one-sided t condition alone at half the exposed mean date-sum d."""
    effect = found["mean_per_date"] / 2 / found["sd"] * sqrt(dates)
    return {str(a): float(1 - stats.nct.cdf(stats.t.ppf(1 - a, dates - 1), dates - 1, effect))
            for a in (.025, .0125)}


# ---------------------------------------------------------------- D from quotes
def minute_differences(book, day):
    """{minute: [(right, ITM spread - cue-strike spread in ticks)]} under EN616's quote rules."""
    lot = book["lot"][INDEX]
    future = book["fut"][(INDEX, min(e for u, e in book["fut"] if u == INDEX and e >= day))]
    options = {(k, t): r for (u, e, k, t), r in book["opt"].items() if u == INDEX and e == day}
    strikes = sorted({k for k, _ in options})
    out = []
    for minute in Q.MINUTES:
        price = float(future["ltp"][minute])
        if not (np.isfinite(price) and price > 0):
            continue
        nearest = min(strikes, key=lambda k: (abs(k - price), k))
        legs = [options.get((nearest, t)) for t in ("CE", "PE")]
        if not all(Q.two_sided_usable(leg, minute) for leg in legs):
            continue
        spot = nearest + Q.mid(legs[0], minute) - Q.mid(legs[1], minute)
        cue = min(strikes, key=lambda k: (abs(k - spot), k))
        for right, sign in (("CE", -1), ("PE", 1)):
            pair = [options.get((cue, right)), options.get((cue + sign * STEP, right))]
            if any(Q.state(r, minute, lot) != "counted" for r in pair):
                continue
            spreads = [float(r["ask"][minute]) - float(r["bid"][minute]) for r in pair]
            out.append((int(minute), right, (spreads[1] - spreads[0]) / Q.TICK))
    return out


def allowance(date_medians):
    """D from the date medians: ceil of their median, 0..20; 10 with under five dates."""
    if len(date_medians) < 5:
        return 10
    return int(min(20, max(0, ceil(round(float(np.median(date_medians)), 6)))))


def spread(target):
    frozen = read(EN616_FREEZE)
    days, pooled, medians = {}, [], []
    for day in Q.DAYS[INDEX]:
        path = Q.quote_path(day)
        key = path.relative_to(SIM).as_posix()
        if digest(path) != find_hash(frozen, key):
            raise ValueError("A quote file differs from EN616's freeze " + day)
        book = Q.load_day(day)
        problem = Q.structure_problem(book, INDEX, day)
        if problem:
            days[day] = dict(sha256=digest(path), problem=problem)
            continue
        found = minute_differences(book, day)
        values = [v for _, _, v in found]
        days[day] = dict(sha256=digest(path), minutes_and_rights=len(found),
                         median_ticks=None if not values else float(np.median(values)))
        if values:
            medians.append(float(np.median(values)))
            pooled += values
    value = dict(family="EN630", stage="SPREAD_ONLY", money_read=False, label=Q.LABEL, index=INDEX,
                 days=days, dates_with_pairs=len(medians), median_over_dates_ticks=float(np.median(medians))
                 if medians else None, pooled_median_ticks=float(np.median(pooled)) if pooled else None,
                 pooled_samples=len(pooled), D=allowance(medians))
    write_new(HERE / target, value)
    print("D", value["D"], "dates", len(medians), "median over dates", value["median_over_dates_ticks"],
          "pooled", value["pooled_median_ticks"], "samples", len(pooled))
    for day, row in days.items():
        print(day, {k: v for k, v in row.items() if k != "sha256"})


def find_hash(tree, key):
    if isinstance(tree, dict):
        if key in tree:
            return tree[key]
        for value in tree.values():
            found = find_hash(value, key)
            if found:
                return found
    return None


# ---------------------------------------------------------------- stage 1
def inputs():
    here = [HERE / n for n in ("METHOD630.md", "PLAN.md", "itm630.py", "check630.py", "test_630.py",
                               "spread630.json", "common630.py", "replay630.py")]
    other = [SIM / "2026-11-30-expiry-en618" / "money618.py", SIM / "2026-11-29-expiry-en615" / "score615.py",
             SIM / "2026-11-29-expiry-en615" / "spread616.py", EN615_RESULTS, EN616_FREEZE,
             SIM / "2026-11-29-expiry-sensex-open" / "promptfill.py",
             SIM / "2026-11-29-expiry-en604" / "money606.py", SIM / "2026-11-29-expiry-en604" / "study604.py",
             SIM / "2026-11-29-expiry-en615" / "check615.py", SIM / "2026-11-29-expiry-en615" / "check615_v2.py",
             SIM / "2026-11-29-expiry-sensex-open" / "recompute_pf.py"]
    other += sorted(p for p in (SIM / "expiry_replay").glob("*.py") if not p.name.startswith("test_"))
    return here + other + list(GOVERNING)


def binding():
    return dict(family="EN630", stage=1, files=hashes(inputs()), D=read(SPREAD)["D"], mark=BASE_MARK,
                itm_levels=list(itm_levels(read(SPREAD)["D"])), cue_levels=list(CUE_LEVELS), seed=SEED,
                python=platform.python_version(), numpy=np.__version__)


def run(target):
    committed(FREEZE)
    if read(FREEZE) != binding():
        raise ValueError("Frozen inputs or method differ")
    if RESULTS.exists():
        raise FileExistsError("EN630 stage 1 was already scored")
    extra = read(SPREAD)["D"]
    events = PF.cross_cues()
    tapes = {}

    def tape_of(day):
        if day not in tapes:
            tapes[day] = S.make_tape(INDEX, day)
        return tapes[day]

    cue_rows, itm_rows, excluded = score_signals(tape_of, {d: v for d, v in events.items() if v}, extra)
    parity = en615_parity(cue_rows)
    mark = BASE_MARK + extra
    value = dict(
        family="EN630", stage=1, freeze_sha256=digest(FREEZE), units="paise unless stated", D=extra,
        itm_mark=mark, signals=sum(map(len, events.values())), scored=len(cue_rows), excluded=excluded,
        en615_parity=parity,
        paired_at_marks=paired(cue_rows, itm_rows, BASE_MARK, mark),
        paired_unfilled_as_zero=paired(cue_rows, itm_rows, BASE_MARK, mark, unfilled_zero=True),
        paired_at_other_levels={f"cue{c}_itm{i}": paired(cue_rows, itm_rows, c, i)
                                for c, i in ((1, 1 + extra), (40, 40 + extra), (1, 1), (20, 20), (40, 40))},
        itm_direction={str(t): itm_direction(itm_rows, t) for t in itm_levels(extra)},
        cue_direction={str(t): itm_direction(cue_rows, t) for t in CUE_LEVELS},
        cue_rows=cue_rows, itm_rows=itm_rows,
        note="Exposed dates, report only: it cannot pass and cannot change the rule.")
    value["power_at_half_exposed_d"] = power_half(value["paired_at_marks"])
    write_new(HERE / target, value)
    row = value["paired_at_marks"]
    print({k: row[k] for k in ("signals", "dates", "total", "mean_d_per_signal", "sd", "t", "p_bootstrap",
                               "total_without_best_two", "per_premium_date_mean")})
    print("power", value["power_at_half_exposed_d"], "excluded", len(excluded), "parity", parity)


def en615_parity(cue_rows):
    """The cue-contract buys must equal EN615's stored single purchases."""
    stored = {(r["day"], r["clock"]): r for r in read(EN615_RESULTS)["cue_rows"]["CROSS|SENSEX"]}
    compared = 0
    for row in cue_rows:
        theirs = stored[row["day"], row["clock"]]
        for ticks in CUE_LEVELS:
            for s in M.SIDES:
                a, b = row["isolated"][str(ticks)][s], theirs["isolated"][str(ticks)][s]
                if any(a.get(k) != b.get(k) for k in ("attempted", "filled", "net", "premium", "entry", "exit")):
                    raise AssertionError(f"Cue buy differs from EN615 {row['day']} {row['clock']} {s} {ticks}")
                compared += 1
    return dict(purchases_equal_to_en615=compared)


if __name__ == "__main__":
    if sys.argv[1] == "spread":
        spread(sys.argv[2])
    elif sys.argv[1] == "freeze":
        write_new(FREEZE, binding())
        print("freeze written")
    elif sys.argv[1] == "run":
        run(sys.argv[2])
    else:
        raise ValueError(sys.argv[1])
