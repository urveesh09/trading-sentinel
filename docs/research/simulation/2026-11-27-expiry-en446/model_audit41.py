"""Independently refit sampled chronological payoff-model vintages."""
from collections import Counter
from hashlib import sha256
import json

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression

from action41 import C, outcomes
from common41 import ARMS, HERE, OUT, R, sha, tapes
from learn41 import data_for, folds, roster
import test_learn41

# One representative of each fitted payoff class, across early/middle/late
# vintages per index. Every action price is independently audited elsewhere.
CASES = ("EN448:0003", "EN453:0002", "EN450:0005", "EN450:0006", "CTL450_DIRECT_40")


def ridge(x, y, w):
    design = np.column_stack((np.ones(len(x)), x))
    penalty = np.sqrt(.1) * np.eye(design.shape[1])[1:]
    weighted = np.sqrt(w)
    return np.linalg.lstsq(np.vstack((design*weighted[:, None], penalty)),
                           np.r_[np.asarray(y)*weighted, np.zeros(len(penalty))], rcond=None)[0]


def calc(beta, matrix):
    return beta[0] + matrix@beta[1:]


def masks(nodes, matrix):
    ancestry = [(0, np.arange(len(matrix)))]
    leaves = {}
    while ancestry:
        number, positions = ancestry.pop()
        node = nodes[number]
        if node["is_leaf"]:
            leaves[number] = positions
        else:
            cut = matrix[positions, node["feature_idx"]] <= node["num_threshold"]
            ancestry.append((node["left"], positions[cut]))
            ancestry.append((node["right"], positions[~cut]))
    return leaves


def shallow(x, y, dates, weights, to, classification):
    cls = HistGradientBoostingClassifier if classification else HistGradientBoostingRegressor
    model = cls(max_leaf_nodes=4, max_iter=50, learning_rate=.05, min_samples_leaf=40,
                random_state=41, early_stopping=False).fit(x, y, sample_weight=weights)
    outside = np.zeros(len(to), dtype=bool)
    checked = 0
    for trees in model._predictors:
        for tree in trees:
            train, test = (masks(tree.nodes, mat) for mat in (x, to))
            assert sum(len(v) for v in train.values()) == len(x)
            for number, positions in train.items():
                checked += 1
                if len(positions) < 40 or len(set(dates[positions])) < 10:
                    outside[test[number]] = True
    if classification:
        a = model.predict_proba(to)
        a[outside] = [np.average(y == k, weights=weights) for k in model.classes_]
        return a, model.classes_, checked
    a = model.predict(to)
    a[outside] = np.average(y, weights=weights)
    return a, (), checked


def reconstruct(train, test, tape, arm, mode):
    dates = np.array([r.date for r in train])
    per_date = Counter(dates)
    weights = np.array([1/per_date[d] for d in dates])
    x = np.asarray([r.features for r in train])
    means = (weights@x)/sum(weights)
    scale = np.sqrt(((x-means)**2).T@weights/sum(weights))
    scale[scale < 1e-10] = 1
    x = (x-means)/scale
    to = (np.asarray([r.features for r in test])-means)/scale
    results = [outcomes(tape[r.index, r.date], r.action, arm) for r in train]
    net = np.asarray([r.net for r in results], dtype=float)
    checked = 0
    if mode == "DIRECT":
        return calc(ridge(x, net, weights), to), checked
    if mode.startswith("HURDLE"):
        cls = np.sign(net).astype(int)
        tf = mode == "HURDLE_NONLINEAR"
        if tf:
            cp, cl, checked = shallow(x, cls, dates, weights, to, True)
        else:
            classifier = LogisticRegression(C=.1, solver="lbfgs", max_iter=300).fit(x, cls, sample_weight=weights)
            cp, cl = classifier.predict_proba(to), classifier.classes_
        val = np.zeros(len(test))
        for label in (-1, 1):
            keep = cls == label
            mean = np.average(net[keep], weights=weights[keep])
            ratio = weights[keep].sum()/(weights[keep].sum()+15*weights.mean())
            if tf:
                estimate, _, n = shallow(x[keep], net[keep], dates[keep], weights[keep], to, False)
                checked += n
            else:
                estimate = calc(ridge(x[keep], net[keep], weights[keep]), to)
            val += (mean+ratio*(estimate-mean))*cp[:, tuple(cl).index(label)]
        return val, checked
    directional, remainder = [], []
    for r, out in zip(train, results, strict=True):
        if out.sold is None:
            directional.append(0.)
            remainder.append(out.net)
        else:
            t = tape[r.index, r.date]
            dx = t.x[out.sold, 0]-t.x[out.filled, 0]
            move = r.action.side*dx*r.action.beta*r.action.lot*100 if np.isfinite(dx) else 0.
            directional.append(move)
            remainder.append((out.sell-out.buy)*r.action.lot*100-move)
    entry_filled = np.asarray([o.filled is not None for o in results])
    fill = LogisticRegression(C=.1, max_iter=300).fit(x, entry_filled, sample_weight=weights)
    expected_cost = fill.predict_proba(to)[:, 1]*[r.action.cost for r in test]
    y = calc(ridge(x, directional, weights), to)-expected_cost
    if mode == "INDEX_PLUS_RESIDUAL":
        y += calc(ridge(x, remainder, weights), to)
    return y, checked


def main():
    path = HERE / "model-verification.json"
    assert not path.exists()
    receipts = R.read(HERE / "learn-index.json")
    models = {c["id"]: c for c in roster()}
    mp = tapes()
    completed = {}
    for id in CASES:
        c = models[id]
        data = data_for(c)
        for u in C.books():
            k = u+"|"+id
            item = receipts[k]
            f = OUT / item["file"]
            assert sha(f) == item["sha256"]
            raw = R.read(f)
            ixs = [i for i,z in enumerate(raw["windows"]) if "calibration_offsets" in z and z["source_test_actions"]]
            selected = sorted(set((ixs[0], ixs[len(ixs)//2], ixs[-1]))) if ixs else []
            comparisons, leaf_regions = 0, 0
            used = []
            table = {(p[0], p[1], p[2]): p for p in raw["predictions"]}
            for i, (state, fit, cal, test) in enumerate(folds(data, u, c)):
                if i not in selected:
                    continue
                offsets = raw["windows"][i]["calibration_offsets"]
                sample = test[::max(1, len(test)//9)][:9]
                used.append(state["test_dates"][0])
                for j, arm in enumerate(ARMS):
                    y, checked = reconstruct(fit, sample, mp, arm, c["model"])
                    expect = [table[r.date, r.action.bar, r.action.side][3][j] for r in sample]
                    np.testing.assert_allclose(y+offsets[j], expect, atol=3e-6, rtol=1e-10,
                                               err_msg=f"{k} {used[-1]} {arm}")
                    comparisons += len(sample)
                    leaf_regions += checked
            completed[k] = dict(vintages=used, independent_predictions=comparisons,
                                checked_tree_regions=leaf_regions)
            print(k, completed[k], flush=True)
    R.atomic(path, dict(scope="Representative model classes by index. Earlier fit sets reproduced; aggregated elsewhere.",
                        cases=completed))


if __name__ == "__main__":
    main()
