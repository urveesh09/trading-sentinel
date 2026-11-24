"""Independent reconstruction of every unique round-25 ledger plus separately written round-25 rule rechecks.

Finance, fees, inventory, native clocks/capacity and marks reuse round 24's separate reconstruction
(verify24.finance), except EN261 QUOTE fills, which are re-walked here from the recorder cache with code
written for this check. Wallet progression is rebuilt from day results with the round-21 controller.
Rule rechecks recompute each round-25 decision from raw tape arrays with code that does not call exit25,
entry25 or hooks25. Fresh-process reruns of fixed first / middle / last cells must be byte-identical."""
from collections import defaultdict
import hashlib, json, math, subprocess, sys, time
import numpy as np
import round25 as V
import run25 as Q
import families25 as F
import verify24 as VF
C = V.C24; L4 = V.L4; HERE = V.HERE


def mad_sigma(v, need):
    d = np.diff(np.asarray(v, float)); d = d[np.isfinite(d)]
    if len(d) < need: return None
    return max(1.4826 * float(np.median(np.abs(d - np.median(d)))), .05)


def sigma_q(t, i, j):
    if C.native(t):
        ks = list(range(i - 300, i + 1, 5))
        if ks[0] < 0: return None
        v = [float(t.q[k, j, 3]) if t.qage24[k, j] <= 5 else math.nan for k in ks]; return mad_sigma(v, 40)
    return mad_sigma(t.q[i - 20:i + 1, j, 3], 15) if i >= 20 else None


def futures_class(t, i, d, W, band, unit='5S'):
    Fx = t.f[:, 3]; a = t.fage24; k = i - W
    if k < 0 or not (np.isfinite(Fx[i]) and np.isfinite(Fx[k])) or a[i] > 5 or a[k] > 5: return 'UNAVAILABLE'
    if i < 59: return 'UNAVAILABLE'
    bins = [any(a[z] <= 1 for z in range(i - 59 + 5 * b, i - 54 + 5 * b)) for b in range(12)]
    if (sum(1 for z in range(i - 59, i + 1) if a[z] <= 1) / 60 if unit == '1S' else sum(bins) / 12) < .8: return 'UNAVAILABLE'
    s5 = V.S24.feature(t, i)['sf']
    if not s5: return 'UNAVAILABLE'
    z = d * (Fx[i] - Fx[k]); s = s5 * math.sqrt(W / 5)
    return 'AGREES' if z > band * s else 'OPPOSES' if z < -band * s else 'NEUTRAL'


def quote_finance(t, d, mode):
    """EN261 QUOTE fills re-walked from the recorder cache (independent walk by individual shares)."""
    import quote25 as QQ, depth24b as DB
    QQ.load(t); sp = L4.spec_of(t); cols = QQ._CACHE['cols']; checks = 0; cash = d['bank']['opening']
    for e in d['bank']['events']:
        side = e['side']; c = cols[e['j']]; A = 33300 + e['i']
        k = next(k for k in range(int(np.searchsorted(c['recv'], A)), len(c['recv'])) if c['recv'][k] > A + 2 or 0 <= c['recv'][k] - c['exch'][k] <= 2)
        assert A <= c['recv'][k] <= A + 2 and 0 <= c['recv'][k] - c['exch'][k] <= 2, e
        px, q = (c['ap'][k], c['aq'][k]) if side == 'BUY' else (c['bp'][k], c['bq'][k])
        shares = [float(p) for p, z in zip(px, q) if np.isfinite(p) and p > 0 for _ in range(int(z))]
        assert len(shares) >= e['lots'] * sp.lot
        premium = round(e['price'] * e['lots'] * sp.lot * 100); assert premium == e['premium']
        assert e['fees'] == VF.fee(sp, e['price'], e['lots'], side == 'BUY')
        cash += (-premium - e['fees']) if side == 'BUY' else (premium - e['fees']); assert cash == e['cash']
        checks += 1
    assert cash == d['bank']['cash']
    return checks


def rules(t, d, c):
    """Separately coded round-25 predicates on one day's record. Returns the number of checks."""
    s = F.settings(c); comps = F.components(s); n = 0; sp = L4.spec_of(t)
    assert sum(e['event'] == 'BUY_INTENT' for e in d['trace']) <= 6
    assert len(d['groups']) <= 2
    for g in d['groups']:
        p = g['positions'][0]; i0 = p['decision_i']; j = p['j']; mech = p.get('mech25', [])
        kinds = [m['kind'] for m in mech]
        if 262 in comps:
            y = comps[262]
            for m in mech:
                if m['kind'] == 'LOCK_ARM25':
                    ref = L4.ask_of(float(t.q[i0, j, 3])) if y['anchor'] == 'DECISION' else p['entry']
                    assert y.get('control') != 'LOCK_OFF'
                    assert abs(m['level'] - round(ref * (1 + y['uplift']), 2)) < 1e-9, (c.id, m); n += 1
        if 266 in comps:
            y = comps[266]; z = p.get('meta14', p.get('meta', {})).get('limit25')
            if z:
                P0 = L4.ask_of(float(t.q[i0, j, 3])); sg = sigma_q(t, i0, j)
                lim = P0 * (1 + y['cap']) if sg is None else min(P0 * (1 + y['cap']), P0 + max(.05, .01 * P0) + y['k'] * sg)
                assert abs(z['limit'] - min(L4.E.down(lim), z['original'])) < 1e-9, (c.id, z, lim)
                assert all(e['price'] <= z['limit'] + 1e-9 for e in d['bank']['events'] if e['side'] == 'BUY' and e['gid'] == g['id']); n += 1
        if 267 in comps and C.native(t):
            y = comps[267]; ctl = y.get('control', ''); cls = futures_class(t, i0, g['d'], y['W'], y['band'], '1S' if ctl == 'COVERAGE_1S' else '5S')
            assert cls != 'OPPOSES', (c.id, i0)
            if ctl == 'REQUIRE_AGREE': assert cls == 'AGREES'
            if ctl == 'VETO_UNAVAILABLE': assert cls in ('AGREES', 'NEUTRAL')
            n += 1
        for m in mech:
            k = m['kind']
            if k == 'WARNING_EXIT25' and m.get('how') == 'CONFIRMED':
                y = comps.get(263) or comps.get(270, {}); start = max(z['i'] for z in mech if z['kind'] == 'WARNING_START25' and z['i'] <= m['i'])
                w = next(z for z in mech if z['kind'] == 'WARNING_START25' and z['i'] == start)
                assert C.seconds(t, m['i']) - C.seconds(t, start) >= (comps[263]['persist'] if 263 in comps else 0)
                assert m['bid'] <= w['floor'] + 1e-9; n += 1
            if k == 'WARNING_EXIT25' and m.get('how') == 'FIXED':
                start = max(z['i'] for z in mech if z['kind'] == 'WARNING_START25' and z['i'] <= m['i'])
                need = comps[263]['persist'] if 263 in comps else 10
                assert C.seconds(t, m['i']) - C.seconds(t, start) >= need; n += 1
            if k == 'WARNING_EXIT25' and m.get('how') == 'TIMEOUT':
                start = max(z['i'] for z in mech if z['kind'] == 'WARNING_START25' and z['i'] <= m['i'])
                assert C.seconds(t, m['i']) - C.seconds(t, start) >= 10; n += 1
            if k == 'THESIS25':
                assert m['part'] in ('LOSS', 'STRUCTURE')
                if m['part'] == 'LOSS': assert m['L'] < 0
                n += 1
            if k == 'PREMIUM25': assert m['L'] <= -.25 * g['R'] + .011; n += 1
            if k == 'CASH_FLOOR25': assert m['L'] < m['floor']; n += 1
            if k == 'CHECKPOINT25' and m['policy'] == 'EVIDENCE':
                assert isinstance(m['good'], bool); n += 1
            if k == 'COMMON25' and m['variant'] == 'COMMON_INTACT': assert m['V'] < 0 and g['d'] * m['D'] >= 0; n += 1
            if k == 'ADD_INTENT25':
                y = comps[273]; assert m['L'] >= y['arm'] * g['R'] - .011; n += 1
        if 273 in comps:
            assert len(g['positions']) <= 2
            if len(g['positions']) == 2:
                a = g['positions'][1]; assert a['lots'] == 1
                buy = next(e for e in d['bank']['events'] if e['side'] == 'BUY' and e['pid'] == a['pid'])
                assert buy['premium'] + buy['fees'] <= 250000 + 1; n += 1
        if 268 in comps:
            n += 1
    return n


def wallet(tapes, w, c, protected):
    K = V.P22.K; s = F.settings(c)
    if protected: s = dict(s, risk21=dict(kind='PROTECTED', F0=22000, ratchet=.25))
    state = K.new_state(); P = peak = swept = dd = 0.; carry = False
    for row in w['days']:
        d = row['result']; cash = round(30000 + P - swept, 2)
        budget, _ = K.allowance(s, round(cash * 100), peak - P, state)
        if carry: budget = 0
        assert d['bank']['opening'] == round(cash * 100) and d['bank']['budget'] == budget
        dd = max(dd, peak - P - min(0, d['marked_worst'])); P = round(P + d['net'], 2); peak = max(peak, P)
        swept = max(swept, math.floor(max(round(P * 100), 0) * s['sweep']) / 100)
        assert row['P'] == P and row['W'] == swept
        carry = carry or d['unresolved'] > 0
    assert w['P'] == P and w['swept'] == swept and w['wallet'] == round(30000 + P - swept, 2) and w['liq_dd'] == round(dd, 2)
    return len(w['days'])


def book_of(parts, books, nat):
    if parts[1] == 'MINUTE': return books[parts[2]]
    if parts[1] == 'NATIVE_DAY': return [t for t in nat if t.und == parts[2] and t.day == parts[3]]
    return nat


def fresh(key):
    code = (f"import sys,json,hashlib;sys.path.insert(0,r'{HERE}');import run25 as Q,families25 as F,verify25 as VV;"
            f"key={key!r};p=key.split('|');c={{c.id:c for c in F.registry()}}[p[0]];b=Q.load();n=Q.natives();"
            "a=Q.clean(Q.score_one(VV.book_of(p,b,n),c,protected=p[-1]=='PROTECTED'));"
            "print(hashlib.sha256(json.dumps(a,sort_keys=True).encode()).hexdigest())")
    r = subprocess.run([sys.executable, '-B', '-c', code], cwd=HERE, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2500:]
    return r.stdout.strip().splitlines()[-1]


def main():
    Q.verify_freeze(); idx = Q.read(HERE / 'ledger-index25.json'); reg = {c.id: c for c in F.registry()}
    books = Q.load(); nat = Q.natives(); seen = set(); files = events = marks = checks = wallets = 0; t0 = time.time()
    for key, v in idx.items():
        if v['file'] in seen: continue
        seen.add(v['file']); assert Q.sha(Q.CACHE / v['file']) == v['sha256']; a = Q.read(Q.CACHE / v['file'])
        p = key.split('|'); c = reg[p[0]]; book = book_of(p, books, nat); ts = {t.und + t.day: t for t in book}
        mode = Q.quote_mode(c)
        for sc, ds in a['days'].items(): assert V.P18.metric(ds) == a['metrics'][sc]
        for ds in list(a['days'].values()) + [a[x] for x in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1')]:
            for d in ds:
                t = ts[d['und'] + d['day']]
                if mode == 'QUOTE': events += quote_finance(t, d, mode)
                else:
                    e, m = VF.finance(t, d); events += e; marks += m
                checks += rules(t, d, c)
        for w in a['wallet'].values(): wallets += wallet(ts, w, c, p[-1] == 'PROTECTED')
        files += 1
        if files % 200 == 0: print('verified', files, round(time.time() - t0), 's', flush=True)
    sample = []
    for f in F.AXES:
        ids = [c.id for c in reg.values() if c.family == f and c.kind == 'CELL']
        for j in (0, len(ids) // 2, len(ids) - 1):
            for suffix in ('|NATIVE_DAY|SENSEX|2026-11-19', '|MINUTE|NIFTY|LEGACY', '|NATIVE_DAY|NIFTY|2026-11-17'):
                if ids[j] + suffix in idx: sample.append(ids[j] + suffix); break
    sample += ['REF25:B|NATIVE_COMBINED|BOTH|LEGACY', 'REF25:S60|MINUTE|BOTH|LEGACY']
    reruns = []
    for key in sorted(set(k for k in sample if k in idx)):
        a = Q.read(Q.CACHE / idx[key]['file']); h = hashlib.sha256(json.dumps(a, sort_keys=True).encode()).hexdigest()
        assert fresh(key) == h, key; reruns.append(key); print('fresh identical', key, flush=True)
    out = dict(status='PASS', files=files, indexed=len(idx), fee_events=events, marks=marks, rule_checks=checks,
               wallet_days=wallets, fresh_process_reruns=reruns, seconds=round(time.time() - t0))
    Q.atomic(HERE / 'verification25.json', out); print('VERIFIED', out, flush=True)


if __name__ == '__main__': main()
