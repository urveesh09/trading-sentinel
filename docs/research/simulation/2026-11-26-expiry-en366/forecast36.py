"""Strictly chronological forecasts (CONTRACT36). Nothing here prints money.

For each index and test date n (0-based in that index's date list) the window is the previous
<=60 dates: the most recent 10 are calibration, the older (<=50, >=30) are fit. The common
evaluation calendar starts at n = 40. Feature scales, coefficients, the cushion and every
threshold use only dates strictly before the test date; the model fitted on the older block is
held fixed while predicting both the calibration block and the test date.

Value model (V0 machinery): five-class L2 multinomial logistic (C=1, each date total weight 1,
equal weight per action within a date), per-class ridge(1) magnitudes (classes with <100 rows
or <5 dates use the class weighted mean; NOT_FILLED pays 0). Expected net = sum p_c m_c.
Empirical overprediction cushion: per calibration date, mean(predicted - realized) over that
date's predicted top quintile; positive part of the 90th percentile of 1,000 date-bootstrap means.
"""
from collections import defaultdict
import gzip, json, math, sys, time
import numpy as np
from sklearn.linear_model import LogisticRegression, Ridge, HuberRegressor
import round36 as R
import labels36 as L

OUT = R.HERE / '_local/forecast36'
FIT_MAX, CAL, FIT_MIN, START = 50, 10, 30, 40
EPS, CLIP = 1e-6, 5.
SCEN = 'adverse'                 # declared training fill model (conservative)
K = 5


def aid(r): return f"{r['day']}|{r['i']}|{r['d']}|{r['j']}"


EXTRA = {}            # und -> sorted native test days after the last minute date (set by specs36)


def windows(dates, extra=()):
    """test day -> (fit_dates, cal_dates) from the common calendar on; native days use the last
    60 minute dates (they are all strictly earlier)."""
    out = {}
    for n in range(len(dates)):
        if n < START: continue
        cal = dates[n - CAL:n]; fit = dates[max(0, n - CAL - FIT_MAX):n - CAL]
        assert len(fit) >= FIT_MIN and max(fit) < min(cal) and max(cal) < dates[n]
        out[dates[n]] = (fit, cal)
    for day in extra:                      # native rows carry day 'N:<date>'
        d = day[2:]; assert day.startswith('N:')
        if d in out: out[day] = out[d]
        else:
            assert d > dates[-1]; out[day] = (dates[-CAL - FIT_MAX:-CAL], dates[-CAL:])
    return out


def known(r, need_cross=None, need_shock=False):
    if r['x'] is None: return False
    if need_cross and (r.get('cross') or {}).get(need_cross) is None: return False
    if need_shock and r.get('shock') is None: return False
    return True


class Scale:
    def __init__(self, X):
        self.med = np.median(X, 0); self.mad = np.median(np.abs(X - self.med), 0) * 1.4826 + EPS
    def __call__(self, X): return np.clip((X - self.med) / self.mad, -CLIP, CLIP)


def date_weights(rows):
    n = defaultdict(int)
    for r in rows: n[r['day']] += 1
    return np.array([1. / n[r['day']] for r in rows])


class Value:
    """Five-outcome value model on one policy's labels."""
    def __init__(self, rows, policy, xf, scen=SCEN, min_tail_dates=None):
        self.policy, self.xf, self.scen = policy, xf, scen
        lab = [r['labels'][policy][scen] for r in rows]
        y = np.array([z['c'] for z in lab]); v = np.array([z['net'] for z in lab])
        X = np.array([xf(r) for r in rows], float); w = date_weights(rows)
        days = np.array([r['day'] for r in rows])
        funded = y != 0
        pos = len(set(days[funded & (v > 0)])); neg = len(set(days[funded & (v < 0)]))
        self.status = 'READY'
        if len(rows) < 300: self.status = 'FEW_ACTIONS'
        elif pos < 5 or neg < 5: self.status = 'NO_OUTCOME_SPREAD'
        if min_tail_dates is not None and len(set(days[y == 1])) < min_tail_dates: self.status = 'TAIL_SUPPORT'
        self.n, self.pos_dates, self.neg_dates = len(rows), pos, neg
        self.tail_dates = len(set(days[y == 1]))
        # Dirichlet-one base rates and class means (also the shrinkage target)
        self.base = np.array([(w[y == k].sum() + 1) for k in range(K)]); self.base /= self.base.sum()
        self.mean = np.array([0.] + [float(np.average(v[y == k], weights=w[y == k])) if (y == k).any() else 0. for k in range(1, K)])
        if self.status != 'READY': return
        self.sc = Scale(X); Z = self.sc(X)
        present = sorted(set(y.tolist()))
        self.clf = LogisticRegression(C=1., max_iter=2000).fit(Z, y, sample_weight=w)
        self.classes = list(self.clf.classes_)
        self.mag = {}
        for k in range(1, K):
            m = y == k
            if m.sum() >= 100 and len(set(days[m])) >= 5:
                self.mag[k] = Ridge(alpha=1.).fit(Z[m], v[m], sample_weight=w[m])
        self.present = present

    def proba(self, X):
        if self.status != 'READY': return np.tile(self.base, (len(X), 1))
        P = np.zeros((len(X), K)); Q = self.clf.predict_proba(self.sc(X))
        for a, k in enumerate(self.classes): P[:, k] = Q[:, a]
        return P

    def magnitude(self, X):
        M = np.tile(self.mean, (len(X), 1))
        if self.status == 'READY':
            Z = self.sc(X)
            for k, m in self.mag.items(): M[:, k] = m.predict(Z)
        M[:, 0] = 0.
        return M

    def expected(self, rows):
        if not rows: return np.zeros(0)
        X = np.array([self.xf(r) for r in rows], float)
        return (self.proba(X) * self.magnitude(X)).sum(1)

    def base_expected(self, n): return np.full(n, float((self.base * self.mean).sum()))


def cushion(pred, realized, days, seed=R.SEED):
    """Empirical overprediction cushion from the calibration block (or None = UNKNOWN)."""
    by = defaultdict(list)
    for p, y, d in zip(pred, realized, days): by[d].append((p, y))
    errs = []
    for d in sorted(by):
        z = sorted(by[d], key=lambda a: -a[0]); top = z[:max(1, math.ceil(.2 * len(z)))]
        errs.append(float(np.mean([a[0] - a[1] for a in top])))
    if len(errs) < 6 or len(pred) < 100: return None, len(errs), len(pred)
    rng = np.random.default_rng(seed); e = np.array(errs)
    boots = [float(e[rng.integers(0, len(e), len(e))].mean()) for _ in range(1000)]
    return max(0., float(np.percentile(boots, 90))), len(errs), len(pred)


# ------------------------------------------------------------------ feature views
def X8(r): return r['x']
def X_cross(key, part):
    def f(r):
        c = r['cross'][key]
        if part == 'ALL': return r['x'] + c
        if part == 'OWN': return r['x'] + [c[3]]
        if part == 'COMMON': return r['x'] + [c[0]]
        raise KeyError(part)
    return f


def usable(r, policy, need_cross=None, need_shock=False):
    return bool(r.get('labels')) and known(r, need_cross, need_shock)


def pool(rows, tags):
    return [r for r in rows if r['pop'] == 'GRID3' and set(r['tags']) & set(tags)]


# ------------------------------------------------------------------ generic value spec
def value_spec(rows, dates, policy, tags=('ORIG2500',), xf=X8, need_cross=None, min_tail_dates=None,
               shuffle=None, realized_scen=SCEN, keep_dist=False):
    """Per test date: status, cushion, {action id: (expected, conservative)} for the pool."""
    allr = [r for r in pool(rows, tags) if known(r, need_cross)]
    if shuffle: allr = shuffled(allr, shuffle)
    by = defaultdict(list); test = defaultdict(list)
    for r in allr:
        test[r['day']].append(r)
        if usable(r, policy, need_cross): by[r['day']].append(r)
    out = {}
    for day, (fit, cal) in windows(dates, EXTRA.get(rows[0]['und'] if rows else '', ())).items():
        fr = [r for d in fit for r in by[d]]
        m = Value(fr, policy, xf, min_tail_dates=min_tail_dates)
        cr = [r for d in cal for r in by[d]]
        info = dict(status=m.status, fit_actions=m.n, pos_dates=m.pos_dates, neg_dates=m.neg_dates,
                    tail_dates=m.tail_dates, fit_end=max(fit), cal=[min(cal), max(cal)])
        tr = test[day]
        if m.status != 'READY':
            info.update(cushion=None, cal_dates=0, cal_actions=len(cr),
                        pred={aid(r): None for r in tr}, base={aid(r): float(e) for r, e in zip(tr, m.base_expected(len(tr)))})
            out[day] = info; continue
        pc = m.expected(cr); yc = [r['labels'][policy][realized_scen]['net'] for r in cr]
        cu, nd, na = cushion(pc, yc, [r['day'] for r in cr])
        pt = m.expected(tr)
        info.update(cushion=cu, cal_dates=nd, cal_actions=na,
                    pred={aid(r): (float(e), None if cu is None else float(e - cu)) for r, e in zip(tr, pt)},
                    base={aid(r): float(e) for r, e in zip(tr, m.base_expected(len(tr)))})
        if keep_dist and tr:
            X = np.array([xf(r) for r in tr], float); Pm, Mm = m.proba(X), m.magnitude(X)
            info['dist'] = {aid(r): dict(p=[float(v) for v in a], m=[float(v) for v in b]) for r, a, b in zip(tr, Pm, Mm)}
            labs = [r['labels'][policy][realized_scen] for r in cr]
            info['stress_q'] = max(.01, float(np.mean([z['c'] == 4 or z['net'] <= -.9 * r['R0'] for z, r in zip(labs, cr)])) if cr else .01)
        out[day] = info
    return out


def shuffled(rows, key):
    """Stable seeded date-block shuffle of the EN370 cross features (null control): every action
    receives the cross-feature vector of a deterministic action on a permuted other date."""
    days = sorted({r['day'] for r in rows}); rng = np.random.default_rng(R.SEED)
    perm = dict(zip(days, [days[k] for k in rng.permutation(len(days))]))
    pools = defaultdict(list)
    for r in rows: pools[r['day']].append(r['cross'])
    out = []
    for r in rows:
        src = pools[perm[r['day']]]; z = dict(r); z['cross'] = src[(r['i'] * 7 + r['j']) % len(src)]
        out.append(z)
    return out


# ------------------------------------------------------------------ EN367 two-stage
def two_stage(rows, dates, H, estimator, control=None):
    """Stage 1 predicts the unsigned index move and squared move (sigma units) per clock; stage 2
    maps those moments plus the lagged response state into the horizon policy's net payoff."""
    policy = f'H{H}'
    acts = [r for r in pool(rows, ('ORIG2500',)) if usable(r, policy) and r['istate'] is not None and r.get('beta') is not None]
    clocks = {}
    for r in rows:
        if r['pop'] == 'GRID3' and r['istate'] is not None and r['index'][str(H)] is not None:
            clocks[(r['day'], r['i'])] = r
    by = defaultdict(list); cby = defaultdict(list)
    for r in acts: by[r['day']].append(r)
    for (d, i), r in clocks.items(): cby[d].append(r)
    def stage1(fit):
        cr = [r for d in fit for r in cby[d]]
        X = np.array([r['istate']['x'] for r in cr]); s = np.array([r['istate']['sigma'] for r in cr])
        y = np.array([r['index'][str(H)] for r in cr]) / s
        sc = Scale(X); Z = sc(X); w = date_weights(cr)
        mk = (lambda: Ridge(alpha=1.)) if estimator == 'RIDGE' else (lambda: HuberRegressor(epsilon=1.5, alpha=1., max_iter=1000))
        m1 = mk().fit(Z, y, sample_weight=w); m2 = mk().fit(Z, y ** 2, sample_weight=w)
        return sc, m1, m2, float(np.average(y, weights=w)), float(np.average(y ** 2, weights=w))
    def moments(st, r):
        sc, m1, m2, u1, u2 = st
        if control == 'ZERO': return 0., 0.
        if control == 'UNCONDITIONAL': return u1, u2
        z = sc(np.array([r['istate']['x']]))
        return float(m1.predict(z)[0]), max(0., float(m2.predict(z)[0]))
    def z2(st, r):
        a, b = moments(st, r); s = r['istate']['sigma']
        be = r['beta']
        return [be * s * a, abs(be) * s * math.sqrt(b), r['x'][6], r['x'][7], r['x'][4]]
    out = {}
    for day, (fit, cal) in windows(dates).items():
        fr = [r for d in fit for r in by[d]]
        info = dict(fit_end=max(fit), cal=[min(cal), max(cal)], fit_actions=len(fr))
        if len(fr) < 300 or len([r for d in fit for r in cby[d]]) < 300:
            info.update(status='FEW_ACTIONS', cushion=None, pred={aid(r): None for r in by[day]}); out[day] = info; continue
        st = stage1(fit)
        if control == 'DIRECT':
            feats = lambda r: r['x']
        else:
            feats = lambda r: z2(st, r)
        X = np.array([feats(r) for r in fr]); y = np.array([r['labels'][policy][SCEN]['net'] for r in fr])
        sc = Scale(X); w = date_weights(fr); m = Ridge(alpha=1.).fit(sc(X), y, sample_weight=w)
        pred = lambda rr: m.predict(sc(np.array([feats(r) for r in rr]))) if rr else np.zeros(0)
        cr = [r for d in cal for r in by[d]]
        cu, nd, na = cushion(pred(cr), [r['labels'][policy][SCEN]['net'] for r in cr], [r['day'] for r in cr])
        tr = by[day]; pt = pred(tr)
        info.update(status='READY', cushion=cu, cal_dates=nd, cal_actions=na,
                    pred={aid(r): (float(e), None if cu is None else float(e - cu)) for r, e in zip(tr, pt)},
                    index_pred={f"{r['day']}|{r['i']}": moments(st, r)[0] for r in tr})
        out[day] = info
    return out


def velocity(rows, dates, H):
    """EN367 control: the original recent-velocity extrapolation (EC2 response) under the same
    horizon exit and the same cushion; prediction = forecast move x lot - round-trip cost."""
    policy = f'H{H}'
    acts = [r for r in pool(rows, ('ORIG2500',)) if usable(r, policy) and r.get('ecpred', {}).get(str(H)) is not None]
    by = defaultdict(list)
    for r in acts: by[r['day']].append(r)
    val = lambda r: r['ecpred'][str(H)]
    out = {}
    for day, (fit, cal) in windows(dates).items():
        cr = [r for d in cal for r in by[d]]
        cu, nd, na = cushion([val(r) for r in cr], [r['labels'][policy][SCEN]['net'] for r in cr], [r['day'] for r in cr])
        out[day] = dict(status='READY', cushion=cu, cal_dates=nd, cal_actions=na, fit_end=max(fit), cal=[min(cal), max(cal)],
                        pred={aid(r): (val(r), None if cu is None else val(r) - cu) for r in by[day]})
    return out


# ------------------------------------------------------------------ EN371 shock persistence
def persistence(rows, dates, window, margin, control=None):
    policy = L.V0_POLICY
    acts = [r for r in pool(rows, ('ORIG2500',)) if usable(r, policy, need_shock=True)]
    def cont(r):
        y = r['index']['2']
        return None if y is None else bool(np.sign(y) == r['shock']['sign'] and y != 0)
    by = defaultdict(list)
    for r in acts: by[r['day']].append(r)
    clocks = defaultdict(dict)
    for r in rows:
        if r['pop'] == 'GRID3' and r['shock'] is not None: clocks[r['day']][r['i']] = r
    out = {}
    for day, (fit, cal) in windows(dates).items():
        fr = [r for d in fit for r in by[d]]
        sfit = fit[-window:]; sr = [r for d in sfit for r in clocks[d].values() if cont(r) is not None]
        info = dict(fit_end=max(fit), cal=[min(cal), max(cal)], state_fit=[min(sfit), max(sfit)])
        pooled = Value(fr, policy, X8)
        if pooled.status != 'READY' or len(sr) < 50 or len({cont(r) for r in sr}) < 2:
            info.update(status='UNREADY', cushion=None, pred={}, states={}); out[day] = info; continue
        Xs = np.array([r['shock']['x'] for r in sr]); ys = np.array([cont(r) for r in sr]); sc = Scale(Xs)
        sm = LogisticRegression(C=1., max_iter=2000).fit(sc(Xs), ys, sample_weight=date_weights(sr))
        def pc(r):
            p = float(sm.predict_proba(sc(np.array([r['shock']['x']])))[0, list(sm.classes_).index(True)])
            return p
        experts = {}
        for flag in (True, False):
            er = [r for r in fr if cont(r) is flag]
            m = Value(er, policy, X8) if len(er) >= 100 and len({r['day'] for r in er}) >= 5 else None
            experts[flag] = m if m is not None and m.status == 'READY' else pooled
        def value(rr, probs):
            if not rr: return np.zeros(0)
            a = experts[True].expected(rr); b = experts[False].expected(rr)
            return probs * a + (1 - probs) * b
        prior_p = None
        if control == 'SHUFFLED':
            prior_p = [pc(r) for d in fit for r in clocks[d].values()] or [.5]
        def run(d, day_rows):
            """Clock-by-clock state machine (starts CASH each session) -> permitted actions & values."""
            res = {}; states = {}; state = 'CASH'
            rng = np.random.default_rng([R.SEED, int(d.replace('-', ''))])
            for i in sorted({r['i'] for r in day_rows}):
                rr = [r for r in day_rows if r['i'] == i]; p = pc(rr[0])
                if control == 'SHUFFLED': p = float(prior_p[int(rng.integers(0, len(prior_p)))])
                if control == 'CONT_EXPERT': state, p = 'CONT', 1.
                elif control == 'REV_EXPERT': state, p = 'REV', 0.
                elif p > .5 + margin: state = 'CONT'
                elif p < .5 - margin: state = 'REV'
                states[i] = dict(p=p, state=state)
                if state == 'CASH': continue
                side = rr[0]['shock']['sign'] * (1 if state == 'CONT' else -1)
                ok = [r for r in rr if r['d'] == side]
                for r, v in zip(ok, value(ok, np.full(len(ok), p))): res[aid(r)] = float(v)
            return res, states
        cal_pred, cal_real, cal_days = [], [], []
        for d in cal:
            res, _ = run(d, by[d])
            for r in by[d]:
                if aid(r) in res: cal_pred.append(res[aid(r)]); cal_real.append(r['labels'][policy][SCEN]['net']); cal_days.append(d)
        cu, nd, na = cushion(cal_pred, cal_real, cal_days)
        res, states = run(day, by[day])
        info.update(status='READY', cushion=cu, cal_dates=nd, cal_actions=na,
                    pred={k: (v, None if cu is None else v - cu) for k, v in res.items()},
                    states={str(i): z for i, z in states.items()},
                    experts={str(k): ('POOLED' if v is pooled else 'SPECIALIST') for k, v in experts.items()})
        out[day] = info
    return out


# ------------------------------------------------------------------ held-state heads (EN375-EN378)
def state_weights(states):
    """Each date total weight 1, split equally over its campaigns, then over each campaign's states."""
    camp = defaultdict(set); per = defaultdict(int)
    for s in states: camp[s['day']].add(s['aid']); per[s['aid']] += 1
    return np.array([1. / len(camp[s['day']]) / per[s['aid']] for s in states])


def linear(sc, m):
    return dict(med=sc.med.tolist(), mad=sc.mad.tolist(), coef=np.ravel(m.coef_).tolist(),
                intercept=float(np.ravel([m.intercept_])[0]))


def apply_linear(h, x):
    z = np.clip((np.asarray(x, float) - np.array(h['med'])) / np.array(h['mad']), -CLIP, CLIP)
    return float(z @ np.array(h['coef']) + h['intercept'])


def head_spec(states, dates, kind, key=None, min_rows=300, min_tail_dates=10, extra=()):
    """kind CONT: ridge on the two-minute incremental value. CHECK: ridge on remaining value plus a
    tail logit (>=10 tail dates, else NOT_ADAPTED). ADD: ridge on the added lot's net.
    Cushion = the shared calibration cushion of the head's own predictions."""
    def target(s):
        if kind == 'CONT': return s['cont']
        z = s.get(key)
        if z is None: return None
        return z['value'] if kind == 'CHECK' else z
    rows = [s for s in states if target(s) is not None]
    by = defaultdict(list)
    for s in rows: by[s['day']].append(s)
    out = {}
    for day, (fit, cal) in windows(dates, extra).items():
        fr = [s for d in fit for s in by[d]]
        info = dict(kind=kind, key=key, fit_end=max(fit), cal=[min(cal), max(cal)], fit_rows=len(fr), fit_dates=len({s['day'] for s in fr}))
        if len(fr) < min_rows or info['fit_dates'] < 5:
            info.update(status='FEW_STATES', cushion=None); out[day] = info; continue
        X = np.array([s['x'] for s in fr]); y = np.array([target(s) for s in fr]); w = state_weights(fr)
        sc = Scale(X); m = Ridge(alpha=1.).fit(sc(X), y, sample_weight=w); h = linear(sc, m)
        cr = [s for d in cal for s in by[d]]
        cu, nd, na = cushion([apply_linear(h, s['x']) for s in cr], [target(s) for s in cr], [s['day'] for s in cr])
        info.update(status='READY', head=h, cushion=cu, cal_dates=nd, cal_rows=na)
        if kind == 'CHECK':
            tails = [s for s in fr if s[key]['tail']]; td = len({s['day'] for s in tails})
            info['tail_dates'] = td
            if td < min_tail_dates: info['status'] = 'NOT_ADAPTED'
            else:
                yt = np.array([s[key]['tail'] for s in fr])
                lg = LogisticRegression(C=1., max_iter=2000).fit(sc(X), yt, sample_weight=w)
                info['tail'] = linear(sc, lg)
        out[day] = info
    return out
