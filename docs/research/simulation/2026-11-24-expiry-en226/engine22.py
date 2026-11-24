"""Round-22 campaign replay: a hooked copy of engine21 (itself a hooked copy of engine20 / engine18).

With every round-22 key OFF this module reproduces engine21 exactly (checked against the archived
round-21 ledgers before the freeze). Round-22 hooks, each inert unless its settings key is present:
  entry22 (plans22.planmap)    new causal admission streams in place of data18's cached plan list
  pick22                       contract chosen at the decision bar against the declared cap and actual room
                               (ORIGINAL data18 picker, NEAREST_ATM, COST, RESPONSE, RANDOM)
  exit22 (plan or settings)    HORIZON (safety + fixed age), SWING (safety + midpoint / next opposite
                               directional change + 12-minute cap), HOLD (safety + causal hold-value model)
  addsize22                    EN235 context-weighted addition cap (persistence, fixed, random)
  stream22                     EN238 reserved parent slot and commitment for a second admission stream
Round-21 hooks, each inert unless its settings key is present:
  add_delay (run_day)          separate one-bar delay of initial orders and of additions (delay arms)
  unit21                       addition permission measured in premium return or futures noise units (EN217)
  rescue21                     one revalidated rescue of a rejected initial order (EN213)
  thesis21                     add-tranche exit needing premium loss AND adverse underlying move (EN214)
  bank21                       EARLY-sleeve banking at a net arm with a confirmed partial runner (EN215)
  tail21                       added tranches keep their own short horizon after the core banks (EN216)
  floor21                      earned-profit floor after a small fee-inclusive gain (EN221)
  chase21                      initial-order limit tolerance above the decision ask (EN223)
  target21                     EARLY-sleeve premium target multiple (EN224)
Round-20 hooks, each inert unless its settings key is present:
  initial_lots20 / add_lots20  whole-lot sizing of the initial and added orders (EN205)
  add_contract ATM/ATM_BEYOND  contract of an added tranche at the decision minute (EN206)
  cutoff20                     latest add time and minimum time before hard flat (EN207)
  chase20 / retry20            add chase limit; HOLD1 / REPRICE1 retry of a rejected add (EN208)
  cost20                       post-add cost cushion above the armed campaign net floor (EN203)
  tranche20                    separate fee-inclusive loss exit for an added tranche (EN204)
  agg20                        ratcheting aggregate campaign profit floor (EN209)
Diagnostics (entry affordability, cutoff-blocked additions) go to diag20 and never alter decisions.
"""
from copy import deepcopy
from dataclasses import replace, asdict, is_dataclass
import json, math
import numpy as np
from round20 import L4, X, A
import risk17 as R
import families22 as F
import signals22 as G
import data18 as D
import inventory17 as I
import manage18 as M
from round21 import M as M16


def encode(state):
    def f(v):
        if is_dataclass(v): return {'__rule17__': asdict(v)}
        if isinstance(v, np.generic): return f(v.item())
        if isinstance(v, float) and not math.isfinite(v): return {'__float17__': 'nan' if math.isnan(v) else 'inf' if v > 0 else '-inf'}
        if isinstance(v, tuple): return {'__tuple17__': [f(x) for x in v]}
        if isinstance(v, dict): return {k: f(x) for k, x in v.items()}
        if isinstance(v, list): return [f(x) for x in v]
        return v
    return json.dumps(f(state), sort_keys=True, separators=(',', ':'), allow_nan=False)


def decode(text):
    def f(v):
        if isinstance(v, dict):
            if '__rule17__' in v: return X.E.restored_rule(v['__rule17__'])
            if '__float17__' in v: return float(v['__float17__'])
            if '__tuple17__' in v: return tuple(f(x) for x in v['__tuple17__'])
            return {k: f(x) for k, x in v.items()}
        if isinstance(v, list): return [f(x) for x in v]
        return v
    s = f(json.loads(text))
    for g in s['groups']: g['anchor'] = next(p for p in g['positions'] if p['pid'] == g['anchor']['pid'])
    return s


def diag(st, **kw):
    if st['settings'].get('_v20'): st.setdefault('diag20', []).append(kw)


def diag21(st, **kw):
    if st['settings'].get('_v21'): st.setdefault('diag21', []).append(kw)


def diag22(st, **kw):
    if st['settings'].get('_v22'): st.setdefault('diag22', []).append(kw)


LEASE_X = dict(progress_window=3, renewal_minutes=8, proof='JOINT')   # the central 3/8 JOINT lease
PARTIAL = ('TRANCHE_STOP20', 'THESIS_STOP21')                          # tranche-only sales a parent exit may widen


def noise20(series, t, k):
    """RMS of the 20 completed one-minute changes ending at bar k (contiguous minutes only), else None."""
    a = D.at(t, k, 20)
    if a is None: return None
    v = np.asarray(series[a:k + 1], dtype=float)
    if len(v) != 21 or not np.isfinite(v).all(): return None
    r = float(np.sqrt(np.mean(np.diff(v) ** 2)))
    return r if r > 0 else None


def open_group(t, i, st, order, n, px):
    parent = order['plan']['parent']; p = I.make(t, i, order['plan'], px, n, parent, order['gid'], 0, order['room'])
    p['risk0_14'] = R.rupees(R.reserve(L4.spec_of(t), px, n))
    g = dict(id=order['gid'], cid=order['cid'], d=order['plan']['d'], r=order['plan']['r'], settings=deepcopy(order['settings']),
             positions=[p], anchor=p, R=p['risk0_14'], entry=px, entry_minute=float(t.minute[i] - 1), original_lots=n,
             original_buy_fee=L4.fee(L4.spec_of(t), px, n * L4.spec_of(t).lot, True), history=[], mechanisms=[], peak_net=-p['reserve'],
             sell=None, closed_i=None, adds=0, failed_add=False, force_lease=order.get('wing', False))
    s = order['settings']
    if s.get('_v21'):
        u = s.get('unit21')
        if u and u['kind'] == 'FUTURES':
            nz = noise20(t.f[:, 3], t, order['decided']); f0 = float(t.f[i, 0])
            g['fut21'] = dict(f0=f0, noise=nz) if nz is not None and np.isfinite(f0) else None
        if s.get('target21') is not None and order['plan']['meta'].get('sleeve15') == 'EARLY': M.mark(g, i, 'TARGET21', target=s['target21'])
        if s.get('chase21') is not None: M.mark(g, i, 'CHASE21', limit=order['plan']['limit'])
        if order.get('rescue'): M.mark(g, i, 'RESCUE_FILLED21', **order['plan']['meta']['rescue21'])
    if s.get('_v22'):
        pl = order['plan']; x = pl.get('exit22') or s.get('exit22')
        if x: g['exit22'] = deepcopy(x); M.mark(g, i, 'EXIT_POLICY22', policy=x['kind'])
        if pl.get('stream22'): g['stream22'] = pl['stream22']
        if pl['meta'].get('pick22'): M.mark(g, i, 'PICK22', mode=pl['meta']['pick22'], j=int(pl['j']))
    st['groups'].append(g); return g, p


def prior_capacity(t, i, j, settings):
    share = settings.get('prior_participation')
    if share is None: return math.inf
    W = settings.get('prior_minutes', 1); k = D.at(t, i, W - 1)
    if k is None: return 0
    v = t.q[k:i + 1, j, 4]
    return int(min(v) * share) // L4.spec_of(t).lot if np.isfinite(v).all() else 0


# ------------------------------------------------------------------ round-20 helpers
def cutoffs(r, s):
    c = s.get('cutoff20')
    if not c: return dict(ENTRY_END=r.end, CLOCK_1455=895, FLAT_MINUS_4=r.flat - 4)
    return dict(LATEST=c['latest'], FLAT_MINUS_REMAINING=r.flat - c['remaining'])


def add_cutoff(r, s): return min(cutoffs(r, s).values())


def shifted(t, i, j, d, contract):
    if contract not in ('ATM', 'ATM_BEYOND'): return D.shifted(t, i, j, d, contract)
    if not np.isfinite(t.close[i]): return None
    sp = L4.spec_of(t); K = round(t.close[i] / sp.step) * sp.step + (d * sp.step if contract == 'ATM_BEYOND' else 0)
    js = np.flatnonzero((t.strikes == K) & (t.kinds == d))
    return int(js[0]) if len(js) == 1 and D.bid(t, i, int(js[0])) is not None else None


def liq_price(raw, side, basis):
    slip = L4.E.half(raw) * (1 if basis == 'ORDINARY' else 2)
    if basis == 'ADVERSE': slip += max(.05, raw * .01)
    return L4.E.up(raw + slip) if side == 'BUY' else L4.E.down(raw - slip)


def hyp_value(t, i, g, basis, col):
    """Campaign net if every open lot were sold now at the declared basis from bar column col (3 close, 0 open)."""
    sp = L4.spec_of(t); total = 0.
    for p in g['positions']:
        total += p['net']
        if p['open']:
            raw = t.q[i, p['j'], col]
            if not np.isfinite(raw) or raw <= 0: return None
            px = max(0., liq_price(float(raw), 'SELL', basis))
            total += (px - p['entry']) * p['open'] * sp.lot - L4.fee(sp, px, p['open'] * sp.lot, False)
    return total


def floor_ref(g):
    """Highest ARMED campaign net floor; break-even (0) when none is armed (registered reference)."""
    out = [0.]
    a = g['anchor']
    if a.get('lease15') and g['settings'].get('add'): out.append(float(a.get('floor15', 0)))
    z = g.get('agg20')
    if z and z.get('armed'): out.append(float(z['floor']))
    return max(out)


def cost_lots(t, i, g, j, n, s, buy=None, col=3):
    c = s['cost20']; sp = L4.spec_of(t); V0 = hyp_value(t, i, g, c['basis'], col)
    raw = t.q[i, j, col]
    if V0 is None or not np.isfinite(raw) or raw <= 0: return 0
    sell = max(0., liq_price(float(raw), 'SELL', c['basis'])); buy = liq_price(float(raw), 'BUY', c['basis']) if buy is None else buy
    need = floor_ref(g) + c['cushion_R'] * g['R']
    for m in range(int(n), 0, -1):
        V = V0 + (sell - buy) * m * sp.lot - L4.fee(sp, buy, m * sp.lot, True) - L4.fee(sp, sell, m * sp.lot, False)
        if V >= need: return m
    return 0


def mark_once(g, i, kind, **kw):
    seen = g.setdefault('seen20', [])
    key = kind + ':' + str(g['adds'])
    if key not in seen: seen.append(key); M.mark(g, i, kind, **kw)


def submit(t, i, st, plan, cap, settings, g=None, wing=False):
    v20 = settings.get('_v20')
    if st['buys'] >= 6 or cap <= 0:
        if v20 and g is None: diag(st, kind='ENTRY_SKIP', i=i, reason='BUYS' if st['buys'] >= 6 else 'NO_BUDGET')
        return False
    sp = L4.spec_of(t); b = st['bank']; j = plan['j']; ask = L4.ask_of(float(t.q[i, j, 3])) if D.bid(t, i, j) is not None else math.inf
    limit = plan.get('limit', 0.)
    if not np.isfinite(ask) or limit < ask:
        if v20 and g is None: diag(st, kind='ENTRY_SKIP', i=i, reason='LIMIT')
        return False
    room = min(int(cap), R.room(b), R.free(b)); lotcap = 1 if settings['lot_cap'] == 'ONE' else 3 if settings['lot_cap'] == 'THREE' else 100000
    if g is None and settings.get('initial_lots20') == 'ONE': lotcap = 1
    if g is not None and settings.get('add_lots20') == 'ONE': lotcap = 1
    if g is not None and settings.get('add_lots20') == 'HALF_UP': lotcap = min(lotcap, math.ceil(g['original_lots'] / 2))
    n0 = R.fit(sp, limit, room, R.free(b), lotcap)
    n = min(n0, int(t.q[i, j, 4] * settings.get('participation', .2)) // sp.lot, int(min(prior_capacity(t, i, j, settings), 100000)))
    if n and settings.get('spend_match'):
        oldj = plan['original_j17']; oldlimit = plan['original_limit17']; oldn = R.fit(sp, oldlimit, room, R.free(b), lotcap)
        oldn = min(oldn, int(t.q[i, oldj, 4] * settings.get('participation', .2)) // sp.lot)
        if oldn:
            target = R.reserve(sp, oldlimit, oldn)
            n = min(range(1, n + 1), key=lambda z: (abs(R.reserve(sp, limit, z) - target), z))
    if n and g is not None and settings.get('cost20'):
        m = cost_lots(t, i, g, j, n, settings)
        if m < n: mark_once(g, i, 'COST_SKIP20' if not m else 'COST_REDUCED20', requested=n, allowed=m)
        n = m
    if not n:
        if v20 and g is None: diag(st, kind='ENTRY_SKIP', i=i, reason='UNAFFORDABLE' if not n0 else 'CAPACITY', room=room)
        return False
    reservation = R.reserve(sp, limit, n); R.pending(b, reservation); st['buys'] += 1
    add = g is not None
    cid = g['cid'] if add else st['campaigns']
    gid = g['id'] if add else f'C{cid}' + ('W' if wing else '')
    delay = (st.get('add_delay', st['entry_delay']) if add else st['entry_delay']) + (1 if add and settings.get('late_add') else 0)
    o = dict(plan=deepcopy(plan), decided=i, due=i + 1 + delay, qty=n, reservation=reservation, room=room, settings=deepcopy(settings), gid=gid, cid=cid, add=add, wing=wing)
    st['pending'].append(o); st['trace'].append(dict(i=i, event='BUY_INTENT', gid=gid, j=j, lots=n, add=add, room=room, reservation=reservation))
    if add: g['adds'] += 1; M.mark(g, i, 'ADD_INTENT', stage=g['adds'])
    return True


def process_buys(t, i, st, scenario, used):
    b = st['bank']; sp = L4.spec_of(t); left = []; s = st['settings']
    by = {g['id']: g for g in st['groups']}
    for o in st['pending']:
        g = by.get(o['gid']); core = by.get(f"C{o['cid']}")
        conflict = g is not None and (g['sell'] is not None or g['closed_i'] is not None) or o['wing'] and (core is None or core['sell'] is not None or core['closed_i'] is not None)
        if conflict: R.release(b, o['reservation']); st['trace'].append(dict(i=i, event='BUY_CANCEL_EXIT', gid=o['gid'])); continue
        if i < o['due']: left.append(o); continue
        R.release(b, o['reservation']); plan = o['plan']; cutoff = add_cutoff(plan['r'], s) if o['add'] else plan['r'].end
        n, px = I.execute(t, i, plan['j'], 'BUY', scenario, o['qty'], used, s.get('participation', .2), st['ticks'])
        timely = t.minute[i] - 1 < cutoff and t.minute[i] - 1 < 930
        valid = n and px <= plan['limit'] and timely
        if valid:
            n = min(n, R.fit(sp, px, min(o['room'], R.room(b)), R.free(b)))
        if valid and n and o['add'] and s.get('cost20'):
            m = cost_lots(t, i, g, plan['j'], n, s, buy=px, col=0)
            if m < n: M.mark(g, i, 'COST_FILL_SKIP20' if not m else 'COST_FILL_REDUCED20', requested=n, allowed=m)
            n = m
        if not valid or not n:
            if g:
                retry = s.get('retry20', 'NONE')
                retryable = timely and not (s.get('cost20') and valid)
                if retry == 'HOLD1' and retryable and not o.get('held') and R.room(b) >= o['reservation'] and R.free(b) >= o['reservation']:
                    o = dict(o, held=True, due=i + 1); R.pending(b, o['reservation']); left.append(o)
                    M.mark(g, i, 'HOLD_RETRY20'); st['trace'].append(dict(i=i, event='BUY_HOLD', gid=o['gid'])); continue
                if retry == 'REPRICE1' and retryable and not o.get('repriced'):
                    g['adds'] -= 1; g['reprice20'] = dict(at=i, stage=g['adds'] + 1); M.mark(g, i, 'REPRICE_ALLOWED20')
                    st['trace'].append(dict(i=i, event='BUY_REJECT', gid=o['gid'])); continue
                g['failed_add'] = True
            elif s.get('rescue21') and not o.get('rescue') and o['gid'] not in st.setdefault('rescued21', []):
                st['rescued21'].append(o['gid']); st['rescue21_state'] = dict(rej_i=i, decided=o['decided'], plan=o['plan'], gid=o['gid'])
                diag21(st, kind='RESCUE_OPEN', i=i, gid=o['gid'])
            st['trace'].append(dict(i=i, event='BUY_REJECT', gid=o['gid'])); continue
        if g is None: g, p = open_group(t, i, st, o, n, px); by[g['id']] = g
        else:
            p = L4._open(sp, t, i, plan['r'], plan['j'], n, px, plan['i'], plan['d'], plan['atr'], R.rupees(o['room']), plan['tag'], plan['meta'])
            p.update(pid=f"{g['id']}:{len(g['positions'])}", gid=g['id'], part=len(g['positions']), entry_minute15=float(t.minute[i] - 1), rule11=asdict(plan['r']))
            if s.get('_v20'): p['add_cutoff20'] = cutoff
            if s.get('thesis21'): p['thesis21'] = thesis_ref(t, o['decided'])
            g['positions'].append(p); M.mark(g, i, 'ADD_FILLED', lots=n, **({'retry': 'HOLD'} if o.get('held') else {'retry': 'REPRICE'} if o.get('repriced') else {}))
        R.buy(b, sp, px, n, dict(i=i, decision_i=o['decided'], pid=p['pid'], gid=g['id'], j=p['j'], cid=g['cid']))
        used[plan['j']] = used.get(plan['j'], 0) + n
        st['trace'].append(dict(i=i, event='BUY_FILLED', gid=g['id'], lots=n, price=px, add=o['add']))
    st['pending'] = left


def process_sells(t, i, st, scenario, used):
    for g in st['groups']:
        o = g['sell']
        if o is None or i < o['due'] or t.minute[i] - 1 >= 930: continue
        by = {p['pid']: p for p in g['positions']}
        for part in o['remaining']:
            if not part['qty']: continue
            p = by[part['pid']]; n, px = I.execute(t, i, p['j'], 'SELL', scenario, min(part['qty'], p['open']), used, st['settings'].get('participation', .2), st['ticks'])
            if n:
                I.actual_sell(t, i, st, g, p, n, px, o); used[p['j']] = used.get(p['j'], 0) + n; part['qty'] -= n
        if not any(a['qty'] for a in o['remaining']):
            if o['reason'] == 'BANK_PART17': g.update(banked=True, renew_due=float(t.minute[i]) + 8); M.mark(g, i, 'BANK_FILLED')
            if o['reason'] == 'DAMAGE_TRIM17': g['trimmed'] = True
            if o['reason'] == 'TRANCHE_STOP20': M.mark(g, i, 'TRANCHE_SOLD20')
            if o['reason'] == 'THESIS_STOP21': M.mark(g, i, 'THESIS_SOLD21')
            if o['reason'] == 'BANK21':
                a = g['anchor']; a.update(lease15=True, lease_due15=float(t.minute[i]) + 8, floor15=min(.25 * a['risk0_14'], .5 * g['bank_L21']))
                g['bank21'] = 'RUNNER'; M.mark(g, i, 'BANK_PARTIAL_FILLED21')
            g['sell'] = None
            if not any(p['open'] for p in g['positions']):
                g['closed_i'] = i; st['cooldown'] = float(t.minute[i] - 1) + 5; st['trace'].append(dict(i=i, event='CAMPAIGN_COMPONENT_CLOSED', gid=g['id']))
        else: o['due'] = i + 1


def blocked(t, i, st):
    s = st['settings']; f = s['guard_fraction']
    if not f: return False
    if s['guard_basis'] == 'MARKED': loss = st['mark_peak'] - st.get('decision_mark', 0)
    else:
        loss = 0
        for cid in {g['cid'] for g in st['groups']}:
            gs = [g for g in st['groups'] if g['cid'] == cid]
            if all(g['closed_i'] is not None for g in gs): loss += R.paise(max(0, -sum(I.realized(g) for g in gs)))
    return loss >= f * st['bank']['budget']


def entry_plan(t, i, plan, settings):
    z = deepcopy(plan); sp = L4.spec_of(t); original = z['j']; j = D.shifted(t, i, original, z['d'], settings.get('contract', 'ORIGINAL'))
    if j is None: return None
    z.update(original_j17=original, original_limit17=z['limit'])
    if j != original: z['limit'] = L4.E.down(L4.ask_of(float(t.q[i, j, 3])) * (1 + z['r'].chase))
    z['j'] = j
    if settings.get('add') or settings['mode'] != 'PARENT' or settings.get('wing_cap'):
        z['r'] = replace(z['r'], split=False)
    if settings.get('force_native_split'): z['r'] = replace(z['r'], split=True)
    if settings.get('chase21') is not None: z['limit'] = L4.E.down(L4.ask_of(float(t.q[i, j, 3])) * (1 + settings['chase21']))
    if settings.get('target21') is not None and z['meta'].get('sleeve15') == 'EARLY': z['r'] = replace(z['r'], target=settings['target21'])
    return z


def permission(t, i, st, g, s, stage=None, ignore_cutoff=False):
    """The registered add permission. Returns ((core_net, contract), 'OK') or (None, first failed reason)."""
    p = g['anchor']
    if g['closed_i'] is not None or g['sell'] is not None or g['failed_add']: return None, 'STATE'
    if stage is None:
        if g['adds'] >= 2: return None, 'STATE'
        stage = g['adds'] + 1
    if not ignore_cutoff and t.minute[i] >= add_cutoff(g['r'], s): return None, 'CUTOFF'
    if any(D.bid(t, i, z['j']) is None for z in g['positions'] if z['open']): return None, 'QUOTE'
    L = M.core_net(t, i, g); u = s.get('unit21')
    if g.get('tail21_state') is not None: return None, 'STATE'
    if u is None:
        if L is None or L < stage * s['first_arm_R'] * g['R']: return None, 'GAIN'
    elif u['kind'] == 'PREMIUM':
        bid = D.bid(t, i, p['j'])
        if L is None or L <= 0 or bid is None or bid / g['entry'] - 1 < stage * u['level']: return None, 'GAIN'
    else:
        assert u['kind'] == 'FUTURES'; z = g.get('fut21'); f = t.f[i, 3]
        if z is None: return None, 'NOISE'
        if L is None or L <= 0 or not np.isfinite(f) or g['d'] * (f - z['f0']) < stage * u['level'] * z['noise']: return None, 'GAIN'
    if not s['time_add'] and not M.add_proof(t, i, g, p, s['proof_reads'], s['proof'] == 'PRICE_NET_BREAK'): return None, 'PROOF'
    j = shifted(t, i, p['j'], g['d'], s['add_contract'])
    if j is None: return None, 'CONTRACT'
    return (L, j), 'OK'


def cutoff_diag(t, i, st, g, s):
    stage = g['adds'] + 1; key = f"{g['id']}:{stage}"; seen = st.setdefault('diag20_seen', [])
    if key in seen: return
    ok, _ = permission(t, i, st, g, s, ignore_cutoff=True)
    if ok is None: return
    seen.append(key); c = cutoffs(g['r'], s); low = min(c.values())
    diag(st, kind='CUTOFF_BLOCK', i=i, gid=g['id'], stage=stage, minute=float(t.minute[i]), binding=sorted(k for k, v in c.items() if v == low))


def additions(t, i, st):
    s = st['settings']; sp = L4.spec_of(t)
    if not s.get('add') or blocked(t, i, st) or st['pending']: return
    for g in st['groups']:
        if g.get('stream22') == 'N': continue
        rp = g.get('reprice20')
        if rp is not None and rp['at'] < i:
            g['failed_add'] = True; g['reprice20'] = None; M.mark(g, i, 'REPRICE_LAPSED20'); rp = None
        ok, why = permission(t, i, st, g, s)
        if why == 'CUTOFF' and s.get('_v20'): cutoff_diag(t, i, st, g, s)
        if ok is None:
            if rp is not None: g['failed_add'] = True; g['reprice20'] = None; M.mark(g, i, 'REPRICE_LAPSED20', reason=why)
            continue
        L, j = ok; p = g['anchor']
        cap = s['add_cap']
        if s['gain_fraction'] is not None: cap = min(cap, s['gain_fraction'] * L)
        chase = g['r'].chase if s.get('chase20') is None else s['chase20']
        plan = dict(i=i, d=g['d'], r=replace(g['r'], split=False), meta={}, tag='ADD17', j=j,
                    limit=L4.E.down(L4.ask_of(float(t.q[i, j, 3])) * (1 + chase)), atr=p['dec_atr'], parent=s['parent'])
        if s.get('addsize22'):
            z = s['addsize22']; stage = g['adds'] + 1
            if z['kind'] == 'MATCHED':
                E = None; c0 = G.matched_cap(t, z['W'], z['p'])
                if c0 is None:
                    mark_once(g, i, 'ADD_MATCHED_MISSING22'); continue
                cap = min(cap, c0)
            else:
                E = G.persistence(t, i, g['d'], z['W']) if z['kind'] == 'CONTEXT' else G.random_weight(t, i, z['W'])
                if E is None:
                    mark_once(g, i, 'ADD_CONTEXT_MISSING22'); continue
                cap = min(cap, z['base'] * E ** z['p'])
            b = st['bank']; lotcap = 1 if s['lot_cap'] == 'ONE' else 3 if s['lot_cap'] == 'THREE' else 100000
            if s.get('add_lots20') == 'ONE': lotcap = 1
            n0 = R.fit(sp, plan['limit'], min(R.paise(cap), R.room(b), R.free(b)), R.free(b), lotcap)
            M.mark(g, i, 'ADD_SIZE22', stage=stage, E=None if E is None else round(float(E), 6), cap=round(float(cap), 2), lots=int(n0))
            if not n0:
                g['adds'] += 1; M.mark(g, i, 'ADD_ZERO22', stage=stage); continue
        done = submit(t, i, st, plan, R.paise(cap), s, g=g)
        if rp is not None:
            g['reprice20'] = None
            if done: st['pending'][-1]['repriced'] = True; M.mark(g, i, 'REPRICE_SUBMIT20')
            else: g['failed_add'] = True; M.mark(g, i, 'REPRICE_LAPSED20', reason='SUBMIT')


def revalidate_held(t, i, st):
    s = st['settings']; by = {g['id']: g for g in st['groups']}; keep = []
    for o in st['pending']:
        if o.get('held') and o['add']:
            g = by[o['gid']]; ok, why = permission(t, i, st, g, s, stage=g['adds'])
            if ok is None or D.bid(t, i, o['plan']['j']) is None:
                R.release(st['bank'], o['reservation']); g['failed_add'] = True; M.mark(g, i, 'HOLD_CANCEL20', reason=why)
                st['trace'].append(dict(i=i, event='BUY_CANCEL_PERMISSION', gid=o['gid'])); continue
        keep.append(o)
    st['pending'] = keep


def aggregate_floor(t, i, g, bids, s):
    """EN209: arm at arm_R x original R of fresh campaign net; floor = keep x positive peak; ratchet only."""
    if any(p['j'] not in bids for p in g['positions'] if p['open']): return None
    N = I.net(L4.spec_of(t), g, bids); x = s['agg20']; z = g.get('agg20')
    if z is None:
        if N < x['arm_R'] * g['R']: return None
        z = g['agg20'] = dict(armed=True, peak=N, floor=x['keep'] * N, at=i); M.mark(g, i, 'AGG_ARM20')
    else:
        z['peak'] = max(z['peak'], N); z['floor'] = max(z['floor'], x['keep'] * z['peak'])
    return 'AGG_FLOOR20' if N < z['floor'] else None


def tranche_stop(t, i, g, bids, s):
    """EN204: first added tranche whose fee-inclusive loss reached x of its own reserve for k consecutive minutes."""
    sp = L4.spec_of(t); x = s['tranche20']; now = float(t.minute[i])
    for p in g['positions'][1:]:
        if not p['open']: continue
        bid = bids.get(p['j'])
        if bid is None: p['tstop20'] = 0; p['tstop_at20'] = now; continue
        net = p['net'] + (bid - p['entry']) * p['open'] * sp.lot - L4.fee(sp, bid, p['open'] * sp.lot, False)
        hit = net <= -x['loss_fraction'] * R.rupees(R.reserve(sp, p['entry'], p['lots']))
        p['tstop20'] = p.get('tstop20', 0) + 1 if hit and now - p.get('tstop_at20', now - 1) == 1 else int(hit)
        p['tstop_at20'] = now
        if p['tstop20'] >= x['reads']: return p
    return None


def cancel_group_buys(st, g):
    keep = []
    for o in st['pending']:
        if o['gid'] == g['id'] or o['wing'] and o['cid'] == g['cid']: R.release(st['bank'], o['reservation'])
        else: keep.append(o)
    st['pending'] = keep


# ------------------------------------------------------------------ round-21 helpers
def thesis_ref(t, k):
    """EN214 reference frozen at the add decision bar k: levels and 20-change RMS noise, else None."""
    nf = noise20(t.f[:, 3], t, k); nc = noise20(t.close, t, k)
    if nf is None or nc is None or not np.isfinite([t.f[k, 3], t.close[k]]).all(): return None
    return dict(f0=float(t.f[k, 3]), c0=float(t.close[k]), nf=nf, nc=nc)


def thesis_stop(t, i, g, bids, s):
    """EN214: first added tranche whose own fee-inclusive loss reached x of its reserve AND whose underlying
    thesis failed (futures, and for JOINT also the index, at least one frozen noise unit adverse) for k reads."""
    sp = L4.spec_of(t); x = s['thesis21']; now = float(t.minute[i]); d = g['d']
    for p in g['positions'][1:]:
        if not p['open'] or p.get('thesis21') is None: continue
        z = p['thesis21']; bid = bids.get(p['j']); f = t.f[i, 3]; c = t.close[i]
        if bid is None or not np.isfinite([f, c]).all(): p['th21'] = 0; p['th_at21'] = now; continue
        net = p['net'] + (bid - p['entry']) * p['open'] * sp.lot - L4.fee(sp, bid, p['open'] * sp.lot, False)
        hit = net <= -x['loss_fraction'] * R.rupees(R.reserve(sp, p['entry'], p['lots'])) and d * (f - z['f0']) <= -z['nf']
        if x['invalidation'] == 'JOINT': hit = hit and d * (c - z['c0']) <= -z['nc']
        p['th21'] = p.get('th21', 0) + 1 if hit and now - p.get('th_at21', now - 1) == 1 else int(hit)
        p['th_at21'] = now
        if p['th21'] >= x['reads']: return p
    return None


def own_net(sp, p, bid):
    return p['net'] + (bid - p['entry']) * p['open'] * sp.lot - L4.fee(sp, bid, p['open'] * sp.lot, False)


def tail_proof(t, i, g, p, x):
    """EN216 renewal: positive own net that rose over the last three completed observations (JOINT also
    needs three-minute index and futures progress). No own history three minutes back means no renewal."""
    now = float(t.minute[i]); h = p.get('h21', [])
    if not h or h[-1][0] != now: return False
    old = next((v for m, v in reversed(h) if m == now - 3), None)
    if old is None or not (h[-1][1] > 0 and h[-1][1] > old): return False
    return x['proof'] != 'JOINT' or D.directional(t, i, g['d'], 3)


def tail_exits(t, i, g, bids, s):
    """Retained tranches to sell now, each with its reason (flat, deadline, own native safety, failed proof)."""
    sp = L4.spec_of(t); x = s['tail21']; z = g['tail21_state']; now = float(t.minute[i]); out = []
    for p in g['positions'][1:]:
        if not p['open']: continue
        bid = bids.get(p['j'])
        if now >= g['r'].flat: out.append((p, 'TAIL_FLAT21')); continue
        if bid is None: continue
        if now >= z['deadline']: out.append((p, 'TAIL_DEADLINE21')); continue
        why, _ = M16.safety(sp, t, i, p, g['r'], bid, t.q[i, p['j']], True)
        if why: out.append((p, 'TAIL_SAFETY21')); continue
        if x['proof'] != 'UNCONDITIONAL' and not tail_proof(t, i, g, p, x): out.append((p, 'TAIL_PROOF21'))
    return out


def runner_decide(t, i, g, bids):
    """EN215 runner after the actual partial bank (or KEEP_ALL): the unchanged central 3/8 JOINT lease."""
    p = g['anchor']; r = g['r']; sp = L4.spec_of(t); bid = bids.get(p['j']); now = float(t.minute[i])
    opened = sum(z['open'] for z in g['positions'])
    if all(z['j'] in bids for z in g['positions'] if z['open']): g['peak_net'] = max(g['peak_net'], I.net(sp, g, bids))
    if bid is None: return ('FLAT_TIME', opened) if now >= r.flat else (None, opened)
    why, _ = M16.lease(sp, t, i, p, r, bid, t.q[i, p['j']], LEASE_X)
    return why, opened


def bank_step(t, i, st, g, bids, s):
    """EN215 at the fee-inclusive campaign net arm on the EARLY sleeve: returns (why, qty) or (None, 0)."""
    x = s['bank21']; p = g['anchor']; sp = L4.spec_of(t)
    if g.get('bank21') not in (None, 'WAIT') or p['meta14'].get('sleeve15') != 'EARLY': return None, 0
    if not all(z['j'] in bids for z in g['positions'] if z['open']): return None, 0
    L = I.net(sp, g, bids); opened = sum(z['open'] for z in g['positions']); now = float(t.minute[i])
    if g.get('bank21') is None:
        if L < x['arm_R'] * g['R']: return None, 0
        g['bank21'] = 'WAIT'; g['bank_reads21'] = 0; M.mark(g, i, 'BANK_ARM21', lots=opened)
    if x['mode'] == 'BANK_ALL': g['bank21'] = 'DONE'; return 'BANK_ALL21', opened
    Lp = A.R.E.lab10.liq_net(sp, p, bids[p['j']])
    if not M16.proof(t, i, p, LEASE_X, Lp, 'JOINT'):
        g['bank21'] = 'DONE'; M.mark(g, i, 'BANK_UNCONFIRMED21'); return 'BANK_ALL21', opened
    g['bank_reads21'] += 1
    if g['bank_reads21'] < x['reads']: return None, 0
    if x['mode'] == 'KEEP_ALL':
        p.update(lease15=True, lease_due15=now + 8, floor15=min(.25 * p['risk0_14'], .5 * L)); g['bank21'] = 'RUNNER'
        M.mark(g, i, 'KEEP_RUNNER21'); return None, 0
    if opened == 1:
        g['bank21'] = 'DONE'; M.mark(g, i, 'PARTIAL_UNAVAILABLE21'); return 'BANK_ALL21', opened
    g['bank21'] = 'SELLING'; g['bank_L21'] = L
    return 'BANK21', min(opened - 1, max(1, math.ceil(opened * x['fraction'] - 1e-9)))


def earned_floor(t, i, g, bids, s):
    """EN221: once fresh campaign net reaches arm_R x R, exit everything if it later falls below floor_R x R."""
    if not all(z['j'] in bids for z in g['positions'] if z['open']): return None
    x = s['floor21']; L = I.net(L4.spec_of(t), g, bids)
    if not g.get('floor21_armed'):
        if L >= x['arm_R'] * g['R']: g['floor21_armed'] = True; M.mark(g, i, 'FLOOR_ARM21')
        return None
    return 'EARNED_FLOOR21' if L < x['floor_R'] * g['R'] else None


def rescue_step(t, i, st, s):
    """EN213: at most one revalidated rescue of a rejected initial order. Returns 'SUBMITTED', 'WAIT' or None.

    Valid only inside the parent's entry window, with a fresh contract quote, no index or futures reversal
    since the original decision bar, and the last completed minute still moving in the signal direction
    (both index and futures). A pause may wait while the window allows; a reversal ends the attempt."""
    z = st.get('rescue21_state')
    if z is None: return None
    x = s['rescue21']; plan = z['plan']; r = plan['r']; d = plan['d']; j = plan['j']; k0 = z['decided']

    def end(reason):
        st['rescue21_state'] = None; diag21(st, kind='RESCUE_END', i=i, gid=z['gid'], reason=reason); return None
    if i >= z['rej_i'] + x['window']: return end('WINDOW')
    if i >= t.n - 1 or not t.minute[i] < r.end: return end('TIME')
    if st['buys'] >= 6: return end('BUYS')
    if D.bid(t, i, j) is None: return end('QUOTE')
    if not np.isfinite([t.close[i], t.close[k0], t.f[i, 3], t.f[k0, 3]]).all(): return end('MISSING')
    if d * (t.close[i] - t.close[k0]) < 0 or d * (t.f[i, 3] - t.f[k0, 3]) < 0: return end('INVALIDATED')
    if not D.directional(t, i, d, 1):
        if i + 1 < z['rej_i'] + x['window']: diag21(st, kind='RESCUE_WAIT', i=i, gid=z['gid']); return 'WAIT'
        return end('UNCONFIRMED')
    q = deepcopy(plan); q['i'] = i
    if x['limit'] == 'FRESH': q['limit'] = L4.E.down(L4.ask_of(float(t.q[i, j, 3])) * (1 + x['chase']))
    q['meta'] = dict(q['meta'], rescue21=dict(original_decision=int(k0), original_limit=float(plan['limit']), rescue_decision=int(i), rescue_limit=float(q['limit'])))
    st['rescue21_state'] = None
    if submit(t, i, st, q, R.paise(s['initial_cap']), s):
        st['pending'][-1]['rescue'] = True; diag21(st, kind='RESCUE_SUBMIT', i=i, gid=z['gid'], limit=float(q['limit'])); return 'SUBMITTED'
    diag21(st, kind='RESCUE_END', i=i, gid=z['gid'], reason='SUBMIT'); return None


def decide22(t, i, st, g, bids):
    """Round-22 exit policies; groups without exit22 use the unchanged parent decision (M.decide)."""
    x = g.get('exit22')
    if not x: return M.decide(t, i, g, bids)
    p = g['anchor']; r = g['r']; sp = L4.spec_of(t); bid = bids.get(p['j']); now = float(t.minute[i])
    opened = sum(z['open'] for z in g['positions']); L = I.net(sp, g, bids); g['peak_net'] = max(g['peak_net'], L)
    if bid is None: return ('FLAT_TIME', opened) if now >= r.flat else (None, opened)
    if now >= r.flat: return 'FLAT22', opened
    why, _ = M16.safety(sp, t, i, p, r, bid, t.q[i, p['j']], False)
    if why: return why, opened
    age = now - g['entry_minute']; k = x['kind']
    if k == 'HORIZON':
        return ('HORIZON22', opened) if age >= x['H'] else (None, opened)
    if k == 'SWING':
        if x['mode'] == 'MID' and x.get('mid') is not None and np.isfinite(t.close[i]) and g['d'] * (float(t.close[i]) - x['mid']) >= 0:
            return 'SWING_TARGET22', opened
        if x['mode'] == 'DC' and i > p['decision_i'] and G.dc_events(t, x['theta']).get(i) == -g['d']:
            return 'SWING_DC22', opened
        return ('SWING_CAP22', opened) if age >= x['cap'] else (None, opened)
    if k == 'HOLD':
        if age >= x['cap']: return 'HOLD_CAP22', opened
        import models22
        v = models22.hold_value(t, i, g, bids, x)
        margin = 0. if not x['margin'] else L4.fee(sp, bid, opened * sp.lot, False) / g['R']
        if v is not None and v > margin: return None, opened
        M.mark(g, i, 'HOLD_EXIT22', value=None if v is None else round(float(v), 6), margin=round(float(margin), 6))
        return 'HOLD_EXIT22', opened
    raise ValueError(k)


def run_day(t, c, scenario='adverse', cash=30000., budget=10000., entry_delay=0, sell_delay=0, ticks=0, state=None, stop_at=None, participation_override=None, add_delay=None):
    return run(t, F.settings(c), F.signature(c), c.id, scenario, cash, budget, entry_delay, sell_delay, ticks, state, stop_at, participation_override, add_delay)


def run(t, settings, signature, cid, scenario='adverse', cash=30000., budget=10000., entry_delay=0, sell_delay=0, ticks=0, state=None, stop_at=None, participation_override=None, add_delay=None, planmap=None):
    settings = deepcopy(settings)
    # This copy supports only the single-group LEASE/BANK/NATIVE paths used by rounds 20-22 and their parity targets.
    assert not any(settings.get(k) for k in ('replacement', 'wing_cap', 'state_size', 'spend_match')), cid
    assert 'initial_fraction' not in settings and 'first_fraction' not in settings, cid
    if participation_override is not None: settings['participation'] = min(settings.get('participation', .2), participation_override)
    sp = L4.spec_of(t)
    if planmap is None:
        if settings.get('entry22'):
            import plans22
            planmap = plans22.planmap(t, settings)
        else:
            planmap = D.plans(t, settings['parent'])
    st = deepcopy(state) if state is not None else dict(i=0, day=t.day, signature=signature, bank=R.create(R.paise(cash), R.paise(budget)),
        settings=settings, groups=[], pending=[], campaigns=0, buys=0, marks=[], worst=0, mark_peak=0, cooldown=-1, trace=[], entry_delay=entry_delay, sell_delay=sell_delay, ticks=ticks,
        add_delay=entry_delay if add_delay is None else add_delay)
    assert st['signature'] == signature and st['day'] == t.day
    end = t.n if stop_at is None else min(t.n, stop_at)
    for i in range(st['i'], end):
        st['i'] = i + 1
        active = any(g['closed_i'] is None for g in st['groups'])
        if not active and not st['pending'] and i not in planmap and not settings.get('replacement') and not st.get('rescue21_state'): continue
        used = {}; process_sells(t, i, st, scenario, used); process_buys(t, i, st, scenario, used)
        active = [g for g in st['groups'] if g['closed_i'] is None]
        js = {p['j'] for g in active for p in g['positions'] if p['open']}; bids = {j: D.bid(t, i, j) for j in js}; bids = {j: v for j, v in bids.items() if v is not None}
        if st['groups']:
            previous_peak = st['mark_peak']; I.record_mark(t, i, st)
            st['decision_mark'] = R.liquidation(st['bank'], sp, I.positions(st), bids) - st['bank']['opening']
            fresh = all(j in bids for j in js)
            st['mark_peak'] = max(previous_peak, st['decision_mark']) if fresh else previous_peak
            st['marks'][-1].update(decision=st['decision_mark'], decision_fresh=fresh)
        for g in active:
            tranche_pending = g['sell'] is not None and g['sell']['reason'] in PARTIAL
            if g['sell'] is not None and not tranche_pending: continue
            if settings.get('tail21'):
                now = float(t.minute[i])
                for p in g['positions'][1:]:
                    if p['open'] and p['j'] in bids: p.setdefault('h21', []).append([now, round(own_net(sp, p, bids[p['j']]), 2)])
            if g.get('tail21_state') is not None:
                # The core has banked: only the retained added tranches are managed, each on its own horizon.
                out = tail_exits(t, i, g, bids, settings) if i < t.n - 1 else []
                if out:
                    g['sell'] = dict(decided=i, due=i + 1 + sell_delay, reason='TAIL21', remaining=[dict(pid=p['pid'], qty=p['open']) for p, _ in out])
                    for p, why in out: M.mark(g, i, why, pid=p['pid'], lots=p['open'])
                    st['trace'].append(dict(i=i, gid=g['id'], event='EXIT_INTENT', reason='TAIL21', lots=sum(p['open'] for p, _ in out)))
                M.finish_read(t, i, g, bids); continue
            why, qty = runner_decide(t, i, g, bids) if g.get('bank21') == 'RUNNER' else decide22(t, i, st, g, bids)
            if tranche_pending:
                # A pending tranche sale never delays the campaign's own exit: widen it to every open lot.
                if why and qty and i < t.n - 1:
                    opened = sum(z['open'] for z in g['positions'])
                    if opened: g['sell'] = None; I.pending_sell(st, g, i, why, opened, sell_delay); M.mark(g, i, 'EXIT_' + why); cancel_group_buys(st, g)
                M.finish_read(t, i, g, bids); continue
            opened = sum(z['open'] for z in g['positions'])
            if why is None and settings.get('bank21') and g.get('bank21') != 'RUNNER' and i < t.n - 1:
                w, q = bank_step(t, i, st, g, bids, settings)
                if w: why, qty = w, q
            if why is None and settings.get('floor21'):
                if earned_floor(t, i, g, bids, settings): why, qty = 'EARNED_FLOOR21', opened
            if why is None and settings.get('agg20'):
                if aggregate_floor(t, i, g, bids, settings): why, qty = 'AGG_FLOOR20', sum(z['open'] for z in g['positions'])
            if why is None and settings.get('thesis21') and i < t.n - 1:
                p = thesis_stop(t, i, g, bids, settings)
                if p is not None:
                    g['failed_add'] = True; M.mark(g, i, 'THESIS_STOP21', pid=p['pid'], lots=p['open'], scope=settings['thesis21']['scope'])
                    if settings['thesis21']['scope'] == 'CAMPAIGN': why, qty = 'THESIS_ALL21', opened
                    else:
                        g['sell'] = dict(decided=i, due=i + 1 + sell_delay, reason='THESIS_STOP21', remaining=[dict(pid=p['pid'], qty=p['open'])])
                        st['trace'].append(dict(i=i, gid=g['id'], event='EXIT_INTENT', reason='THESIS_STOP21', lots=p['open'])); cancel_group_buys(st, g)
            if why is None and settings.get('tranche20') and i < t.n - 1:
                p = tranche_stop(t, i, g, bids, settings)
                if p is not None:
                    g['sell'] = dict(decided=i, due=i + 1 + sell_delay, reason='TRANCHE_STOP20', remaining=[dict(pid=p['pid'], qty=p['open'])])
                    g['failed_add'] = True; M.mark(g, i, 'TRANCHE_STOP20', pid=p['pid'], lots=p['open'])
                    st['trace'].append(dict(i=i, gid=g['id'], event='EXIT_INTENT', reason='TRANCHE_STOP20', lots=p['open'])); cancel_group_buys(st, g)
            if why in ('TARGET', 'TIME') and qty and settings.get('tail21') and i < t.n - 1:
                x = settings['tail21']
                keep = [p for p in g['positions'][1:] if p['open'] and (x['proof'] == 'UNCONDITIONAL' or tail_proof(t, i, g, p, x))]
                if keep:
                    kept = {p['pid'] for p in keep}
                    g['sell'] = dict(decided=i, due=i + 1 + sell_delay, reason=why, remaining=[dict(pid=p['pid'], qty=p['open']) for p in g['positions'] if p['open'] and p['pid'] not in kept])
                    g['tail21_state'] = dict(deadline=float(t.minute[i]) + x['extra'], keep=sorted(kept), start=i); g['failed_add'] = True
                    st['trace'].append(dict(i=i, gid=g['id'], event='EXIT_INTENT', reason=why, lots=sum(a['qty'] for a in g['sell']['remaining'])))
                    M.mark(g, i, 'EXIT_' + why); M.mark(g, i, 'TAIL_KEEP21', pids=sorted(kept)); cancel_group_buys(st, g)
                    M.finish_read(t, i, g, bids); continue
            if why and qty and i < t.n - 1:
                I.pending_sell(st, g, i, why, qty, sell_delay); M.mark(g, i, 'EXIT_' + why)
                # Pending additions cancel immediately, not after receiving a fill.
                cancel_group_buys(st, g)
            M.finish_read(t, i, g, bids)
        if any(g['sell'] is not None for g in st['groups']): continue
        if st['pending'] and settings.get('retry20') == 'HOLD1': revalidate_held(t, i, st)
        additions(t, i, st)
        if active or st['pending'] or blocked(t, i, st) or st['bank']['budget'] <= 0:
            if settings.get('_v20') and not active and not st['pending'] and i in planmap and st['campaigns'] < 2 and t.minute[i] >= st['cooldown'] and i < t.n - 1:
                diag(st, kind='ENTRY_SKIP', i=i, reason='NO_BUDGET' if st['bank']['budget'] <= 0 else 'GUARD')
            continue
        if st.get('rescue21_state') is not None and rescue_step(t, i, st, settings) == 'SUBMITTED': continue
        if i not in planmap or st['campaigns'] >= 2 or t.minute[i] < st['cooldown'] or i >= t.n - 1: continue
        raw = planmap[i]; cap = R.paise(settings['initial_cap'])
        if raw.get('stream22') == 'N':
            x = settings['stream22']
            if t.minute[i] < x['release']:
                if st.get('n_campaigns22', 0) >= 1: diag22(st, kind='STREAM_SKIP', i=i, reason='SLOT'); continue
                cap = min(cap, R.room(st['bank']) - R.paise(x['reserve']))
                if cap <= 0: diag22(st, kind='STREAM_SKIP', i=i, reason='RESERVE'); continue
        if raw.get('raw22') and 'j' not in raw:
            b = st['bank']; room = min(cap, R.room(b), R.free(b))
            q = G.pick(t, i, raw, settings.get('pick22', 'ORIGINAL'), R.rupees(room), R.rupees(R.free(b)))
            if q is None: diag22(st, kind='ENTRY_SKIP', i=i, reason='NO_CONTRACT', room=int(room)); continue
            raw = dict(raw, **q)
        plan = entry_plan(t, i, raw, settings)
        if plan is None: continue
        st['campaigns'] += 1
        if not submit(t, i, st, plan, cap, settings): st['campaigns'] -= 1; continue
        if plan.get('stream22') == 'N': st['n_campaigns22'] = st.get('n_campaigns22', 0) + 1
        if st.get('rescue21_state') is not None: st['rescue21_state'] = None; diag21(st, kind='RESCUE_END', i=i, reason='NEW_SIGNAL')
    if end < t.n: return dict(complete=False, state=st)
    for o in st['pending']: R.release(st['bank'], o['reservation'])
    st['pending'] = []; R.check(st['bank']); ps = I.positions(st)
    writeoff = sum(R.paise(p['entry'] * p['open'] * sp.lot) for p in ps); net = st['bank']['cash'] - st['bank']['opening']
    assert net >= -st['bank']['budget']
    final = dict(day=t.day, und=t.und, net=R.rupees(net), trades=len({g['cid'] for g in st['groups']}),
                 groups=st['groups'], bank=st['bank'], marks=st['marks'], marked_worst=R.rupees(st['worst']),
                 assumed_writeoff=R.rupees(writeoff), unresolved=sum(bool(p['open']) for p in ps), trace=st['trace'], complete=True)
    if settings.get('_v20'): final['diag20'] = st.get('diag20', [])
    if settings.get('_v21'): final['diag21'] = st.get('diag21', [])
    if settings.get('_v22'): final['diag22'] = st.get('diag22', [])
    return final
