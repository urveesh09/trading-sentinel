"""Compute and cache every frozen forecast specification (counts only on screen).

Specs are deterministic functions of the frozen labels/features. Native test rows are built on
each native session's complete-minute tape and predicted with the model of that date (or, after
the last minute date, the model fitted on the last 60 minute dates)."""
from collections import Counter
import gzip, json, pickle, sys, time
import round36 as R
import actions36 as A
import labels36 as L
import dataset36 as D
import heldstate36 as HS
import forecast36 as F

P = R.P
OUT = R.HERE / '_local/forecast36'
NATIVE_INDEX = {'NIFTY': 'NIFTY', 'NIFTY_PARTIAL': 'NIFTY', 'SENSEX': 'SENSEX'}


def native_rows():
    c, s = L.base_settings(); out = {'NIFTY': [], 'SENSEX': []}
    for cohort, book in R.native_books().items():
        u = NATIVE_INDEX[cohort]
        for t in book:
            m = t.minute_tape24
            with P.scope(t, s, c):
                for r in A.population(m, s, c):
                    r.pop('plan'); r.update(und=u, day='N:' + t.day, cohort=cohort, labels=None, cross={}, shock=None, istate=None)
                    out[u].append(r)
    return out


def specs():
    S = {}
    for pol in L.POLICIES:
        if pol.startswith('B'): S[f'VAL:{pol}'] = dict(kind='value', policy=pol)
        if pol.startswith('T'): S[f'VAL:{pol}'] = dict(kind='value', policy=pol, min_tail_dates=10)
    for cap in (2500, 5000):
        S[f'POOL{cap}'] = dict(kind='value', policy=L.V0_POLICY, tags=(f'ORIG{cap}', f'NEAR{cap}', f'ATM{cap}'))
    for W in (5, 10):
        for m in (2, 3):
            key = f'{W}_{m}'
            S[f'CROSS:{key}:ALL'] = dict(kind='value', policy=L.V0_POLICY, xf=('CROSS', key, 'ALL'), need_cross=key)
            S[f'CROSS:{key}:OWN'] = dict(kind='value', policy=L.V0_POLICY, xf=('CROSS', key, 'OWN'), need_cross=key)
            S[f'CROSS:{key}:COMMON'] = dict(kind='value', policy=L.V0_POLICY, xf=('CROSS', key, 'COMMON'), need_cross=key)
            S[f'CROSS:{key}:V0SAME'] = dict(kind='value', policy=L.V0_POLICY, need_cross=key)
            S[f'CROSS:{key}:SHUFFLED'] = dict(kind='value', policy=L.V0_POLICY, xf=('CROSS', key, 'ALL'), need_cross=key, shuffle=key)
    for H in (2, 4, 8):
        for est in ('RIDGE', 'HUBER'): S[f'TWO:{H}:{est}'] = dict(kind='two', H=H, estimator=est)
        for ctl in ('ZERO', 'UNCONDITIONAL', 'DIRECT'): S[f'TWO:{H}:RIDGE:{ctl}'] = dict(kind='two', H=H, estimator='RIDGE', control=ctl)
        S[f'VEL:{H}'] = dict(kind='velocity', H=H)
    for w in (20, 40):
        for mg in (0., .15):
            S[f'PERS:{w}:{mg}'] = dict(kind='pers', window=w, margin=mg)
            S[f'PERS:{w}:{mg}:SHUFFLED'] = dict(kind='pers', window=w, margin=mg, control='SHUFFLED')
        for ctl in ('CONT_EXPERT', 'REV_EXPERT'): S[f'PERS:{w}:0.0:{ctl}'] = dict(kind='pers', window=w, margin=0., control=ctl)
    S['HEAD:CONT'] = dict(kind='head', head='CONT')
    for c in ('0.5', '1.0'): S[f'HEAD:CHECK{c}'] = dict(kind='head', head='CHECK', key=f'check{c}')
    for g in ('0.125', '0.25'): S[f'HEAD:ADD{g}'] = dict(kind='head', head='ADD', key=f'add{g}')
    return S


def run_spec(spec, rows, dates, states):
    k = spec['kind']
    if k == 'value':
        xf = F.X8
        if spec.get('xf'): xf = F.X_cross(spec['xf'][1], spec['xf'][2])
        return F.value_spec(rows, dates, spec['policy'], tags=spec.get('tags', ('ORIG2500',)), xf=xf,
                            need_cross=spec.get('need_cross'), min_tail_dates=spec.get('min_tail_dates'), shuffle=spec.get('shuffle'),
                            keep_dist=spec.get('policy') == L.V0_POLICY and not spec.get('tags') and not spec.get('xf') and not spec.get('need_cross'))
    if k == 'two': return F.two_stage(rows, dates, spec['H'], spec['estimator'], spec.get('control'))
    if k == 'velocity': return F.velocity(rows, dates, spec['H'])
    if k == 'pers': return F.persistence(rows, dates, spec['window'], spec['margin'], spec.get('control'))
    if k == 'head': return F.head_spec(states, dates, spec['head'], spec.get('key'), extra=F.EXTRA.get(rows[0]['und'], ()))
    raise KeyError(k)


def path(name, und): return OUT / f"{name.replace(':', '_')}__{und}.pkl"


def get(name, und):
    with open(path(name, und), 'rb') as f: return pickle.load(f)


def build(only=None):
    OUT.mkdir(parents=True, exist_ok=True); S = specs(); nat = None; t0 = time.time()
    for und in ('NIFTY', 'SENSEX'):
        data = D.get(und); states = None
        todo = [n for n in S if (only is None or n.startswith(only)) and not path(n, und).exists()]
        if not todo: continue
        if nat is None: nat = native_rows()
        F.EXTRA[und] = sorted({r['day'] for r in nat[und]})
        rows = data['rows'] + nat[und]
        for name in todo:
            if S[name]['kind'] == 'head' and states is None: states = HS.build(und)
            out = run_spec(S[name], rows, data['dates'], states)
            with open(path(name, und), 'wb') as f: pickle.dump(out, f)
            st = Counter(v.get('status') for v in out.values())
            ready = sum(v.get('cushion') is not None for v in out.values() if v.get('status') == 'READY')
            print('spec', name, und, 'days', len(out), dict(st), 'cushion_known', ready, round(time.time() - t0), flush=True)


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)
