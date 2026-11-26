"""Dated action population and causal features (CONTRACT36). No outcome is read here.

An action is (index, day, decision bar i, side d, contract j). It is created on the fixed
three-minute clock 13:00..14:57 (GRID3) or at an EC2 source episode, independently of any
fill. Contracts: the inherited original picker at caps 2,500/5,000, one strike nearer and the
ATM strike of the same kind, all sealed with the inherited no-chase limit down(ask*1.01).
Every feature uses bars <= i only; unknown inputs make the feature vector UNKNOWN.
"""
import math
import numpy as np
from dataclasses import replace
import round36 as R

EC, L4 = R.EC, R.L4
NAMES = ('ret1', 'ret3', 'eff10', 'basis3', 'opt_resid1', 'dist', 'time_left', 'cost_reserve')
CAPS = (2500, 5000)


def sigma(t, i):
    """Lagged noise: RMS of the 20 index increments ending at bar i-1 (>=16 known)."""
    return EC.sigma(t, i)


def bid(t, i, j):
    v = t.q[i, j, 3]
    return L4.bid_of(float(v)) if np.isfinite(v) and v > 0 else None


def beta(t, i, j, n=20, need=16):
    """Empirical option response: through-origin slope of bid increments on index increments,
    the n paired increments ending at bar i-1. Not a Greek."""
    if i < n + 1: return None
    c = t.close[i - n - 1:i]; q = t.q[i - n - 1:i, j, 3]
    b = np.array([L4.bid_of(float(v)) if np.isfinite(v) and v > 0 else np.nan for v in q])
    dx, dp = np.diff(c), np.diff(b); ok = np.isfinite(dx) & np.isfinite(dp)
    if ok.sum() < need: return None
    dx, dp = dx[ok], dp[ok]; ss = float(dx @ dx)
    return None if ss <= 0 else float(dx @ dp / ss)


def plan_for(t, i, d, j):
    """A sealed plan for a forced contract, built exactly like economics34.choose."""
    p = EC.raw_plan(t, i, d, 'ACT36')
    if p is None: return None
    v = t.q[i, j, 3]
    if not np.isfinite(v) or v <= 0: return None
    z = dict(p, j=int(j), meta=dict(p['meta']))
    z['limit'] = L4.E.down(L4.ask_of(float(v)) * 1.01)
    z.update(frozen34=True, source_minute34=int(i))
    return z


def reserve1(t, limit):
    sp = L4.spec_of(t); return float(L4.reserve(sp, limit, 1))


def candidates(t, i, d):
    """Original/nearer/ATM pool at both caps. Returns {j: dict(plan, tags)} (deduplicated)."""
    out = {}
    if not np.isfinite(t.close[i]): return out
    x = float(t.close[i]); same = np.flatnonzero(t.kinds == d)
    for cap in CAPS:
        p = EC.choose(t, i, d, cap)
        if p is None: continue
        j0 = int(p['j']); K0 = float(t.strikes[j0])
        # one strike nearer the money on the same side; ATM = same kind nearest the index
        ks = sorted({float(t.strikes[k]) for k in same})
        toward = [k for k in ks if (k < K0 if d == 1 else k > K0)]
        near = (max(toward) if d == 1 else min(toward)) if toward else None
        atm = min(ks, key=lambda k: (abs(k - x), k)) if ks else None
        for tag, K in (('ORIG', K0), ('NEAR', near), ('ATM', atm)):
            if K is None: continue
            js = [int(k) for k in same if float(t.strikes[k]) == K]
            if not js: continue
            j = js[0]
            z = dict(p) if j == j0 else plan_for(t, i, d, j)
            if z is None: continue
            if reserve1(t, z['limit']) > cap: continue          # one lot must be affordable at this cap
            e = out.setdefault(j, dict(plan=z, tags=[]))
            e['tags'].append(f'{tag}{cap}')
    return out


def features(t, i, d, j, plan):
    """Eight causal features, or (None, reason)."""
    s = sigma(t, i)
    if s is None: return None, 'NOISE'
    c = t.close
    if i < 10 or not np.isfinite(c[i - 10:i + 1]).all(): return None, 'INDEX'
    f = t.f[:, 3]
    if not np.isfinite([f[i], f[i - 3]]).all(): return None, 'FUTURES'
    b0, b1 = bid(t, i, j), bid(t, i - 1, j)
    if b0 is None or b1 is None: return None, 'OPTION'
    be = beta(t, i, j)
    if be is None: return None, 'RESPONSE'
    q = EC.prices(t, i, j)
    if q is None: return None, 'PRICE'
    dist = float(R.HARD_EXIT - t.minute[i])
    if dist <= 0: return None, 'LATE'
    absum = float(np.abs(np.diff(c[i - 10:i + 1])).sum())
    if absum <= 0: return None, 'FLAT'
    unit = q['cost'] / q['lot']
    v = np.array([
        d * (c[i] - c[i - 1]) / s,
        d * (c[i] - c[i - 3]) / (s * math.sqrt(3)),
        d * (c[i] - c[i - 10]) / absum,
        d * ((f[i] - f[i - 3]) - (c[i] - c[i - 3])) / s,
        ((b0 - b1) - be * (c[i] - c[i - 1])) / unit,
        d * (float(t.strikes[j]) - c[i]) / (s * math.sqrt(dist)),
        dist / 134.,
        q['cost'] / reserve1(t, plan['limit']),
    ], float)
    if not np.isfinite(v).all(): return None, 'NONFINITE'
    return v, None


def index_state(t, i):
    """Unsigned physical inputs for EN367 stage 1: unadjusted ret1/ret3/eff10/basis3 and time."""
    v, why = None, None
    s = sigma(t, i); c = t.close; f = t.f[:, 3]
    if s is None or i < 10 or not np.isfinite(c[i - 10:i + 1]).all() or not np.isfinite([f[i], f[i - 3]]).all():
        return None
    absum = float(np.abs(np.diff(c[i - 10:i + 1])).sum())
    if absum <= 0: return None
    dist = float(R.HARD_EXIT - t.minute[i])
    return np.array([(c[i] - c[i - 1]) / s, (c[i] - c[i - 3]) / (s * math.sqrt(3)), (c[i] - c[i - 10]) / absum,
                     ((f[i] - f[i - 3]) - (c[i] - c[i - 3])) / s, dist / 134.], float), s


def residual(t, i, j, W):
    """Index-adjusted bid change of contract j over the last W minutes, per unit of its own cost."""
    if i < W: return None
    b0, bw = bid(t, i, j), bid(t, i - W, j)
    be = beta(t, i - W, j) if i - W > 21 else None
    q = EC.prices(t, i, j)
    if None in (b0, bw, be, q) or not np.isfinite([t.close[i], t.close[i - W]]).all(): return None
    return ((b0 - bw) - be * (t.close[i] - t.close[i - W])) / (q['cost'] / q['lot'])


def cross(t, i, d, j, W, m):
    """EN370 features: common component, directional residual, confirmed directional residual and
    the traded contract's own residual. The traded contract is excluded from the consensus."""
    K = float(t.strikes[j]); ks = sorted({float(k) for k in t.strikes[t.kinds == d]})
    if K not in ks: return None
    a = ks.index(K); nb = [ks[a - 1] if a > 0 else None, ks[a + 1] if a + 1 < len(ks) else None]
    def jof(strike, kind):
        z = np.flatnonzero((t.strikes == strike) & (t.kinds == kind)); return int(z[0]) if len(z) else None
    opp = jof(K, -d); same = [jof(k, d) for k in nb if k is not None]
    if opp is None or len(same) < 2 or None in same: return None
    def comps(k, w):
        ro = residual(t, k, opp, w); rs = [residual(t, k, z, w) for z in same]
        if ro is None or None in rs: return None
        side = float(np.mean(rs)); return (side + ro) / 2, (side - ro) / 2
    z = comps(i, W)
    if z is None: return None
    own = residual(t, i, j, W)
    if own is None: return None
    signs = []
    for k in range(i - m + 1, i + 1):
        y = comps(k, 1)
        if y is None: return None
        signs.append(np.sign(y[1]))
    confirmed = z[1] if len(set(signs)) == 1 and signs[0] == np.sign(z[1]) and signs[0] != 0 else 0.
    return np.array([z[0], z[1], confirmed, own], float)


def shock_state(t, i):
    """EN371 inputs: lag-1 autocorrelation of the 20 increments ending at i-1, shock-signed ER10 and
    the shock size in noise units. Shock = sign of the last one-minute index change."""
    s = sigma(t, i); c = t.close
    if s is None or i < 22 or not np.isfinite(c[i - 21:i + 1]).all(): return None
    shock = int(np.sign(c[i] - c[i - 1]))
    if not shock: return None
    r = np.diff(c[i - 21:i])
    if np.std(r[1:]) <= 0 or np.std(r[:-1]) <= 0: return None
    ac = float(np.corrcoef(r[1:], r[:-1])[0, 1])
    absum = float(np.abs(np.diff(c[i - 10:i + 1])).sum())
    if absum <= 0 or not np.isfinite(ac): return None
    return shock, np.array([ac, shock * (c[i] - c[i - 10]) / absum, abs(c[i] - c[i - 1]) / s], float)


def ec2_episodes(t, cap=2500):
    """Fixed EC2 source episodes (EN344:0004 economical map), sealed exactly as archived."""
    return {int(i): p for i, p in R.P.S.economical(t, 2, True, cap).items()}


def population(t, scope_settings, cfg):
    """All GRID3 and EC2 actions of one tape. Requires the run34 scope context."""
    rows = []
    for i in np.flatnonzero(np.isin(t.minute, R.CLOCKS)):
        i = int(i)
        for d in (1, -1):
            for j, e in candidates(t, i, d).items():
                rows.append(dict(pop='GRID3', i=i, d=d, j=j, tags=e['tags'], plan=e['plan']))
    for i, p in ec2_episodes(t).items():
        rows.append(dict(pop='EC2', i=i, d=int(p['d']), j=int(p['j']), tags=['EC2'], plan=p))
    for r in rows:
        v, why = features(t, r['i'], r['d'], r['j'], r['plan'])
        r['x'] = None if v is None else [float(a) for a in v]; r['unknown'] = why
        r['R0'] = reserve1(t, r['plan']['limit']); r['limit'] = float(r['plan']['limit'])
        r['minute'] = float(t.minute[r['i']]); r['strike'] = float(t.strikes[r['j']])
    return rows
