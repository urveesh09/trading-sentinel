"""Round-26 hooks: wrappers around hooks25 (called by the frozen engine25 by module attribute).
Inert unless the settings carry limit26 / retry26.
  limit26  initial-entry limit = min(inherited limit, down(decision ask x (1 + cap))); scope STREAM = new stream only
  retry26  after a refused initial fill, a new marketable submission at the SAME capped limit at each following bar
           for up to W minutes while the trend state holds (router TREND and same-signed 10-minute index/futures
           moves). Each retry is a submission (max 6/day); the campaign slot stays the same campaign."""
from copy import deepcopy
import numpy as np
import round26 as V
L4 = V.L4; C = V.C24; G = V.G; H25 = V.H25
import risk17 as R
ORIG = {}


def install():
    V.X25.install()
    if 'entry_plan' in ORIG: return
    ORIG['entry_plan'] = H25.entry_plan; ORIG['rejected'] = H25.rejected
    H25.entry_plan = entry_plan; H25.rejected = rejected


def entry_plan(t, i, z, settings):
    z = ORIG['entry_plan'](t, i, z, settings)
    x = settings.get('limit26')
    if not x or (x['scope'] == 'STREAM' and z.get('stream22') != 'N'): return z
    P0 = L4.ask_of(float(t.q[i, z['j'], 3])); lim = min(L4.E.down(P0 * (1 + x['cap'])), z['limit'])
    z['meta'] = dict(z['meta'], limit26=dict(P0=P0, original=z['limit'], limit=lim))
    z['limit'] = lim
    return z


def trend_holds(t, i, d, x):
    if i < 10 or G.router_states(t, x['b'], x['w']).get(i) != 'TREND': return False
    a = np.array([t.close[i], t.close[i - 10], t.f[i, 3], t.f[i - 10, 3]], float)
    return bool(np.isfinite(a).all() and d * (a[0] - a[1]) > 0 and d * (a[2] - a[3]) > 0)


def rejected(t, i, st, o, left, submit):
    ORIG['rejected'](t, i, st, o, left, submit)
    x = st['settings'].get('retry26')
    if not x: return
    plan = o['plan']; first = o.get('first26', o['decided']); d = plan['d']
    alive = (float(t.minute[i]) - float(t.minute[first]) <= x['W'] and C.open_minute(t, i) < plan['r'].end
             and i < t.n - 2 and st['buys'] < 6)
    if not alive or not trend_holds(t, i, d, x):
        st['trace'].append(dict(i=int(i), event='RETRY_END26', gid=o['gid'], alive=bool(alive))); return
    q = deepcopy(plan); q['i'] = int(i)
    saved = st['pending']; st['pending'] = []
    try: ok = submit(t, i, st, q, R.paise(st['settings']['initial_cap']), st['settings'])
    finally: new = st['pending']; st['pending'] = saved
    for z in new: left.append(dict(z, first26=first))
    st['trace'].append(dict(i=int(i), event='RETRY26' if ok else 'RETRY_SUBMIT_FAILED26', gid=o['gid'], limit=float(q['limit'])))
