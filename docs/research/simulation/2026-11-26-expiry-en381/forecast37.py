"""Earlier-date cross-fitting for the registered action-policy payoff models."""
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
import math
import sys

import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, Ridge

import label37 as Label
import replay37 as L
import run37 as Run
from replay37 import HERE, R

SEED = 381410
SHRINK = 5


@dataclass(frozen=True)
class Case:
    id: str
    family: int
    policy: str
    estimator: str
    x: dict


def cases():
    for f in L.proposal():
        n = int(f['id'][2:])
        if n not in (399, 401, 402, 403):
            continue
        for cell in f['cells']:
            cid, x = cell['id'], cell['parameters']
            if n == 399:
                yield Case(cid, n, f"H{x['horizon_minutes']}", 'VARIANCE', x)
            elif n == 401:
                yield Case(cid, n, 'H20', 'BOOST', x)
            elif n == 402:
                yield Case(cid, n, 'H20', 'ANALOGUE', x)
                yield Case(cid + ':ENDPOINT', n, 'H20', 'ENDPOINT', x)
            else:
                policy = f"B{x['horizon_minutes']}_{float(x['profit_R'])}"
                yield Case(cid, n, policy, 'HAZARD', x)
                yield Case(cid + ':ENDPOINT', n, policy, 'RIDGE', x)
                yield Case(cid + ':BASE', n, policy, 'BASE', x)
    yield Case('CTL401:RIDGE', 401, 'H20', 'RIDGE', {})
    yield Case('CTL401:OLD8', 401, 'H20', 'OLD_RIDGE', {})
    yield Case('CTL401:BASE', 401, 'H20', 'BASE', {})


def used(case, row):
    if case.family == 399:
        return row['source381'] and row['features'] is not None and row['variances'][case.x['variance_model']] is not None
    if not row['grid']:
        return False
    if case.estimator in ('ANALOGUE', 'ENDPOINT'):
        return str(case.x['lookback_minutes']) in row['paths']
    if case.estimator == 'OLD_RIDGE':
        return row['old'] is not None and row['features'] is not None
    return row['features'] is not None


def features(case, row):
    if case.estimator == 'OLD_RIDGE':
        return row['old']
    if case.estimator in ('ANALOGUE', 'ENDPOINT'):
        v = row['paths'][str(case.x['lookback_minutes'])]
        return v if case.estimator == 'ANALOGUE' else v[-1:]
    if case.family == 399:
        v = row['features']
        return [math.log1p(row['variances'][case.x['variance_model']]), v[0], v[1], *v[11:15]]
    return row['features']


def support(rows, cc, arm):
    labels = [r['outcomes'][cc.policy][arm] for r in rows]
    dates = {r['day'] for r in rows}
    up = {r['day'] for r, label in zip(rows, labels) if label['net'] > 0}
    down = {r['day'] for r, label in zip(rows, labels) if label['net'] < 0}
    return len(rows) >= 300 and len(dates) >= 30 and min(len(up), len(down)) >= 5


def target(case, arm, r):
    return r['outcomes'][case.policy][arm]['net']


def date_weights(rows):
    counts = Counter(r['day'] for r in rows)
    a = np.array([1 / counts[r['day']] for r in rows])
    return a / a.mean()


def hazard(case, rows, arm, x, y, weights):
    """Cause-specific event or survival likelihood, sequential five-minute risk sets."""
    maxbin = math.ceil((case.x['horizon_minutes'] + 2) / 5)
    cov, cls, w, payoffs = [], [], [], defaultdict(list)
    for vec, r, payoff, weight in zip(x, rows, y, weights):
        z = r['outcomes'][case.policy][arm]
        event = z['label']
        elapsed = z['elapsed']
        timebin = 0 if event == 'NOT_FILLED' else min(maxbin, math.ceil((elapsed or maxbin * 5) / 5))
        for k in range(timebin + 1):
            cov.append([*vec, k / maxbin])
            cls.append(event if k == timebin else 'AT_RISK')
            w.append(weight)
        payoffs[event, timebin].append(payoff)
    m = LogisticRegression(C=1., max_iter=250, random_state=SEED)
    if len(set(cls)) < 2:
        return None
    m.fit(cov, cls, sample_weight=w)
    pooled = defaultdict(list)
    for (event, _), values in payoffs.items():
        pooled[event].extend(values)

    def predict(a):
        net, residual = np.zeros(len(a)), np.ones(len(a))
        for k in range(maxbin + 1):
            mass = m.predict_proba(np.column_stack((a, np.full(len(a), k / maxbin))))
            eligible = np.array([(name in ('NOT_FILLED', 'AT_RISK') if k == 0 else name != 'NOT_FILLED') for name in m.classes_])
            if k == maxbin:
                eligible &= m.classes_ != 'AT_RISK'
            mass[:, ~eligible] = 0
            denom = mass.sum(axis=1, keepdims=True)
            mass = np.divide(mass, denom, out=np.zeros_like(mass), where=denom > 0)
            survival = np.zeros(len(a))
            for j, name in enumerate(m.classes_):
                if name == 'AT_RISK':
                    survival = mass[:, j]
                else:
                    vals = payoffs.get((name, k), pooled[name])
                    net += residual * mass[:, j] * np.mean(vals)
            residual *= survival
        return net
    return predict


def fitted(case, rows, arm, *, diagnostic=False):
    x = np.asarray([features(case, r) for r in rows])
    y = np.asarray([target(case, arm, r) for r in rows])
    w = date_weights(rows)
    mean = float(np.average(y, weights=w))
    if case.estimator == 'BASE':
        return lambda test: np.full(len(test), mean), 'BASE'
    if case.estimator in ('ANALOGUE', 'ENDPOINT'):
        by_day = [np.flatnonzero([r['day'] == d for r in rows]) for d in sorted({r['day'] for r in rows})]
        minute = np.asarray([r['minute'] for r in rows])

        def analogues(test):
            out = []
            for r in test:
                distance = np.sum((x - features(case, r)) ** 2, axis=1)
                distance[np.abs(minute - r['minute']) > 30] = np.inf
                nearest = [a[np.argmin(distance[a])] for a in by_day]
                nearest = sorted((k for k in nearest if np.isfinite(distance[k])), key=lambda k: (distance[k], k))
                n = case.x['distinct_date_neighbors']
                if len(nearest) < n:
                    out.append(np.nan)
                else:
                    out.append((float(y[nearest[:n]].sum()) + SHRINK * mean) / (n + SHRINK))
            return np.asarray(out)
        return analogues, 'READY'

    med = np.median(x, axis=0)
    mad = np.maximum(np.median(abs(x - med), axis=0), 1e-6)
    norm = lambda a: np.clip((a - med) / mad, -5, 5)
    a = norm(x)
    status = 'READY'
    if case.estimator == 'BOOST':
        m = GradientBoostingRegressor(loss={'HUBER': 'huber', 'SQUARED': 'squared_error'}[case.x['payoff_loss']],
                                      n_estimators=50, learning_rate=.03, max_depth=case.x['max_depth'],
                                      min_samples_leaf=100, random_state=SEED)
        m.fit(a, y, sample_weight=w)
        days = np.asarray([r['day'] for r in rows])
        for nodes in m.apply(a).reshape(len(a), -1).T:
            if any(len(set(days[nodes == node])) < 10 for node in np.unique(nodes)):
                return lambda test: np.full(len(test), mean), 'POOLED_THIN_LEAF'
        predictor = m.predict
    elif case.estimator == 'HAZARD':
        predictor = hazard(case, rows, arm, a, y, w)
        if predictor is None:
            return lambda test: np.full(len(test), mean), 'POOLED_NO_HAZARD_CLASSES'
    else:
        m = Ridge(alpha=1.)
        m.fit(a, y, sample_weight=w)
        predictor = m.predict

    def apply(test):
        return predictor(norm(np.asarray([features(case, r) for r in test])))
    return apply, status


def one_day(cc, earlier, test, arm):
    dates = list(earlier)[-60:]
    if len(dates) < 40:
        return None
    fit, cal = dates[:-10], dates[-10:]
    training = [r for d in fit for r in earlier[d] if used(cc, r)]
    calib = [r for d in cal for r in earlier[d] if used(cc, r)]
    current = [r for r in test if used(cc, r)]
    if not current or len({r['day'] for r in calib}) < 10 or not support(training, cc, arm):
        return None
    out, status = fitted(cc, training, arm)
    prediction = out(current)
    cal_prediction = out(calib)
    errors = np.array([target(cc, arm, r) for r in calib]) - cal_prediction
    finite = np.isfinite(errors)
    if len({r['day'] for r, ok in zip(calib, finite) if ok}) < 10:
        return None
    cushion = max(0., float(np.quantile(-errors[finite], .75)))
    rows = []
    for r, value in zip(current, prediction):
        if np.isfinite(value):
            rows.append(dict(i=r['i'], side=r['side'], j=r['j'], expected=float(value),
                             conservative=float(value - cushion), net=target(cc, arm, r)))
    return dict(fit=fit, calibration=cal, status=status, rows=rows, cushion=cushion)


def score_case(case, day_rows):
    previous = {}
    out = {arm: {} for arm in Label.FILL_ARMS}
    for day, rows in day_rows.items():
        for arm in Label.FILL_ARMS:
            got = one_day(case, previous, rows, arm)
            if got is not None:
                out[arm][day] = got
        previous[day] = rows
    stats = {}
    for arm, results in out.items():
        all_rows = [r for d in results.values() for r in d['rows']]
        ranked = [r for d in results.values() for r in sorted(d['rows'], key=lambda r: (-r['expected'], r['i'], r['side'], r['j']))[:math.ceil(.2 * len(d['rows']))]]
        stats[arm] = dict(fit_days=len(results), actions=len(all_rows), top_actions=len(ranked),
                          top_net=round(sum(r['net'] for r in ranked), 2) if ranked else None,
                          conditional_rmse=float(np.sqrt(np.mean([(r['net'] - r['expected']) ** 2 for r in all_rows]))) if all_rows else None,
                          fit_status=dict(Counter(d['status'] for d in results.values())))
    a, b = out['ordinary'], out['adverse']
    selected, traded = Counter(), []
    for day in a.keys() & b.keys():
        adverse = {(r['i'], r['side'], r['j']): r for r in b[day]['rows']}
        for r in a[day]['rows']:
            key = (r['i'], r['side'], r['j'])
            s = adverse.get(key)
            if s is None or min(r['conservative'], s['conservative']) <= 0:
                continue
            selected[day] += 1
            traded.append(dict(day=day, key=key, ordinary_net=r['net'], adverse_net=s['net']))
    return dict(stats=stats, proposals=dict(days=len(selected), actions=len(traded), rows=traded),
                scope='Selected rows are standalone action labels without funded-book slot interactions.'), out


def selftest():
    x = [0.] * 16
    days = [f'{i:03}' for i in range(60)]
    def sample(d, j):
        net = (j - 5) * 10.
        label = dict(net=net, label='SAFETY_EXIT' if net < 0 else 'PROFIT_EXIT', elapsed=5)
        return dict(day=d, minute=800 + j, side=(-1)**j, i=j, j=j, grid=True,
                    features=[v + j for v in x], old=x[:8], paths={'15':[float(j)] * 15},
                    outcomes={p.id: {a: dict(label) for a in Label.FILL_ARMS} for p in Label.POLICIES})
    rows = {d: [sample(d, j) for j in range(12)] for d in days}
    c = Case('fixture', 401, 'H20', 'RIDGE', {})
    expected = one_day(c, dict(list(rows.items())[:50]), rows[days[50]], 'adverse')
    assert expected is not None and max(expected['calibration']) < days[50]
    changed = [dict(r, outcomes={'H20': {'adverse': dict(net=99_999.)}}) for r in rows[days[50]]]
    actual = one_day(c, dict(list(rows.items())[:50]), changed, 'adverse')
    assert [r['conservative'] for r in expected['rows']] == [r['conservative'] for r in actual['rows']]
    assert one_day(c, dict(list(rows.items())[:15]), rows[days[16]], 'adverse') is None
    for estimator, extra, family, policy in [('BOOST', {'payoff_loss':'HUBER', 'max_depth': 2}, 401, 'H20'),
                                               ('ANALOGUE', {'lookback_minutes':15, 'distinct_date_neighbors':10}, 402, 'H20'),
                                               ('HAZARD', {'horizon_minutes':20}, 403, 'B20_0.5')]:
        c = Case('fixture', family, policy, estimator, extra)
        z = one_day(c, dict(list(rows.items())[:50]), rows[days[50]], 'adverse')
        assert z is not None and len(z['rows']) == 12, estimator


def prepare():
    selftest()
    p = HERE / 'forecast-freeze.json'
    assert not p.exists()
    R.atomic(p, R.clean(dict(model_source=R.sha(HERE / 'forecast37.py'), label_freeze=R.sha(HERE / 'model-freeze.json'),
             cases=[asdict(c) for c in cases()], tests='fit/chronology/unsupported/boost/analogue/hazard fixtures PASS',
             calibration='last ten dates, 75% overprediction cushion, clipped at zero')))


def score():
    Label.verify_freeze()
    z = R.read(HERE / 'forecast-freeze.json')
    assert z['model_source'] == R.sha(HERE / 'forecast37.py')
    assert z['label_freeze'] == R.sha(HERE / 'model-freeze.json') and z['cases'] == R.clean([asdict(c) for c in cases()])
    assert not R.git('status', '--porcelain', '--', *(str(HERE / n) for n in ('forecast37.py', 'forecast-freeze.json')))
    dest = HERE / '_local/action-forecasts'
    dest.mkdir(exist_ok=False)
    ix = R.read(HERE / 'action-label-index.json')
    out = {}
    for u in ('NIFTY', 'SENSEX'):
        data = {}
        for key, item in sorted(ix.items()):
            other, day = key.split('|')
            if u == other:
                p = Label.CACHE / item['file']
                assert R.sha(p) == item['sha256']
                data[day] = R.read(p)['actions']
        for case in cases():
            summary, predictions = score_case(case, data)
            path = dest / f'{u}-{case.id.replace(":", "-")}.json.gz'
            R.atomic(path, R.clean(predictions))
            summary.update(file=path.name, sha256=R.sha(path))
            out[f'{u}|{case.id}'] = summary
            print(u, case.id, flush=True)
    R.atomic(HERE / 'forecast-results.json', R.clean(dict(index=out, labels=R.sha(HERE / 'action-label-index.json'))))


if __name__ == '__main__':
    {'prepare': prepare, 'score': score}[sys.argv[1]]()
