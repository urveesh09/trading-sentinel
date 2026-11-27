"""Chronological candle comparisons for ordered paths, option erosion and payoff hurdles."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression

from action41 import C, bind, outcomes, sources
from common41 import A, ARMS, CELLS, F, HERE, R, digest, drive, freeze, record, tapes, verify
from repair41 import chronological, gate_reason, select
import wallet41 as W

STAGE = "learn"
BASE = "TIME_CONTRACT_MEAN"
MIN_FIT = {"HURDLE_NONLINEAR": 60}
TREE = dict(max_leaf_nodes=4, max_iter=50, learning_rate=.05,
            min_samples_leaf=40, random_state=41, early_stopping=False)


@dataclass(frozen=True)
class Row:
    action: object
    features: tuple
    grid: bool
    event: bool

    @property
    def date(self):
        return self.action.date

    @property
    def index(self):
        return self.action.index


def ordered(t, action, lookback, sequence):
    i, side = action.bar, action.side
    sigma = A.noise20(t, i)
    if sigma is None or i < lookback or int(t.minute[i] - t.minute[i-lookback]) != lookback:
        return ()
    p = side * t.close[i-lookback:i+1]
    if not np.isfinite(p).all():
        return ()
    moves = np.diff(p) / sigma
    total, variation = moves.sum(), np.abs(moves).sum()
    if not sequence:
        return (*np.quantile(moves, (0, .25, .75, 1)), total, variation,
                float(np.std(moves)), sum(moves > 0)/lookback, sum(moves < 0)/lookback,
                float(np.abs(moves).max()), float(np.mean(moves**2)))
    max_i, min_i = lookback - np.argmax(p[::-1]), lookback - np.argmin(p[::-1])
    signs = np.sign(moves)
    live = signs[signs != 0]
    turns = np.flatnonzero(live[1:] != live[:-1])
    change = float(live[-1]) if len(turns) else 0.
    return (*(block.sum() for block in np.array_split(moves, 4)), total, variation,
            (p[-1]-p[max_i])/sigma, (p[-1]-p[min_i])/sigma,
            (lookback-max_i)/lookback, (lookback-min_i)/lookback, change)


def premium(t, a):
    i, j, side = a.bar, a.j, a.side
    if a.beta is None or i < 5 or t.minute[i]-t.minute[i-5] != 5:
        return ()
    cp = t.q[i, j, 3]
    lag = t.q[i-5, j, 3]
    dx = side*(t.close[i]-t.close[i-5])
    step = C.R.L4.spec_of(t).step
    if not np.isfinite([cp, lag, dx]).all() or cp <= 0 or lag <= 0:
        return ()
    x = np.diff(t.close[i-20:i+1])
    y = np.diff(t.q[i-20:i+1, :, 3], axis=0)
    valid = np.isfinite(y) & np.isfinite(x[:, None])
    weighted_x = np.where(valid, x[:, None], 0.)
    weighted_y = np.where(valid, y, 0.)
    denominator = np.sum(weighted_x**2, axis=0)
    beta = np.divide((weighted_x*weighted_y).sum(axis=0)*t.kinds, denominator,
                     where=denominator > 0, out=np.zeros_like(denominator))
    both = (t.kinds == side) & (valid.sum(axis=0) >= 16) & (beta > 0) & (beta <= 1.5)
    residual = t.q[i, :, 3] - t.q[i-5, :, 3] - beta*dx
    mask = both & np.isfinite(residual) & (np.arange(len(residual)) != j)
    if not mask.any():
        return ()
    intrinsic = max(0., side*(t.close[i]-t.strikes[j]))
    return (a.beta, (cp-intrinsic)/cp, (cp-lag-a.beta*dx)/step, float(np.median(residual[mask]))/step)


def features(t, a, name, lookback=12):
    memo = C.cache(t, "features41")
    key = (a.bar, a.j, a.flat, name, lookback)
    if key not in memo:
        x = F.x_values(t, a, a.bar, a.j, a.side)
        if not x:
            return ()
        if name == "OLD_AGGREGATE":
            memo[key] = x if len(x) == 11 else ()
        else:
            timing = ((a.flat-a.decision_minute)/134, *x[1:4])
            path = ordered(t, a, lookback, name != "ORDER_REMOVED")
            prem = premium(t, a) if name in ("ORDERED_PREMIUM", "DECOMPOSITION") else ()
            if name == "DECOMPOSITION":
                memo[key] = (*timing, *x[4:8], *prem) if prem else ()
            elif name == "ORDERED_PREMIUM":
                memo[key] = (*timing, *path, *prem) if path and prem else ()
            else:
                memo[key] = (*timing, *path) if path else ()
    return memo[key]


def roster():
    for cell in CELLS["EN448"]:
        p = cell["parameters"]
        yield dict(id=cell["id"], lookback=p["lookback_minutes"], features=p["state"],
                   model="HURDLE_NONLINEAR", horizon=20, target=True)
    for lookback in (6, 12, 24):
        yield dict(id=f"CTL448_LINEAR_{lookback}", lookback=lookback, features="ORDERED",
                   model="HURDLE_LINEAR", horizon=20, target=True)
    for cell in CELLS["EN450"]:
        p = cell["parameters"]
        yield dict(id=cell["id"], lookback=12, features="DECOMPOSITION",
                   model=p["heads"], horizon=p["horizon_minutes"], target=False)
    for horizon in (10, 20, 40):
        for mode in ("DIRECT", "RESIDUAL_MEAN"):
            yield dict(id=f"CTL450_{mode}_{horizon}", lookback=12, features="DECOMPOSITION",
                       model=mode, horizon=horizon, target=False)
    for cell in CELLS["EN453"]:
        p = cell["parameters"]
        yield dict(id=cell["id"], lookback=12, features=p["features"],
                   model="HURDLE_LINEAR" if p["model"] == "REGULARIZED_HURDLE" else "HURDLE_NONLINEAR",
                   horizon=20, target=True)
    for mode in ("DIRECT", "HURDLE_CLASS_MEANS", "SHUFFLED"):
        yield dict(id=f"CTL453_{mode}", lookback=12, features="ORDERED",
                   model=mode, horizon=20, target=True)


def lead_rows(t, case, event_by_bar=None, grid=None, flat=C.FLAT):
    if grid is None:
        grid = {int(i) for i in np.flatnonzero((t.minute >= 780) & (t.minute <= 885) &
                                               ((t.minute-780) % 3 == 0))}
    if event_by_bar is None:
        event_by_bar = {e.bar: e.origin for e in sources(t, "EN437_CENTRAL")}
    result = []
    source = case.get("source", "EN437_CENTRAL")
    for i in sorted(grid | event_by_bar.keys()):
        known = []
        for side in (1, -1):
            _, a = bind(t, C.Event(i, side, event_by_bar.get(i, i)), source=source,
                        horizon=case["horizon"], flat=flat, take_profit=case["target"])
            if a is None:
                continue
            x = features(t, a, case["features"], case["lookback"])
            # Match the longest history's support when comparing ordered encodings.
            if x and (not case["id"].startswith(("EN448", "CTL448")) or ordered(t, a, 24, True)):
                known.append(Row(a, x, i in grid, i in event_by_bar))
        # Both directions share a common legal decision population.
        if len(known) == 2:
            result.extend(known)
    return result


@lru_cache(maxsize=12)
def market_panel(feature, lookback, horizon, target, matched_24):
    case = dict(id="EN448_MATCHED" if matched_24 else "", features=feature,
                lookback=lookback, horizon=horizon, target=target)
    return {(u, t.day): lead_rows(t, case) for u, book in C.books().items() for t in book}


def data_for(case):
    return market_panel(case["features"], case["lookback"], case["horizon"], case["target"],
                        case["id"].startswith(("EN448", "CTL448")))


def folds(data, u, case):
    cfg = dict(case, calibration=10, fit_cap=80, fit_min=MIN_FIT.get(case["model"], 30))
    return chronological(data, u, cfg, lambda arr, role: [r for r in arr if r.grid] if role == "FIT"
                         else [r for r in arr if r.event])


def rows_x(rows):
    return np.array([r.features for r in rows], dtype=float)


def component(t, a, out):
    if out.filled is None or out.sold is None:
        return 0., out.net, 0.
    gross = (out.sell-out.buy)*a.lot*100
    b, s = t.x[out.filled, 0], t.x[out.sold, 0]
    if not np.isfinite([b, s]).all():
        return 0., gross, gross-out.net
    index_gain = a.beta * a.side * (s-b) * a.lot * 100.
    return index_gain, gross-index_gain, gross-out.net


def leaf_regions(model, x):
    for generation in model._predictors:
        for tree in generation:
            nodes = tree.nodes
            route = np.zeros(len(x), dtype=np.int64)
            while True:
                live = ~nodes["is_leaf"][route].astype(bool)
                if not live.any():
                    break
                sub = nodes[route[live]]
                compare = x[live, sub["feature_idx"]] <= sub["num_threshold"]
                route[live] = np.where(compare, sub["left"], sub["right"])
            yield route


def nonlinear(x, y, w, dates, classifier):
    model = (HistGradientBoostingClassifier if classifier else HistGradientBoostingRegressor)(**TREE)
    model.fit(x, y, sample_weight=w)
    bad, counts = [], Counter()
    date_codes = np.unique(dates, return_inverse=True)[1]
    for routes in leaf_regions(model, x):
        # One tree's terminal region is supported only by independent earlier dates.
        leaves = {}
        for k in np.unique(routes):
            selected = routes == k
            leaves[int(k)] = (int(selected.sum()), len(np.unique(date_codes[selected])))
        counts.update("supported" if all((n >= 40, d >= 10)) else "fallback" for n, d in leaves.values())
        bad.append(tuple(k for k, (n, d) in leaves.items() if n < 40 or d < 10))
    if classifier:
        prior = np.array([w[y == k].sum()/w.sum() for k in model.classes_])
    else:
        prior = float(np.average(y, weights=w))

    def estimate(xx):
        value = model.predict_proba(xx) if classifier else model.predict(xx)
        flag = np.zeros(len(xx), dtype=bool)
        for routes, invalid in zip(leaf_regions(model, xx), bad, strict=True):
            if invalid:
                flag |= np.isin(routes, invalid)
        value[flag] = prior
        return value
    params = digest([[node.nodes.tolist() for node in tree] for tree in model._predictors])
    return estimate, dict(regions=counts, tree_hash=params), getattr(model, "classes_", None)


def shrink_head(x, y, w, dates, mode, mean_weight):
    prior = float(np.average(y, weights=w))
    shrink = w.sum() / (w.sum()+15*mean_weight)
    if mode == "HURDLE_NONLINEAR":
        fn, status, _ = nonlinear(x, y, w, dates, False)
    elif mode == "HURDLE_CLASS_MEANS":
        return lambda xx: np.full(len(xx), prior), {"constant": prior}
    else:
        beta = F.ridge(x, y, w)
        fn = lambda xx: F.apply_ridge(xx, beta)
        status = dict(coefficients=beta.tolist())
    return lambda xx: prior + shrink*(fn(xx)-prior), status


def fit_model(train, tape_map, arm, case):
    x, w = rows_x(train), F.train_weights(train)
    center, scale = F.standard(x, w)
    z = (x-center)/scale
    results = [outcomes(tape_map[r.index, r.date], r.action, arm) for r in train]
    y = np.array([v.net for v in results], dtype=float)
    dates = np.array([r.date for r in train])
    labels = np.sign(y).astype(int)
    # Zero-reward/no-fill observations retain their probability mass.
    cls = {str(g): len(np.unique(dates[labels == g])) for g in (-1, 0, 1)}
    if min(cls["-1"], cls["1"]) < 5:
        return None, dict(class_dates=cls)
    mode = case["model"]
    meta = dict(class_dates=cls, feature_transform_hash=digest([center.tolist(), scale.tolist()]))
    if mode == "SHUFFLED":
        # Shift entire ordered date blocks through a circular chronology-breaking control.
        # Within each block map quantile-normalized row offsets when block sizes differ.
        unique = np.unique(dates)
        shuffled = np.empty_like(y)
        for i, day in enumerate(unique):
            dst = np.flatnonzero(dates == day)
            src = y[dates == unique[(i + len(unique)//2) % len(unique)]]
            shuffled[dst] = src[np.arange(len(dst))*len(src)//len(dst)]
        y = shuffled
        mode = "DIRECT"
    if mode.startswith("HURDLE_"):
        if mode == "HURDLE_NONLINEAR":
            prob, classification, classes = nonlinear(z, labels, w, dates, True)
        else:
            classifier = LogisticRegression(C=.1, solver="lbfgs", max_iter=300).fit(z, labels, sample_weight=w)
            prob, classes = classifier.predict_proba, classifier.classes_
            classification = dict(coefficients=classifier.coef_.tolist(), intercepts=classifier.intercept_.tolist())
        heads, facts = {}, {}
        for g in (-1, 1):
            mask = labels == g
            heads[g], facts[g] = shrink_head(z[mask], y[mask], w[mask], dates[mask], mode, w.mean())
        meta.update(classifier=classification, magnitude=facts)
        def prediction(xx):
            p = prob(xx)
            return sum(p[:, i]*heads[g](xx) for i, g in enumerate(classes) if g)
    elif mode in ("INDEX_ONLY", "INDEX_PLUS_RESIDUAL", "RESIDUAL_MEAN"):
        values = np.array([component(tape_map[r.index, r.date], r.action, o)
                           for r, o in zip(train, results, strict=True)])
        beta = F.ridge(z, values[:, 0], w)
        residual = F.ridge(z, values[:, 1], w)
        # Known decision-time friction is charged in proportion to the
        # earlier fill chance. Full-loss unresolved outcomes stay in residual.
        fill = LogisticRegression(C=.1, max_iter=300).fit(
            z, [o.filled is not None for o in results], sample_weight=w)
        prior = float(np.average(values[:, 1], weights=w))
        meta.update(index_coefficients=beta.tolist(), residual_coefficients=residual.tolist(),
                    residual_mean=prior, fill_coefficients=fill.coef_.tolist())
        def prediction(xx, rows):
            friction = fill.predict_proba(xx)[:, 1] * [r.action.cost for r in rows]
            base = F.apply_ridge(xx, beta) - friction
            if mode == "INDEX_ONLY":
                return base
            return base + (F.apply_ridge(xx, residual) if mode == "INDEX_PLUS_RESIDUAL" else prior)
    else:
        beta = F.ridge(z, y, w)
        meta["coefficients"] = beta.tolist()
        def prediction(xx):
            return F.apply_ridge(xx, beta)

    def estimate(rows):
        if not rows:
            return np.empty(0)
        v = (rows_x(rows)-center)/scale
        if mode in ("INDEX_ONLY", "INDEX_PLUS_RESIDUAL", "RESIDUAL_MEAN"):
            return prediction(v, rows)
        return prediction(v)
    return estimate, meta


def time_estimate(train, tape_map, arm):
    def group(r):
        return r.index, r.action.contract, r.action.decision_minute//30
    ys = np.array([outcomes(tape_map[r.index, r.date], r.action, arm).net for r in train])
    w = F.train_weights(train)
    prior = float(np.average(ys, weights=w))
    p = 15*w.mean()
    groups = defaultdict(list)
    for i, r in enumerate(train):
        groups[group(r)].append(i)
    values = {key: (w[inds]@ys[inds]+p*prior)/(w[inds].sum()+p) for key, inds in groups.items()}
    return lambda rows: np.array([values.get(group(r), prior) for r in rows])


def calibrate(rows, raw, tape_map):
    weights = F.train_weights(rows)
    actual = np.array([[outcomes(tape_map[r.index, r.date], r.action, arm).net for arm in ARMS] for r in rows])
    return np.average(actual-raw, weights=weights, axis=0)


def by_date(rows, selected):
    result = defaultdict(list)
    for i in selected:
        result[rows[i].date].append(rows[i].action)
    return result


def dated_market(u, action_rows, calendar, tape_map):
    return [W.path([tape_map[u, d] for d in calendar], action_rows, arm,
                   A.MANDATES["PRIMARY"], evaluator=outcomes) for arm in ARMS]


def run_case(data, tape_map, u, case, split=None):
    notes, predictions, calibration_books = [], [], []
    admitted, potential, controls = (defaultdict(list) for _ in range(3))
    for state, fit, cal, test in (folds(data, u, case) if split is None else split):
        note = dict(state)
        notes.append(note)
        if not state["supported"]:
            note["gate"] = "INCONCLUSIVE_SUPPORT"
            continue
        models, baselines, facts = [], [], []
        for arm in ARMS:
            fn, support = fit_model(fit, tape_map, arm, case)
            facts.append(support)
            if fn is None:
                break
            models.append(fn)
            baselines.append(time_estimate(fit, tape_map, arm))
        note["model_receipts"] = facts
        if len(models) != 2:
            note["gate"] = "INCONCLUSIVE_CLASS_SUPPORT"
            continue

        def predicted(models, rows):
            return np.column_stack([fn(rows) for fn in models])

        cal_x, cal_b = predicted(models, cal), predicted(baselines, cal)
        dx, db = calibrate(cal, cal_x, tape_map), calibrate(cal, cal_b, tape_map)
        selected, base = select(cal, cal_x+dx, cal_b+db), select(cal, cal_b+db)
        cp = dated_market(u, by_date(cal, selected), state["calibration_dates"], tape_map)
        bp = dated_market(u, by_date(cal, base), state["calibration_dates"], tape_map)
        cm, bm = ([p["metrics"] for p in path] for path in (cp, bp))
        gate, reasons = gate_reason(cm, bm, len(selected))
        note.update(gate=gate, gate_reasons=reasons, calibration=cm, baseline=bm,
                    selected=len(selected), baseline_selected=len(base),
                    calibration_offsets=dx.tolist(), baseline_offsets=db.tolist())
        calibration_books.append(dict(test_start=state["test_dates"][0], candidate=cp, control=bp))
        if not test:
            continue
        value, base = predicted(models, test)+dx, predicted(baselines, test)+db
        selected, reference = select(test, value, base), select(test, base)
        selected_set, ref_set = set(selected), set(reference)
        opened = gate == "ECONOMICALLY_ADMITTED"
        for d, actions in by_date(test, selected).items():
            potential[d].extend(actions)
            if opened:
                admitted[d].extend(actions)
        for d, actions in by_date(test, reference).items():
            controls[d].extend(actions)
        for j, r in enumerate(test):
            preds = value[j].tolist()
            actual = [outcomes(tape_map[r.index, r.date], r.action, arm).net for arm in ARMS]
            predictions.append((r.date, r.action.bar, r.action.side, preds, base[j].tolist(),
                                actual, j in selected_set, j in ref_set, opened))
    wallet_paths = {}
    for name, actions in (("ADMITTED", admitted), ("UNGATED_CONTROL", potential), ("TIME_CONTROL", controls)):
        for mandate, floor in A.MANDATES.items():
            pair = [W.path(C.books()[u], actions, arm, floor, evaluator=outcomes) for arm in ARMS]
            wallet_paths[f"{name}|{mandate}"] = dict(arms=pair, matching=W.matching(*(p["days"] for p in pair)))
    return dict(windows=notes, predictions=predictions, calibration_books=calibration_books, paths=wallet_paths)


def prepare():
    from test_learn41 import run
    tests = run()
    counts = {}
    for case in roster():
        data = data_for(case)
        for u in C.books():
            counts[u+"|"+case["id"]] = [s for s, _, _, _ in folds(data, u, case)]
    freeze(STAGE, ("learn41.py", "repair41.py", "action41.py", "wallet41.py", "test_learn41.py"),
           list(roster()), dict(folds=counts, tests=tests, tree=TREE, clocks="dense 3-minute FIT, both-side EN437_CENTRAL APPLY"))


def summary(result):
    return dict(gates=Counter(w["gate"] for w in result["windows"]),
                outer={k: [p["metrics"] for p in v["arms"]] for k, v in result["paths"].items()},
                after_cost_selected_action_net=[sum(x[5][arm] for x in result["predictions"] if x[6])
                                                for arm in (0, 1)])


def score():
    index = HERE / "learn-index.json"
    assert not index.exists()
    verify(STAGE, list(roster()))
    tape_map = tapes()
    items = {}
    for case in roster():
        data = data_for(case)
        for u in C.books():
            key = u+"|"+case["id"]
            result = run_case(data, tape_map, u, case)
            items[key] = {**record(STAGE, key, result), **summary(result)}
            print(key, items[key]["gates"], flush=True)
    R.atomic(index, items)


if __name__ == "__main__":
    drive(prepare, score)
