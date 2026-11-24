"""Round-25 exit components. Every wrapper is an exact pass-through unless the position carries 'x25'.

Ladder wrapper (_decide of en_lab4, called through L4._decide by every manager):
  the inherited ladder runs with its entry lock disabled; the lock is re-applied here so that each level
  has a recorded producer: INITIAL_PREMIUM (opening stop), PEAK_RETENTION (arm/keep trail), ENTRY_LOCK
  (lock_arm -> anchor x (1+uplift)), INITIAL_STRUCTURE (underlying stop). The returned reason label keeps the
  inherited convention (TRAIL if the binding level >= entry else STOP) so identity cells reproduce exactly.
  EN262  lock anchor FILL/DECISION x uplift
  EN263  soft breach -> WARNING (persistence s, buffer b option-noise units, emergency guard, 1 s polls)
  EN264  soft breach -> WARNING exiting on confirmed thesis damage, else after 10 s
Lease wrapper (manage16.lease):
  EN265  evidence-renewed lease: renewal length L, underlying progress > hurdle x sigma60 and net not lower
Engine-level exits (called after the ladder decides nothing):
  EN264  unarmed losing campaign exits on confirmed thesis damage (LOSS part)
  EN271  cash floor: retain x positive peak campaign net after the lock-arm event (optionally only on damage)
  EN272  common-premium deterioration of a fixed paired basket while direction is intact
Hard initial premium/structure stops and the flat boundary are never delayed by any component."""
from dataclasses import replace
import math
import numpy as np
import round25 as V
L4 = V.L4
C = V.C24
S = V.S24

ORIG = {}
SOFT = ('PEAK_RETENTION', 'ENTRY_LOCK')


def install():
    """Patch once per process. Wrappers check the position's x25 and otherwise call the original."""
    import manage16 as M16
    if 'decide' not in ORIG:
        ORIG['decide'] = L4._decide; L4._decide = decide
    if 'lease' not in ORIG:
        ORIG['lease'] = M16.lease; M16.lease = lease


def now_s(t, i): return C.seconds(t, i)


def fresh_q(t, i, j):
    """A distinct new premium observation at this read (native as-of age 1); minute bars are always new."""
    return (not C.native(t)) or float(t.qage24[i, j]) <= 1


def opt_sigma(t, i, j):
    """Causal option-price noise: 1.4826 x MAD of 5 s changes over the preceding 300 s (>=40 valid), tick floor.
    Minute analogue: preceding 20 one-minute changes (>=15 valid)."""
    if C.native(t):
        ks = np.arange(i - 300, i + 1, 5)
        if ks[0] < 0: return None
        v = t.q[ks, j, 3].astype(float).copy(); v[t.qage24[ks, j] > 5] = np.nan; need = 40
    else:
        if i < 20: return None
        v = t.q[i - 20:i + 1, j, 3].astype(float); need = 15
    d = np.diff(v); d = d[np.isfinite(d)]
    if len(d) < need: return None
    s = 1.4826 * float(np.median(np.abs(d - np.median(d))))
    return max(s, .05)


def index_sigma(t, i):
    v = S.feature(t, i)['sn']
    return v if v is not None and v > 0 else None


def under(t, i, which):
    """Underlying observation (INDEX or FUTURES) with native freshness <= 5 s; None when stale."""
    if which == 'INDEX':
        v = t.close[i]; ok = np.isfinite(v) and (not C.native(t) or t.xage24[i] <= 5)
    else:
        v = t.f[i, 3]; ok = np.isfinite(v) and (not C.native(t) or t.fage24[i] <= 5)
    return float(v) if ok else None


def mark(pos, i, kind, **kw):
    pos.setdefault('mech25', []).append(dict(i=int(i), kind=kind, **kw))


# ------------------------------------------------------------------ ladder
def decide(sp, t, i, pos, rule, bid, row):
    z = pos.get('x25')
    if not z or not z.get('ladder'): return ORIG['decide'](sp, t, i, pos, rule, bid, row)
    if pos.get('runner') and rule.split:
        # The inherited runner resets its stop (the entry lock is dropped); no soft action applies to it.
        pos.pop('lock25', None); pos.pop('warn25', None)
        return ORIG['decide'](sp, t, i, pos, rule, bid, row)
    if t.minute[i] >= rule.flat or bid is None or bid <= 0:
        if pos.pop('warn25', None) is not None: mark(pos, i, 'WARNING_RESET25', why='MISSING' if bid is None else 'FLAT')
        return ORIG['decide'](sp, t, i, pos, rule, bid, row)
    reason, qty = ORIG['decide'](sp, t, i, pos, replace(rule, lock_arm=0.), bid, row)
    entry = pos['entry']; gain = pos['peak'] / entry - 1
    if gain >= rule.arm: pos['trail25'] = max(pos.get('trail25', 0.), round(pos['peak'] * rule.keep, 2))
    a = z.get('lock')
    if rule.lock_arm and gain >= rule.lock_arm and 'lock25' not in pos and not (a and a.get('off')):
        level = round(entry * rule.lock_floor, 2) if a is None else round((entry if a['anchor'] == 'FILL' else a['ref']) * (1 + a['uplift']), 2)
        pos['lock25'] = level; mark(pos, i, 'LOCK_ARM25', level=level, anchor=None if a is None else a['anchor'])
    lock = pos.get('lock25', 0.); stop = pos['stop']; level = max(stop, lock)
    if bid > level:
        if pos.pop('warn25', None) is not None: mark(pos, i, 'WARNING_CLEAR25', bid=bid)
        if reason in ('STOP', 'TRAIL'): reason = None   # cannot happen: bid > stop; kept for safety
        return reason, qty
    producer = 'ENTRY_LOCK' if lock > stop else ('PEAK_RETENTION' if pos.get('trail25', 0.) >= stop and stop > pos['stop0_25'] else 'INITIAL_PREMIUM')
    label = 'TRAIL' if level >= entry else 'STOP'
    hard = bid <= pos['stop0_25'] or not pos.get('_intact', True) or producer not in SOFT
    w = z.get('warn')
    if w is None or hard:
        if pos.pop('warn25', None) is not None: mark(pos, i, 'WARNING_HARD25', producer=producer)
        pos['exit_producer25'] = ('INITIAL_PREMIUM' if bid <= pos['stop0_25'] else
                                  'INITIAL_STRUCTURE' if not pos.get('_intact', True) else producer)
        return label, pos['open']
    return warn(sp, t, i, pos, bid, level, label, producer, w)


def warn(sp, t, i, pos, bid, floor, label, producer, w):
    """WARNING state on an armed soft breach. Returns (reason, qty) or (None, qty) while waiting."""
    now = now_s(t, i); st = pos.get('warn25')
    if st is None:
        sig = opt_sigma(t, i, pos['j'])
        st = pos['warn25'] = dict(start=now, sigma=sig, since=None, producer=producer)
        mark(pos, i, 'WARNING_START25', floor=floor, bid=bid, sigma=sig, producer=producer)
    sig = st['sigma']
    if sig is None:   # Missing adaptive input: the soft action is disabled, the inherited immediate exit stands.
        pos.pop('warn25'); mark(pos, i, 'WARNING_NO_SIGMA25'); pos['exit_producer25'] = producer; return label, pos['open']
    if bid <= max(pos['stop0_25'], floor - 2 * sig):
        pos.pop('warn25'); mark(pos, i, 'EMERGENCY25', bid=bid); pos['exit_producer25'] = producer; return label, pos['open']
    kind = w['kind']
    if kind == 'FIXED_DELAY':
        if now - st['start'] >= w['persist']:
            pos.pop('warn25'); mark(pos, i, 'WARNING_EXIT25', how='FIXED'); pos['exit_producer25'] = producer; return label, pos['open']
        return None, pos['open']
    if kind == 'DAMAGE':
        dm = pos.get('dmg25')
        if dm and dm.get('confirmed'):
            pos.pop('warn25'); mark(pos, i, 'WARNING_EXIT25', how='DAMAGE'); pos['exit_producer25'] = producer; return label, pos['open']
        if now - st['start'] >= w['wait']:
            pos.pop('warn25'); mark(pos, i, 'WARNING_EXIT25', how='TIMEOUT'); pos['exit_producer25'] = producer; return label, pos['open']
        return None, pos['open']
    # PERSIST: confirm only while the marked price stays at or below floor - buffer x sigma.
    T = floor - w['buffer'] * sig
    if bid <= T:
        if st['since'] is None: st['since'] = now
        if w['persist'] == 0 or (now - st['since'] >= w['persist'] and fresh_q(t, i, pos['j'])):
            pos.pop('warn25'); mark(pos, i, 'WARNING_EXIT25', how='CONFIRMED', bid=bid, threshold=round(T, 4))
            pos['exit_producer25'] = producer; return label, pos['open']
    else:
        st['since'] = None
    return None, pos['open']


# ------------------------------------------------------------------ thesis damage (EN264 / EN271)
def damage_open(t, i, pos, d, k, persist, which='INDEX'):
    """Freeze the directional boundary from the previous 60 s observed range (previous completed bar on minute)."""
    if C.native(t):
        ks = np.arange(max(0, i - 59), i + 1); ks = ks[t.xage24[ks] <= 1]
        lo, hi = (float(np.nanmin(t.x[ks, 2])), float(np.nanmax(t.x[ks, 1]))) if len(ks) else (math.nan, math.nan)
    else:
        lo, hi = (float(t.x[i - 1, 2]), float(t.x[i - 1, 1])) if i >= 1 else (math.nan, math.nan)
    b = lo if d > 0 else hi
    pos['dmg25'] = dict(d=d, k=k, persist=persist, boundary=b if np.isfinite(b) else None, sigma=index_sigma(t, i),
                        best=under(t, i, 'INDEX'), candidate=None, since=None, confirmed=False, last=now_s(t, i))


def damage_step(t, i, pos):
    """Ratchet the boundary after 30 s observed acceptance; confirm damage beyond k x sigma for persist s."""
    z = pos.get('dmg25')
    if not z: return
    now = now_s(t, i); x = under(t, i, 'INDEX'); d = z['d']
    z['confirmed'] = False
    if x is None or now - z['last'] > (10 if C.native(t) else 60):
        z['since'] = None; z['candidate'] = None; z['last'] = now
        if x is None: return
    z['last'] = now
    if z['boundary'] is None or z['sigma'] is None: return
    if z['best'] is None or d * (x - z['best']) > 0:
        z['best'] = x
        if z['candidate'] is None:
            if C.native(t):
                ks = np.arange(max(0, i - 59), i + 1); ks = ks[t.xage24[ks] <= 1]
                cand = (float(np.nanmin(t.x[ks, 2])) if d > 0 else float(np.nanmax(t.x[ks, 1]))) if len(ks) else math.nan
            else:
                cand = float(t.x[i, 2] if d > 0 else t.x[i, 1])
            if np.isfinite(cand) and d * (cand - z['boundary']) > 0: z['candidate'] = dict(level=cand, at=now)
    q = z['candidate']
    if q is not None:
        if d * (x - q['level']) <= 0: z['candidate'] = None
        elif now - q['at'] >= 30:
            z['boundary'] = q['level']; z['candidate'] = None
            s = index_sigma(t, i)
            if s is not None: z['sigma'] = s
            mark(pos, i, 'BOUNDARY25', level=q['level'], sigma=z['sigma'])
    hit = d * (x - z['boundary']) <= -z['k'] * z['sigma']
    if not hit: z['since'] = None; return
    if z['since'] is None: z['since'] = now
    if z['persist'] == 0 or now - z['since'] >= z['persist']: z['confirmed'] = True


# ------------------------------------------------------------------ lease (EN265)
def lease(sp, t, i, p, r, bid, row, x, control=''):
    z = p.get('x25')
    if not z or not z.get('lease'): return ORIG['lease'](sp, t, i, p, r, bid, row, x, control)
    import manage16 as M16
    y = z['lease']; L0 = y['renew']
    why, qty = M16.safety(sp, t, i, p, r, bid, row, p.get('lease15', False))
    if why or bid is None: return why, qty
    L = M16.R.E.lab10.liq_net(sp, p, bid); R0 = p['risk0_14']; elapsed = M16.age(t, i, p); now = float(t.minute[i])
    if not p.get('lease15'):
        arm = L >= R0; timed = elapsed >= r.hold
        modest = timed and L >= .25 * R0 and M16.proof(t, i, p, x, L, x['proof'])
        if arm or modest:
            p.update(lease15=True, lease_due15=now + L0, floor15=.25 * R0 if arm else min(.25 * R0, .5 * L))
            p['ck25'] = dict(U=under(t, i, y['underlying']), L=float(L))
            M16.mark(p, i, 'LEASE_START', modest=bool(modest and not arm))
        elif bid >= 2 * p['entry']: return 'TARGET', p['open']
        elif timed: return 'TIME', p['open']
    if p.get('lease15'):
        if L >= R0: p['floor15'] = max(p['floor15'], .25 * R0)
        if L < p['floor15']: M16.mark(p, i, 'LEASE_FLOOR'); return 'LEASE_FLOOR15', p['open']
        if elapsed >= 40: M16.mark(p, i, 'LEASE_CAP'); return 'LEASE_CAP15', p['open']
        if now >= p['lease_due15']:
            k = y['kind']; ck = p.get('ck25') or {}
            if k == 'UNCONDITIONAL': good = True
            elif k == 'FIXED': good = False
            elif k == 'JOINT': good = M16.proof(t, i, p, x, L, 'JOINT')
            else:
                U = under(t, i, y['underlying']); s = index_sigma(t, i) if y['underlying'] == 'INDEX' else (float(t.sigma15[i]) if np.isfinite(t.sigma15[i]) and t.sigma15[i] > 0 else None)
                good = (U is not None and ck.get('U') is not None and s is not None
                        and p['direction'] * (U - ck['U']) > y['hurdle'] * s and L >= ck.get('L', math.inf))
            mark(p, i, 'CHECKPOINT25', good=bool(good), policy=k, L=round(float(L), 2))
            M16.mark(p, i, 'LEASE_RENEW' if good else 'LEASE_END')
            if not good: return 'LEASE_END15', p['open']
            p['lease_due15'] = now + L0; p['ck25'] = dict(U=under(t, i, y['underlying']), L=float(L))
    return None, p['open']


# ------------------------------------------------------------------ common premium (EN272)
def basket_open(t, i, pos, W, thr, kind):
    sp = L4.spec_of(t); x = under(t, i, 'INDEX')
    if x is None: pos['bk25'] = None; return
    atm = round(x / sp.step) * sp.step; traded = float(t.strikes[pos['j']])
    cols = {(float(K), int(s)): j for j, (K, s) in enumerate(zip(t.strikes, t.kinds))}
    pairs = []
    for off in sorted(range(-2, 3), key=abs):
        K = atm + off * sp.step
        if K == traded or (K, 1) not in cols or (K, -1) not in cols: continue
        pairs.append((cols[K, 1], cols[K, -1]))
    pairs = pairs[:4]
    step = 5 if C.native(t) else 1; Wn = W if C.native(t) else W // 60
    hist = [basket_value(t, k, pairs, Wn) for k in (range(i - 300, i + 1, step) if C.native(t) else range(i - 20, i + 1))]
    Vs = np.array([h[1] for h in hist if h is not None]); Ds = np.array([h[0] for h in hist if h is not None])
    need = 40 if C.native(t) else 15
    sv = 1.4826 * float(np.median(np.abs(Vs - np.median(Vs)))) if len(Vs) >= need else None
    sd = 1.4826 * float(np.median(np.abs(Ds - np.median(Ds)))) if len(Ds) >= need else None
    pos['bk25'] = dict(pairs=pairs, W=Wn, thr=thr, kind=kind, sV=sv or None, sD=sd or None, n=len(pairs))


def basket_value(t, i, pairs, Wn):
    k = i - Wn
    if k < 0: return None
    rc = []; rp = []
    for c, p in pairs:
        v = t.q[[k, i]][:, [c, p], 3]
        if not np.isfinite(v).all() or np.any(v <= 0): continue
        if C.native(t) and max(t.qage24[k, c], t.qage24[k, p], t.qage24[i, c], t.qage24[i, p]) > 5: continue
        rc.append(math.log(v[1, 0] / v[0, 0])); rp.append(math.log(v[1, 1] / v[0, 1]))
    if len(rc) < 2: return None
    mc, mp = float(np.median(rc)), float(np.median(rp))
    return (mc - mp) / 2, (mc + mp) / 2


def basket_exit(t, i, g):
    p = g['anchor']; z = p.get('bk25')
    if not z or len(z['pairs']) < 2: return False
    if z['kind'] == 'RANDOM_TIME':
        return now_s(t, i) - C.seconds(t, p['entry_i']) >= z['random_age']
    h = basket_value(t, i, z['pairs'], z['W'])
    if h is None: return False
    D, Vv = h; d = g['d']
    if z['kind'] == 'DIRECTIONAL_ONLY':
        hit = z['sD'] is not None and d * D <= -z['thr'] * z['sD']
    elif z['kind'] == 'COMMON_ONLY':
        hit = z['sV'] is not None and Vv <= -z['thr'] * z['sV']
    else:
        hit = z['sV'] is not None and Vv <= -z['thr'] * z['sV'] and d * D >= 0
    if hit: mark(p, i, 'COMMON25', D=round(D, 6), V=round(Vv, 6), variant=z['kind'])
    return bool(hit)
