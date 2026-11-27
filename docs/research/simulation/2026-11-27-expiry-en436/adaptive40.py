"""Matched contract routing and held-position continuation experiments."""
from collections import Counter, defaultdict
from dataclasses import asdict, replace
from statistics import mean
from unittest.mock import patch
import argparse

import numpy as np
from sklearn.linear_model import LogisticRegression

import core40 as C
import entry40 as Entry
import forecast40 as F
import wallet40 as W
from core40 import A, HERE, L, R
from run39 import digest

FREEZE = HERE / "adaptive-freeze.json"
INDEX = HERE / "adaptive-index.json"
LABEL = W.label


def tape_map():
    return {(u, t.day): t for u, book in C.books().items() for t in book}


def output(key, payload):
    path = HERE / "_local" / ("adaptive-" + digest(key)[:24] + ".json.gz")
    if path.exists():
        raise FileExistsError(path)
    R.atomic(path, payload)
    return dict(file=path.name, sha256=R.sha(path))


def view(book, actions, arms=("ordinary", "adverse")):
    configs = [("INDEPENDENT", None), *A.MANDATES.items()]
    results = {f"{name}|{arm}": W.path(book, actions, arm, floor)
               for name, floor in configs for arm in arms}
    return results, {k: v["metrics"] for k, v in results.items()}


def routers():
    yield from C.FAMILIES["EN440"]
    for source in ("B_EVENTS", "ACTIVE"):
        for contract in (*C.CONTRACTS, "MINIMUM_PREMIUM"):
            yield dict(id=f"CTL440_{source}_{contract}", parameters=dict(source=source, picker=contract))


def source_match(r, source):
    return r.b if source == "B_EVENTS" else r.active


def bundle_actions(rows, source):
    bundles = defaultdict(list)
    for r in rows:
        if source_match(r, source):
            bundles[r.date, r.action.bar].append(r)
    return bundles


def pick_fixed(candidates, picker):
    actions = [r.action for r in candidates]
    if picker in C.CONTRACTS:
        return next((a for a in actions if a.contract == picker), None)
    if picker == "MINIMUM_PREMIUM":
        return min(actions, key=lambda a: (a.reserve, a.j), default=None)
    known = [a for a in actions if a.beta is not None]
    return min(known, key=lambda a: (a.cost/(a.beta*a.lot), a.reserve, a.j), default=None)


def router_prediction(rows, fits, offsets, downside):
    if not rows:
        return {}
    vals = np.column_stack([m(rows) for m in fits]) + offsets
    for ci, r in enumerate(rows):
        if downside:
            vals[ci] -= downside.get(r.action.contract, (0, 0))
    selected = {}
    for r, net in zip(rows, vals):
        if not np.all(net > 0):
            continue
        key = (r.date, r.action.bar)
        rank = min(net)
        if key not in selected or rank > selected[key][0]:
            selected[key] = (rank, r.action)
    return selected


def routing_folds(data, u, source):
    # Keep dense fit data and restrict calibration/test observations to the unchanged source side.
    rows = {(idx, date): [replace(r, active=source_match(r, source), b=False)
                          for r in group] for (idx, date), group in data.items()}
    config = dict(id="EN440_VALUE", model="DIRECT_NET_RIDGE", features="INDEX_OPTION_RESPONSE",
                  history="LAST_60", sharing="SEPARATE_INDEX", normalized=False, contract="ALL", domain="SOURCE")
    return config, F.folds(rows, u, config)


def learned_routing(data, tapes, u, source, adjusted):
    config, folds = routing_folds(data, u, source)
    by, history = defaultdict(list), []
    for state, fit, cal, test in folds:
        rec = dict(state)
        history.append(rec)
        if not rec["supported"]:
            rec["gate"] = "UNREACHABLE_PRIOR_SUPPORT"
            continue
        results = [F.train_model(fit, config, tapes, arm) for arm in F.ARMS]
        if any(res[0] is None for res in results):
            rec["gate"] = "CLASS_SUPPORT"
            continue
        fits = [res[0][0] for res in results]
        downside = {}
        if adjusted:
            for c in C.CONTRACTS:
                losses = [[F.outcome(tapes, r, arm).net for r in fit if r.action.contract == c] for arm in F.ARMS]
                downside[c] = [.5*max(0, -mean(sorted(z)[:max(1, len(z)//5)])) if z else 0 for z in losses]
            downside = {k: np.asarray(v) for k, v in downside.items()}
        raw_cal = np.column_stack([m(cal) for m in fits])
        offsets = F.calibrate(cal, raw_cal, tapes)
        options = router_prediction(cal, fits, offsets, downside)
        cal_by = defaultdict(list)
        comparison = defaultdict(list)
        for (date, _), (_, action) in options.items():
            cal_by[date].append(action)
        for (date, _), rows in bundle_actions(cal, source="ACTIVE").items():
            action = pick_fixed(rows, "ITM1")
            if action is not None:
                comparison[date].append(action)
        period = [tapes[u, d] for d in rec["calibration_dates"]]
        basis = [W.path(period, cal_by, arm, A.MANDATES["PRIMARY"])["metrics"] for arm in F.ARMS]
        control = [W.path(period, comparison, arm, A.MANDATES["PRIMARY"])["metrics"] for arm in F.ARMS]
        gate = all(v["funded_dates"] >= 5 and v["campaigns"] >= 10 and not v["unresolved"]
                   and v["net"] > 0 and v["net"] > b["net"] for v, b in zip(basis, control))
        prospective = router_prediction(test, fits, offsets, downside)
        rec.update(gate="PASS" if gate else "ECONOMIC_CALIBRATION", fit=[res[0][1] for res in results],
                   cal=basis, control=control, test_candidates=len(prospective))
        if gate:
            for (date, _), (_, action) in prospective.items():
                by[date].append(replace(action, vintage=f"EN440|{rec['test_dates'][0]}"))
    return by, history


def score_routing(data, tapes, u, cell):
    p = cell["parameters"]
    picker, source = p["picker"], p["source"]
    if picker in ("CONDITIONAL_NET", "DOWNSIDE_ADJUSTED_NET"):
        selected, windows = learned_routing(data, tapes, u, source, picker == "DOWNSIDE_ADJUSTED_NET")
    else:
        rows = [r for (un, _), all_rows in data.items() if un == u for r in all_rows]
        selected, windows = defaultdict(list), []
        for (date, _), choices in bundle_actions(rows, source).items():
            action = pick_fixed(choices, picker)
            if action is not None:
                selected[date].append(action)
    controls = Counter(a.contract for group in selected.values() for a in group)
    paths, metrics = view(C.books()[u], selected) if selected else ({}, {})
    key = f"{u}|{cell['id']}"
    return key, dict(**output(key, dict(windows=windows, paths=paths)),
                     contract_counts=controls, selected_dates=len(selected), metrics=metrics,
                     gates=dict(Counter(w["gate"] for w in windows)))


def position_state(t, action, out, i):
    if not out.filled <= i or i >= t.n or t.minute[i] >= C.FLAT:
        return None
    sp = R.L4.spec_of(t)
    p = t.q[i, action.j, 3]
    sigma = A.noise20(t, i)
    if not np.isfinite(p) or p <= 0 or sigma is None:
        return None
    j, start, side = action.j, out.filled, action.side
    bid = R.L4.bid_of(p)
    liquidation = L.gross(sp, bid)-L.fee(sp, bid, False)
    debit = L.gross(sp, out.buy)+L.fee(sp, out.buy, True)
    peak = max((x for x in t.q[start:i+1, j, 3] if np.isfinite(x)), default=p)
    pb = R.L4.bid_of(peak)
    peak_net = L.gross(sp, pb)-L.fee(sp, pb, False)-debit
    strike = t.strikes[j]
    anchor = t.x[start, 0]
    move = side*(t.close[i]-anchor)
    time_value = (p-max(0, side*(t.close[i]-strike)))/p
    return (int(t.minute[i]-t.minute[start]+1), C.FLAT-int(t.minute[i]),
            liquidation-debit, peak_net, move/sigma, (move+action.atr)/sigma, sigma,
            L.fee(sp, bid, False), time_value)


def next_sell(t, action, decision, arm):
    for k in range(decision+1, t.n):
        if t.minute[k]-1 > C.FLAT:
            break
        quote = C.execution(t, k, action.j, "SELL", arm, decision)
        if quote is not None:
            return k, quote
    return None, None


def hold_label(t, action, out, review, horizon, arm):
    now_i, now_bid = next_sell(t, action, review, arm)
    if now_i is None:
        return None
    j, side, start = action.j, action.side, out.filled
    stop = t.x[start, 0]-side*action.atr
    trigger = None
    reason = "TIME"
    for k in range(review+1, t.n):
        trigger = k
        if t.minute[k] >= C.FLAT:
            break
        if side*(t.x[k, 2 if side == 1 else 1]-stop) <= 0:
            reason = "LOSS"
            break
        if t.minute[k]-t.minute[review] >= horizon:
            break
    if trigger is None:
        return None
    later_i, later_bid = next_sell(t, action, trigger, arm)
    sp = R.L4.spec_of(t)
    now = L.gross(sp, now_bid)-L.fee(sp, now_bid, False)
    later = 0 if later_i is None else L.gross(sp, later_bid)-L.fee(sp, later_bid, False)
    debit = L.gross(sp, out.buy)+L.fee(sp, out.buy, True)
    alt = C.Outcome(reason if later_i is not None else "UNRESOLVED", trigger, start, later_i,
                    out.buy, later_bid, later-debit)
    return later-now, alt


def management_rows(data, tapes, u, arm, horizon):
    fit, reachable = defaultdict(list), defaultdict(list)
    for (un, day), rows in data.items():
        if u != un:
            continue
        t = tapes[u, day]
        for row in rows:
            action = row.action
            if action.contract != "ITM1" or not (row.grid or row.event and row.trigger_side == action.side):
                continue
            out = LABEL(t, action, arm)
            if out.filled is None or out.sold is None:
                continue
            is_reachable = row.event and row.trigger_side == action.side and out.reason in ("TARGET", "TIME")
            # Dense checkpoints are eligible only if the original campaign is still owned.
            checkpoints = [out.filled+age-1 for age in (3, 6, 10, 15)
                           if out.filled+age-1 <= out.decision] if row.grid else []
            for i in set(checkpoints + ([out.decision] if is_reachable else [])):
                x = position_state(t, action, out, i)
                if x is None:
                    continue
                y = hold_label(t, action, out, i, horizon, arm)
                if y is None:
                    continue
                entry = (action, x, y[0], y[1])
                if i in checkpoints:
                    fit[day].append(entry)
                if is_reachable and i == out.decision:
                    reachable[day].append(entry)
    return fit, reachable


def state_bucket(x):
    return (int(x[0] >= 10), int(x[2] > 0), int(x[4] > 0))


def fit_keep(rows, strategy):
    dates = Counter(a.date for a, *_ in rows)
    w = np.array([1/dates[a.date] for a, *_ in rows])
    X = np.array([x for _, x, _, _ in rows])
    y = np.array([v for _, _, v, _ in rows], dtype=float)
    center, scale = F.standard(X, w)
    z = (X-center)/scale
    average = float(np.average(y, weights=w))
    mass = w.mean()*15
    if strategy == "SHRUNK_STATE_MEAN":
        group = defaultdict(list)
        for i, (_, x, _, _) in enumerate(rows):
            group[state_bucket(x)].append(i)
        means = {k: (w[ix] @ y[ix]+mass*average)/(w[ix].sum()+mass) for k, ix in group.items()}
        return lambda x: np.array([means.get(state_bucket(v), average) for v in x])
    if strategy == "CONDITIONAL_NET_RIDGE":
        b = F.ridge(z, y, w)
        return lambda x: F.apply_ridge((x-center)/scale, b)
    classes = np.array([out.reason if out.reason != "UNRESOLVED" else "LOSS" for *_, out in rows])
    if any(len({rows[i][0].date for i in np.flatnonzero(classes == k)}) < 5 for k in ("LOSS", "TIME")):
        return None
    m = LogisticRegression(C=.1, max_iter=300).fit(z, classes, sample_weight=w)
    heads = [F.ridge(z[classes == k], y[classes == k], w[classes == k]) for k in m.classes_]
    def model(x):
        new = (x-center)/scale
        return np.sum(m.predict_proba(new)*np.column_stack([F.apply_ridge(new, b) for b in heads]), axis=1)
    return model


def management(data, tapes, cell, u, held):
    params = cell["parameters"]
    horizon, strategy = params["extra_horizon_minutes"], params["estimator"]
    book = C.books()[u]
    own = [t.day for t in book]
    lookup = {}
    notes = []
    names = ("ordinary", "adverse")
    for arm in names:
        fit, reachable = held[u, arm, horizon]
        for n in range(40, len(own), 5):
            recent = [d for d in own[:n] if fit[d]][-60:]
            fit_dates, cal_dates = recent[:-10], recent[-10:]
            rows = [x for d in fit_dates for x in fit[d]]
            applicable = [x for d in cal_dates for x in reachable[d]]
            test = [x for d in own[n:n+5] for x in reachable[d]]
            ca = {x[0].date for x in applicable}
            rec = dict(arm=arm, fit=fit_dates, calibration=cal_dates, reachable_cal_dates=sorted(ca),
                       reachable_cal_states=len(applicable), test=own[n:n+5], test_states=len(test))
            notes.append(rec)
            if len(fit_dates) < 30 or len(rows) < 300 or len(ca) < 10:
                rec["gate"] = "UNREACHABLE_PRIOR_SUPPORT"
                continue
            model = fit_keep(rows, strategy)
            if model is None:
                rec["gate"] = "CLASS_SUPPORT"
                continue
            cal_prediction = model(np.asarray([r[1] for r in applicable]))
            cal_y = np.asarray([r[2] for r in applicable])
            days = Counter(r[0].date for r in applicable)
            weights = [1/days[r[0].date] for r in applicable]
            offset = np.average(cal_y-cal_prediction, weights=weights)
            selected = np.flatnonzero(cal_prediction+offset > 0)
            if (len(selected) < 10 or len({applicable[i][0].date for i in selected}) < 5 or
                    cal_y[selected].mean() <= 0 or any(applicable[i][3].sold is None for i in selected)):
                rec["gate"] = "ECONOMIC_CALIBRATION"
                continue
            rec["gate"] = "PASS"
            if not test:
                continue
            pred = model(np.asarray([r[1] for r in test]))+offset
            for value, (a, _, y, out) in zip(pred, test):
                if value > 0:
                    lookup[arm, a.date, a.bar, a.j] = (tuple(rec["test"]), out)
            rec["selected"] = sum(v > 0 for v in pred)
            rec["test_keep_minus_sell_paise"] = sum(r[2] for v, r in zip(pred, test) if v > 0)
    key = f"{u}|{cell['id']}"
    pass_count = Counter(tuple(rec["test"]) for rec in notes if rec["gate"] == "PASS")
    lookup = {k: out for k, (days, out) in lookup.items() if pass_count[days] == 2}
    wallet, metrics = {}, {}
    if lookup:
        # Admission remains original, and keep affects only the eligible owned exits.
        by = {t.day: Entry.plans(t, Entry.Case("KEEP_PARENT", source="EVENT"))[0] for t in book}
        def overlay(t, action, arm):
            keep = lookup.get((arm, t.day, action.bar, action.j))
            return keep if keep is not None else LABEL(t, action, arm)
        with patch.object(W, "label", overlay):
            wallet, metrics = view(book, by)
    return key, dict(**output(key, dict(windows=notes, paths=wallet)),
                     gates=dict(Counter(w["gate"] for w in notes)), keep=len(lookup), metrics=metrics)


def prepare():
    assert not FREEZE.exists()
    Entry.guard(F.FREEZE)
    data = F.panel()
    counts = {}
    for u in C.books():
        for source in ("B_EVENTS", "ACTIVE"):
            _, folds = routing_folds(data, u, source)
            counts[u+"|"+source] = [rec for rec, *_ in folds]
    R.atomic(FREEZE, dict(files={"adaptive40.py": R.sha(HERE/"adaptive40.py")},
                         parents={p.name: R.sha(p) for p in (Entry.FREEZE, F.FREEZE)},
                         routing=list(routers()), continuation=C.FAMILIES["EN441"], counts=counts,
                         held="Fit dense 3/6/10/15 checkpoints. Evaluate only source-reachable target/time exits, with earlier observed reachability before fitting.",
                         adoption="Require same-support prior-date economic evidence before wallet overlays."))


def score():
    assert not INDEX.exists()
    frozen = Entry.guard(FREEZE)
    for path, sha in frozen["parents"].items():
        assert R.sha(HERE/path) == sha
    data, tapes = F.panel(), tape_map()
    results = {}
    for u in C.books():
        for cell in routers():
            key, item = score_routing(data, tapes, u, cell)
            results[key] = item
            print(key, flush=True)
    held = {(u, arm, h): management_rows(data, tapes, u, arm, h)
            for u in C.books() for arm in F.ARMS for h in (10, 20)}
    for u in C.books():
        for cell in C.FAMILIES["EN441"]:
            key, item = management(data, tapes, cell, u, held)
            results[key] = item
            print(key, item["gates"], flush=True)
    R.atomic(INDEX, results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "score"))
    (prepare if parser.parse_args().phase == "prepare" else score)()
