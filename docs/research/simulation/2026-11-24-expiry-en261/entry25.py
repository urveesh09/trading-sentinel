"""Round-25 opportunity streams. One immutable master stream per base; policies only veto its event ids.

EN267  B's index-only master events classified by a short futures move over W s:
       AGREES / OPPOSES / NEUTRAL (inclusive noise band) / UNAVAILABLE (stale endpoint, <80% 60 s coverage,
       missing noise). AGREES pass, OPPOSES veto, NEUTRAL/UNAVAILABLE use the registered fallback
       (INDEX_ONLY passes; INDEX_OPTIONS uses round 24's frozen option-response predicate).
EN269  EN243:0006's strict stream kept only where EN246's state policy agrees; parent plans unchanged.
Everything else uses the base's round-24 planmap unchanged."""
import math
import numpy as np
import round25 as V
import families25 as F
S = V.S24; C = V.C24; D24 = V.D24
CAL = {}


def cache(t):
    if not hasattr(t, 'cache25'): t.cache25 = {}
    return t.cache25


def base_plans(t, name):
    return S.planmap(t, F.REG24[F.BASE24[name]])


def coverage(t, i, unit='5S'):
    """Share of the preceding 60 s holding a new futures observation: per 5 s decision bin (registered) or per
    second (COVERAGE_1S control). A held as-of copy is never a new observation."""
    ks = np.arange(i - 59, i + 1)
    if ks[0] < 0: return 0.
    new = t.fage24[ks] <= 1
    return float(np.mean(new)) if unit == '1S' else float(np.mean(new.reshape(12, 5).any(axis=1)))


def evidence(t, i, d, W, band, unit='5S'):
    """Futures evidence class at master event i (native seconds only)."""
    if not C.native(t): return 'UNAVAILABLE', None
    k = i - W; Fx = t.f[:, 3]; age = t.fage24
    if k < 0 or not np.isfinite([Fx[i], Fx[k]]).all() or age[i] > 5 or age[k] > 5: return 'UNAVAILABLE', 'STALE_ENDPOINT'
    if coverage(t, i, unit) < .80: return 'UNAVAILABLE', 'COVERAGE'
    s5 = S.feature(t, i)['sf']
    if s5 is None or s5 <= 0: return 'UNAVAILABLE', 'NOISE'
    sW = s5 * math.sqrt(W / 5); z = d * (float(Fx[i]) - float(Fx[k]))
    if z > band * sW: return 'AGREES', round(z / sW, 4)
    if z < -band * sW: return 'OPPOSES', round(z / sW, 4)
    return 'NEUTRAL', round(z / sW, 4)


def keep267(t, i, p, x, ctl):
    cls, why = evidence(t, i, p['d'], x['W'], x['band'], '1S' if ctl == 'COVERAGE_1S' else '5S')
    p['meta'] = dict(p['meta'], evidence25=dict(cls=cls, why=why))
    if ctl == 'RANDOM_VETO':
        q = CAL.get('267', {}).get(f"{x['W']}|{x['band']}")
        return q is None or S.G.coin('VETO25', t.day, int(i), x['W'], x['band']) >= q
    if cls == 'AGREES': return True
    if cls == 'OPPOSES': return False
    if ctl == 'REQUIRE_AGREE': return False
    if ctl == 'VETO_UNAVAILABLE': return cls == 'NEUTRAL'
    if x['fallback'] == 'INDEX_ONLY': return True
    return bool(S.option_response(t, i, p['d'], age=5)[0])


def keep269(t, x):
    """Minute bars kept by EN246's state policy (same router / CUSUM base as EN243:0006's strict stream)."""
    m = t.minute_tape24 if C.native(t) else t
    return set(S.state246(m, x, '').keys()) if not C.native(t) else {int(z['episode']) for z in S.state246(t, x, '').values()}


def planmap(t, c):
    key = ('PLANMAP25', F.signature(c))
    if key in cache(t): return cache(t)[key]
    f, x, z = c.family, c.x, c.control
    comps = F.components(F.settings(c))
    if c.family == 0:
        out = base_plans(t, c.base)
    elif 267 in comps:
        y = comps[267]; ctl = y.get('control', '')
        out = {}
        for i, p in base_plans(t, 'B').items():
            q = dict(p)
            if keep267(t, i, q, y, ctl): out[i] = q
    elif f == 269:
        allp = base_plans(t, 'S60')
        if z == 'OLD_STATE': out = dict(allp)
        else:
            keep = keep269(t, x)
            out = {}
            for i, p in allp.items():
                if p.get('stream22') != 'N':
                    if z != 'STREAM_ONLY': out[i] = p
                    continue
                k = int(p.get('minute_reference24', i))
                if k in keep: out[i] = p
    else:
        out = base_plans(t, c.base)
    cache(t)[key] = out
    return out
