"""Round-29 pipeline: parity -> tests -> calibration (counts) -> phase zero (counts) -> committed freeze -> one score.

    python -B run29.py parity       # archived references byte-exact through engine29; identity cells money-exact
    python -B run29.py calibrate    # counts-only activity rates for the two random controls
    python -B run29.py counts       # phase zero, asserted free of money
    python -B run29.py prepare      # freeze29.json (commit it before scoring)
    python -B run29.py score        # once; refuses a second run or an uncommitted/changed source

Scoring contract = run22.score_one (independent ordinary/adverse/catastrophe sessions; ordinary/adverse continuous
wallets with the unchanged controller and sweep; joint/sell/initial/add delay arms) plus, for round-29 rows:
a continuous catastrophe wallet, the EN312 headroom controller, and one/two-minute send-delay arms for EN309.
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
from collections import Counter
import hashlib, json, sys, time
import round29 as V
import families29 as F
import signals29 as S
import hooks29 as H
import engine29 as E
R = V.R; P18 = V.P18; K = V.K
HERE = V.HERE; CACHE = HERE / '_local/score29'
read, atomic, sha, clean, git = V.read, V.atomic, V.sha, V.clean, V.git
REG = {c.id: c for c in F.registry()}
FILES = ['IMPL29.md', 'round29.py', 'families29.py', 'signals29.py', 'hooks29.py', 'oi29.py', 'make_engine29.py', 'engine29.py',
         'engine-changes29.json', 'run29.py', 'test29.py', 'verify29.py', 'stress29.py', 'evaluate29.py', 'report29.py']
RECEIPTS = ['parity29.json', 'test29.json', 'calibration29.json', 'phase0-29.json']
ARCHIVE_KEYS = ('days', 'metrics', 'wallet', 'entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1')


def load(): return V.Q27.load()


def engine_run(t, c, s, sig, cid, *a, **kw):
    pm = S.planmap(t, c, s)
    with V.H28.install():
        with V.Q27.scope(t, s):
            return E.run(t, s, sig, cid, *a, planmap=pm, **kw)


def day(t, c, scenario='adverse', cash=30000, budget=10000, **kw):
    return P18.trim(engine_run(t, c, F.settings(c), F.signature(c), c.id, scenario, cash, budget, **kw))


# ------------------------------------------------------------------ capital controller
def allowance(s, cash, drawdown, state):
    """EN312: D = min(10,000, cash // 3, floor(alpha x max(cash - F, 0))), F the PROTECTED nondecreasing floor.
    alpha = 1 is exactly risk21 PROTECTED. Anything without r29.risk29 is the unchanged risk21/risk20 function."""
    k = (s.get('r29') or {}).get('risk29')
    if not k: return K.allowance(s, cash, drawdown, state)
    start = R.paise(30000)
    state['peak_cash'] = cash if state['peak_cash'] is None else max(state['peak_cash'], cash)
    target = R.paise(22000) + int(.25 * max(0, state['peak_cash'] - start))
    state['floor'] = target if state['floor'] is None else max(state['floor'], target)
    ceiling = R.paise(10000)
    d = max(0, int(min(ceiling, cash // 3, int(k['alpha'] * max(0, cash - state['floor'])))))
    return d, round(d / ceiling, 6)


def budget0(s): return R.rupees(allowance(s, 3000000, 0, K.new_state())[0])


def adds_of(s):
    r = s.get('r29')
    if not r: return bool(s.get('add'))      # the archived contract's flag, kept for byte parity of references
    return bool(s.get('add') or (s.get('r25') or {}).get('family') == 273 or r.get('add29') or r.get('sat29')
                or (r.get('scout29') or {}).get('promotion') == 'ADD_ONE')


def score_one(book, c, s=None, sig=None):
    s = F.settings(c) if s is None else s; sig = F.signature(c) if sig is None else sig
    memo = {}; adds = adds_of(s)

    def run(t, sc, budget, cash=30000, **kw):
        if not adds:
            kw.pop('add_delay', None)
            if kw.get('entry_delay') == 0: kw.pop('entry_delay')
        key = (t.und, t.day, sc, R.paise(budget), tuple(sorted(kw.items())))
        if key not in memo: memo[key] = P18.trim(engine_run(t, c, s, sig, c.id, sc, 30000, budget, **kw))
        return P18.translate(memo[key], cash)

    def path(sc):
        P = peak = W = DD = 0.; rows = []; carry_block = False; state = K.new_state()
        for t in book:
            cash = round(30000 + P - W, 2); D0, scale = allowance(s, R.paise(cash), peak - P, state)
            if carry_block: D0 = 0
            z = run(t, sc, R.rupees(D0), cash)
            DD = max(DD, peak - P - min(0, z['marked_worst'])); P = round(P + z['net'], 2); peak = max(peak, P)
            W = R.rupees(R.sweep(R.paise(P), R.paise(W), s['sweep']))
            row = dict(day=t.day, und=t.und, P=P, W=W, scale=scale, budget=R.rupees(D0), carry_block=carry_block, result=z)
            if s.get('risk21'): row['floor21'] = R.rupees(state['floor'])
            if (s.get('r29') or {}).get('risk29'): row['floor29'] = R.rupees(state['floor'])
            rows.append(row); carry_block = carry_block or z['unresolved'] > 0
        return dict(P=P, swept=W, wallet=round(30000 + P - W, 2), liq_dd=round(DD, 2), halted=sum(x['budget'] == 0 for x in rows),
                    first_halt=next((x['day'] for x in rows if x['budget'] == 0), None), days=rows)

    budget = budget0(s)
    days = {sc: [run(t, sc, budget) for t in book] for sc in ('ordinary', 'adverse', 'catastrophe')}
    out = dict(days=days, metrics={sc: P18.metric(ds) for sc, ds in days.items()}, wallet={sc: path(sc) for sc in ('ordinary', 'adverse')},
               entry_plus1=[run(t, 'adverse', budget, entry_delay=1) for t in book], sell_plus1=[run(t, 'adverse', budget, sell_delay=1) for t in book],
               initial_plus1=[run(t, 'adverse', budget, entry_delay=1, add_delay=0) for t in book],
               add_plus1=[run(t, 'adverse', budget, entry_delay=0, add_delay=1) for t in book])
    if s.get('r29') or F.delays2(c):
        out['wallet29'] = dict(catastrophe=path('catastrophe'))
    if F.delays2(c):
        out['delay29'] = {f'{sc}|{k}': [run(t, sc, budget, entry_delay=k) for t in book] for sc in ('ordinary', 'adverse') for k in (1, 2)}
    return out


# ------------------------------------------------------------------ parity
def archived_record(name, und):
    rnd, cid, prot = F.REFS[name]
    if rnd == 'R28': ix = read(V.R28 / 'ledger-index28.json'); cache = V.Q28.CACHE
    else: ix = read(V.R27 / 'ledger-index27.json'); cache = V.Q27.CACHE
    k = f'{cid}|MINUTE|{und}|' + ('PROTECTED' if prot else 'LEGACY')
    return read(cache / ix[k]['file']) if k in ix else None


def money(rec, arms=('days', 'wallet', 'entry_plus1', 'sell_plus1')):
    """Financial projection: every cash event, day net and wallet-path boundary (bookkeeping copies excluded)."""
    def d1(d): return dict(day=d['day'], net=d['net'], trades=d['trades'], unresolved=d['unresolved'],
                           events=[(e['side'], e['i'], e['decision_i'], e.get('j'), e['lots'], e['price'], e['premium'], e['fees'], e.get('reason'))
                                   for e in d['bank']['events']])
    out = {}
    for a in arms:
        v = rec[a]
        if a == 'days': out[a] = {k: [d1(d) for d in ds] for k, ds in v.items()}
        elif a == 'wallet': out[a] = {k: [(r['day'], r['P'], r['W'], r['budget'], d1(r['result'])) for r in w['days']] for k, w in v.items()}
        else: out[a] = [d1(d) for d in v]
    return out


IDENTITY = {'EN299:0001': 'LV2_2500', 'EN299:0002': 'LV2_5000', 'EN299:0003': 'LV2_7500',
            'EN302:0001': 'L', 'EN302:0002': 'A25', 'EN302:0003': 'A50', 'EN302:0004': 'COST',
            'EN308:0002': 'COST', 'EN308:0001': 'COST_H1', 'EN312:0006': 'PROT2500', 'EN312:0009': 'PROT5000', 'EN313:0002': 'PROT2500'}
CROSS = {'EN311:0002': 'EN302:0006'}     # add29 replicates hooks25.add exactly when strike SAME, cap 2500, no cushion


def parity_ref(job):
    name, und = job; books = load(); a = archived_record(name, und)
    if a is None: return dict(reference=name, cohort=und, status='NOT_ARCHIVED')
    z = clean(score_one(books[und], REG['REF29:' + name]))
    ok = {k: z[k] for k in ARCHIVE_KEYS} == a
    return dict(reference=name, cohort=und, exact=ok)


def parity_identity(job):
    cid, other, und = job; books = load()
    a = money(clean(score_one(books[und], REG[cid])))
    b = money(clean(score_one(books[und], REG[other])))
    return dict(config=cid, equals=other, cohort=und, money_exact=a == b)


def parity(workers=10):
    jobs = [(n, u) for n in F.REFS for u in F.cohorts(REG['REF29:' + n])]
    ident = [(c, 'REF29:' + r, u) for c, r in IDENTITY.items() for u in ('NIFTY', 'SENSEX')] + [(c, o, u) for c, o in CROSS.items() for u in ('NIFTY', 'SENSEX')]
    rows = []
    with ProcessPoolExecutor(workers) as pool:
        fs = [pool.submit(parity_ref, j) for j in jobs] + [pool.submit(parity_identity, j) for j in ident]
        for f in as_completed(fs): r = f.result(); rows.append(r); print('parity', r, flush=True)
    bad = [r for r in rows if r.get('exact') is False or r.get('money_exact') is False]
    atomic(HERE / 'parity29.json', dict(status='FAIL' if bad else 'PASS', engine_sha256=sha(HERE / 'engine29.py'), rows=sorted(rows, key=json.dumps)))
    print('PARITY', 'FAIL' if bad else 'PASS', len(rows), bad)


# ------------------------------------------------------------------ counts-only calibration and phase zero
def kinds(z): return Counter(e['kind'] for e in z.get('diag29', []))


def calibrate():
    assert not (HERE / 'freeze29.json').exists()
    books = load(); rates = {}; rows = {}
    for c in REG.values():
        if c.control not in ('RANDOM_VETO', 'RANDOM_CANCEL'): continue
        base = REG[c.id.rsplit(':', 1)[0]]; n = Counter()
        for t in books['NIFTY']:
            n.update(kinds(day(t, base, entry_delay=1) if base.family == 309 else day(t, base)))
        if base.family == 307:
            den = n['OI_PASS29'] + n['OI_VETO29'] + n['OI_UNKNOWN29']; num = n['OI_VETO29'] + n['OI_UNKNOWN29']
        else:
            act = n['PRESEND_CANCEL29'] + n['PRESEND_REDUCE29'] + n['PRESEND_REDUCE_NOOP29']; den = act + n['PRESEND_OK29']; num = act
        rates[c.id] = round(num / den, 6) if den else 0.; rows[c.id] = dict(acted=num, eligible=den)
        print('calibrate', c.id, rates[c.id], rows[c.id], flush=True)
    atomic(HERE / 'calibration29.json', dict(status='PASS', financial_results_inspected=False, rates=rates, counts=rows,
           scope='NIFTY adverse independent sessions; EN309 at one-minute send delay. Activity counts only.'))


def comparator(c):
    n, x = c.family, c.x
    if c.kind == 'REFERENCE' or n == 0: return 'REF29:L'
    if n == 299: return 'REF29:LV2_%d' % x['trend_day_quota'] if x['concurrent_campaigns'] == 1 else next(
        k.id for k in REG.values() if k.family == 299 and k.x == dict(x, concurrent_campaigns=1))
    if n == 300: return 'REF29:LV2_5000'
    if n == 303: return 'EN302:0005' if x['add_gain_R0'] == .25 else 'EN302:0006'
    if n == 308: return 'REF29:COST'
    if n == 310: return 'REF29:HALF'
    if n == 311: return 'EN302:0006'
    if n == 312: return {1250: 'REF29:G1250', 2500: 'REF29:L', 5000: 'REF29:LEG5000'}[x['initial_cap']]
    if n == 313: return next(k.id for k in REG.values() if k.family == 313 and k.x == dict(cost_gate='OFF', paid_add='OFF', headroom_fraction=x['headroom_fraction']))
    return 'REF29:L'


def shape(z): return [(e['side'], e['i'], e.get('j'), e['lots'], e.get('reason')) for e in z['bank']['events']]


def count_worker(cid):
    c = REG[cid]; books = load(); out = {}; ref = REG[comparator(c)]
    for und in [u for u in F.cohorts(c) if u != 'BOTH']:
        plans = campaigns = changed = 0; k = Counter(); roles = Counter(); peak = 0
        for t in books[und]:
            pm = S.planmap(t, c, F.settings(c)); plans += len(pm)
            z = day(t, c); b = day(t, ref) if ref.id != c.id else z
            campaigns += len(z['groups']); changed += shape(z) != shape(b); k.update(kinds(z))
            roles.update('stream_' + (g.get('role29') or g.get('stream29') or g.get('stream22') or 'MAIN') for g in z['groups'])
            spans = [(g['positions'][0]['entry_i'], max([p.get('exit_i', t.n) for p in g['positions']])) for g in z['groups']]
            peak = max([peak] + [sum(a <= s0 < b0 for a, b0 in spans) for s0, _ in spans])
        out[und] = dict(plans=plans, campaigns=campaigns, changed_dates=changed, comparator=ref.id, stages=dict(k), groups_by_role=dict(roles), max_concurrent=peak)
    return cid, out


def counts(workers=10):
    assert not (HERE / 'freeze29.json').exists()
    before = {n: sha(HERE / n) for n in FILES if (HERE / n).exists()}; rows = {}
    with ProcessPoolExecutor(workers) as pool:
        for f in as_completed([pool.submit(count_worker, c.id) for c in REG.values() if c.kind != 'REFERENCE']):
            cid, z = f.result(); rows[cid] = z; print('count', cid, flush=True)
    text = json.dumps(rows)
    for w in ('"net"', '"price"', '"cash"', '"fees"', '"premium"', '"P"'): assert w not in text, w
    assert before == {n: sha(HERE / n) for n in FILES if (HERE / n).exists()}, 'source changed during counts'
    atomic(HERE / 'phase0-29.json', dict(status='PASS', financial_results_inspected=False, counts=dict(sorted(rows.items()))))


# ------------------------------------------------------------------ freeze and score
def prepare():
    assert not (HERE / 'freeze29.json').exists()
    for n in RECEIPTS: assert read(HERE / n)['status'] == 'PASS', n
    V.Q28.verify_freeze()
    files = {n: sha(HERE / n) for n in FILES}
    imported = {}
    for m in list(sys.modules.values()):
        f = getattr(m, '__file__', None)
        if f and f.endswith('.py') and str(V.HERE.parent) in str(__import__('pathlib').Path(f).resolve()):
            imported[str(__import__('pathlib').Path(f).resolve())] = sha(__import__('pathlib').Path(f).resolve())
    atomic(HERE / 'freeze29.json', dict(source=files, imported_sources=imported, receipts={n: sha(HERE / n) for n in RECEIPTS},
           prior28=sha(V.R28 / 'freeze28.json'), proposal_grid=sha(V.PROPOSAL / 'family-grids29.json'),
           registry=[F.asdict(c) for c in REG.values()], effective={c.id: F.settings(c) for c in REG.values()},
           prior_head=git('rev-parse', 'HEAD'), exposure='All dates exposed development history; designed after rounds 27-28.', python=sys.version))


def verify_freeze():
    z = read(HERE / 'freeze29.json')
    for n, h in z['source'].items(): assert sha(HERE / n) == h, n
    for n, h in z['receipts'].items(): assert sha(HERE / n) == h, n
    for n, h in z['imported_sources'].items(): assert sha(__import__('pathlib').Path(n)) == h, n
    assert sha(V.R28 / 'freeze28.json') == z['prior28'] and sha(V.PROPOSAL / 'family-grids29.json') == z['proposal_grid']
    assert clean([F.asdict(c) for c in REG.values()]) == z['registry']
    assert clean({c.id: F.settings(c) for c in REG.values()}) == z['effective']


def keyname(cid, und): return f'{cid}|MINUTE|{und}'


def worker(cid):
    c = REG[cid]; books = load(); ix = {}
    for und in F.cohorts(c):
        k = keyname(cid, und); name = hashlib.sha256(k.encode()).hexdigest()[:24] + '.json.gz'
        atomic(CACHE / name, clean(score_one(books[und], c))); ix[k] = dict(file=name, sha256=sha(CACHE / name))
    return ix


def score(workers=10):
    verify_freeze(); assert not (HERE / 'score29-started.json').exists()
    assert not git('status', '--porcelain', '--', *[str(HERE / n) for n in FILES + RECEIPTS], str(HERE / 'freeze29.json')), 'commit the freeze first'
    atomic(HERE / 'score29-started.json', dict(head=git('rev-parse', 'HEAD'), utc=time.time())); CACHE.mkdir(parents=True, exist_ok=True); ix = {}
    with ProcessPoolExecutor(workers) as pool:
        for f in as_completed([pool.submit(worker, c.id) for c in REG.values()]): ix.update(f.result()); print('scored', len(ix), flush=True)
    atomic(HERE / 'ledger-index29.json', dict(sorted(ix.items()))); verify_freeze()


if __name__ == '__main__':
    {'parity': parity, 'calibrate': calibrate, 'counts': counts, 'prepare': prepare, 'score': score}[sys.argv[1]]()
