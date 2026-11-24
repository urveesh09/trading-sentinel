"""Round-26 orchestration: parity, counts-only phase zero, freeze, one score (minute cohorts only)."""
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib, json, sys, time
import numpy as np
import round26 as V
import families26 as F
import hooks26 as H
HERE = V.HERE; CACHE = HERE / '_local/score26'; R24 = V.R24; Q25 = V.Q25
read, atomic, sha, source_sha, clean, git = V.read, V.atomic, V.sha, V.source_sha, V.clean, V.git
FILES = ['PLAN26.md', 'round26.py', 'families26.py', 'hooks26.py', 'run26.py', 'test26.py', 'verify26.py', 'stress26.py']
RECEIPTS = ['test26.json', 'parity26.json', 'phase0-26.json']
REG = None


def reg():
    global REG
    if REG is None: REG = {c.id: c for c in F.registry()}
    return REG


def load():
    H.install(); return R24.load()


def planmap(t, c):
    if c.id == 'REF26:EN266TL': return V.N25.planmap(t, F.en266tl())
    key = ('PLANMAP26', F.signature(c)); cache = t.__dict__.setdefault('cache26', {})
    if key not in cache: cache[key] = dict(V.P23.planmap(t, F.settings(c)))
    return cache[key]


def engine_run(t, c, setting, sig, cid, *a, **kw):
    import engine25 as E25
    with R24.native_scope(t): return E25.run(t, setting, sig, cid, *a, planmap=planmap(t, c), **kw)


def score_one(book, c, protected=False, memo=None):
    import engine22 as E22
    s = F.settings(c)
    if protected: s = dict(s, risk21=dict(kind='PROTECTED', F0=22000, ratchet=.25))
    real = E22.run; E22.run = lambda t, setting, sig, cid, *a, **kw: engine_run(t, c, setting, sig, cid, *a, **kw)
    try: return V.P22.score_one(book, c, memo=memo, setting=s, signature=json.dumps(s, sort_keys=True, default=str))
    finally: E22.run = real


def day(t, c, **kw):
    return V.P18.trim(engine_run(t, c, F.settings(c), F.signature(c), c.id, 'adverse', 30000, 10000, **kw))


def parity():
    books = load(); r = reg(); rows = []
    old23 = R24.V.OLD.Records(read(R24.V.OLD.HERE / 'ledger-index23.json'))
    for cid, k24 in [('REF26:S60', 'REF24:STREAM60'), ('REF26:P21', 'REF24:P21'), ('REF26:TL60', 'REF24:TREND_LEASE60')]:
        for u in ('NIFTY', 'SENSEX', 'BOTH'):
            for prot in (False, True):
                k = f'{k24}|MINUTE|{u}|' + ('PROTECTED' if prot else 'LEGACY')
                a = clean(score_one(books[u], r[cid], protected=prot)); b = Q25.archived(k); eq = a == b
                rows.append(dict(config=cid, archived=k, equal=eq)); print('parity', k, eq, flush=True); assert eq, k
    for cid, k23 in (('REF26:TL50', 'EN241:0002'), ('REF26:TL55', 'EN241:0004')):
        for u in ('NIFTY', 'SENSEX', 'BOTH'):
            a = clean(score_one(books[u], r[cid])); b = old23[k23 + '|' + u]; eq = a == b
            rows.append(dict(config=cid, archived='round23 ' + k23 + '|' + u, equal=eq)); print('parity', cid, u, eq, flush=True); assert eq, (cid, u)
    # Identity: EN278's 2500/LEGACY cell is EN274's EARLY/2% cell (same rule; stream cap and reserve 2500).
    a = Q25.money(clean(score_one(books['BOTH'], r[F.find(278, dict(cap0=2500, controller='LEGACY'))])))
    b = Q25.money(clean(score_one(books['BOTH'], r[F.find(274, dict(stream_exit='EARLY', cap=.02))])))
    rows.append(dict(config='EN278 2500/LEGACY', identity_of='EN274 EARLY/2%', cohort='BOTH', equal=a == b)); print('identity 278/274', a == b, flush=True); assert a == b
    # Cross-round check (reported, not asserted): EN275 b=.60 cap 2% vs round-25 EN266:0001@TL60.
    ix25 = read(Q25.HERE / 'ledger-index25.json')
    for u in ('NIFTY', 'SENSEX'):
        a = Q25.money(clean(score_one(books[u], r[F.find(275, dict(b=.60, cap=.02))])))
        b = Q25.money(read(Q25.CACHE / ix25[f'EN266:0001@TL60|MINUTE|{u}|LEGACY']['file']))
        rows.append(dict(config='EN275 b.60/2%', cross_round='EN266:0001@TL60', cohort=u, equal=a == b)); print('cross-round', u, a == b, flush=True)
    atomic(HERE / 'parity26.json', dict(status='PASS', records=len(rows), rows=rows))


def campaigns(z):
    out = []
    for g in z['groups']:
        sells = [e for e in z['bank']['events'] if e['side'] == 'SELL' and e.get('gid') == g['id']]
        out.append((g['positions'][0]['decision_i'], g['positions'][0]['j'], tuple(p['lots'] for p in g['positions']),
                    max([e['i'] for e in sells], default=None)))
    return out


_BASE = {}


def counts_of(cid):
    books = load(); r = reg(); c = r[cid]; out = {}; ref = F.comparator(c)
    for u in ('NIFTY', 'SENSEX'):
        tot = dict(plans=0, campaigns=0, buys=0, changed_vs_base=0, retries=0, refused=0); days = set(); paths = []
        for t in books[u]:
            tot['plans'] += len(planmap(t, c)); z = day(t, c)
            tot['campaigns'] += len(z['groups']); tot['buys'] += sum(e['side'] == 'BUY' for e in z['bank']['events'])
            tot['retries'] += sum(e['event'] == 'RETRY26' for e in z['trace'])
            tot['refused'] += sum(e['event'] == 'BUY_REJECT' for e in z['trace'])
            if ref:
                k = (ref, t.und, t.day)
                if k not in _BASE: _BASE[k] = campaigns(day(t, r[ref]))
                mine = campaigns(z); ch = max(len(set(mine) - set(_BASE[k])), len(set(_BASE[k]) - set(mine)))
                tot['changed_vs_base'] += ch
                if ch: days.add(t.day)
            paths.append([(e['side'], e.get('decision_i'), e.get('j'), e['lots']) for e in z['bank']['events']])
        out[cid + '|' + u] = dict(**tot, changed_days=len(days), path_hash=hashlib.sha256(json.dumps(paths).encode()).hexdigest(), status='COUNTS_ONLY')
    return out


def phase0(workers=5):
    version = {n: source_sha(HERE / n) for n in FILES if (HERE / n).exists()}; counts = {}
    with ProcessPoolExecutor(workers) as ex:
        for f in as_completed([ex.submit(counts_of, c.id) for c in F.registry()]): counts.update(f.result())
    alias = {}; seen = {}
    for k, v in sorted(counts.items()):
        h = (k.split('|')[1], v['path_hash'])
        if h in seen: alias[k] = seen[h]
        else: seen[h] = k
    text = json.dumps(counts); assert all(w not in text for w in ('"net"', '"price"', '"cash"', '"fees"'))
    assert version == {n: source_sha(HERE / n) for n in FILES if (HERE / n).exists()}
    atomic(HERE / 'phase0-26.json', dict(status='PASS', financial_results_inspected=False, source=version, counts=counts, aliases=alias))
    print('phase0 complete', len(counts), 'aliases', len(alias), flush=True)


def sources():
    return {**{n: HERE / n for n in FILES}, 'round25/freeze': V.PREV / 'freeze25.json', 'round25/engine25': V.PREV / 'engine25.py',
            'round25/hooks25': V.PREV / 'hooks25.py', 'round25/results': V.PREV / 'results25.json'}


def prepare():
    assert not (HERE / 'freeze26.json').exists() and not (HERE / 'score26-started.json').exists()
    Q25.verify_freeze()
    for n in RECEIPTS: assert read(HERE / n)['status'] == 'PASS', n
    f = dict(files={k: source_sha(p) for k, p in sources().items()}, receipts={n: source_sha(HERE / n) for n in RECEIPTS},
             registry=[F.bind(c) for c in F.registry()], effective={c.id: F.settings(c) for c in F.registry()},
             prior_head=git('rev-parse', 'HEAD'), python=sys.version, numpy=np.__version__,
             exposure='Designed from round-25 results on the same exposed 197/63 minute sessions: development evidence only.')
    atomic(HERE / 'freeze26.json', clean(f)); print('FROZEN', len(f['registry']), flush=True)


def verify_freeze():
    f = read(HERE / 'freeze26.json')
    for k, p in sources().items(): assert source_sha(p) == f['files'][k], k
    for n, h in f['receipts'].items(): assert source_sha(HERE / n) == h, n
    assert clean([F.bind(c) for c in F.registry()]) == f['registry']


def worker(cid):
    books = load(); c = reg()[cid]; index = {}
    for u in ('NIFTY', 'SENSEX', 'BOTH'):
        for prot in ((False,) if F.controller_declared(c) else (False, True)):
            k = f'{cid}|MINUTE|{u}|' + ('PROTECTED' if prot else 'LEGACY')
            name = hashlib.sha256(k.encode()).hexdigest()[:24] + '.json.gz'
            atomic(CACHE / name, clean(score_one(books[u], c, protected=prot))); index[k] = dict(file=name, sha256=sha(CACHE / name))
    return index


def score(workers=5):
    verify_freeze()
    assert not git('status', '--porcelain', '--', *[str(HERE / n) for n in FILES + RECEIPTS], str(HERE / 'freeze26.json'))
    assert not (HERE / 'score26-started.json').exists(), 'one score only'
    atomic(HERE / 'score26-started.json', dict(head=git('rev-parse', 'HEAD'), utc=time.time()))
    CACHE.mkdir(parents=True, exist_ok=True); index = {}
    with ProcessPoolExecutor(workers) as ex:
        for k, f in enumerate(as_completed([ex.submit(worker, c.id) for c in F.registry()]), 1):
            index.update(f.result()); print('scored', k, flush=True)
    atomic(HERE / 'ledger-index26.json', index); verify_freeze(); print('COMPLETE', len(index), flush=True)


if __name__ == '__main__':
    {'parity': parity, 'phase0': phase0, 'prepare': prepare, 'score': score}[sys.argv[1]]()
