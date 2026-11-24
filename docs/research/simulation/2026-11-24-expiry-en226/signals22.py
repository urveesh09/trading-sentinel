"""Causal signal layer for EN226-EN240 (round 22).

Every function reads completed bars at or before the decision bar i only. Decisions are made at bar i's
close; fills happen at a later bar inside the engine. No P&L, no future observation and no fitted value
other than the frozen calibration receipt (training sessions only) is used. Results are cached per tape.

Clock: bar minute m is the minute label used by every earlier round (780 = 13:00). Admissions need
780 <= m < 900 and a later bar. Noise sigma_X,i / sigma_F,i is the RMS of the 20 contiguous one-minute
changes strictly before bar i (levels i-21..i-1), so a move being detected never normalises itself.
"""
from copy import deepcopy
from dataclasses import replace, asdict
import hashlib, json, math
import numpy as np
import round22 as V

L4 = V.L4; A = V.A; P18 = V.P18; D = P18.D; R = P18.R
START, END = 780, 900
TEMPLATE = {}            # und -> dict(rule=..., meta=..., tag=...); bound from the parent's own plans
CAL = {}                 # frozen calibration receipt (calibration22.json), bound by run22.load()


def C(t):
    c = getattr(t, 'cache22', None)
    if c is None: c = t.cache22 = {}
    return c


def ok(*v): return bool(np.isfinite(np.asarray(v, dtype=float)).all())


def contiguous(t, a, b): return a >= 0 and b < t.n and float(t.minute[b] - t.minute[a]) == float(b - a)


def window(t, i): return START <= t.minute[i] < END and i < t.n - 1


def coin(*key):
    """Deterministic uniform [0,1) from a key (seeded controls; no RNG state)."""
    h = hashlib.sha256(json.dumps(key, sort_keys=True, default=str).encode()).hexdigest()
    return int(h[:13], 16) / float(16 ** 13)


# ------------------------------------------------------------------ common features
def noise(series, t, i):
    if i < 21 or not contiguous(t, i - 21, i - 1): return None
    v = np.asarray(series[i - 21:i], dtype=float)
    if not np.isfinite(v).all(): return None
    r = float(np.sqrt(np.mean(np.diff(v) ** 2)))
    return r if r > 0 else None


def sig(t):
    c = C(t)
    if 'sig' not in c:
        sx = np.full(t.n, np.nan); sf = np.full(t.n, np.nan)
        for i in range(t.n):
            a = noise(t.close, t, i); b = noise(t.f[:, 3], t, i)
            if a is not None: sx[i] = a
            if b is not None: sf[i] = b
        c['sig'] = (sx, sf)
    return c['sig']


def er(t, i, W, series=None):
    """ER_W = |X_i - X_(i-W)| / sum |diff| over the contiguous window; zero path gives zero."""
    s = t.close if series is None else series
    if i - W < 0 or not contiguous(t, i - W, i): return None
    v = np.asarray(s[i - W:i + 1], dtype=float)
    if not np.isfinite(v).all(): return None
    path = float(np.abs(np.diff(v)).sum())
    return 0. if path == 0 else abs(float(v[-1] - v[0])) / path


def persistence(t, i, d, W):
    """EN235 context E = min over index/futures of max(0, d x W-minute move) / W-minute path (zero path -> 0)."""
    out = []
    for s in (t.close, t.f[:, 3]):
        if i - W < 0 or not contiguous(t, i - W, i): return None
        v = np.asarray(s[i - W:i + 1], dtype=float)
        if not np.isfinite(v).all(): return None
        path = float(np.abs(np.diff(v)).sum())
        out.append(0. if path == 0 else max(0., d * float(v[-1] - v[0])) / path)
    return min(out)


# ------------------------------------------------------------------ templates and plans
def bind_templates(books):
    """Fixed entry-only template: the parent's NIFTY EARLY rule and SENSEX CROSS rule (each unique in the
    parent's own plans), with the admission window widened to 13:00-15:00 (start 780, end 900)."""
    found = {}
    for u in ('NIFTY', 'SENSEX'):
        for t in books[u]:
            for p in D.plans(t, 'LEASE').values():
                if u == 'NIFTY' and p['meta'].get('sleeve15') != 'EARLY': continue
                key = json.dumps(asdict(p['r']), sort_keys=True, default=str)
                # Only the sleeve label is template; contract pins such as forced_j14 belong to one parent plan.
                found.setdefault(u, {})[key] = (p['r'], {k: v for k, v in p['meta'].items() if k == 'sleeve15'}, p['tag'])
    for u, v in found.items():
        assert len(v) == 1, (u, len(v))
        r, meta, tag = next(iter(v.values()))
        TEMPLATE[u] = dict(rule=replace(r, start=START, end=END), meta=meta, tag=tag)
    return {u: dict(rule=asdict(z['rule']), meta=z['meta'], tag=z['tag']) for u, z in TEMPLATE.items()}


def new_plan(t, i, d, label, **extra):
    """A new-entry plan with the fixed template; the contract is chosen later (engine picker)."""
    z = TEMPLATE[t.und]; r = z['rule']
    if not window(t, i) or not ok(t.close[i]) or not L4._avail(t, i, d): return None
    atr = float(t.features[r.look][i, 4])
    if not np.isfinite(atr) or atr <= 0: return None
    return dict(i=int(i), d=int(d), r=r, meta=dict(z['meta'], entry22=label), tag=z['tag'], atr=atr,
                parent='LEASE', mult=1.0, raw22=True, **extra)


def parent_raw(t):
    """The LEASE parent's directions with every strategy, timestamp, freshness and window condition of
    data18.plans, BEFORE its contract pick (EN226 moves the pick to the declared picker)."""
    c = C(t)
    if 'raw' in c: return c['raw']
    cfg = D.config('LEASE', t); s = A.E.initial(); out = {}
    for i in range(t.n - 1):
        if not 780 <= t.minute[i] < 900: continue
        z = A.P.decision(t, i, cfg, s, 2500)
        if z is None: continue
        d, r, m, tag = z
        if not r.start <= t.minute[i] < r.end or not np.isfinite(t.close[i]) or not L4._avail(t, i, d): continue
        mult = r.put_mult if d < 0 else r.call_mult
        er_ = replace(r, max_lots=1 if r.max_lots == 1 else min(3, int(round(r.max_lots * mult * r.size_k))))
        atr = float(t.features[er_.look][i, 4])
        if not np.isfinite(atr) or atr <= 0: continue
        out[i] = dict(i=i, d=int(d), r=er_, meta=deepcopy(m), tag=tag, atr=atr, parent='LEASE', mult=float(mult), raw22=True)
    c['raw'] = out; return out


# ------------------------------------------------------------------ contract pickers
def pick_original(t, i, z, cap, cash):
    """data18's own pick (premium band, reach, nearest OTM first) at a declared cap: room = min(cap/slots x
    mult x size_k, cap). meta is copied then possibly annotated by the pick, exactly as data18 stores it."""
    sp = L4.spec_of(t); r = z['r']; m = deepcopy(z['meta'])
    rm = min(cap / r.slots * z['mult'] * r.size_k, cap)
    q = A.P.pick(sp, t, i, z['d'], r, rm, cash, m, [], D.config('LEASE', t))
    if q is None: return None
    j, n, lim = q
    return dict(j=int(j), limit=float(lim), meta=m)


def universe(t, i, d):
    """Actual expiring chain: ATM and up to four strikes either side, this option kind, valid quote."""
    sp = L4.spec_of(t); x = t.close[i]
    if not ok(x): return []
    atm = round(float(x) / sp.step) * sp.step
    js = np.flatnonzero((t.kinds == d) & (np.abs(t.strikes - atm) <= 4 * sp.step + 1e-6))
    return [int(j) for j in js if D.bid(t, i, int(j)) is not None]


def quote(t, i, j, r):
    sp = L4.spec_of(t); ask = L4.ask_of(float(t.q[i, j, 3])); bid = D.bid(t, i, j)
    limit = L4.E.down(ask * (1 + r.chase))
    unit = ask - bid + (L4.fee(sp, ask, sp.lot, True) + L4.fee(sp, bid, sp.lot, False)) / sp.lot
    return ask, bid, limit, unit


def lots(t, i, j, limit, room, cash, one=False):
    sp = L4.spec_of(t)
    n = R.fit(sp, limit, R.paise(room), R.paise(cash), 1 if one else 100000)
    return min(n, int(t.q[i, j, 4] * .2) // sp.lot)


def response(t, i, j):
    """Local empirical response (NOT a Greek): OLS of the 20 contiguous one-minute premium-close changes
    ending at bar i on [1, index change]. Needs >=15 nonzero index changes, finite prices, full rank."""
    if i < 20 or not contiguous(t, i - 20, i): return None
    P = np.asarray(t.q[i - 20:i + 1, j, 3], dtype=float); Xs = np.asarray(t.close[i - 20:i + 1], dtype=float)
    if not (np.isfinite(P).all() and np.isfinite(Xs).all()): return None
    dp = np.diff(P); dx = np.diff(Xs)
    if np.count_nonzero(dx) < 15: return None
    Z = np.column_stack([np.ones(20), dx])
    if np.linalg.matrix_rank(Z) < 2: return None
    a, b = np.linalg.lstsq(Z, dp, rcond=None)[0]
    return float(a), float(b)


def projected(t, i, j, d):
    """3 x intercept + beta x one frozen favourable noise unit of X; None when unavailable or beta has the wrong sign."""
    z = response(t, i, j); sx = sig(t)[0][i]
    if z is None or not np.isfinite(sx): return None
    a, b = z
    if d * b <= 0: return None
    return 3 * a + d * b * float(sx)


def pick(t, i, z, mode, cap, cash, one=False):
    """Contract and price at the decision bar against the declared cap and the actual room.
    Returns dict(j, limit, meta[, pick22]) or None (no affordable contract)."""
    if mode == 'ORIGINAL':
        return pick_original(t, i, z, cap, cash)
    d = z['d']; r = z['r']; rows = []; sp = L4.spec_of(t); atm = round(float(t.close[i]) / sp.step) * sp.step
    for j in universe(t, i, d):
        ask, bid, limit, unit = quote(t, i, j, r)
        if limit < ask: continue
        n = lots(t, i, j, limit, cap, cash, one)
        if n < 1: continue
        rows.append(dict(j=j, limit=float(limit), n=n, dist=abs(float(t.strikes[j]) - atm), frac=unit / ask, unit=unit, K=float(t.strikes[j])))
    if not rows: return None
    if mode == 'NEAREST_ATM': best = min(rows, key=lambda w: (w['dist'], w['frac'], w['K']))
    elif mode == 'COST': best = min(rows, key=lambda w: (w['frac'], w['dist'], w['K']))
    elif mode == 'RANDOM': best = sorted(rows, key=lambda w: w['K'])[int(coin('PICK22', t.und, t.day, i, d) * len(rows))]
    elif mode == 'RESPONSE':
        good = []
        for w in rows:
            p = projected(t, i, w['j'], d)
            if p is None: continue
            net = p - w['unit']
            if net <= 0: continue
            reserve = R.rupees(R.reserve(sp, w['limit'], w['n']))
            good.append(dict(w, score=net * w['n'] * sp.lot / reserve, proj=p))
        if not good: return None
        best = max(good, key=lambda w: (w['score'], -w['dist'], -w['K']))
    else: raise ValueError(mode)
    meta = {k: v for k, v in z['meta'].items() if k != 'forced_j14'}
    out = dict(j=best['j'], limit=best['limit'], meta=dict(meta, pick22=mode, pick_rows22=len(rows)))
    if mode == 'RESPONSE': out['meta'].update(proj22=round(best['proj'], 4), score22=round(best['score'], 6))
    return out


# ------------------------------------------------------------------ EN227 sequential impulse onset
def cusum(t, h, k):
    """First-crossing episodes {i: d}. Separate directional accumulators for X and F on z = change/noise:
    G+ = max(0, G+ + z - k), G- = max(0, G- - z - k). Zero before the 13:00 bar; reset on missing or
    non-contiguous input and after each episode; 5-minute refractory; both same-direction accumulators of X
    and F must reach h on the same bar; both directions eligible together means no entry."""
    key = ('CUSUM', h, k); c = C(t)
    if key in c: return c[key]
    X = t.close; F = t.f[:, 3]; sx, sf = sig(t); out = {}
    g = dict(xp=0., xm=0., fp=0., fm=0.); block = -1e9
    for i in range(1, t.n):
        m = float(t.minute[i])
        if m < START: continue
        if m >= END: break
        if not (ok(X[i], X[i - 1], F[i], F[i - 1], sx[i], sf[i]) and contiguous(t, i - 1, i)):
            g = dict(xp=0., xm=0., fp=0., fm=0.); continue
        zx = (X[i] - X[i - 1]) / sx[i]; zf = (F[i] - F[i - 1]) / sf[i]
        g = dict(xp=max(0., g['xp'] + zx - k), xm=max(0., g['xm'] - zx - k), fp=max(0., g['fp'] + zf - k), fm=max(0., g['fm'] - zf - k))
        if m < block: continue
        up = g['xp'] >= h and g['fp'] >= h; dn = g['xm'] >= h and g['fm'] >= h
        if up and dn: continue
        if up or dn:
            if i < t.n - 1: out[i] = 1 if up else -1
            g = dict(xp=0., xm=0., fp=0., fm=0.); block = m + 5
    c[key] = out; return out


def momentum_strength(t, i):
    """Signed 3-minute normalised move when index and futures agree: (d, min(|zX|,|zF|)) or None."""
    sx, sf = sig(t); X = t.close; F = t.f[:, 3]
    if i < 3 or not contiguous(t, i - 3, i) or not ok(X[i], X[i - 3], F[i], F[i - 3], sx[i], sf[i]): return None
    a = (X[i] - X[i - 3]) / sx[i]; b = (F[i] - F[i - 3]) / sf[i]
    if a == 0 or np.sign(a) != np.sign(b): return None
    return int(np.sign(a)), float(min(abs(a), abs(b)))


def momentum(t, q):
    """EN227 control: first crossing of the 3-minute normalised move above q (index and futures agree),
    same 13:00 start, missing-input handling and 5-minute refractory as the CUSUM episodes."""
    key = ('MOM', q); c = C(t)
    if key in c: return c[key]
    out = {}; block = -1e9; prev = None
    for i in range(t.n):
        m = float(t.minute[i])
        if m < START: continue
        if m >= END: break
        z = momentum_strength(t, i)
        now = (z[0] if z and z[1] >= q else 0)
        if now and m >= block and now != prev and i < t.n - 1:
            out[i] = now; block = m + 5
        prev = now
    c[key] = out; return out


# ------------------------------------------------------------------ EN228 / EN229 frozen-range events
def ranges(t, i):
    """Prior 10-minute close high/low of X and F, excluding bar i itself; None when incomplete."""
    if i < 10 or not contiguous(t, i - 10, i): return None
    x = np.asarray(t.close[i - 10:i], float); f = np.asarray(t.f[i - 10:i, 3], float)
    if not (np.isfinite(x).all() and np.isfinite(f).all()): return None
    return float(x.max()), float(x.min()), float(f.max()), float(f.min())


def crossing(t, i):
    """+1/-1 when X and F closes both cross their own prior 10-minute range in the same direction, else 0."""
    z = ranges(t, i); X = t.close[i]; F = t.f[i, 3]
    if z is None or not ok(X, F): return 0, z
    hx, lx, hf, lf = z
    if X > hx and F > hf: return 1, z
    if X < lx and F < lf: return -1, z
    return 0, z


def inside(t, i):
    z = ranges(t, i)
    return z is not None and ok(t.close[i]) and z[1] <= t.close[i] <= z[0]


def breakout(t, n, ext):
    """EN228 episodes: list of dict(c=inception, d, admit=i or None, end=i, why, H, L, HF, LF, sx).
    Armed at 13:00; inception = first crossing; frozen levels and noise; acceptance = n further completed
    closes outside both frozen levels; admission needs X distance from its boundary <= ext x frozen noise;
    a close back inside ends the episode (rejected spike); expiry after 4 completed observations;
    re-arm after 5 consecutive inside observations."""
    key = ('BRK', n, ext); c = C(t)
    if key in c: return c[key]
    sx, _ = sig(t); out = []; armed = True; count = 0; ep = None
    for i in range(t.n):
        m = float(t.minute[i])
        if m < START: continue
        if m >= END or i >= t.n - 1:
            if ep: ep.update(end=i, why='CLOSE'); out.append(ep); ep = None
            break
        if ep is None:
            if not armed:
                count = count + 1 if inside(t, i) else 0
                if count >= 5: armed = True; count = 0
                continue
            d, z = crossing(t, i)
            if d and ok(sx[i]):
                hx, lx, hf, lf = z
                ep = dict(c=i, d=d, admit=None, bX=hx if d > 0 else lx, bF=hf if d > 0 else lf, sx=float(sx[i]), H=hx, L=lx, HF=hf, LF=lf)
                armed = False; count = 0
            continue
        k = i - ep['c']; d = ep['d']; X = t.close[i]; F = t.f[i, 3]
        out_x = ok(X, F) and d * (X - ep['bX']) > 0 and d * (F - ep['bF']) > 0
        if not out_x:
            ep.update(end=i, why='REJECTED'); out.append(ep); ep = None; count = 1 if inside(t, i) else 0; continue
        if k >= n and d * (X - ep['bX']) <= ext * ep['sx']:
            ep.update(admit=i, end=i, why='ACCEPTED'); out.append(ep); ep = None; continue
        if k >= 4:
            ep.update(end=i, why='EXPIRED'); out.append(ep); ep = None
    c[key] = out; return out


def breakout_admits(t, n, ext, variant='ACCEPT'):
    """{i: d} admissions: ACCEPT (the cell), FIRST (buy the first crossing under the same extension cap) or
    DELAY (buy n observations after inception without the acceptance test, same extension cap)."""
    sx, _ = sig(t); out = {}
    for ep in breakout(t, n, ext):
        if variant == 'ACCEPT':
            if ep['admit'] is not None: out[ep['admit']] = ep['d']
            continue
        i = ep['c'] if variant == 'FIRST' else ep['c'] + n
        if i >= t.n - 1 or not window(t, i) or not ok(t.close[i]): continue
        if ep['d'] * (t.close[i] - ep['bX']) <= ext * ep['sx']: out[i] = ep['d']
    return out


def reversal(t, s, mconf, variant='REVERSAL'):
    """EN229 {i: d_trade}. At a first crossing (armed, frozen levels/noise) observe the move: the favourable
    excursion from the frozen boundary must reach s noise units within 6 minutes; then, within 6 minutes of
    reaching it, X and F must both be back inside their original ranges AND both at least one frozen noise
    unit off their post-crossing extremes (arming the opposite side). Then mconf completed observations
    moving opposite (index and futures) within 3 minutes; buy the opposite option at that decision.
    PULLBACK control drops the 'back inside' requirement. Re-arm after 5 inside observations."""
    key = ('REV', s, mconf, variant); c = C(t)
    if key in c: return c[key]
    sx, sf = sig(t); X = t.close; F = t.f[:, 3]; out = {}; armed = True; count = 0; i = 0
    while i < t.n:
        m = float(t.minute[i])
        if m < START: i += 1; continue
        if m >= END: break
        if not armed:
            count = count + 1 if inside(t, i) else 0
            if count >= 5: armed = True; count = 0
            i += 1; continue
        d, z = crossing(t, i)
        if not d or not ok(sx[i], sf[i]): i += 1; continue
        hx, lx, hf, lf = z; bX = hx if d > 0 else lx; bF = hf if d > 0 else lf; nx = float(sx[i]); nf = float(sf[i])
        armed = False; count = 0; c0 = i; eX = d * X[i]; eF = d * F[i]; reached = None; arm = None; last = c0
        for k in range(c0 + 1, min(t.n - 1, c0 + 13)):
            last = k
            if not ok(X[k], F[k]): break
            eX = max(eX, d * X[k]); eF = max(eF, d * F[k])
            if reached is None:
                if k - c0 > 6: break
                if d * (X[k] - bX) >= s * nx: reached = k
                continue
            if k - reached > 6: break
            back = d * (X[k] - bX) <= 0 and d * (F[k] - bF) <= 0
            off = eX - d * X[k] >= nx and eF - d * F[k] >= nf
            if off and (back or variant == 'PULLBACK'): arm = k; break
        if arm is not None:
            run = 0
            for b in range(arm + 1, min(t.n - 1, arm + 4)):
                last = b
                if not ok(X[b], X[b - 1], F[b], F[b - 1]): break
                if -d * (X[b] - X[b - 1]) > 0 and -d * (F[b] - F[b - 1]) > 0: run += 1
                else: run = 0
                if run >= mconf:
                    if window(t, b):
                        side = d if variant == 'CONTINUATION' else (1 if coin('REV22', t.und, t.day, b) < .5 else -1) if variant == 'RANDOM' else -d
                        out[b] = side
                    break
        i = last + 1
    c[key] = out; return out


# ------------------------------------------------------------------ EN230 directional-change swings
def dc_events(t, theta):
    """{i: +1 upturn / -1 downturn} confirmed at bar i: a reversal of theta x current noise from the running
    extreme since 13:00 (or since the last event). Missing input resets the extremes."""
    key = ('DC', theta); c = C(t)
    if key in c: return c[key]
    sx, _ = sig(t); X = t.close; out = {}; mode = None; hi = lo = None
    for i in range(t.n):
        m = float(t.minute[i])
        if m < START: continue
        if m >= END + 15: break
        if not ok(X[i], sx[i]):
            mode = None; hi = lo = None; continue
        x = float(X[i]); u = theta * float(sx[i])
        if hi is None: hi = lo = x; continue
        if mode != 'DOWN': hi = max(hi, x)
        if mode != 'UP': lo = min(lo, x)
        down = mode != 'DOWN' and hi - x >= u; up = mode != 'UP' and x - lo >= u
        if down and up: continue
        if down: out[i] = -1; mode = 'DOWN'; lo = x
        elif up: out[i] = 1; mode = 'UP'; hi = x
    c[key] = out; return out


def cost_gate(t, i, d):
    """One lot of the original 2,500 contract must pay its round trip under a one-noise-unit favourable move
    (EN232 response projection). Returns (passed, reason)."""
    z = TEMPLATE[t.und]; plan = new_plan(t, i, d, 'GATE')
    if plan is None: return False, 'PLAN'
    q = pick_original(t, i, plan, 2500, 30000)
    if q is None: return False, 'CONTRACT'
    p = projected(t, i, q['j'], d)
    if p is None: return False, 'RESPONSE_UNAVAILABLE'
    return p > quote(t, i, q['j'], z['rule'])[3], 'COST' if p <= quote(t, i, q['j'], z['rule'])[3] else 'OK'


def swing_events(t, theta, variant='GATED'):
    """EN230 admissions {i: (d, mid)}. GATED: inside the prior 30-minute close range, ER_10 <= 0.25, no
    central EN227 episode in the last 5 bars, midpoint on the favourable side, cost gate passed.
    NOCOST: same without the cost gate. RAW: every directional-change event in the window."""
    key = ('SWING', theta, variant); c = C(t)
    if key in c: return c[key]
    imp = cusum(t, 3, .25); out = {}
    for e, dd in dc_events(t, theta).items():
        if not window(t, e): continue
        mid = None
        if e >= 30 and contiguous(t, e - 30, e):
            cl = np.asarray(t.close[e - 30:e], float)
            if np.isfinite(cl).all(): lo, hi = float(cl.min()), float(cl.max()); mid = (lo + hi) / 2
        if variant != 'RAW':
            x = float(t.close[e]); E10 = er(t, e, 10)
            if mid is None or not lo <= x <= hi or E10 is None or E10 > .25: continue
            if any(k in imp for k in range(e - 5, e + 1)): continue
            if dd * (mid - x) <= 0: continue
            if variant == 'GATED' and not cost_gate(t, e, dd)[0]: continue
        out[e] = (dd, mid)
    c[key] = out; return out


# ------------------------------------------------------------------ EN231 open interest
def oi_value(t, i, rep, W, exclude):
    """Level imbalance (put-call)/(put+call), averaged over the W bars ending at i, or change imbalance
    (dput-dcall)/sum|d| over the W-minute window, on ATM +-2 strikes frozen at bar i minus the traded strike
    pair. None when any pair, OI value or denominator is unavailable."""
    if not hasattr(t, 'oi8') or i - W < 0 or not contiguous(t, i - W, i): return None
    sp = L4.spec_of(t); x = t.close[i]
    if not ok(x): return None
    atm = round(float(x) / sp.step) * sp.step; Ks = [atm + k * sp.step for k in (-2, -1, 0, 1, 2) if atm + k * sp.step != exclude]
    calls, puts = [], []
    for K in Ks:
        jc = np.flatnonzero((t.strikes == K) & (t.kinds == 1)); jp = np.flatnonzero((t.strikes == K) & (t.kinds == -1))
        if len(jc) != 1 or len(jp) != 1: return None
        calls.append(int(jc[0])); puts.append(int(jp[0]))
    O = np.asarray(t.oi8, float)
    if rep == 'LEVEL':
        vals = []
        for k in range(i - W + 1, i + 1):
            pc = O[k, puts]; cc = O[k, calls]
            if not (np.isfinite(pc).all() and np.isfinite(cc).all()): return None
            den = pc.sum() + cc.sum()
            if den <= 0: return None
            vals.append((pc.sum() - cc.sum()) / den)
        return float(np.mean(vals))
    a = O[i - W]; b = O[i]
    if not (np.isfinite(a[calls + puts]).all() and np.isfinite(b[calls + puts]).all()): return None
    dp = b[puts] - a[puts]; dc = b[calls] - a[calls]; den = float(np.abs(dp).sum() + np.abs(dc).sum())
    if den <= 0: return None
    return float((dp.sum() - dc.sum()) / den)


def union_episodes(t, stratum='NEW'):
    """EN227 central (h3, k0.25) and EN228 central (1 close, 1 noise) admissions; conflicting same-bar
    directions are dropped; same-side repeats within 5 minutes are de-duplicated. E03 stratum = parent raw."""
    key = ('UNION', stratum); c = C(t)
    if key in c: return c[key]
    if stratum == 'E03':
        out = {i: z['d'] for i, z in parent_raw(t).items()}
    else:
        a = cusum(t, 3, .25); b = breakout_admits(t, 1, 1.0); rows = {}
        for i, d in [*a.items(), *b.items()]:
            rows.setdefault(i, set()).add(d)
        out = {}; kept = []
        for i in sorted(rows):
            if len(rows[i]) != 1: continue
            d = next(iter(rows[i]))
            if any(dd == d and i - 5 <= ii < i for ii, dd in kept): continue
            kept.append((i, d)); out[i] = d
    c[key] = out; return out


def traded_strike(t, i, d):
    plan = new_plan(t, i, d, 'OI')
    if plan is None: return None
    q = pick_original(t, i, plan, 2500, 30000)
    return None if q is None else float(t.strikes[q['j']])


def oi_events(t, rep, stance, W, center, stratum='NEW'):
    """EN231 admissions {i: d}: union episodes whose (training-median-recentred) OI imbalance sign agrees
    (AGREE) or disagrees (OPPOSE) with the trade direction. Positive imbalance = more put OI, read as call-side."""
    key = ('OIEV', rep, stance, W, center, stratum); c = C(t)
    if key in c: return c[key]
    med = CAL['oi_median'][t.und][f'{stratum}|{rep}|{W}'] if center else 0.
    out = {}
    for i, d in union_episodes(t, stratum).items():
        K = traded_strike(t, i, d)
        if K is None: continue
        v = oi_value(t, i, rep, W, K)
        if v is None or med is None: continue
        s = np.sign(v - med)
        if s == 0: continue
        if (stance == 'AGREE' and s == d) or (stance == 'OPPOSE' and s == -d): out[i] = d
    c[key] = out; return out


# ------------------------------------------------------------------ EN233 candidate features
def feature_row(t, i, s, j):
    """The eight predeclared features for side s, contract j at decision bar i, or None (unavailable)."""
    sx, sf = sig(t); X = t.close; F = t.f[:, 3]; sp = L4.spec_of(t)
    if i < 10 or not contiguous(t, i - 10, i) or not ok(X[i], X[i - 3], X[i - 10], F[i], F[i - 3], sx[i], sf[i]): return None
    E10 = er(t, i, 10)
    p0 = float(t.q[i - 3, j, 3]); p1 = float(t.q[i, j, 3])
    if E10 is None or not ok(p0, p1) or p0 <= 0 or D.bid(t, i, j) is None: return None
    ask, bid, limit, unit = quote(t, i, j, TEMPLATE[t.und]['rule'])
    return [s * (X[i] - X[i - 3]) / sx[i], s * (X[i] - X[i - 10]) / sx[i], E10, s * (F[i] - F[i - 3]) / sf[i],
            s * (float(t.strikes[j]) - float(X[i])) / sp.step, float(TEMPLATE[t.und]['rule'].flat - t.minute[i]),
            unit / ask, (p1 - p0) / p0]


def candidates(t):
    """EN233/EN234 candidate rows: for every union episode time, both option sides with their original
    2,500 contract and features. Generated without labels."""
    c = C(t)
    if 'cand' in c: return c['cand']
    rows = []
    for i, d in sorted(union_episodes(t).items()):
        for s in (1, -1):
            plan = new_plan(t, i, s, 'EN233')
            if plan is None: continue
            q = pick_original(t, i, plan, 2500, 30000)
            if q is None: continue
            f = feature_row(t, i, s, q['j'])
            if f is None: continue
            rows.append(dict(i=i, s=s, episode=d, j=q['j'], limit=q['limit'], meta=q['meta'], x=[float(v) for v in f]))
    c['cand'] = rows; return rows


# ------------------------------------------------------------------ EN239 state router
def router_states(t, b, w):
    """Persistent state per bar: 'TREND' / 'ROTATION' / 'UNCERTAIN' / None (missing -> entries blocked).
    Raw TREND: ER_10 > b+w and same-signed 10-minute X and F moves; raw ROTATION: ER_10 < b-w and no
    central EN227 episode on the bar; else UNCERTAIN. A change needs two contiguous raw confirmations and
    three minutes since the previous transition."""
    key = ('ROUTE', b, w); c = C(t)
    if key in c: return c[key]
    imp = cusum(t, 3, .25); X = t.close; F = t.f[:, 3]; state = 'UNCERTAIN'; last = -1e9; prev = None; out = {}
    for i in range(t.n):
        m = float(t.minute[i])
        if m < START: continue
        if m >= END: break
        E = er(t, i, 10)
        if E is None or i < 10 or not ok(X[i], X[i - 10], F[i], F[i - 10]):
            prev = None; out[i] = None; continue
        same = np.sign(X[i] - X[i - 10]) == np.sign(F[i] - F[i - 10]) != 0
        raw = 'TREND' if E > b + w and same else 'ROTATION' if E < b - w and i not in imp else 'UNCERTAIN'
        if raw != state and raw == prev and m - last >= 3:
            state = raw; last = m
        prev = raw; out[i] = state
    c[key] = out; return out


def random_weight(t, i, W):
    """EN235 control: a context weight drawn (deterministically per session and bar) from the frozen
    training-session distribution of E at the parent's addition moments."""
    vals = CAL['add_E'][t.und][str(W)]
    if not vals: return None
    return float(vals[int(coin('ADDW22', t.und, t.day, int(i), W) * len(vals))])


def matched_cap(t, W, p):
    """EN235 control: fixed addition cap 2,500 x mean(E^p) over the frozen training addition moments."""
    v = CAL['add_matched'][t.und].get(f'{W}|{p}')
    return None if v is None else float(v)
