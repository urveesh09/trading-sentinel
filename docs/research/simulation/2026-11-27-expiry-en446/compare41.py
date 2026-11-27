"""Matched-entry controls and corrected gross-versus-net ranking diagnostics."""
from collections import Counter

import numpy as np

from common41 import ARMS, F, HERE, OLD, OUT, R, drive, freeze, sha, tapes, verify
from repair41 import roster, splits, panel, select
from action41 import C
from core40 import L
import wallet41 as W

STAGE = "comparisons"


def inputs():
    return {name: sha(HERE / name) for name in ("deterministic-index.json", "repair-index.json",
                                                "session-index.json", "learn-index.json")}


def gross(t, action, result):
    if result.filled is None:
        return 0
    return round(((result.sell or 0.)-result.buy)*C.R.L4.spec_of(t).lot*100)


def gross_values(rows, tape_map, arm):
    return np.array([gross(tape_map[r.index, r.date], r.action, F.outcome(tape_map, r, arm))
                     for r in rows], float)


def train_gross(rows, case, tape_map, arm):
    mat, weights = F.design(rows, case), F.train_weights(rows)
    mean, scale = F.standard(mat, weights)
    ys = gross_values(rows, tape_map, arm)
    if case["normalized"]:
        ys /= np.array([r.action.reserve for r in rows])
    beta = F.ridge((mat-mean)/scale, ys, weights)
    def estimated(sample):
        found = F.apply_ridge((F.design(sample, case)-mean)/scale, beta)
        return found*np.array([r.action.reserve for r in sample]) if case["normalized"] else found
    return estimated


def checked(index, key):
    z = index[key]
    p = OUT / z["file"]
    assert sha(p) == z["sha256"], key
    return R.read(p)


def rank(rows, y):
    return select(rows, y, np.full(y.shape, -np.inf))


def rankings(mapper):
    index = R.read(HERE / "repair-index.json")
    shapes = panel()
    report = {}
    for u in C.books():
        for cell in roster():
            key = u+"|"+cell["id"]
            o = checked(index, key)
            saved = {(r[0], r[1], r[2]): r for r in o["predictions"]}
            counts = Counter()
            windows = []
            for k, (st, fit, cal, test) in enumerate(splits(shapes, u, cell)):
                if "calibration" not in o["windows"][k] or not test:
                    continue
                net_estimates = np.array([saved[r.date, r.action.bar, r.action.side][3] for r in test])
                forecasts = []
                for arm in ARMS:
                    f = train_gross(fit, cell, mapper, arm)
                    raw = f(cal)
                    off = np.average(gross_values(cal, mapper, arm)-raw, weights=F.train_weights(cal))
                    forecasts.append(f(test)+off)
                gross_estimates = np.column_stack(forecasts)
                n, g = rank(test, net_estimates), rank(test, gross_estimates)
                ms = set(n) & set(g)
                empirical = {arm: dict(gross_rank_sum_after_cost=sum(F.outcome(mapper, test[i], arm).net for i in g),
                    net_rank_sum_after_cost=sum(F.outcome(mapper, test[i], arm).net for i in n)) for arm in ARMS}
                counts.update(gross_candidates=len(g), net_candidates=len(n), common=len(ms))
                windows.append(dict(test=st["test_dates"], gross_positive=len(g), net_positive=len(n),
                                    common=len(ms), overlapping_action_diagnostic=empirical))
            report[key] = dict(counts=counts, test_windows=windows)
    return report


def match_policy_paths(index):
    matched = {}
    maps = {"EN447:0001": "CTL447|B|FIXED", "EN447:0002": "CTL447|B|FIXED",
            "EN447:0003": "CTL447|ACTIVE|FIXED", "EN447:0004": "CTL447|ACTIVE|FIXED",
            "EN447:0005": "CTL447|EN437_CENTRAL|FIXED", "EN447:0006": "CTL447|EN437_CENTRAL|FIXED",
            "EN455:0001": "CTL455|IMMEDIATE_TWO_ARRIVALS", "EN455:0003": "CTL455|IMMEDIATE_TWO_ARRIVALS",
            "EN455:0005": "CTL455|IMMEDIATE_TWO_ARRIVALS"}
    for u in C.books():
        store = {z: checked(index, u+"|"+z)["paths"] for z in sorted(set(maps) | set(maps.values()))}
        for key, ref in maps.items():
            pairs = {}
            for arm in ARMS:
                tag = "PRIMARY|"+arm
                one, other = store[key][tag]["days"], store[ref][tag]["days"]
                assert len(one) == len(other)
                pairs[arm] = dict(W.matching(one, other),
                                  new_positive=sum(a["net"] > 0 >= b["net"] for a, b in zip(one, other, strict=True)),
                                  new_negative=sum(a["net"] < 0 <= b["net"] for a, b in zip(one, other, strict=True)),
                                  lost_positive=sum(a["net"] <= 0 < b["net"] for a, b in zip(one, other, strict=True)))
            matched[u+"|"+key] = pairs
    return matched


def canonical(row):
    return tuple((o["kind"], o["bar"], o["decision"], o["price"], o["gross"], o["fee"])
                 for o in row["orders"])


def flat_clock_aliases():
    index = R.read(HERE / "session-index.json")
    results = {}
    for name in index:
        if "CTL" in name:
            continue
        u, key = name.split("|", 1)
        cand, ctl = (checked(index, k) for k in (name, u+"|CTL459_1514|"+key))
        summary = {}
        for path in ("FIXED_DIRECTION|PRIMARY", "RANDOM_SIDE|PRIMARY"):
            for a, x, y in zip(ARMS, cand["fixed_paths"][path], ctl["fixed_paths"][path], strict=True):
                summary[f"{path}|{a}"] = sum(canonical(r) != canonical(s)
                                            for r, s in zip(x["days"], y["days"], strict=True))
        results[name] = summary
    return results


def scope():
    return dict(gross_rank="Earlier fit plus matching dated calibration. Positive vs cash maximin, overlapping action diagnostic.",
                matches=["EN447 oracle versus same clock fixed", "EN455 price wait versus immediate",
                         "EN459 fixed 15:24 versus fixed 15:14"])


def prepare():
    freeze(STAGE, ("compare41.py", "repair41.py", "wallet41.py"), scope(), dict(parent_receipt_shas=inputs()))


def score():
    dest = HERE / "matched-comparisons.json"
    assert not dest.exists()
    z = verify(STAGE, scope())
    assert z["counts"]["parent_receipt_shas"] == inputs()
    matched = match_policy_paths(R.read(HERE / "deterministic-index.json")["rows"])
    flat = flat_clock_aliases()
    gross_results = rankings(tapes())
    R.atomic(dest, dict(matched=matched, external_gross_rank_vs_net=gross_results, flat_policy_order_changes=flat))
    print(len(matched), "paired controls;", len(gross_results), "ranking lanes;", len(flat), "clock comparisons")


if __name__ == "__main__":
    drive(prepare, score)
