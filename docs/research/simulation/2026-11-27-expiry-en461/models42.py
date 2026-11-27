"""Earlier-date direct-net fits, independent calibration and matched wallet scoring."""
from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache

import numpy as np

from common42 import A, ARMS, F, R, books
from execution42 import action_for, evaluate
from learn41 import data_for as lead_data
from repair41 import gate_reason, select
from wallet41 import path

FLOOR = A.MANDATES["PRIMARY"]


@lru_cache(maxsize=10)
def reference_panel(horizon, reserve):
    case = dict(id="REFERENCE", features="DECOMPOSITION", lookback=12, horizon=horizon, target=False)
    return {key: [replace(row, action=action_for(row.action, reserve),
                          features=((914-reserve-row.action.decision_minute)/134, *row.features[1:]))
                  for row in rows] for key, rows in lead_data(case).items()}


def timeline(panel, u):
    days = sorted(d for index, d in panel if index == u)
    for start in range(45, len(days), 5):
        before = [d for d in days[:start-15] if any(r.grid for r in panel[u, d])][-60:]
        offset, gate, outer = days[start-15:start-10], days[start-10:start], days[start:start+5]
        train = [r for d in before for r in panel[u, d] if r.grid]
        if len(before) >= 30 and len(train) >= 300:
            assert max(before) < offset[0] < gate[0] < outer[0]
        yield before, offset, gate, outer, train


def actual(rows, mp, evaluator):
    return np.array([[evaluator(mp[r.index, r.date], r.action, arm).net for arm in ARMS]
                     for r in rows], dtype=float).reshape(-1, 2)


def design(rows, mode):
    x = np.array([r.features for r in rows], dtype=float)
    sides = np.array([r.action.side for r in rows], dtype=float)
    if mode in ("PARTIAL_SIDE_POOLING", "UNSHRUNK"):
        x = np.column_stack((x, sides, sides[:, None]*x))
    return x


def weighted_fit(x, y, w, mode):
    center, scale = F.standard(x, w)
    z = (x-center)/scale
    penalties = np.full(x.shape[1], .1)
    if mode in ("PARTIAL_SIDE_POOLING", "UNSHRUNK"):
        penalties[x.shape[1]//2:] = 1. if mode == "PARTIAL_SIDE_POOLING" else .1
    zz = np.column_stack((np.ones(len(x)), z))
    reg = np.diag(np.r_[0., penalties])
    beta = np.linalg.solve(zz.T@(w[:, None]*zz)+reg, zz.T@(w[:, None]*y))
    independently = np.linalg.lstsq(np.vstack((np.sqrt(w)[:, None]*zz, np.sqrt(reg))),
                                    np.vstack((np.sqrt(w)[:, None]*y, np.zeros_like(beta))), rcond=None)[0]
    np.testing.assert_allclose(beta, independently, rtol=1e-6, atol=1e-5)
    return center, scale, beta


def fit(train, y, mode=None):
    w = F.train_weights(train)
    x = design(train, mode)
    center, scale, beta = weighted_fit(x, y, w, mode)

    def forecast(rows):
        if not rows:
            return np.empty((0, 2))
        return beta[0] + ((design(rows, mode)-center)/scale) @ beta[1:]

    return forecast, dict(center=center.tolist(), scale=scale.tolist(), coefficients=beta.tolist(),
                          independent_augmented_solve=True)


def time_model(train, y):
    def key(row):
        return row.index, row.action.contract, row.action.decision_minute//30

    w = F.train_weights(train)
    prior = w@y/w.sum()
    p = 15*w.mean()
    groups = defaultdict(list)
    for i, row in enumerate(train):
        groups[key(row)].append(i)
    values = {k: (w[v]@y[v] + p*prior)/(w[v].sum() + p) for k, v in groups.items()}
    return lambda rows: np.array([values.get(key(row), prior) for row in rows]).reshape(-1, 2)


def offset(rows, residuals):
    if not rows:
        return np.zeros(2)
    return np.average(residuals, axis=0, weights=F.train_weights(rows))


def calibration(mode, seed_rows, seed, gate_rows, gate, gate_dates):
    """Use realized residuals only after the entire exchange date has ended."""
    zero = np.zeros(2)
    if mode == "ZERO":
        return np.zeros_like(gate), zero, {}
    if mode == "SAME_TEN":
        d = offset(gate_rows, gate)
        return np.broadcast_to(d, gate.shape), d, {}
    d = offset(seed_rows, seed)
    if mode == "SPLIT":
        return np.broadcast_to(d, gate.shape), d, {}
    prior = Counter(r.date for r in seed_rows)
    history = Counter(prior)
    sums = sum((row/prior[r.date] for r, row in zip(seed_rows, seed, strict=True)), zero.copy())
    values = np.empty_like(gate)
    audit = {}
    for date in gate_dates:
        inds = [i for i, row in enumerate(gate_rows) if row.date == date]
        pre = sums/len(history) if history else zero
        values[inds] = pre
        audit[date] = dict(dates=list(history), adjustment=pre.tolist())
        if inds:
            sums += gate[inds].mean(axis=0)
            history[date] = len(inds)
    return values, sums/len(history) if history else zero, audit


def by_date(rows, indices):
    out = defaultdict(list)
    for i in indices:
        out[rows[i].date].append(rows[i].action)
    return out


def score_paths(book, selected, evaluator, *, floors=None, arms=ARMS):
    return {label: {arm: path(book, selected, arm, floor, evaluator=evaluator)
                    for arm in arms} for label, floor in (floors or A.MANDATES).items()}


def add(target, source):
    for day, rows in source.items():
        target[day].extend(rows)


def run(panel, mp, u, mode, *, evaluator=evaluate, pooling=None, transform=None,
        model_fit=None, picker=select, eligibility=None, lanes=("ADMITTED", "MECHANISM", "TIME")):
    notes, outer_predictions = [], []
    selected = {name: defaultdict(list) for name in lanes}
    for fit_days, seed_days, gate_days, outer_days, train in timeline(panel, u):
        test, seed, gate = ([r for d in ds for r in panel[u, d] if r.event]
                            for ds in (outer_days, seed_days, gate_days))
        if eligibility:
            test, seed, gate = (eligibility(rows) for rows in (test, seed, gate))
        note = dict(fit_dates=fit_days, offset_dates=seed_days, gate_dates=gate_days, outer_dates=outer_days,
                    counts=[len(z) for z in (train, seed, gate, test)],
                    source_dates=[sorted({r.date for r in z}) for z in (seed, gate, test)])
        notes.append(note)
        if len(fit_days) < 30 or len(train) < 300:
            note["gate"] = "INCONCLUSIVE_FIT_SUPPORT"
            continue
        y = actual(train, mp, evaluator)
        clock = time_model(train, y)
        if transform:
            train, seed, gate, test, extra = transform(fit_days, train, seed, gate, test)
            note["transform"] = extra
        forecast, stats = (model_fit(train, y, mp, evaluator) if model_fit else fit(train, y, pooling))
        note["model"] = stats
        if forecast is None:
            note["gate"] = "INCONCLUSIVE_MODEL_SUPPORT"
            continue

        def adjusted(model):
            raw_seed, raw_gate = model(seed), model(gate)
            first, last, log = calibration(mode, seed, seed_y-raw_seed, gate, gate_y-raw_gate, gate_days)
            return raw_gate+first, model(test)+last, dict(outer_adjustment=last.tolist(), prior_only=log)

        seed_y, gate_y = actual(seed, mp, evaluator), actual(gate, mp, evaluator)
        v, x, cx = adjusted(forecast)
        b, z, cb = adjusted(clock)
        gate_picks, time_picks = picker(gate, v, b), select(gate, b)
        base_paths = [path([mp[u,d] for d in gate_days], by_date(gate, j), arm, FLOOR, evaluator=evaluator)
                      for arm in ARMS for j in (gate_picks, time_picks)]
        gate_status, conditions = gate_reason([p["metrics"] for p in base_paths[::2]],
                                              [p["metrics"] for p in base_paths[1::2]], len(gate_picks))
        if len(note["source_dates"][1]) < 10 or (mode in ("SPLIT", "PREQUENTIAL") and not seed):
            gate_status = "INCONCLUSIVE_GATE_SUPPORT"
        note.update(gate=gate_status, conditions=conditions, model_calibration=cx, baseline_calibration=cb,
                    gate_wallets=base_paths, gate_picks=len(gate_picks), baseline_picks=len(time_picks))
        active = gate_status == "ECONOMICALLY_ADMITTED"
        j, j0 = picker(test, x, z), select(test, z)
        if active and "ADMITTED" in lanes:
            add(selected["ADMITTED"], by_date(test, j))
        if "MECHANISM" in lanes:
            add(selected["MECHANISM"], by_date(test, j))
        if "TIME" in lanes:
            add(selected["TIME"], by_date(test, j0))
        picked, control = set(j), set(j0)
        for i, (row, target) in enumerate(zip(test, actual(test, mp, evaluator), strict=True)):
            a = row.action
            outer_predictions.append((a.date, a.bar, a.side, a.contract, x[i].tolist(), z[i].tolist(),
                                      target.tolist(), i in picked, i in control, active))
    return dict(windows=notes, predictions=outer_predictions,
                paths={k: score_paths(books()[u], rows, evaluator) for k, rows in selected.items()})


def summary(result):
    return dict(gates=Counter(w["gate"] for w in result["windows"]),
                paths={k: {m: {a: p["metrics"] for a, p in pair.items()} for m, pair in v.items()}
                       for k, v in result["paths"].items()},
                selections=sum(p[7] for p in result["predictions"]),
                by_side={str(s): dict(actions=len(p), selected=sum(r[7] for r in p),
                                     mean_abs_error=[float(np.mean([abs(r[4][i]-r[6][i]) for r in p]))
                                                     if p else None for i in (0, 1)],
                                     selected_action_net=[sum(r[6][i] for r in p if r[7]) for i in (0, 1)])
                         for s in (-1, 1) for p in [[r for r in result["predictions"] if r[2] == s]]})
