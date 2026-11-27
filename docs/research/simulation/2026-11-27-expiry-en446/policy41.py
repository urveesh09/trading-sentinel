"""EN456 bounded nested search over complete one-lot policies."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from statistics import mean

import numpy as np

from action41 import C, outcomes
from common41 import A, ARMS, CELLS, HERE, R, drive, freeze, record, tapes, verify
from held41 import sell_after
from learn41 import market_panel
from repair41 import gate_reason
import wallet41 as W

STAGE = "policy"
RULES = ("PROGRESS", "PROGRESS_EROSION", "PROGRESS_CLOCK")
QUARTILES = (.25, .50, .75)
HELD = ("STALL_WITH_LOSS", "PRE_FLAT_LOSS")


@dataclass(frozen=True)
class Rule:
    path: str
    cut: tuple
    held: str | None = None


@lru_cache(maxsize=1)
def panel():
    return market_panel("ORDERED_PREMIUM", 12, 20, True, False)


def state(row):
    x = row.features
    return (x[8], x[-2] - x[-1], x[0])


def enumerate_rules(rows, mode):
    x = np.array([state(r) for r in rows])
    for q in QUARTILES:
        cuts = tuple(np.quantile(x, q, axis=0).tolist())
        for rule in RULES:
            for held in HELD if mode == "TWO_STATE_RULE_LIST" else (None,):
                yield Rule(rule, cuts, held)


def admissions(data, u, dates, rule):
    by = defaultdict(list)
    for day in dates:
        same = defaultdict(list)
        for r in data[u, day]:
            if not r.event:
                continue
            move, erosion, clock = state(r)
            cx, cy, cz = rule.cut
            if move <= max(0., cx):
                continue
            if rule.path == "PROGRESS_EROSION" and erosion > cy:
                continue
            if rule.path == "PROGRESS_CLOCK" and clock < cz:
                continue
            same[r.action.bar].append((move, r.action.side, r.action))
        by[day] = [max(z, key=lambda x: x[:2])[2] for _, z in sorted(same.items())]
    return by


def active_exit(rules):
    def evaluate(t, action, arm):
        out = outcomes(t, action, arm)
        rule = rules.get(t.day)
        if rule is None or not rule.held or out.filled is None or out.decision is None:
            return out
        for k in range(out.filled+5, out.decision):
            age = int(t.minute[k]-t.minute[out.filled])
            if age % 5:
                continue
            sp = C.R.L4.spec_of(t)
            px = t.q[k, action.j, 3]
            if not np.isfinite(px) or px <= 0:
                continue
            bid = C.R.L4.bid_of(px)
            net = C.L.gross(sp, bid) - C.L.fee(sp, bid, False) - C.L.gross(
                sp, out.buy) - C.L.fee(sp, out.buy, True)
            progress = action.side * (t.close[k]-t.x[out.filled, 0])
            if net < 0 and (progress <= 0 if rule.held == "STALL_WITH_LOSS" else action.flat-t.minute[k] <= 20):
                return sell_after(t, action, out, k, arm)
        return out
    return evaluate


def cash_path(u, dates, by, choices, tape_map, floor):
    value = active_exit(choices)
    return [W.path([tape_map[u, d] for d in dates], by, arm, floor, evaluator=value) for arm in ARMS]


def score_objective(wallet, by, penalize, gross=False):
    friction = {(a.date, a.bar): a.cost for day in by.values() for a in day}
    daily, orders = [], 0
    for row in wallet["days"]:
        equivalent_orders = row["orders"]
        orders += len(equivalent_orders)
        adjustment = (sum(friction[row["day"], z["decision"]] for z in equivalent_orders if z["kind"] == "BUY")
                      if penalize else 0)
        daily.append(row["net"] + (row["expenses"] if gross else 0) - adjustment)
    q = max(1, (len(daily)+4)//5)
    return mean(daily) + .25 * min(0, mean(sorted(daily)[:q])), orders


def bounds(data, u):
    own = [t.day for t in C.books()[u]]
    for start in range(70, len(own), 5):
        fit = own[max(0, start-90):start-10]
        cal, test = own[start-10:start], own[start:start+5]
        active = [d for d in fit if any(r.grid for r in data[u, d])]
        fitting, validation = active[:-15], active[-15:]
        mask = dict(fit=active, threshold_fit=fitting, nested_validation=validation, cal=cal, test=test,
                    cal_dates=sum(any(r.event for r in data[u, d]) for d in cal),
                    threshold_rows=sum(sum(r.grid for r in data[u, d]) for d in fitting))
        yield mask


def search(data, u, fit_rows, window, tape_map, cell, gross=False):
    p = cell["parameters"]
    dates = window["nested_validation"]
    ranked = []
    for rule in enumerate_rules(fit_rows, p["policy"]):
        by = admissions(data, u, dates, rule)
        books = cash_path(u, dates, by, {d: rule for d in dates}, tape_map, A.MANDATES["PRIMARY"])
        raw = [score_objective(v, by, p["extra_turnover_penalty_C"], gross) for v in books]
        ranked.append((min(v[0] for v in raw), -sum(v[1] for v in raw), rule, raw))
    return max(ranked, key=lambda v: v[:2])[2], [(vars(rule), values, utility, -count) for utility, count, rule, values in ranked]


def run_cell(data, u, cell, tape_map, gross=False):
    votes, calibration, final, choices = [], [], {}, {}
    for b in bounds(data, u):
        note = dict(b, gate="INCONCLUSIVE_SUPPORT")
        votes.append(note)
        if len(b["fit"]) < 60 or len(b["threshold_fit"]) < 30 or b["cal_dates"] < 10 or b["threshold_rows"] < 300:
            continue
        fit_rows = [r for d in b["threshold_fit"] for r in data[u, d] if r.grid]
        rule, search_space = search(data, u, fit_rows, b, tape_map, cell, gross)
        cal = b["cal"]
        by = admissions(data, u, cal, rule)
        books = cash_path(u, cal, by, {d: rule for d in cal}, tape_map, A.MANDATES["PRIMARY"])
        summary = [z["metrics"] for z in books]
        comparator = [dict(x, net=0) for x in summary]
        gate, reasons = gate_reason(summary, comparator, sum(map(len, by.values())))
        note.update(gate=gate, reasons=reasons, selected_rule=vars(rule), full_search=search_space, calibration=summary)
        calibration.append(books)
        if gate == "ECONOMICALLY_ADMITTED":
            final.update(admissions(data, u, b["test"], rule))
            choices.update({d: rule for d in b["test"]})
    all_dates = [t.day for t in C.books()[u]]
    wallet = {tag: cash_path(u, all_dates, final, choices, tape_map, floor) for tag, floor in A.MANDATES.items()}
    return dict(calibration=calibration, windows=votes, wallet=wallet, fitted_on_gross=gross)


def prepare():
    from test_policy41 import run
    tests = run()
    data = panel()
    # The registered state uses movement plus same-contract/cross-strike premium.
    tally = {u: list(bounds(data, u)) for u in C.books()}
    freeze(STAGE, ("policy41.py", "held41.py", "action41.py", "learn41.py", "wallet41.py", "repair41.py", "test_policy41.py"),
           CELLS["EN456"], dict(support=tally, tests=tests, quartiles=QUARTILES, entries=RULES, held=HELD,
                                choice="Earlier 15-date nested validation; then distinct 10-expiry calibration."))


def score():
    path = HERE / "policy-index.json"
    assert not path.exists()
    verify(STAGE, CELLS["EN456"])
    data, tape_map = panel(), tapes()
    items = {}
    for u in C.books():
        for cell in CELLS["EN456"]:
            for gross in (False, True):
                key = u+"|"+cell["id"]+("|GROSS_CONTROL" if gross else "")
                z = run_cell(data, u, cell, tape_map, gross)
                items[key] = {**record(STAGE, key, z), "gates": Counter(v["gate"] for v in z["windows"]),
                              "outer": {tag: [b["metrics"] for b in books] for tag, books in z["wallet"].items()}}
                print(key, items[key]["gates"], flush=True)
    R.atomic(path, items)


if __name__ == "__main__":
    drive(prepare, score)
