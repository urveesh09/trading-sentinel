"""EN400 failed opening-drive recovery using actual dated futures volume."""
from collections import Counter
from dataclasses import asdict
from copy import copy
from functools import lru_cache
import hashlib
import sys
from unittest.mock import patch

import numpy as np
import replay37 as L
import run37 as Run
import verify37 as Verify
import volume37 as Volume
from replay37 import HERE, R
from sources37 import Event, coin

SCORE = HERE / '_local/morning'


def scan(t, volume, params, control='MAIN'):
    start = 780 if control == 'AFTERNOON' else 555
    last = 885 if control == 'AFTERNOON' else 765
    lower = 810 if control == 'AFTERNOON' else 585
    clock = t.minute
    first = int(np.searchsorted(clock, start + 1))
    n = params['opening_range_minutes']
    if t.n < first + n:
        return []
    bars = t.x[first:first + n, 1:3]
    if not np.isfinite(bars).all():
        return []
    high, low = float(bars[:, 0].max()), float(bars[:, 1].min())
    eps = None
    rearm = 0
    value = cum_volume = 0.
    vwap = np.full(t.n, np.nan)
    out = []
    for i in range(first, t.n):
        m, px, f, v = clock[i], t.close[i], t.f[i, 3], volume[i]
        if m > last:
            break
        if not np.isfinite([px, f, v]).all() or v < 0:
            eps = None
            continue
        value += f * v
        cum_volume += v
        if cum_volume <= 0:
            continue
        vwap[i] = value / cum_volume
        if i < first + n:
            continue
        if rearm:
            rearm -= 1
            continue
        if eps is None:
            side = 1 if px > high else -1 if px < low else 0
            if side:
                eps = dict(side=side, origin=i, rejected=None)
            continue
        origin, side = eps['origin'], eps['side']
        inside = low <= px <= high
        if eps['rejected'] is None:
            if inside and i - origin <= 3:
                eps['rejected'] = i
            elif i - origin >= 3:
                eps, rearm = None, 5
            continue
        rejected = eps['rejected']
        if not inside:
            eps, rearm = None, 5
            continue
        if i - rejected < params['wait_minutes']:
            continue
        f0 = t.f[rejected, 3]
        if m >= lower and -side * (f - f0) > 0 and abs(f - vwap[i]) < abs(f0 - vwap[rejected]):
            d = side if control == 'CONTINUATION' else -side
            if control == 'RANDOM_SIDE':
                d = coin(t.und, t.day, i, 400)
            out.append(Event(i, d, origin))
        eps, rearm = None, 5
    return out


def coverage(t, v):
    use = (t.minute >= 556) & (t.minute <= 765)
    need = 210
    ix = np.isfinite(t.x[use]).all(axis=1)
    fu = np.isfinite(t.f[use]).all(axis=1) & np.isfinite(v[use])
    option = np.isfinite(t.q[use, :, 3]) & (t.q[use, :, 3] > 0)
    calls = option[:, t.kinds == 1].any(axis=1)
    puts = option[:, t.kinds == -1].any(axis=1)
    eligible = use.sum() == need and ix.all() and fu.all() and calls.all() and puts.all()
    return dict(eligible=bool(eligible), required=need, index=int(ix.sum()), dated_futures=int(fu.sum()),
                call_and_put=int((calls & puts).sum()))


@lru_cache(maxsize=1)
def usable():
    vols, _, _ = Volume.volume_books()
    by = {u: {t.day: coverage(t, vols[u, t.day][0]) for t in b} for u, b in Run.books().items()}
    return vols, by


def bound_events(t, case):
    v, _ = usable()
    return scan(t, v[t.und, t.day][0], case.parameters, case.control)


def cases():
    f = next(f for f in L.proposal() if f['id'] == 'EN400')
    for cell in f['cells']:
        cid, params = cell['id'], cell['parameters']
        for q in ('ONE', 'FIT'):
            yield L.Case(f'{cid}|H_SAFE37|{q}', 400, params, 'MAIN', 'H_SAFE37', 20, q)
            yield L.Case(f'{cid}|BASE_LEASE37|{q}', 400, params, 'MAIN', 'BASE_LEASE37', None, q)
        for control in ('CONTINUATION', 'RANDOM_SIDE', 'AFTERNOON'):
            yield L.Case(f'{cid}|{control}|ONE', 400, params, control, 'H_SAFE37', 20, 'ONE')


def books():
    _, cover = usable()
    return {u: [t for t in b if cover[u][t.day]['eligible']] for u, b in Run.books().items()}


def preflight():
    p = HERE / 'morning-freeze.json'
    assert not p.exists()
    vols, cover = usable()
    count = {}
    for u, b in books().items():
        count[u] = {}
        for c in cases():
            roll = Counter()
            for t in b:
                d = L.replay(t, c, 'adverse')
                roll.update(L.counts(t, c, d))
                if c.control == 'MAIN' and d['opportunities37']:
                    cut = int(np.searchsorted(t.minute, 660))
                    prefix = copy(t)
                    prefix.close, prefix.f = t.close.copy(), t.f.copy()
                    prefix.close[cut:] = np.nan
                    prefix.f[cut:] = np.nan
                    v = vols[u, t.day][0]
                    full = scan(t, v, c.parameters)
                    partial = scan(prefix, v, c.parameters)
                    assert [e for e in full if e.bar < cut] == [e for e in partial if e.bar < cut]
            count[u][c.id] = roll
    R.atomic(p, R.clean(dict(cover=cover, counts=count, cases=[asdict(c) for c in cases()],
             parent=R.sha(HERE / 'volume-freeze.json'), source=R.sha(HERE / 'morning37.py'),
             plan=R.sha(HERE / 'MORNING_PLAN.md'))))


def score():
    z = R.read(HERE / 'morning-freeze.json')
    for name, key in (('volume-freeze.json', 'parent'), ('morning37.py', 'source'), ('MORNING_PLAN.md', 'plan')):
        assert z[key] == R.sha(HERE / name)
    assert z['cases'] == R.clean([asdict(c) for c in cases()])
    assert z['cover'] == usable()[1]
    assert not R.git('status', '--porcelain', '--', *(str(HERE / n) for n in ('morning-freeze.json', 'morning37.py', 'MORNING_PLAN.md')))
    SCORE.mkdir(exist_ok=False)
    refs = Verify.references()
    results = {}
    for u, b in books().items():
        if not b:
            results[u] = dict(status='BLOCKED_DATA')
            continue
        for c in cases():
            key = f'{u}|{c.id}'
            file = SCORE / (hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz')
            arms, summary = {}, {}
            for arm in L.SCENARIOS:
                days = [L.ledger(t, c, L.replay(t, c, arm)) for t in b]
                orders = sum(Verify.verify_day(t, d, arm) for t, d in zip(b, days, strict=True))
                arms[arm] = days
                summary[arm] = dict(**Verify.series(days), verified_orders=orders)
                if arm in ('ordinary', 'adverse'):
                    summary[arm]['B_matched_dates'] = round(sum(refs[u]['B']['days'][arm][t.day]['net'] for t in b), 2)
            R.atomic(file, R.clean(arms))
            results[key] = dict(file=file.name, sha256=R.sha(file), arms=summary,
                                matched_fills=Verify.paired_fills(arms['ordinary'], arms['adverse']))
        print('Morning research', u, len(b), flush=True)
    R.atomic(HERE / 'morning-results.json', R.clean(results))


if __name__ == '__main__':
    with patch.object(L, 'source_events', bound_events):
        {'preflight': preflight, 'score': score}[sys.argv[1]]()
