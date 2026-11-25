"""Causal plan maps for round 29. Reference configurations use their archived plan-map functions unchanged;
new cells compose the exact archived components (P23 h3 trend events, S27.pays cost gate, EN295 h2 detector)."""
import json
import numpy as np
import round29 as V
import families29 as F
G = V.G; P = V.P23; S27 = V.S27; L4 = V.L4


def cache(t): return t.__dict__.setdefault('cache29', {})


def archived(t, c, s):
    rnd, cid, _ = F.REFS[c.control]
    if rnd == 'R28': return V.Q28.planmap(t, V.Q28.REG[cid])
    return V.Q27.planmap(t, V.Q27.REG[cid])


def gate(t, pm, h):
    """EN287 forecast gate at one-lot cost (S27.pays, horizon 2), the archived function at hurdle h."""
    return {i: p for i, p in pm.items() if S27.pays(t, i, p, dict(horizon_minutes=2, cost_hurdle=h), '')}


def forecast(t, i, j, d):
    """S27.pays' per-unit gross forecast for contract j at bar i (None when pays would refuse on data/sign)."""
    if i < 11: return None
    px = t.q[i - 10:i + 1, j, 3]; xx = t.close[i - 10:i + 1]
    dp = np.diff(px); dx = np.diff(xx); ok = np.isfinite(dp) & np.isfinite(dx)
    if ok.sum() < 8 or np.dot(dx[ok], dx[ok]) <= 0: return None
    beta = float(np.dot(dx[ok], dp[ok]) / np.dot(dx[ok], dx[ok]))
    if d * beta <= 0: return None
    residual = min(0, float(np.median(dp[ok] - beta * dx[ok])))
    return 2 * max(0, beta * (t.close[i] - t.close[i - 3]) / 3 + residual)


def scouts(t, strict):
    """EN295's independent h2 trend detector; h2-only bars (no canonical h3 plan on the bar) become scouts."""
    state = G.router_states(t, .60, .10)
    ev = {i: d for i, d in G.cusum(t, 2, .25).items() if state.get(i) == 'TREND'}
    early = P.build(t, ev, 'SCOUT29', 'LEASE')
    out = {i: dict(p, role29='SCOUT') for i, p in early.items() if i not in strict}
    out.update({i: dict(p, role29='STRICT') for i, p in strict.items()})
    return out


def aux(t, strict, y, s):
    """EN306: canonical h3 raw events while the router is UNCERTAIN, remembered until the first later
    transition into confirmed TREND within the TTL (or, for NO_TRANSITION, the first agreeing bar)."""
    state = G.router_states(t, .60, .10); raw = G.cusum(t, 3, .25); out = {}; cues = []; used = set(); log = []
    for i in range(1, t.n - 1):
        cues = [q for q in cues if i - q['i'] <= y['ttl'] and q['i'] not in used]
        if i in raw and state.get(i) == 'UNCERTAIN':
            cues.append(dict(i=i, d=raw[i]))
            log.append(dict(event='CUE', i=i, d=int(raw[i])))
        if not cues: continue
        if y['transition']: ready = state.get(i) == 'TREND' and state.get(i - 1) != 'TREND'
        else: ready = True
        if not ready: continue
        d = V.S27.direction(t, i)
        same = [q for q in cues if q['d'] == d] if d is not None else []
        for q in cues:
            if q not in same and y['transition']: used.add(q['i']); log.append(dict(event='DROP_OPPOSITE', i=i, cue=q['i']))
        if not same:
            if y['transition']: cues = []
            continue
        q = same[-1]
        for z in same: used.add(z['i'])
        cues = []
        if i in strict: log.append(dict(event='CANONICAL_SAME_BAR', i=i, cue=q['i'])); continue
        if y['anchor'] == 'ORIGINAL_CUE':
            p = P.plan(t, q['i'], q['d'], 'EN306', 'LEASE')
            if p is None: continue
            p = dict(p, frozen_i29=int(q['i']))
        else:
            p = P.plan(t, i, q['d'], 'EN306', 'LEASE')
            if p is None or not S27.pays(t, i, p, dict(horizon_minutes=2, cost_hurdle=1.5), ''):
                log.append(dict(event='GATE_REFUSE', i=i, cue=q['i'])); continue
        out[i] = dict(p, stream29='AUX', role29='AUX', cue29=dict(i=int(q['i']), d=int(q['d']), at=int(i)))
        log.append(dict(event='AUX_PLAN', i=i, cue=q['i']))
    return out, log


def planmap(t, c, s):
    if c.kind == 'REFERENCE': return archived(t, c, s)
    r = s['r29']; key = json.dumps([c.id, {k: v for k, v in r.items() if k not in ('id', 'kind')}], sort_keys=True, default=str)
    z = cache(t)
    if key in z: return z[key]
    pm = P.planmap(t, s)
    g = r.get('gate29')
    if g and g['kind'] == 'ONE_LOT': pm = gate(t, pm, g['h'])
    if r.get('scout29'): pm = scouts(t, pm)
    if r.get('aux29'):
        extra, _ = aux(t, pm, r['aux29'], s)
        pm = {i: dict(p, stream29='L', role29='STRICT') for i, p in pm.items()}
        pm.update(extra)
    z[key] = pm
    return pm
