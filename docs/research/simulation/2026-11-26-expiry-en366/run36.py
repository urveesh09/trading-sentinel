"""Round-36 offline harness: parity -> tests -> counts -> committed freeze -> one score.

Commands (from this folder, with the research venv, -B):
  run36.py parity | counts [workers] | prepare | score [workers]
Nothing here prints a monetary total before the score; counts are activity only.
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
import hashlib, sys, time, importlib.metadata
import numpy as np
import round36 as R
import families36 as F
import labels36 as L
import hooks36 as H
import sources36 as S
import specs36 as SP

P = R.P; REG = F.REG; HERE = R.HERE; CACHE = HERE / '_local/score36'
R35run = None
FILES = ['IMPL36.md', 'round36.py', 'actions36.py', 'labels36.py', 'hooks36.py', 'dataset36.py', 'heldstate36.py',
         'forecast36.py', 'specs36.py', 'families36.py', 'sources36.py', 'run36.py', 'test36.py', 'diagnostics36.py', 'stress36.py',
         'verify36.py', 'evaluate36.py', 'report36.py', 'EVAL36.md', 'stage_docs36.py']
V0 = 'EN368:0004'


def r35():
    global R35run
    if R35run is None:
        import run35 as Z; R35run = Z
    return R35run


# ------------------------------------------------------------------ settings and proxies
def proxy(c):
    """The round-34/35 Config whose scope/mechanism context the engine call uses."""
    f, x = c.family, c.x
    if c.kind == 'REFERENCE' or c.id.startswith('CAL36:'):
        ref = x['ref']; return P.REG[ref] if ref in P.REG else r35().F.proxy(r35().F.REG[ref])
    if f == 380:
        if x['bundle'] == 'B_PLUS_V0': return P.REG['EN356:0001']
        return r35().F.proxy(r35().F.REG['EN364:0003'])
    if c.context in ('REF34:B', 'REF34:MG'): return P.REG[c.context]
    return P.REG['EN344:0004']


def manage_of(c):
    f, x = c.family, dict(c.x)
    if f == 375: return dict(kind='WINNER', **x)
    if f == 376: return dict(kind='RUNNER', **x)
    if f == 377: return dict(kind='INVALID', **x)
    if f == 378: return dict(kind='ADD', **x)
    return None


def settings(c, native=False, controller='PRIMARY'):
    if c.kind == 'REFERENCE' or c.id.startswith('CAL36:'):
        ref = c.x['ref']
        s = deepcopy(P.F.settings(P.REG[ref], native)) if ref in P.REG else deepcopy(r35().F.settings(r35().F.REG[ref], native))
        return s
    f, x = c.family, c.x
    if f == 380 and x['bundle'] == 'S15_MG05_PLUS_V0':
        s = deepcopy(r35().F.settings(r35().F.REG['EN364:0003'], native))
        s['r35']['x'] = dict(aux_fast=dict(arm=.5, giveback=0.)); s['r35']['id'] = c.id
    elif f == 380:
        s = deepcopy(P.F.settings(P.REG['EN356:0001'], native))
    elif c.context in ('REF34:B', 'REF34:MG'):
        s = deepcopy(P.F.settings(P.REG[c.context], native))
        if f == 378: s.pop('r25', None); (s.get('r29') or {}).pop('add29', None); (s.get('r32') or {}).update(add=False) if s.get('r32') else None
    else:
        _, s = L.base_settings()
        if native: s = deepcopy(P.F.settings(P.REG['EN344:0004'], True)); s.update(campaign_limit24=2, add=False); s['r34'] = dict(s['r34'], parent_attempt_limit=2)
    s['r36'] = dict(id=c.id, family=f, x=deepcopy(x), context=c.context, controller=controller)
    m = manage_of(c)
    if m: s['r36']['manage'] = m
    if f == 380:
        s['r36']['bundle'] = dict(quota=x.get('quota', 'PARENT_RESERVED'), risk=x.get('risk', 'FIXED2500'), idle=x.get('control') == 'IDLE_SLEEVE',
                                  v0=x.get('control') != 'NO_V0' and x['bundle'] == 'B_PLUS_V0')
    if f == 373: s['initial_cap'] = x['initial_cap']
    if x.get('control') == 'LARGER_INITIAL': s['initial_cap'] = 5000
    if x.get('one_lot'): s['initial_lots20'] = 'ONE'
    if x.get('control') == 'CONSTANT_QTY': s['initial_lots20'] = 'ONE'
    return s


# ------------------------------------------------------------------ plan maps
def uses_v0_source(c):
    return c.kind != 'REFERENCE' and not c.id.startswith('CAL36:') and c.context not in ('REF34:B', 'REF34:MG') and c.family != 380


def compose(t, c, s, cap, prev):
    f, x = c.family, c.x
    if uses_v0_source(c):
        pm = S.planmap(t, c, s, cap)
        if f == 379 and x.get('control') == 'FLAT_MATCHED':      # identical V0 admissions, flat cap
            pm = {i: dict(p, cap36=float(S.CASH['flat_cap'])) for i, p in pm.items()} if S.CASH.get('flat_cap') else {}
        elif f == 379 and x.get('control') not in ('FIXED2500', 'CONSTANT_QTY'):
            pm = S.kelly_map(t, c, pm, S.CASH.get('cash', 30000.))
        return pm
    if f == 380:
        if x['bundle'] == 'S15_MG05_PLUS_V0':
            return prev(t, proxy(c), s, cap)                        # V0 stream: no native positive action (IMPL36 Amendment A)
        parent = prev(t, P.REG['REF34:B'], P.F.settings(P.REG['REF34:B'], getattr(t, 'native32', False)), cap)
        out = {i: dict(p, role34='P') for i, p in parent.items()}
        b = s['r36']['bundle']
        if b['v0']:
            aux = S.planmap(t, REG[V0], s, cap)
            if b['risk'] == 'EN379_0004': aux = S.kelly_map(t, REG['EN379:0004'], aux, S.CASH.get('cash', 30000.))
            for i, p in aux.items():
                p = dict(p, role34='A', aux_source34='V0')
                if i in out: out[i] = dict(out[i], candidates34=[p])
                else: out[i] = p
        return out
    return prev(t, c if c.kind == 'REFERENCE' else proxy(c), s, cap)


def engine_run(t, c, s, scenario='adverse', cash=30000, budget=None, **kw):
    """One engine day for round-36 case c (hooks35 inert unless r35; hooks36 installed)."""
    H35 = r35().H
    with H35.install():
        prev = P.S.planmap
        def pm(tt, cc, ss, cap): return compose(tt, c, ss, cap, prev)
        with H.install(pm):
            S.CASH['cash'] = float(cash)
            return P.engine_run(t, proxy(c), s, scenario, cash, budget, **kw)


def day(t, c, scenario='adverse', cash=30000, budget=None, **kw):
    s = settings(c, getattr(t, 'native32', False))
    return R.OLD29.P18.trim(engine_run(t, c, s, scenario, cash, budget, **kw))


@contextmanager
def authorized(s):
    """AUTHORIZED10: the PROTECTED formula with a 20,000 floor (research controller, EN379/380)."""
    old = R.OLD29.allowance
    def allowance(ss, cash, drawdown, st):
        if (ss.get('r36') or {}).get('controller') != 'AUTHORIZED10': return old(ss, cash, drawdown, st)
        start = R.E.R.paise(30000)
        st['peak_cash'] = cash if st['peak_cash'] is None else max(st['peak_cash'], cash)
        target = R.E.R.paise(20000) + int(.25 * max(0, st['peak_cash'] - start))
        st['floor'] = target if st['floor'] is None else max(st['floor'], target)
        d = max(0, int(min(R.E.R.paise(10000), cash // 3, int(max(0, cash - st['floor'])))))
        return d, round(d / R.E.R.paise(10000), 6)
    R.OLD29.allowance = allowance
    try: yield
    finally: R.OLD29.allowance = old


def score_one(book, c, controller='PRIMARY'):
    native = bool(book and getattr(book[0], 'native32', False))
    s = settings(c, native, controller)
    ctl = 'LEGACY' if controller == 'LEGACY' else 'PRIMARY'
    if c.kind == 'REFERENCE':
        with H.install():
            if c.x['round'] == 35: return r35().score_one(book, r35().F.REG[c.id], ctl)
            return P.score_one(book, P.REG[c.id], ctl)
    q = P.R.Q32; old = q.engine_run, q.F.settings, q.F.native_settings
    q.engine_run = lambda t, cc, ss, *a, **kw: engine_run(t, c, ss, *a, **kw)
    q.F.settings = lambda unused: deepcopy(s); q.F.native_settings = lambda unused: deepcopy(s)
    try:
        with authorized(s):
            out = q.score_one(book, proxy(c), ctl)
        eff = deepcopy(s)
        if ctl == 'LEGACY': eff['risk21'] = None; (eff.get('r29') or {}).pop('risk29', None)
        out['effective36'] = R.clean(eff)
        return out
    finally: q.engine_run, q.F.settings, q.F.native_settings = old


# ------------------------------------------------------------------ books and jobs
def calendar_book(u, b):
    dates = [t.day for t in b]; return b[40:] if len(dates) > 40 else []


def jobs(c):
    if c.kind == 'DIAGNOSTIC': return
    if 'MINUTE' in c.lanes:
        for u, b in R.minute_books().items():
            if c.kind == 'REFERENCE':
                if not P.F.minute_supported(P.REG[c.id]) if c.id in P.REG else not r35().F.minute_supported(r35().F.REG[c.id]): continue
            yield 'MINUTE', u, (calendar_book(u, b) if c.calendar == 'COMMON' else b)
    if 'SECOND' in c.lanes:
        for u, b in R.native_books().items(): yield 'SECOND', u, b


def load_heads():
    for name, spec in SP.specs().items():
        if spec['kind'] == 'head':
            for u in ('NIFTY', 'SENSEX'): H.HEADS[(name, u)] = SP.get(name, u)


def controllers(c):
    if c.kind == 'REFERENCE':
        if c.x['round'] == 35: return tuple(r35().F.controllers(r35().F.REG[c.id]))
        return tuple(P.F.controllers(P.REG[c.id]))      # the round-34 registry lives on run34 (P.REG)
    return c.controllers


def key(cid, lane, u, ctl): return '|'.join((cid, lane, u, ctl))


def archived(c):
    """Archived ledger index of a reference (round 34 or 35)."""
    if c.x['round'] == 35: return r35().HERE / 'ledger-index35.json', r35().CACHE
    return P.HERE / 'ledger-index34.json', P.CACHE


def parity():
    """Every archived key of every reference reproduced by dict equality under hooks36."""
    rows = []; src = {n: R.sha(HERE / n) for n in FILES if (HERE / n).exists()}
    for c in REG.values():
        if c.kind != 'REFERENCE': continue
        ix_path, folder = archived(c); ix = R.read(ix_path)
        for k, v in ix.items():
            cid, lane, u, ctl = k.split('|')
            if cid != c.id: continue
            book = R.minute_books()[u] if lane == 'MINUTE' else R.native_books()[u]
            old = R.read(folder / v['file']); new = R.clean(score_one(book, c, ctl))
            assert new == old, ('parity', k)
            rows.append(dict(key=k, sha256=v['sha256'])); print('parity', k, flush=True)
    assert src == {n: R.sha(HERE / n) for n in FILES if (HERE / n).exists()}, 'source changed during parity'
    R.atomic(HERE / 'parity36.json', dict(status='PASS', books=len(rows), rows=rows, source=src))


def count_worker(cid):
    load_heads(); c = REG[cid]; rows = {}
    for lane, u, b in jobs(c):
        n = Counter(); shape = hashlib.sha256()
        for t in b:
            d = day(t, c)
            n['days'] += 1; n['campaigns'] += len(d['groups']); n['orders'] += len(d['bank']['events'])
            n['funded_days'] += bool(d['groups'])
            n.update('TRACE:' + e['event'] for e in d['trace'] if e['event'].endswith('36') or 'INTENT' in e['event'])
            n.update('EXIT:' + (e.get('reason') or '') for e in d['bank']['events'] if e['side'] == 'SELL')
            shape.update(str([(e['side'], e['i'], e['pid'], e['lots']) for e in d['bank']['events']]).encode())
        rows[lane + '|' + u] = dict(n, shape_hash=shape.hexdigest())
    return cid, rows


def counts(workers=1):
    assert not (HERE / 'freeze36.json').exists(); src = {n: R.sha(HERE / n) for n in FILES}; out = {}
    ids = [c.id for c in REG.values() if c.kind in ('CELL', 'CONTROL')]
    with ProcessPoolExecutor(workers) as ex:
        for cid, rows in ex.map(count_worker, ids):
            out[cid] = rows; print('counts36', cid, {k: (v['campaigns'], v['funded_days']) for k, v in rows.items()}, flush=True)
    assert src == {n: R.sha(HERE / n) for n in FILES}
    R.atomic(HERE / 'phase0-36.json', dict(status='PASS', financial_results_inspected=False, source=src, rows=out))


def inputs():
    """Hashes of every frozen input artifact (labels, dataset, held states, forecast specs)."""
    z = {}
    for folder in ('labels36', 'dataset36', 'held36', 'forecast36'):
        for p in sorted((HERE / '_local' / folder).glob('*')): z[f'{folder}/{p.name}'] = R.sha(p)
    return z


def prepare():
    assert not (HERE / 'freeze36.json').exists()
    for n in ('test36.json', 'parity36.json', 'phase0-36.json'): assert R.read(HERE / n)['status'] == 'PASS', n
    src = {n: R.sha(HERE / n) for n in FILES}; assert R.read(HERE / 'phase0-36.json')['source'] == src
    R.atomic(HERE / 'freeze36.json', R.clean(dict(
        source=src, receipts={n: R.sha(HERE / n) for n in ('test36.json', 'parity36.json', 'phase0-36.json')},
        inputs=inputs(), proposal={n: R.sha(R.PLAN / n) for n in ('grids36.json', 'CONTRACT36.md', 'FAMILIES36.md', 'PROTOCOL36.md')},
        cases=sorted(REG), settings={c.id: settings(c) for c in REG.values() if c.kind in ('CELL', 'CONTROL')},
        python=sys.version, packages={p: importlib.metadata.version(p) for p in ('numpy', 'scipy', 'scikit-learn')},
        prior_head=R.git('rev-parse', 'HEAD'),
        exposure='All minute and native history exposed. No round-36 monetary result computed or read.')))


def verify_freeze():
    z = R.read(HERE / 'freeze36.json')
    for n, h in dict(z['source'], **z['receipts']).items(): assert R.sha(HERE / n) == h, n
    assert z['inputs'] == inputs(), 'input artifacts changed'
    assert z['settings'] == R.clean({c.id: settings(c) for c in REG.values() if c.kind in ('CELL', 'CONTROL')})


def flat_cap(cell_ledger):
    """FLAT_MATCHED: mean funded initial reserve of the cell (independent ordinary sessions)."""
    res = []
    for d in cell_ledger['days']['ordinary']:
        for g in d['groups']:
            res.append(g['R'])
    return round(float(np.mean(res)), 2) if res else None


def worker(cid):
    load_heads(); c = REG[cid]; ix = {}
    for lane, u, b in jobs(c):
        for ctl in controllers(c):
            k = key(cid, lane, u, ctl); name = hashlib.sha256(k.encode()).hexdigest()[:24] + '.json.gz'
            if c.kind == 'REFERENCE':
                ixp, folder = archived(c); arch = R.read(ixp)[k]; src = folder / arch['file']
                (CACHE / name).write_bytes(src.read_bytes()); assert R.sha(CACHE / name) == arch['sha256']
                ix[k] = dict(file=name, sha256=arch['sha256'], origin='ARCHIVED_REUSED_BY_HASH'); continue
            if c.x.get('control') == 'FLAT_MATCHED':
                cell = REG[c.comparator]; base = R.clean(score_one(b, cell, ctl)); S.CASH['flat_cap'] = flat_cap(base)
            z = R.clean(score_one(b, c, ctl)); S.CASH.pop('flat_cap', None)
            R.atomic(CACHE / name, z); ix[k] = dict(file=name, sha256=R.sha(CACHE / name), origin='NEW36')
    return cid, ix


def score(workers=1):
    verify_freeze(); assert not (HERE / 'started36.json').exists(); z = R.read(HERE / 'freeze36.json')
    assert not R.git('status', '--porcelain', '--', *[str(HERE / n) for n in list(z['source']) + list(z['receipts']) + ['freeze36.json']])
    R.atomic(HERE / 'started36.json', dict(head=R.git('rev-parse', 'HEAD'), utc=time.time())); CACHE.mkdir(exist_ok=False); ix = {}
    ids = [c.id for c in REG.values() if c.kind != 'DIAGNOSTIC']
    with ProcessPoolExecutor(workers) as ex:
        for cid, items in ex.map(worker, ids):
            ix.update(items); R.atomic(HERE / '_local/checkpoint36.json', ix); print('scored', cid, flush=True)
    verify_freeze(); R.atomic(HERE / 'ledger-index36.json', ix); R.atomic(HERE / 'completed36.json', dict(status='PASS', files=len(ix)))


def rescore_to(k, out):
    """Fresh-process rerun hook for verify36: rescore one primary key and write it atomically."""
    load_heads(); cid, lane, u, ctl = k.split('|'); c = REG[cid]
    book = next(b for ln, uu, b in jobs(c) if ln == lane and uu == u)
    R.atomic(__import__('pathlib').Path(out), R.clean(score_one(book, c, ctl)))


if __name__ == '__main__':
    cmd = sys.argv[1]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    dict(parity=parity, counts=lambda: counts(w), prepare=prepare, score=lambda: score(w))[cmd]()
