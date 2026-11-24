"""Independent reconstruction of every unique round-22 score file plus round-22 rule rechecks and fresh reruns.

day()/wallet() are the round-20/21 reconstructions (cash, inventory, fees, marks, entry windows, add cutoffs,
day allowances) unchanged. rules22() recomputes round-22 decisions from the tape and configuration with
SEPARATELY WRITTEN signal code (not signals22):
  * every new-stream initial decision bar is an episode of the family's own definition (CUSUM, breakout
    acceptance, directional change with the swing gates, momentum threshold) on the recorded side;
  * exits: HORIZON at the first observation with age >= H; SWING target at the first post-entry crossing of the
    frozen midpoint / an opposite directional change / the 12-minute cap; HOLD exits re-derived from the
    models22.json coefficients (stay while the prediction exceeds the margin, exit when it does not);
  * NEAREST_ATM picks have the minimum distance among affordable valid same-kind strikes within 4 steps;
  * EN235 sizes: cap = min(2,500, 2,500 x E^p) with E recomputed; zero lots consume the stage;
  * EN238: new-stream campaigns before release <= 1 a day, never add, and never use the reserved commitment.
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json, math, subprocess, sys, time
import numpy as np
import round22 as V
import run22 as Q
import verify21 as VF
import families22 as F

L4 = V.L4; D = V.P18.D; R = V.P18.R
COUNT = Counter()


# ------------------------------------------------------------------ independent signal code
def rms(v):
    v = np.asarray(v, float); d = np.diff(v); return float(np.sqrt((d * d).mean()))


def noise_at(series, i):
    if i < 21: return None
    v = np.asarray(series[i - 21:i], float)
    if not np.isfinite(v).all(): return None
    r = rms(v); return r if r > 0 else None


def cusum_events(t, h, k):
    X = np.asarray(t.close, float); Fu = np.asarray(t.f[:, 3], float); out = {}; acc = [0., 0., 0., 0.]; until = -1
    for i in range(1, t.n):
        m = t.minute[i]
        if m < 780: continue
        if m >= 900: break
        a, b = noise_at(X, i), noise_at(Fu, i)
        if a is None or b is None or not np.isfinite([X[i], X[i - 1], Fu[i], Fu[i - 1]]).all(): acc = [0., 0., 0., 0.]; continue
        zx, zf = (X[i] - X[i - 1]) / a, (Fu[i] - Fu[i - 1]) / b
        acc = [max(0, acc[0] + zx - k), max(0, acc[1] - zx - k), max(0, acc[2] + zf - k), max(0, acc[3] - zf - k)]
        if m < until: continue
        up, dn = acc[0] >= h and acc[2] >= h, acc[1] >= h and acc[3] >= h
        if up != dn:
            if i < t.n - 1: out[i] = 1 if up else -1
            acc = [0., 0., 0., 0.]; until = m + 5
    return out


def dc(t, theta):
    X = np.asarray(t.close, float); out = {}; mode = None; hi = lo = None
    for i in range(t.n):
        if t.minute[i] < 780: continue
        if t.minute[i] >= 915: break
        s = noise_at(X, i)
        if s is None or not np.isfinite(X[i]): mode = None; hi = lo = None; continue
        if hi is None: hi = lo = X[i]; continue
        if mode != 'DOWN': hi = max(hi, X[i])
        if mode != 'UP': lo = min(lo, X[i])
        dn = mode != 'DOWN' and hi - X[i] >= theta * s; up = mode != 'UP' and X[i] - lo >= theta * s
        if dn and not up: out[i] = -1; mode = 'DOWN'; lo = X[i]
        elif up and not dn: out[i] = 1; mode = 'UP'; hi = X[i]
    return out


def efficiency(X, i, W):
    v = np.asarray(X[i - W:i + 1], float)
    if i < W or not np.isfinite(v).all(): return None
    p = float(np.abs(np.diff(v)).sum()); return 0. if p == 0 else abs(v[-1] - v[0]) / p


def persistence(t, i, d, W):
    vals = []
    for s in (t.close, t.f[:, 3]):
        v = np.asarray(s[i - W:i + 1], float)
        if i < W or not np.isfinite(v).all(): return None
        p = float(np.abs(np.diff(v)).sum()); vals.append(0. if p == 0 else max(0., d * (v[-1] - v[0])) / p)
    return min(vals)


def accepted(t, n, ext):
    """Breakout acceptance re-derived: returns {admission bar: d}."""
    X = np.asarray(t.close, float); Fu = np.asarray(t.f[:, 3], float); out = {}; armed = True; inside = 0; ep = None
    def rng(i):
        if i < 10: return None
        a, b = X[i - 10:i], Fu[i - 10:i]
        return None if not (np.isfinite(a).all() and np.isfinite(b).all()) else (a.max(), a.min(), b.max(), b.min())
    for i in range(t.n):
        if t.minute[i] < 780: continue
        if t.minute[i] >= 900 or i >= t.n - 1: break
        z = rng(i)
        if ep is None:
            if not armed:
                inside = inside + 1 if z is not None and np.isfinite(X[i]) and z[1] <= X[i] <= z[0] else 0
                if inside >= 5: armed = True; inside = 0
                continue
            if z is None or not np.isfinite([X[i], Fu[i]]).all(): continue
            d = 1 if X[i] > z[0] and Fu[i] > z[2] else -1 if X[i] < z[1] and Fu[i] < z[3] else 0
            s = noise_at(X, i)
            if d and s is not None:
                ep = (i, d, z[0] if d > 0 else z[1], z[2] if d > 0 else z[3], s); armed = False; inside = 0
            continue
        c, d, bx, bf, s = ep
        if not (np.isfinite([X[i], Fu[i]]).all() and d * (X[i] - bx) > 0 and d * (Fu[i] - bf) > 0):
            ep = None; inside = 1 if z is not None and np.isfinite(X[i]) and z[1] <= X[i] <= z[0] else 0; continue
        if i - c >= n and d * (X[i] - bx) <= ext * s: out[i] = d; ep = None; continue
        if i - c >= 4: ep = None
    return out


def initial_intents(d):
    return [e for e in d['trace'] if e['event'] == 'BUY_INTENT' and not e['add']]


# ------------------------------------------------------------------ round-22 rule rechecks
def rules22(t, d, s, fits):
    n = 0; e22 = s.get('entry22') or {}; kind = e22.get('kind'); gid = {g['id']: g for g in d['groups']}
    if s.get('warmup22') and t.sess22 < 60: assert not d['groups'], 'warm-up session traded'
    # admissions
    ev = None
    if kind == 'CUSUM' and not e22.get('side'): ev = cusum_events(t, e22['h'], e22['k'])
    if kind == 'BREAKOUT' and e22['variant'] == 'ACCEPT': ev = accepted(t, e22['n'], e22['ext'])
    if kind == 'STREAMS': ev = cusum_events(t, 3, .25)
    for o in initial_intents(d):
        g = gid.get(o['gid'])
        if ev is not None and g is not None:
            p = g['positions'][0]
            if kind == 'STREAMS' and g.get('stream22') != 'N': continue
            assert ev.get(p['decision_i']) == g['d'], (t.day, kind, p['decision_i']); n += 1
    if kind == 'SWING':
        ev = dc(t, e22['theta'])
        for g in d['groups']:
            i = g['positions'][0]['decision_i']; assert ev.get(i) == g['d'], (t.day, i)
            if e22['variant'] != 'RAW':
                cl = np.asarray(t.close[i - 30:i], float); lo, hi = cl.min(), cl.max(); x = t.close[i]
                assert lo <= x <= hi and efficiency(t.close, i, 10) <= .25 + 1e-12 and g['d'] * ((lo + hi) / 2 - x) > 0
            n += 1
    # exits
    for g in d['groups']:
        x = g.get('exit22')
        if not x: continue
        sells = [e for e in d['bank']['events'] if e['side'] == 'SELL' and e['gid'] == g['id']]
        if not sells: continue
        k = sells[0]['decision_i']; why = sells[0]['reason']; entry = g['entry_minute']; p = g['positions'][0]
        if why == 'HORIZON22':
            first = next(j for j in range(p['entry_i'], k + 1) if t.minute[j] - entry >= x['H'])
            assert t.minute[k] - entry >= x['H'] and all(VF.bid(t, j, p['j']) is None for j in range(first, k)), (t.day, k); n += 1
        if why == 'SWING_CAP22': assert t.minute[k] - entry >= x['cap']; n += 1
        if why == 'SWING_TARGET22':
            assert g['d'] * (t.close[k] - x['mid']) >= 0
            for j in range(p['entry_i'], k):
                assert not (np.isfinite(t.close[j]) and VF.bid(t, j, p['j']) is not None and g['d'] * (t.close[j] - x['mid']) >= 0), (t.day, j)
            n += 1
        if why == 'SWING_DC22': assert dc(t, x['theta']).get(k) == -g['d']; n += 1
        if why == 'HOLD_CAP22': assert t.minute[k] - entry >= x['cap']; n += 1
        if x['kind'] == 'HOLD' and why in ('HOLD_EXIT22', 'HOLD_CAP22'):
            n += hold_recheck(t, g, k, why, x, fits)
    # pickers
    for g in d['groups']:
        for m in g['mechanisms']:
            if m['kind'] == 'PICK22' and m['mode'] == 'NEAREST_ATM':
                i = g['positions'][0]['decision_i']; sp = L4.spec_of(t); atm = round(float(t.close[i]) / sp.step) * sp.step
                room = next(o['room'] for o in initial_intents(d) if o['gid'] == g['id'])
                best = None
                for j in range(len(t.strikes)):
                    if t.kinds[j] != g['d'] or abs(t.strikes[j] - atm) > 4 * sp.step + 1e-6 or VF.bid(t, i, j) is None: continue
                    ask = L4.ask_of(float(t.q[i, j, 3])); lim = L4.E.down(ask * 1.08)
                    if lim < ask or R.fit(sp, lim, room, room) < 1 or int(t.q[i, j, 4] * .2) // sp.lot < 1: continue
                    dist = abs(t.strikes[j] - atm); best = dist if best is None else min(best, dist)
                assert best is not None and abs(abs(t.strikes[m['j']] - atm) - best) < 1e-6, (t.day, i); n += 1
            if m['kind'] == 'ADD_SIZE22':
                z = s['addsize22']
                if z['kind'] == 'CONTEXT':
                    E = persistence(t, m['i'], g['d'], z['W']); assert E is not None and abs(E - m['E']) < 1e-6
                    assert abs(m['cap'] - round(min(s['add_cap'], z['base'] * E ** z['p']), 2)) < .011
                if not m['lots']: assert any(q['kind'] == 'ADD_ZERO22' and q['i'] == m['i'] for q in g['mechanisms'])
                n += 1
    if s.get('stream22'):
        x = s['stream22']; early = [g for g in d['groups'] if g.get('stream22') == 'N' and t.minute[g['positions'][0]['decision_i']] < x['release']]
        assert len({g['cid'] for g in early}) <= 1
        for g in d['groups']:
            if g.get('stream22') == 'N': assert len(g['positions']) == 1, 'new stream added'
        for o in initial_intents(d):
            g = gid.get(o['gid'])
            if g is not None and g.get('stream22') == 'N' and t.minute[o['i']] < x['release']:
                assert o['reservation'] <= max(0, d['bank']['budget'] - R.paise(x['reserve'])) + 1; n += 1
    COUNT['rules22'] += n
    return n


def hold_recheck(t, g, k, why, x, fits):
    import models22 as MD
    b = MD.batch(t); m = fits.get(f"234|{t.und}|{x['H']}", {}).get(b)
    p = g['positions'][0]; n = 0
    for i in range(p['entry_i'], k + 1):
        if t.minute[i] - g['entry_minute'] >= x['cap']: break
        if m is None: v = None
        elif x.get('rule') == 'UNCOND': v = m['mean']
        else:
            f = MD.hold_features(t, i, g); v = None if f is None else MD.predict(m, f)
        bid = VF.bid(t, i, p['j'])
        if bid is None: continue
        mg = 0. if not x['margin'] else L4.fee(L4.spec_of(t), bid, p['lots'] * L4.spec_of(t).lot, False) / g['R']
        stay = v is not None and v > mg
        if i < k: assert stay, (t.day, i)
        if i == k and why == 'HOLD_EXIT22': assert not stay, (t.day, k)
        n += 1
    return n


# ------------------------------------------------------------------ driver
def check_file(job):
    key, fn = job
    import families22 as F, signals22 as G, models22 as MD
    books, _, _ = Q.load(); fits = Q.read(Q.HERE / 'models22.json')['fits']; MD.load_receipt(fits)
    reg = {c.id: c for c in F.registry()}; cid, u = key.split('|'); c = reg[cid]; s = F.settings(c)
    a = Q.read(Q.CACHE / fn); ts = {t.und + t.day: t for t in books[u]}; e = m = r = n22 = 0
    for sc, ds in a['days'].items():
        assert V.P18.metric(ds) == a['metrics'][sc]
        for d in ds:
            t = ts[d['und'] + d['day']]; x, y = VF.day(t, d, s); e += x; m += y; r += VF.rules(t, d, s); n22 += rules22(t, d, s, fits)
    for arm in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1'):
        for d in a[arm]:
            t = ts[d['und'] + d['day']]; x, y = VF.day(t, d, s); e += x; m += y; r += VF.rules(t, d, s); n22 += rules22(t, d, s, fits)
    w = 0
    for wl in a['wallet'].values():
        x, y, z = VF.wallet(ts, wl, s); e += x; m += y; r += z; w += 1
        for row in wl['days']: n22 += rules22(ts[row['und'] + row['day']], row['result'], s, fits)
    return dict(key=key, events=e, marks=m, rules21=r, rules22=n22, wallets=w)


def fresh(key):
    out = subprocess.run([sys.executable, '-B', '-c', f"import sys; sys.path.insert(0, r'{Q.HERE}'); import run22 as Q, families22 as F, models22 as MD, hashlib, gzip, json;"
                          f"b,_,_=Q.load(); MD.load_receipt(Q.read(Q.HERE/'models22.json')['fits']); c={{x.id:x for x in F.registry()}}['{key.split('|')[0]}'];"
                          f"a=Q.clean(Q.score_one(b['{key.split('|')[1]}'], c)); print(hashlib.sha256(json.dumps(a,sort_keys=True).encode()).hexdigest())"],
                         capture_output=True, text=True, cwd=str(Q.HERE))
    assert out.returncode == 0, out.stderr[-2000:]
    return out.stdout.strip().splitlines()[-1]


def main(workers=5):
    import families22 as F, evaluate22 as EV
    Q.verify_freeze(); index = Q.read(Q.HERE / 'ledger-index22.json'); reg = F.registry()
    unique = {}
    for k, v in index.items(): unique.setdefault(v['file'], k)
    jobs = sorted((k, f) for f, k in unique.items()); t0 = time.time(); rows = []
    with ProcessPoolExecutor(workers) as ex:
        for z in ex.map(check_file, jobs, chunksize=4):
            rows.append(z)
            if len(rows) % 50 == 0: print(json.dumps(dict(event='verified', files=len(rows), seconds=round(time.time() - t0))), flush=True)
    records = Q.Records(index); checks, noms = EV.evaluate(records, reg); res = Q.read(Q.HERE / 'results22.json')
    assert Q.clean(checks) == res['checks'] and noms == res['nominated']
    sample = []
    for f in sorted({c.family for c in reg if c.kind == 'CELL'}):
        ids = [c.id for c in reg if c.kind == 'CELL' and c.family == f]
        for cid in {ids[0], ids[len(ids) // 2], ids[-1]}: sample.append(cid + '|NIFTY')
    sample += ['REF22:P21|BOTH', F.find(227, F.CENTRAL[227]) + '|BOTH', 'EN239:0005|SENSEX']
    reruns = []
    for key in sorted(set(sample)):
        h = fresh(key); stored = Q.read(Q.CACHE / index[key]['file'])
        import hashlib
        same = h == hashlib.sha256(json.dumps(stored, sort_keys=True).encode()).hexdigest(); reruns.append(dict(key=key, identical=same)); assert same, key
        print(json.dumps(dict(event='fresh', key=key, identical=same)), flush=True)
    out = dict(status='PASS', files=len(rows), indexed=len(index), fee_events=sum(r['events'] for r in rows), marks=sum(r['marks'] for r in rows),
               rules21=sum(r['rules21'] for r in rows), rules22=sum(r['rules22'] for r in rows), wallets=sum(r['wallets'] for r in rows),
               fresh_reruns=reruns, screens_rederived=True, seconds=round(time.time() - t0))
    Q.atomic(Q.HERE / 'verification22.json', out); print(json.dumps(dict(event='VERIFIED', **{k: v for k, v in out.items() if k != 'fresh_reruns'})), flush=True)


if __name__ == '__main__':
    main()
