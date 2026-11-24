"""Independent reconstruction of every round-26 ledger: finance / fees / inventory / marks (verify24.finance),
wallet progression (round-21 controller), and separately coded round-26 rule rechecks; fresh-process reruns."""
import hashlib, json, math, subprocess, sys, time
import numpy as np
import round26 as V
import run26 as Q
import families26 as F
sys.path.insert(0, str(V.PREV.parent / '2026-11-24-expiry-en246'))
import verify24 as VF
HERE = V.HERE; L4 = V.L4; G = V.G


def rules(t, d, c):
    s = F.settings(c); n = 0
    assert sum(e['event'] == 'BUY_INTENT' for e in d['trace']) <= 6 and len(d['groups']) <= 2
    x = s.get('limit26')
    for g in d['groups']:
        p = g['positions'][0]; i = p['decision_i']; j = p['j']
        buys = [e for e in d['bank']['events'] if e['side'] == 'BUY' and e['gid'] == g['id'] and e['pid'] == p['pid']]
        applies = x and (x['scope'] == 'ALL' or g.get('stream22') == 'N')
        if applies:
            cap = L4.E.down(L4.ask_of(float(t.q[i, j, 3])) * (1 + x['cap']))
            for e in buys:
                k = e['decision_i']; capk = L4.E.down(L4.ask_of(float(t.q[k, j, 3])) * (1 + x['cap']))
                assert e['price'] <= max(cap, capk) + 1e-9, (c.id, t.day, e)
            n += 1
        if s.get('stream_cap24') and g.get('stream22') == 'N':
            for e in buys: assert e['premium'] + e['fees'] <= 250000 + 1 + e['lots'] * 2000; n += 1
        if s.get('chase20') is not None:
            for e in d['bank']['events']:
                if e['side'] == 'BUY' and e['gid'] == g['id'] and e['pid'] != p['pid']:
                    k = e['decision_i']; jj = e['j']
                    assert e['price'] <= L4.E.down(L4.ask_of(float(t.q[k, jj, 3])) * (1 + s['chase20'])) + 1e-9, (c.id, t.day, e); n += 1
    y = s.get('retry26')
    if y:
        first = {}
        for e in d['trace']:
            if e['event'] == 'BUY_INTENT': first.setdefault(e['gid'], e['i'])
            if e['event'] == 'RETRY26':
                i = e['i']; gs = [g for g in d['groups'] if g['id'] == e['gid']]
                assert float(t.minute[i]) - float(t.minute[first[e['gid']]]) <= y['W']
                assert G.router_states(t, y['b'], y['w']).get(i) == 'TREND'
                if gs:
                    dd = gs[0]['d']
                    assert dd * (t.close[i] - t.close[i - 10]) > 0 and dd * (t.f[i, 3] - t.f[i - 10, 3]) > 0
                n += 1
    return n


def wallet(w, c, protected):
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
    assert w['P'] == P and w['swept'] == swept and w['liq_dd'] == round(dd, 2)
    return len(w['days'])


def fresh(key):
    code = (f"import sys,json,hashlib;sys.path.insert(0,r'{HERE}');import run26 as Q;"
            f"key={key!r};p=key.split('|');b=Q.load();c=Q.reg()[p[0]];"
            "a=Q.clean(Q.score_one(b[p[2]],c,protected=p[-1]=='PROTECTED'));"
            "print(hashlib.sha256(json.dumps(a,sort_keys=True).encode()).hexdigest())")
    r = subprocess.run([sys.executable, '-B', '-c', code], cwd=HERE, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2500:]
    return r.stdout.strip().splitlines()[-1]


def main():
    Q.verify_freeze(); idx = Q.read(HERE / 'ledger-index26.json'); books = Q.load(); r = Q.reg()
    files = events = marks = checks = days = 0; seen = set(); t0 = time.time()
    for key, v in idx.items():
        if v['file'] in seen: continue
        seen.add(v['file']); assert Q.sha(Q.CACHE / v['file']) == v['sha256']; a = Q.read(Q.CACHE / v['file'])
        p = key.split('|'); c = r[p[0]]; ts = {t.und + t.day: t for t in books[p[2]]}
        for sc, ds in a['days'].items(): assert V.P18.metric(ds) == a['metrics'][sc]
        for ds in list(a['days'].values()) + [a[x] for x in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1')]:
            for d in ds:
                t = ts[d['und'] + d['day']]; e, m = VF.finance(t, d); events += e; marks += m; checks += rules(t, d, c)
        for w in a['wallet'].values(): days += wallet(w, c, p[-1] == 'PROTECTED')
        files += 1
    sample = [F.find(n, F.CENTRAL[n]) + '|MINUTE|NIFTY|LEGACY' for n in F.AXES] + ['REF26:S60|MINUTE|BOTH|LEGACY']
    reruns = []
    for key in sample:
        h = hashlib.sha256(json.dumps(Q.read(Q.CACHE / idx[key]['file']), sort_keys=True).encode()).hexdigest()
        assert fresh(key) == h, key; reruns.append(key); print('fresh identical', key, flush=True)
    out = dict(status='PASS', files=files, indexed=len(idx), fee_events=events, marks=marks, rule_checks=checks, wallet_days=days,
               fresh_process_reruns=reruns, seconds=round(time.time() - t0))
    Q.atomic(HERE / 'verification26.json', out); print('VERIFIED', out, flush=True)


if __name__ == '__main__': main()
