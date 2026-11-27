"""EN455 earlier-date out-of-fold value of one more observation."""
from collections import Counter
from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np

from action41 import C, bind, outcomes, sources
from common41 import A, ARMS, CELLS, F, HERE, R, drive, freeze, record, tapes, verify
from repair41 import gate_reason
import wallet41 as W

STAGE = "wait"


@dataclass(frozen=True)
class State:
    date: str
    a: object
    x: tuple
    step: int


@lru_cache(maxsize=6)
def trajectories(u, maximum):
    result = {}
    for t in C.books()[u]:
        episodes = []
        for event in sources(t, "ACTIVE"):
            _, initial = bind(t, event, source="ACTIVE_INFORMATION_WAIT")
            if initial is None:
                continue
            i, j, side = initial.bar, initial.j, initial.side
            first_price = t.q[i, j, 3]
            rows = []
            for k in range(i, min(i+maximum, t.n-1)):
                minute = int(t.minute[k])
                if minute != initial.decision_minute + k-i or minute >= initial.flat:
                    break
                if not np.isfinite(t.close[k]) or side*(t.x[k, 2 if side==1 else 1]-initial.stop) <= 0:
                    break
                quote = t.q[k, j, 3]
                noise = A.noise20(t, k)
                if noise is None or not np.isfinite(quote) or quote <= 0:
                    break
                arm_action = replace(initial, bar=k, decision_minute=minute, buy_from=minute, buy_through=minute)
                x = ((maximum-(k-i))/12, (initial.flat-minute)/134,
                     (initial.limit-quote)/first_price, (quote-first_price)/first_price,
                     side*(t.close[k]-t.close[i])/noise,
                     side*(t.close[k]-initial.stop)/noise, initial.reserve/C.CAP,
                     initial.cost/initial.reserve)
                rows.append(State(t.day, arm_action, x, k-i))
            if rows:
                episodes.append(tuple(rows))
        result[t.day] = tuple(episodes)
    return result


def flatten(episodes):
    return [z for rows in episodes for z in rows]


def state_ridge(rows, y):
    x = np.array([r.x for r in rows])
    counts = Counter(r.date for r in rows)
    w = np.array([1/counts[r.date] for r in rows])
    center, scale = F.standard(x, w)
    coeff = F.ridge((x-center)/scale, np.asarray(y), w)
    return lambda xx: F.apply_ridge((np.asarray(xx)-center)/scale, coeff), coeff.tolist()


def outcome_value(tape_map, u, rows, arm):
    return [outcomes(tape_map[u, r.date], r.a, arm).net for r in rows]


def fit_wait(book, u, dates, maximum, arm, tape_map):
    learn_dates = [d for d in dates if book[d]]
    fit_rows = flatten(ep for d in learn_dates for ep in book[d])
    # Cross-fitting has an inner chronological seed, followed by five-date vintages.
    if len(learn_dates) < 40 or len(fit_rows) < 300:
        return None, {"fit_dates": len(learn_dates), "fit_rows": len(fit_rows)}
    current = {}
    oof_next = {}
    vintage = []
    for start in range(30, len(learn_dates), 5):
        earlier, held = learn_dates[:start], learn_dates[start:start+5]
        tr = flatten(ep for d in earlier for ep in book[d])
        if len(tr) < 300:
            continue
        values = outcome_value(tape_map, u, tr, arm)
        if min(len({r.date for r, y in zip(tr, values) if g*y > 0}) for g in (-1, 1)) < 5:
            continue
        fit, _ = state_ridge(tr, values)
        vintage.append(dict(last_fit=earlier[-1], predicted_dates=held))
        for d in held:
            for episode in book[d]:
                preds = fit([r.x for r in episode])
                for r, y in zip(episode, preds, strict=True):
                    current[r] = float(y)
                for a, b in zip(episode, episode[1:]):
                    oof_next[a] = b
    if len({r.date for r in current}) < 10:
        return None, {"fit_dates": len(learn_dates), "fit_rows": len(fit_rows), "vintages": vintage}
    actual = outcome_value(tape_map, u, fit_rows, arm)
    if min(len({r.date for r, y in zip(fit_rows, actual) if g*y > 0}) for g in (-1, 1)) < 5:
        return None, {"class_support": "INSUFFICIENT"}
    entry, coeff = state_ridge(fit_rows, actual)
    wait = {}
    wait_coeff = {}
    # Running backward in the wait budget, value at the next state
    # uses its own earlier-only OOF enter and continuation estimates.
    earlier_wait = {}
    for step in range(maximum-2, -1, -1):
        eligible = [r for r in current if r.step == step]
        dates = sorted({r.date for r in eligible})
        if len(dates) < 10:
            continue

        def value(r):
            nxt = oof_next.get(r)
            return max(0., current[nxt], earlier_wait.get(nxt, 0.)) if nxt is not None else 0.

        target = [value(r) for r in eligible]
        wait[step], wait_coeff[step] = state_ridge(eligible, target)
        for start in range(10, len(dates), 5):
            before = [r for r in eligible if r.date < dates[start]]
            sample = [r for r in eligible if r.date in dates[start:start+5]]
            if sample:
                model, _ = state_ridge(before, [value(r) for r in before])
                for r, y in zip(sample, model([r.x for r in sample]), strict=True):
                    earlier_wait[r] = float(y)
    return (entry, wait), dict(outer_fit_dates=learn_dates, oof_vintages=vintage,
                               entry_coefficients=coeff, waiting_coefficients=wait_coeff)


def actions(book, dates, both):
    result = {}
    stats = Counter()
    for day in dates:
        chosen = set()
        daily = []
        for episode in book[day]:
            for state in episode:
                current, next_value = [], []
                for entry, wait in both:
                    current.append(float(entry([state.x])[0]))
                    forecast = wait.get(state.step)
                    next_value.append(float(forecast([state.x])[0]) if forecast is not None else 0.)
                if all(y > 0 and y >= v for y, v in zip(current, next_value, strict=True)):
                    if state.a.bar not in chosen:
                        daily.append(state.a)
                        chosen.add(state.a.bar)
                        stats["ENTER"] += 1
                        stats["DEFERRED_ENTER"] += state.step > 0
                    else:
                        stats["COALESCED"] += 1
                    break
                if not all(v > 0 for v in next_value):
                    stats["CANCEL"] += 1
                    break
                stats["WAIT"] += 1
        result[day] = sorted(daily, key=lambda a: a.bar)
    return result, stats


def cells():
    return [c for c in CELLS["EN455"] if c["parameters"]["waiting"] == "INFORMATION_VALUE"]


def calendar(u):
    dates = [t.day for t in C.books()[u]]
    return [(dates[max(0, start-90):start-10], dates[start-10:start], dates[start:start+5])
            for start in range(40, len(dates), 5)]


def run_case(u, cell, tape_map):
    cap = cell["parameters"]["maximum_wait_minutes"]
    book = trajectories(u, cap)
    votes, calibration_books, predictions, outer = [], [], [], {}
    for fit, cal, test in calendar(u):
        note = dict(fit=fit, calibration_dates=cal, test=test,
                    active_cal_dates=sum(bool(book[d]) for d in cal), gate="INCONCLUSIVE_SUPPORT")
        votes.append(note)
        if note["active_cal_dates"] < 10:
            continue
        estimators = [fit_wait(book, u, fit, cap, arm, tape_map) for arm in ARMS]
        note["earlier_oof"] = [rec for model, rec in estimators]
        if any(model is None for model, _ in estimators):
            continue
        models = [m for m, _ in estimators]
        acts, stats = actions(book, cal, models)
        price_only = {}
        for d in cal:
            t = tape_map[u, d]
            price_only[d] = [a for e in sources(t, "ACTIVE")
                             if (a := bind(t, e, source="ACTIVE_PRICE_LIMIT", wait=cap)[1]) is not None]
        candidate, baseline = [], []
        sessions = [tape_map[u, d] for d in cal]
        for arm in ARMS:
            candidate.append(W.path(sessions, acts, arm, A.MANDATES["PRIMARY"], evaluator=outcomes))
            baseline.append(W.path(sessions, price_only, arm, A.MANDATES["PRIMARY"], evaluator=outcomes))
        status, reasons = gate_reason([w["metrics"] for w in candidate], [w["metrics"] for w in baseline], stats["ENTER"])
        note.update(gate=status, reasons=reasons, decisions=stats,
                    calibration=[w["metrics"] for w in candidate], baseline=[w["metrics"] for w in baseline])
        calibration_books.append(dict(candidate=candidate, price_control=baseline))
        chosen, stats = actions(book, test, models)
        predictions.append(dict(test=test, decisions=stats, applications={d: [a.bar for a in z] for d, z in chosen.items()}))
        if status == "ECONOMICALLY_ADMITTED":
            outer.update(chosen)
    paths = {label: {arm: W.path(C.books()[u], outer, arm, floor, evaluator=outcomes) for arm in ARMS}
             for label, floor in A.MANDATES.items()}
    return dict(windows=votes, calibration_books=calibration_books, diagnostic=predictions, outer=paths)


def prepare():
    from test_wait41 import run
    tests = run()
    counts = {f"{u}|{cap}": {d: [len(es), sum(map(len, es))] for d, es in trajectories(u, cap).items()}
              for u in C.books() for cap in (3, 6, 12)}
    freeze(STAGE, ("wait41.py", "action41.py", "wallet41.py", "repair41.py", "test_wait41.py"), cells(),
           dict(per_date_episodes_rows=counts, tests=tests, scope="Enter and continuation values at a later state are earlier-date out-of-fold."))


def score():
    dest = HERE / "wait-index.json"
    assert not dest.exists()
    verify(STAGE, cells())
    tape_map = tapes()
    items = {}
    for u in C.books():
        for cell in cells():
            key = u+"|"+cell["id"]
            result = run_case(u, cell, tape_map)
            items[key] = {**record(STAGE, key, result), "gates": Counter(z["gate"] for z in result["windows"]),
                          "outer": {floor: {arm: b["metrics"] for arm, b in obj.items()}
                                    for floor, obj in result["outer"].items()}}
            print(key, items[key]["gates"], flush=True)
    R.atomic(dest, items)


if __name__ == "__main__":
    drive(prepare, score)
