"""Declared stress panel (run once, after the score) and the physical ledger archive/restore.
Never selects a parameter or changes a scored ledger."""
from contextlib import contextmanager
import zipfile
import run29 as Q
import families29 as F
import test29 as T
E = Q.E
MODES = [('entry', 1), ('entry', 2), ('sell', 1), ('joint', 1), ('spread', 1), ('spread', 2), ('participation', .10), ('noexit', 1)]


@contextmanager
def noexit(enabled):
    import inventory24 as I
    old = I.execute
    if enabled: I.execute = lambda t, i, j, side, *a, **kw: (0, None) if side == 'SELL' else old(t, i, j, side, *a, **kw)
    try: yield
    finally: I.execute = old


def total(book, c, mode, v):
    s = F.settings(c); out = dict(net=0., unresolved=0, campaigns=0)
    for t in book:
        kw = {}
        if mode in ('entry', 'joint'): kw['entry_delay'] = v
        if mode in ('sell', 'joint'): kw['sell_delay'] = v
        if mode == 'participation': kw['participation_override'] = v
        ss = dict(s, spread27=v) if mode == 'spread' else s
        with noexit(mode == 'noexit'):
            z = Q.engine_run(t, c, ss, F.signature(c), c.id, 'adverse', 30000, Q.budget0(s), **kw)
        out['net'] += z['net']; out['unresolved'] += z['unresolved']; out['campaigns'] += len(z['groups'])
    out['net'] = round(out['net'], 2); return out


def main():
    Q.verify_freeze(); assert not (Q.HERE / 'stress29.json').exists(); books = Q.load(); rows = []; restarts = []
    for n in sorted(T.CENTRAL):
        c = T.central(n); ref = Q.REG[Q.comparator(c)]
        for a in (c, ref):
            for und in [u for u in F.cohorts(a) if u != 'BOTH']:
                for mode, v in MODES:
                    rows.append(dict(family=n, config=a.id, cohort=und, mode=mode, value=v, **total(books[und], a, mode, v)))
        ix = Q.read(Q.HERE / 'ledger-index29.json'); r = Q.read(Q.CACHE / ix[Q.keyname(c.id, 'NIFTY')]['file'])
        for d in [d for d in r['days']['adverse'] if d['groups']][:6]:
            t = next(t for t in books['NIFTY'] if t.day == d['day']); s = F.settings(c); b = Q.budget0(s)
            full = Q.engine_run(t, c, s, F.signature(c), c.id, 'adverse', 30000, b)
            for k in sorted({e['i'] + 1 for e in d['trace']}):
                a = Q.engine_run(t, c, s, F.signature(c), c.id, 'adverse', 30000, b, stop_at=k)
                z = Q.engine_run(t, c, s, F.signature(c), c.id, 'adverse', 30000, b, state=E.decode(E.encode(a['state'])))
                assert E.encode(z) == E.encode(full); restarts.append(dict(config=c.id, day=t.day, after_index=k, exact=True))
        print('stress', c.id, flush=True)
    Q.atomic(Q.HERE / 'stress29.json', dict(status='PASS', rows=rows, restarts=len(restarts), restart_rows=restarts,
             limits='Independent adverse sessions. Minute delays are whole minutes. No-exit keeps premium at full possible loss. '
                    'Spread stress acts through round 27 execution scope.'))
    ix = Q.read(Q.HERE / 'ledger-index29.json'); files = {v['file']: v['sha256'] for v in ix.values()}
    p = Q.HERE / '_local/ledgers29.zip'; out = Q.HERE / '_local/restore29'
    assert not p.exists() and not out.exists(); out.mkdir()
    with zipfile.ZipFile(p, 'w', compression=zipfile.ZIP_STORED) as z:
        for name, h in files.items(): assert Q.sha(Q.CACHE / name) == h; z.write(Q.CACHE / name, name)
    with zipfile.ZipFile(p) as z:
        for name, h in files.items():
            t = out / name; t.write_bytes(z.read(name)); assert Q.sha(t) == h
    Q.atomic(Q.HERE / 'archive29.json', dict(status='PASS', files=len(files), sha256=Q.sha(p), bytes=p.stat().st_size, all_restored=True))
    print('STRESS29 PASS', len(rows), 'restarts', len(restarts), 'archive', len(files))


if __name__ == '__main__': main()
