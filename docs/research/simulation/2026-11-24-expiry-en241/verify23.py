"""Independent reconstruction of every unique round-23 ledger and round-23 rule rechecks with separately written
signal code: the CUSUM episodes (verify22.cusum_events), a second implementation of the persistent TREND state
machine, the low-efficiency fade condition and side, the stream tags. Finance, marks and wallets use the
round-20/21 reconstructions unchanged; round-22 exit / stream rechecks use verify22b.
"""
from concurrent.futures import ProcessPoolExecutor
import hashlib, json, subprocess, sys, time
import numpy as np
import round23 as V
import run23 as Q
import verify21 as VF
import verify22b  # noqa: F401  (installs the corrected hold recheck)
import verify22 as V22


def states(t, b, w):
    X = np.asarray(t.close, float); Fu = np.asarray(t.f[:, 3], float); imp = V22.cusum_events(t, 3, .25)
    state, last, prev, out = 'UNCERTAIN', -1e9, None, {}
    for i in range(t.n):
        m = t.minute[i]
        if m < 780: continue
        if m >= 900: break
        e = V22.efficiency(X, i, 10)
        if e is None or i < 10 or not np.isfinite([X[i], X[i - 10], Fu[i], Fu[i - 10]]).all(): prev = None; out[i] = None; continue
        same = np.sign(X[i] - X[i - 10]) == np.sign(Fu[i] - Fu[i - 10]) != 0
        raw = 'TREND' if e > b + w and same else 'ROTATION' if e < b - w and i not in imp else 'UNCERTAIN'
        if raw != state and raw == prev and m - last >= 3: state, last = raw, m
        prev = raw; out[i] = state
    return out


def rules23(t, d, s):
    e = s.get('entry22') or {}; k = e.get('kind'); n = 0
    if k not in ('TREND', 'FADE', 'STREAMS23', 'UNGATED'): return 0
    cu = V22.cusum_events(t, 3, .25)
    for g in d['groups']:
        if k == 'STREAMS23' and g.get('stream22') != 'N': continue
        i = g['positions'][0]['decision_i']; dd = g['d']; assert i in cu, (t.day, i)
        if k in ('TREND', 'STREAMS23'):
            assert states(t, e['b'], .10).get(i) == 'TREND', (t.day, i)
            want = {'OPPOSITE': -cu[i]}.get(e.get('side'), cu[i])
            if e.get('side') != 'RANDOM': assert dd == want, (t.day, i)
            if t.und == 'NIFTY': assert g['positions'][0]['meta14'].get('sleeve15') == ('LATE' if e['exit'] == 'LEASE' else 'EARLY'), (t.day, i)
        if k == 'FADE':
            assert V22.efficiency(t.close, i, 10) <= e['cmax'] + 1e-12
            if e.get('side') == 'FADE': assert dd == -cu[i]
            if e.get('side') == 'CONTINUATION': assert dd == cu[i]
        n += 1
    return n


def check_file(job):
    key, fn = job
    import families23 as F, models22 as MD
    books, _, _, _ = Q.load(); reg = {c.id: c for c in F.registry()}; cid, u = key.split('|'); c = reg[cid]; s = F.settings(c)
    a = Q.read(Q.CACHE / fn); ts = {t.und + t.day: t for t in books[u]}; e = m = r = n22 = n23 = w = 0
    arms = [ds for ds in a['days'].values()] + [a[x] for x in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1')]
    for sc, ds in a['days'].items(): assert V.P18.metric(ds) == a['metrics'][sc]
    for ds in arms:
        for d in ds:
            t = ts[d['und'] + d['day']]; x, y = VF.day(t, d, s); e += x; m += y; r += VF.rules(t, d, s); n22 += V22.rules22(t, d, s, {}); n23 += rules23(t, d, s)
    for wl in a['wallet'].values():
        x, y, z = VF.wallet(ts, wl, s); e += x; m += y; r += z; w += 1
        for row in wl['days']:
            t = ts[row['und'] + row['day']]; n22 += V22.rules22(t, row['result'], s, {}); n23 += rules23(t, row['result'], s)
    return dict(key=key, events=e, marks=m, rules21=r, rules22=n22, rules23=n23, wallets=w)


def fresh(key):
    code = (f"import sys; sys.path.insert(0, r'{Q.HERE}'); import run23 as Q, families23 as F, hashlib, json;"
            f"b=Q.load()[0]; c={{x.id:x for x in F.registry()}}['{key.split('|')[0]}'];"
            f"a=Q.clean(Q.score_one(b['{key.split('|')[1]}'], c)); print(hashlib.sha256(json.dumps(a,sort_keys=True).encode()).hexdigest())")
    out = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True, cwd=str(Q.HERE)); assert out.returncode == 0, out.stderr[-2000:]
    return out.stdout.strip().splitlines()[-1]


def main(workers=4):
    import families23 as F, evaluate23 as EV
    Q.verify_freeze(); index = Q.read(Q.HERE / 'ledger-index23.json'); reg = F.registry(); unique = {}
    for k, v in index.items(): unique.setdefault(v['file'], k)
    jobs = sorted((k, f) for f, k in unique.items()); rows = []; t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        for z in ex.map(check_file, jobs, chunksize=2): rows.append(z)
    records = Q.Records(index); checks, noms = EV.evaluate(records, reg); res = Q.read(Q.HERE / 'results23.json')
    assert Q.clean(checks) == res['checks'] and noms == res['nominated']
    sample = sorted({ids[j] + '|NIFTY' for f in F.AXES for ids in [[c.id for c in reg if c.kind == 'CELL' and c.family == f]] for j in (0, len(ids) // 2, len(ids) - 1)})
    sample += ['REF23:P21|BOTH', F.find(245, dict(size='3750_PROTECTED', stream='LEASE')) + '|BOTH']; reruns = []
    for key in sample:
        h = fresh(key); same = h == hashlib.sha256(json.dumps(Q.read(Q.CACHE / index[key]['file']), sort_keys=True).encode()).hexdigest()
        reruns.append(dict(key=key, identical=same)); assert same, key; print(json.dumps(dict(event='fresh', key=key, identical=same)), flush=True)
    out = dict(status='PASS', files=len(rows), indexed=len(index), fee_events=sum(r['events'] for r in rows), marks=sum(r['marks'] for r in rows),
               rules21=sum(r['rules21'] for r in rows), rules22=sum(r['rules22'] for r in rows), rules23=sum(r['rules23'] for r in rows),
               wallets=sum(r['wallets'] for r in rows), fresh_reruns=reruns, screens_rederived=True, seconds=round(time.time() - t0))
    Q.atomic(Q.HERE / 'verification23.json', out); print(json.dumps(dict(event='VERIFIED', **{k: v for k, v in out.items() if k != 'fresh_reruns'})), flush=True)


if __name__ == '__main__':
    main()
