"""Round 20 (EN201-EN210): preparation receipts, source freeze, one immutable score and archives.

    python -B run20.py parity     # engine20 == archived round-18 ledgers (old configs and new-keys-off configs)
    python -B run20.py prepare    # unit tests + parity + phase-zero receipt check, then write freeze20.json
    python -B run20.py score      # requires the committed freeze; scores every configuration once
"""
from dataclasses import asdict
import gzip, hashlib, json, platform, sys, time
import numpy as np
import round20 as V
import families20 as F, risk20 as K, engine20 as E
P18 = V.P18; R = P18.R; D = P18.D
HERE = V.HERE; CACHE = HERE / '_local/score20'
read, atomic, sha, source_sha, clean, git = V.read, V.atomic, V.sha, V.source_sha, V.clean, V.git
FILES = ('PLAN20.md', 'IMPL20.md', 'round20.py', 'families20.py', 'risk20.py', 'engine20.py', 'run20.py', 'phase20.py',
         'evaluate20.py', 'verify20.py', 'test20.py', 'stress20.py')
RECEIPTS = ('test20.json', 'parity20.json', 'phase0-20.json', 'PHASE0-20.md')
COHORTS = ('NIFTY', 'SENSEX', 'SENSEX_TRANSPORT')
BOOKS = None


def sources():
    return {**{'corrected18/' + k: p for k, p in P18.sources().items()}, 'corrected18/freeze': P18.HERE / 'freeze18.json',
            **{n: HERE / n for n in FILES}}


def emit(event, **kw): print(json.dumps(dict(event=event, **kw)), flush=True)


def load():
    global BOOKS
    if BOOKS is None:
        BOOKS, bindings = P18.load(); BOOKS = (BOOKS, bindings)
    return BOOKS


def budget0(s): return R.rupees(K.allowance(s, 3000000, 0)[0])


def score_one(book, c):
    """Same contract as run18.score_one; only the day-allowance function is the round-20 controller."""
    setting = F.settings(c); memo = {}
    def day(t, sc, budget, cash=30000, **kw):
        key = (t.und, t.day, sc, R.paise(budget), tuple(sorted(kw.items())))
        if key not in memo: memo[key] = P18.trim(E.run_day(t, c, sc, 30000, budget, **kw))
        return P18.translate(memo[key], cash)
    budget = budget0(setting)
    days = {sc: [day(t, sc, budget) for t in book] for sc in ('ordinary', 'adverse', 'catastrophe')}; wallet = {}
    for sc in ('ordinary', 'adverse'):
        P = peak = W = DD = 0.; rows = []; carry_block = False
        for t in book:
            cash = round(30000 + P - W, 2); D0, scale = K.allowance(setting, R.paise(cash), peak - P)
            if carry_block: D0 = 0
            z = day(t, sc, R.rupees(D0), cash)
            DD = max(DD, peak - P - min(0, z['marked_worst'])); P = round(P + z['net'], 2); peak = max(peak, P); W = R.rupees(R.sweep(R.paise(P), R.paise(W), setting['sweep']))
            rows.append(dict(day=t.day, und=t.und, P=P, W=W, scale=scale, budget=R.rupees(D0), carry_block=carry_block, result=z))
            carry_block = carry_block or z['unresolved'] > 0
        wallet[sc] = dict(P=P, swept=W, wallet=round(30000 + P - W, 2), liq_dd=round(DD, 2), halted=sum(x['budget'] == 0 for x in rows),
                          first_halt=next((x['day'] for x in rows if x['budget'] == 0), None), days=rows)
    return dict(days=days, metrics={sc: P18.metric(ds) for sc, ds in days.items()}, wallet=wallet,
                entry_plus1=[day(t, 'adverse', budget, entry_delay=1) for t in book], sell_plus1=[day(t, 'adverse', budget, sell_delay=1) for t in book])


def project(rec):
    """Strip round-20 bookkeeping (diag20, settings copies, add_cutoff20) for parity with round-18 records."""
    z = json.loads(json.dumps(rec))
    def day(d):
        d.pop('diag20', None)
        for g in d['groups']:
            g.pop('settings', None)
            for p in g['positions']: p.pop('add_cutoff20', None)
    for ds in [*z['days'].values(), z['entry_plus1'], z['sell_plus1']]:
        for d in ds: day(d)
    for w in z['wallet'].values():
        for r in w['days']: day(r['result'])
    return z


PARITY_OLD = ['EN187:0012', 'EN187:0012:NO_ADD', 'EN187:0012:UPFRONT', 'EN187:0012:TIME_ADD', 'EN187:0012:LATE_ADD', 'EN187:0011',
              'EN187:0016', 'EN196:0001', 'EN196:0006', 'EN200:0001', 'EN200:0008', 'EN197:0004', 'EN195:0004', 'EN186:0036']
PARITY_NEW = {'REF20:BASE': 'EN187:0012', 'REF20:NO_ADD': 'EN187:0012:NO_ADD', 'REF20:UPFRONT': 'EN187:0012:UPFRONT',
              'EN202:0004': 'EN187:0012:TIME_ADD', 'EN202:0005': 'EN187:0011', 'EN202:0006': 'EN187:0012',
              'EN202:0008': 'EN187:0015', 'EN202:0009': 'EN187:0016', 'EN202:0007': 'EN187:0016:TIME_ADD',
              'EN203:0001:NO_CHECK': 'EN187:0012', 'EN201:0002:LEGACY': 'EN187:0012', 'EN201:0001:LEGACY': 'EN187:0012:UPFRONT',
              'EN208:0004': 'EN187:0012', 'EN210:0001': 'EN187:0012'}


def parity():
    books, _ = load(); old = P18.Records(read(P18.HERE / 'ledger-index18.json')); reg17 = {c.id: c for c in P18.F.registry()}
    reg = {c.id: c for c in F.registry()}; rows = []
    for cid in PARITY_OLD:
        for u in COHORTS:
            ok = clean(score_one(books[u], reg17[cid])) == old[cid + '|' + u]; rows.append(dict(config=cid, cohort=u, kind='OLD_CONFIG', equal=ok))
            emit('parity', config=cid, cohort=u, equal=ok)
    for new, cid in PARITY_NEW.items():
        assert F.settings(reg[new])['_v20']
        for u in COHORTS:
            ok = project(clean(score_one(books[u], reg[new]))) == project(old[cid + '|' + u]); rows.append(dict(config=new, archived=cid, cohort=u, kind='NEW_KEYS_OFF', equal=ok))
            emit('parity', config=new, archived=cid, cohort=u, equal=ok)
    out = dict(status='PASS' if all(r['equal'] for r in rows) else 'FAIL', rows=rows, records=len(rows),
               note='Exact equality of complete round-18 records (all scenarios, both wallets, entry+1, sell+1). NEW_KEYS_OFF strips only diag20, group settings copies and add_cutoff20.')
    atomic(HERE / 'parity20.json', out); emit('PARITY', status=out['status'], records=len(rows)); assert out['status'] == 'PASS'


class Records:
    def __init__(self, index): self.index = index
    def __iter__(self): return iter(self.index)
    def __contains__(self, k): return k in self.index
    def __len__(self): return len(self.index)
    def __getitem__(self, k):
        p = CACHE / self.index[k]['file']; assert sha(p) == self.index[k]['sha256']; return read(p)


def prepare():
    assert not (HERE / 'score20-started.json').exists()
    for n in RECEIPTS: assert (HERE / n).exists(), n
    assert read(HERE / 'test20.json')['status'] == 'PASS' and read(HERE / 'parity20.json')['status'] == 'PASS'
    ph = read(HERE / 'phase0-20.json'); assert ph['financial_results_inspected'] is False
    P18.verify_freeze(); books, bindings = load(); reg = F.registry()
    assert bindings == read(P18.HERE / 'freeze18.json')['data']
    f = dict(files={k: source_sha(p) for k, p in sources().items()}, registry=[F.bind(c) for c in reg], effective={c.id: F.settings(c) for c in reg},
             data=bindings, dates={u: [t.day for t in books[u]] for u in COHORTS}, python=platform.python_version(), numpy=np.__version__,
             prior_head=git('rev-parse', 'HEAD'), receipts={n: source_sha(HERE / n) for n in RECEIPTS}, prior_freeze_sha=sha(P18.HERE / 'freeze18.json'),
             counts=dict(cells=sum(c.kind == 'CELL' for c in reg), configs=len(reg), signatures=len({F.signature(c) for c in reg})),
             financial_results_inspected=False)
    assert not (HERE / 'freeze20.json').exists(); atomic(HERE / 'freeze20.json', f); emit('FROZEN', **f['counts'])


def verify_freeze():
    f = read(HERE / 'freeze20.json'); P18.verify_freeze()
    for k, p in sources().items(): assert source_sha(p) == f['files'][k], k
    for k, v in f['receipts'].items(): assert source_sha(HERE / k) == v, k
    assert f['registry'] == clean([F.bind(c) for c in F.registry()]) and f['effective'] == clean({c.id: F.settings(c) for c in F.registry()})


def score():
    verify_freeze(); assert not git('status', '--porcelain', '--', *[str(HERE / n) for n in FILES + RECEIPTS], str(HERE / 'freeze20.json')), 'Commit frozen source before score'
    CACHE.mkdir(parents=True, exist_ok=True); start = HERE / 'score20-started.json'
    if not start.exists(): atomic(start, dict(head=git('rev-parse', 'HEAD'), utc=time.time()))
    statepath = CACHE / 'state.json'; state = read(statepath) if statepath.exists() else dict(index={}, done=[], aliases={}, trials=[])
    books, bindings = load(); assert bindings == read(HERE / 'freeze20.json')['data']; reg = F.registry(); t0 = time.time()
    for n, c in enumerate(reg):
        for u in COHORTS:
            key = c.id + '|' + u
            if key in state['done']: continue
            sig = u + '|' + F.signature(c)
            if sig in state['aliases']:
                alias = state['aliases'][sig]; state['index'][key] = state['index'][alias]; trial = dict(key=key, status='ALIAS', alias=alias)
            else:
                a = score_one(books[u], c); name = hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz'; atomic(CACHE / name, a)
                state['index'][key] = dict(file=name, sha256=sha(CACHE / name)); state['aliases'][sig] = key; trial = dict(key=key, status='SCORED')
            state['done'].append(key); state['trials'].append(trial); atomic(statepath, state)
        emit('progress', config=n + 1, total=len(reg), ledgers=len(state['index']), seconds=round(time.time() - t0))
    records = Records(state['index']); checks, noms = __import__('evaluate20').evaluate(records, reg)
    atomic(HERE / 'ledger-index20.json', state['index'])
    atomic(HERE / 'results20.json', dict(checks=checks, nominated=noms, trials=state['trials'], head=git('rev-parse', 'HEAD')))
    emit('COMPLETE', ledgers=len(records), nominated=noms)


if __name__ == '__main__':
    {'parity': parity, 'prepare': prepare, 'score': score}[sys.argv[1]]()
