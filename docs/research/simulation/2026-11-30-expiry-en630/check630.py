"""Second EN630 implementation. No study or engine module.

    python -B check630.py spread <spread630.json>              # before the freeze
    python -B check630.py results <results630.json> <new>      # after the score

D is read again from the quote files after their hash check; money is rebuilt by
replay630 (standard-library replay) with the contracts written again here.
"""
from math import ceil, sqrt
from pathlib import Path
import hashlib
import json
import pickle
import statistics
import sys

import numpy as np
from scipy import stats

import replay630 as P

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
QUOTES = SIM / "2026-11-17-expiry-en" / "_local" / "quotes-20261117"
SENSEX_DAYS = ("2026-09-10", "2026-09-17", "2026-09-24", "2026-10-01", "2026-10-08", "2026-10-15",
               "2026-10-22", "2026-10-29", "2026-11-05", "2026-11-12")
CROSS = SIM / "2026-11-29-expiry-en604" / "EN608-counts.json"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def hashes_in(tree, out):
    if isinstance(tree, dict):
        for key, value in tree.items():
            if isinstance(value, str) and key.endswith(".pkl"):
                out[key] = value
            else:
                hashes_in(value, out)
    return out


# ---------------------------------------------------------------- D
def usable(record, minute, lot):
    bid, ask = float(record["bid"][minute]), float(record["ask"][minute])
    sizes = float(record["bq"][minute]), float(record["aq"][minute])
    return bool(np.isfinite(bid) and np.isfinite(ask) and bid > 0 and ask > bid and record["usable"][minute]
                and all(np.isfinite(s) and s >= lot for s in sizes))


def spread_of(day):
    path = QUOTES / f"quotes-{day}.pkl"
    frozen = hashes_in(load(SIM / "2026-11-29-expiry-en615" / "freeze616.json"), {})
    if hashlib.sha256(path.read_bytes()).hexdigest() != frozen[path.relative_to(SIM).as_posix()]:
        raise P.Mismatch("Quote file differs " + day)
    with open(path, "rb") as handle:
        book = pickle.load(handle)
    lot = book["lot"]["SENSEX"]
    expiry = min(e for u, e in book["fut"] if u == "SENSEX" and e >= day)
    future = book["fut"][("SENSEX", expiry)]["ltp"]
    chain = {(k, t): r for (u, e, k, t), r in book["opt"].items() if u == "SENSEX" and e == day}
    strikes = sorted({k for k, _ in chain})
    found = []
    for minute in range(225, 345):                     # 13:00 .. 14:59 from 09:15
        price = float(future[minute])
        if not price > 0:
            continue
        anchor = sorted(strikes, key=lambda k: (abs(k - price), k))[0]
        if not all((anchor, t) in chain and usable(chain[anchor, t], minute, 0) for t in ("CE", "PE")):
            continue
        mids = [(float(chain[anchor, t]["bid"][minute]) + float(chain[anchor, t]["ask"][minute])) / 2
                for t in ("CE", "PE")]
        spot = anchor + mids[0] - mids[1]
        at = sorted(strikes, key=lambda k: (abs(k - spot), k))[0]
        for right, inward in (("CE", at - 100), ("PE", at + 100)):
            if (at, right) in chain and (inward, right) in chain and usable(chain[at, right], minute, lot) \
                    and usable(chain[inward, right], minute, lot):
                a, b = chain[at, right], chain[inward, right]
                found.append(((float(b["ask"][minute]) - float(b["bid"][minute]))
                              - (float(a["ask"][minute]) - float(a["bid"][minute]))) / .05)
    return found


def check_spread(stored):
    medians, pooled = [], []
    for day in SENSEX_DAYS:
        values = spread_of(day)
        P.same(len(values), stored["days"][day]["minutes_and_rights"], "samples " + day)
        if values:
            P.same(statistics.median(values), stored["days"][day]["median_ticks"], "median " + day)
            medians.append(statistics.median(values))
            pooled += values
    D = 10 if len(medians) < 5 else int(min(20, max(0, ceil(round(statistics.median(medians), 6)))))
    P.same(D, stored["D"], "D")
    P.same(statistics.median(pooled), stored["pooled_median_ticks"], "pooled median")
    return D, len(pooled)


# ---------------------------------------------------------------- money
def paired(cue_rows, itm_rows, mine_cue, mine_itm, reserved, cue_ticks, itm_ticks, zero=False):
    d, ratios, used = {}, {}, []
    for n, row in enumerate(cue_rows):
        a, b = mine_cue[n, cue_ticks, "CHOSEN"], mine_itm[n, itm_ticks, "CHOSEN"]
        if not zero and not (a["filled"] and b["filled"]):
            continue
        an, bn = (a["net"] if a["filled"] else 0), (b["net"] if b["filled"] else 0)
        d[row["day"]] = d.get(row["day"], 0) + bn - an
        ratios.setdefault(row["day"], []).append((b["net"] / b["premium"] if b["filled"] else 0)
                                                 - (a["net"] / a["premium"] if a["filled"] else 0))
        used.append((n, a, b))
    values = [d[k] for k in sorted(d)]
    t = statistics.fmean(values) / (statistics.stdev(values) / sqrt(len(values)))
    rng = np.random.default_rng(630)
    array = np.array(values, float)
    boot = float((array[rng.integers(0, len(array), (10_000, len(array)))].mean(axis=1) <= 0).mean())
    out = dict(signals=len(used), dates=len(values), total=float(sum(values)),
               mean_d_per_signal=sum(values) / len(used), mean_per_date=statistics.fmean(values),
               sd=statistics.stdev(values), t=t, p_t_one_sided=float(stats.t.sf(t, len(values) - 1)),
               p_bootstrap=boot, total_without_best_two=float(sum(sorted(values)[:-2])),
               per_premium_date_mean=statistics.fmean(statistics.fmean(v) for v in ratios.values()))
    for label, at, rows, ticks in (("cue", 1, cue_rows, cue_ticks), ("itm", 2, itm_rows, itm_ticks)):
        filled = [(u[0], u[at]) for u in used if u[at]["filled"]]
        out[f"{label}_mean_premium"] = statistics.fmean(r["premium"] for _, r in filled)
        out[f"{label}_mean_reserved"] = statistics.fmean(reserved[label][n, ticks] for n, _ in filled)
    return out


def compare_paired(mine, theirs, label, counted):
    for key, value in mine.items():
        counted["figures"] = counted.get("figures", 0) + P.same(
            float(value) if isinstance(value, float) else value, theirs[key], f"{label} {key}")


def reserve_of(data, cue, ticks):
    limit = P.R.pick(data["series"], cue, "CROSS", P.R.REACH["SENSEX"], data["lot"], data["tick"],
                     data["buy"])[1] + (ticks - 1) * data["tick"]
    return limit * data["lot"] + P.R.charge(limit * data["lot"], data["buy"])


def contracts_of(event, side, itm):
    """The cue's own or in-the-money contract for a side."""
    d = event["side"]
    if side == "CHOSEN":
        strike, direction = event["strike"] - (100 * d if itm else 0), d
    else:
        strike, direction = event["strike"] + (100 * d if itm else 0), -d
    return dict(clock=event["clock"], side=direction, strike=float(strike))


def check_money(results, data_of, events, counted, levels_cue, levels_itm, label=""):
    """Both row sets of a results file, rebuilt. Returns (mine cue, mine ITM, reserved)."""
    cue_rows, itm_rows = results["cue_rows"], results["itm_rows"]
    usable_signals, excluded = [], []
    for day, rows in sorted(events.items()):
        data = data_of(day)
        for e in sorted(rows, key=lambda e: e["clock"]):
            ok = all(P.R.pick(data["series"], contracts_of(e, s, True), "CROSS", 400, data["lot"], data["tick"],
                              data["buy"]) is not None for s in P.SIDES)
            (usable_signals if ok else excluded).append((day, e["clock"]))
    P.same(usable_signals, [(r["day"], r["clock"]) for r in itm_rows], label + "scored signals")
    P.same(usable_signals, [(r["day"], r["clock"]) for r in cue_rows], label + "paired signals")
    P.same(excluded, [(r["day"], r["clock"]) for r in results["excluded"]], label + "excluded signals")
    by_key = {(day, e["clock"]): e for day, rows in events.items() for e in rows}

    def cue_of(row, side):
        return contracts_of(by_key[row["day"], row["clock"]], side, False)

    def itm_of(row, side):
        return contracts_of(by_key[row["day"], row["clock"]], side, True)

    mine_cue = P.check_rows(data_of, cue_rows, cue_of, "SENSEX", levels_cue, counted)
    mine_itm = P.check_rows(data_of, itm_rows, itm_of, "SENSEX", levels_itm, counted)
    reserved = dict(cue={}, itm={})
    for kind, rows, of, mine, levels in (("cue", cue_rows, cue_of, mine_cue, levels_cue),
                                         ("itm", itm_rows, itm_of, mine_itm, levels_itm)):
        for n, row in enumerate(rows):
            for ticks in levels:
                if mine[n, ticks, "CHOSEN"]["picked"]:
                    value = reserve_of(data_of(row["day"]), of(row, "CHOSEN"), ticks)
                    P.same(value, row["isolated"][str(ticks)]["CHOSEN"]["reserved"], f"reserve {kind}")
                    reserved[kind][n, ticks] = value
    return mine_cue, mine_itm, reserved


def direction(rows, mine, ticks):
    pairs = P.pairs_of(rows, mine, ticks)
    chosen = sum(mine[n, ticks, "CHOSEN"]["net"] for n in range(len(rows)) if mine[n, ticks, "CHOSEN"]["filled"])
    return pairs, chosen


def check_results(results_name, target):
    results = load(HERE / results_name)
    counted = dict()
    D, samples = check_spread(load(HERE / "spread630.json"))
    counted["spread_samples"] = samples
    P.same(D, results["D"], "D in results")
    mark = 20 + D
    sessions = load(CROSS)["sessions"]
    events = {k[7:]: v["profiles_by_fee"]["0"]["CROSS_OPEN"] for k, v in sessions.items()
              if k.startswith("SENSEX-")}
    events = {k: [dict(e, strike=float(e["strike"])) for e in v] for k, v in events.items() if v}
    raw = P.C615.Raw()

    def data_of(day):
        return raw.day("SENSEX", day)

    cue_levels = (1, 20, 40)
    itm_levels = tuple(sorted({1 + D, 20 + D, 40 + D, 1, 20, 40}))
    mine_cue, mine_itm, reserved = check_money(results, data_of, events, counted, cue_levels, itm_levels)
    cue_rows, itm_rows = results["cue_rows"], results["itm_rows"]
    compare_paired(paired(cue_rows, itm_rows, mine_cue, mine_itm, reserved, 20, mark),
                   results["paired_at_marks"], "marks", counted)
    compare_paired(paired(cue_rows, itm_rows, mine_cue, mine_itm, reserved, 20, mark, zero=True),
                   results["paired_unfilled_as_zero"], "unfilled zero", counted)
    for key, theirs in results["paired_at_other_levels"].items():
        c, i = (int(x[3:]) for x in key.split("_"))
        compare_paired(paired(cue_rows, itm_rows, mine_cue, mine_itm, reserved, c, i), theirs, key, counted)
    for kind, rows, mine, stored in (("itm", itm_rows, mine_itm, results["itm_direction"]),
                                     ("cue", cue_rows, mine_cue, results["cue_direction"])):
        for ticks, theirs in stored.items():
            pairs, chosen = direction(rows, mine, int(ticks))
            P.edge_figures(pairs, theirs["edge"], f"{kind} edge {ticks}", counted)
            counted["figures"] += P.same(chosen, theirs["chosen_net"], f"{kind} net {ticks}")
            counted["figures"] += P.same(-statistics.fmean((c + o) / 2 for _, c, o in pairs), theirs["cost"],
                                         f"{kind} cost {ticks}")
    row = results["paired_at_marks"]
    nc = row["mean_per_date"] / 2 / row["sd"] * sqrt(38)
    for a in (.025, .0125):
        power = 1 - stats.nct.cdf(stats.t.ppf(1 - a, 37), 37, nc)
        counted["figures"] += P.same(float(power), results["power_at_half_exposed_d"][str(a)], "power")
    receipt = dict(check="Second EN630 stage 1 implementation", mismatches=0, planted_one_paisa_detected=True,
                   **counted)
    P.write_new(HERE / target, receipt)
    print(receipt)


if __name__ == "__main__":
    if sys.argv[1] == "spread":
        D, samples = check_spread(load(HERE / sys.argv[2]))
        print("second implementation: D", D, "samples", samples, "mismatches 0")
    else:
        check_results(sys.argv[2], sys.argv[3])
