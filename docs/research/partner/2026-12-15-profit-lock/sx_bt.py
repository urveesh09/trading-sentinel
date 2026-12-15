"""Sell-advisory backtest on the partner's real trades, per-second bids, causal rules, 15 s reaction latency."""
import json, sys, os, numpy as np
from datetime import datetime, timezone, timedelta
IST = timezone(timedelta(hours=5, minutes=30))
S = sys.argv[1]; DAYS = sys.argv[2].split(','); OUT = sys.argv[3]
LAT = int(os.environ.get('LAT', 15)); SAMPLE = int(os.environ.get('SAMPLE', 1)); N = 22600; END = int(6 * 3600 + 10 * 60)  # 15:25
D = json.load(open(f'{S}/sx/trips.json'))
plans = {}
for p in D['plans']: plans.setdefault(p['position_key'], []).append(p)
def ch(orders, b, s): return 23.6 * orders + 0.00045 * b + 0.00192 * s
def ffill(a):
    m = ~np.isnan(a); idx = np.where(m, np.arange(len(a)), 0); np.maximum.accumulate(idx, out=idx); r = a[idx]; r[:np.argmax(m)] = np.nan; return r
def load(day):
    j = json.load(open(f'{S}/sx/{day}.json')); day0 = j['day0']; ser = {}
    for sym, d in j['series'].items():
        b = np.full(N, np.nan); a = np.full(N, np.nan); l = np.full(N, np.nan); vw = np.full(N, np.nan)
        for s, (bb, aa, ll, vv, ap) in d.items():
            s = int(s)
            if 0 <= s < N:
                if bb: b[s] = bb
                if aa: a[s] = aa
                if ll: l[s] = ll
                if ap: vw[s] = ap
        ser[sym] = dict(b=ffill(b), a=ffill(a), l=ffill(l), vw=ffill(vw))
    for k in ('NIFTY_FUT', 'SENSEX_FUT'):
        if k in ser:
            l = ser[k]['l']; m = len(l) // 60
            cl = np.array([l[min(i * 60 + 59, N - 1)] for i in range(m)])   # 1-min closes, known at end of minute
            hi = np.array([np.nanmax(l[i * 60:i * 60 + 60]) if not np.all(np.isnan(l[i * 60:i * 60 + 60])) else np.nan for i in range(m)])
            lo = np.array([np.nanmin(l[i * 60:i * 60 + 60]) if not np.all(np.isnan(l[i * 60:i * 60 + 60])) else np.nan for i in range(m)])
            pc = np.concatenate([[np.nan], cl[:-1]])
            tr = np.nanmax(np.vstack([hi - lo, np.abs(hi - pc), np.abs(lo - pc)]), axis=0)
            atr = np.array([np.nanmean(tr[max(0, i - 29):i + 1]) for i in range(m)])  # through minute i (completed)
            ser[k].update(cl=cl, atr=atr)
    return day0, ser
def sec(ts, day0): return int(datetime.fromisoformat(ts).timestamp()) - day0
# ---------------- rules: return the second a SELL message would go out, or None ----------------
def rule_giveback(arm_pct, give):
    def f(ctx):
        e, b = ctx['e'], ctx['b']; pk = -1e9; armed = False
        for s in range(ctx['i0'] + 1, ctx['lim']):
            if s % SAMPLE: continue
            px = b[s]
            if np.isnan(px): continue
            if px > pk: pk = px
            if not armed and pk - e >= arm_pct * e: armed = True
            if armed and px <= pk - give * (pk - e): return s
        return None
    return f
def rule_index_trail(k_atr, arm_pct=0.05):
    def f(ctx):
        e, b, fl, atr, sd = ctx['e'], ctx['b'], ctx['fut'], ctx['atr'], ctx['side']; best = None; armed = False
        for s in range(ctx['i0'] + 1, ctx['lim']):
            px, ix = b[s], fl[s]
            if np.isnan(px) or np.isnan(ix): continue
            if not armed and px - e >= arm_pct * e: armed = True
            v = sd * ix; best = v if best is None or v > best else best
            m = s // 60 - 1
            if armed and m >= 0 and not np.isnan(atr[m]) and best - v >= k_atr * atr[m]: return s
        return None
    return f
def rule_exhaustion(mult, arm_pct=0.05):
    def f(ctx):
        e, b, cl, atr, sd = ctx['e'], ctx['b'], ctx['cl'], ctx['atr'], ctx['side']; m0 = ctx['i0'] // 60
        if m0 < 1: return None
        start = cl[m0 - 1]; reached = False
        for m in range(m0, min(len(cl), ctx['lim'] // 60)):
            s = m * 60 + 59
            if s <= ctx['i0'] or np.isnan(cl[m]) or np.isnan(atr[m]): continue
            if not reached and sd * (cl[m] - start) >= mult * atr[m] * np.sqrt(30) and b[s] - ctx['e'] >= arm_pct * ctx['e']: reached = True; continue
            if reached and sd * (cl[m] - cl[m - 1]) < 0: return s
        return None
    return f
def rule_vwap(arm_pct=0.05):
    def f(ctx):
        e, b, cl, vw, sd = ctx['e'], ctx['b'], ctx['cl'], ctx['vw'], ctx['side']; armed = False
        for m in range(ctx['i0'] // 60, min(len(cl), ctx['lim'] // 60)):
            s = m * 60 + 59
            if s <= ctx['i0'] or np.isnan(cl[m]) or np.isnan(vw[s]): continue
            if not armed and b[s] - e >= arm_pct * e: armed = True
            if armed and sd * (cl[m] - vw[s]) < 0: return s
        return None
    return f
def rule_target(ctx):
    t = ctx['target']
    if not t: return None
    for s in range(ctx['i0'] + 1, ctx['lim']):
        if ctx['b'][s] >= t: return s
    return None
def any_of(*rs):
    def f(ctx):
        hits = [r(ctx) for r in rs]; hits = [h for h in hits if h is not None]; return min(hits) if hits else None
    return f
RULES = {
 'giveback arm8% give50%': rule_giveback(0.08, 0.5), 'giveback arm8% give30%': rule_giveback(0.08, 0.3),
 'giveback arm15% give50%': rule_giveback(0.15, 0.5), 'giveback arm15% give30%': rule_giveback(0.15, 0.3),
 'index trail 2 ATR1m': rule_index_trail(2), 'index trail 3 ATR1m': rule_index_trail(3), 'index trail 4 ATR1m': rule_index_trail(4),
 'exhaustion 1.0 sigma30 + turn': rule_exhaustion(1.0), 'exhaustion 1.5 sigma30 + turn': rule_exhaustion(1.5),
 'vwap cross against': rule_vwap(), 'plan target touched': rule_target,
 'giveback15/50 or trail3': any_of(rule_giveback(0.15, 0.5), rule_index_trail(3)),
}
if os.environ.get('ONLY'): RULES = {k: v for k, v in RULES.items() if k == os.environ['ONLY']}
# ---------------- evaluation ----------------
rows = []
for day in DAYS:
    day0, ser = load(day)
    for t in [t for t in D['trips'] if t['session_date'] == day and t['closed_at']]:
        sym = t['tradingsymbol']
        if sym not in ser: continue
        idxk = 'SENSEX_FUT' if sym.startswith('SENSEX') else 'NIFTY_FUT'
        if idxk not in ser: continue
        o = ser[sym]; fx = ser[idxk]
        i0, i1 = sec(t['first_at'], day0), sec(t['closed_at'], day0)
        if not (0 <= i0 < END and i1 > i0): continue
        pj = None
        for p in sorted(plans.get(t['position_key'], []), key=lambda p: p['computed_at']):
            if p['computed_at'][:19].replace(' ', 'T') >= t['first_at'][:19]: pj = json.loads(p['plan_json']); break
        side = 1 if sym.endswith('CE') else -1
        lim = min(N - LAT - 1, END, i0 + 3600)
        ctx = dict(e=t['entry'], b=o['b'], i0=i0, lim=lim, fut=fx['l'], atr=fx['atr'], cl=fx['cl'], vw=fx['vw'], side=side,
                   target=(pj or {}).get('target'), stop=(pj or {}).get('stop'))
        seg = o['b'][i0:i1 + 1]; e, q = t['entry'], t['bought']
        r = dict(day=day, sym=sym, t0=t['first_at'][11:19], i0=i0, i1=i1, e=e, x=t['exit'], q=q, orders=t['orders'], net=t['realised'],
                 mfe=float(np.nanmax(seg) - e) if len(seg) else 0.0, stop=ctx['stop'], target=ctx['target'])
        # replace-exits baseline: plan stop / 60 min (no advisory) and per-rule
        def run(rule, replace):
            fire = rule(ctx) if rule else None
            if not replace:
                if fire is not None and fire + LAT < i1:
                    px = o['b'][fire + LAT]
                    if not np.isnan(px): return float(px), fire + LAT, True
                return t['exit'], i1, False
            st = ctx['stop'] or e * 0.7
            for s in range(i0 + 1, lim):
                if fire is not None and s == fire + LAT: return float(o['b'][s]), s, True
                if o['b'][s] <= st: return float(o['b'][min(s + LAT, N - 1)]), s + LAT, False
            v = o['b'][i0:lim + 1]; v = v[~np.isnan(v)]
            return (float(v[-1]) if len(v) else t['exit']), lim, False
        for name, rule in [('NONE', None)] + list(RULES.items()):
            for rep in (False, True):
                px, js, fired = run(rule, rep)
                lot = 20 if sym.startswith('SENSEX') else 65
                r[f'{name}|{"replace" if rep else "earlier"}'] = (round((px - e) * q - ch(t['orders'], e * q, px * q), 1), fired, js, px,
                                                                 round((px - e) * lot - ch(2, e * lot, px * lot), 1))
        rows.append(r)
json.dump(rows, open(OUT, 'w'))
print('trades', len(rows))
