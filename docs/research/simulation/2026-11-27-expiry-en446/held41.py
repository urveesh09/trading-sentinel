"""EN457 continuation estimates on source-reachable held campaigns."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from sklearn.linear_model import LogisticRegression

from action41 import C, extended, outcomes
from common41 import A, ARMS, CELLS, F, HERE, R, drive, freeze, record, tapes, verify
from core40 import L
from learn41 import lead_rows
import adaptive40 as Prior
import wallet41 as W

STAGE = "held"
SOURCE = "EN437:0003"
CONTROL = F.Entry.Case(SOURCE, source="EVENT", k=2, event="CONFIRMED_CHANGE")


@dataclass(frozen=True)
class Observation:
    date: str
    key: tuple
    review: int
    x: tuple
    difference: int
    later_resolved: bool


@lru_cache(maxsize=2)
def by_source(u):
    return {t.day: [extended(a) for a in F.Entry.plans(t, CONTROL)[0]] for t in C.books()[u]}


def sell_after(t, a, out, k, arm):
    spec = C.R.L4.spec_of(t)
    debit = L.gross(spec, out.buy)+L.fee(spec, out.buy, True)
    for bar in range(k+1, t.n):
        if t.minute[bar] - 1 > a.flat:
            break
        px = C.execution(t, bar, a.j, "SELL", arm, k)
        if px is not None:
            proceeds = L.gross(spec, px)-L.fee(spec, px, False)
            return C.Outcome("MODEL_EXIT", k, out.filled, bar, out.buy, px, proceeds-debit)
    return C.Outcome("UNRESOLVED", k, out.filled, None, out.buy, None, -debit)


def reviews(t, a, interval, arm, result=None):
    original = outcomes(t, a, arm)
    if original.filled is None or original.decision is None:
        return ()
    finish = min(original.decision, result.decision) if result is not None and result.decision is not None else original.decision
    out = []
    started = t.minute[original.filled]
    for k in range(original.filled+1, finish):
        if (t.minute[k]-started) % interval != 0:
            continue
        x = Prior.position_state(t, a, original, k)
        if x is not None and np.isfinite(x).all():
            out.append((k, x))
    return tuple(out)


def observations(t, a, interval, arm, final=None):
    original = outcomes(t, a, arm)
    rows = []
    for k, x in reviews(t, a, interval, arm, final):
        now = sell_after(t, a, original, k, arm)
        if now.sold is None:
            continue
        later = int(np.searchsorted(t.minute, int(t.minute[k])+interval))
        wait = original if later >= original.decision else sell_after(t, a, original, later, arm)
        rows.append(Observation(t.day, (t.day, a.bar, a.j), k, x, wait.net-now.net, wait.sold is not None))
    return rows


def evaluate_policy(models, intervals):
    def choose(t, a, arm):
        original = outcomes(t, a, arm)
        model = models.get((t.day, arm))
        if model is None:
            return original
        earlier = reviews(t, a, intervals, arm)
        if not earlier:
            return original
        values = model(np.asarray([x for _, x in earlier]))
        sell = next((k for (k, _), v in zip(earlier, values, strict=True) if v < 0), None)
        return sell_after(t, a, original, sell, arm) if sell is not None else original
    return choose


def extract(t, ledger, source, interval, arm, evaluator):
    selected = {z["decision"] for z in ledger["orders"] if z["kind"] == "BUY"}
    rows = []
    for a in source:
        if a.bar in selected:
            rows.extend(observations(t, a, interval, arm, evaluator(t, a, arm)))
    return rows


@lru_cache(maxsize=16)
def held_panels(u, interval, arm):
    dense, reachable = {}, {}
    case = dict(id="EN457_DENSE", lookback=12, features="ORDERED", horizon=20, target=True)
    for t in C.books()[u]:
        source = by_source(u)[t.day]
        lock = W.book_day(t, source, arm, A.OPENING, 800_000, evaluator=outcomes)
        reachable[t.day] = extract(t, lock, source, interval, arm, outcomes)
        rows = lead_rows(t, case, {})
        dense[t.day] = [z for r in rows for z in observations(t, r.action, interval, arm)]
    return dense, reachable


def weighting(rows):
    per_campaign = Counter(r.key for r in rows)
    return np.asarray([1/per_campaign[r.key] for r in rows])


def fit(rows, reachable=None):
    x = np.asarray([r.x for r in rows])
    y = np.asarray([r.difference for r in rows])
    w = weighting(rows)
    c, s = F.standard(x, w)
    z = (x-c)/s
    facts = {}
    if reachable is not None:
        sx = np.asarray([r.x for r in reachable])
        sw = weighting(reachable)
        membership = LogisticRegression(C=.1, max_iter=300).fit(
            np.vstack([z, (sx-c)/s]), np.r_[np.zeros(len(z)), np.ones(len(sx))],
            sample_weight=np.r_[w/w.sum(), sw/sw.sum()]*len({r.date for r in rows}))
        p = np.clip(membership.predict_proba(z)[:, 1], 1e-6, 1-1e-6)
        ratio = np.minimum(5, p/(1-p))
        w *= ratio
        # Renormalize each campaign so adding review rows cannot create support.
        sums = defaultdict(float)
        for r, mass in zip(rows, w, strict=True):
            sums[r.key] += mass
        w = np.array([v/max(1., sums[r.key]) for r, v in zip(rows, w, strict=True)])
        facts.update(capped=int((ratio == 5).sum()), effective_state_weight=float(w.sum()))
    beta = F.ridge(z, y, w)
    return lambda xx: F.apply_ridge((xx-c)/s, beta), dict(facts, coefficients=beta.tolist())


def slices(u, interval, arm):
    dense, actual = held_panels(u, interval, arm)
    dates = sorted(dense)
    for start in range(40, len(dates), 5):
        prior, cal, tail = dates[max(0, start-90):start-10], dates[start-10:start], dates[start:start+5]
        x = [v for d in prior for v in dense[d]]
        reachable = [v for d in prior for v in actual[d]]
        rc = [v for d in cal for v in actual[d]]
        state = dict(fit_dates=prior, cal_dates=cal, test_dates=tail,
                     fit_dense_dates=len({r.date for r in x}), fit_dense_states=len(x),
                     fit_source_dates=len({r.date for r in reachable}),
                     fit_source_campaigns=len({r.key for r in reachable}),
                     cal_source_dates=len({r.date for r in rc}), cal_source_campaigns=len({r.key for r in rc}))
        yield state, x, reachable


def predicates(state, mode):
    return (state["fit_dense_dates"] >= 30 and state["fit_dense_states"] >= 300
            and state["cal_source_dates"] >= 10 and state["cal_source_campaigns"] >= 10
            and (mode == "DENSE" or state["fit_source_dates"] >= 30))


def fit_iteration(u, interval, arm, prior, reachable, tape_map):
    split = prior[len(prior)*2//3]
    early = [r for r in reachable if r.date < split]
    if len({r.date for r in early}) < 20:
        return None, {}
    initial, _ = fit(early)
    later = [d for d in prior if d >= split]
    evaluate = evaluate_policy({(d, arm): initial for d in later}, interval)
    owned = []
    for day in later:
        t = tape_map[u, day]
        source = by_source(u)[day]
        wallet = W.book_day(t, source, arm, A.OPENING, 800_000, evaluator=evaluate)
        owned.extend(extract(t, wallet, source, interval, arm, evaluate))
    if len({r.date for r in early+owned}) < 30:
        return None, {}
    model, info = fit(early+owned)
    return model, dict(info, one_update=True, initial_last=max(r.date for r in early),
                       collection_dates=sorted({r.date for r in owned}))


def run_case(u, cell, tape_map):
    p = cell["parameters"]
    mode, interval = p["training"], p["review_minutes"]
    notes, calibration_books, testers = [], [], {}
    two = [list(slices(u, interval, arm)) for arm in ARMS]
    for window in zip(*two, strict=True):
        facts = [z[0] for z in window]
        days = facts[0]["cal_dates"]
        note = dict(arms=facts, status="INCONCLUSIVE_SUPPORT")
        notes.append(note)
        if not all(predicates(z, mode) for z in facts):
            continue
        models = {}
        rec = []
        for arm, (state, dense, reachable) in zip(ARMS, window, strict=True):
            if mode == "EARLIER_POLICY_STATES":
                model, meta = fit_iteration(u, interval, arm, state["fit_dates"], reachable, tape_map)
            else:
                model, meta = fit(dense, reachable if mode == "SOURCE_IMPORTANCE" else None)
            if model is not None:
                models[arm] = model
            rec.append(meta)
        note["fit"] = rec
        if len(models) < 2:
            continue
        candidate = evaluate_policy({(d, arm): m for d in days for arm, m in models.items()}, interval)
        source = by_source(u)
        period = [tape_map[u, d] for d in days]
        metrics = []
        control = []
        for arm in ARMS:
            c = W.path(period, source, arm, A.MANDATES["PRIMARY"], evaluator=candidate)
            b = W.path(period, source, arm, A.MANDATES["PRIMARY"], evaluator=outcomes)
            m = c["metrics"]
            changed_orders = [r for r in c["days"] if any(o.get("reason") == "MODEL_EXIT" for o in r["orders"])]
            changed_count = sum(sum(o.get("reason") == "MODEL_EXIT" for o in r["orders"]) for r in changed_orders)
            metrics.append(dict(delta=m["net"]-b["metrics"]["net"], changed_dates=len(changed_orders),
                                changed_campaigns=changed_count, unresolved=m["unresolved"]))
            control.append(dict(candidate=c, fixed=b))
        note["comparison"] = metrics
        calibration_books.append(control)
        if all(m["delta"] > 0 and m["changed_dates"] >= 5 and m["changed_campaigns"] >= 10
               and not m["unresolved"] for m in metrics):
            note["status"] = "ECONOMICALLY_ADMITTED"
            for d in facts[0]["test_dates"]:
                testers.update({(d, arm): model for arm, model in models.items()})
        else:
            note["status"] = "CALIBRATION_NO_ADMISSION"
    paths = {}
    if testers:
        bound = evaluate_policy(testers, interval)
        for label, floor in A.MANDATES.items():
            paths[label] = {arm: W.path(C.books()[u], by_source(u), arm, floor, evaluator=bound) for arm in ARMS}
    return dict(windows=notes, calibration_books=calibration_books, outer=paths, application_days=sorted({k[0] for k in testers}))


def prepare():
    from test_held41 import run
    tests = run()
    facts = {f"{u}|{arm}|{i}": [s for s, _, _ in slices(u, i, arm)]
             for u in C.books() for i in (2, 5) for arm in ARMS}
    freeze(STAGE, ("held41.py", "learn41.py", "wallet41.py", "action41.py", "test_held41.py"), CELLS["EN457"],
           dict(fit_and_owned_state_counts=facts, fallback=SOURCE, tests=tests,
                comparison="Earlier paired changes versus fixed source, mandatory exit preserved."))


def score():
    p = HERE / "held-index.json"
    assert not p.exists()
    verify(STAGE, CELLS["EN457"])
    tape_map = tapes()
    records = {}
    for u in C.books():
        for cell in CELLS["EN457"]:
            k = u+"|"+cell["id"]
            result = run_case(u, cell, tape_map)
            records[k] = {**record(STAGE, k, result), "gates": Counter(z["status"] for z in result["windows"]),
                          "applied_dates": result["application_days"], "outer": {
                              tag: {arm: b["metrics"] for arm, b in v.items()} for tag, v in result["outer"].items()}}
            print(k, records[k]["gates"], flush=True)
    R.atomic(p, records)


if __name__ == "__main__":
    drive(prepare, score)
