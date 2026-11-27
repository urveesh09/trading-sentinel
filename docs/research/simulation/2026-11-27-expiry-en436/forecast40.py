"""Point-in-time action panel and chronological rupee-value comparisons."""
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from statistics import mean
import argparse

import numpy as np
from sklearn.linear_model import LogisticRegression

import core40 as C
import entry40 as Entry
import wallet40 as W
from core40 import A, HERE, L, R
from run39 import digest

FREEZE = HERE / "forecast-freeze-v2.json"
SUPPORT = HERE / "forecast-support-v2.json"
INDEX = HERE / "forecast-index.json"
LOCAL = HERE / "_local"
DENSE = 780
LAST = 885
ARMS = ("ordinary", "adverse")
FEATURES = {
    "TIME_COST": ("time_to_flat", "signed_moneyness", "all_in_reserve", "cost_fraction"),
    "INDEX_PATH": ("signed_index_3", "signed_index_15", "signed_futures_5", "variation"),
    "INDEX_OPTION_RESPONSE": ("sensitivity", "time_value_fraction", "option_residual_5"),
}
CLASSES = ("TARGET", "LOSS", "TIME", "NONFILL")


@dataclass(frozen=True)
class Row:
    action: C.Action
    full_x: tuple
    grid: bool
    event: bool
    active: bool
    b: bool
    trigger_side: int

    @property
    def date(self):
        return self.action.date

    @property
    def index(self):
        return self.action.index


def feature(t, action):
    i, j, side = action.bar, action.j, action.side
    memo = C.cache(t, "features")
    key = (i, j)
    if key in memo:
        return memo[key]
    x = x_values(t, action, i, j, side)
    memo[key] = x
    return x


def x_values(t, action, i, j, side):
    spot, f = t.close, t.f[:, 3]
    sigma = A.noise20(t, i)
    beta = action.beta
    if sigma is None or i < 20 or not np.isfinite([spot[i-15], spot[i-3], spot[i], f[i-5], f[i]]).all():
        return ()
    sp = R.L4.spec_of(t)
    strike, price = t.strikes[j], t.q[i, j, 3]
    moneyness = side * (spot[i] - strike) / sp.step
    x = ((C.FLAT-int(t.minute[i]))/134, moneyness, action.reserve/C.CAP, action.cost/action.reserve,
         side*(spot[i]-spot[i-3])/sigma, side*(spot[i]-spot[i-15])/sigma,
         side*(f[i]-f[i-5])/sigma, sigma/sp.step)
    lag = t.q[i-5, j, 3]
    if beta is None or not np.isfinite([lag, spot[i-5]]).all():
        return x
    time_value = (price - max(0, side*(spot[i]-strike))) / price
    resid = (price - lag - beta*side*(spot[i]-spot[i-5])) / sp.step
    return (*x, beta, time_value, resid)


def panel():
    output = {}
    for u, book in C.books().items():
        for t in book:
            grid = set(int(i) for i in np.flatnonzero((t.minute >= DENSE) & (t.minute <= LAST) &
                                                       ((t.minute - DENSE) % 3 == 0)))
            events = {e.bar: e.side for e in C.event_set(t)}
            active = {e.bar: e.side for e in C.source_events(t, "ACTIVE")}
            b = {e.bar: e.side for e in C.source_events(t, "B_EVENTS")}
            rows = []
            for i in sorted(grid | events.keys() | active.keys() | b.keys()):
                for side in (1, -1):
                    for contract in C.CONTRACTS:
                        source = "B_EVENTS" if b.get(i) == side else "ACTIVE"
                        _, a = C.bind(t, C.Event(i, side, i), contract=contract, source=source)
                        if a is None:
                            continue
                        x = feature(t, a)
                        if x:
                            rows.append(Row(a, x, i in grid, i in events, active.get(i) == side,
                                            b.get(i) == side, events.get(i, 0)))
            output[(u, t.day)] = rows
    return output


def roster():
    for fam in ("EN439", "EN444"):
        for cell in C.FAMILIES[fam]:
            p = cell["parameters"]
            yield dict(id=cell["id"], model=p.get("model", "DIRECT_NET_RIDGE"),
                       features=p.get("features", "INDEX_OPTION_RESPONSE"),
                       history=p.get("history", "LAST_60"), sharing=p.get("sharing", "SEPARATE_INDEX"),
                       normalized=fam == "EN444", contract="ITM1", domain="EVENT")
    for kind in ("CONSTANT", "OLD_CLASS_MEAN", "SHUFFLED_DATE_SIDE", "DENSE_CAL_ONLY", "EN423_TARGET_CONTROL"):
        yield dict(id="CTL439_" + kind, model=kind, features="INDEX_OPTION_RESPONSE",
                   history="LAST_60", sharing="SEPARATE_INDEX", normalized=False, contract="ITM1", domain="EVENT")
    yield dict(id="CTL444_SOURCE_TRAIN", model="DIRECT_NET_RIDGE", features="INDEX_OPTION_RESPONSE",
               history="EXPANDING", sharing="SEPARATE_INDEX", normalized=True, contract="ITM1",
               domain="EVENT", source_train=True)


def columns(case):
    return {"TIME_COST": 4, "INDEX_PATH": 8, "INDEX_OPTION_RESPONSE": 11}[case["features"]]


def subset(rows, case, role):
    return [r for r in rows if (case["contract"] == "ALL" or r.action.contract == case["contract"])
            and len(r.full_x) >= columns(case)
            and ((r.event if case.get("source_train") else r.grid) if role == "FIT" else
                 (r.grid if case["model"] == "DENSE_CAL_ONLY" else
                  r.event if case["domain"] == "EVENT" else r.active or r.b))]


def folds(data, u, case):
    own = sorted(date for un, date in data if un == u)
    hist = case["history"]
    cap = {"LAST_60": 60, "LAST_120_ELIGIBLE_DATES": 120, "EXPANDING": 10000}[hist]
    fit_by_date = {(un, date): subset(rows, case, "FIT") for (un, date), rows in data.items()}
    apply_by_date = {date: subset(data[u, date], case, "APPLY") for date in own}
    for start in range(40, len(own), 5):
        test_dates = own[start:start+5]
        preceding = [d for d in own[:start] if fit_by_date[u, d]]
        history = preceding[-cap:]
        split = len(history)-10
        fit_dates, cal_dates = history[:max(0, split)], history[max(0, split):]
        own_train = [r for d in fit_dates for r in fit_by_date[u, d]]
        train = list(own_train)
        if case["sharing"] == "SHARED_WITH_INDEX_INTERACTIONS" and fit_dates and cal_dates:
            other = "SENSEX" if u == "NIFTY" else "NIFTY"
            train.extend(r for (un, d), rows in fit_by_date.items()
                         if un == other and d < cal_dates[0] and (hist == "EXPANDING" or d >= fit_dates[0])
                         for r in rows)
        ca, te = ([r for d in dates for r in apply_by_date[d]] for dates in (cal_dates, test_dates))
        ca_one = sorted({r.date for r in ca})
        state = dict(fit_dates=fit_dates, calibration_dates=cal_dates, test_dates=test_dates,
                     fit_actions=len(own_train), source_cal_dates=ca_one, source_cal_actions=len(ca),
                     source_test_dates=sorted({r.date for r in te}), source_test_actions=len(te))
        state["supported"] = len(fit_dates) >= 30 and len(own_train) >= 300 and len(ca_one) >= 10
        yield state, train, ca, te


def train_weights(rows):
    totals = Counter(r.date for r in rows)
    return np.array([1/totals[r.date] for r in rows], float)


def design(rows, case, transform=None):
    x = np.array([r.full_x[:columns(case)] for r in rows], float)
    if not len(x):
        return np.empty((0, columns(case)), dtype=float)
    if case["sharing"] == "SHARED_WITH_INDEX_INTERACTIONS":
        sensex = np.array([r.index == "SENSEX" for r in rows], float)
        x = np.column_stack((x, sensex, *(sensex*x[:, c] for c in (3, 4, 5) if c < x.shape[1])))
    if transform is not None:
        return (x-transform[0])/transform[1]
    return x


def standard(x, w):
    center = np.average(x, axis=0, weights=w)
    scale = np.sqrt(np.average((x-center)**2, axis=0, weights=w))
    scale[scale < 1e-10] = 1
    return center, scale


def ridge(z, y, w, penalty=.1):
    if not len(y):
        raise ValueError("Empty ridge fit")
    zx = np.column_stack((np.ones(len(z)), z))
    reg = np.eye(zx.shape[1])*penalty
    reg[0, 0] = 0
    return np.linalg.solve(zx.T @ (w[:, None]*zx) + reg, zx.T @ (w*y))


def apply_ridge(z, coeffs):
    return coeffs[0] + z @ coeffs[1:]


def outcome(tapes, r, arm, reference=False):
    a = r.action if not reference else replace(r.action, policy="NET_PREMIUM")
    return W.label(tapes[r.index, r.date], a, arm)


def train_model(train, case, tapes, arm):
    w = train_weights(train)
    x = design(train, case)
    scale = standard(x, w)
    z = (x-scale[0])/scale[1]
    outcomes = [outcome(tapes, row, arm, case["model"] == "EN423_TARGET_CONTROL") for row in train]
    y = np.array([v.net for v in outcomes], float)
    if case["normalized"]:
        y /= np.array([r.action.reserve for r in train])
    klass = np.array([v.reason if v.reason != "UNRESOLVED" else "LOSS" for v in outcomes])
    class_count = {k: len({r.date for r, flag in zip(train, klass == k) if flag}) for k in CLASSES}
    if any(class_count[k] < 5 for k in ("TARGET", "LOSS", "TIME")):
        return None, class_count
    mode = case["model"]
    if mode in ("CONDITIONAL_CLASS_VALUE", "OLD_CLASS_MEAN"):
        m = LogisticRegression(C=.1, solver="lbfgs", max_iter=300).fit(z, klass, sample_weight=w)
        prior = float(np.average(y, weights=w))
        heads = []
        # Fifteen mean fit-action weights, expressed in the date-normalized units.
        shrink = 15 * w.mean()
        for k in m.classes_:
            mask = klass == k
            mass = w[mask].sum()
            unconditional = (w[mask] @ y[mask] + prior*shrink)/(mass+shrink)
            if mode == "OLD_CLASS_MEAN" or class_count[k] < 5 or k == "NONFILL":
                heads.append((unconditional if k != "NONFILL" else 0., None, 0.))
            else:
                heads.append((unconditional, ridge(z[mask], y[mask], w[mask]), mass/(mass+shrink)))
        params = [m.coef_.tolist(), m.intercept_.tolist(), [str(k) for k in m.classes_],
                  [(a, c.tolist() if c is not None else None, q) for a, c, q in heads]]
        def predict(zp):
            values = np.column_stack([base + q*(apply_ridge(zp, cf)-base) if cf is not None else
                                      np.full(len(zp), base) for base, cf, q in heads])
            return np.sum(m.predict_proba(zp)*values, axis=1)
    elif mode == "TIME_CONTRACT_MEAN":
        def category(r):
            return r.index, r.action.contract, r.action.decision_minute // 30
        groups = defaultdict(list)
        for i, r in enumerate(train):
            groups[category(r)].append(i)
        fallback = float(np.average(y, weights=w))
        means = {}
        for key, ix in groups.items():
            weight = w[ix]
            mass = 15*w.mean()
            means[key] = float((weight @ y[ix] + mass*fallback)/(weight.sum()+mass))
        params = [sorted((k, v) for k, v in means.items()), fallback]
        def predict(zp):
            raise AssertionError("This control is evaluated on explicit time-contract groups")
    else:
        reg_x = z if mode != "CONSTANT" else np.empty((len(z), 0))
        coeffs = ridge(reg_x, y, w)
        params = coeffs.tolist()
        def predict(zp):
            return apply_ridge(zp, coeffs) if mode != "CONSTANT" else np.full(len(zp), coeffs[0])
    def run(rows):
        if mode == "TIME_CONTRACT_MEAN":
            guess = np.array([means.get(category(r), fallback) for r in rows])
        else:
            guess = predict(design(rows, case, scale)) if rows else np.empty(0)
        if case["normalized"]:
            guess *= np.array([r.action.reserve for r in rows])
        return guess
    return (run, digest([params, scale[0].tolist(), scale[1].tolist()])), class_count


def best_actions(rows, values, control, threshold=True):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.index, r.date, r.action.bar].append(i)
    selected, direction = [], []
    for group in groups.values():
        if {rows[i].action.side for i in group} != {-1, 1}:
            continue
        i = max(group, key=lambda i: (min(values[i]), rows[i].action.side))
        j = min(group, key=lambda j: rows[j].action.side) if rows[i].action.side == 1 else max(
            group, key=lambda j: rows[j].action.side)
        direction.append((i, j))
        if not threshold or (np.all(values[i] > 0) and np.all(values[i] > control[i])):
            selected.append(i)
    return selected, direction


def group_actions(rows, picked, vintage):
    by = defaultdict(list)
    for i in picked:
        r = rows[i]
        by[r.date].append(replace(r.action, vintage=vintage))
    return by


def realized_diagnostic(rows, selected, arm, tapes):
    dates = sorted({rows[i].date for i in selected})
    cases = [(rows[i], outcome(tapes, rows[i], arm)) for i in selected]
    funded = [(r, result) for r, result in cases if result.filled is not None]
    net = sum(z.net for _, z in cases)
    return dict(attempts=len(cases), dates=len(dates), funded=len(funded),
                funded_dates=len({r.date for r, _ in funded}), net=net, mean=net/len(cases) if cases else None,
                exit=dict(Counter(z.reason for _, z in cases)))


def calibrate(rows, guesses, tapes):
    if not rows:
        return np.zeros(2)
    w = train_weights(rows)
    realized = np.array([[outcome(tapes, r, arm).net for arm in ARMS] for r in rows])
    return np.average(realized-guesses, axis=0, weights=w)


def fitting(data, tapes, case, u):
    picked_dates = defaultdict(list)
    report, forecast_rows = [], []
    base_case = dict(case, features="TIME_COST", model="TIME_CONTRACT_MEAN")
    for state, fit, cal, test in folds(data, u, case):
        note = dict(state)
        report.append(note)
        if not state["supported"]:
            note["gate"] = "UNREACHABLE_PRIOR_SUPPORT"
            continue
        fitted, baseline, model_hash, class_support = [], [], [], []
        for arm in ARMS:
            model, counts = train_model(fit, case, tapes, arm)
            baseline_model, _ = train_model(fit, base_case, tapes, arm)
            class_support.append(counts)
            if model is None or baseline_model is None:
                break
            fitted.append(model[0])
            baseline.append(baseline_model[0])
            model_hash.append(model[1])
        note["fit_class_date_support"] = class_support
        if len(fitted) != 2:
            note["gate"] = "CLASS_SUPPORT"
            continue
        note["fit_hashes"] = model_hash
        def guesses(models, sample):
            return np.column_stack([f(sample) for f in models])
        cal_x, cal_b = guesses(fitted, cal), guesses(baseline, cal)
        off, base_off = calibrate(cal, cal_x, tapes), calibrate(cal, cal_b, tapes)
        cal_x, cal_b = cal_x+off, cal_b+base_off
        if case["model"] == "SHUFFLED_DATE_SIDE":
            cal_x = shuffled(cal, cal_x)
        candidate, _ = best_actions(cal, cal_x, cal_b)
        comparison, _ = best_actions(cal, cal_b, cal_b)
        by = group_actions(cal, candidate, "CAL")
        by_base = group_actions(cal, comparison, "CAL_BASE")
        period = [tapes[u, date] for date in state["calibration_dates"]]
        diag = [W.path(period, by, arm, A.MANDATES["PRIMARY"])["metrics"] for arm in ARMS]
        base_diag = [W.path(period, by_base, arm, A.MANDATES["PRIMARY"])["metrics"] for arm in ARMS]
        gate = all(v["funded_dates"] >= 5 and v["campaigns"] >= 10 and not v["unresolved"]
                   and v["net"] > 0 and v["net"] > b["net"] for v, b in zip(diag, base_diag))
        note.update(gate="PASS" if gate else "ECONOMIC_CALIBRATION", calibration=diag,
                    calibration_baseline=base_diag, calibration_offsets=off.tolist())
        if not test:
            continue
        val, ctrl = guesses(fitted, test)+off, guesses(baseline, test)+base_off
        if case["model"] == "SHUFFLED_DATE_SIDE":
            val = shuffled(test, val)
        selected, sides = best_actions(test, val, ctrl)
        vintage = "|".join([case["id"], u, state["test_dates"][0], digest(model_hash)[:8]])
        if gate:
            for day, actions in group_actions(test, selected, vintage).items():
                picked_dates[day].extend(actions)
        direction = []
        for i, j in sides:
            direction.append([[float(x) for x in val[i]-val[j]],
                              [outcome(tapes, test[i], arm).net-outcome(tapes, test[j], arm).net for arm in ARMS]])
        note["test_action_diagnostic"] = [realized_diagnostic(test, selected, arm, tapes) for arm in ARMS]
        note["direction_pairs"] = len(direction)
        note["direction_correct"] = [sum(d[1][i] > 0 for d in direction) for i in (0, 1)]
        note["direction_mean_predicted_minus_realized_difference"] = [
            mean(d[0][i]-d[1][i] for d in direction) if direction else None for i in (0, 1)]
        forecast_rows.extend((r.date, r.action.bar, r.action.side, r.action.contract,
                              val[i].tolist(), ctrl[i].tolist(), i in selected, gate) for i, r in enumerate(test))
    return report, picked_dates, forecast_rows


def shuffled(rows, values):
    lookup = {(r.date, r.action.bar, r.action.side, r.action.contract): values[i] for i, r in enumerate(rows)}
    mapping = {r.date: int(digest(r.date)[0], 16) % 2 for r in rows}
    return np.array([lookup.get((r.date, r.action.bar, -r.action.side if mapping[r.date] else r.action.side,
                                 r.action.contract), values[i]) for i, r in enumerate(rows)])


def prepare():
    assert not FREEZE.exists()
    Entry.guard(Entry.FREEZE)
    data = panel()
    cases = list(roster())
    counts = {f"{u}|{case['id']}": [st for st, _, _, _ in folds(data, u, case)] for u in C.books() for case in cases}
    keys = {f"{u}|{d}": dict(dense=sum(r.grid and r.action.contract == "ITM1" for r in rows),
                              event=sum(r.event and r.action.contract == "ITM1" for r in rows),
                              total=len(rows)) for (u, d), rows in data.items()}
    R.atomic(SUPPORT, dict(windows=counts, day_coverage=keys, no_money=True))
    names = ("forecast40.py", SUPPORT.name)
    R.atomic(FREEZE, dict(files={n: R.sha(HERE/n) for n in names}, parent=R.sha(Entry.FREEZE),
                         cases=cases, features=FEATURES, fold=5, ridge_penalty=.1, logit_C=.1,
                         calibration_gate="both positive and above matched sequential time-control; 5 funded dates, 10 funded campaigns, no unresolved",
                         intent="record supported chronological fits and gates before optional funded replay"))


def score():
    assert not INDEX.exists()
    freeze = Entry.guard(FREEZE)
    Entry.guard(Entry.FREEZE)
    assert R.sha(Entry.FREEZE) == freeze["parent"]
    assert freeze["cases"] == R.clean(list(roster()))
    data = panel()
    tapes = {(u, t.day): t for u, book in C.books().items() for t in book}
    results = {}
    for u, book in C.books().items():
        for case in roster():
            key = f"{u}|{case['id']}"
            windows, by, predictions = fitting(data, tapes, case, u)
            metrics = {}
            wallets = {}
            if by:
                for mandate, floor in A.MANDATES.items():
                    for arm in ARMS:
                        tag = mandate+"|"+arm
                        wallets[tag] = W.path(book, by, arm, floor)
                        metrics[tag] = wallets[tag]["metrics"]
            file = LOCAL / ("forecast-" + digest(key)[:24] + ".json.gz")
            R.atomic(file, dict(windows=windows, predictions=predictions, wallets=wallets))
            results[key] = dict(file=file.name, sha256=R.sha(file),
                                folds=len(windows), gate_counts=dict(Counter(w["gate"] for w in windows)),
                                selected_dates=len(by), selected_attempts=sum(map(len, by.values())),
                                ledger_metrics=metrics,
                                test_candidate_outcome=[sum(w.get("test_action_diagnostic", [{}, {}])[i].get("net", 0)
                                                            for w in windows) for i in (0, 1)])
            print(key, results[key]["gate_counts"], flush=True)
    R.atomic(INDEX, results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "score"))
    if parser.parse_args().phase == "prepare":
        prepare()
    else:
        score()
