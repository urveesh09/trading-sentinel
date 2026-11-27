"""Prior-date forecasting, economic controls and cutoff-gated action diagnostics."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

import label_panel39 as Panel
import run39 as Run
from action39 import HERE, R


FOLD = 5
MIN_FIT_DATES = 30
CALIBRATION_DATES = 10
PANEL_PATH = HERE / "forecast-label-index.json"
OUTPUT = HERE / "forecast-index.json"
CACHE = HERE / "_local/forecasts"
LABEL_CACHE = {}


def event(row, key, arm):
    item = row["outcomes"][key][arm]
    if isinstance(item, dict):
        return item["event"], item["net"], any(o[0] == "BUY" for o in item["orders"])
    return item[0], item[4], item[2] is not None


def prediction_x(row, family, params, baseline=None):
    x = row["x"]
    if family == 423:
        return x[:9]
    if family == 428:
        return [x[0], x[4], np.log1p(x[9]), np.log1p(x[10]), np.log1p(x[11]), x[12]] if (
            params["forecast"] == "PHYSICAL_VARIANCE") else [x[0], x[4], *row["memory"][1], *row["memory"][2]]
    if family == 430:
        which = (1, 5, 20).index(params["memory_minutes"])
        own, other = row["memory"][which]
        if baseline == "TIME":
            return [x[0]]
        if baseline == "MOMENTUM":
            return [x[0], x[5], x[7]]
        return [x[0], own] if params["process"] == "SAME_SIDE" else [x[0], own, other]
    if params["model"] == "ZERO_DRIFT_VOL":
        return [x[0], x[1], x[4], np.log1p(x[9]), np.log1p(x[10]), np.log1p(x[11])]
    if params["model"] == "ORDERED_BLOCK":
        return [x[0], x[1], *row["path"][:4]]
    return [x[0], x[1], x[4], x[5], x[7], np.log1p(x[9])]


def get_label(row, family, params, key, arm, cuts=None):
    if family == 423:
        return event(row, key, arm)[0]
    if family == 430:
        return row["shock"] * row["side"]
    if params["forecast"] == "SHOCK_MIXTURE":
        return abs(row["shock"])
    return int(np.searchsorted(cuts, row["variance"]))


def payload(panel, u, f, cid, params, contract=None):
    index = R.read(PANEL_PATH)
    rows_by_date = []
    key = cid if f == 423 else params["pair"] if f == 428 else "H20" if f == 430 else f"H{params['horizon_minutes']}"
    for date, tape in panel:
        which = "pairs" if f == 428 else "actions"
        rows = []
        for val in tape[which]:
            if f == 423 and val["contract"] != (contract or "ITM1"):
                continue
            if f == 428 and (val["contract"] != params["pair"] or val["variance"] is None or val["shock"] is None):
                continue
            if f == 430 and (val["contract"] != "ITM1" or val["shock"] is None):
                continue
            if f == 431 and not val["source"]:
                continue
            if key not in val["outcomes"]:
                continue
            rows.append(val)
        rows_by_date.append((date, rows))
    return key, rows_by_date


def load(u):
    if u not in LABEL_CACHE:
        index = R.read(PANEL_PATH)
        files = []
        for key, row in sorted(index.items()):
            underlying, date = key.split("|")
            if u != underlying:
                continue
            path = Panel.LABELS / row["name"]
            if R.sha(path) != row["sha256"]:
                raise ValueError(f"Action label changed: {path}")
            files.append((date, R.read(path)))
        LABEL_CACHE[u] = files
    return LABEL_CACHE[u]


def condition(row):
    return row["contract"], (row["minute"] - 780) // 30


def base_predictions(fit, test, key):
    grouped = defaultdict(list)
    by_contract = defaultdict(list)
    for _, row in fit:
        outcome = [event(row, key, a)[1] for a in range(2)]
        grouped[condition(row)].append(outcome)
        by_contract[row["contract"]].append(outcome)
    means = {k: np.mean(v, axis=0) for k, v in grouped.items() if len(v) >= 20}
    fallback = {k: np.mean(v, axis=0) for k, v in by_contract.items()}
    return np.asarray([means.get(condition(row), fallback.get(row["contract"], [0., 0.])) for _, row in test])


@dataclass
class Fitted:
    estimator: object
    scaler: object
    payoffs: np.ndarray
    temperatures: tuple
    constants: np.ndarray
    cuts: object


def soft(prob, power):
    z = np.maximum(1e-8, prob) ** power
    return z / z.sum(axis=1, keepdims=True)


def train_multinomial(f, params, train, calib, key, arm, control=None):
    cuts = None
    if f == 428 and params["forecast"] == "PHYSICAL_VARIANCE":
        cuts = np.quantile([z["variance"] for _, z in train], (.50, .80))
    labels = [get_label(z, f, params, key, arm, cuts) for _, z in train]
    support = defaultdict(set)
    for (date, _), y in zip(train, labels):
        support[y].add(date)
    if len(support) < 2 or min(map(len, support.values())) < 5:
        return None
    y = np.asarray(labels)
    X = np.asarray([prediction_x(z, f, params, control) for _, z in train])
    scaler = StandardScaler().fit(X)
    model = LogisticRegression(C=.1, max_iter=140, solver="lbfgs").fit(scaler.transform(X), y)
    classes = model.classes_
    net = np.array([event(z, key, arm)[1] for _, z in train])
    unconditional = float(net.mean())
    means = np.array([(net[y == k].sum() + 15 * unconditional) / ((y == k).sum() + 15) for k in classes])
    stats = np.array([np.mean(y == k) for k in classes])
    Xcal = np.array([prediction_x(z, f, params, control) for _, z in calib])
    p = model.predict_proba(scaler.transform(Xcal))
    yi = {v: i for i, v in enumerate(classes)}
    observed = np.array([yi.get(get_label(z, f, params, key, arm, cuts), -1) for _, z in calib])
    valid = observed >= 0
    temperature = min((.8, 1., 1.25), key=lambda n: -np.log(soft(p[valid], n)[np.arange(valid.sum()), observed[valid]]).sum())
    return Fitted(model, scaler, means, (temperature,), stats, cuts)


def predict(f, params, model, rows, key, arm, control=None):
    X = np.array([prediction_x(z, f, params, control) for _, z in rows])
    p = soft(model.estimator.predict_proba(model.scaler.transform(X)), model.temperatures[0])
    yi = {v: i for i, v in enumerate(model.estimator.classes_)}
    values = np.array([yi.get(get_label(z, f, params, key, arm, model.cuts), -1) for _, z in rows])
    hit = values >= 0
    logloss = -np.log(p[hit][np.arange(hit.sum()), values[hit]]).sum()
    const = -np.log(np.maximum(model.constants[values[hit]], 1e-8)).sum()
    return p @ model.payoffs, (int(hit.sum()), float(logloss), float(const))


def model_path(params, train, rows, key, scrambled=False):
    """Map distributions of earlier joint observed action payoffs into present states."""
    columns = [prediction_x(z, 431, params) for _, z in train]
    wanted = [prediction_x(z, 431, params) for _, z in rows]
    model = params["model"]
    if scrambled and model == "ORDERED_BLOCK":
        columns = [z[:2] + sorted(z[2:]) for z in columns]
        wanted = [z[:2] + sorted(z[2:]) for z in wanted]
    basis = StandardScaler().fit(columns)
    train_x = basis.transform(columns)
    test_x = basis.transform(wanted)
    net = np.asarray([[event(z, key, a)[1] for a in range(2)] for _, z in train])
    if model == "TWO_STATE_JUMP":
        mixture = GaussianMixture(n_components=2, covariance_type="diag", reg_covar=.1,
                                  random_state=39, max_iter=80).fit(train_x)
        posterior = mixture.predict_proba(train_x)
        mean = (posterior.T @ net) / posterior.sum(axis=0)[:, None]
        return mixture.predict_proba(test_x) @ mean
    groups = np.array([z["contract"] for _, z in train])
    result = np.empty((len(rows), 2))
    for i, (_, row) in enumerate(rows):
        pick = np.flatnonzero(groups == row["contract"])
        dist = np.sum((train_x[pick] - test_x[i]) ** 2, axis=1)
        keep = min(36, len(pick))
        close = np.argpartition(dist, keep - 1)[:keep] if keep else np.array([], dtype=int)
        result[i] = net[pick[close]].mean(axis=0) if keep else [0., 0.]
    return result


def choose(rows, predictions):
    keep = {}
    for (date, row), p in zip(rows, predictions):
        key = date, row["minute"]
        if min(p) <= 0:
            continue
        if key not in keep or min(p) > min(keep[key][2]):
            keep[key] = (date, row, [float(v) for v in p])
    return list(keep.values())


def selector_metrics(chosen, key):
    day = defaultdict(lambda: [0, 0])
    covered = [0, 0]
    funded = [0, 0]
    net = [0, 0]
    missing = [0, 0]
    for date, row, _ in chosen:
        for a in range(2):
            name, money, got = event(row, key, a)
            net[a] += money
            day[date][a] += money
            funded[a] += got
            missing[a] += name == "UNRESOLVED"
            covered[a] += name != "UNRESOLVED"
    wins = [sum(v[a] > 0 for v in day.values()) for a in range(2)]
    losses = [sum(v[a] < 0 for v in day.values()) for a in range(2)]
    return dict(selected=len(chosen), dates=len(day), net=net, attempted=funded, known=covered,
                unresolved=missing, positive_dates=wins, negative_dates=losses,
                mean=[float(n / len(chosen)) if chosen else None for n in net])


def qualified(candidate, baseline):
    if candidate["dates"] < 5 or min(candidate["attempted"]) < 10 or max(candidate["unresolved"]) > 0:
        return False
    return all(a is not None and a > max(0, b or 0) for a, b in zip(candidate["mean"], baseline["mean"]))


def flatten(block):
    return [(date, row) for date, rows in block for row in rows]


def evaluate(u, f, cid, params, contract=None, control=None):
    key, panel = payload(load(u), u, f, cid, params, contract)
    supported = eligible = 0
    meters, gate, base, scramble, models = [], [], [], [], []
    likelihood = np.zeros((2, 3))
    for start in range(MIN_FIT_DATES + CALIBRATION_DATES, len(panel), FOLD):
        prev = [(d, rows) for d, rows in panel[max(0, start - 60):start] if rows]
        test = flatten(panel[start:start + FOLD])
        if len(prev) < MIN_FIT_DATES + CALIBRATION_DATES or not test:
            continue
        train = flatten(prev[:-CALIBRATION_DATES])
        calib = flatten(prev[-CALIBRATION_DATES:])
        if len(train) < 300 or not calib:
            continue
        assert train[-1][0] < calib[0][0] <= calib[-1][0] < test[0][0]
        if f == 431:
            forecast = model_path(params, train, test, key)
            forecast_cal = model_path(params, train, calib, key)
            if params["model"] == "ORDERED_BLOCK":
                scramble.extend(choose(test, model_path(params, train, test, key, scrambled=True)))
        else:
            fit = [train_multinomial(f, params, train, calib, key, a, control) for a in range(2)]
            if any(m is None for m in fit):
                continue
            forecasts = []
            cal_forecasts = []
            for a, m in enumerate(fit):
                pred, skill = predict(f, params, m, test, key, a, control)
                likelihood[a] += skill
                forecasts.append(pred)
                cal_forecasts.append(predict(f, params, m, calib, key, a, control)[0])
            forecast = np.column_stack(forecasts)
            forecast_cal = np.column_stack(cal_forecasts)
        supported += len(set(d for d, _ in test))
        eligible += len(test)
        cal_select = choose(calib, forecast_cal)
        cal_base = choose(calib, base_predictions(train, calib, key))
        cal_metrics, base_metrics = selector_metrics(cal_select, key), selector_metrics(cal_base, key)
        admitted = qualified(cal_metrics, base_metrics)
        raw = choose(test, forecast)
        meters.extend(raw)
        base.extend(choose(test, base_predictions(train, test, key)))
        if admitted:
            gate.extend(raw)
        models.append(dict(fit=[d for d, _ in prev[:-CALIBRATION_DATES]],
                           calibration=[d for d, _ in prev[-CALIBRATION_DATES:]],
                           evaluation=sorted(set(d for d, _ in test)), actions_fit=len(train), admitted=admitted,
                           calibration_payoff=cal_metrics, calibration_baseline=base_metrics))
    diagnostic = selector_metrics(meters, key)
    baseline = selector_metrics(base, key)
    admission = selector_metrics(gate, key)
    if supported == 0:
        status = "BLOCKED_SUPPORT"
    elif qualified(admission, baseline):
        status = "ECONOMIC_GATE_PASS_REQUIRES_WALLET"
    else:
        status = "DIAGNOSTIC_FAIL"
    return dict(status=status, cohort=u, family=f, params=params, contract=contract, reference=control,
                label=key, supported_dates=supported, evaluated_actions=eligible, likelihood=likelihood.tolist(),
                selected=diagnostic, baseline=baseline, calibrated=admission,
                order_scrambled=selector_metrics(scramble, key) if scramble else None,
                earlier_date_fits=models,
                gated_actions=[dict(date=d, i=r["i"], j=r["j"], side=r["side"], predicted=v,
                                    contract=r["contract"], outcomes=r["outcomes"][key],
                                    action=r.get("action"), legs=r.get("legs")) for d, r, v in gate])


def job(args):
    u, f, cid, params, contract, control = args
    key = f"{u}|{cid}" + (f"|{contract}" if contract else "") + (f"|{control}" if control else "")
    dest = CACHE / (Run.digest(key)[:24] + ".json.gz")
    if dest.exists():
        result = R.read(dest)
    else:
        result = evaluate(u, f, cid, params, contract, control)
        R.atomic(dest, result)
    summary = {k: v for k, v in result.items() if k not in ("earlier_date_fits", "gated_actions")}
    print(key, result["status"], flush=True)
    return key, dict(summary, sha256=R.sha(dest), file=dest.name)


def run(workers):
    freeze = Run.guard(HERE / "forecast-freeze.json")
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    CACHE.mkdir(parents=True, exist_ok=True)
    cases = list(Panel.model_grid())
    jobs = []
    for f, cid, params in cases:
        for u in freeze["evidence"]:
            jobs.append((u, f, cid, params, None, None))
            if f == 423:
                jobs.append((u, f, cid, params, "ORIGINAL_OTM", None))
            if f == 430:
                jobs.extend((u, f, cid, params, None, base) for base in ("TIME", "MOMENTUM"))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = dict(pool.map(job, jobs))
    R.atomic(OUTPUT, results)


if __name__ == "__main__":
    run(int(sys.argv[1]))
