"""Round 21 (EN211-EN225): parity, preparation receipts, source freeze, one immutable score.

    python -B run21.py parity     # engine21 == archived round-20 ledgers and the auditor's split-delay records
    python -B run21.py prepare    # requires test/parity/phase-zero receipts, then writes freeze21.json
    python -B run21.py score      # requires the committed freeze; scores every configuration once

Scoring contract = round 20 plus: initial-only and add-only one-bar delay arms (adverse, independent),
the PROTECTED controller's day-boundary state, and the BOTH cohort (one chronological account across
NIFTY and SENSEX expiries; EN222, descriptive). Every other rule is unchanged.
"""
import gzip, hashlib, json, platform, sys, time
import numpy as np
import round21 as V
import families21 as F, risk21 as K, engine21 as E
P20 = V.P20; P18 = V.P18; R = P18.R; D = P18.D
HERE = V.HERE; CACHE = HERE / '_local/score21'
read, atomic, sha, source_sha, clean, git = V.read, V.atomic, V.sha, V.source_sha, V.clean, V.git
FILES = ('PLAN21.md', 'IMPL21.md', 'round21.py', 'families21.py', 'risk21.py', 'engine21.py', 'run21.py', 'phase21.py',
         'packets21.py', 'regime21.py', 'evaluate21.py', 'verify21.py', 'test21.py', 'stress21.py')
RECEIPTS = ('test21.json', 'parity21.json', 'phase0-21.json', 'PHASE0-21.md', 'packets21.json')
COHORTS = ('NIFTY', 'SENSEX', 'SENSEX_TRANSPORT', 'BOTH')
PRIMARY = ('NIFTY', 'SENSEX')


def sources():
    return {**{'round20/' + k: p for k, p in P20.sources().items()}, 'round20/freeze': P20.HERE / 'freeze20.json',
            **{n: HERE / n for n in FILES}}


def emit(event, **kw): print(json.dumps(dict(event=event, **kw)), flush=True)


BOOKS = None


def load():
    global BOOKS
    if BOOKS is None:
        books, bindings = P18.load(); assert 'BOTH' in books; BOOKS = (books, bindings)
    return BOOKS


def budget0(s): return R.rupees(K.allowance(s, 3000000, 0, K.new_state())[0])


def score_one(book, c, memo=None, contract=21):
    """contract=20 reproduces run20.score_one exactly (parity); 21 adds the split-delay arms and controller state."""
    setting = F.settings(c); memo = {} if memo is None else memo
    def day(t, sc, budget, cash=30000, **kw):
        key = (t.und, t.day, sc, R.paise(budget), tuple(sorted(kw.items())))
        if key not in memo: memo[key] = P18.trim(E.run_day(t, c, sc, 30000, budget, **kw))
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
    out = dict(days=days, metrics={sc: P18.metric(ds) for sc, ds in days.items()}, wallet=wallet,
               entry_plus1=[day(t, 'adverse', budget, entry_delay=1) for t in book], sell_plus1=[day(t, 'adverse', budget, sell_delay=1) for t in book])
    if contract == 21:
        out['initial_plus1'] = [day(t, 'adverse', budget, entry_delay=1, add_delay=0) for t in book]
        out['add_plus1'] = [day(t, 'adverse', budget, entry_delay=0, add_delay=1) for t in book]
    return out


def project(rec):
    """Strip round-20/21 bookkeeping (diag20/21, settings copies, add_cutoff20) for parity with older records."""
    z = json.loads(json.dumps(rec))
    def day(d):
        d.pop('diag20', None); d.pop('diag21', None)
        for g in d['groups']:
            g.pop('settings', None)
            for p in g['positions']: p.pop('add_cutoff20', None)
    arms = [*z['days'].values(), z['entry_plus1'], z['sell_plus1']] if 'days' in z else [z]
    for ds in arms:
        for d in (ds if isinstance(ds, list) else [ds]): day(d)
    for w in z.get('wallet', {}).values():
        for r in w['days']: day(r['result'])
    return z


PARITY_OLD = ['REF20:BASE', 'REF20:NO_ADD', 'REF20:UPFRONT', 'EN202:0001', 'EN202:0003', 'EN206:0002', 'EN201:0011', 'EN201:0006',
              'EN203:0002', 'EN204:0001', 'EN205:0002', 'EN207:0001', 'EN208:0005', 'EN209:0003', 'EN210:0016']
PARITY_NEW = {'REF21:P21': 'EN202:0001', 'REF21:NO_ADD': 'REF20:NO_ADD', 'REF21:LEAD18': 'REF20:BASE', 'REF21:UPFRONT': 'REF20:UPFRONT',
              'EN212:0003': 'EN202:0001', 'EN212:0005': 'EN202:0004', 'EN213:0001:ABANDON': 'EN202:0001', 'EN214:0001:NO_STOP': 'EN202:0001',
              'EN215:0001:UNCHANGED': 'REF20:NO_ADD', 'EN217:0002': 'EN202:0001', 'EN218:0001:LEGACY': 'EN202:0001', 'EN221:0001:NO_FLOOR': 'EN202:0001',
              'EN223:0001:BASE_LIMIT': 'EN202:0001', 'EN224:0001:BASE_TARGET': 'EN202:0001'}
SPLIT = {'REF21:LEAD18': 'REF20:BASE', 'REF21:NO_ADD': 'REF20:NO_ADD', 'REF21:P21': 'EN202:0001', 'EN206:0002': 'EN206:0002'}


def parity():
    books, _ = load(); old = P20.Records(read(P20.HERE / 'ledger-index20.json')); reg20 = {c.id: c for c in P20.F.registry()}
    old18 = P18.Records(read(P18.HERE / 'ledger-index18.json')); reg17 = {c.id: c for c in P18.F.registry()}
    reg = {c.id: c for c in F.registry()}; rows = []
    for cid in PARITY_OLD:
        for u in P20.COHORTS:
            ok = clean(score_one(books[u], reg20[cid], contract=20)) == old[cid + '|' + u]; rows.append(dict(config=cid, cohort=u, kind='ROUND20_CONFIG', equal=ok))
            emit('parity', config=cid, cohort=u, equal=ok)
    for u in P20.COHORTS:
        ok = project(clean(score_one(books[u], reg['REF21:NATIVE'], contract=20))) == project(old18['EN186:0001|' + u]); rows.append(dict(config='REF21:NATIVE', archived='EN186:0001 (round 18)', cohort=u, kind='NATIVE', equal=ok))
        emit('parity', config='REF21:NATIVE', cohort=u, equal=ok)
    for new, cid in PARITY_NEW.items():
        assert F.settings(reg[new])['_v21']
        for u in P20.COHORTS:
            ok = project(clean(score_one(books[u], reg[new], contract=20))) == project(old[cid + '|' + u]); rows.append(dict(config=new, archived=cid, cohort=u, kind='NEW_KEYS_OFF', equal=ok))
            emit('parity', config=new, archived=cid, cohort=u, equal=ok)
    # Independent check of the split-delay arms against the auditor's separately wrapped round-20 engine.
    z = json.load(gzip.open(V.REVIEW / 'delay-diagnostics21.json.gz'))
    for new, cid in SPLIT.items():
        c = reg.get(new) or reg20[new]; a = score_one(books['NIFTY'], c)
        for arm, policy in (('initial_plus1', 'INITIAL_ONLY'), ('add_plus1', 'ADDS_ONLY'), ('entry_plus1', 'JOINT')):
            ok = [project(clean(d)) for d in a[arm]] == [project(d) for d in z[cid + '|' + policy]['days']]
            rows.append(dict(config=new, archived=cid + '|' + policy, cohort='NIFTY', kind='SPLIT_DELAY_AUDITOR', equal=ok))
            emit('parity', config=new, arm=arm, equal=ok)
    out = dict(status='PASS' if all(r['equal'] for r in rows) else 'FAIL', rows=rows, records=len(rows),
               note='Exact equality of complete archived records (all scenarios, both wallets, entry+1, sell+1). NEW_KEYS_OFF/NATIVE/SPLIT strip only diag20/21, group settings copies and add_cutoff20.')
    atomic(HERE / 'parity21.json', out); emit('PARITY', status=out['status'], records=len(rows)); assert out['status'] == 'PASS'


class Records:
    def __init__(self, index): self.index = index
    def __iter__(self): return iter(self.index)
    def __contains__(self, k): return k in self.index
    def __len__(self): return len(self.index)
    def __getitem__(self, k):
        p = CACHE / self.index[k]['file']; assert sha(p) == self.index[k]['sha256']; return read(p)


def prepare():
    assert not (HERE / 'score21-started.json').exists()
    for n in RECEIPTS: assert (HERE / n).exists(), n
    assert read(HERE / 'test21.json')['status'] == 'PASS' and read(HERE / 'parity21.json')['status'] == 'PASS'
    ph = read(HERE / 'phase0-21.json'); assert ph['financial_results_inspected'] is False
    P20.verify_freeze(); books, bindings = load(); reg = F.registry()
    assert bindings == read(P20.HERE / 'freeze20.json')['data']
    f = dict(files={k: source_sha(p) for k, p in sources().items()}, registry=[F.bind(c) for c in reg], effective={c.id: F.settings(c) for c in reg},
             data=bindings, dates={u: [t.day for t in books[u]] for u in COHORTS}, python=platform.python_version(), numpy=np.__version__,
             prior_head=git('rev-parse', 'HEAD'), receipts={n: source_sha(HERE / n) for n in RECEIPTS}, prior_freeze_sha=sha(P20.HERE / 'freeze20.json'),
             counts=dict(cells=sum(c.kind == 'CELL' for c in reg), configs=len(reg), signatures=len({F.signature(c) for c in reg})),
             financial_results_inspected=False)
    assert not (HERE / 'freeze21.json').exists(); atomic(HERE / 'freeze21.json', f); emit('FROZEN', **f['counts'])


def verify_freeze():
    f = read(HERE / 'freeze21.json'); P20.verify_freeze()
    for k, p in sources().items(): assert source_sha(p) == f['files'][k], k
    for k, v in f['receipts'].items(): assert source_sha(HERE / k) == v, k
    assert f['registry'] == clean([F.bind(c) for c in F.registry()]) and f['effective'] == clean({c.id: F.settings(c) for c in F.registry()})


def score():
    verify_freeze(); assert not git('status', '--porcelain', '--', *[str(HERE / n) for n in FILES + RECEIPTS], str(HERE / 'freeze21.json')), 'Commit frozen source before score'
    CACHE.mkdir(parents=True, exist_ok=True); start = HERE / 'score21-started.json'
    if not start.exists(): atomic(start, dict(head=git('rev-parse', 'HEAD'), utc=time.time()))
    statepath = CACHE / 'state.json'; state = read(statepath) if statepath.exists() else dict(index={}, done=[], aliases={}, trials=[])
    books, bindings = load(); assert bindings == read(HERE / 'freeze21.json')['data']; reg = F.registry(); t0 = time.time()
    for n, c in enumerate(reg):
        memo = {}
        for u in COHORTS:
            key = c.id + '|' + u
            if key in state['done']: continue
            sig = u + '|' + F.signature(c)
            if sig in state['aliases']:
                alias = state['aliases'][sig]; state['index'][key] = state['index'][alias]; trial = dict(key=key, status='ALIAS', alias=alias)
            else:
                a = score_one(books[u], c, memo); name = hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz'; atomic(CACHE / name, a)
                state['index'][key] = dict(file=name, sha256=sha(CACHE / name)); state['aliases'][sig] = key; trial = dict(key=key, status='SCORED')
            state['done'].append(key); state['trials'].append(trial)
        atomic(statepath, state)
        emit('progress', config=n + 1, total=len(reg), ledgers=len(state['index']), seconds=round(time.time() - t0))
    records = Records(state['index']); checks, noms = __import__('evaluate21').evaluate(records, reg)
    atomic(HERE / 'ledger-index21.json', state['index'])
    atomic(HERE / 'results21.json', dict(checks=checks, nominated=noms, trials=state['trials'], head=git('rev-parse', 'HEAD')))
    emit('COMPLETE', ledgers=len(records), nominated=noms)


if __name__ == '__main__':
    {'parity': parity, 'prepare': prepare, 'score': score}[sys.argv[1]]()
