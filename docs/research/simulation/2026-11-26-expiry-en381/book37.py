"""Existing-book research overlays for EN405 winner stall and EN407 quantity."""
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass, asdict
import hashlib
import math
import sys
from unittest.mock import patch

import numpy as np
import replay37 as L
import run37 as Run
import verify37 as Verify
from replay37 import HERE, R, P, E, H

CONTROLLERS = ('PRIMARY', 'LEGACY', 'AUTHORIZED10')
BASE = ('ordinary', 'adverse', 'catastrophe')
SCORE = HERE / '_local/book'


@dataclass(frozen=True)
class Case:
    id: str
    book: str
    kind: str
    x: dict
    control: str


def cases():
    for f in L.proposal():
        for c in f['cells']:
            n = int(f['id'][2:])
            if n == 405:
                for q in ('MAIN', 'STALL_ONLY', 'GIVEBACK_ONLY', 'SELL_AT_ARM'):
                    yield Case(f"{c['id']}|{q}", 'B', 'STALL', c['parameters'], q)
            if n == 407:
                for book in ('B', 'L'):
                    yield Case(f"{c['id']}|{book}|MATCHED_CONTRACT", book, 'SIZE', c['parameters'], 'MATCHED_CONTRACT')
                    if c['parameters']['initial_cap'] == 5000:
                        yield Case(f"{c['id']}|{book}|AFFORDABILITY", book, 'SIZE', c['parameters'], 'AFFORDABILITY')


def setting(c, controller):
    ref = P.REG[f'REF34:{c.book}']
    s = P.F.settings(ref)
    if c.kind == 'SIZE':
        cap, max_lots = c.x['initial_cap'], c.x['max_lots']
        assert max_lots in (1, 3, 'AFFORDABLE_CAP')
        s.update(initial_cap=cap, initial_lots20='FIT', lot_cap={1: 'ONE', 3: 'THREE', 'AFFORDABLE_CAP': 'RESERVE_CAPACITY'}[max_lots],
                 add=False)
        s.pop('r25', None)
        for key in ('add29', 'sat29'):
            s.get('r29', {}).pop(key, None)
    if controller == 'LEGACY':
        s['risk21'] = None
        s.get('r29', {}).pop('risk29', None)
    return ref, s


def allowance(s, controller, cash, peak_drawdown, state):
    if controller != 'AUTHORIZED10':
        return R.OLD29.allowance(s, cash, peak_drawdown, state)[0]
    seen = state['peak_cash']
    state['peak_cash'] = cash if seen is None else max(seen, cash)
    floor = 2_000_000 + int(.25 * max(0, state['peak_cash'] - 3_000_000))
    state['floor'] = floor if state['floor'] is None else max(floor, state['floor'])
    return max(0, min(1_000_000, cash // 3, cash - state['floor']))


def overlay(c, t, i, st, g, bids, why, qty):
    if why is not None or g['sell'] is not None or not all(p['j'] in bids for p in g['positions'] if p['open']):
        return why, qty
    net = E.I.net(R.L4.spec_of(t), g, bids)
    state = g.setdefault('stall37', dict(peak=-float('inf'), at=float(t.minute[i]), armed=False))
    updated = net > state['peak']
    if updated:
        state['peak'], state['at'] = net, float(t.minute[i])
    if not state['armed'] and net >= c.x['arm_R'] * g['R']:
        state['armed'] = True
        if c.control == 'SELL_AT_ARM':
            return 'STALL_ARM37', sum(p['open'] for p in g['positions'])
    if not state['armed']:
        return why, qty
    future = t.f[i - 3:i + 1, 3]
    no_progress = len(future) == 4 and np.isfinite(future).all() and g['d'] * (future[-1] - future[0]) <= 0
    stale = t.minute[i] - state['at'] >= c.x['stale_extreme_minutes']
    giveback = net <= .75 * state['peak']
    hit = {'MAIN': stale and giveback and no_progress, 'STALL_ONLY': stale,
           'GIVEBACK_ONLY': giveback, 'SELL_AT_ARM': False}[c.control]
    if not hit:
        return why, qty
    st['trace'].append(dict(i=i, gid=g['id'], event='STALL_READ37', net=net, peak=state['peak'], peak_minute=state['at'],
                            no_progress=bool(no_progress), stale=bool(stale), giveback=bool(giveback)))
    return 'STALL_EXIT37', sum(p['open'] for p in g['positions'])


@contextmanager
def callbacks(c, t, setting, ref, matching):
    if c.kind == 'STALL':
        original = H.after

        def after(t, i, st, g, bids, why, qty):
            why, qty = original(t, i, st, g, bids, why, qty)
            return overlay(c, t, i, st, g, bids, why, qty)
        with patch.object(H, 'after', after):
            yield
    elif c.control == 'MATCHED_CONTRACT':
        original = E.G.pick

        def pick(t, i, raw, mode, cap, cash, one=False):
            # Freeze contract selection independently of the experimental sizing and
            # live room. The later engine admission still trims or refuses size.
            result = original(t, i, raw, mode, 2500, 30000, one)
            if result is not None:
                matching.append((i, result['j'], result['limit']))
            return result
        with patch.object(E.G, 'pick', pick):
            yield
    else:
        yield


def replay(t, c, arm, ctl, cash=30000, budget=None):
    ref, s = setting(c, ctl)
    if budget is None:
        budget = allowance(s, ctl, 3_000_000, 0, R.OLD29.K.new_state()) / 100
    scenario, args = L.SCENARIOS[arm]
    args = dict(args)
    s['spread27'] = args.pop('spread', 0)
    matching = []
    with callbacks(c, t, s, ref, matching):
        d = P.engine_run(t, ref, s, scenario, cash, budget, **args)
    ps = {p['pid']: p for g in d['groups'] for p in g['positions']}
    orders = [dict(e, j=ps[e['pid']]['j'], contract=t.symbols[ps[e['pid']]['j']]) for e in d['bank']['events']]
    out = dict(day=t.day, net=d['net'], marked_worst=d['marked_worst'], orders=orders,
               unresolved=d['unresolved'], opening=d['bank']['opening'], cash=d['bank']['cash'],
               commitment=d['bank']['max_committed'], budget=d['bank']['budget'], matched_picks=matching,
               decisions=[x for x in d['trace'] if x['event'] in ('STALL_READ37', 'EXIT_INTENT')])
    return d, out


def finance(t, row):
    spec = R.L4.spec_of(t)
    current = row['opening']
    inv = Counter()
    for e in row['orders']:
        buy = e['side'] == 'BUY'
        fee = Verify.fee(spec, e['price'], e['lots'], buy)
        premium = round(e['price'] * e['lots'] * spec.lot * 100)
        assert fee == e['fees'] and premium == e['premium'] and e['decision_i'] < e['i']
        inv[e['pid']] += e['lots'] if buy else -e['lots']
        assert inv[e['pid']] >= 0
        current += (-premium if buy else premium) - fee
        assert current == e['cash']
    assert current == row['cash'] and current - row['opening'] == round(row['net'] * 100)
    assert 0 <= row['commitment'] <= row['budget'] <= 1_000_000
    return len(row['orders'])


def simulate(book, c, arm, ctl, *, wallet=False):
    _, s = setting(c, ctl)
    state = R.OLD29.K.new_state()
    total = peak = swept = worst = 0.
    carry = False
    out = []
    events = 0
    for t in book:
        cash = round(30000 + total - swept, 2) if wallet else 30000
        budget = (0 if carry else allowance(s, ctl, round(cash * 100), peak - total, state)) / 100 if wallet else None
        _, row = replay(t, c, arm, ctl, cash, budget)
        events += finance(t, row)
        out.append(row)
        if wallet:
            carry = carry or row['unresolved'] > 0
            worst = max(worst, peak - total - min(0, row['marked_worst']))
            total = round(total + row['net'], 2)
            peak = max(peak, total)
            swept = max(swept, math.floor(max(total, 0) * 50 + 1e-8) / 100)
    return out, dict(reconciled_orders=events, cash=round(30000 + total - swept, 2),
                     swept=swept, net=total if wallet else round(sum(x['net'] for x in out), 2),
                     marked_drawdown=round(worst, 2) if wallet else None,
                     zero_budget_dates=sum(x['budget'] == 0 for x in out))


def preflight():
    target = HERE / 'book-freeze.json'
    assert not target.exists()
    summary = {}
    refs = R.read(P.HERE / 'ledger-index34.json')
    for u, book in Run.books().items():
        for name in ('B', 'L'):
            key = f'REF34:{name}|MINUTE|{u}|PRIMARY'
            rec = refs[key]
            f = P.CACHE / rec['file']
            assert R.sha(f) == rec['sha256']
            expected = R.read(f)['days']['adverse']
            t = next((t for t, d in zip(book, expected, strict=True) if d['groups']), book[0])
            archived = next(d for d in expected if d['day'] == t.day)
            c = P.REG[f'REF34:{name}']
            assert P.day(t, c) == archived
    for c in cases():
        for u, book in Run.books().items():
            tally = Counter()
            for t in book:
                d, row = replay(t, c, 'adverse', 'PRIMARY')
                tally['funded'] += len(d['groups'])
                tally['orders'] += len(row['orders'])
                tally['unresolved'] += row['unresolved']
                tally['new_exit'] += sum(e.get('reason') in ('STALL_ARM37', 'STALL_EXIT37') for e in row['orders'])
                if c.kind == 'SIZE' and c.control == 'MATCHED_CONTRACT':
                    picks = {(i, j) for i, j, lim in row['matched_picks']}
                    for e in row['orders']:
                        if e['side'] == 'BUY':
                            assert (e['decision_i'], e['j']) in picks, (c.id, u, t.day)
            summary[f'{u}|{c.id}'] = tally
    R.atomic(target, R.clean(dict(parent=R.sha(HERE / 'freeze.json'), plan=R.sha(HERE / 'BOOK_PLAN.md'),
                                  source=R.sha(HERE / 'book37.py'), counts=summary, cells=[asdict(c) for c in cases()])))


def score():
    z = R.read(HERE / 'book-freeze.json')
    assert z['source'] == R.sha(HERE / 'book37.py') and z['plan'] == R.sha(HERE / 'BOOK_PLAN.md')
    assert z['parent'] == R.sha(HERE / 'freeze.json')
    assert z['cells'] == R.clean([asdict(c) for c in cases()])
    assert not R.git('status', '--porcelain', '--', *(str(HERE / n) for n in ('book-freeze.json', 'book37.py', 'BOOK_PLAN.md')))
    assert Run.evidence() == R.read(HERE / 'phase0.json')['coverage']
    SCORE.mkdir(exist_ok=False)
    results = {}
    for c in cases():
        for u, book in Run.books().items():
            key = f'{u}|{c.id}'
            file = SCORE / (hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz')
            days, wallets, summary = {}, {}, {}
            controls = CONTROLLERS if c.kind == 'SIZE' else ('PRIMARY', 'LEGACY')
            for arm in L.SCENARIOS:
                days[arm], counters = simulate(book, c, arm, 'PRIMARY')
                summary[arm] = dict(**Verify.series(days[arm]), reconciled_orders=counters['reconciled_orders'])
                if arm in BASE:
                    wallets[arm] = {}
                    for ctl in controls:
                        wallets[arm][ctl], summary[arm][ctl] = simulate(book, c, arm, ctl, wallet=True)
            R.atomic(file, R.clean(dict(days=days, wallets=wallets)))
            results[key] = dict(file=file.name, sha256=R.sha(file), summary=summary)
        print('Existing-book overlays', c.id, flush=True)
    R.atomic(HERE / 'book-results.json', R.clean(results))


if __name__ == '__main__':
    {'preflight': preflight, 'score': score}[sys.argv[1]]()
