"""Smart-sell research library: 5-second grid features (causal) and vectorised sell policies.

Grid: index g = second // 5 from 09:15:00. A feature at g uses only data up to second 5g (1-min features: the last
completed minute). Policies return a boolean 'sell wanted' array over a trade's grid steps after the buy."""
import json
import numpy as np
import pandas as pd

STEP = 5
NSEC = 22600
NG = NSEC // STEP
LAT_STEPS = 3                      # the partner acts 15 s after the message
LOT = 65


def ffill(a):
    m = ~np.isnan(a)
    if not m.any():
        return a
    idx = np.where(m, np.arange(len(a)), 0)
    np.maximum.accumulate(idx, out=idx)
    r = a[idx]
    r[:np.argmax(m)] = np.nan
    return r


def to_grid(sec_arr):
    """1-second array -> 5-second grid (the value at each grid second)."""
    return sec_arr[::STEP][:NG]


def charges(e, x, q=LOT):
    return 23.6 * 2 + 0.00045 * e * q + 0.00192 * x * q


def index_features(fut_1s, vwap_1s):
    """Day-level index features on the grid, causal."""
    f1 = ffill(fut_1s.copy()); vw1 = ffill(vwap_1s.copy())
    nmin = NSEC // 60
    c1 = np.array([f1[min(m * 60 + 59, NSEC - 1)] for m in range(nmin)])
    seg = [f1[m * 60:(m + 1) * 60] for m in range(nmin)]
    hi = np.array([np.nanmax(s) if np.isfinite(s).any() else np.nan for s in seg])
    lo = np.array([np.nanmin(s) if np.isfinite(s).any() else np.nan for s in seg])
    pc = np.concatenate([[np.nan], c1[:-1]])
    tr = np.nanmax(np.vstack([hi - lo, np.abs(hi - pc), np.abs(lo - pc)]), axis=0)
    s = pd.Series(c1)
    emaF = s.ewm(span=5, adjust=False).mean().to_numpy(); emaS = s.ewm(span=20, adjust=False).mean().to_numpy()
    atr = pd.Series(tr).rolling(30, min_periods=5).mean().to_numpy()
    g = np.arange(NG); m_done = (g * STEP) // 60 - 1               # last completed minute at each grid step
    ok = m_done >= 0
    def at_min(arr):
        out = np.full(NG, np.nan); out[ok] = arr[m_done[ok]]; return out
    f = to_grid(f1); vw = to_grid(vw1)
    d5 = np.abs(np.diff(f, prepend=np.nan))
    path15 = pd.Series(d5).rolling(180, min_periods=60).sum().to_numpy()
    net15 = np.abs(f - np.concatenate([np.full(180, np.nan), f[:-180]]))
    return dict(f=f, vw=vw, emaF=at_min(emaF), emaS=at_min(emaS), atr=at_min(atr),
                mom1=f - np.concatenate([np.full(12, np.nan), f[:-12]]),
                mom3=f - np.concatenate([np.full(36, np.nan), f[:-36]]),
                eff15=net15 / path15, dayhi=np.fmax.accumulate(np.nan_to_num(f, nan=-1e9)),
                daylo=np.fmin.accumulate(np.nan_to_num(f, nan=1e9)))


def option_grid(bid_1s, ask_1s):
    b = to_grid(ffill(bid_1s.copy())); a = to_grid(ffill(ask_1s.copy()))
    d = np.abs(b - np.concatenate([np.full(12, np.nan), b[:-12]]))
    sig = pd.Series(d).rolling(120, min_periods=24).median().to_numpy()   # the normal 1-min move, last 10 min
    return b, a, sig


# --------------------------------------------------------------------------------------------------------------------
# policies: given a trade's arrays over steps after the buy, return a boolean "sell wanted" per step
# --------------------------------------------------------------------------------------------------------------------
ARM = 0.08


def base(t):
    b, e = t['b'], t['e']
    pk = np.fmax.accumulate(np.nan_to_num(b, nan=-1e9))
    R = pk - e; G = pk - b
    armed = pk >= e * (1 + ARM)
    return b, e, pk, R, G, armed


def trend_with(t):
    sd = t['side']
    return (sd * (t['f'] - t['vw']) > 0) & (sd * (t['emaF'] - t['emaS']) > 0)


def pol_f1(t, give=0.30):
    b, e, pk, R, G, armed = base(t)
    return armed & (G >= give * R)


def pol_be(t, floor=0.01):
    b, e, pk, R, G, armed = base(t)
    return armed & (b <= e * (1 + floor))


def pol_noise(t, k=2.0, give=0.30):
    b, e, pk, R, G, armed = base(t)
    return armed & (G >= np.fmax(give * R, k * np.nan_to_num(t['sig'], nan=0.0)))


def pol_trend(t, g_hi=0.5, give=0.30, floor=0.01):
    b, e, pk, R, G, armed = base(t)
    g = np.where(trend_with(t), g_hi, give)
    return armed & ((G >= g * R) | (b <= e * (1 + floor)))


def pol_momo(t, give=0.30, hard=0.60, floor=0.01):
    b, e, pk, R, G, armed = base(t)
    sd = t['side']
    against = (sd * t['mom1'] < 0) & (sd * (t['f'] - t['emaF']) < 0)
    return armed & (((G >= give * R) & against) | (G >= hard * R) | (b <= e * (1 + floor)))


def pol_nt(t, k=2.0, g_hi=0.5, give=0.30, floor=0.01):
    b, e, pk, R, G, armed = base(t)
    g = np.where(trend_with(t), g_hi, give)
    return armed & ((G >= np.fmax(g * R, k * np.nan_to_num(t['sig'], nan=0.0))) | (b <= e * (1 + floor)))


POLICIES = {
    'F1 (live: 8%/30%)': pol_f1,
    'breakeven only': pol_be,
    'noise k1.5': lambda t: pol_noise(t, 1.5), 'noise k2': lambda t: pol_noise(t, 2.0), 'noise k3': lambda t: pol_noise(t, 3.0),
    'trend 0.45': lambda t: pol_trend(t, 0.45), 'trend 0.5': lambda t: pol_trend(t, 0.5), 'trend 0.6': lambda t: pol_trend(t, 0.6),
    'momo 30/60': pol_momo, 'momo 30/50': lambda t: pol_momo(t, 0.3, 0.5),
    'noise2+trend0.5': lambda t: pol_nt(t, 2.0, 0.5), 'noise1.5+trend0.5': lambda t: pol_nt(t, 1.5, 0.5),
    'noise2+trend0.6': lambda t: pol_nt(t, 2.0, 0.6),
}


def first(mask):
    i = np.flatnonzero(mask)
    return int(i[0]) if len(i) else None


def exit_of(t, want, stop_frac=0.25, own_exit=None):
    """Exit step and price: the first wanted sell (+latency), the fallback stop (bid at entry x (1-stop_frac), +latency),
    the partner's own exit (``own_exit`` step, when given and earlier), else the last step."""
    b = t['b']; n = len(b)
    cands = []
    w = first(want)
    if w is not None:
        cands.append((min(w + LAT_STEPS, n - 1), 'sell'))
    s = first(b <= t['e'] * (1 - stop_frac))
    if s is not None:
        cands.append((min(s + LAT_STEPS, n - 1), 'stop'))
    if own_exit is not None:
        cands.append((own_exit, 'own'))
    cands.append((n - 1, 'end'))
    j, why = min(cands)
    px = b[j]
    if np.isnan(px):
        v = b[:j + 1][~np.isnan(b[:j + 1])]
        px = v[-1] if len(v) else t['e']
    return j, float(px), why
