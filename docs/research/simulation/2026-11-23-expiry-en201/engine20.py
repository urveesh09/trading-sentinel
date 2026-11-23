"""Round-20 campaign replay: a hooked copy of engine18 (strict quotes, paise cash, shared allowance).

With every round-20 key OFF this module reproduces engine18 exactly (checked against the archived
round-18 ledgers before the freeze). New hooks, each inert unless its settings key is present:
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
import families20 as F
import data18 as D
import inventory17 as I
import manage18 as M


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


def open_group(t, i, st, order, n, px):
    parent = order['plan']['parent']; p = I.make(t, i, order['plan'], px, n, parent, order['gid'], 0, order['room'])
    p['risk0_14'] = R.rupees(R.reserve(L4.spec_of(t), px, n))
    g = dict(id=order['gid'], cid=order['cid'], d=order['plan']['d'], r=order['plan']['r'], settings=deepcopy(order['settings']),
             positions=[p], anchor=p, R=p['risk0_14'], entry=px, entry_minute=float(t.minute[i] - 1), original_lots=n,
             original_buy_fee=L4.fee(L4.spec_of(t), px, n * L4.spec_of(t).lot, True), history=[], mechanisms=[], peak_net=-p['reserve'],
             sell=None, closed_i=None, adds=0, failed_add=False, force_lease=order.get('wing', False))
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
    delay = st['entry_delay'] + (1 if add and settings.get('late_add') else 0)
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
            st['trace'].append(dict(i=i, event='BUY_REJECT', gid=o['gid'])); continue
        if g is None: g, p = open_group(t, i, st, o, n, px); by[g['id']] = g
        else:
            p = L4._open(sp, t, i, plan['r'], plan['j'], n, px, plan['i'], plan['d'], plan['atr'], R.rupees(o['room']), plan['tag'], plan['meta'])
            p.update(pid=f"{g['id']}:{len(g['positions'])}", gid=g['id'], part=len(g['positions']), entry_minute15=float(t.minute[i] - 1), rule11=asdict(plan['r']))
            if s.get('_v20'): p['add_cutoff20'] = cutoff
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
    L = M.core_net(t, i, g)
    if L is None or L < stage * s['first_arm_R'] * g['R']: return None, 'GAIN'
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


def run_day(t, c, scenario='adverse', cash=30000., budget=10000., entry_delay=0, sell_delay=0, ticks=0, state=None, stop_at=None, participation_override=None):
    settings = F.settings(c)
    # This copy supports only the single-group LEASE/BANK/NATIVE paths used by round 20 and its parity targets.
    assert not any(settings.get(k) for k in ('replacement', 'wing_cap', 'state_size', 'spend_match')), c.id
    assert 'initial_fraction' not in settings and 'first_fraction' not in settings, c.id
    if participation_override is not None: settings['participation'] = min(settings.get('participation', .2), participation_override)
    sp = L4.spec_of(t); planmap = D.plans(t, settings['parent'])
    st = deepcopy(state) if state is not None else dict(i=0, day=t.day, signature=F.signature(c), bank=R.create(R.paise(cash), R.paise(budget)),
        settings=settings, groups=[], pending=[], campaigns=0, buys=0, marks=[], worst=0, mark_peak=0, cooldown=-1, trace=[], entry_delay=entry_delay, sell_delay=sell_delay, ticks=ticks)
    assert st['signature'] == F.signature(c) and st['day'] == t.day
    end = t.n if stop_at is None else min(t.n, stop_at)
    for i in range(st['i'], end):
        st['i'] = i + 1
        active = any(g['closed_i'] is None for g in st['groups'])
        if not active and not st['pending'] and i not in planmap and not settings.get('replacement'): continue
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
            tranche_pending = g['sell'] is not None and g['sell']['reason'] == 'TRANCHE_STOP20'
            if g['sell'] is not None and not tranche_pending: continue
            why, qty = M.decide(t, i, g, bids)
            if tranche_pending:
                # A pending tranche sale never delays the campaign's own exit: widen it to every open lot.
                if why and qty and i < t.n - 1:
                    opened = sum(z['open'] for z in g['positions'])
                    if opened: g['sell'] = None; I.pending_sell(st, g, i, why, opened, sell_delay); M.mark(g, i, 'EXIT_' + why); cancel_group_buys(st, g)
                M.finish_read(t, i, g, bids); continue
            if why is None and settings.get('agg20'):
                if aggregate_floor(t, i, g, bids, settings): why, qty = 'AGG_FLOOR20', sum(z['open'] for z in g['positions'])
            if why is None and settings.get('tranche20') and i < t.n - 1:
                p = tranche_stop(t, i, g, bids, settings)
                if p is not None:
                    g['sell'] = dict(decided=i, due=i + 1 + sell_delay, reason='TRANCHE_STOP20', remaining=[dict(pid=p['pid'], qty=p['open'])])
                    g['failed_add'] = True; M.mark(g, i, 'TRANCHE_STOP20', pid=p['pid'], lots=p['open'])
                    st['trace'].append(dict(i=i, gid=g['id'], event='EXIT_INTENT', reason='TRANCHE_STOP20', lots=p['open'])); cancel_group_buys(st, g)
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
        if i not in planmap or st['campaigns'] >= 2 or t.minute[i] < st['cooldown'] or i >= t.n - 1: continue
        plan = entry_plan(t, i, planmap[i], settings)
        if plan is None: continue
        cap = R.paise(settings['initial_cap'])
        st['campaigns'] += 1
        if not submit(t, i, st, plan, cap, settings): st['campaigns'] -= 1; continue
    if end < t.n: return dict(complete=False, state=st)
    for o in st['pending']: R.release(st['bank'], o['reservation'])
    st['pending'] = []; R.check(st['bank']); ps = I.positions(st)
    writeoff = sum(R.paise(p['entry'] * p['open'] * sp.lot) for p in ps); net = st['bank']['cash'] - st['bank']['opening']
    assert net >= -st['bank']['budget']
    final = dict(day=t.day, und=t.und, net=R.rupees(net), trades=len({g['cid'] for g in st['groups']}),
                 groups=st['groups'], bank=st['bank'], marks=st['marks'], marked_worst=R.rupees(st['worst']),
                 assumed_writeoff=R.rupees(writeoff), unresolved=sum(bool(p['open']) for p in ps), trace=st['trace'], complete=True)
    if settings.get('_v20'): final['diag20'] = st.get('diag20', [])
    return final
