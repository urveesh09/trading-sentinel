"""Round 22 (EN226-EN240): parity, calibration, preparation receipts, source freeze, one immutable score.

    python -B run22.py parity      # engine22 with round-22 keys OFF == archived round-21 ledgers; generator == data18 cache
    python -B run22.py calibrate   # money-free training-session calibration (calibration22.json)
    python -B run22.py prepare     # requires test/parity/calibration/phase-zero receipts, then writes freeze22.json
    python -B run22.py score       # requires the committed freeze; trains the learned components, scores once

Scoring contract = round 21 (independent ordinary/adverse/catastrophe sessions, ordinary and adverse continuous
wallets with the unchanged controller and 50% sweep, joint entry+1, sell+1, initial-only and add-only delay
arms) on NIFTY, SENSEX and BOTH (one chronological account). For books without additions the initial-only
arm is identical to the joint arm and the add-only arm to zero delay (shared by construction).
"""
from concurrent.futures import ProcessPoolExecutor
import gzip, hashlib, json, platform, sys, time
import numpy as np
import round22 as V

P21 = V.P21; P18 = V.P18; R = P18.R; D = P18.D; K = P21.K
HERE = V.HERE; CACHE = HERE / '_local/score22'
read, atomic, sha, source_sha, clean, git = V.read, V.atomic, V.sha, V.source_sha, V.clean, V.git
FILES = ('PLAN22.md', 'IMPL22.md', 'round22.py', 'families22.py', 'signals22.py', 'plans22.py', 'models22.py', 'engine22.py',
         'run22.py', 'phase22.py', 'evaluate22.py', 'verify22.py', 'test22.py')
RECEIPTS = ('test22.json', 'parity22.json', 'calibration22.json', 'phase0-22.json', 'PHASE0-22.md', 'templates22.json')
COHORTS = ('NIFTY', 'SENSEX', 'BOTH')
PRIMARY = ('NIFTY', 'SENSEX')
BOOKS = None


def emit(event, **kw): print(json.dumps(dict(event=event, **kw), default=str), flush=True)


def sources():
    return {**{'round21/' + k: p for k, p in P21.sources().items()}, 'round21/freeze': P21.HERE / 'freeze21.json',
            **{n: HERE / n for n in FILES}}


def load(calibrated=True):
    global BOOKS
    import signals22 as G, models22
    if BOOKS is None:
        books, bindings = P21.load()
        for u in PRIMARY:
            assert [t.day for t in books[u]] == sorted(t.day for t in books[u])
            for k, t in enumerate(books[u]): t.sess22 = k
        templates = G.bind_templates(books)
        models22.BOOKS.update(NIFTY=books['NIFTY'], SENSEX=books['SENSEX'])
        BOOKS = (books, bindings, templates)
    if calibrated and not G.CAL and (HERE / 'calibration22.json').exists():
        G.CAL.update(read(HERE / 'calibration22.json')['calibration'])
    return BOOKS


def budget0(s): return R.rupees(K.allowance(s, 3000000, 0, K.new_state())[0])


def score_one(book, c, memo=None, setting=None, signature=None):
    """run21.score_one (contract 21) for any registry: settings/signature default to families22."""
    import families22 as F, engine22 as E
    setting = F.settings(c) if setting is None else setting; signature = F.signature(c) if signature is None else signature
    memo = {} if memo is None else memo; adds = bool(setting.get('add'))
    def day(t, sc, budget, cash=30000, **kw):
        if not adds:
            # Without additions the add delay cannot act: share the joint / zero-delay computations.
            kw.pop('add_delay', None)
            if kw.get('entry_delay') == 0: kw.pop('entry_delay')
        key = (t.und, t.day, sc, R.paise(budget), tuple(sorted(kw.items())))
        if key not in memo: memo[key] = P18.trim(E.run(t, setting, signature, c.id, sc, 30000, budget, **kw))
        return P18.translate(memo[key], cash)
    budget = budget0(setting)
    days = {sc: [day(t, sc, budget) for t in book] for sc in ('ordinary', 'adverse', 'catastrophe')}; wallet = {}
    for sc in ('ordinary', 'adverse'):
        P = peak = W = DD = 0.; rows = []; carry_block = False; state = K.new_state()
        for t in book:
            cash = round(30000 + P - W, 2); D0, scale = K.allowance(setting, R.paise(cash), peak - P, state)
            if carry_block: D0 = 0
            z = day(t, sc, R.rupees(D0), cash)
            DD = max(DD, peak - P - min(0, z['marked_worst'])); P = round(P + z['net'], 2); peak = max(peak, P); W = R.rupees(R.sweep(R.paise(P), R.paise(W), setting['sweep']))
            row = dict(day=t.day, und=t.und, P=P, W=W, scale=scale, budget=R.rupees(D0), carry_block=carry_block, result=z)
            if setting.get('risk21'): row['floor21'] = R.rupees(state['floor'])
            rows.append(row); carry_block = carry_block or z['unresolved'] > 0
        wallet[sc] = dict(P=P, swept=W, wallet=round(30000 + P - W, 2), liq_dd=round(DD, 2), halted=sum(x['budget'] == 0 for x in rows),
                          first_halt=next((x['day'] for x in rows if x['budget'] == 0), None), days=rows)
    return dict(days=days, metrics={sc: P18.metric(ds) for sc, ds in days.items()}, wallet=wallet,
                entry_plus1=[day(t, 'adverse', budget, entry_delay=1) for t in book], sell_plus1=[day(t, 'adverse', budget, sell_delay=1) for t in book],
                initial_plus1=[day(t, 'adverse', budget, entry_delay=1, add_delay=0) for t in book],
                add_plus1=[day(t, 'adverse', budget, entry_delay=0, add_delay=1) for t in book])


def project(rec):
    """Strip bookkeeping that differs only by version (diag20/21/22, group settings copies, add_cutoff20)."""
    z = json.loads(json.dumps(rec))
    def day(d):
        for k in ('diag20', 'diag21', 'diag22'): d.pop(k, None)
        for g in d['groups']:
            g.pop('settings', None)
            for p in g['positions']: p.pop('add_cutoff20', None)
    for arm in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1'):
        for d in z.get(arm, []): day(d)
    for ds in z.get('days', {}).values():
        for d in ds: day(d)
    for w in z.get('wallet', {}).values():
        for r in w['days']: day(r['result'])
    return z


def _days(z):
    out = []
    for arm in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1'): out += z.get(arm, [])
    for k in sorted(z.get('days', {})): out += z['days'][k]
    for k in sorted(z.get('wallet', {})): out += [r['result'] for r in z['wallet'][k]['days']]
    return out


def marks_of(z): return [d['marks'] for d in _days(z)]


def strip_marks(z):
    z = json.loads(json.dumps(z))
    for d in _days(z): d.pop('marks')
    return z


OLD21 = ['REF21:P21', 'REF21:NO_ADD', 'REF21:NATIVE', 'REF21:LEAD18', 'EN212:0001', 'EN213:0003', 'EN215:0002', 'EN216:0001',
         'EN217:0007', 'EN218:0002', 'EN220:0003', 'EN221:0001', 'EN223:0003', 'EN224:0001']
NEW_OFF = {'REF22:P21': 'REF21:P21', 'REF22:NO_ADD': 'REF21:NO_ADD', 'REF22:NATIVE': 'REF21:NATIVE', 'EN226:0003': 'REF21:NO_ADD'}


def parity():
    import families22 as F, families21 as F21, signals22 as G
    books, _, templates = load(calibrated=False)
    old = P21.Records(read(P21.HERE / 'ledger-index21.json')); reg21 = {c.id: c for c in F21.registry()}; reg = {c.id: c for c in F.registry()}
    rows = []
    for cid in OLD21:
        c = reg21[cid]; memo = {}
        for u in COHORTS:
            ok = clean(score_one(books[u], c, memo, F21.settings(c), F21.signature(c))) == old[cid + '|' + u]
            rows.append(dict(config=cid, cohort=u, kind='ROUND21_CONFIG', equal=ok)); emit('parity', config=cid, cohort=u, equal=ok)
    for new, cid in NEW_OFF.items():
        memo = {}
        for u in COHORTS:
            a = project(clean(score_one(books[u], reg[new], memo))); b = project(old[cid + '|' + u])
            if new.startswith('REF'): ok = a == b
            else:
                # The raw-signal plan map contains bars where the old picker found no contract; on such bars after a
                # closed campaign the engine records extra cash-constant mark rows. Everything else must be identical
                # and every archived mark row must still be present.
                ma, mb = marks_of(a), marks_of(b)
                key = lambda r: json.dumps(r, sort_keys=True)
                ok = strip_marks(a) == strip_marks(b) and len(ma) == len(mb) and all(set(map(key, y)) <= set(map(key, x)) for x, y in zip(ma, mb))
            rows.append(dict(config=new, archived=cid, cohort=u, kind='NEW_KEYS_OFF' if new.startswith('REF') else 'GENERATOR_ORIGINAL_2500', equal=ok))
            emit('parity', config=new, archived=cid, cohort=u, equal=ok)
    # Round-18 EN187:0012 benchmark (round-18 records have no initial/add-only arms).
    old18 = P18.Records(read(P18.HERE / 'ledger-index18.json'))
    for u in ('NIFTY', 'SENSEX'):
        a = project(clean(score_one(books[u], reg['REF22:EN187']))); b = project(old18['EN187:0012|' + u])
        ok = all(a[k] == b[k] for k in b if k in a) and set(b) <= set(a)
        rows.append(dict(config='REF22:EN187', archived='EN187:0012 (round 18)', cohort=u, kind='BENCHMARK', equal=ok)); emit('parity', config='REF22:EN187', cohort=u, equal=ok)
    # Money-free generator parity: raw parent directions before the pick contain every cached plan, and the
    # original picker at 2,500 reproduces data18's contract, limit and meta on every cached plan.
    gen = dict(plans=0, raw=0, equal=True)
    for u in PRIMARY:
        for t in books[u]:
            raw = G.parent_raw(t); cache = D.plans(t, 'LEASE'); gen['plans'] += len(cache); gen['raw'] += len(raw)
            for i, p in cache.items():
                z = raw.get(i); q = None if z is None else G.pick_original(t, i, z, 2500, 30000)
                same = z is not None and q is not None and z['d'] == p['d'] and z['r'] == p['r'] and z['tag'] == p['tag'] and q['j'] == p['j'] and q['limit'] == p['limit'] and q['meta'] == p['meta']
                gen['equal'] = gen['equal'] and same
    rows.append(dict(config='signals22.parent_raw+pick_original', kind='GENERATOR', equal=gen['equal'], counts=gen)); emit('parity', generator=gen)
    out = dict(status='PASS' if all(r['equal'] for r in rows) else 'FAIL', rows=rows, records=len(rows), templates=templates,
               note='Exact equality of complete archived records (all scenarios, both wallets, all delay arms). NEW_KEYS_OFF/GENERATOR/BENCHMARK strip only diag20/21/22, group settings copies and add_cutoff20.')
    atomic(HERE / 'parity22.json', out); atomic(HERE / 'templates22.json', templates)
    emit('PARITY', status=out['status'], records=len(rows)); assert out['status'] == 'PASS'


def calibrate():
    """Money-free calibration on the first 60 sessions of each index (prices and timestamps only)."""
    import families22 as F, signals22 as G, engine22 as E
    books, _, _ = load(calibrated=False); assert not G.CAL
    cal = dict(momentum_q={}, oi_median={}, add_E={}, add_matched={})
    G.CAL.update(cal)
    for u in PRIMARY:
        train = [t for t in books[u] if t.sess22 < 60]
        cal['momentum_q'][u] = {}
        for h in F.AXES[227]['h']:
            for k in F.AXES[227]['k']:
                target = sum(len(G.cusum(t, h, k)) for t in train); best = None
                for q in np.round(np.arange(.5, 6.0001, .05), 2):
                    n = sum(len(G.momentum(t, float(q))) for t in train)
                    cand = (abs(n - target), -float(q))
                    if best is None or cand < best[0]: best = (cand, float(q), n)
                cal['momentum_q'][u][f'{h}|{k}'] = best[1]
                cal.setdefault('momentum_counts', {}).setdefault(u, {})[f'{h}|{k}'] = dict(target=target, matched=best[2], q=best[1])
        cal['oi_median'][u] = {}
        for stratum in ('NEW', 'E03'):
            for rep in ('LEVEL', 'CHANGE'):
                for W in (3, 10):
                    vals = []
                    for t in train:
                        for i, d in G.union_episodes(t, stratum).items():
                            Kx = G.traded_strike(t, i, d)
                            v = None if Kx is None else G.oi_value(t, i, rep, W, Kx)
                            if v is not None: vals.append(v)
                    cal['oi_median'][u][f'{stratum}|{rep}|{W}'] = float(np.median(vals)) if vals else None
                    cal.setdefault('oi_counts', {}).setdefault(u, {})[f'{stratum}|{rep}|{W}'] = len(vals)
        # Parent addition moments (ADD_INTENT marks of REF22:P21, adverse, training sessions): timestamps only.
        reg = {c.id: c for c in F.registry()}; c = reg['REF22:P21']; moments = []
        for t in train:
            z = E.run(t, F.settings(c), F.signature(c), c.id, 'adverse')
            for g in z['groups']:
                for m in g['mechanisms']:
                    if m['kind'] == 'ADD_INTENT': moments.append((t, m['i'], g['d']))
        cal['add_E'][u] = {}; cal['add_matched'][u] = {}
        for W in F.AXES[235]['W']:
            Es = [G.persistence(t, i, d, W) for t, i, d in moments]; Es = sorted(float(e) for e in Es if e is not None)
            cal['add_E'][u][str(W)] = Es
            for p in F.AXES[235]['p']:
                cal['add_matched'][u][f'{W}|{p}'] = round(2500 * float(np.mean(np.power(Es, p))), 2) if Es else None
        cal.setdefault('add_moments', {})[u] = len(moments)
    out = dict(status='PASS', calibration=cal, financial_results_inspected=False,
               scope='First 60 sessions of each index. Momentum thresholds match EN227 episode counts; OI medians of union / E03 episodes; parent addition-moment context weights (timestamps of ADD_INTENT marks only).')
    atomic(HERE / 'calibration22.json', out); emit('CALIBRATED', momentum=cal['momentum_q'], oi=cal['oi_median'], add=cal['add_matched'], moments=cal['add_moments'])


class Records:
    def __init__(self, index): self.index = index
    def __iter__(self): return iter(self.index)
    def __contains__(self, k): return k in self.index
    def __len__(self): return len(self.index)
    def __getitem__(self, k):
        p = CACHE / self.index[k]['file']; assert sha(p) == self.index[k]['sha256']; return read(p)


def prepare():
    import families22 as F
    assert not (HERE / 'score22-started.json').exists()
    for n in RECEIPTS: assert (HERE / n).exists(), n
    for n in ('test22.json', 'parity22.json', 'calibration22.json'): assert read(HERE / n)['status'] == 'PASS', n
    ph = read(HERE / 'phase0-22.json'); assert ph['financial_results_inspected'] is False
    assert read(HERE / 'calibration22.json')['financial_results_inspected'] is False
    P21.verify_freeze(); books, bindings, templates = load(); reg = F.registry()
    assert bindings == read(P21.HERE / 'freeze21.json')['data'] and clean(templates) == read(HERE / 'templates22.json')
    import sklearn
    f = dict(files={k: source_sha(p) for k, p in sources().items()}, registry=[F.bind(c) for c in reg], effective={c.id: F.settings(c) for c in reg},
             data=bindings, dates={u: [t.day for t in books[u]] for u in COHORTS}, python=platform.python_version(), numpy=np.__version__,
             sklearn=sklearn.__version__, prior_head=git('rev-parse', 'HEAD'), receipts={n: source_sha(HERE / n) for n in RECEIPTS},
             prior_freeze_sha=sha(P21.HERE / 'freeze21.json'), templates=templates,
             counts=dict(cells=sum(c.kind == 'CELL' for c in reg), configs=len(reg), signatures=len({F.signature(c) for c in reg}),
                         not_testable=F.NOT_TESTABLE), financial_results_inspected=False)
    assert not (HERE / 'freeze22.json').exists(); atomic(HERE / 'freeze22.json', clean(f)); emit('FROZEN', **f['counts'])


def verify_freeze():
    import families22 as F
    f = read(HERE / 'freeze22.json'); P21.verify_freeze()
    for k, p in sources().items(): assert source_sha(p) == f['files'][k], k
    for k, v in f['receipts'].items(): assert source_sha(HERE / k) == v, k
    assert f['registry'] == clean([F.bind(c) for c in F.registry()]) and f['effective'] == clean({c.id: F.settings(c) for c in F.registry()})


def worker(job):
    """Score a list of (config id, cohort list) jobs in a fresh process; returns index rows."""
    import families22 as F, models22
    books, _, _ = load(); models22.load_receipt(read(HERE / 'models22.json')['fits'])
    reg = {c.id: c for c in F.registry()}; out = []
    for cid, cohorts in job:
        memo = {}; c = reg[cid]
        for u in cohorts:
            key = cid + '|' + u; a = score_one(books[u], c, memo); name = hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz'
            atomic(CACHE / name, a); out.append(dict(key=key, file=name, sha256=sha(CACHE / name)))
    return out


def score(workers=5):
    import families22 as F, models22
    verify_freeze(); assert not git('status', '--porcelain', '--', *[str(HERE / n) for n in FILES + RECEIPTS], str(HERE / 'freeze22.json')), 'Commit frozen source before score'
    CACHE.mkdir(parents=True, exist_ok=True); start = HERE / 'score22-started.json'
    if not start.exists(): atomic(start, dict(head=git('rev-parse', 'HEAD'), utc=time.time()))
    books, bindings, _ = load(); assert bindings == read(HERE / 'freeze22.json')['data']; reg = F.registry(); t0 = time.time()
    if not (HERE / 'models22.json').exists():
        models22.train_all()
        atomic(HERE / 'models22.json', dict(fits=models22.receipt(), warmup=models22.WARM, step=models22.STEP, min_rows=models22.MIN_ROWS,
               labels={f'{k[0]}|{k[1]}': dict(rows=len(v), labelled=sum(r['y'] is not None for r in v)) for k, v in models22.LABELS.items()},
               states={f'{k[0]}|{k[1]}': len(v) for k, v in models22.STATES.items()}, head=git('rev-parse', 'HEAD')))
        emit('MODELS', seconds=round(time.time() - t0), fits=len(models22.FITS))
    statepath = CACHE / 'state.json'; state = read(statepath) if statepath.exists() else dict(index={}, aliases={}, trials=[])
    plan = {}
    for c in reg:
        for u in COHORTS:
            key = c.id + '|' + u
            if key in state['index']: continue
            sig = u + '|' + F.signature(c)
            if sig in state['aliases']: continue
            state['aliases'][sig] = key; plan.setdefault(c.id, []).append(u)
    jobs = [[] for _ in range(workers)]
    for n, (cid, us) in enumerate(sorted(plan.items())): jobs[n % workers].append((cid, us))
    with ProcessPoolExecutor(workers) as ex:
        for rows in ex.map(worker, [j for j in jobs if j]):
            for r in rows: state['index'][r['key']] = dict(file=r['file'], sha256=r['sha256']); state['trials'].append(dict(key=r['key'], status='SCORED'))
            atomic(statepath, state); emit('progress', ledgers=len(state['index']), seconds=round(time.time() - t0))
    for c in reg:
        for u in COHORTS:
            key = c.id + '|' + u; alias = state['aliases'][u + '|' + F.signature(c)]
            if key not in state['index']:
                state['index'][key] = state['index'][alias]; state['trials'].append(dict(key=key, status='ALIAS', alias=alias))
    atomic(statepath, state)
    records = Records(state['index']); checks, noms = __import__('evaluate22').evaluate(records, reg)
    atomic(HERE / 'ledger-index22.json', state['index'])
    atomic(HERE / 'results22.json', dict(checks=checks, nominated=noms, trials=state['trials'], head=git('rev-parse', 'HEAD')))
    emit('COMPLETE', ledgers=len(records), nominated=noms, seconds=round(time.time() - t0))


if __name__ == '__main__':
    {'parity': parity, 'calibrate': calibrate, 'prepare': prepare, 'score': score}[sys.argv[1]]()
