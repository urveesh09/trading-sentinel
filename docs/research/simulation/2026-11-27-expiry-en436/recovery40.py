"""Earlier-date robust fixed-contract premium-recovery diagnostics."""
from collections import Counter
from dataclasses import asdict
from statistics import mean
import argparse

import numpy as np

import core40 as C
import entry40 as Entry
import forecast40 as F
import wallet40 as W
from capital39 import Ledger
from core40 import A, HERE, L, R
from run39 import digest
from test_capital39 import oracle

FREEZE = HERE/"recovery-freeze.json"
INDEX = HERE/"recovery-index.json"


def observation(t, j, i, look):
    if i < look or t.minute[i]-t.minute[i-look] != look:
        return None
    q = t.q[i-look:i+1, j]
    spot = t.close[i-look:i+1]
    if not np.isfinite(q).all() or not np.isfinite(spot).all() or np.any(q[:, 4] <= 0):
        return None
    step = R.L4.spec_of(t).step
    x = np.diff(spot) / step * t.kinds[j]
    y = np.diff(q[:, 3]) / step
    time = (C.FLAT-t.minute[i-look+1:i+1])/134
    return (np.column_stack((x, x*x, time)), y)


def actions(t, i, pair, side=None):
    if pair:
        ready = [C.bind(t, C.Event(i, s, i), "ATM", source="RECOVERY")[1] for s in (1, -1)]
        if (None in ready or t.strikes[ready[0].j] != t.strikes[ready[1].j] or
                sum(a.reserve for a in ready) > C.CAP):
            return ()
        return tuple(ready)
    a = C.bind(t, C.Event(i, side, i), source="RECOVERY")[1]
    return (a,) if a is not None else ()


def observations(t, pair, look, step=3):
    grid = [int(i) for i in np.flatnonzero((t.minute >= 780) & (t.minute <= 885) &
                                          ((t.minute-780) % step == 0))]
    training = []
    for i in grid:
        for s in ((1,) if pair else (1, -1)):
            aa = actions(t, i, pair, s)
            bundles = [observation(t, a.j, i, look) for a in aa]
            if bundles and all(z is not None for z in bundles):
                training.append(bundles)
    return training


def robust_fit(days, time_only):
    x, y, weights = [], [], []
    for day in days:
        observations = [z for pair in day for z in pair]
        a, b = (np.concatenate(rows, axis=0) for rows in zip(*observations))
        x.extend(a)
        y.extend(b)
        weights.extend([1/len(b)]*len(b))
    x, y, w = np.asarray(x), np.asarray(y), np.asarray(weights)
    if time_only:
        x = x[:, 2:]
    center, scale = F.standard(x, w)
    z = (x-center)/scale
    residual_weight = np.ones(len(y))
    for _ in range(4):
        fit = F.ridge(z, y, w*residual_weight)
        err = np.abs(y-F.apply_ridge(z, fit))
        cut = max(.00001, 1.5 * float(np.median(err)))
        residual_weight = np.minimum(1, cut/np.maximum(err, 1e-9))
    def predict(raw):
        z, actual = raw
        if time_only:
            z = z[:, 2:]
        return actual-F.apply_ridge((z-center)/scale, fit)
    return predict


def recovery_events(t, pair, look, model, threshold, invert=False):
    result, armed = [], set()
    events = {e.bar: e for e in C.event_set(t)}
    confirmed = None
    expired = set()
    for i in range(look, t.n):
        minute = int(t.minute[i])
        if not 780 <= minute <= 899:
            continue
        confirmed = events.get(i, confirmed)
        if not pair:
            if confirmed is None or minute-int(t.minute[confirmed.bar]) >= 20:
                continue
            if confirmed.bar in expired:
                continue
            floor = t.close[confirmed.bar]-confirmed.side*(A.atr20(t, confirmed.bar) or 0)
            if confirmed.side*(t.close[i]-floor) <= 0:
                expired.add(confirmed.bar)
                continue
        aa = actions(t, i, pair, confirmed.side if confirmed is not None else 1)
        observed = [observation(t, a.j, i, look) for a in aa]
        if not observed or any(x is None for x in observed):
            continue
        band = np.sum([model(x) for x in observed], axis=0)
        key = tuple(a.j for a in aa) + (() if pair else (confirmed.bar,))
        if invert:
            hit = sum(band[:-1]) >= -threshold and band[-1] < 0
        else:
            hit = sum(band[:-1]) <= threshold and band[-1] > 0
        if hit and key not in armed:
            result.append((i, aa))
            armed.add(key)
            if not pair:
                expired.add(confirmed.bar)
        elif key in armed and sum(band) > 0 and not invert:
            armed.remove(key)
        elif key in armed and sum(band) < 0 and invert:
            armed.remove(key)
    return result


def pair_path(t, decision, actions, arm):
    sp = R.L4.spec_of(t)
    fixed = L.paise(sp.order)
    ledger = Ledger(A.OPENING, C.CAP, "LEGACY_TURNOVER", 1, fixed, "NORMALIZED_M", sp.exchange)
    delay, sell_delay = C.ARMS[arm][1:3]
    for a in actions:
        ledger.record("buy_intent", "B"+str(a.j), "PAIR", 1, a.reserve-fixed)
    confirmed = {}
    orders = []
    for k in range(decision+1, t.n):
        arrival = int(t.minute[k])-1
        if arrival > actions[0].buy_through or arrival >= C.FLAT:
            break
        if arrival < actions[0].buy_from+delay:
            continue
        for a in actions:
            if a.j in confirmed:
                continue
            p = C.execution(t, k, a.j, "BUY", arm)
            if p is None or p > a.limit:
                continue
            gross, fee = L.gross(sp, p), L.fee(sp, p, True)
            ledger.record("buy_fill", "B"+str(a.j), 1, gross, fee)
            orders.append(("BUY", k, a.j, p, gross, fee))
            confirmed[a.j] = k, p, gross+fee
        if len(confirmed) == 2:
            break
    for a in actions:
        if a.j not in confirmed:
            ledger.record("cancel", "B"+str(a.j))
    if not confirmed:
        return dict(net=0, reason="NONFILL", unresolved=0, orders=orders)
    latest = max(k for k, _, _ in confirmed.values())
    reserve = sum(z[2]+fixed for z in confirmed.values())
    trigger, why = latest, "UNBALANCED"
    if len(confirmed) == 1:
        trigger = min(decision+2, t.n-1)
    else:
        why = "TIME"
        for k in range(latest, t.n):
            trigger = k
            if t.minute[k] >= C.FLAT:
                break
            q = [t.q[k, j, 3] for j in confirmed]
            if all(np.isfinite(p) and p > 0 for p in q):
                bids = [R.L4.bid_of(p) for p in q]
                net = sum(L.gross(sp, b)-L.fee(sp, b, False) for b in bids)-sum(z[2] for z in confirmed.values())
                if net <= -.25*reserve:
                    why = "LOSS"
                    break
                if net >= 3*sum(a.cost for a in actions):
                    why = "TARGET"
                    break
            if t.minute[k]-t.minute[latest]+1 >= 20:
                break
    for j in confirmed:
        ledger.record("sell_intent", "S"+str(j), "PAIR", 1)
    for k in range(trigger+1, t.n):
        arrival = int(t.minute[k])-1
        if arrival > C.FLAT:
            break
        if arrival < int(t.minute[trigger])+sell_delay:
            continue
        for j in confirmed:
            if "S"+str(j) not in ledger.sells:
                continue
            p = C.execution(t, k, j, "SELL", arm, trigger)
            if p is None:
                continue
            gross, fee = L.gross(sp, p), L.fee(sp, p, False)
            ledger.record("sell_fill", "S"+str(j), 1, gross, fee-fixed, fixed)
            orders.append(("SELL", k, j, p, gross, fee))
    snap = ledger.snapshot()
    assert oracle(snap["config"], snap["journal"])[0] == ledger.cash
    return dict(net=ledger.cash-A.OPENING, reason=why if not ledger.sells else "UNRESOLVED",
                unresolved=len(ledger.sells), orders=orders, journal=snap, trigger=trigger)


def partition(book, pair, look):
    return {t.day: observations(t, pair, look) for t in book}


def score_cell(book, cell, training):
    p = cell["parameters"]
    look, pair = p["residual_minutes"], p["expression"] == "JOINT_ATM_PAIR"
    out = {}
    windows = []
    for offset in range(30, len(book), 5):
        fit = [t for t in book[:offset] if training[t.day]][-50:]
        if len(fit) < 30:
            continue
        days = [training[t.day] for t in fit]
        fit_dates = [t.day for t in fit]
        test = book[offset:offset+5]
        assert fit_dates[-1] < test[0].day
        for flavor in ("ACTUAL", "TIME_ONLY", "INVERTED"):
            model = robust_fit(days, flavor == "TIME_ONLY")
            prior = [sum(float(model(x).sum()) for x in group) for day in days for group in day]
            threshold = min(0, float(np.quantile(prior, .10)))
            windows.append((fit_dates, [t.day for t in test], flavor, threshold))
            for t in test:
                items = recovery_events(t, pair, look, model, threshold, flavor == "INVERTED")
                for i, a in items:
                    if pair:
                        values = {arm: pair_path(t, i, a, arm) for arm in F.ARMS}
                        baseline_legs = L.pair_contract(t, i, "ATM_STRADDLE")
                        baseline = {arm: L.pair_exit(t, i, baseline_legs, arm)["net"] for arm in F.ARMS} if baseline_legs else {}
                    else:
                        values = {arm: asdict(W.label(t, a[0], arm)) for arm in F.ARMS}
                        baseline = {}
                    out.setdefault(flavor, []).append(dict(day=t.day, i=i, actions=[asdict(x) for x in a],
                                                            arms=values, old_pair_net=baseline))
    summary = {}
    for flavor, rows in out.items():
        summary[flavor] = {arm: dict(actions=len(rows), dates=len({r["day"] for r in rows}),
                                    net=sum(r["arms"][arm]["net"] for r in rows),
                                    exits=Counter(r["arms"][arm]["reason"] for r in rows))
                           for arm in F.ARMS}
    return dict(windows=windows, results=out), summary


def prepare():
    assert not FREEZE.exists()
    Entry.guard(F.FREEZE)
    counts = {}
    for u, book in C.books().items():
        for cell in C.FAMILIES["EN438"]:
            p = cell["parameters"]
            values = partition(book, p["expression"] == "JOINT_ATM_PAIR", p["residual_minutes"])
            counts[f"{u}|{cell['id']}"] = {d: len(v) for d, v in values.items()}
    R.atomic(FREEZE, dict(files={"recovery40.py": R.sha(HERE/"recovery40.py")},
                         parent=R.sha(F.FREEZE), cells=C.FAMILIES["EN438"], counts=counts,
                         cost="Completed fixed-contract closes, separate ATM-pair and ITM regressions; fit-only 10th percentile; no received quote inference."))


def score():
    assert not INDEX.exists()
    z = Entry.guard(FREEZE)
    assert R.sha(F.FREEZE) == z["parent"]
    results = {}
    for u, book in C.books().items():
        for cell in C.FAMILIES["EN438"]:
            p = cell["parameters"]
            values = partition(book, p["expression"] == "JOINT_ATM_PAIR", p["residual_minutes"])
            payload, summary = score_cell(book, cell, values)
            key = f"{u}|{cell['id']}"
            path = HERE/"_local"/("recovery-"+digest(key)[:24]+".json.gz")
            R.atomic(path, payload)
            results[key] = dict(file=path.name, sha256=R.sha(path), economics=summary)
            print(key, {k: [v[a]["actions"] for a in F.ARMS] for k, v in summary.items()}, flush=True)
    R.atomic(INDEX, results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "score"))
    (prepare if parser.parse_args().phase == "prepare" else score)()
