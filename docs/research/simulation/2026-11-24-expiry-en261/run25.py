"""Round-25 orchestration: parity, counts-only phase zero, freeze, one score. Stages are explicit commands."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import contextmanager
import gzip, hashlib, json, sys, time, zipfile
import numpy as np
import round25 as V
import families25 as F
import entry25 as N
import exit25 as E
import hooks25 as H
HERE = V.HERE; CACHE = HERE / '_local/score25'; R24 = V.R24; D24 = V.D24; C = V.C24
read, atomic, sha, source_sha, clean, git = V.read, V.atomic, V.sha, V.source_sha, V.clean, V.git
FILES = ['PLAN25.md', 'round25.py', 'families25.py', 'exit25.py', 'entry25.py', 'hooks25.py', 'quote25.py', 'make_engine25.py',
         'engine25.py', 'run25.py', 'test25.py', 'verify25.py', 'stress25.py']
RECEIPTS = ['test25.json', 'parity25.json', 'phase0-25.json', 'calibration25.json']
ARCHIVE = V.PREV / '_local/ledgers24.zip'


def load():
    E.install()
    books = R24.load()
    if not N.CAL and (HERE / 'calibration25.json').exists(): N.CAL.update(read(HERE / 'calibration25.json')['probabilities'])
    return books


def natives():
    return [D24.load_native(u, d, allow_reserved=True) for u, d in F.NATIVE_DAYS]


def quote_mode(c):
    x = F.components(F.settings(c)).get(261)
    return None if x is None or x['mode'] == 'CANDLE' else x['mode']


@contextmanager
def quote_scope(t, c):
    mode = quote_mode(c)
    if mode is None: yield; return
    assert C.native(t) and t.und == 'NIFTY' and t.day == '2026-11-17', 'quote fidelity exists only for NIFTY 2026-11-17'
    import quote25 as Q, decisions24, inventory24
    Q.load(t); ref = {}
    H.QUOTE.update(book=Q.decision_book, walk=Q.book_walk, limits=Q._CACHE['limits'], st_ref=ref)
    saved = [(decisions24, 'bid', decisions24.bid)]
    decisions24.bid = Q.make_bid(ref)
    if mode == 'QUOTE': saved.append((inventory24, 'execute', inventory24.execute)); inventory24.execute = Q.make_execute(inventory24.execute)
    try: yield
    finally:
        for mod, k, v in reversed(saved): setattr(mod, k, v)
        H.QUOTE.clear()


def run_kw(t, c, kw):
    if C.native(t):
        kw['entry_delay'] = int(kw.get('entry_delay', 0)) + 2; kw['sell_delay'] = int(kw.get('sell_delay', 0)) + 2
        if kw.get('add_delay') is not None: kw['add_delay'] = int(kw['add_delay']) + 2
        x = F.components(F.settings(c)).get(261)
        if x: kw['entry_delay'] += int(x['arrival'])
    return kw


def engine_run(t, c, setting, sig, cid, *args, **kw):
    import engine25 as E25
    pm = dict(N.planmap(t, c)); kw = run_kw(t, c, kw)
    with quote_scope(t, c):
        if quote_mode(c):
            import quote25 as Q
            Q._CACHE['debit'].clear(); Q._CACHE['limits'].clear()
        with R24.native_scope(t):
            return E25.run(t, setting, sig, cid, *args, planmap=pm, **kw)


def score_one(book, c, protected=False, memo=None):
    """The frozen round-22 score/wallet contract with engine25 and the round-25 plan dispatcher."""
    import engine22 as E22
    s = F.settings(c)
    if protected: s = dict(s, risk21=dict(kind='PROTECTED', F0=22000, ratchet=.25))
    real = E22.run
    E22.run = lambda t, setting, sig, cid, *a, **kw: engine_run(t, c, setting, sig, cid, *a, **kw)
    try: return V.P22.score_one(book, c, memo=memo, setting=s, signature=json.dumps(s, sort_keys=True, default=str))
    finally: E22.run = real


# ------------------------------------------------------------------ archived round-24 records
_ZIP = {}


def archived(key):
    if 'ix' not in _ZIP:
        _ZIP['ix'] = read(V.PREV / 'ledger-index24.json'); _ZIP['z'] = zipfile.ZipFile(ARCHIVE)
    e = _ZIP['ix'][key]
    return json.loads(gzip.decompress(_ZIP['z'].read(e['file'])))


def native_keys(cid24):
    return [('SECOND_DEV|NIFTY|LEGACY', [0], False), ('SECOND_DEV|NIFTY|PROTECTED', [0], True),
            ('SECOND_EXPOSED|SENSEX|2026-11-19', [1], False), ('SECOND_EXPOSED|NIFTY|2026-11-23', [2], False),
            ('SECOND_COMBINED|BOTH|LEGACY', [0, 1, 2], False), ('SECOND_COMBINED|BOTH|PROTECTED', [0, 1, 2], True)]


def money(rec):
    """Money/ticket projection used for identity cells (marks and new bookkeeping excluded)."""
    def day(d):
        return (d['day'], d['net'], d['trades'], d['unresolved'],
                tuple((e['side'], e.get('i'), e.get('decision_i'), e.get('j'), e['lots'], e['price'], e['fees']) for e in d['bank']['events']))
    out = {sc: [day(d) for d in ds] for sc, ds in rec['days'].items()}
    out['wallet'] = {sc: (w['P'], w['swept'], w['liq_dd'], w['halted']) for sc, w in rec['wallet'].items()}
    for arm in ('entry_plus1', 'sell_plus1'): out[arm] = [day(d) for d in rec[arm]]
    return out


def parity():
    books = load(); nat = natives(); reg = {c.id: c for c in F.registry()}; ix = read(V.PREV / 'ledger-index24.json'); rows = []
    for name in ('B', 'B8', 'P21', 'NO_ADD', 'NATIVE', 'TL60', 'S60', 'E246'):
        c = reg['REF25:' + name]; cid24 = F.BASE24[name]
        for key, days, prot in native_keys(cid24):
            k = cid24 + '|' + key
            if k not in ix: continue
            a = clean(score_one([nat[d] for d in days], c, protected=prot)); b = archived(k); eq = a == b
            rows.append(dict(config=c.id, archived=k, equal=eq)); print('parity', k, eq, flush=True); assert eq, k
        for u in ('NIFTY', 'SENSEX', 'BOTH'):
            for prot in (False, True):
                k = cid24 + '|MINUTE|' + u + ('|PROTECTED' if prot else '|LEGACY')
                if k not in ix: continue
                a = clean(score_one(books[u], c, protected=prot)); b = archived(k); eq = a == b
                rows.append(dict(config=c.id, archived=k, equal=eq)); print('parity', k, eq, flush=True); assert eq, k
    # Identity cells: same money and tickets as their base (new bookkeeping may differ).
    ident = [(F.find(262, dict(anchor='FILL', uplift=.10)) + '@B', 'REF25:B'),
             (F.find(263, dict(persist=0, buffer=0.)) + '@B', 'REF25:B'),
             ('EN265:C:JOINT:renew8_hurdle0.0@B', 'REF25:B'),
             (F.find(270, dict(A=False, B=False, C=False)) + '@B', 'REF25:B'),
             (F.find(261, dict(mode='CANDLE', arrival=0)) + '@B', 'REF25:B'),
             ('EN269:C:OLD_STATE:policySTORED_MATCH_ttl180@S60', 'REF25:S60')]
    for base in ('NO_ADD', 'TL60'):
        ident += [(F.find(262, dict(anchor='FILL', uplift=.10)) + '@' + base, 'REF25:' + base),
                  (f'EN265:C:JOINT:renew8_hurdle0.0@{base}', 'REF25:' + base)]
    for cid, ref in ident:
        c, r = reg[cid], reg[ref]
        cohorts = [('NATIVE', nat)] if c.base == 'B' else []
        cohorts += [('MINUTE_NIFTY', books['NIFTY']), ('MINUTE_SENSEX', books['SENSEX'])] if c.base != 'B' or c.family in (262, 265) else []
        for label, book in cohorts:
            if c.family in (261, 263, 270) and label != 'NATIVE': continue
            a = money(clean(score_one(book, c))); b = money(clean(score_one(book, r))); eq = a == b
            rows.append(dict(config=cid, identity_of=ref, cohort=label, equal=eq)); print('identity', cid, label, eq, flush=True); assert eq, (cid, label)
    atomic(HERE / 'parity25.json', dict(status='PASS', records=len(rows), rows=rows))


# ------------------------------------------------------------------ phase zero (counts only)
def path_of(z):
    return [(e['side'], e.get('decision_i'), e.get('j'), e['lots']) for e in z['bank']['events']]


def campaigns(z):
    out = []
    for g in z['groups']:
        sells = [e for e in z['bank']['events'] if e['side'] == 'SELL' and e.get('gid') == g['id']]
        out.append((g['positions'][0]['decision_i'], g['positions'][0]['j'], tuple(p['lots'] for p in g['positions']), max([e['i'] for e in sells], default=None)))
    return out


def day(t, c):
    import engine22 as E22
    return V.P18.trim(engine_run(t, c, F.settings(c), F.signature(c), c.id, 'adverse', 30000, 10000))


def calibrate():
    """Counts only: veto share of each (W, band) INDEX_ONLY-fallback cell on the master stream."""
    load(); nat = natives(); out = {}; rows = {}
    for W in (5, 15, 30):
        for b in (0., .25):
            c = next(c for c in F.registry() if c.id == F.find(267, dict(W=W, band=b, fallback='INDEX_ONLY')) + '@B')
            kept = sum(len(N.planmap(t, c)) for t in nat); total = sum(len(N.base_plans(t, 'B')) for t in nat)
            out[f'{W}|{b}'] = 1 - kept / total if total else None; rows[f'{W}|{b}'] = dict(kept=kept, master=total)
    N.CAL.clear(); N.CAL.update({'267': out})
    atomic(HERE / 'calibration25.json', dict(status='PASS', financial_results_inspected=False, probabilities={'267': out}, counts=rows,
           method='Activity-matched random veto share = vetoed fraction of the matching INDEX_ONLY-fallback cell on the three native master streams. Counts only.'))
    print('calibration', out, flush=True)


def cohorts_of(c, books, nat):
    out = []
    if F.runnable(c, 'NATIVE'):
        days = [0] if quote_mode(c) else [0, 1, 2]
        out.append(('NATIVE', [nat[d] for d in days]))
    for u in ('NIFTY', 'SENSEX'):
        if F.runnable(c, 'MINUTE_' + u): out.append(('MINUTE_' + u, books[u]))
    return out


_BASE = {}


def counts_of(cid):
    """Counts only (no money) for one configuration on each runnable cohort."""
    books = load(); nat = natives(); reg = {c.id: c for c in F.registry()}; c = reg[cid]; out = {}
    for label, book in cohorts_of(c, books, nat):
        tot = dict(plans=0, campaigns=0, buys=0, sells=0, changed_vs_base=0, retries=0, failed_intents=0, quote_resized=0, quote_unavailable=0)
        mech = {}; paths = []; changed_days = set(); ref = reg['REF25:' + c.base]
        for t in book:
            tot['plans'] += len(N.planmap(t, c)); z = day(t, c)
            tot['campaigns'] += len(z['groups']); tot['buys'] += sum(e['side'] == 'BUY' for e in z['bank']['events'])
            tot['sells'] += sum(e['side'] == 'SELL' for e in z['bank']['events'])
            for g in z['groups']:
                for p in g['positions']:
                    for m in p.get('mech25', []): mech[m['kind']] = mech.get(m['kind'], 0) + 1
            for dg in z.get('diag25', []):
                k = dg['kind']; tot['retries'] += k == 'RETRY25'; tot['failed_intents'] += k == 'FAILED_INTENT25'
                tot['quote_resized'] += k == 'QUOTE_RESIZED25'; tot['quote_unavailable'] += k == 'QUOTE_UNAVAILABLE25'
            key = (ref.id, label, t.und, t.day)
            if key not in _BASE: _BASE[key] = campaigns(day(t, ref))
            mine = campaigns(z); base = _BASE[key]
            ch = max(len(set(mine) - set(base)), len(set(base) - set(mine)))
            tot['changed_vs_base'] += ch
            if ch: changed_days.add(t.day)
            paths.append(path_of(z))
        out[c.id + '|' + label] = dict(**tot, mechanisms=mech, changed_days=len(changed_days),
                                       path_hash=hashlib.sha256(json.dumps(paths).encode()).hexdigest(), status='COUNTS_ONLY')
    return out


def phase0(workers=4):
    if not (HERE / 'calibration25.json').exists(): calibrate()
    version = {n: source_sha(HERE / n) for n in FILES if (HERE / n).exists()}
    reg = F.registry(); counts = {}
    with ProcessPoolExecutor(workers) as ex:
        fut = {ex.submit(counts_of, c.id): c.id for c in reg}
        for k, f in enumerate(as_completed(fut), 1):
            counts.update(f.result())
            if k % 40 == 0: print('counted', k, 'of', len(reg), flush=True)
    # EN270 eligibility: each central component must change >= 5 campaigns across the 3 native expiries.
    centr = {'A': F.find(262, F.CENTRAL270['A']) + '@B', 'B': F.find(263, F.CENTRAL270['B']) + '@B', 'C': F.find(267, F.CENTRAL270['C']) + '@B'}
    elig = {k: counts[v + '|NATIVE']['changed_vs_base'] for k, v in centr.items()}
    en270 = dict(components=centr, changed=elig, floor=5, eligible=all(v >= 5 for v in elig.values()))
    # Aliases: identical paths within a cohort.
    alias = {}
    seen = {}
    for k, v in counts.items():
        cid, label = k.split('|'); h = (label, v['path_hash'])
        if h in seen: alias[k] = seen[h]
        else: seen[h] = k
    text = json.dumps(counts)
    assert all(w not in text for w in ('"net"', '"price"', '"cash"', '"fees"')), 'phase zero must stay money-free'
    assert version == {n: source_sha(HERE / n) for n in FILES if (HERE / n).exists()}, 'source changed during counts'
    atomic(HERE / 'phase0-25.json', dict(status='PASS', financial_results_inspected=False, source=version, counts=counts, en270=en270, aliases=alias))
    print('phase0 complete; EN270', en270, flush=True)


# ------------------------------------------------------------------ freeze / score
def sources():
    return {**{n: HERE / n for n in FILES}, 'round24/freeze': V.PREV / 'freeze24.json', 'round24/engine24': V.PREV / 'engine24.py',
            'round24/signals24': V.PREV / 'signals24.py', 'proposal': V.PROPOSAL / 'FAMILIES_EN261_EN273.md'}


def prepare():
    assert not (HERE / 'score25-started.json').exists() and not (HERE / 'freeze25.json').exists()
    R24.verify_freeze()
    for n in RECEIPTS: assert read(HERE / n).get('status') == 'PASS', n
    import quote25 as Q, depth24b as DB
    f = dict(files={k: source_sha(p) for k, p in sources().items()}, receipts={n: source_sha(HERE / n) for n in RECEIPTS},
             registry=[F.bind(c) for c in F.registry()], effective={c.id: F.settings(c) for c in F.registry()},
             native=D24.binding(), quote_cache=dict(path=str(DB.cache_path()), sha256=sha(DB.cache_path())),
             archive24=dict(zip=str(ARCHIVE), sha256=read(V.PREV / 'archive24.json')['sha256']),
             prior_head=git('rev-parse', 'HEAD'), python=sys.version, numpy=np.__version__,
             exposure='All 197/63 minute sessions and the three native dates are exposed development; nothing here is a holdout.')
    atomic(HERE / 'freeze25.json', clean(f)); print('FROZEN', len(f['registry']), 'configurations', flush=True)


def verify_freeze():
    f = read(HERE / 'freeze25.json')
    for k, p in sources().items(): assert source_sha(p) == f['files'][k], k
    for n, h in f['receipts'].items(): assert source_sha(HERE / n) == h, n
    assert clean([F.bind(c) for c in F.registry()]) == f['registry']
    assert sha(D24.DB) == f['native']['sha256']


def save_record(key, a, index):
    name = hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz'; atomic(CACHE / name, clean(a)); index[key] = dict(file=name, sha256=sha(CACHE / name))


def eligible270():
    return read(HERE / 'phase0-25.json')['en270']['eligible']


def worker(cid):
    c = next(c for c in F.registry() if c.id == cid); books = load(); nat = natives(); index = {}
    if c.family == 270 and not eligible270(): return index
    if F.runnable(c, 'NATIVE'):
        memo = {}
        days = [0] if quote_mode(c) else [0, 1, 2]
        for d in days:
            t = nat[d]; save_record(f'{c.id}|NATIVE_DAY|{t.und}|{t.day}', score_one([t], c, memo=memo), index)
        if len(days) == 3:
            for prot in (False, True):
                save_record(f'{c.id}|NATIVE_COMBINED|BOTH|' + ('PROTECTED' if prot else 'LEGACY'), score_one(nat, c, protected=prot, memo={} if prot else memo), index)
    for u in ('NIFTY', 'SENSEX', 'BOTH'):
        if not F.runnable(c, 'MINUTE_NIFTY'): break
        for prot in (False, True):
            memo = {}
            save_record(f'{c.id}|MINUTE|{u}|' + ('PROTECTED' if prot else 'LEGACY'), score_one(books[u], c, protected=prot, memo=memo), index)
    return index


def score(workers=4):
    verify_freeze(); assert not git('status', '--porcelain', '--', *[str(HERE / n) for n in FILES + RECEIPTS], str(HERE / 'freeze25.json'))
    assert not (HERE / 'score25-started.json').exists(), 'one score only; retain failures and correct under a new version'
    atomic(HERE / 'score25-started.json', dict(head=git('rev-parse', 'HEAD'), utc=time.time()))
    CACHE.mkdir(parents=True, exist_ok=True); reg = F.registry(); index = {}; status = {}
    for c in reg:
        for label in ('NATIVE', 'MINUTE_NIFTY', 'MINUTE_SENSEX'): status[c.id + '|' + label] = F.availability(c, label)
        if c.family == 270 and not eligible270(): status[c.id + '|NATIVE'] = 'INELIGIBLE_SUPPORT_FLOOR'
        if quote_mode(c): status[c.id + '|NATIVE_OTHER_DAYS'] = 'QUOTE_UNAVAILABLE'
    jobs = [c.id for c in reg]
    with ProcessPoolExecutor(workers) as ex:
        fut = {ex.submit(worker, cid): cid for cid in jobs}
        for k, f in enumerate(as_completed(fut), 1):
            index.update(f.result())
            if k % 25 == 0: print('scored', k, 'of', len(jobs), flush=True)
    atomic(HERE / 'ledger-index25.json', index); atomic(HERE / 'unavailable25.json', status)
    verify_freeze(); print('COMPLETE records', len(index), flush=True)


if __name__ == '__main__':
    cmd = sys.argv[1]
    {'parity': parity, 'calibrate': calibrate, 'phase0': phase0, 'prepare': prepare,
     'score': lambda: score(int(sys.argv[2]) if len(sys.argv) > 2 else 4)}[cmd]()
