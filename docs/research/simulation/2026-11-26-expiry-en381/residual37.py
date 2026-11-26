"""EN398 causal previous-expiry option-response residuals."""
from collections import Counter
from dataclasses import asdict
from functools import lru_cache
import hashlib
import sys
from unittest.mock import patch

import numpy as np
import replay37 as L
import run37 as Run
import verify37 as Verify
from replay37 import HERE, R, P
from sources37 import Event, Path

DEST = HERE / '_local/residual'


def observation(t, p, i, window):
    j, side = p['j'], p['d']
    same = np.flatnonzero((t.strikes == t.strikes[j]) & (t.kinds == -side))
    if len(same) != 1 or i < window:
        return None
    q = t.q[i - window:i + 1, [j, int(same[0])], 3]
    index = t.close[i - window:i + 1]
    if not np.isfinite(q).all() or np.any(q <= 0) or not np.isfinite(index).all():
        return None
    price = np.array([[R.L4.bid_of(v) for v in row] for row in q])
    move = side * (index[-1] - index[0])
    delta = np.diff(price, axis=0)
    common = delta.mean(axis=1)
    features = np.column_stack((np.ones(window), side * np.diff(index), common))
    ticks = [(i - window + k + 1, j) for k in range(window)]
    return (i, side, j, move, features, delta[:, 0], ticks)


def candidates(t, w):
    path = Path(t.close)
    out = []
    with P.scope(t, P.F.settings(L.B), L.B):
        for i, m in enumerate(t.minute):
            if not 780 <= m <= 885:
                continue
            change = path.changes(i, w)
            if change is None or float(change.sum()) == 0:
                continue
            side = int(np.sign(change.sum()))
            p = R.EC.choose(t, i, side, 2500)
            if p is None:
                continue
            row = observation(t, p, i, w)
            if row is not None:
                out.append(row)
    return out


def fit(history):
    if len(history) < 20:
        return None
    rows = {}
    for day, obs in history[-30:]:
        for i, d, j, move, x, y, ks in obs:
            for k, xx, yy in zip(ks, x, y, strict=True):
                rows[day, *k] = (xx, yy)
    if len(rows) < 300:
        return None
    x, y = zip(*rows.values())
    a, b = np.stack(x), np.asarray(y)
    return np.linalg.solve(a.T @ a + np.diag([1e-6, 1., 1.]), a.T @ b)


def measure(row, beta, ctl):
    _, _, _, _, x, y, _ = row
    if ctl == 'OWN':
        return y
    if ctl == 'COMMON':
        return x[:, 2]
    return y - x @ beta


def thresholds(history, beta, control):
    observations = [(d, r[0], float(measure(r, beta, control).sum())) for d, obs in history[-30:] for r in obs]
    result = {}
    for i in {i for _, i, _ in observations}:
        values = [(d, v) for d, k, v in observations if abs(k - i) <= 5]
        if len({d for d, v in values}) >= 20:
            result[i] = max(0., float(np.quantile([v for _, v in values], .75)))
    return result


def decide(rows, beta, threshold, ctl):
    seen, armed, quiet = None, True, 0
    result = []
    for row in rows:
        i, side, _, move, *_ = row
        v = measure(row, beta, ctl)
        error = float(np.abs(v).sum())
        persistent = np.count_nonzero(v[-5:] > 0) >= 3 and error > 0 and max(np.abs(v)) <= .40 * error
        if seen is None or i != seen + 1:
            quiet = 0
        seen = i
        if i not in threshold:
            quiet = 0
            continue
        hit = move > 0 and v.sum() > threshold[i] and (persistent or ctl in ('OWN', 'COMMON', 'NO_PERSISTENCE'))
        if hit and armed:
            result.append(Event(i, side, i))
            armed = False
        quiet = quiet + 1 if not hit else 0
        if quiet >= 5:
            armed = True
    return result


@lru_cache(maxsize=None)
def observed(u, w):
    out, receipts = {}, {}
    history = []
    for t in Run.books()[u]:
        rows = candidates(t, w)
        beta = fit(history)
        result = {}
        if beta is not None:
            for ctl in ('MAIN', 'OWN', 'COMMON', 'NO_PERSISTENCE'):
                cap = thresholds(history, beta, ctl)
                result[ctl] = decide(rows, beta, cap, ctl)
                cut = int(np.searchsorted(t.minute, 840))
                assert [e for e in result[ctl] if e.bar < cut] == decide([r for r in rows if r[0] < cut], beta, cap, ctl)
        out[t.day] = result
        receipts[t.day] = dict(candidates=len(rows), usable_prior_dates=len(history), ready=beta is not None)
        if rows:
            history.append((t.day, rows))
    return out, receipts


def plans(t, case):
    return observed(t.und, case.parameters['window_minutes'])[0][t.day].get(case.control, [])


def cases():
    f = next(f for f in L.proposal() if f['id'] == 'EN398')
    for cell in f['cells']:
        cid, params = cell['id'], cell['parameters']
        for q in ('FIT', 'ONE'):
            yield L.Case(f'{cid}|H_SAFE37|{q}', 398, params, 'MAIN', 'H_SAFE37', params['horizon_minutes'], q)
            yield L.Case(f'{cid}|BASE_LEASE37|{q}', 398, params, 'MAIN', 'BASE_LEASE37', None, q)
        for ctl in ('OWN', 'COMMON', 'NO_PERSISTENCE'):
            yield L.Case(f'{cid}|{ctl}|ONE', 398, params, ctl, 'H_SAFE37', params['horizon_minutes'], 'ONE')


def prepare():
    new = HERE / 'residual-freeze.json'
    assert not new.exists()
    counts = {}
    for u, book in Run.books().items():
        counts[u] = {}
        for c in cases():
            summary = Counter()
            for t in book:
                d = L.replay(t, c, 'adverse')
                summary.update(L.counts(t, c, d))
            counts[u][c.id] = summary
    coverage = {u: {w: observed(u, w)[1] for w in (5, 10)} for u in Run.books()}
    R.atomic(new, R.clean(dict(counts=counts, coverage=coverage, registry=[asdict(c) for c in cases()],
             source=R.sha(HERE / 'residual37.py'), plan=R.sha(HERE / 'RESIDUAL_PLAN.md'),
             parent=R.sha(HERE / 'freeze.json'), chronology='All daily prefix perturbation assertions passed')))


def score():
    z = R.read(HERE / 'residual-freeze.json')
    for n, k in [('residual37.py', 'source'), ('RESIDUAL_PLAN.md', 'plan'), ('freeze.json', 'parent')]:
        assert z[k] == R.sha(HERE / n)
    assert z['registry'] == R.clean([asdict(c) for c in cases()])
    assert not R.git('status', '--porcelain', '--', *(str(HERE / n) for n in ('residual37.py', 'RESIDUAL_PLAN.md', 'residual-freeze.json')))
    assert Run.evidence() == R.read(HERE / 'phase0.json')['coverage']
    DEST.mkdir(exist_ok=False)
    results = {}
    for u, b in Run.books().items():
        for c in cases():
            key = f'{u}|{c.id}'
            file = DEST / (hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz')
            arms, summary = {}, {}
            for arm in L.SCENARIOS:
                rows = [L.ledger(t, c, L.replay(t, c, arm)) for t in b]
                checks = sum(Verify.verify_day(t, d, arm) for t, d in zip(b, rows, strict=True))
                arms[arm] = rows
                summary[arm] = dict(**Verify.series(rows), verified_orders=checks)
            R.atomic(file, R.clean(arms))
            results[key] = dict(file=file.name, sha256=R.sha(file), arms=summary,
                                paired=Verify.paired_fills(arms['ordinary'], arms['adverse']))
        print('Residual research', u, flush=True)
    R.atomic(HERE / 'residual-results.json', R.clean(results))


if __name__ == '__main__':
    with patch.object(L, 'source_events', plans):
        {'prepare':prepare, 'score':score}[sys.argv[1]]()
