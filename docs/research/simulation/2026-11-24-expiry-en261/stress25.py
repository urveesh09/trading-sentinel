"""Fixed execution stress panel (registered before the score; run once after it). Candidate and its base are
always replayed under the same scenario; changed exposure (orders no longer affordable/fillable) is reported.
This is falsification on exposed sessions, not extra chances to choose a lucky delay."""
from contextlib import contextmanager
import json, sys
import numpy as np
import round25 as V
import run25 as Q
import families25 as F
HERE = V.HERE; L4 = V.L4

NATIVE_CENTRAL = {262: dict(anchor='DECISION', uplift=.10), 263: dict(persist=2, buffer=.5), 264: dict(k=1., persist=5),
                  265: dict(renew=4, hurdle=.5), 266: dict(k=.5, cap=.04), 267: dict(W=5, band=.25, fallback='INDEX_OPTIONS'),
                  268: dict(life=15, reprice='WITHIN_CAP'), 271: dict(retain=.5, when='ONLY_AFTER_DAMAGE'),
                  272: dict(W=60, thr=2.), 273: dict(arm=.25, confirm='GAIN_ONLY')}
MINUTE_CENTRAL = [(262, 'NO_ADD', dict(anchor='DECISION', uplift=.10)), (265, 'TL60', dict(renew=4, hurdle=.5)),
                  (266, 'NO_ADD', dict(k=.5, cap=.04)), (271, 'NO_ADD', dict(retain=.5, when='ONLY_AFTER_DAMAGE')),
                  (269, 'S60', dict(policy='STORED_MATCH', ttl=180))]
NATIVE_SCENARIOS = ([('entry', s) for s in (1, 2, 5, 10, 15, 30, 60)] + [('sell', s) for s in (1, 2, 5, 10)] +
                    [('participation', p) for p in (.1, .05)] + [('spread', k) for k in (.5, 1., 2.)] +
                    [('markup', m) for m in (.01, .02, .04, .08)])
MINUTE_SCENARIOS = [('entry', 1), ('entry', 2), ('sell', 1), ('participation', .1), ('spread', 1.)]


@contextmanager
def markup(m):
    import inventory24 as I
    real = I.execute
    def execute(t, i, j, side, scenario, want, used, participation=.2, ticks=0):
        n, px = real(t, i, j, side, scenario, want, used, participation, ticks)
        if n and side == 'BUY': px = L4.E.up(px * (1 + m))
        return n, px
    I.execute = execute
    try: yield
    finally: I.execute = real


def run(t, c, kind, v):
    kw = {}
    if kind == 'entry': kw['entry_delay'] = v
    if kind == 'sell': kw['sell_delay'] = v
    if kind == 'participation': kw['participation_override'] = v
    old = getattr(t, 'spread_stress24', 0)
    if kind == 'spread': t.spread_stress24 = v
    try:
        if kind == 'markup':
            with markup(v): z = V.P18.trim(Q.engine_run(t, c, F.settings(c), F.signature(c), c.id, 'adverse', 30000, 10000))
        else: z = V.P18.trim(Q.engine_run(t, c, F.settings(c), F.signature(c), c.id, 'adverse', 30000, 10000, **kw))
    finally: t.spread_stress24 = old
    return dict(net=z['net'], trades=z['trades'], buys=sum(e['side'] == 'BUY' for e in z['bank']['events']), unresolved=z['unresolved'])


def main():
    Q.verify_freeze(); assert not (HERE / 'stress25.json').exists()
    books = Q.load(); nat = Q.natives(); reg = {c.id: c for c in F.registry()}; rows = []
    for f, x in NATIVE_CENTRAL.items():
        c = reg[F.find(f, x) + '@B']; b = reg['REF25:B']
        for kind, v in NATIVE_SCENARIOS:
            for t in nat:
                a = run(t, c, kind, v); r = run(t, b, kind, v)
                rows.append(dict(config=c.id, base=b.id, cohort='NATIVE', day=t.und + ' ' + t.day, kind=kind, value=v, cell=a, ref=r,
                                 paired=round(a['net'] - r['net'], 2)))
        print('stress native', c.id, flush=True)
    for f, base, x in MINUTE_CENTRAL:
        c = reg[F.find(f, x) + '@' + base]; b = reg['REF25:' + base]
        for kind, v in MINUTE_SCENARIOS:
            for u in ('NIFTY', 'SENSEX'):
                A = [run(t, c, kind, v) for t in books[u]]; Rr = [run(t, b, kind, v) for t in books[u]]
                rows.append(dict(config=c.id, base=b.id, cohort='MINUTE_' + u, kind=kind, value=v,
                                 cell=dict(net=round(sum(z['net'] for z in A), 2), trades=sum(z['trades'] for z in A)),
                                 ref=dict(net=round(sum(z['net'] for z in Rr), 2), trades=sum(z['trades'] for z in Rr)),
                                 paired=round(sum(z['net'] for z in A) - sum(z['net'] for z in Rr), 2),
                                 y2026=round(sum(a['net'] - r['net'] for t, a, r in zip(books[u], A, Rr) if t.day >= '2026'), 2)))
        print('stress minute', c.id, flush=True)
    Q.atomic(HERE / 'stress25.json', dict(status='PASS', rows=rows, scenarios=len(rows)))


if __name__ == '__main__': main()
