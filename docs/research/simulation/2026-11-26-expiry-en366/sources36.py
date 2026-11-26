"""Plan maps for round-36 cases, built only from frozen forecast outputs and causal contracts.

The admitted action at a clock is the one with the highest conservative value per one-lot reserve
(ties: lower reserve, then lower contract index), among actions whose value is > 0. The engine
then enforces capacity, campaign limits, cooldown and affordability. Plans are rebuilt from the
tape at trading time with the same sealed contract/limit as the labelled action.
"""
import math
import numpy as np
import round36 as R
import actions36 as A
import labels36 as L
import specs36 as SP

P = R.P; L4 = R.L4
_SPEC = {}


def spec(name, und):
    k = (name, und)
    if k not in _SPEC: _SPEC[k] = SP.get(name, und)
    return _SPEC[k]


def und_of(t): return SP.NATIVE_INDEX.get(t.und, t.und) if getattr(t, 'native32', False) else t.und


def key_of(t): return ('N:' + t.day) if getattr(t, 'native32', False) else t.day


def spec_name(c):
    x = c.x; f = c.family; ctl = x.get('control')
    if f in (368, 369):
        if f == 369 and ctl == 'V0EXIT': return f"VAL:{x['policy']}"
        return f"VAL:{x['policy']}"
    if f == 370:
        part = {'V0SAME': 'V0SAME', 'OWN': 'OWN', 'COMMON': 'COMMON', 'SHUFFLED': 'SHUFFLED'}.get(ctl, 'ALL')
        return f"CROSS:{x['key']}:{part}"
    if f == 371:
        base = f"PERS:{x['state_fit_expiries']}:{float(x['switch_margin'])}"
        return base + (':' + ctl if ctl else '')
    if f == 367:
        H = x['horizon_minutes']
        if ctl == 'VELOCITY': return f'VEL:{H}'
        if ctl: return f'TWO:{H}:RIDGE:{ctl}'
        return f"TWO:{H}:{x['estimator']}"
    if f == 373: return f"POOL{x['initial_cap']}"
    return f'VAL:{L.V0_POLICY}'                      # V0-sourced families (374-380)


def values(c, und, day):
    """{action id: value} with value > 0 for this case on this day, plus the day's status."""
    z = spec(spec_name(c), und).get(day)
    if z is None: return {}, 'NOT_ON_CALENDAR'
    ctl = c.x.get('control')
    if ctl == 'CASH': return {}, 'CASH'
    if ctl in ('BASERATE', 'UNCONDITIONAL'):
        return {a: v for a, v in (z.get('base') or {}).items() if v > 0}, z.get('status')
    out = {}
    for a, p in (z.get('pred') or {}).items():
        if p is None: continue
        v = p[0] if ctl == 'UNCUSHIONED' else p[1]
        if v is not None and v > 0: out[a] = v
    return out, z.get('status')


def parse(a):
    d, i, s, j = a.split('|'); return int(i), int(s), int(j)


def choose(t, vals, rank='NET_PER_RESERVE', tags=None):
    """Per clock: the best admitted action -> plan (sealed exactly like its labelled action)."""
    by = {}
    for a, v in vals.items():
        i, d, j = parse(a); by.setdefault(i, []).append((d, j, v))
    out = {}
    for i, opts in by.items():
        best = None
        for d, j, v in opts:
            e = A.candidates(t, i, d).get(j)
            if e is None: continue
            if tags and not set(e['tags']) & set(tags): continue
            r0 = A.reserve1(t, e['plan']['limit'])
            score = (-(v / r0 if rank == 'NET_PER_RESERVE' else v), r0, j)
            if best is None or score < best[0]: best = (score, e['plan'], v)
        if best is not None:
            out[i] = dict(best[1], value36=float(best[2]), source34='V36')
    return out


def side_control(t, pm, ctl):
    """FIXED_CALL / RANDOM_SIDE: at V0's admitted clocks, the call / a seeded random side."""
    out = {}
    for i, p in pm.items():
        if ctl == 'FIXED_CALL': d = 1
        else:
            u = R.P.R.V.G.coin('SIDE36', t.und, t.day, i, 368); d = 1 if u < .5 else -1
        e = A.candidates(t, i, d)
        orig = [z for z in e.values() if 'ORIG2500' in z['tags']]
        if orig: out[i] = dict(orig[0]['plan'], source34='V36_' + ctl)
    return out


def planmap(t, c, s, cap=2500):
    """Minute or native plan map for a non-reference round-36 case."""
    native = getattr(t, 'native32', False); m = t.minute_tape24 if native else t
    und, day = und_of(t), key_of(t); x = c.x; ctl = x.get('control')
    pol = L.POLICIES[x['policy']] if x.get('policy') else None
    if c.family == 369 and ctl == 'V0EXIT': pol = L.POLICIES[L.V0_POLICY]
    if ctl in ('FIXED_CALL', 'RANDOM_SIDE'):
        from families36 import REG
        vals, _ = values(REG['EN368:0004'], und, day); base = choose(m, vals)
        pm = side_control(m, base, ctl)
    else:
        vals, _ = values(c, und, day)
        tags = None; rank = 'NET_PER_RESERVE'
        if c.family == 373:
            cp = x['initial_cap']; rank = x.get('rank', 'NET_PER_RESERVE')
            tags = {'ORIG_ONLY': (f'ORIG{cp}',), 'NEAR_ONLY': (f'NEAR{cp}',)}.get(ctl, (f'ORIG{cp}', f'NEAR{cp}', f'ATM{cp}'))
        elif c.family not in (373,):
            tags = ('ORIG2500',)
        pm = choose(m, vals, rank, tags)
    for i, p in pm.items():
        if pol is not None: p['policy36'] = dict(pol)
    return R.DATA.lift(t, pm) if native else pm


# ------------------------------------------------------------------ EN379 discrete fractional Kelly
TIERS = (0, 1250, 2500, 5000)
CASH = {}                         # set by run36.engine_run: opening spendable cash of the day


def lots_at(t, limit, spend):
    sp = L4.spec_of(t); n = 0
    while L4.reserve(sp, limit, n + 1) <= spend: n += 1
    return n


def outcomes(t, dist, cushion, limit, n):
    """Per-class payoff for n lots: one-lot magnitude rescaled with the fixed order fees, the
    cushion spread over the funded classes; plus the full-premium-loss stress state."""
    sp = L4.spec_of(t); o = sp.order
    p = np.array(dist['p'], float); m = np.array(dist['m'], float)
    funded = p[1:].sum()
    if funded > 0: m[1:] = m[1:] - cushion / funded
    pay = np.where(np.arange(5) == 0, 0., n * (m + 2 * o) - 2 * o)
    return p, pay, -float(L4.reserve(sp, limit, n))


def kelly_spend(t, dist, cushion, q, limit, wealth, kappa, cap):
    best = (0., 0)
    for s in TIERS:
        if s > cap: continue
        n = lots_at(t, limit, s) if s else 0
        if s and not n: continue
        if not n: val = math.log(wealth)
        else:
            p, pay, worst = outcomes(t, dist, cushion, limit, n)
            pr = np.append(p * (1 - q), q); py = np.append(pay, worst) / kappa
            if (wealth + py <= 0).any(): continue
            val = float(pr @ np.log(wealth + py))
        if val > best[0] + 1e-12 or best == (0., 0): best = (val, s)
    return best[1]


def kelly_map(t, c, pm, cash):
    """Attach cap36 (the chosen spend) to V0 plans; drop plans whose chosen spend is 0."""
    und, day = und_of(t), key_of(t); z = spec(f'VAL:{L.V0_POLICY}', und).get(day) or {}
    out = {}
    for i, p in pm.items():
        a = f"{day}|{p['source_minute34']}|{p['d']}|{p['j']}"; dist = (z.get('dist') or {}).get(a)
        if dist is None or z.get('cushion') is None: continue
        s = kelly_spend(t, dist, z['cushion'], z.get('stress_q', .01), p['limit'], max(1., cash), c.x['kelly_fraction'], c.x['campaign_cap'])
        if s > 0: out[i] = dict(p, cap36=float(s), kelly36=s)
    return out
