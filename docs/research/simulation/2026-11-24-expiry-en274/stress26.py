"""Fixed minute stress panel for each pre-registered central cell and its comparator (registered before the score)."""
import json
import round26 as V
import run26 as Q
import families26 as F
HERE = V.HERE
SCENARIOS = [('entry', 1), ('entry', 2), ('sell', 1), ('participation', .1), ('spread', 1.), ('spread', 2.)]


def one(t, c, kind, v):
    kw = {}
    if kind == 'entry': kw['entry_delay'] = v
    if kind == 'sell': kw['sell_delay'] = v
    if kind == 'participation': kw['participation_override'] = v
    old = getattr(t, 'spread_stress24', 0)
    if kind == 'spread': t.spread_stress24 = v
    try: z = Q.day(t, c, **kw)
    finally: t.spread_stress24 = old
    return z['net'], z['trades']


def main():
    Q.verify_freeze(); assert not (HERE / 'stress26.json').exists()
    books = Q.load(); r = Q.reg(); rows = []
    for n, x in F.CENTRAL.items():
        c = r[F.find(n, x)]; b = r[F.comparator(c)]
        for kind, v in SCENARIOS:
            for u in ('NIFTY', 'SENSEX'):
                A = [one(t, c, kind, v) for t in books[u]]; B = [one(t, b, kind, v) for t in books[u]]
                rows.append(dict(config=c.id, base=b.id, cohort=u, kind=kind, value=v, cell=round(sum(a for a, _ in A), 2),
                                 ref=round(sum(a for a, _ in B), 2), paired=round(sum(a for a, _ in A) - sum(a for a, _ in B), 2),
                                 y2026=round(sum(a[0] - z[0] for t, a, z in zip(books[u], A, B) if t.day >= '2026'), 2)))
        print('stress', c.id, flush=True)
    Q.atomic(HERE / 'stress26.json', dict(status='PASS', rows=rows))


if __name__ == '__main__': main()
