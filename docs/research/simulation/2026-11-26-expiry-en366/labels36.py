"""Action-policy labels: every action is run through the actual engine34 as a one-lot campaign.

Labels are counterfactual outcomes of a frozen policy, never executable claims about the
historical book. A label run holds exactly one sealed plan, one lot, a fresh 30,000 wallet and
the inherited fill model, so its outcome is exactly what the engine would do with that action
alone. Classes:
  0 NOT_FILLED        no buy fill (limit, capacity or missing bar)
  1 TARGET_FIRST      exit reason TARGET36 / TAIL36
  2 STOP_FIRST        STOP36 or an inherited safety stop
  3 FILLED_TIMEOUT    HORIZON36 / FLAT36 / FLAT_TIME
  4 FUNDED_UNRESOLVED a position still open at the close (net already books full premium debit)
Net is engine cash minus opening, so an unresolved position is a full premium loss plus fees.
Label runs use initial_cap 5,000 with exactly one lot, so every pooled contract (one-lot reserve
<= 5,000) can fill; the cap never changes the quantity (verifier finding, fixed before money).
Index labels (future index closes) are recorded separately for EN367/EN371.
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import gzip, json, sys, time
import numpy as np
import round36 as R
import actions36 as A
import hooks36 as H

P = R.P
OUT = R.HERE / '_local/labels36'
CLASSES = ('NOT_FILLED', 'TARGET_FIRST', 'STOP_FIRST', 'FILLED_TIMEOUT', 'FUNDED_UNRESOLVED')
SCENARIOS = ('ordinary', 'adverse')
TARGETS = {'TARGET36', 'TAIL36'}
TIMEOUTS = {'HORIZON36', 'FLAT36', 'FLAT_TIME'}


def policies():
    out = {}
    for H_ in (4, 8, 12):
        for tp, sl in ((.25, .20), (.5, .25)):
            out[f'B{H_}_{int(tp*100):03}_{int(sl*100):03}'] = dict(kind='BARRIER', H=H_, tp=tp, sl=sl)
    for H_ in (2, 4, 8):
        out[f'H{H_}'] = dict(kind='HORIZON', H=H_, sl=None)
    for H_ in (8, 12, 20):
        for g in (1., 2.):
            out[f'T{H_}_{int(g*100)}'] = dict(kind='TAIL', H=H_, gain=g, sl=.25)
    return out


POLICIES = policies()
V0_POLICY = 'B8_050_025'
assert len(POLICIES) == 15 and V0_POLICY in POLICIES


def base_settings():
    """V0 label/trading base: EN344:0004 (EC2) settings, one active campaign at a time, at most two
    campaigns per session, inherited 5-minute cooldown, no additions."""
    c = P.REG['EN344:0004']; s = P.F.settings(c)
    s.update(campaign_limit24=2, add=False)
    s['r34'] = dict(s['r34'], parent_attempt_limit=2)
    return c, s


def classify(z):
    if not z['groups']: return 0, None
    if z['unresolved']: return 4, None
    reasons = [e['reason'] for e in z['bank']['events'] if e['side'] == 'SELL']
    first = reasons[0] if reasons else None
    if first in TARGETS: return 1, first
    if first in TIMEOUTS: return 3, first
    return 2, first


def one(t, s, sig, plan, pol, scenario):
    z = P.E.run(t, dict(s, initial_lots20='ONE', initial_cap=5000), sig, 'LABEL36', scenario, 30000, 10000,
                planmap={plan['i']: dict(plan, policy36=pol)})
    k, why = classify(z)
    ev = z['bank']['events']; buys = [e for e in ev if e['side'] == 'BUY']; sells = [e for e in ev if e['side'] == 'SELL']
    return dict(c=k, net=float(z['net']), why=why,
                fi=buys[0]['i'] if buys else None, fp=float(buys[0]['price']) if buys else None,
                xi=sells[-1]['i'] if sells else None, xp=float(sells[-1]['price']) if sells else None,
                fees=round(sum(e['fees'] for e in ev) / 100, 2))


def index_labels(t, i):
    c = t.close; out = {}
    for h in (2, 4, 8, 12, 20):
        k = i + h
        out[str(h)] = float(c[k] - c[i]) if k < t.n and np.isfinite([c[i], c[k]]).all() and t.minute[k] <= R.HARD_EXIT else None
    return out


def tape(und, k):
    b = R.minute_books()[und]; t = b[k]; c, s = base_settings(); sig = P.F.signature(s); rows = []
    with P.scope(t, s, c):
        acts = A.population(t, s, c)
        with H.install():
            for a in acts:
                plan = a.pop('plan'); a['labels'] = {}
                for name, pol in POLICIES.items():
                    a['labels'][name] = {sc: one(t, s, sig, plan, pol, sc) for sc in SCENARIOS}
                a['index'] = index_labels(t, a['i'])
                a['shock'] = None
                z = A.shock_state(t, a['i'])
                if z is not None: a['shock'] = dict(sign=int(z[0]), x=[float(v) for v in z[1]])
                a['cross'] = {}
                for W in (5, 10):
                    for m in (2, 3):
                        v = A.cross(t, a['i'], a['d'], a['j'], W, m)
                        a['cross'][f'{W}_{m}'] = None if v is None else [float(u) for u in v]
                st = A.index_state(t, a['i'])
                a['istate'] = None if st is None else dict(x=[float(v) for v in st[0]], sigma=float(st[1]))
                a.update(und=und, day=t.day)
                rows.append(a)
    return und, t.day, rows


def path(und, day): return OUT / f'{und}_{day}.json.gz'


def worker(job):
    und, k = job
    u, day, rows = tape(und, k)
    p = path(u, day); tmp = p.with_suffix('.tmp')
    with gzip.open(tmp, 'wt', encoding='utf-8') as f: json.dump(dict(und=u, day=day, rows=rows), f, separators=(',', ':'))
    tmp.replace(p)
    return u, day, len(rows), Counter(r['labels'][V0_POLICY]['adverse']['c'] for r in rows)


def build(workers=4):
    """Counts only: number of actions and class counts. No money is printed."""
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(u, k) for u, b in R.minute_books().items() for k in range(len(b))]
    todo = []
    for u, k in jobs:
        day = R.minute_books()[u][k].day
        if not path(u, day).exists(): todo.append((u, k))
    print('label tapes', len(jobs), 'to build', len(todo), flush=True)
    total = Counter(); n = 0; t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        for u, day, m, cls in ex.map(worker, todo):
            n += m; total.update(cls)
            print('labels', u, day, m, flush=True)
    print('LABELS36 actions', n, 'V0 adverse classes', {CLASSES[k]: v for k, v in sorted(total.items())},
          'seconds', round(time.time() - t0), flush=True)


def load(und):
    """All label rows of one index, chronological."""
    rows = []
    for t in R.minute_books()[und]:
        with gzip.open(path(und, t.day), 'rt', encoding='utf-8') as f: rows += json.load(f)['rows']
    return rows


if __name__ == '__main__':
    build(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
