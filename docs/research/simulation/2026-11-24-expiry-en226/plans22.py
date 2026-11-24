"""Round-22 admission streams: settings['entry22'] -> {decision bar: plan}.

Plans without a contract ('raw22' and no 'j') are priced by the engine's picker at the decision bar against
the declared cap and the actual room. Learned admissions (EN233) carry the contract their features used.
Warm-up families (learned / training-median) buy nothing on the first 60 sessions of each index.
"""
import json
import round22 as V
import signals22 as G

D = V.P18.D
WARM = 60


def warm(t, s): return bool(s.get('warmup22')) and t.sess22 < WARM


def side(kind, t, i, d):
    if kind == 'OPPOSITE': return -d
    if kind == 'RANDOM': return 1 if G.coin('SIDE22', t.und, t.day, int(i)) < .5 else -1
    return d


def build(t, events, label, sidekind=None, **extra):
    out = {}
    for i, d in sorted(events.items()):
        p = G.new_plan(t, i, side(sidekind, t, i, d), label, **extra)
        if p is not None: out[i] = p
    return out


def swing_plans(t, theta, target, variant='GATED', label='EN230'):
    out = {}
    for i, (d, mid) in sorted(G.swing_events(t, theta, variant).items()):
        p = G.new_plan(t, i, d, label, exit22=dict(kind='SWING', mode=target, mid=mid, theta=theta, cap=12))
        if p is not None: out[i] = p
    return out


def preset(t, row, label, **extra):
    """A plan whose contract was fixed when its features were computed (cap 2,500, cash 30,000)."""
    p = G.new_plan(t, row['i'], row['s'], label, **extra)
    if p is None: return None
    p.update(j=row['j'], limit=row['limit'], meta=dict(row['meta'], entry22=label))
    return p


def planmap(t, s):
    key = json.dumps([s['entry22'], bool(s.get('warmup22'))], sort_keys=True)
    c = G.C(t).setdefault('plans', {})
    if key in c: return c[key]
    e = s['entry22']; k = e['kind']
    if warm(t, s): out = {}
    elif k == 'PARENT': out = {i: dict(z) for i, z in G.parent_raw(t).items()}
    elif k == 'PARENT_FIXED': out = build(t, {i: z['d'] for i, z in G.parent_raw(t).items()}, 'PARENT_FIXED')
    elif k == 'PARENT_CACHE': out = {i: dict(p) for i, p in D.plans(t, 'LEASE').items()}
    elif k == 'CUSUM': out = build(t, G.cusum(t, e['h'], e['k']), 'EN227', e.get('side'))
    elif k == 'MOMENTUM': out = build(t, G.momentum(t, G.CAL['momentum_q'][t.und][f"{e['h']}|{e['k']}"]), 'EN227_MOMENTUM')
    elif k == 'BREAKOUT': out = build(t, G.breakout_admits(t, e['n'], e['ext'], e['variant']), 'EN228')
    elif k == 'REVERSAL': out = build(t, G.reversal(t, e['s'], e['m'], e['variant']), 'EN229')
    elif k == 'SWING': out = swing_plans(t, e['theta'], e['target'], e['variant'])
    elif k == 'OI': out = build(t, G.oi_events(t, e['rep'], e['stance'], e['W'], e['center'], e['stratum']), 'EN231')
    elif k == 'UNION231': out = build(t, G.union_episodes(t, e['stratum']), 'EN231_UNION')
    elif k == 'FIXED233':
        out = {}
        for row in G.candidates(t):
            if row['s'] == row['episode'] and row['i'] not in out:
                p = preset(t, row, 'EN233_FIXED')
                if p is not None: out[row['i']] = p
    elif k == 'MODEL233':
        import models22
        out = models22.plans233(t, e)
    elif k == 'CAND233': out = build(t, G.union_episodes(t), 'EN234')
    elif k in ('ROUTER', 'UNION239'):
        trend = build(t, G.cusum(t, 3, .25), 'EN239_TREND'); rot = swing_plans(t, 2, 'MID', 'GATED', 'EN239_ROTATION')
        if k == 'UNION239':
            out = dict(rot); out.update(trend)
        else:
            state = G.router_states(t, e['b'], e['w']); out = {}
            for i, p in rot.items():
                if state.get(i) == 'ROTATION': out[i] = p
            for i, p in trend.items():
                if state.get(i) == 'TREND': out[i] = p
    elif k == 'STREAMS':
        out = {i: dict(p, stream22='N') for i, p in build(t, G.cusum(t, 3, .25), 'EN238_NEW').items()}
        out.update({i: dict(p, stream22='P') for i, p in D.plans(t, 'LEASE').items()})
    else:
        raise KeyError(k)
    c[key] = out
    return out
