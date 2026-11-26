"""Action-specific one-lot outcomes on fixed clocks, without selecting on future data."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import asdict, dataclass
import hashlib
import math
import sys
from unittest.mock import patch

import numpy as np
import replay37 as L
import run37 as Run
import verify37 as Verify
from replay37 import HERE, R, P, E, H
from sources37 import Path, events
import actions36 as OldFeatures


CACHE = HERE / '_local/action-labels-v2'
FREEZE = HERE / 'model-freeze-v2.json'
FILL_ARMS = ('ordinary', 'adverse')
FEATURES = ('z5', 'z20', 'z40', 'er10', 'er20', 'er30', 'rv5_to_rv30', 'max_abs20',
            'signed_semivar20', 'fut_z3', 'fut_er3', 'time_left', 'moneyness', 'ask', 'round_trip',
            'opposite_progress')


@dataclass(frozen=True)
class Policy:
    horizon: int
    target: float | None = None

    @property
    def id(self):
        return f'H{self.horizon}' if self.target is None else f'B{self.horizon}_{self.target}'


POLICIES = (Policy(20), Policy(30), *(Policy(h, r) for h in (20, 30) for r in (.5, 1.)))


def feature_row(t, path, future, i, side, j):
    sigma = path.scale(i)
    sig_f = future.scale(i)
    if sigma is None or sig_f is None:
        return None
    steps = {n: path.progress(i, n, sigma) for n in (5, 10, 20, 30, 40)}
    f = future.progress(i, 3, sig_f)
    if f is None or any(x is None for x in steps.values()):
        return None
    p = path.changes(i, 30)
    abs20, rv20 = np.abs(p[-20:]), p[-20:] ** 2
    if abs20.sum() == 0 or rv20.sum() == 0:
        return None
    q = R.EC.prices(t, i, j)
    if q is None:
        return None
    sp = R.L4.spec_of(t)
    z = [side * steps[n][0] for n in (5, 20, 40)] + [steps[n][1] for n in (10, 20, 30)]
    z += [np.mean(p[-5:] ** 2) / np.mean(p ** 2), abs20.max() / abs20.sum(),
          rv20[p[-20:] * side > 0].sum() / rv20.sum(), side * f[0], f[1],
          (914 - t.minute[i]) / 134, side * (t.strikes[j] - t.close[i]) / sp.step, q['ask'], q['cost'],
          sum(max(0., -side * d) for d in p[-5:]) / sigma]
    return [float(x) for x in z] if np.isfinite(z).all() else None


def pool(t):
    index, fut = Path(t.close), Path(t.f[:, 3])
    source = {(e.bar, e.side) for e in events(t, 381, dict(slow_minutes=20), 'MAIN')}
    grid = {(i, d) for i, m in enumerate(t.minute) if 780 <= m <= 885 and (m - 780) % 3 == 0 for d in (1, -1)}
    result = []
    with P.scope(t, P.F.settings(L.B), L.B):
        for i, d in sorted(grid | source):
            plan = R.EC.choose(t, i, d, 2500)
            if not plan:
                continue
            j = plan['j']
            x = feature_row(t, index, fut, i, d, j)
            old, _ = OldFeatures.features(t, i, d, j, plan)
            p_last = {str(n): index.changes(i, n) for n in (15, 30)}
            s20 = index.scale(i)
            paths = {}
            for n, path in p_last.items():
                if s20 is not None and path is not None:
                    v = np.cumsum(path) / s20 * d
                    paths[n] = np.interp(np.linspace(0, len(v) - 1, 15), np.arange(len(v)), v).tolist()
            delta = index.changes(i, 30)
            multi = float(sum(np.mean(delta[-n:] ** 2) for n in (5, 15, 30)) / 3) if delta is not None else None
            if delta is not None:
                weights = .94 ** np.arange(len(delta) - 1, -1, -1)
                ewma = float(np.average(delta ** 2, weights=weights))
            else:
                ewma = None
            result.append((plan, dict(day=t.day, minute=int(t.minute[i]), i=i, side=d, j=j,
                          contract=t.symbols[j], cap=plan['limit'], grid=(i, d) in grid,
                          source381=(i, d) in source, features=x, old=None if old is None else np.asarray(old).tolist(), paths=paths,
                          variances={'MULTISCALE': multi, 'EWMA': ewma})))
    return result


def explicit_offer(t, plan, row, pol):
    i, j = row['i'], row['j']
    aid = f"{t.und}:{t.day}:{row['minute']}:{row['side']}:{j}"
    a = dict(source_id='ACTION_GRID37', decision_event_id=aid, contract_id=t.symbols[j],
             entry_policy_id='ORIGINAL2500_LIMIT_101_TTL2', management_policy_id=pol.id,
             quantity_policy_id='ONE', model_vintage_id='ACTION_LABEL', clock_id='COMPLETED_MINUTE',
             cost_schedule_id='INHERITED_NORMALIZED_65_20', controller_id='PRIMARY')
    return dict(plan, source34='ACTION37', meta=dict(plan['meta'], action37=a)), dict(
        event_id=aid, i=i, side=row['side'], origin=i, status='PICKED', j=j, limit=row['cap'])


@contextmanager
def barrier(pol):
    if pol.target is None:
        yield
        return
    original = H.native_decide

    def decide(t, i, st, g, bids, default):
        # Native safety routed by replay37 already ran before either payoff barrier.
        why, lots = original(t, i, st, g, bids, default)
        if why is not None and why != 'HORIZON37':
            return why, lots
        j = g['anchor']['j']
        spec = R.L4.spec_of(t)
        low = t.q[i, j, 2]
        if np.isfinite(low) and low > 0 and E.I.net(spec, g, {j: R.L4.bid_of(float(low))}) <= -.25 * g['R']:
            return 'MODEL_STOP37', lots
        if j in bids and E.I.net(spec, g, bids) >= pol.target * g['R']:
            return 'MODEL_PROFIT37', lots
        return why, lots

    with patch.object(H, 'native_decide', decide):
        yield


def outcome(t, plan, row, pol, arm):
    c = L.Case('ACTION37', 401, {}, 'MAIN', 'H_SAFE37', pol.horizon, 'ONE')
    offer, item = explicit_offer(t, plan, row, pol)
    with L.hooks(c, arm, 'PRIMARY'), P.scope(t, L.settings(c), L.B), barrier(pol):
        settings = L.settings(c)
        d = E.run(t, settings, P.F.signature(settings), c.id, arm, 30000, 8000,
                  planmap={row['i']: offer})
    d['opportunities37'] = [item]
    z = L.ledger(t, c, d)
    Verify.verify_day(t, z, arm)
    orders = z['orders']
    filled = bool(orders)
    opened = orders[0]['i'] if filled else None
    sell = next((e for e in orders if e['side'] == 'SELL'), None)
    if not filled:
        label = 'NOT_FILLED'
    elif z['unresolved']:
        label = 'FUNDED_UNRESOLVED'
    elif sell['reason'] == 'MODEL_PROFIT37':
        label = 'PROFIT_EXIT'
    elif sell['reason'] in ('HORIZON37', 'FLAT37', 'FLAT_TIME'):
        label = 'TIME_EXIT'
    else:
        label = 'SAFETY_EXIT'
    return dict(label=label, net=z['net'], gross=round(sum((1 if e['side'] == 'SELL' else -1) * e['premium'] for e in orders) / 100, 2),
                fees=round(sum(e['fees'] for e in orders) / 100, 2), buy_bar=opened,
                sell_bar=None if sell is None else sell['i'], elapsed=None if sell is None else sell['i'] - opened,
                fees_by_order=[(e['decision_i'], e['i'], e['side'], e['fees']) for e in orders],
                path_drawdown=z['marked_worst'], buy_price=orders[0]['price'] if filled else None,
                sell_price=None if sell is None else sell['price'], quantity=orders[0]['lots'] if filled else 0)


def prepare():
    p = FREEZE
    assert not p.exists()
    assert Run.evidence() == R.read(HERE / 'phase0.json')['coverage']
    counts = {}
    sample = {}
    for u, book in Run.books().items():
        counts[u] = {}
        for t in book:
            rows = pool(t)
            counts[u][t.day] = dict(grid=sum(r['grid'] for _, r in rows),
                                    complete=sum(r['grid'] and r['features'] is not None for _, r in rows),
                                    source381=sum(r['source381'] for _, r in rows))
            if rows and u not in sample:
                # Run every real label policy and serializer without retaining monetary
                # fixture values or inspecting any historical outcomes.
                from copy import copy
                q, row = rows[0]
                for pol in POLICIES:
                    for kind in ('funded', 'nonfill', 'unresolved'):
                        s = copy(t)
                        s.q = t.q.copy()
                        a = dict(q, limit=25.)
                        r = dict(row, cap=25.)
                        i, j = r['i'], r['j']
                        s.q[i:, j] = [20., 20., 20., 20., 100000.]
                        if kind == 'nonfill':
                            s.q[i + 1:i + 3, j, :4] = 50.
                        if kind == 'unresolved':
                            s.q[i + 2:, j] = np.nan
                        v = outcome(s, a, r, pol, 'ordinary')
                        assert (v['quantity'] == 1) == (kind != 'nonfill')
                        assert (v['label'] == 'FUNDED_UNRESOLVED') == (kind == 'unresolved')
                        fixture = HERE / f'_local/label-serializer-fixture-{u}.json.gz'
                        R.atomic(fixture, R.clean(dict(actions=[dict(r, outcomes={pol.id: {'ordinary': v}})])))
                        assert R.read(fixture)['actions'][0]['outcomes'][pol.id]['ordinary']['label'] == v['label']
                sample[u] = dict(policy_fixtures=3 * len(POLICIES))
    R.atomic(p, R.clean(dict(parent=R.sha(HERE / 'freeze.json'), source=R.sha(HERE / 'label37.py'),
             plan=R.sha(HERE / 'MODEL_PLAN.md'), features=FEATURES, counts=counts,
             tests=sample, policies=[asdict(p) for p in POLICIES])))


def verify_freeze():
    z = R.read(FREEZE)
    assert z['source'] == R.sha(HERE / 'label37.py') and z['plan'] == R.sha(HERE / 'MODEL_PLAN.md')
    assert z['parent'] == R.sha(HERE / 'freeze.json')
    assert z['features'] == list(FEATURES) and z['policies'] == [asdict(p) for p in POLICIES]
    assert not R.git('status', '--porcelain', '--', *(str(HERE / n) for n in ('label37.py', FREEZE.name, 'MODEL_PLAN.md')))
    return z


def worker(job):
    u, k = job
    t = Run.books()[u][k]
    rows = []
    for p, r in pool(t):
        r['outcomes'] = {}
        for pol in POLICIES:
            r['outcomes'][pol.id] = {arm: outcome(t, p, r, pol, arm) for arm in FILL_ARMS}
        rows.append(r)
    d = Run.digest(dict(code=R.sha(HERE / 'label37.py'), tape=Run.tape_receipt(t)['sha256'], policies=[p.id for p in POLICIES]))
    path = CACHE / f'{d}.json.gz'
    R.atomic(path, R.clean(dict(index=u, day=t.day, actions=rows)))
    return f'{u}|{t.day}', dict(file=path.name, sha256=R.sha(path), actions=len(rows), bytes=path.stat().st_size)


def label(workers):
    verify_freeze()
    assert Run.evidence() == R.read(HERE / 'phase0.json')['coverage']
    CACHE.mkdir(exist_ok=False)
    ix = {}
    jobs = [(u, i) for u, b in Run.books().items() for i in range(len(b))]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for key, item in pool.map(worker, jobs):
            ix[key] = item
            if len(ix) % 20 == 0:
                print('Action labels', len(ix), '/', len(jobs), flush=True)
    assert sum(v['bytes'] for v in ix.values()) < Run.GIB
    R.atomic(HERE / 'action-label-index.json', ix)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'prepare':
        prepare()
    elif cmd == 'label':
        label(int(sys.argv[2]))
    else:
        raise ValueError(cmd)
