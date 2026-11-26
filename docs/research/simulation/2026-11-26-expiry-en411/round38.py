"""Finite offline B-policy challenges. Ancestors are immutable; hooks restore on all exits."""
from collections import Counter
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass, asdict, replace
from pathlib import Path
import itertools
import math
import sys
from unittest.mock import patch

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PREV = HERE.with_name('2026-11-26-expiry-en381')
sys.dont_write_bytecode = True
sys.path.insert(0, str(PREV))
import replay37 as L
import run37 as Run
import book37 as Book

R, P, E, H = L.R, L.P, L.E, L.H
read, atomic, sha, clean, git = R.read, R.atomic, R.sha, R.clean, R.git
LOCAL = HERE / '_local'
ARMS = L.SCENARIOS
CTLS = ('PRIMARY', 'AUTHORIZED10')


@dataclass(frozen=True)
class Case:
    id: str
    family: int
    x: dict


def registry():
    specs = {
        411: ('gate', (.55, .65), 'chase', (.005, .015)),
        412: ('cap', (3500, 5000), 'fee_hurdle', (.03, .05)),
        413: ('age', (1, 2), 'damage', (0., .5)),
        414: ('age', (3, 5), 'debt', (.15, .30)),
        415: ('extra', (4, 8), 'efficiency', (.4, .6)),
        416: ('gain', (.5, 1.), 'extra', (4, 8)),
        417: ('extreme', (3, 5), 'lock', (15, 30)),
        418: ('window', (60, 120), 'penalty', (0., .5)),
        419: ('floor', (20000, 22000), 'throttle', (2000, 4000)),
    }
    out = {'B': Case('B', 0, {})}
    for f, (a, aa, b, bb) in specs.items():
        for n, (u, v) in enumerate(itertools.product(aa, bb), 1):
            cid = f'EN{f}:{n:04}'
            out[cid] = Case(cid, f, {a: u, b: v})
    out.update({f'EN420:{n:04}': Case(f'EN420:{n:04}', 420, {'profile': q})
                for n, q in enumerate(('AGE_DAMAGE', 'FEE_TAIL_THROTTLE', 'PRIOR60', 'PRIOR120'), 1)})
    for cap in (3500, 5000):
        cid = f'CTL:FIXED:{cap}'
        out[cid] = Case(cid, -1, {'cap': cap})
    return out


REG = registry()


def actions(c):
    if c.family != 420:
        return {c.family: c.x}
    if c.x['profile'] == 'AGE_DAMAGE':
        return {413: {'age': 1, 'damage': .5}, 414: {'age': 3, 'debt': .15}}
    if c.x['profile'] == 'FEE_TAIL_THROTTLE':
        return {412: {'cap': 3500, 'fee_hurdle': .03}, 416: {'gain': 1., 'extra': 4},
                419: {'floor': 22000, 'throttle': 2000}}
    raise ValueError('PRIOR profile must resolve to an actual earlier-only case before replay')


def settings(c, cap_override=None):
    s = P.F.settings(L.B)
    a = actions(c)
    if 411 in a:
        s['entry22']['b'] = a[411]['gate']
        s['limit26']['cap'] = a[411]['chase']
    if -1 in a:
        s['initial_cap'] = a[-1]['cap']
        s.pop('r25', None)
        s.get('r29', {}).pop('add29', None)
        s['add'] = False
    if cap_override is not None:
        s['initial_cap'] = cap_override
    return s


def contiguous(t, i, w):
    return i >= w and t.minute[i] - t.minute[i-w] == w


def joint(t, i, d, w):
    if not contiguous(t, i, w):
        return False
    v = [t.close[i], t.close[i-w], t.f[i, 3], t.f[i-w, 3]]
    return bool(np.isfinite(v).all() and d*(v[0]-v[1]) > 0 and d*(v[2]-v[3]) > 0)


def efficiency(t, i, w):
    if not contiguous(t, i, w):
        return None
    out = []
    for s in (t.close, t.f[:, 3]):
        v = s[i-w:i+1]
        if not np.isfinite(v).all():
            return None
        p = np.abs(np.diff(v)).sum()
        out.append(abs(v[-1]-v[0])/p if p else 0.)
    return float(min(out))


def lag_noise(t, i):
    if not contiguous(t, i-1, 20):
        return None
    v = t.close[i-21:i]
    if not np.isfinite(v).all():
        return None
    s = float(np.sqrt(np.mean(np.diff(v)**2)))
    return s if s > 0 else None


def log(st, i, event, **data):
    st['trace'].append(dict(i=int(i), event=event, **data))


def fee_cap(t, i, st, p, s, cap, x):
    sp = R.L4.spec_of(t)
    if 'j' not in p:
        return cap
    j = p['j']
    ask = R.L4.ask_of(float(t.q[i, j, 3]))
    if not np.isfinite(ask) or ask <= 0:
        return cap
    bank = st['bank']
    n = E.R.fit(sp, p['limit'], min(cap, E.R.room(bank), E.R.free(bank)), E.R.free(bank))
    if n < 1:
        return cap
    cost = R.L4.fee(sp, ask, n*sp.lot, True)+R.L4.fee(sp, ask, n*sp.lot, False)
    ratio = cost/(ask*n*sp.lot)
    extra = E.R.reserve(sp, p['limit'], n+1)
    allowed = min(E.R.paise(x['cap']), extra) if ratio >= x['fee_hurdle'] else cap
    # A fee test is not a directional forecast. Risk/cash/capacity are still checked by submit/fill.
    log(st, i, 'FEE_CAP38', base_lots=int(n), fee_ratio=float(ratio), cap=int(allowed), base_cap=int(cap))
    return max(cap, allowed)


@contextmanager
def hooks(c):
    a = actions(c)
    old = {n: getattr(H, n) for n in ('buy_ready', 'plan_cap', 'native_decide', 'after', 'closed', 'candidate')}

    def buy_ready(t, i, st, o):
        if 413 in a and not o['add']:
            x = a[413]; origin = o['decided']; d = o['plan']['d']
            age = float(t.minute[i]-t.minute[origin])
            s = lag_noise(t, origin)
            # At bar arrival only its OPEN is known. Using the arrival CLOSE here would look ahead.
            x_open, f_open = float(t.x[i, 0]), float(t.f[i, 0])
            damage = bool(s is not None and np.isfinite([x_open, f_open, t.close[origin], t.f[origin, 3]]).all()
                          and d*(x_open-t.close[origin]) < -x['damage']*s
                          and d*(f_open-t.f[origin, 3]) < 0)
            drop = age > x['age'] or damage
            log(st, i, 'AGE_CHECK38', age=age, max_age=x['age'], damage=damage, drop=drop, origin=origin,
                side=d, x_open=x_open, f_open=f_open, sigma=s)
            if drop:
                return 'DROP'
        return old['buy_ready'](t, i, st, o)

    def plan_cap(t, i, st, p, cap):
        cap = old['plan_cap'](t, i, st, p, cap)
        if 412 in a:
            # Contract chosen using the original cap before quantity adjustment.
            if 'j' not in p:
                bank = st['bank']
                room = min(250000, E.R.room(bank), E.R.free(bank))
                q = E.G.pick(t, i, p, st['settings'].get('pick22', 'ORIGINAL'), room/100, E.R.free(bank)/100)
                if q is not None:
                    p = dict(p, **q)
            return fee_cap(t, i, st, p, st['settings'], cap, a[412])
        return cap

    def native_decide(t, i, st, g, bids, default):
        state = g.get('extension38') or g.get('tail38')
        if state is not None:
            opened = sum(p['open'] for p in g['positions'])
            p = g['anchor']; bid = bids.get(p['j'])
            now = float(t.minute[i])
            if now >= min(914, g['r'].flat, g['entry_minute']+40, state['deadline']):
                return 'BOUNDED_END38', opened
            if bid is not None:
                why, _ = E.M16.safety(R.L4.spec_of(t), t, i, p, g['r'], bid, t.q[i,p['j']], True)
                if why:
                    return why, opened
            if all(p['j'] in bids for p in g['positions'] if p['open']):
                net = E.I.net(R.L4.spec_of(t), g, bids)
                if net < state['floor']:
                    return 'BOUNDED_FLOOR38', opened
            return None, opened
        why, qty = old['native_decide'](t, i, st, g, bids, default)
        if 415 in a and why in ('TIME', 'LEASE_END15') and not g.get('extended_once38'):
            x = a[415]
            have = all(p['j'] in bids for p in g['positions'] if p['open'])
            net = E.I.net(R.L4.spec_of(t), g, bids) if have else None
            er = efficiency(t, i, 3)
            permit = net is not None and net > .25*g['R'] and er is not None and er >= x['efficiency'] and joint(t,i,g['d'],3)
            log(st, i, 'EXTEND_CHECK38', gid=g['id'], permit=bool(permit), net=net, er=er,
                threshold=x['efficiency'], side=g['d'], R=g['R'], origin_reason=why)
            if permit:
                g['extended_once38'] = True
                g['extension38'] = dict(deadline=float(t.minute[i])+x['extra'], floor=max(.25*net, g['anchor'].get('floor15',0)))
                return None, qty
        return why, qty

    def after(t, i, st, g, bids, why, qty):
        if not g.get('tail38'):
            why, qty = old['after'](t, i, st, g, bids, why, qty)
        if g['sell'] is not None or not all(p['j'] in bids for p in g['positions'] if p['open']):
            return why, qty
        net = E.I.net(R.L4.spec_of(t), g, bids)
        opened = sum(p['open'] for p in g['positions'])
        if 414 in a and why is None:
            x = a[414]; k = g['anchor']['decision_i']; d = g['d']; now = float(t.minute[i])
            if now-g['entry_minute'] >= x['age'] and contiguous(t,i,1):
                levels = [t.close[k], t.f[k,3], t.close[i], t.f[i,3], t.close[i-1], t.f[i-1,3]]
                reversal = bool(np.isfinite(levels).all() and all(d*(t.close[z]-t.close[k])<0 and d*(t.f[z,3]-t.f[k,3])<0 for z in (i-1,i)))
                hit = reversal and joint(t,i,-d,3) and net <= -x['debt']*g['R']
                log(st, i, 'DAMAGE_CHECK38', gid=g['id'], hit=bool(hit), reversal=reversal,
                    opposing=joint(t,i,-d,3), net=net, debt=x['debt'], R=g['R'], origin=k, side=d)
                if hit:
                    return 'EARLY_DAMAGE38', opened
        if 416 in a and why in ('TARGET', 'TIME', 'LEASE_END15', 'BANK_ALL29', 'HOLD_VALUE29') and qty == opened and opened >= 2 and not g.get('tail38'):
            x = a[416]
            if net >= x['gain']*g['R']:
                g['tail38'] = dict(deadline=float(t.minute[i])+x['extra'], floor=.25*net)
                g['failed_add'] = True
                log(st, i, 'TAIL_BANK38', gid=g['id'], net=net, R=g['R'], lots=opened, gain=x['gain'], reason=why,
                    deadline=g['tail38']['deadline'], floor=g['tail38']['floor'])
                return 'TAIL_BANK38', opened-1
        return why, qty

    def closed(t, i, st, g):
        old['closed'](t, i, st, g)
        if 417 not in a:
            return
        x = a[417]
        events = [e for e in st['bank']['events'] if e['gid'] == g['id']]
        net = sum((e['premium'] if e['side']=='SELL' else -e['premium'])-e['fees'] for e in events)/100
        k = g['anchor']['decision_i']; w = x['extreme']; d = g['d']
        if net < 0 and contiguous(t,k,w) and np.isfinite(t.close[k-w:k+1]).all():
            st['failed38'] = dict(side=d, level=float(max(d*t.close[k-w:k+1])), until=float(t.minute[i])+x['lock'])
            log(st, i, 'LOCK38', **st['failed38'])

    def candidate(t, i, st, pm):
        p = old['candidate'](t, i, st, pm)
        z = st.get('failed38')
        if 417 in a and p is not None and z is not None:
            unlocked = p['d'] != z['side'] or t.minute[i] >= z['until'] or np.isfinite(t.close[i]) and z['side']*t.close[i] > z['level']
            log(st, i, 'LOCK_CHECK38', permit=bool(unlocked), side=p['d'], **{'lock_'+k:v for k,v in z.items()})
            if not unlocked:
                return None
        return p

    # Tail sales are partial; an urgent original exit may widen a pending sale.
    with patch.object(E, 'PARTIAL', E.PARTIAL+('TAIL_BANK38',)):
        try:
            for name, callback in dict(buy_ready=buy_ready, plan_cap=plan_cap, native_decide=native_decide,
                                       after=after, closed=closed, candidate=candidate).items():
                setattr(H,name,callback)
            yield
        finally:
            for name, callback in old.items():
                setattr(H,name,callback)


def row(t, d):
    if not d['complete']:
        return d
    ps = {p['pid']:p for g in d['groups'] for p in g['positions']}
    orders = [dict(e, j=ps[e['pid']]['j'], contract=t.symbols[ps[e['pid']]['j']]) for e in d['bank']['events']]
    return dict(day=t.day, net=d['net'], marked_worst=d['marked_worst'], unresolved=d['unresolved'],
                writeoff=d['assumed_writeoff'], opening=d['bank']['opening'], cash=d['bank']['cash'],
                commitment=d['bank']['max_committed'], budget=d['bank']['budget'], orders=orders,
                trace=[e for e in d['trace'] if e['event'].endswith('38') or e['event']=='EXIT_INTENT'])


def replay(t, c, arm='ordinary', cash=30000, budget=10000, cap_override=None, state=None, stop_at=None, injected=None):
    s = settings(c, cap_override)
    scenario, kw = ARMS[arm]; kw = dict(kw)
    if 'spread' in kw:
        s['spread27'] = kw.pop('spread')
    # Higher quantity must not silently move to a different entry contract.
    pick = E.G.pick
    def fixed_pick(t, i, raw, mode, cap, cash, one=False):
        return pick(t,i,raw,mode,min(2500,cap),cash,one)
    config = L.B if c.id=='B' else replace(L.B,id=c.id)
    with hooks(c), patch.object(E.G,'pick',fixed_pick):
        with P.scope(t,s,config):
            # Source cache key includes effective settings identity through config.id.
            pm = P.S.planmap(t,config,s,2500) if injected is None else deepcopy(injected)
            d = E.run(t,s,P.F.signature(s),config.id,scenario,cash,budget,state=state,stop_at=stop_at,
                      planmap=pm,**kw)
    return d, row(t,d)


def allowance(c, ctl, cash, drawdown, state):
    s = settings(c)
    allowed = Book.allowance(s,ctl,round(cash*100),drawdown,state)/100
    x = actions(c).get(419)
    if x:
        floor = x['floor'] + .25*max(0,(state.get('peak_cash') or round(cash*100))/100-30000)
        allowed = min(allowed,max(0,cash-floor))
        if drawdown >= x['throttle']:
            allowed *= .5
    return math.floor(max(0,allowed)*100+1e-6)/100


def prior_cap(c, history):
    if 418 not in actions(c):
        return None
    x=actions(c)[418]; prior=history[-x['window']:]
    funded=[v for v in prior if v[2]]
    if len(funded)<6:
        return 2500
    edges=[min(v[0],v[1]) for v in funded]
    value=float(np.mean(edges)-x['penalty']*np.std(edges,ddof=1))
    return 3500 if value>0 else 1250


def metrics(rows):
    net=[d['net'] for d in rows]; top=sorted(net,reverse=True)
    years={y:round(sum(d['net'] for d in rows if d['day'].startswith(y)),2) for y in sorted({d['day'][:4] for d in rows})}
    fees=sum(e['fees'] for d in rows for e in d['orders'])/100
    n=max(1,math.ceil(len(rows)*.1))
    return dict(net=round(sum(net),2), fees=round(fees,2), gross=round(sum(net)+fees,2), years=years,
                funded=sum(any(e['side']=='BUY' for e in d['orders']) for d in rows), won=sum(v>0 for v in net),
                lost=sum(v<0 for v in net), worst=min(net,default=0), expected_shortfall=round(sum(sorted(net)[:n])/n,2),
                without_best2=round(sum(top[2:]),2), without_best5=round(sum(top[5:]),2),
                unresolved=sum(d['unresolved'] for d in rows),
                orders=sum(len(d['orders']) for d in rows),
                activations=dict(Counter(e['event'] for d in rows for e in d['trace'] if e['event'].endswith('38'))))


def simulate(book,c,arm,ctl=None,reference=None,selections=None):
    total=peak=swept=worst=0.; state=R.OLD29.K.new_state(); carry=False; rows=[]
    history=[]
    for n,t in enumerate(book):
        effective=REG[selections[n]] if selections else c
        cash=round(30000+total-swept,2) if ctl else 30000
        budget=0 if carry else allowance(effective,ctl,cash,peak-total,state) if ctl else R.OLD29.budget0(settings(effective))
        cap=prior_cap(effective,history)
        _,d=replay(t,effective,arm,cash,budget,cap)
        d.update(effective_case=effective.id, initial_cap=cap or settings(effective)['initial_cap'], selected_by=c.id)
        rows.append(d)
        if reference:
            a,b=reference['ordinary'][n],reference['adverse'][n]
            assert a['day']==b['day']==t.day
            history.append((a['net'],b['net'],bool(a['orders'] or b['orders'])))
        if ctl:
            carry=carry or bool(d['unresolved'])
            worst=max(worst,peak-total-min(0,d['marked_worst']))
            total=round(total+d['net'],2);peak=max(peak,total)
            swept=max(swept,math.floor(max(0,total)*50+1e-8)/100)
    stats=metrics(rows)
    if ctl:
        stats.update(cash=round(30000+total-swept,2),vault=swept,marked_drawdown=round(worst,2),
                     zero_budget_dates=sum(d['budget']==0 for d in rows))
    return rows,stats
