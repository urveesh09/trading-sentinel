"""EN233 / EN234 learned components (round 22): chronological expanding fits with a frozen procedure.

Candidates: signals22.candidates (union of central EN227 / EN228 episodes, both option sides, the original
2,500 contract, eight predeclared features). They are generated without labels.

Labels come from the round-22 engine itself: a single-plan replay with adverse fills, cap 2,500 and no
additions. EN233 exits at the fixed horizon or earlier at native safety / hard flat. EN234 uses the
safety-only 20-minute hold path, valued as "hold H more minutes" versus "sell now" in units of the
position's own reserve R. Only sessions before a test batch train it.

Warm-up is the first 60 sessions of an index; models refit every 10 sessions; each index is fitted
separately. SENSEX therefore has 3 test sessions (support-limited, never nominated).

EN233: a standardized weighted ridge mean (penalty lam) and a linear 10th-percentile forecast
(scikit-learn QuantileRegressor, quantile 0.10, alpha = 0.001 x lam, 'highs' solver) on the same eight
inputs. Admission rules:
  PENALIZED  mean - 0.25 x max(0, -q10) > 0
  MEAN       mean > 0
  SIGN       ridge on sign(label) > 0
  UNCOND     training mean label > 0 (every episode-side candidate, or none)
The higher-scoring side wins; ties go to the lower strike.

EN234: ridge (penalty 10) on the eight features plus current core net/R and age. Each position's states
carry total weight 1.

Fewer than 20 usable training rows (EN233), or 20 positions (EN234), means no model for that batch
(cash / sell at the first decision).

All fits are saved in models22.json at score time; verify22 re-derives every admission and hold decision
from that receipt.
"""
import json
import numpy as np
import round22 as V
import signals22 as G
import families22 as F

WARM, STEP, MIN_ROWS = 60, 10, 20
BOOKS = {}                    # und -> chronological tapes (bound by run22.load)
FITS = {}                     # key -> {batch: model or None}
LABELS = {}
STATES = {}
HOLD_FEATURES = 10


def batch(t): return None if t.sess22 < WARM else (t.sess22 - WARM) // STEP


def train_end(b): return WARM + STEP * b


def batches(und): return range(0, (len(BOOKS[und]) - WARM + STEP - 1) // STEP)


# ------------------------------------------------------------------ fitting primitives
def standardize(X, w):
    mu = (w[:, None] * X).sum(0) / w.sum()
    sd = np.sqrt((w[:, None] * (X - mu) ** 2).sum(0) / w.sum()); sd[sd == 0] = 1.
    return mu, sd


def ridge(X, y, w, lam):
    X = np.asarray(X, float); y = np.asarray(y, float); w = np.asarray(w, float)
    mu, sd = standardize(X, w); Z = (X - mu) / sd; ym = float((w * y).sum() / w.sum())
    A = Z.T @ (w[:, None] * Z) + lam * np.eye(Z.shape[1]); b = Z.T @ (w * (y - ym))
    beta = np.linalg.solve(A, b)
    return dict(mu=mu.tolist(), sd=sd.tolist(), beta=beta.tolist(), intercept=ym)


def quantile(X, y, w, lam, mu, sd):
    from sklearn.linear_model import QuantileRegressor
    Z = (np.asarray(X, float) - np.asarray(mu)) / np.asarray(sd)
    q = QuantileRegressor(quantile=.10, alpha=.001 * lam, fit_intercept=True, solver='highs').fit(Z, np.asarray(y, float), sample_weight=np.asarray(w, float))
    return dict(q_beta=[float(v) for v in q.coef_], q_intercept=float(q.intercept_))


def predict(m, x, which='mean'):
    z = (np.asarray(x, float) - np.asarray(m['mu'])) / np.asarray(m['sd'])
    if which == 'q10': return float(m['q_intercept'] + z @ np.asarray(m['q_beta']))
    return float(m['intercept'] + z @ np.asarray(m['beta']))


# ------------------------------------------------------------------ engine-generated labels
def _engine():
    import engine22 as E
    return E


def label_run(t, row, exit22):
    import plans22
    S = F.entry(dict(kind='LABEL22'))
    plan = plans22.preset(t, row, 'LABEL22', exit22=exit22)
    if plan is None: return None
    z = _engine().run(t, S, 'LABEL22', 'LABEL22', 'adverse', planmap={row['i']: plan})
    return z if z['groups'] else None


def labels233(und, H):
    key = (und, H)
    if key not in LABELS:
        out = []
        for t in BOOKS[und]:
            for row in G.candidates(t):
                z = label_run(t, row, dict(kind='HORIZON', H=H))
                y = None if z is None else z['net'] / z['groups'][0]['R']
                out.append(dict(sess=t.sess22, day=t.day, i=row['i'], s=row['s'], episode=row['episode'], x=row['x'], y=y))
        LABELS[key] = out
    return LABELS[key]


def states234(und, H):
    key = (und, H)
    if key in STATES: return STATES[key]
    import inventory17 as I
    L4 = V.L4; D = V.P18.D; out = []
    for t in BOOKS[und]:
        sp = L4.spec_of(t); seen = set()
        for row in G.candidates(t):
            if row['s'] != row['episode'] or row['i'] in seen: continue
            seen.add(row['i'])
            z = label_run(t, row, dict(kind='HORIZON', H=20))
            if z is None: continue
            g = z['groups'][0]; p = g['positions'][0]; e = p['entry_i']; n = p['lots']; R0 = g['R']; j = p['j']; d = g['d']
            sells = [x for x in z['bank']['events'] if x['side'] == 'SELL']
            if not sells: continue
            s_dec = sells[0]['decision_i']; rows = []
            for k in range(e, s_dec):
                f8 = G.feature_row(t, k, d, j); bid = D.bid(t, k, j)
                if f8 is None or bid is None or k + 1 >= t.n: continue
                netR = (-g['original_buy_fee'] + (bid - p['entry']) * n * sp.lot - L4.fee(sp, bid, n * sp.lot, False)) / R0
                age = float(t.minute[k]) - g['entry_minute']
                kk = min(k + H, s_dec, t.n - 2)
                m1, px1 = I.execute(t, k + 1, j, 'SELL', 'adverse', n, {}, .2, 0)
                m2, px2 = I.execute(t, kk + 1, j, 'SELL', 'adverse', n, {}, .2, 0)
                if m1 != n or m2 != n: continue
                v = ((px2 - px1) * n * sp.lot - (L4.fee(sp, px2, n * sp.lot, False) - L4.fee(sp, px1, n * sp.lot, False))) / R0
                rows.append(dict(sess=t.sess22, day=t.day, i=row['i'], k=k, x=[float(q) for q in f8] + [float(netR), age], y=float(v)))
            for r in rows: r['w'] = 1. / len(rows)
            out.extend(rows)
    STATES[key] = out
    return out


# ------------------------------------------------------------------ fits per batch
def fit233(und, H, lam, rule):
    key = f'233|{und}|{H}|{lam}|{rule}'
    if key in FITS: return FITS[key]
    rows = labels233(und, H); out = {}
    for b in batches(und):
        tr = [r for r in rows if r['sess'] < train_end(b) and r['y'] is not None]
        if len(tr) < MIN_ROWS: out[b] = None; continue
        X = np.array([r['x'] for r in tr]); y = np.array([r['y'] for r in tr]); w = np.ones(len(tr))
        if rule == 'UNCOND':
            ep = [r['y'] for r in tr if r['s'] == r['episode']]
            out[b] = dict(n=len(tr), mean=float(np.mean(ep)) if ep else None); continue
        target = np.where(y > 0, 1., -1.) if rule == 'SIGN' else y
        m = ridge(X, target, w, lam); m['n'] = len(tr)
        if rule == 'PENALIZED': m.update(quantile(X, y, w, lam, m['mu'], m['sd']))
        out[b] = m
    FITS[key] = out
    return out


def fit234(und, H):
    key = f'234|{und}|{H}'
    if key in FITS: return FITS[key]
    rows = states234(und, H); out = {}
    for b in batches(und):
        tr = [r for r in rows if r['sess'] < train_end(b)]
        if len({(r['day'], r['i']) for r in tr}) < MIN_ROWS: out[b] = None; continue
        X = np.array([r['x'] for r in tr]); y = np.array([r['y'] for r in tr]); w = np.array([r['w'] for r in tr])
        m = ridge(X, y, w, 10.); m.update(n=len(tr), positions=len({(r['day'], r['i']) for r in tr}), mean=float((w * y).sum() / w.sum()))
        out[b] = m
    FITS[key] = out
    return out


def train_all():
    """Every fit the registry needs, in a fixed order (score time only)."""
    for und in sorted(BOOKS):
        for H in F.AXES[233]['H']:
            for lam in F.AXES[233]['lam']:
                for rule in ('PENALIZED', 'MEAN', 'SIGN'): fit233(und, H, lam, rule)
            fit233(und, H, 10., 'UNCOND')
        for H in F.AXES[234]['H']: fit234(und, H)
    return FITS


def receipt():
    return {k: {str(b): m for b, m in v.items()} for k, v in sorted(FITS.items())}


def load_receipt(obj):
    FITS.clear()
    for k, v in obj.items(): FITS[k] = {int(b): m for b, m in v.items()}


def model(key, b):
    if key not in FITS:
        parts = key.split('|')
        if parts[0] == '233': fit233(parts[1], int(parts[2]), float(parts[3]), parts[4])
        else: fit234(parts[1], int(parts[2]))
    return FITS[key].get(b)


# ------------------------------------------------------------------ decisions used by the engine
def score233(m, rule, x):
    if rule == 'SIGN' or rule == 'MEAN': return predict(m, x)
    mean = predict(m, x); q = predict(m, x, 'q10')
    return mean - .25 * max(0., -q)


def plans233(t, e):
    import plans22
    b = batch(t)
    if b is None: return {}
    m = model(f"233|{t.und}|{e['H']}|{float(e['lam'])}|{e['rule']}", b)
    if m is None: return {}
    by = {}
    for row in G.candidates(t): by.setdefault(row['i'], []).append(row)
    out = {}
    for i in sorted(by):
        rows = by[i]
        if e['rule'] == 'UNCOND':
            if m['mean'] is None or m['mean'] <= 0: continue
            pick = next((r for r in rows if r['s'] == r['episode']), None); score = m['mean']
        else:
            scored = [(score233(m, e['rule'], r['x']), r) for r in rows]
            scored = [(s, r) for s, r in scored if s > 0]
            if not scored: continue
            score, pick = max(scored, key=lambda z: (z[0], -float(t.strikes[z[1]['j']])))
        if pick is None: continue
        p = plans22.preset(t, pick, 'EN233', exit22=dict(kind='HORIZON', H=e['H']))
        if p is not None: p['meta']['score22'] = round(float(score), 6); out[i] = p
    return out


def hold_features(t, i, g):
    import manage18 as M18
    p = g['anchor']; f8 = G.feature_row(t, i, g['d'], p['j']); L = M18.core_net(t, i, g)
    if f8 is None or L is None: return None
    return [float(q) for q in f8] + [float(L) / g['R'], float(t.minute[i]) - g['entry_minute']]


def hold_value(t, i, g, bids, x):
    b = batch(t)
    if b is None: return None
    m = model(f"234|{t.und}|{x['H']}", b)
    if m is None: return None
    if x.get('rule') == 'UNCOND': return m['mean']
    f = hold_features(t, i, g)
    return None if f is None else predict(m, f)
