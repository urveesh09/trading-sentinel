"""Default-off round-36 management. Installed over the round-34 hook module (round-35 pattern).

A campaign whose sealed plan carries `policy36` is managed by `decide36` instead of the inherited
LEASE decision. Original safety always outranks the adaptive exits:
  1. inherited flat at 15:14 (rule.flat);
  2. inherited native safety (premium stop, underlying stop) with the trailing lock disabled;
  3. the policy's net stop, tested on the bar LOW bid (a stop wins any ambiguous OHLC tie);
  4. the policy's target (net target on the CLOSE bid, or a premium tail on the close bid);
  5. the policy horizon (minutes since fill; the inherited HORIZON22 age convention).
Settings key `r36.manage` adds one family plugin (EN375-EN378) that is consulted only after
every inherited/policy exit has declined to act. `r36.bundle` (EN380) adds the sleeve quotas.
Without `policy36`/`r36` every path is the unchanged inherited one.
"""
from contextlib import contextmanager
import math
import numpy as np
import round36 as R

E = R.E; H = E.H29; L4 = R.L4; DATA = R.DATA
NAMES = ('opened', 'native_decide', 'after', 'add', 'policy_due', 'quota_cap', 'plan_cap')
BASE = {n: getattr(H, n) for n in NAMES}   # rebound to the then-current hooks at install()
HEADS = {}                                 # (spec name, und) -> {day: head info}; filled by run36


def cfg(st): return st['settings'].get('r36') or {}
def manage(st): return cfg(st).get('manage') or {}
def policy(g): return g.get('policy36')
def native(t): return bool(getattr(t, 'native32', False))
def openlots(g): return sum(p['open'] for p in g['positions'])


def day_key(t):
    if native(t): return {'NIFTY_PARTIAL': 'NIFTY'}.get(t.und, t.und), 'N:' + t.day
    return t.und, t.day


def head(name, t):
    und, day = day_key(t); return HEADS.get((name, und), {}).get(day)


def new_state(t, i, g, o=None):
    lim = float(o['plan']['limit']) if o is not None and o['plan'].get('limit') is not None else float(g['anchor']['entry'])
    z = dict(peak_net=0., peak_minute=float(g['entry_minute']), reviews=0, hits=0, x0=None, sigma0=None, limit0=lim,
             armed=None, checkpoint=None, runner=None, added=False, add_due=False, last_review=None)
    if o is not None:
        m, k = (t.minute_tape24, DATA.minute_index(t, o['decided'])) if native(t) else (t, o['decided'])
        if k is not None and k >= 22 and np.isfinite(m.close[k]):
            z['x0'] = float(m.close[k]); z['sigma0'] = R.EC.sigma(m, k)
    return z


def opened(t, i, st, g, o):
    BASE['opened'](t, i, st, g, o)
    x = o['plan'].get('policy36')
    if x: g['policy36'] = dict(x)
    if (x or cfg(st)) and 'state36' not in g: g['state36'] = new_state(t, i, g, o)


def state(t, i, g):
    if 'state36' not in g: g['state36'] = new_state(t, i, g)
    return g['state36']


def low_bids(t, i, g):
    out = {}
    for p in g['positions']:
        if p['open']:
            v = t.q[i, p['j'], 2]
            if np.isfinite(v) and v > 0: out[p['j']] = L4.bid_of(float(v))
    return out


def decide36(t, i, st, g, bids):
    x = g['policy36']; p = g['anchor']; r = g['r']; sp = L4.spec_of(t)
    bid = bids.get(p['j']); now = float(t.minute[i]); lots = openlots(g)
    if bid is None: return ('FLAT_TIME', lots) if now >= r.flat else (None, lots)
    if now >= r.flat: return 'FLAT36', lots
    why, _ = E.M16.safety(sp, t, i, p, r, bid, t.q[i, p['j']], True)
    if why: return why, lots
    net = E.I.net(sp, g, bids)
    lows = low_bids(t, i, g)
    if x.get('sl') is not None and all(q['j'] in lows for q in g['positions'] if q['open']):
        if E.I.net(sp, g, lows) <= -x['sl'] * g['R']: return 'STOP36', lots
    runner = manage(st).get('kind') == 'RUNNER'
    z = state(t, i, g)
    if x['kind'] == 'BARRIER' and not runner and net >= x['tp'] * g['R']: return 'TARGET36', lots
    if x['kind'] == 'TAIL' and bid >= (1 + x['gain']) * p['entry']: return 'TAIL36', lots
    if not (runner and z.get('runner')) and now - g['entry_minute'] >= x['H']: return 'HORIZON36', lots
    return None, lots


def native_decide(t, i, st, g, bids, default):
    if policy(g): return BASE['native_decide'](t, i, st, g, bids, decide36)
    return BASE['native_decide'](t, i, st, g, bids, default)


# ------------------------------------------------------------------ family plugins
def review_due(t, i, st, g):
    """Minute lane: every bar. Native lane: at most every 15 seconds of elapsed time."""
    if not native(t): return True
    z = state(t, i, g); now = int(t.seconds24[i])
    if z['last_review'] is not None and now - z['last_review'] < 15: return False
    z['last_review'] = now; return True


def held_x(t, i, g, bids, net):
    """Twelve held-state features: eight base features of the held contract (last complete minute
    on the native lane) + elapsed/134, net/R, peak net/R, minutes since the peak/134."""
    import actions36 as A
    p = g['anchor']; m, k = (t.minute_tape24, DATA.minute_index(t, i) - 1) if native(t) else (t, i)
    z = state(t, i, g); now = float(t.minute[i])
    if net > z['peak_net']: z['peak_net'], z['peak_minute'] = net, now
    if k is None or k < 22: return None
    v, why = A.features(m, k, g['d'], p['j'], dict(limit=z['limit0']))
    if v is None: return None
    return [float(a) for a in v] + [(now - g['entry_minute']) / 134., net / g['R'], z['peak_net'] / g['R'], (now - z['peak_minute']) / 134.]


def predict(name, t, x):
    """(mean, conservative = mean - cushion, head info); None unless the head is READY."""
    from forecast36 import apply_linear
    h = head(name, t)
    if h is None or h.get('status') != 'READY' or x is None: return None, None, h
    v = apply_linear(h['head'], x); return v, (None if h.get('cushion') is None else v - h['cushion']), h


def stalled(t, i, g):
    k = R.P.R.S32.at(t, i, 240)
    return k is not None and np.isfinite([t.close[k], t.close[i]]).all() and g['d'] * (t.close[i] - t.close[k]) <= 0


def plug_winner(t, i, st, g, bids, net, x):
    z = state(t, i, g); ctl = x.get('control'); hx = held_x(t, i, g, bids, net)
    if z['armed'] is None and (ctl == 'UNARMED' or net >= x['arm_R'] * g['R']): z['armed'] = float(t.minute[i])
    if z['armed'] is None: return None, None
    if x['trigger'] == 'FIXED_HOLD':
        return ('HOLD_END36', openlots(g)) if float(t.minute[i]) - z['armed'] >= x['hold'] else (None, None)
    hold_v = None
    if x['trigger'] in ('VALUE_NEGATIVE', 'BOTH'):
        _, hold_v, _ = predict('HEAD:CONT', t, hx)
    s_ = stalled(t, i, g); val = hold_v is not None and hold_v < 0
    fire = {'STALL': s_, 'VALUE_NEGATIVE': val, 'BOTH': s_ and val}[x['trigger']]
    z['hits'] = z['hits'] + 1 if fire else 0
    return ('BANK36', openlots(g)) if z['hits'] >= 2 else (None, None)


def plug_runner(t, i, st, g, bids, net, x):
    z = state(t, i, g); p = g['anchor']; bid = bids.get(p['j']); ctl = x.get('control')
    hx = held_x(t, i, g, bids, net)
    if bid is None: return None, None
    if z['runner'] is not None:
        if bid >= 2 * z['runner']['bid']: return 'RUNNER_TAIL36', openlots(g)
        if float(t.minute[i]) - z['runner']['minute'] >= 12: return 'RUNNER_TIME36', openlots(g)
        return None, None
    if z['checkpoint'] is not None or bid < (1 + x['checkpoint_gain']) * p['entry']: return None, None
    z['checkpoint'] = float(t.minute[i]); lots = openlots(g)
    if ctl == 'SELL_ALL': return 'CHECK_SELL36', lots
    keep = 1 if lots == 1 else int(math.floor(x.get('runner_fraction', .25) * lots))
    if keep <= 0: return 'CHECK_SELL36', lots
    if ctl != 'ALWAYS':
        name = f"HEAD:CHECK{float(x['checkpoint_gain'])}"; h = head(name, t)
        if h is None or h.get('status') != 'READY':
            st['trace'].append(dict(i=i, event='RUNNER_NOT_ADAPTED36', gid=g['id'])); return None, None
        mean, cons, _ = predict(name, t, hx); v = mean if x['retain'] == 'MEAN' else cons
        if v is None or v <= 0: return 'CHECK_SELL36', lots
    z['runner'] = dict(bid=float(bid), minute=float(t.minute[i]), kept=keep)
    st['trace'].append(dict(i=i, event='RUNNER_KEEP36', gid=g['id'], kept=keep, lots=lots))
    return ('RUNNER_BANK36', lots - keep) if lots - keep > 0 else (None, None)


def plug_invalid(t, i, st, g, bids, net, x):
    z = state(t, i, g); ctl = x.get('control'); hx = held_x(t, i, g, bids, net)
    if z['x0'] is None or z['sigma0'] is None or not np.isfinite(t.close[i]): return None, None
    damage = g['d'] * (float(t.close[i]) - z['x0']) <= -x['damage_sigma'] * z['sigma0']
    loss = net <= -.10 * g['R']
    model = False
    if ctl != 'STRUCTURE_ONLY':
        mean, _, _ = predict('HEAD:CONT', t, hx); model = mean is not None and mean < 0
    fire = loss and {'STRUCTURE_ONLY': damage, 'MODEL_ONLY': model}.get(ctl, damage and model)
    z['hits'] = z['hits'] + 1 if fire else 0
    return ('INVALID36', openlots(g)) if z['hits'] >= x['persistent_reviews'] else (None, None)


def plug_add(t, i, st, g, bids, net, x):
    z = state(t, i, g); ctl = x.get('control'); hx = held_x(t, i, g, bids, net)
    if ctl in ('NO_ADD', 'LARGER_INITIAL') or z['added'] or net < x['gain_R'] * g['R']: return None, None
    z['added'] = True
    if ctl == 'GAIN_ONLY': ok = True
    else:
        mean, cons, _ = predict(f"HEAD:ADD{x['gain_R']}", t, hx)
        v = mean if x['add_value'] == 'MEAN' else cons; ok = v is not None and v > 0
    st['trace'].append(dict(i=i, event='ADD36_ASSESS', gid=g['id'], ok=bool(ok)))
    if ok: z['add_due'] = True
    return None, None


PLUGINS = {'WINNER': plug_winner, 'RUNNER': plug_runner, 'INVALID': plug_invalid, 'ADD': plug_add}


def after(t, i, st, g, bids, why, qty):
    why, qty = BASE['after'](t, i, st, g, bids, why, qty)
    x = manage(st)
    if not x or why is not None or g['sell'] is not None or g.get('role34', 'P') != x.get('role', 'P'): return why, qty
    if not review_due(t, i, st, g): return why, qty
    if any(p['j'] not in bids for p in g['positions'] if p['open']): return why, qty
    net = E.I.net(L4.spec_of(t), g, bids); state(t, i, g)['reviews'] += 1
    st['trace'].append(dict(i=i, event='REVIEW36', gid=g['id']))
    w, q = PLUGINS[x['kind']](t, i, st, g, bids, net, x)
    return (w, q) if w else (why, qty)


def add(t, i, st, submit):
    BASE['add'](t, i, st, submit)
    if manage(st).get('kind') != 'ADD': return
    for g in st['groups']:
        z = g.get('state36') or {}
        if g['closed_i'] is None and g['sell'] is None and z.get('add_due'):
            z['add_due'] = False; p = g['anchor']; v = t.q[i, p['j'], 3]
            if not np.isfinite(v) or v <= 0: continue
            plan = dict(i=i, d=g['d'], j=p['j'], r=g['r'], atr=p.get('atr', 1.), tag=p.get('tag', ''), meta=dict(p.get('meta') or {}),
                        limit=L4.E.down(L4.ask_of(float(v)) * 1.01), add36=True, role34=g.get('role34', 'P'))
            cap = R.E.R.paise(L4.reserve(L4.spec_of(t), plan['limit'], 1)) + 1
            ok = submit(t, i, st, plan, cap, dict(st['settings'], add_lots20='ONE'), g=g)
            st['trace'].append(dict(i=i, event='ADD36_SUBMIT' if ok else 'ADD36_UNAFFORDABLE', gid=g['id']))


def policy_due(t, i, st, pm):
    if native(t) and manage(st) and any(g['closed_i'] is None for g in st['groups']) and int(t.seconds24[i]) % 15 == 0:
        return True
    return BASE['policy_due'](t, i, st, pm)


def plan_cap(t, i, st, p, cap):
    cap = BASE['plan_cap'](t, i, st, p, cap)
    return R.E.R.paise(p['cap36']) if 'cap36' in p else cap


def quota_cap(t, i, st, p, cap, g):
    """EN380 sleeves (replaces the round-34 auxiliary split for r36 bundles only).
    PARENT_RESERVED: up to 5,000 of the day's budget belongs to the parent until 14:30.
    EQUAL_SLEEVES: each stream has half the day's budget until 14:30. From 14:30 unspent quota
    is shared. Consumed risk never returns; no quota creates cash (the bank still binds)."""
    b = cfg(st).get('bundle')
    if not b: return BASE['quota_cap'](t, i, st, p, cap, g)
    if float(t.minute[i]) >= 870: return cap
    role = g.get('role34', 'P') if g else p.get('role34', 'P')
    ids = {z['id'] for z in st['groups'] if z.get('role34', 'P') == role}
    spent = sum(e['premium'] + e['fees'] for e in st['bank']['events'] if e['side'] == 'BUY' and e['gid'] in ids)
    spent += sum(o['reservation'] for o in st['pending'] if o['plan'].get('role34', 'P') == role)
    budget = st['bank']['budget']
    if b['quota'] == 'PARENT_RESERVED':
        parent = min(R.E.R.paise(5000), budget); limit = parent if role == 'P' else budget - parent
    else:
        limit = budget // 2
    if b.get('idle') and role == 'A': limit = 0
    return min(cap, max(0, limit - spent))


@contextmanager
def install(planmap=None):
    """Install the round-36 hooks (and optionally a planmap override) for one engine call."""
    old = {n: getattr(H, n) for n in NAMES}; oldplan = R.P.S.planmap; oldbase = dict(BASE)
    BASE.update(old)
    for n in NAMES: setattr(H, n, globals()[n])
    if planmap is not None: R.P.S.planmap = planmap
    try: yield
    finally:
        for n, v in old.items(): setattr(H, n, v)
        BASE.clear(); BASE.update(oldbase); R.P.S.planmap = oldplan
