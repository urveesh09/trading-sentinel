"""Round-23 admission streams (EN241-EN245), passed to engine22.run as an explicit plan map.

TREND  central EN227 CUSUM episodes (h 3, k 0.25) only on bars where the EN239 persistent state machine
       (boundary b, hysteresis 0.10) is in TREND; exit EARLY (fixed template) or LEASE (the parent's NIFTY
       LATE-sleeve lease runner; SENSEX is already lease-managed, so LEASE equals EARLY there).
FADE   central EN227 episodes on bars with ER_10 <= cmax, buying the OPPOSITE option (fade) or, as the
       control, the episode side (continuation).
STREAMS23  the unchanged P21 parent stream plus a TREND stream in one wallet (engine22 stream22 rules).
Every other kind is the frozen round-22 dispatcher.
"""
from copy import deepcopy
from dataclasses import replace, asdict
import json
import round23 as V
import signals22 as G
import plans22 as PL22

D = V.P18.D
LATE = {}


def bind_late(books):
    """The parent's NIFTY LATE rule (unique in its own plans) with the admission window 13:00-15:00 and one slot
    (so the original picker sizes exactly as the EARLY template does); SENSEX keeps its CROSS template."""
    found = {}
    for t in books['NIFTY']:
        for p in D.plans(t, 'LEASE').values():
            if p['meta'].get('sleeve15') == 'LATE':
                found[json.dumps(asdict(p['r']), sort_keys=True, default=str)] = (p['r'], p['tag'])
    assert len(found) == 1, len(found)
    r, tag = next(iter(found.values()))
    LATE['NIFTY'] = dict(rule=replace(r, start=G.START, end=G.END, slots=1), meta=dict(sleeve15='LATE'), tag=tag)
    LATE['SENSEX'] = deepcopy(G.TEMPLATE['SENSEX'])
    return {u: dict(rule=asdict(z['rule']), meta=z['meta'], tag=z['tag']) for u, z in LATE.items()}


def plan(t, i, d, label, exit_='EARLY', **extra):
    p = G.new_plan(t, i, d, label, **extra)
    if p is None or exit_ == 'EARLY': return p
    z = LATE[t.und]
    p.update(r=z['rule'], tag=z['tag'], meta=dict(z['meta'], entry22=label))
    return p


def side(kind, t, i, d):
    if kind == 'OPPOSITE': return -d
    if kind == 'RANDOM': return 1 if G.coin('SIDE23', t.und, t.day, int(i)) < .5 else -1
    return d


def trend_events(t, b, w=.10):
    state = G.router_states(t, b, w)
    return {i: d for i, d in G.cusum(t, 3, .25).items() if state.get(i) == 'TREND'}


def fade_events(t, cmax):
    out = {}
    for i, d in G.cusum(t, 3, .25).items():
        e = G.er(t, i, 10)
        if e is not None and e <= cmax: out[i] = d
    return out


def build(t, events, label, exit_='EARLY', sidekind=None, **extra):
    out = {}
    for i, d in sorted(events.items()):
        p = plan(t, i, side(sidekind, t, i, d), label, exit_, **extra)
        if p is not None: out[i] = p
    return out


def planmap(t, s):
    e = s.get('entry22')
    if not e or e['kind'] not in ('TREND', 'FADE', 'STREAMS23', 'UNGATED'):
        return PL22.planmap(t, s) if e else D.plans(t, s['parent'])
    key = json.dumps(['R23', e, bool(s.get('warmup22'))], sort_keys=True)
    c = G.C(t).setdefault('plans', {})
    if key in c: return c[key]
    k = e['kind']
    if k == 'TREND': out = build(t, trend_events(t, e['b']), 'EN241', e['exit'], e.get('side'))
    elif k == 'UNGATED': out = build(t, G.cusum(t, 3, .25), 'EN241_UNGATED', e['exit'])
    elif k == 'FADE':
        sk = 'OPPOSITE' if e.get('side', 'FADE') == 'FADE' else 'RANDOM' if e.get('side') == 'RANDOM' else None
        out = build(t, fade_events(t, e['cmax']), 'EN244', 'EARLY', sk)
    else:
        out = {i: dict(p, stream22='N') for i, p in build(t, trend_events(t, e['b']), 'EN243_TREND', e['exit']).items()}
        out.update({i: dict(p, stream22='P') for i, p in D.plans(t, 'LEASE').items()})
    c[key] = out
    return out
