"""Round 23 (EN241-EN245): parity, counts-only phase zero, freeze and one immutable score.

    python -B run23.py parity    # REF23 references and the EN239:0008 replicate == archived round-22 records exactly
    python -B run23.py phase0    # activation counts (no money field)
    python -B run23.py prepare   # requires test/parity/phase-zero receipts, writes freeze23.json
    python -B run23.py score     # requires the committed freeze; scores every configuration once

Scoring contract = round 22 unchanged (run22.score_one with an explicit plan map).
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib, json, platform, sys, time
import numpy as np
import round23 as V

P22 = V.P22; P18 = V.P18; R = P18.R; D = P18.D; K = P22.K
HERE = V.HERE; CACHE = HERE / '_local/score23'
read, atomic, sha, source_sha, clean, git = V.read, V.atomic, V.sha, V.source_sha, V.clean, V.git
FILES = ('PLAN23.md', 'IMPL23.md', 'round23.py', 'plans23.py', 'families23.py', 'run23.py', 'evaluate23.py', 'verify23.py', 'test23.py')
RECEIPTS = ('test23.json', 'parity23.json', 'phase0-23.json', 'late23.json')
COHORTS = ('NIFTY', 'SENSEX', 'BOTH'); PRIMARY = ('NIFTY', 'SENSEX')
BOOKS = None


def emit(event, **kw): print(json.dumps(dict(event=event, **kw), default=str), flush=True)


def sources():
    return {**{'round22/' + k: p for k, p in P22.sources().items()}, 'round22/freeze': P22.HERE / 'freeze22.json',
            **{n: HERE / n for n in FILES}}


def load():
    global BOOKS
    import plans23
    if BOOKS is None:
        books, bindings, templates = P22.load()
        late = plans23.bind_late(books); BOOKS = (books, bindings, templates, late)
    return BOOKS


def score_one(book, c, memo=None):
    """run22.score_one with the round-23 plan map passed explicitly to engine22.run."""
    import families23 as F, plans23, engine22 as E
    setting = F.settings(c); signature = F.signature(c); real = E.run
    def run(t, s, sig, cid, *a, **kw):
        return real(t, s, sig, cid, *a, planmap=plans23.planmap(t, s), **kw)
    E.run = run
    try:
        return P22.score_one(book, c, memo, setting, signature)
    finally:
        E.run = real


def parity():
    import families23 as F
    books, _, _, late = load(); old = P22.Records(read(P22.HERE / 'ledger-index22.json')); reg = {c.id: c for c in F.registry()}; rows = []
    for new, cid in {'REF23:P21': 'REF22:P21', 'REF23:NO_ADD': 'REF22:NO_ADD', 'REF23:PARENT_FIXED': 'REF22:PARENT_FIXED',
                     'REF23:NATIVE': 'REF22:NATIVE', 'CTRL23:EN239_0008': 'EN239:0008'}.items():
        memo = {}
        for u in COHORTS:
            ok = clean(score_one(books[u], reg[new], memo)) == old[cid + '|' + u]
            rows.append(dict(config=new, archived=cid, cohort=u, equal=ok)); emit('parity', config=new, cohort=u, equal=ok)
    out = dict(status='PASS' if all(r['equal'] for r in rows) else 'FAIL', rows=rows, records=len(rows),
               note='Exact equality of complete archived round-22 records (all scenarios, both wallets, all delay arms).')
    atomic(HERE / 'parity23.json', out); atomic(HERE / 'late23.json', late); emit('PARITY', status=out['status']); assert out['status'] == 'PASS'


def phase0():
    import families23 as F, plans23, engine22 as E
    books, _, _, _ = load(); reg = F.registry(); out = {}; paths = {}
    def path(d):
        gid = {g['id']: g for g in d['groups']}
        return tuple(sorted((e['decision_i'], gid[e['gid']]['d'], e['j'], e['lots']) for e in d['bank']['events'] if e['side'] == 'BUY'))
    for c in reg:
        s = F.settings(c); sig = F.signature(c)
        for u in PRIMARY:
            z = Counter(); days = set(); p = []
            for t in books[u]:
                pm = plans23.planmap(t, s); z['episodes'] += len(pm)
                d = E.run(t, s, sig, c.id, 'adverse', planmap=pm)
                z['funded_campaigns'] += len({g['cid'] for g in d['groups']}); z['buys'] += sum(e['side'] == 'BUY' for e in d['bank']['events'])
                for g in d['groups']:
                    if g.get('stream22'): z['stream_' + g['stream22']] += 1
                for x in d.get('diag22', []): z[x['kind'] + ':' + x.get('reason', '')] += 1
                if d['groups']: days.add(t.day)
                p.append(path(d))
            out[c.id + '|' + u] = dict(z, sessions=len(days), years=sorted({x[:4] for x in days})); paths[c.id + '|' + u] = p
        emit('counts', config=c.id, nifty=out[c.id + '|NIFTY']['funded_campaigns'], sensex=out[c.id + '|SENSEX']['funded_campaigns'])
    labels = {}
    for c in reg:
        if c.kind != 'CELL': continue
        for u in PRIMARY:
            k = c.id + '|' + u; diff = [t.day for t, a, b in zip(books[u], paths[k], paths[c.comparator + '|' + u]) if a != b]
            out[k]['changed_vs_comparator'] = dict(sessions=len(diff), years=sorted({d[:4] for d in diff})); z = out[k]
            kind = F.SUPPORT[c.family]
            ok = (z['funded_campaigns'] >= 30 and z['sessions'] >= 20 and len(z['years']) >= 2) if kind == 'ENTRY' else (len(diff) >= 20 and len({d[:4] for d in diff}) >= 2)
            labels[k] = 'PATH_ALIAS' if not diff else 'NOT_IDENTIFIED' if not z['funded_campaigns'] else 'ACTIVE' if ok else 'BELOW_SUPPORT_FLOOR'
    rec = dict(status='PASS', financial_results_inspected=False, counts=out, labels=labels, tally=dict(Counter(labels.values())))
    text = json.dumps(rec).lower()
    for k in ('"net"', '"cash"', '"premium"', '"fees"', '"price"', '"wallet"'): assert k not in text, k
    atomic(HERE / 'phase0-23.json', rec); emit('PHASE0', tally=rec['tally'])


class Records(P22.Records):
    def __getitem__(self, k):
        p = CACHE / self.index[k]['file']; assert sha(p) == self.index[k]['sha256']; return read(p)


def prepare():
    import families23 as F
    assert not (HERE / 'score23-started.json').exists()
    for n in RECEIPTS: assert (HERE / n).exists(), n
    for n in ('test23.json', 'parity23.json', 'phase0-23.json'): assert read(HERE / n)['status'] == 'PASS', n
    P22.verify_freeze(); books, bindings, templates, late = load(); reg = F.registry()
    assert clean(late) == read(HERE / 'late23.json')
    f = dict(files={k: source_sha(p) for k, p in sources().items()}, registry=[F.bind(c) for c in reg], effective={c.id: F.settings(c) for c in reg},
             data=bindings, python=platform.python_version(), numpy=np.__version__, prior_head=git('rev-parse', 'HEAD'),
             receipts={n: source_sha(HERE / n) for n in RECEIPTS}, prior_freeze_sha=sha(P22.HERE / 'freeze22.json'),
             counts=dict(cells=sum(c.kind == 'CELL' for c in reg), configs=len(reg), signatures=len({F.signature(c) for c in reg})),
             exposure='Designed from the round-22 results on the same history: development evidence only.', financial_results_inspected_round23=False)
    assert not (HERE / 'freeze23.json').exists(); atomic(HERE / 'freeze23.json', clean(f)); emit('FROZEN', **f['counts'])


def verify_freeze():
    import families23 as F
    f = read(HERE / 'freeze23.json'); P22.verify_freeze()
    for k, p in sources().items(): assert source_sha(p) == f['files'][k], k
    for k, v in f['receipts'].items(): assert source_sha(HERE / k) == v, k
    assert f['registry'] == clean([F.bind(c) for c in F.registry()]) and f['effective'] == clean({c.id: F.settings(c) for c in F.registry()})


def worker(job):
    import families23 as F
    books, _, _, _ = load(); reg = {c.id: c for c in F.registry()}; out = []
    for cid, cohorts in job:
        memo = {}; c = reg[cid]
        for u in cohorts:
            key = cid + '|' + u; a = score_one(books[u], c, memo); name = hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz'
            atomic(CACHE / name, a); out.append(dict(key=key, file=name, sha256=sha(CACHE / name)))
    return out


def score(workers=4):
    import families23 as F
    verify_freeze(); assert not git('status', '--porcelain', '--', *[str(HERE / n) for n in FILES + RECEIPTS], str(HERE / 'freeze23.json')), 'Commit frozen source before score'
    CACHE.mkdir(parents=True, exist_ok=True); start = HERE / 'score23-started.json'
    if not start.exists(): atomic(start, dict(head=git('rev-parse', 'HEAD'), utc=time.time()))
    books, bindings, _, _ = load(); reg = F.registry(); t0 = time.time()
    state = dict(index={}, aliases={}, trials=[]); plan = {}
    for c in reg:
        for u in COHORTS:
            sig = u + '|' + F.signature(c)
            if sig in state['aliases']: continue
            state['aliases'][sig] = c.id + '|' + u; plan.setdefault(c.id, []).append(u)
    jobs = [[] for _ in range(workers)]
    for n, (cid, us) in enumerate(sorted(plan.items())): jobs[n % workers].append((cid, us))
    with ProcessPoolExecutor(workers) as ex:
        for rows in ex.map(worker, [j for j in jobs if j]):
            for r in rows: state['index'][r['key']] = dict(file=r['file'], sha256=r['sha256']); state['trials'].append(dict(key=r['key'], status='SCORED'))
            emit('progress', ledgers=len(state['index']), seconds=round(time.time() - t0))
    for c in reg:
        for u in COHORTS:
            key = c.id + '|' + u
            if key not in state['index']:
                alias = state['aliases'][u + '|' + F.signature(c)]; state['index'][key] = state['index'][alias]; state['trials'].append(dict(key=key, status='ALIAS', alias=alias))
    atomic(CACHE / 'state.json', state)
    records = Records(state['index']); checks, noms = __import__('evaluate23').evaluate(records, reg)
    atomic(HERE / 'ledger-index23.json', state['index'])
    atomic(HERE / 'results23.json', dict(checks=checks, nominated=noms, trials=state['trials'], head=git('rev-parse', 'HEAD')))
    emit('COMPLETE', ledgers=len(records), nominated=noms, seconds=round(time.time() - t0))


if __name__ == '__main__':
    {'parity': parity, 'phase0': phase0, 'prepare': prepare, 'score': score}[sys.argv[1]]()
