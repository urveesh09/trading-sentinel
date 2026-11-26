"""Reachable held states and their conditional heads (EN375-EN378). No money is printed.

States come from replaying the frozen V0 policy (adverse fills) on every GRID3 ORIG2500 action:
each completed minute bar between the fill and the exit decision. Labels are counterfactual
two-arm comparisons on later executable bars (adverse model):
  CONT  incremental receipts per lot of HOLD (re-decide two minutes later unless the V0 net stop
        triggers first) minus SELL now; only the remaining sell fees count (entry fee is sunk).
  CHECK at the first +50% / +100% bid checkpoint: remaining receipts of keeping one lot to the
        EN369:0003 rule (additional +100% from the checkpoint bid, the V0 stop, 12 minutes or the
        flat) minus SELL now, and the tail event itself.
  ADD   at the first 0.125R / 0.25R net gain: one extra lot bought at the next bar within the
        no-chase limit and sold at the parent's own exit bar.
"""
from collections import defaultdict
import gzip, json, math, pickle, sys
import numpy as np
import round36 as R
import actions36 as A
import labels36 as L

P = R.P; L4 = R.L4
CACHE = R.HERE / '_local/held36'
SC = 'adverse'


def ex(t, k, j, side, lot_cap=1):
    """First executable fill at or after bar k (adverse), retrying each later bar until 15:30."""
    while k < t.n and t.minute[k] <= 930:
        n, px = L4.executable(L4.spec_of(t), t, k, j, side, SC, lot_cap)
        if n: return k, float(px)
        k += 1
    return None, None


def net1(sp, fp, bid):
    """One-lot group net (inherited convention): (bid - entry)*lot - buy fee - sell fee."""
    return (bid - fp) * sp.lot - L4.fee(sp, fp, sp.lot, True) - L4.fee(sp, bid, sp.lot, False)


def reserve(sp, fp): return float(L4.reserve(sp, fp, 1))


def stop_hit(t, k, j, sp, fp, R0, sl=.25):
    v = t.q[k, j, 2]
    return bool(np.isfinite(v) and v > 0 and net1(sp, fp, L4.bid_of(float(v))) <= -sl * R0)


def sell_value(t, k, j, sp):
    """Receipts per lot of a sale decided at bar k (fills at the next executable bar)."""
    b, px = ex(t, k + 1, j, 'SELL')
    return None if px is None else px * sp.lot - L4.fee(sp, px, sp.lot, False)


def cont_label(t, k, j, sp, fp, R0):
    now = sell_value(t, k, j, sp)
    if now is None: return None
    h = k + 2
    if k + 1 < t.n and stop_hit(t, k + 1, j, sp, fp, R0): h = k + 1
    while h > k + 1 and t.minute[h] > R.HARD_EXIT: h -= 1
    later = sell_value(t, h, j, sp)
    return None if later is None else later - now


def check_label(t, k, j, sp, fp, R0, bid_k):
    """EN369:0003 rule from checkpoint k: tail = close bid >= 2 x checkpoint bid within 12 minutes,
    before the V0 net stop; exit decided at the tail, the stop, 12 minutes or the flat."""
    now = sell_value(t, k, j, sp)
    if now is None: return None
    tail = False; h = None
    for m in range(k + 1, min(t.n, k + 13)):
        if t.minute[m] >= R.HARD_EXIT: h = m; break
        if stop_hit(t, m, j, sp, fp, R0): h = m; break
        v = t.q[m, j, 3]
        if np.isfinite(v) and v > 0 and L4.bid_of(float(v)) >= 2 * bid_k: tail = True; h = m; break
    if h is None: h = min(t.n - 1, k + 12)
    later = sell_value(t, h, j, sp)
    return None if later is None else dict(value=later - now, tail=tail)


def add_label(t, k, j, sp, xi):
    """One added lot: buy at bar k+1 within the 1% no-chase limit, sell at the parent's exit fill bar."""
    v = t.q[k, j, 3]
    if not np.isfinite(v) or v <= 0 or xi is None or k + 1 >= xi: return None
    lim = L4.E.down(L4.ask_of(float(v)) * 1.01)
    n, px = L4.executable(sp, t, k + 1, j, 'BUY', SC, 1)
    if not n or px > lim: return 0.
    n2, sx = L4.executable(sp, t, xi, j, 'SELL', SC, 1)
    if not n2:
        b, sx = ex(t, xi + 1, j, 'SELL')
        if sx is None: return -(px * sp.lot + L4.fee(sp, px, sp.lot, True))
    return (sx - px) * sp.lot - L4.fee(sp, px, sp.lot, True) - L4.fee(sp, sx, sp.lot, False)


def state_x(t, k, d, j, plan, entry_minute, netR, peakR, since):
    v, why = A.features(t, k, d, j, plan)
    if v is None: return None
    return [float(a) for a in v] + [(float(t.minute[k]) - entry_minute) / 134., netR, peakR, since / 134.]


def states_of(t, r):
    """All reachable V0 held states of one filled action (adverse V0 label)."""
    lab = r['labels'][L.V0_POLICY][SC]
    if lab['c'] == 0 or lab['fi'] is None: return []
    sp = L4.spec_of(t); j, d, fp = r['j'], r['d'], lab['fp']; R0 = reserve(sp, fp)
    xi = lab['xi']; last = (xi - 1) if xi is not None else min(t.n - 1, int(np.searchsorted(t.minute, R.HARD_EXIT)))
    plan = dict(limit=r['limit']); entry_minute = float(t.minute[lab['fi']]) - 1
    out = []; peak = -1e18; peak_m = entry_minute; first = {}
    for k in range(lab['fi'], last + 1):
        v = t.q[k, j, 3]
        if not np.isfinite(v) or v <= 0: continue
        bid = L4.bid_of(float(v)); n = net1(sp, fp, bid)
        if n > peak: peak, peak_m = n, float(t.minute[k])
        x = state_x(t, k, d, j, plan, entry_minute, n / R0, peak / R0, float(t.minute[k]) - peak_m)
        if x is None: continue
        z = dict(day=r['day'], aid=f"{r['day']}|{r['i']}|{d}|{j}", k=k, x=x, cont=cont_label(t, k, j, sp, fp, R0))
        for c in (.5, 1.):
            if f'check{c}' not in first and bid >= (1 + c) * fp:
                first[f'check{c}'] = True; z[f'check{c}'] = check_label(t, k, j, sp, fp, R0, bid)
        for g in (.125, .25):
            if f'add{g}' not in first and n >= g * R0:
                first[f'add{g}'] = True; z[f'add{g}'] = add_label(t, k, j, sp, xi)
        out.append(z)
    return out


def build(und):
    p = CACHE / f'{und}.pkl'
    if p.exists():
        with open(p, 'rb') as f: return pickle.load(f)
    c, s = L.base_settings(); out = []
    for t in R.minute_books()[und]:
        with gzip.open(L.path(und, t.day), 'rt', encoding='utf-8') as f: rows = json.load(f)['rows']
        with P.scope(t, s, c):
            for r in rows:
                if r['pop'] == 'GRID3' and 'ORIG2500' in r['tags']:
                    for z in states_of(t, r): out.append(z)
    CACHE.mkdir(parents=True, exist_ok=True)
    with open(p, 'wb') as f: pickle.dump(out, f)
    return out


if __name__ == '__main__':
    from collections import Counter
    for u in ('NIFTY', 'SENSEX'):
        z = build(u)
        print('HELD36', u, 'states', len(z), 'cont known', sum(s['cont'] is not None for s in z),
              'check0.5/1', sum('check0.5' in s for s in z), sum('check1.0' in s for s in z),
              'add', sum('add0.125' in s for s in z), sum('add0.25' in s for s in z), flush=True)
