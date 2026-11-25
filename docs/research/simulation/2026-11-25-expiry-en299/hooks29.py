"""Round-29 engine hooks (EN299-EN313), called by engine29 at counted points.

Every hook is the exact identity of engine27's inline behaviour when the settings carry no 'r29' key and,
for keys that are present, when the corresponding feature block is absent. Feature blocks (in s['r29']):
  conc29     two concurrent campaigns, one per stream, entries before additions (EN299/EN300 TWO_ACTIVE/EN306)
  retain29   capacity-blocked signal kept briefly (EN300)
  scout29    h2-only scout with a short lease, promotion by a same-side strict h3 event (EN301/EN307)
  add29      one paid lot at an R0 trigger: cushion (EN303), adjacent strike and cap (EN311)
  bank29     bank after observed deterioration of a doubled option (EN304)
  hold29     remaining-hold value bound (EN305)
  aux29      retained-cue stream with its own daily slot (EN306; plan map in signals29)
  gate29     PLANNED_SIZE cost gate at the solved quantity (EN308; ONE_LOT lives in the plan map)
  presend29  thesis revalidation immediately before the order is sent (EN309)
  sat29      one bounded satellite after an actual banked half (EN310)
  upfront29  UPFRONT_PLUS1_V2 common-quantity control
State lives in st['r29s'] / per-group keys and is JSON-encodable, so restart equality holds.
"""
import math
import numpy as np
import round29 as V
import signals29 as S
L4 = V.L4; G = V.G; R = V.R; I = V.I; D = V.D; M = V.M; C24 = V.C24; E25 = V.E25
PARTIAL29 = ('TRANCHE_STOP20', 'THESIS_STOP21', 'ADD_STOP25', 'DOUBLE_HALF27', 'BANK29', 'SAT_STOP29')


def cfg(s): return s.get('r29') or {}
def gcfg(g): return g['settings'].get('r29') or {}
def state(st): return st.setdefault('r29s', dict(n={}, cool={}, queue={}, cool_ns=-1))
def diag(st, **kw): st.setdefault('diag29', []).append(kw)
def role(p): return p.get('role29', '')
def stream_plan(p): return p.get('stream29') or p.get('stream22') or 'P'
def stream_group(g): return g.get('stream29') or g.get('stream22') or 'P'
def opened_lots(g): return sum(z['open'] for z in g['positions'])


def late(st): return bool(cfg(st['settings']).get('conc29', {}).get('late_adds'))


def live(st):
    """Live campaigns by stream: open groups plus pending initial buys (a queued intent occupies a slot)."""
    out = {}
    for g in st['groups']:
        if g['closed_i'] is None: out[stream_group(g)] = out.get(stream_group(g), 0) + 1
    for o in st['pending']:
        if not o['add']: out[stream_plan(o['plan'])] = out.get(stream_plan(o['plan']), 0) + 1
    return out


# ------------------------------------------------------------------ open / submit / close bookkeeping
def opened(t, i, st, g, order):
    r = gcfg(g)
    if not r: return
    pl = order['plan']
    if pl.get('stream29'): g['stream29'] = pl['stream29']
    if pl.get('role29'): g['role29'] = pl['role29']
    if pl.get('cue29'): g['cue29'] = dict(pl['cue29'])
    if pl.get('retained29'): g['retained29'] = dict(pl['retained29'])
    if r.get('scout29') and pl.get('role29') == 'SCOUT': g['scout29'] = dict(promoted=None, lease=r['scout29']['lease'])
    if r.get('add29') and g.get('add25cfg'):
        g['add25_done'] = True     # the archived EN273 adder stands aside; add29 replicates it with its extensions
        g['add29'] = dict(r['add29'], done=False)
    if r.get('bank29'): g['bank29'] = dict(armed=None, reads=0, done=False)
    if r.get('hold29'): g['hold29'] = dict(active=None, neg=0, done=False)
    if r.get('sat29'): g['sat29'] = dict(state='WAIT')


def submitted(t, i, st, o):
    if not cfg(st['settings']) or o['add']: return
    z = state(st); k = role(o['plan']) or 'MAIN'; z['n'][k] = z['n'].get(k, 0) + 1


def closed(t, i, st, g):
    if not cfg(st['settings']): return
    z = state(st); until = C24.open_minute(t, i) + st['settings'].get('cooldown24', 5)
    z['cool'][stream_group(g)] = until
    if not (g.get('scout29') and g['scout29']['promoted'] is None): z['cool_ns'] = until


def cooling(t, i, st, raw):
    r = cfg(st['settings'])
    if not r: return t.minute[i] < st['cooldown']
    if raw.get('retained29'): return False      # the signal predates the close that set the cooldown
    z = state(st)
    if r.get('conc29'): return t.minute[i] < z['cool'].get(stream_plan(raw), -1)
    if r.get('scout29') and role(raw) == 'STRICT': return t.minute[i] < z['cool_ns']
    return t.minute[i] < st['cooldown']


def plan_cap(t, i, st, raw, cap):
    r = cfg(st['settings'])
    if r.get('scout29') and role(raw) == 'SCOUT': return min(cap, R.paise(r['scout29']['cap']))
    if r.get('upfront29'): return R.paise(5000)     # V2 grants room for q+1 (q itself is solved at the initial cap)
    return cap


# ------------------------------------------------------------------ entry gate, capacity, retained signals
def capture(t, i, st, p, why):
    """EN300: keep the newest capacity-blocked, otherwise admissible signal per stream."""
    r = cfg(st['settings']); y = r.get('retain29')
    if not y or p.get('retained29') or i >= t.n - 1: return
    sx, _ = G.sig(t)
    if not np.isfinite(sx[i]): diag(st, kind='RETAIN_NO_SIGMA29', i=i); return
    z = state(st); k = stream_plan(p); old = z['queue'].get(k)
    if old is not None: diag(st, kind='RETAIN_REPLACED29', i=i, old=old['i'], stream=k)
    z['queue'][k] = dict(i=int(i), d=int(p['d']), sigma=float(sx[i]), x=float(t.close[i]), why=why, stream=k)
    diag(st, kind='RETAIN_QUEUED29', i=i, stream=k, why=why)


def promote(t, i, st, p, submit):
    """EN301/307: a same-side strict h3 plan while an unpromoted scout is open and has no queued exit."""
    r = cfg(st['settings']); y = r.get('scout29')
    if not y or p is None or role(p) != 'STRICT' or y['promotion'] == 'NONE': return False
    for g in st['groups']:
        z = g.get('scout29')
        if g['closed_i'] is not None or z is None or z['promoted'] is not None or g['sell'] is not None: continue
        if g['d'] != p['d']: diag(st, kind='SCOUT_OPPOSITE_STRICT29', i=i, gid=g['id']); return False
        z['promoted'] = int(i); M.mark(g, i, 'SCOUT_PROMOTED29'); diag(st, kind='SCOUT_PROMOTED29', i=i, gid=g['id'])
        if y['promotion'] == 'ADD_ONE': add_one(t, i, st, g, submit)
        return True
    return False


def add_one(t, i, st, g, submit):
    sp = L4.spec_of(t); a = g['anchor']; b = st['bank']
    bids = {z['j']: D.bid(t, i, z['j']) for z in g['positions'] if z['open']}
    if any(v is None for v in bids.values()) or st['pending']: diag(st, kind='SCOUT_ADD_SKIP29', i=i, why='QUOTE_OR_PENDING'); return
    if I.net(sp, g, bids) < 0: diag(st, kind='SCOUT_ADD_SKIP29', i=i, why='NET'); return
    r = g['r']; limit = L4.E.down(L4.ask_of(float(t.q[i, a['j'], 3])) * (1 + r.chase))
    held = sum(R.reserve(sp, z['entry'], z['lots']) for z in g['positions'])
    room = R.paise(5000) - held
    if R.reserve(sp, limit, 1) > min(room, R.room(b), R.free(b)): diag(st, kind='SCOUT_ADD_SKIP29', i=i, why='RESERVE'); return
    plan = dict(i=i, d=g['d'], r=r, meta={}, tag='SCOUTADD29', j=a['j'], limit=limit, atr=a['dec_atr'], parent=st['settings']['parent'])
    if submit(t, i, st, plan, min(room, R.paise(2500)), dict(st['settings'], add_lots20='ONE'), g=g):
        diag(st, kind='SCOUT_ADD29', i=i, gid=g['id'])


def sell_wait(t, i, st, planmap):
    waiting = any(g['sell'] is not None for g in st['groups'])
    r = cfg(st['settings'])
    if not r: return waiting
    if r.get('conc29'): return False         # exits were decided first; other streams may still enter
    if waiting and i in planmap: capture(t, i, st, planmap[i], 'SELL_PENDING')
    return waiting


def closed_gate(t, i, st, active, blk, planmap, submit):
    r = cfg(st['settings']); budget0 = st['bank']['budget'] <= 0
    if not r: return bool(active or st['pending'] or blk or budget0)
    p = planmap.get(i)
    if active and promote(t, i, st, p, submit): state(st)['used'] = int(i)
    c = r.get('conc29')
    if not c:
        shut = bool(active or st['pending'] or blk or budget0)
        if shut and not blk and not budget0 and p is not None and state(st).get('used') != i: capture(t, i, st, p, 'ACTIVE')
        return shut
    if blk or budget0: return True
    return sum(live(st).values()) >= c['total']


def frozen_pick(t, i0, raw, st):
    """Contract and limit from the signal bar's own quotes (no rebasing), at today's actual room. A plan that already
    carries its contract (P21's own plans) is kept as it is, exactly as the engine only picks raw plans without one."""
    if not (raw.get('raw22') and 'j' not in raw): return dict(raw)
    s = st['settings']; b = st['bank']; cap = R.paise(s['initial_cap'])
    if raw.get('stream22') == 'N': cap = min(cap, R.paise(s.get('stream_cap24', s['initial_cap'])))
    room = min(cap, R.room(b), R.free(b))
    q = G.pick(t, i0, raw, s.get('pick22', 'ORIGINAL'), R.rupees(room), R.rupees(R.free(b)))
    return None if q is None else dict(raw, **q)


def candidate(t, i, st, planmap):
    r = cfg(st['settings']); p = planmap.get(i)
    if not r: return p
    z = state(st)
    if z.get('used') == i: return None         # consumed by a promotion on this bar
    if p is not None:
        p = admit(t, i, st, p)
        if p is not None:
            if r.get('retain29') and stream_plan(p) in z['queue']:
                old = z['queue'].pop(stream_plan(p)); diag(st, kind='RETAIN_SUPERSEDED29', i=i, old=old['i'])
            if p.get('frozen_i29') is not None:
                p = frozen_pick(t, p['frozen_i29'], p, st)
                if p is None: diag(st, kind='AUX_NO_CONTRACT29', i=i)
            return p
    return retained(t, i, st, planmap)


def admit(t, i, st, p):
    r = cfg(st['settings']); z = state(st); c = r.get('conc29')
    if c and live(st).get(stream_plan(p), 0) >= c['per_stream']:
        capture(t, i, st, p, 'STREAM_OCCUPIED'); return None
    k = role(p)
    if k == 'SCOUT' and z['n'].get('SCOUT', 0) >= 2: return None
    if k == 'STRICT' and z['n'].get('STRICT', 0) >= 2: return None
    if k == 'AUX' and z['n'].get('AUX', 0) >= 1: diag(st, kind='AUX_SLOT_USED29', i=i); return None
    return p


def retained(t, i, st, planmap):
    r = cfg(st['settings']); y = r.get('retain29')
    if not y: return None
    z = state(st)
    for k in ('P', 'N'):
        q = z['queue'].get(k)
        if q is None: continue
        if i - q['i'] > y['ttl']: z['queue'].pop(k); diag(st, kind='RETAIN_EXPIRED29', i=i, sig=q['i']); continue
        c = r.get('conc29')
        if c and live(st).get(k, 0) >= c['per_stream']: continue
        z['queue'].pop(k)
        if st['campaigns'] >= st['settings'].get('campaign_limit24', 2): diag(st, kind='RETAIN_DROP29', i=i, sig=q['i'], why='CAMPAIGN_LIMIT'); continue
        if y['drift']:
            mv = q['d'] * (float(t.close[i]) - q['x']) if np.isfinite(t.close[i]) else None
            if mv is None or mv < -y['k'] * q['sigma'] or V.S27.direction(t, i) != q['d']:
                diag(st, kind='RETAIN_DROP29', i=i, sig=q['i'], why='THESIS'); continue
        raw = planmap[q['i']]
        if not (V.H27.admissible(t, i, st, raw)): diag(st, kind='RETAIN_DROP29', i=i, sig=q['i'], why='ADMISSION'); continue
        p = frozen_pick(t, q['i'], dict(raw, frozen_i29=q['i'], retained29=dict(sig=q['i'], at=int(i), why=q['why'])), st)
        if p is None: diag(st, kind='RETAIN_DROP29', i=i, sig=q['i'], why='NO_CONTRACT'); continue
        diag(st, kind='RETAIN_RECONSIDER29', i=i, sig=q['i'], stream=k)
        return p
    return None


def entry(t, i, raw, s, entry_plan):
    k = raw.get('frozen_i29')
    return entry_plan(t, i if k is None else int(k), raw, s)


# ------------------------------------------------------------------ sizing / send / fill
def initial_lots(t, i, st, plan, settings, g, n0, limit, lotcap, room):
    r = cfg(settings)
    if not r or g is not None or not n0: return n0
    sp = L4.spec_of(t); b = st['bank']; j = plan['j']; part = settings.get('participation', .2)
    depth = int(t.q[i, j, 4] * part) // sp.lot if np.isfinite(t.q[i, j, 4]) else 0
    y = r.get('scout29')
    if y and role(plan) == 'SCOUT':
        if y['one_lot']: n0 = min(1, n0)
        o = y.get('oi')
        if o is not None:
            ok = oi_ok(t, i, plan, o, st)
            if not ok: return 0
    if r.get('upfront29'):
        q = min(R.fit(sp, limit, min(R.paise(settings['initial_cap']), R.room(b), R.free(b)), R.free(b), lotcap), depth); want = q + 1
        if not q or want > depth or want > lotcap or R.reserve(sp, limit, want) > min(R.paise(5000), R.room(b), R.free(b)):
            diag(st, kind='V2_INFEASIBLE29', i=i, base=int(q)); return 0
        plan['v2_29'] = int(want); diag(st, kind='V2_PLAN29', i=i, lots=int(want)); return want
    gz = r.get('gate29')
    if gz and gz['kind'] == 'PLANNED_SIZE':
        n = min(n0, depth)
        if not n: return n0
        u = S.forecast(t, i, j, plan['d']); ask = L4.ask_of(float(t.q[i, j, 3])); bid = D.bid(t, i, j)
        if u is None or bid is None: diag(st, kind='GATE_REFUSE29', i=i, lots=int(n), why='FORECAST'); return 0
        q = n * sp.lot; cost = (ask - bid) * q + L4.fee(sp, ask, q, True) + L4.fee(sp, bid, q, False)
        if u * q < gz['h'] * cost: diag(st, kind='GATE_REFUSE29', i=i, lots=int(n), why='HURDLE'); return 0
        diag(st, kind='GATE_PASS29', i=i, lots=int(n))
    return n0


def oi_ok(t, i, plan, o, st):
    import oi29
    if o.get('random') is not None:
        veto = G.coin('OIVETO29', t.day, int(i)) < o['random']
        diag(st, kind='OI_RANDOM29', i=i, veto=bool(veto)); return not veto
    v = oi29.reading(t, i, plan['j'], o['reading'])
    if v is None: diag(st, kind='OI_UNKNOWN29', i=i); return False
    side = plan['d'] * v['S']
    ok = side > v['q'] if o['action'] == 'REQUIRE_AGREEMENT' else side >= -v['q']
    diag(st, kind='OI_PASS29' if ok else 'OI_VETO29', i=i); return ok


def presend(t, i, st, o):
    y = cfg(st['settings']).get('presend29')
    if not y or o['add']: return o
    k0 = o['decided']; k = i - 1          # the last completed bar before this bar's open fill
    if k <= k0: return o                  # nothing new is known before the send: structurally identical
    if y.get('random') is not None:
        bad = G.coin('PRESEND29', t.day, int(k0)) < y['random']; why = 'RANDOM'
    else:
        sx, _ = G.sig(t); d = o['plan']['d']; vals = [t.close[k], t.close[k0], t.f[k, 3], t.f[k0, 3], sx[k0]]
        if not np.isfinite(vals).all(): diag(st, kind='PRESEND_UNKNOWN29', i=i); return o
        bad = d * (t.close[k] - t.close[k0]) < -y['k'] * sx[k0] or d * (t.f[k, 3] - t.f[k0, 3]) < 0; why = 'THESIS'
    if not bad: diag(st, kind='PRESEND_OK29', i=i); return o
    if y['action'] == 'CANCEL':
        R.release(st['bank'], o['reservation']); st['trace'].append(dict(i=i, event='BUY_CANCEL_THESIS29', gid=o['gid']))
        diag(st, kind='PRESEND_CANCEL29', i=i, why=why, gid=o['gid']); return None
    if o['qty'] > 1: diag(st, kind='PRESEND_REDUCE29', i=i, gid=o['gid'], lots=o['qty']); return dict(o, qty=1)
    diag(st, kind='PRESEND_REDUCE_NOOP29', i=i, gid=o['gid']); return o


def fill(t, i, st, g, o, n, px):
    r = cfg(st['settings'])
    if not r: return n
    if not o['add'] and o['plan'].get('v2_29') and n < o['plan']['v2_29']:
        diag(st, kind='V2_INFEASIBLE_FILL29', i=i, lots=int(n)); return 0
    if o['add'] and g is not None and g.get('add29') and g['add29'].get('cushion') is not None:
        sp = L4.spec_of(t); j = o['plan']['j']; bids = {}
        for z in g['positions']:
            if z['open']:
                raw = t.q[i, z['j'], 0]
                if not np.isfinite(raw) or raw <= 0: diag(st, kind='CUSHION_FILL_UNKNOWN29', i=i); return 0
                bids[z['j']] = L4.bid_of(float(raw))
        raw = t.q[i, j, 0]
        if not np.isfinite(raw) or raw <= 0: return 0
        if not cushion_ok(sp, g, bids, j, px, L4.bid_of(float(raw)), g['add29']['cushion']):
            diag(st, kind='CUSHION_FILL_SKIP29', i=i, gid=g['id']); return 0
    return n


def cushion_ok(sp, g, bids, j, buy, bid_j, frac):
    """Hypothetical: buy one lot at `buy`, then liquidate the whole enlarged campaign at the bids now."""
    # The added lot is its own tranche, sold by its own order (as the engine liquidates it): own sale fee.
    pre = I.net(sp, g, bids); lot = sp.lot
    extra = (bid_j - buy) * lot - L4.fee(sp, buy, lot, True) - L4.fee(sp, bid_j, lot, False)
    return pre + extra >= frac * pre


# ------------------------------------------------------------------ additions (EN303/EN311) and satellite (EN310)
def adjacent(t, i, g, strike, sp):
    if strike == 'SAME': return g['anchor']['j']
    K = float(t.strikes[g['anchor']['j']]); step = sp.step * (-g['d'] if strike == 'ONE_NEARER_ATM' else g['d'])
    js = np.flatnonzero((t.strikes == K + step) & (t.kinds == g['d']))
    return int(js[0]) if len(js) == 1 else None


def usable(t, i, j):
    return j is not None and D.bid(t, i, j) is not None and E25.fresh_q(t, i, j)


def add(t, i, st, submit):
    r = cfg(st['settings'])
    if not r: return
    if r.get('add29'): add29(t, i, st, submit)
    if r.get('sat29'): satellite(t, i, st, submit)


def add29(t, i, st, submit):
    """hooks25.add (EN273) replicated line for line, plus the EN303 cushion and EN311 strike/cap."""
    if st['pending']: return
    for g in st['groups']:
        y = g.get('add29')
        if not y or y['done'] or g['closed_i'] is not None or g['sell'] is not None: continue
        p = g['anchor']; r = g['r']; sp = L4.spec_of(t)
        if p.get('warn25') is not None or C24.open_minute(t, i) >= min(r.end, 895, r.flat - 4) or i >= t.n - 2: continue
        bids = {z['j']: D.bid(t, i, z['j']) for z in g['positions'] if z['open']}
        if any(v is None for v in bids.values()) or not E25.fresh_q(t, i, p['j']): continue
        L = I.net(sp, g, bids)
        if L < y['arm'] * g['R']: continue
        y['done'] = True; b = st['bank']
        avail = {}
        for k in ('SAME', 'ONE_NEARER_ATM', 'ONE_FURTHER_OTM'):
            jj = adjacent(t, i, g, k, sp)
            ok = usable(t, i, jj)
            if ok:
                lim = L4.E.down(L4.ask_of(float(t.q[i, jj, 3])) * (1 + r.chase))
                ok = R.fit(sp, lim, min(R.paise(y['cap']), R.room(b), R.free(b)), R.free(b), 1) >= 1
            avail[k] = bool(ok)
        diag(st, kind='ADD_TRIGGER29', i=i, gid=g['id'], available=avail)
        j = adjacent(t, i, g, y['strike'], sp)
        if not usable(t, i, j): diag(st, kind='ADD_NO_STRIKE29', i=i, gid=g['id']); return
        if y['cushion'] is not None:
            ask = L4.ask_of(float(t.q[i, j, 3])); bj = D.bid(t, i, j)
            if not cushion_ok(sp, g, bids, j, ask, bj, y['cushion']):
                diag(st, kind='CUSHION_SKIP29', i=i, gid=g['id']); E25.mark(p, i, 'CUSHION_SKIP29'); return
        plan = dict(i=i, d=g['d'], r=r, meta={}, tag='ADD25', j=j,
                    limit=L4.E.down(L4.ask_of(float(t.q[i, j, 3])) * (1 + r.chase)), atr=p['dec_atr'], parent=st['settings']['parent'])
        local = dict(st['settings'], add_lots20='ONE')
        if submit(t, i, st, plan, R.paise(y['cap']), local, g=g):
            E25.mark(p, i, 'ADD_INTENT25', L=round(L, 2), confirm='GAIN_ONLY')
        else: diag(st, kind='ADD_SUBMIT_FAIL29', i=i, gid=g['id'])
        return


def banked(t, st, g, sp):
    """Fee-net realised profit of the actual DOUBLE_HALF27 sale(s): proceeds - sale fees - pro-rata cost and buy fees (paise)."""
    a = g['anchor']; buy = [e for e in st['bank']['events'] if e['side'] == 'BUY' and e['pid'] == a['pid']]
    sells = [e for e in st['bank']['events'] if e['side'] == 'SELL' and e['pid'] == a['pid'] and e.get('reason') == 'DOUBLE_HALF27']
    if not sells or not buy: return None
    lots = sum(e['lots'] for e in buy); cost = sum(e['premium'] for e in buy); fee = sum(e['fees'] for e in buy); sold = sum(e['lots'] for e in sells)
    return sum(e['premium'] - e['fees'] for e in sells) - (cost + fee) * sold // lots


def satellite(t, i, st, submit):
    if st['pending']: return
    for g in st['groups']:
        z = g.get('sat29')
        if not z or z['state'] != 'WAIT' or g['closed_i'] is not None or g['sell'] is not None: continue
        if not g.get('r27_open', {}).get('taken'): continue
        sp = L4.spec_of(t); y = gcfg(g)['sat29']; v = banked(t, st, g, sp)
        if v is None:
            if g['sell'] is None: z['state'] = 'NONE'; diag(st, kind='SAT_NO_HALF29', i=i, gid=g['id'])   # one-lot core: no half to bank
            continue
        z['state'] = 'DONE'; z['banked'] = int(v)
        if v <= 0: diag(st, kind='SAT_NO_BANK29', i=i, gid=g['id'], banked=int(v)); return
        if C24.open_minute(t, i) >= min(g['r'].end, 895, g['r'].flat - 4) or i >= t.n - 2: diag(st, kind='SAT_LATE29', i=i, gid=g['id']); return
        b = st['bank']; B = min(v // 4, R.paise(y['cap']), R.room(b), R.free(b))
        K = float(t.strikes[g['anchor']['j']]); pick = None
        steps = [0] if y['contract'] == 'CORE' else [1, 2, 3, 4]
        for k in steps:
            js = np.flatnonzero((t.strikes == K + g['d'] * sp.step * k) & (t.kinds == g['d']))
            if len(js) != 1 or not usable(t, i, int(js[0])): continue
            jj = int(js[0]); lim = L4.E.down(L4.ask_of(float(t.q[i, jj, 3])) * 1.01)
            if R.reserve(sp, lim, 1) <= B: pick = (jj, lim); break
        if pick is None: diag(st, kind='SAT_UNAFFORDABLE29', i=i, gid=g['id'], budget=int(B)); return
        a = g['anchor']
        plan = dict(i=i, d=g['d'], r=g['r'], meta={}, tag='SAT29', j=pick[0], limit=pick[1], atr=a['dec_atr'], parent=st['settings']['parent'])
        if submit(t, i, st, plan, B, dict(st['settings'], add_lots20='ONE'), g=g):
            diag(st, kind='SAT_INTENT29', i=i, gid=g['id'], j=pick[0], budget=int(B))
        return


# ------------------------------------------------------------------ management (after the inherited decision)
def after(t, i, st, g, bids, why, qty):
    r = gcfg(g)
    if not r: return why, qty
    sp = L4.spec_of(t); opened = opened_lots(g)
    if why is not None:
        if qty and why not in PARTIAL29 and len(g['positions']) > 1: qty = opened
        return why, qty
    if g['sell'] is not None or i >= t.n - 1: return why, qty
    now = float(t.minute[i]); age = now - g['entry_minute']; a = g['anchor']
    sc = g.get('scout29')
    if sc and sc['promoted'] is None and age >= sc['lease']:
        M.mark(g, i, 'SCOUT_LEASE29'); return 'SCOUT_LEASE29', opened
    if g.get('sat29') and r['sat29']['exit'] == 'OWN_PREMIUM_STOP':
        for z in g['positions'][1:]:
            if z['open'] and z.get('origin') == 'SAT29':
                b = bids.get(z['j'])
                if b is not None and b <= z['stop']:
                    g['sell'] = dict(decided=i, due=i + 1 + st['sell_delay'], reason='SAT_STOP29', remaining=[dict(pid=z['pid'], qty=z['open'])])
                    st['trace'].append(dict(i=i, gid=g['id'], event='EXIT_INTENT', reason='SAT_STOP29', lots=z['open'])); M.mark(g, i, 'SAT_STOP29')
                    return None, qty
    y = g.get('bank29')
    if y and not y['done']:
        x = r['bank29']
        if y['armed'] is None and a['peak'] >= 2 * a['entry']: y['armed'] = int(i); M.mark(g, i, 'BANK_ARM29')
        elif y['armed'] is not None:
            if x['mode'] == 'TIME': hit = i - y['armed'] >= x['W'] + 1
            else:
                k = i - x['W']; v = g['d'] * (t.close[i] - t.close[k]) if k >= 0 else np.nan
                y['reads'] = 0 if not np.isfinite(v) or v > 0 else y['reads'] + 1; hit = y['reads'] >= 2
            have = all(z['j'] in bids for z in g['positions'] if z['open'])
            if hit and have and I.net(sp, g, bids) > 0:
                n = opened if x['fraction'] >= 1 else int(math.floor(opened * x['fraction']))
                y['done'] = True
                if not n: M.mark(g, i, 'BANK_UNAVAILABLE29'); diag(st, kind='BANK_UNAVAILABLE29', i=i, gid=g['id'])
                else:
                    diag(st, kind='BANK29', i=i, gid=g['id'], lots=int(n), of=int(opened))
                    return ('BANK29' if n < opened else 'BANK_ALL29'), n
    h = g.get('hold29')
    if h and not h['done']:
        why = hold(t, i, st, g, bids, r['hold29'], h, age)
        if why: return why, opened
    return None, qty


def hold(t, i, st, g, bids, x, h, age):
    a = g['anchor']; j = a['j']; sp = L4.spec_of(t); b = bids.get(j)
    if h['active'] is None:
        if age >= 8 and b is not None and b / a['entry'] - 1 >= .5: h['active'] = int(i); M.mark(g, i, 'HOLD_ARM29')
        return None
    if x['mode'] == 'FIXED':
        if i - h['active'] >= x['H']: h['done'] = True; return 'HOLD_FIXED29'
        return None
    if b is None or i < 11: h['neg'] = 0; return None
    px = t.q[i - 10:i + 1, j, 3]; xx = t.close[i - 10:i + 1]; dp = np.diff(px); dx = np.diff(xx); ok = np.isfinite(dp) & np.isfinite(dx)
    if ok.sum() < 8 or np.dot(dx[ok], dx[ok]) <= 0 or not np.isfinite([t.close[i], t.close[i - 3]]).all():
        h['neg'] = 0; diag(st, kind='HOLD_UNKNOWN29', i=i, gid=g['id']); return None
    beta = float(np.dot(dx[ok], dp[ok]) / np.dot(dx[ok], dx[ok])); res = dp[ok] - beta * dx[ok]
    drift = min(0., float(np.median(res))); sd = float(np.std(res, ddof=1)) if ok.sum() > 1 else 0.
    pred = x['H'] * (beta * (t.close[i] - t.close[i - 3]) / 3 + drift)
    q = sum(z['open'] for z in g['positions'] if z['open'] and z['j'] == j) * sp.lot
    later = max(0., b + pred)
    lb = (pred - x['u'] * sd * math.sqrt(x['H'])) * q - (L4.fee(sp, later, q, False) - L4.fee(sp, b, q, False))
    if x['mode'] == 'DOUBLE':
        ask = L4.ask_of(float(t.q[i, j, 3])); lb -= (ask - b) * q + L4.fee(sp, ask, q, True) + L4.fee(sp, b, q, False)
    naive = x['H'] * float(np.mean(dp[ok]))
    h['neg'] = h['neg'] + 1 if lb < 0 else 0
    diag(st, kind='HOLD_READ29', i=i, gid=g['id'], pred=round(pred, 4), lb=round(lb, 2), sd=round(sd, 4), beta=round(beta, 4), naive=round(naive, 4), bid=b)
    if h['neg'] >= 2: h['done'] = True; return 'HOLD_VALUE29'
    return None
