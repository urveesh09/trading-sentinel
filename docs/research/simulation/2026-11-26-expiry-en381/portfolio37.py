"""Single-account B and auxiliary source replays for EN409 and EN410."""
from collections import Counter, defaultdict
from contextlib import ExitStack, contextmanager
from dataclasses import asdict, dataclass
from functools import lru_cache
import math
import sys
from unittest.mock import patch

import book37 as Books
import morning37 as Morning
import replay37 as L
import residual37 as Residual
import run37 as Run
import verify37 as Verify
import volume37 as Volume
from replay37 import HERE, R, P, E, H
from sources37 import Event

ORDINARY = ('ordinary', 'adverse')
REG = {}
for source in (*L.cases(), *Volume.cases(), *Morning.cases(), *Residual.cases()):
    if source.control == 'MAIN' and source.management == 'BASE_LEASE37' and source.quantity == 'FIT':
        REG[source.id.split('|')[0]] = source

RAW_INDEXES = ('ledger-index.json', 'volume-results.json', 'morning-results.json', 'residual-results.json')
SOURCE_BOOKS = {'CORE': Run.LEDGERS, 'VOLUME': Volume.SCORE, 'MORNING': Morning.SCORE, 'RESIDUAL': Residual.DEST}
FIXED = ('EN381:0002', 'EN382:0001')
DEST = HERE / '_local/portfolio-v2'
FREEZE = HERE / 'portfolio-freeze-v2.json'
SEALED_EVENTS = {}


@dataclass(frozen=True)
class Case:
    id: str
    reserve: float
    release: int
    policy: str
    count: int


REFERENCE = Case('B', 0., 0, 'B_ONLY', 0)
PAIR = Case('PAIR', .5, 870, 'PAIR', 1)


def cases():
    yield REFERENCE
    yield Case('CTL409:FIRST_COME', 0., 0, 'PRIOR', 1)
    yield Case('CTL409:UNUSED_AUXILIARY', .5, 870, 'B_ONLY', 0)
    for f in L.proposal():
        if f['id'] not in ('EN409', 'EN410'):
            continue
        for c in f['cells']:
            cid, x = c['id'], c['parameters']
            if f['id'] == 'EN409':
                yield Case(cid, x['parent_reserve_fraction'], x['release_minute'], 'PRIOR', 1)
            else:
                yield Case(cid, .5, 870, x['controller'], x['source_count'])


@lru_cache(maxsize=1)
def refs():
    return Verify.references()


@lru_cache(maxsize=None)
def auxiliary_plan(u, day, cid):
    t = next(t for t in Run.books()[u] if t.day == day)
    c = REG[cid]
    if c.family == 400 and not Morning.usable()[1][u][day]['eligible']:
        return {}
    source = {400: Morning.bound_events, 386: Volume.bound_events, 389: Volume.bound_events,
              398: Residual.plans}.get(c.family, L.source_events)
    if (u, day, cid) in SEALED_EVENTS:
        source = lambda t, case: SEALED_EVENTS[u, day, cid]
    with P.scope(t, L.settings(c), L.B), patch.object(L, 'source_events', source):
        plans, _ = L.plans(t, c)
    return {i: dict(p, role37=cid) for i, p in plans.items()}


def role(plan):
    return plan.get('role37', 'B')


@contextmanager
def schedule(case, scenario, aux_setting):
    def spent(t, st, roles):
        group = {g['id']: g['role37'] for g in st['groups']}
        premium = sum(E.R.reserve(R.L4.spec_of(t), e['price'], e['lots']) for e in st['bank']['events']
                      if e['side'] == 'BUY' and group[e['gid']] in roles)
        return premium + sum(o['reservation'] for o in st['pending'] if role(o['plan']) in roles)

    def quota_cap(t, i, st, raw, cap, group):
        source = group['role37'] if group is not None else role(raw)
        if t.minute[i] >= case.release or not case.reserve:
            return cap
        if source == 'B' and case.id != 'CTL409:UNUSED_AUXILIARY':
            return cap
        budget = st['bank']['budget']
        protect = max(0, int(case.reserve * budget) - spent(t, st, {'B'}))
        if source == 'B':
            return min(cap, protect) if case.id == 'CTL409:UNUSED_AUXILIARY' else cap
        aux_cap = max(0, E.R.room(st['bank']) - protect)
        if aux_cap < cap:
            st['trace'].append(dict(i=i, event='RESERVE_LIMIT37', role=source, cap=aux_cap))
        return min(cap, aux_cap)

    old_entry, old_add, old_ready = H.entry, H.add, H.buy_ready
    old_opened, old_closed = H.opened, H.closed

    def entry(t, i, raw, s, entry_plan, st=None):
        if role(raw) == 'B':
            z = old_entry(t, i, raw, s, entry_plan, st=st)
            if z is not None:
                z['role37'] = 'B'
            return z
        z = entry_plan(t, i, raw, aux_setting)
        if z is not None:
            z['limit'] = raw['limit']
        return z

    def candidate(t, i, st, pm):
        if st.get('dispatch37_i') != i:
            st['dispatch37_i'] = i
            initial = pm.get(i)
            st['dispatch37'] = [] if initial is None else [initial, *initial.get('candidates37', [])]
        while st['dispatch37']:
            raw = st['dispatch37'].pop(0)
            src = role(raw)
            if src != 'B' and any(o['decided'] == i and o['plan']['j'] == raw['j'] for o in st['pending']):
                st['trace'].append(dict(i=i, event='DUPLICATE37', role=src))
                continue
            if any(g['closed_i'] is None and g['role37'] == src for g in st['groups']) or any(
                not o['add'] and role(o['plan']) == src for o in st['pending']):
                st['trace'].append(dict(i=i, event='SOURCE_BUSY37', role=src))
                continue
            if sum(g['role37'] == src for g in st['groups']) >= 2:
                continue
            return raw
        return None

    def closed_gate(t, i, st, active, blocked, pm, submit):
        pending = sum(not o['add'] for o in st['pending'])
        live = sum(g['closed_i'] is None for g in st['groups']) + pending
        blocked = blocked or st['bank']['budget'] <= 0 or live >= 2 or len(st['groups']) + pending >= 6
        if blocked and i in pm:
            st['trace'].append(dict(i=i, event='ACCOUNT_GUARD37', live=live, role=role(pm[i])))
        return blocked

    def order_settings(st, raw, setting, g):
        src = g['role37'] if g is not None else role(raw)
        return setting if src == 'B' else aux_setting

    def buy_ready(t, i, st, o):
        if role(o['plan']) == 'B' or o['add']:
            return old_ready(t, i, st, o)
        first = o['decided'] + 1
        if i > first + 1:
            return 'DROP'
        if i == first:
            p = o['plan']
            n, px = E.I.execute(t, i, p['j'], 'BUY', scenario, o['qty'], {}, st['settings'].get('participation', .2), st['ticks'])
            if not n or px > p['limit']:
                return 'WAIT'
        return 'READY'

    def cooling(t, i, st, raw):
        return float(t.minute[i]) < st.get('role_cool37', {}).get(role(raw), -1)

    def opened(t, i, st, g, o):
        old_opened(t, i, st, g, o)
        g['role37'] = role(o['plan'])

    def closed(t, i, st, g):
        old_closed(t, i, st, g)
        st.setdefault('role_cool37', {})[g['role37']] = E.C24.open_minute(t, i) + 5

    def add(t, i, st, submit):
        all_groups = st['groups']
        st['groups'] = [g for g in all_groups if g['role37'] == 'B']
        try:
            if st['settings'].get('r25'):
                E.H25.add(t, i, st, submit)
            old_add(t, i, st, submit)
        finally:
            st['groups'] = all_groups

    hooks = (quota_cap, entry, candidate, closed_gate, order_settings, buy_ready, cooling, opened, closed, add)
    with ExitStack() as ctx:
        for hook in hooks:
            ctx.enter_context(patch.object(H, hook.__name__, hook))
        ctx.enter_context(patch.object(H, 'admission_passes', lambda st: 3))
        ctx.enter_context(patch.object(H, 'legacy_add', lambda st: False))
        yield


def day(t, case, aux, arm, ctl='PRIMARY', cash=30000, budget=None, **resume):
    ref = L.B
    settings = P.F.settings(ref)
    if ctl == 'LEGACY':
        settings['risk21'] = None
        settings['r29'].pop('risk29', None)
    if budget is None:
        budget = Books.allowance(settings, ctl, 3_000_000, 0, R.OLD29.K.new_state()) / 100
    scenario, kwargs = L.SCENARIOS[arm]
    kwargs = dict(kwargs)
    settings['spread27'] = kwargs.pop('spread', 0)
    with P.scope(t, settings, ref):
        pm = P.S.planmap(t, ref, settings, min(2500, budget, cash))
        extra = [(cid, auxiliary_plan(t.und, t.day, cid)) for cid in aux]
        if (not extra or not any(p for _, p in extra)) and case.id != 'CTL409:UNUSED_AUXILIARY':
            z = E.run(t, settings, P.F.signature(settings), ref.id, scenario, cash, budget, planmap=pm,
                      **kwargs, **resume)
        else:
            pm = {i: dict(p, role37='B') for i, p in pm.items()}
            for cid, proposals in extra:
                for i, p in proposals.items():
                    if i not in pm:
                        pm[i] = p
                    else:
                        pm[i] = dict(pm[i], candidates37=[*pm[i].get('candidates37', ()), p])
            aux_setting = L.settings(REG['EN381:0002'], 'PRIMARY')
            settings['campaign_limit24'] = 12
            with schedule(case, scenario, aux_setting):
                z = E.run(t, settings, P.F.signature(settings), case.id, scenario, cash, budget,
                          planmap=pm, **kwargs, **resume)
    if not z['complete']:
        return z
    positions = {p['pid']: (p, g.get('role37', 'B')) for g in z['groups'] for p in g['positions']}
    orders = [dict(e, j=positions[e['pid']][0]['j'], role=positions[e['pid']][1]) for e in z['bank']['events']]
    row = dict(day=t.day, net=z['net'], marked_worst=z['marked_worst'], orders=orders, unresolved=z['unresolved'],
               opening=z['bank']['opening'], cash=z['bank']['cash'], budget=z['bank']['budget'],
               commitment=z['bank']['max_committed'], selected=list(aux), trace=[e for e in z['trace'] if e['event'].endswith('37')])
    Books.finance(t, row)
    assert len(z['groups']) <= 6
    return row


def unaliased(old, key):
    item = old[key]
    return old[item['reuse']] if 'reuse' in item else item


def standalone():
    core, vol, morning, residual = (R.read(HERE / n) for n in RAW_INDEXES)
    out = {}
    for u, book in Run.books().items():
        out[u] = {}
        for cid, c in REG.items():
            k = f'{u}|{c.id}'
            path = None
            if k in core:
                itm = unaliased(core, k)
                path = SOURCE_BOOKS['CORE'] / itm['file']
            elif k in vol:
                itm = vol[k]
                path = SOURCE_BOOKS['VOLUME'] / itm['file']
            elif k in morning:
                itm = morning[k]
                path = SOURCE_BOOKS['MORNING'] / itm['file']
            elif k in residual:
                itm = residual[k]
                path = SOURCE_BOOKS['RESIDUAL'] / itm['file']
            if path is None:
                continue
            assert R.sha(path) == itm['sha256'], k
            z = R.read(path)
            z = z.get('arms', z)
            out[u][cid] = {}
            for arm in ORDINARY:
                rows = z[arm]
                if isinstance(rows, dict):
                    rows = rows['days']
                if arm == 'ordinary':
                    for day in rows:
                        SEALED_EVENTS[u, day['day'], cid] = [
                            Event(r['i'], r['side'], r['origin']) for r in day['opportunities']]
                out[u][cid][arm] = {d['day']: (d['net'], bool(d['orders']),
                    [(d['day'], r['i'], r['side']) for r in d.get('opportunities', []) if r.get('status') == 'PICKED'])
                    for d in rows}
    return out


def choose(date, previous, raw, paired, count):
    assert all(d < date for d in previous)
    prior = previous[-60:]
    eligible = []
    for cid, fills in raw.items():
        a = [[fills[arm][d] for d in prior if d in fills[arm]] for arm in ORDINARY]
        if not all(sum(r[1] for r in x) >= 6 and sum(r[0] for r in x) > 0 for x in a):
            continue
        if not all(sum(paired[cid][arm][d] for d in prior if d in paired[cid][arm]) > 0 for arm in ORDINARY):
            continue
        eligible.append((min(sum(r[0] for r in x) for x in a) / len(prior), cid,
                         {e for row in a[0] for e in map(tuple, row[2])}))
    out = []
    for _, cid, ev in sorted(eligible, key=lambda z: (-z[0], z[1])):
        if all(len(ev & other) / max(1, len(ev | other)) < .50 for _, other in out):
            out.append((cid, ev))
        if len(out) == count:
            break
    return [cid for cid, _ in out]


def preflight():
    assert not FREEZE.exists()
    from types import SimpleNamespace
    parent_group = dict(id='B1', role37='B')
    filtered_state = dict(groups=[parent_group], pending=[], trace=[],
                          bank=dict(budget=800000, events=[dict(side='BUY', gid='A1', lots=1, price=20)]))
    with schedule(PAIR, 'adverse', L.settings(REG[FIXED[0]])):
        assert H.quota_cap(SimpleNamespace(minute=[850]), 0, filtered_state, {}, 250000, parent_group) == 250000
    prior = [f'2025-01-{n:02d}' for n in range(1, 12)]
    now = '2025-01-13'
    source = FIXED[0]
    raw = {source: {arm: {d: (10., True, [(d, 240, 1)]) for d in [*prior, now]} for arm in ORDINARY}}
    paired = {source: {arm: {d: 5. for d in [*prior, now]} for arm in ORDINARY}}
    selected = choose(now, prior, raw, paired, 1)
    assert selected == [source]
    for arm in ORDINARY:
        raw[source][arm][now] = (-10000., False, [])
        paired[source][arm][now] = -10000.
    assert choose(now, prior, raw, paired, 1) == selected
    verified = {}
    for u, b in Run.books().items():
        checked = found = False
        for t in b:
            archived = refs()[u]['B']['days']['adverse'][t.day]
            if not checked and archived['groups']:
                d = day(t, REFERENCE, [], 'adverse')
                assert d['net'] == archived['net']
                assert [{k:v for k,v in e.items() if k not in ('role', 'j')} for e in d['orders']] == [
                    {k:v for k,v in e.items() if k != 'j'} for e in archived['bank']['events']]
                checked = True
            if not found and auxiliary_plan(u, t.day, FIXED[0]):
                z = day(t, PAIR, FIXED[:1], 'ordinary')
                part = day(t, PAIR, FIXED[:1], 'ordinary', stop_at=305)
                state = E.decode(E.encode(part['state']))
                resumed = day(t, PAIR, FIXED[:1], 'ordinary', state=state)
                assert z == resumed
                found = True
            if checked and found:
                break
        verified[u] = dict(B_sample_parity=checked, scheduler_restart=found)
    R.atomic(FREEZE, R.clean(dict(source=R.sha(HERE / 'portfolio37.py'),
             plan=R.sha(HERE / 'PORTFOLIO_PLAN.md'),
             indexes={n: R.sha(HERE / n) for n in (*RAW_INDEXES[:-1], 'residual-freeze.json')},
             parent=R.sha(HERE / 'freeze.json'), sources=sorted(REG), tests=verified, future_payoff_perturbation='PASS',
             parent_add_with_prior_auxiliary_fill='PASS',
             controls=[asdict(c) for c in cases()])))


def paired_panel(b, raw, u):
    out = {}
    base = refs()[u]['B']['days']
    for cid in raw:
        out[cid] = {arm: {} for arm in ORDINARY}
        for t in b:
            if not auxiliary_plan(u, t.day, cid):
                continue
            for arm in ORDINARY:
                d = day(t, PAIR, [cid], arm)
                out[cid][arm][t.day] = round(d['net'] - base[arm][t.day]['net'], 2)
    return out


def wallet(rows):
    total = swept = peak = worst = 0.
    for d in rows:
        worst = max(worst, peak - total - min(0, d['marked_worst']))
        total = round(total + d['net'], 2)
        peak = max(total, peak)
        swept = max(swept, math.floor(max(total, 0) * 50 + 1e-8) / 100)
    return dict(net=total, swept=swept, cash=round(30000 + total - swept, 2),
                marked_drawdown=round(worst, 2), halts=sum(d['budget'] == 0 for d in rows))


def continuous(b, case, selections, arm, ctl):
    saved = []
    setting = P.F.settings(L.B)
    if ctl == 'LEGACY':
        setting['r29'].pop('risk29', None)
    risk = R.OLD29.K.new_state()
    Pn = peak = swept = 0.
    carry = False
    for t in b:
        cash = round(30000 + Pn - swept, 2)
        budget = 0 if carry else Books.allowance(setting, ctl, round(cash * 100), peak - Pn, risk) / 100
        d = day(t, case, selections[t.day], arm, ctl, cash, budget)
        saved.append(d)
        Pn = round(Pn + d['net'], 2)
        peak = max(peak, Pn)
        swept = max(swept, math.floor(max(Pn, 0) * 50 + 1e-8) / 100)
        carry = carry or d['unresolved'] > 0
    return saved


def score():
    z = R.read(FREEZE)
    for n, h in {'portfolio37.py':z['source'], 'PORTFOLIO_PLAN.md':z['plan'], 'freeze.json':z['parent'], **z['indexes']}.items():
        assert R.sha(HERE / n) == h, n
    assert z['sources'] == sorted(REG) and z['controls'] == R.clean([asdict(c) for c in cases()])
    assert not R.git('status', '--porcelain', '--', *(str(HERE / n) for n in ('portfolio37.py', FREEZE.name, 'PORTFOLIO_PLAN.md')))
    assert Run.evidence() == R.read(HERE / 'phase0.json')['coverage']
    actual_indexes = {n: R.sha(HERE / n) for n in RAW_INDEXES}
    DEST.mkdir(exist_ok=False)
    R.atomic(DEST / 'inputs.json', actual_indexes)
    results = {}
    prior_books = standalone()
    for u, b in Run.books().items():
        raw = prior_books[u]
        pairs = paired_panel(b, raw, u)
        R.atomic(DEST / f'{u}-pair-inputs.json.gz', R.clean(pairs))
        for c in cases():
            previous, selections = [], {}
            for t in b:
                if c.policy == 'FIXED_PROFILE':
                    aux = FIXED[:c.count]
                elif c.policy in ('PRIOR', 'PRIOR_ONLY_SELECTOR'):
                    aux = choose(t.day, previous, raw, pairs, c.count)
                else:
                    aux = []
                selections[t.day] = aux
                previous.append(t.day)
            path = DEST / f'{u}-{c.id.replace(":", "-")}.json.gz'
            arms, stats = {}, {}
            for arm in L.SCENARIOS:
                rows = [day(t, c, selections[t.day], arm) for t in b]
                arms[arm] = dict(rows=rows)
                stats[arm] = dict(**Verify.series(rows))
                if arm in ORDINARY:
                    archived = refs()[u]['B']['days'][arm]
                    current = []
                    for row in rows:
                        prev = archived[row['day']]
                        if not prev['bank']['events']:
                            continue
                        expected = [(e['side'], e['decision_i'], e['i'], e['price'], e['lots']) for e in prev['bank']['events']]
                        got = [(e['side'], e['decision_i'], e['i'], e['price'], e['lots']) for e in row['orders'] if e['role'] == 'B']
                        if expected != got:
                            current.append(dict(day=row['day'], baseline=prev['net'], absent=not got,
                                                expected=expected, actual=got))
                    stats[arm]['changed_B_dates'] = current
                if arm in ('ordinary', 'adverse', 'catastrophe'):
                    for ctl in Books.CONTROLLERS:
                        v = continuous(b, c, selections, arm, ctl)
                        arms[arm][ctl] = v
                        stats[arm][ctl] = wallet(v)
            R.atomic(path, R.clean(dict(selections=selections, arms=arms)))
            results[f'{u}|{c.id}'] = dict(file=path.name, sha256=R.sha(path), arms=stats,
                days_with_aux=sum(bool(a) for a in selections.values()),
                selections=dict(Counter(a for seq in selections.values() for a in seq)))
            print('Portfolio', u, c.id, flush=True)
    R.atomic(HERE / 'portfolio-results.json', R.clean(results))
    assert actual_indexes == {n: R.sha(HERE / n) for n in RAW_INDEXES}


if __name__ == '__main__':
    {'preflight': preflight, 'score': score}[sys.argv[1]]()
