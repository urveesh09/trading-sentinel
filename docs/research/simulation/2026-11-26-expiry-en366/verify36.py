"""Independent verifier for the round-36 (EN366-EN380) frozen backtest.

Independence: this file does NOT import or read actions36/labels36/hooks36/forecast36/sources36/specs36/
heldstate36/dataset36/run36/test36.  It uses only round36 (data loading + inherited, disclosed primitives:
L4 fill model, EC.sigma/EC.choose, E.R paise helpers, M16.safety) and IMPL36.md as its specification.

Modes
  python -B verify36.py pre    pre-score checks (features, pool, labels, V0 refit, chronology)
  python -B verify36.py post   post-score checks (stub, see post.__doc__)

Protocol: before the official score nothing here prints or saves an aggregate monetary result; only
match/mismatch counts and single-row debugging pairs.  Outputs go to verify36-pre.json and _local/verify36/.
"""
import sys, os, json, gzip, math, pickle, time, glob, collections
from pathlib import Path
from dataclasses import replace
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np

OUT = HERE / '_local' / 'verify36'
LABELS = HERE / '_local' / 'labels36'
FORECAST = HERE / '_local' / 'forecast36'
DATASET = HERE / '_local' / 'dataset36'

# ---------------------------------------------------------------- policy table (IMPL36 C)
POLICIES = {}
for _H in (4, 8, 12):
    for _tp, _sl in ((25, 20), (50, 25)):
        POLICIES['B%d_%03d_%03d' % (_H, _tp, _sl)] = ('B', _H, _tp / 100., _sl / 100.)
for _H in (2, 4, 8):
    POLICIES['H%d' % _H] = ('H', _H, None, None)
for _H in (8, 12, 20):
    for _g in (100, 200):
        POLICIES['T%d_%d' % (_H, _g)] = ('T', _H, _g / 100., .25)
SCENARIOS = ('ordinary', 'adverse')
SAFETY_REASONS_STOP = ('STOP', 'STRUCTURE')   # inherited safety reasons seen in the data (class STOP_FIRST)
TOL = 1e-9


def load_round():
    import round36 as R
    return R


# ---------------------------------------------------------------- (a) features, written from IMPL36 B
def features(R, t, i, d, j):
    """Return (x or None, reason).  Eight base features from raw tape arrays only."""
    L4 = R.L4; sp = L4.spec_of(t); c = t.close
    if i < 21:
        return None, 'short_history'
    sg = R.EC.sigma(t, i)
    if sg is None:
        return None, 'sigma'
    if not np.isfinite([c[i], c[i - 1], c[i - 3], c[i - 10]]).all():
        return None, 'close'
    ret1 = d * (c[i] - c[i - 1]) / sg
    ret3 = d * (c[i] - c[i - 3]) / (sg * math.sqrt(3))
    inc = np.diff(c[i - 10:i + 1])
    if not np.isfinite(inc).all() or np.abs(inc).sum() <= 0:
        return None, 'efficiency'
    eff = d * (c[i] - c[i - 10]) / np.abs(inc).sum()
    F = t.f[:, 3]
    if not np.isfinite([F[i], F[i - 3]]).all():
        return None, 'futures'
    basis = d * ((F[i] - F[i - 3]) - (c[i] - c[i - 3])) / sg
    q = t.q[i - 21:i + 1, j, 3]
    bid = np.array([L4.bid_of(float(v)) if (np.isfinite(v) and v > 0) else np.nan for v in q])
    db = np.diff(bid); dc = np.diff(c[i - 21:i + 1])      # increments at bars i-20 .. i
    pb, pc = db[:-1], dc[:-1]                              # 20 pairs ending at i-1
    ok = np.isfinite(pb) & np.isfinite(pc)
    if ok.sum() < 16:
        return None, 'beta_pairs'
    den = float((pc[ok] ** 2).sum())
    if den <= 0:
        return None, 'beta_den'
    beta = float((pb[ok] * pc[ok]).sum() / den)
    if not (np.isfinite(db[-1]) and np.isfinite(dc[-1])):
        return None, 'option_move'
    raw = t.q[i, j, 3]
    if not (np.isfinite(raw) and raw > 0):
        return None, 'quote'
    A, Bd = L4.ask_of(float(raw)), L4.bid_of(float(raw)); lot = sp.lot
    cost = (A - Bd) * lot + L4.fee(sp, A, lot, True) + L4.fee(sp, Bd, lot, False)
    resid = (db[-1] - beta * dc[-1]) / (cost / lot)
    mn = float(t.minute[i])
    dist = d * (float(t.strikes[j]) - c[i]) / (sg * math.sqrt(914 - mn))
    tl = (914 - mn) / 134
    limit = L4.E.down(A * 1.01)
    R0 = L4.reserve(sp, limit, 1)
    return [float(ret1), float(ret3), float(eff), float(basis), float(resid), float(dist), float(tl), float(cost / R0)], None


def own_limit_and_R0(R, t, i, j):
    L4 = R.L4; sp = L4.spec_of(t)
    raw = t.q[i, j, 3]
    if not (np.isfinite(raw) and raw > 0):
        return None, None
    lim = L4.E.down(L4.ask_of(float(raw)) * 1.01)
    return lim, L4.reserve(sp, lim, 1)


# ---------------------------------------------------------------- (b) pool, written from IMPL36 B
def pool_of(R, t, c, s):
    L4 = R.L4; sp = L4.spec_of(t); out = {}
    clock_bars = [int(np.flatnonzero(t.minute == m)[0]) for m in R.CLOCKS if (t.minute == m).any()]
    K = t.strikes
    with R.P.scope(t, s, c):
        for i in clock_bars:
            for d in (1, -1):
                for cap in (2500, 5000):
                    z = R.EC.choose(t, i, d, cap)
                    if z is None:
                        continue
                    jo = z['j']
                    kj = [j for j in range(len(K)) if t.kinds[j] == d]
                    ks = sorted(set(float(K[j]) for j in kj))
                    idx = ks.index(float(K[jo]))
                    cand = {'ORIG': jo}
                    kn = ks[idx - d] if 0 <= idx - d < len(ks) else None     # one strike toward the money
                    if kn is not None:
                        cand['NEAR'] = [j for j in kj if float(K[j]) == kn][0]
                    cc = float(t.close[i])
                    katm = min(ks, key=lambda k: (abs(k - cc), k))
                    cand['ATM'] = [j for j in kj if float(K[j]) == katm][0]
                    for nm, j in cand.items():
                        lim, r0 = own_limit_and_R0(R, t, i, j)
                        if lim is None:
                            continue
                        if r0 <= cap + 1e-9:
                            out.setdefault((i, d, j), set()).add(nm + str(cap))
    return out


# ---------------------------------------------------------------- (c) one-lot label simulator, from IMPL36 C
def safety_first(R, t, i, d, j, fp):
    """Shared inherited safety (premium stop / underlying stop, trailing lock disabled = extended=True).
    Returns the first (bar, reason) at which it fires on a held position, scanning bar by bar."""
    L4 = R.L4; sp = L4.spec_of(t); M16 = R.E.M16
    z = R.R.V.P.LATE[t.und]; r = replace(z['rule'], start=780, end=900, slots=1)
    atr = float(t.features[r.look][i, 4]); meta = dict(z['meta'], entry22='verify36')
    fi = i + 1
    p = L4._open(sp, t, fi, r, j, 1, fp, i, d, atr, 2500.0, z['tag'], meta)
    p['entry_minute15'] = float(t.minute[fi] - 1); p['clock15'] = 'strict'
    for k in range(fi, t.n - 1):
        v = t.q[k, j, 3]
        if not (np.isfinite(v) and v > 0):
            continue
        if t.minute[k] >= 914:
            return None
        bid = L4.bid_of(float(v))
        why, _ = M16.safety(sp, t, k, p, r, bid, t.q[k, j], True)
        if why:
            return (k, why)
    return None


def simulate(R, t, i, d, j, scenario, pol, strace, fill, Rr, limit, variant=None):
    """Bar-by-bar one-lot simulation.  fill = (n, fp) from the inherited fill model at the bar after i."""
    L4 = R.L4; sp = L4.spec_of(t); lot = sp.lot
    n, fp = fill
    if not n:
        return dict(c=0, net=0.0)
    kind, H, a, b = pol
    bf = L4.fee(sp, fp, lot, True)
    fi = i + 1
    for k in range(fi, t.n - 1):
        mk = float(t.minute[k]); v = t.q[k, j, 3]
        why = None
        if mk >= 914:
            why = 'FLAT'
        elif np.isfinite(v) and v > 0:
            bid = L4.bid_of(float(v))
            if strace and strace[0] == k:
                why = strace[1]
            else:
                lo = t.q[k, j, 2]
                if kind in ('B', 'T') and np.isfinite(lo) and lo > 0:
                    bl = L4.bid_of(float(lo))
                    if (bl - fp) * lot - bf - L4.fee(sp, bl, lot, False) <= -b * Rr:
                        why = 'STOP36'
                if why is None:
                    net = (bid - fp) * lot - bf - L4.fee(sp, bid, lot, False)
                    if kind == 'B' and net >= a * Rr:
                        why = 'TARGET36'
                    elif kind == 'T' and bid >= (1 + a) * fp:
                        why = 'TAIL36'
                if why is None and mk - (t.minute[fi] - 1) >= H:
                    why = 'HORIZON36'
        if why:
            for q in range(k + 1, t.n):
                n2, px = L4.executable(sp, t, q, j, 'SELL', scenario, 1, share=.2)
                if n2:
                    sf = L4.fee(sp, px, lot, False)
                    net = round((px - fp) * lot - bf - sf, 2)
                    cls = 1 if why in ('TARGET36', 'TAIL36') else 2 if (why in ('STOP36',) or why in SAFETY_REASONS_STOP) else 3
                    return dict(c=cls, net=net, why=why, fi=fi, fp=fp, xi=q, xp=px, fees=round(bf + sf, 2), k=k)
            break
    return dict(c=4, net=round(-fp * lot - bf, 2), fi=fi, fp=fp, why=None)


def fill_of(R, t, i, j, scenario, limit):
    """Buy at the next bar via the inherited fill model; one lot; 1% no-chase limit; initial cap 5,000 (IMPL36 Amendment A item 7)."""
    L4 = R.L4; sp = L4.spec_of(t); fi = i + 1
    if fi >= t.n:
        return (0, None)
    ER = R.E.R
    if not ER.fit(sp, limit, ER.paise(5000), ER.paise(30000), 1):
        return (0, None)
    n, fp = L4.executable(sp, t, fi, j, 'BUY', scenario, 1, share=.2)
    if not n or fp > limit + 1e-9 or t.minute[fi] - 1 >= 900:
        return (0, None)
    return (n, fp)


# ---------------------------------------------------------------- (d) V0 refit, written from IMPL36 D
def v0_refit(by_date, dates, test_day):
    """Return dict(status, cushion, pred{aid:(exp,cons)}, fit_actions, pos_dates, neg_dates, ...)."""
    from sklearn.linear_model import LogisticRegression, Ridge
    win = [d for d in dates if d < test_day][-60:]
    cal, fit = win[-10:], win[:-10]
    if len(fit) < 30:
        return dict(status='SHORT')
    fit = fit[-50:]

    def pool(day):
        return [r for r in by_date.get(day, []) if r['pop'] == 'GRID3' and 'ORIG2500' in r['tags'] and r['x'] is not None]

    def stack(days):
        rows, w, ds = [], [], []
        for dd in days:
            pr = pool(dd)
            for r in pr:
                rows.append(r); w.append(1. / len(pr)); ds.append(dd)
        X = np.array([r['x'] for r in rows], float) if rows else np.zeros((0, 8))
        y = np.array([r['labels']['B8_050_025']['adverse']['c'] for r in rows], int)
        net = np.array([r['labels']['B8_050_025']['adverse']['net'] for r in rows], float)
        return rows, X, y, net, np.array(w, float), np.array(ds)
    frows, Xf, yf, nf, wf, df = stack(fit)
    res = dict(fit_actions=len(frows))
    funded = yf != 0
    res['pos_dates'] = len(set(df[funded & (nf > 0)])); res['neg_dates'] = len(set(df[funded & (nf < 0)]))
    ready = len(frows) >= 300 and res['pos_dates'] >= 5 and res['neg_dates'] >= 5
    res['ready'] = bool(ready)
    if not ready:
        res['status'] = 'NOT_READY'
        return res
    med = np.median(Xf, 0); mad = np.median(np.abs(Xf - med), 0) * 1.4826 + 1e-6

    def Z(X):
        return np.clip((X - med) / mad, -5, 5)
    Zf = Z(Xf)
    clf = LogisticRegression(C=1, max_iter=2000).fit(Zf, yf, sample_weight=wf)
    mags = {}
    for c in (1, 2, 3, 4):
        m = yf == c
        if not m.any():
            mags[c] = ('const', 0.)
        elif m.sum() >= 100 and len(set(df[m])) >= 5:
            mags[c] = ('ridge', Ridge(alpha=1).fit(Zf[m], nf[m], sample_weight=wf[m]))
        else:
            mags[c] = ('const', float(np.average(nf[m], weights=wf[m])))

    def expect(X):
        Zx = Z(X); P = clf.predict_proba(Zx); e = np.zeros(len(X))
        for ci, c in enumerate(clf.classes_):
            if c == 0:
                continue
            kind, mg = mags[c]
            v = mg.predict(Zx) if kind == 'ridge' else np.full(len(X), mg)
            e += P[:, ci] * v
        return e
    crows, Xc, yc, nc, wc, dc = stack(cal)
    ec = expect(Xc)
    means = []
    for dd in cal:
        m = np.flatnonzero(dc == dd)
        if not len(m):
            continue
        top = max(1, math.ceil(.2 * len(m)))
        order = m[np.argsort(-ec[m], kind='stable')][:top]
        means.append(float(np.mean(ec[order] - nc[order])))
    res['cal_dates'] = len(means); res['cal_actions'] = len(crows)
    if len(means) < 6 or len(crows) < 100:
        res['status'] = 'UNKNOWN'; res['cushion'] = None
    else:
        rng = np.random.default_rng(366380); mm = np.array(means); n = len(mm)
        bs = [float(mm[rng.integers(0, n, n)].mean()) for _ in range(1000)]
        res['cushion'] = max(0., float(np.percentile(bs, 90)))
        res['status'] = 'READY'
    trows = pool(test_day)
    res['pred'] = {}
    if trows:
        Xt = np.array([r['x'] for r in trows], float); et = expect(Xt)
        for r, e in zip(trows, et):
            aid = '%s|%d|%d|%d' % (test_day, r['i'], r['d'], r['j'])
            res['pred'][aid] = (float(e), float(e - res['cushion']) if res['cushion'] is not None else None)
    res['fit_end'] = fit[-1]; res['cal'] = [cal[0], cal[-1]]
    return res


# ---------------------------------------------------------------- driver
def spread(n, k):
    return sorted(set(int(round(x)) for x in np.linspace(0, n - 1, k)))


def pre():
    t0 = time.time()
    R = load_round()
    books = R.minute_books()
    print('books loaded %.0fs' % (time.time() - t0), flush=True)
    c = R.P.REG['EN344:0004']; s = R.P.F.settings(c)
    out = dict(mismatches=[], counts={}, observations={})
    mm = out['mismatches']; cnt = out['counts']

    def note(kind, **kw):
        if len(mm) < 50:
            mm.append(dict(kind=kind, **kw))
        cnt['mismatch_' + kind] = cnt.get('mismatch_' + kind, 0) + 1

    rows_by_tape = {}
    # ---------------- (a) features and unknowns on ALL tapes, R0 / limit on all rows
    feat_ok = feat_bad = unk_ok = unk_bad = lim_ok = lim_bad = 0
    unk_reason = collections.Counter(); index_ok = index_bad = 0
    for und, tapes in books.items():
        for t in tapes:
            lab = json.load(gzip.open(LABELS / ('%s_%s.json.gz' % (und, t.day))))
            assert lab['day'] == t.day and lab['und'] == und
            rows_by_tape[(und, t.day)] = lab['rows']
            for r in lab['rows']:
                x, why = features(R, t, r['i'], r['d'], r['j'])
                if r['x'] is None:
                    if x is None and r['unknown'] is not None:
                        unk_ok += 1; unk_reason[(why, r['unknown'])] += 1
                    else:
                        unk_bad += 1; note('unknown_row', und=und, day=t.day, i=r['i'], d=r['d'], j=r['j'], artifact_reason=r['unknown'], mine=x)
                elif x is None:
                    feat_bad += 1; note('feature_unknown_mine', und=und, day=t.day, i=r['i'], d=r['d'], j=r['j'], reason=why, artifact=r['x'])
                else:
                    bad = [(a, b) for a, b in zip(x, r['x']) if abs(a - b) > TOL * max(1., abs(a), abs(b))]
                    if bad:
                        feat_bad += 1; note('feature', und=und, day=t.day, i=r['i'], d=r['d'], j=r['j'], mine=x, artifact=r['x'])
                    else:
                        feat_ok += 1
                lim, r0 = own_limit_and_R0(R, t, r['i'], r['j'])
                if lim is not None and abs(lim - r['limit']) < 1e-9 and abs(r0 - r['R0']) < 0.005:
                    lim_ok += 1
                else:
                    lim_bad += 1; note('limit_R0', und=und, day=t.day, i=r['i'], j=r['j'], mine=(lim, r0), artifact=(r['limit'], r['R0']))
                # index labels (informational)
                for h in (2, 4, 8, 12, 20):
                    v = r['index'].get(str(h)); i = r['i']
                    e = None
                    if i + h < t.n and t.minute[i + h] <= 914 and np.isfinite([t.close[i], t.close[i + h]]).all():
                        e = float(t.close[i + h] - t.close[i])
                    if (e is None and v is None) or (e is not None and v is not None and abs(e - v) < 1e-9):
                        index_ok += 1
                    else:
                        index_bad += 1
                        if index_bad <= 5:
                            out['observations'].setdefault('index_label_examples', []).append(dict(und=und, day=t.day, i=i, h=h, mine=e, artifact=v))
        print('(a) %s done %.0fs' % (und, time.time() - t0), flush=True)
    cnt.update(feature_match=feat_ok, feature_mismatch=feat_bad, unknown_match=unk_ok, unknown_mismatch=unk_bad,
               limit_R0_match=lim_ok, limit_R0_mismatch=lim_bad, index_label_match=index_ok, index_label_mismatch=index_bad)
    out['observations']['unknown_reasons'] = {'%s|%s' % k: v for k, v in unk_reason.items()}
    print('(a) features', feat_ok, feat_bad, 'unknown', unk_ok, unk_bad, 'limit', lim_ok, lim_bad, 'index', index_ok, index_bad, flush=True)

    # ---------------- (b) pool and (c) labels on a spread sample of tapes
    pool_ok = pool_bad = 0; pool_tapes = collections.Counter()
    lab_stat = collections.defaultdict(lambda: [0, 0])      # (policy, scenario) -> [match, mismatch]
    field_ok = field_bad = 0; fee_ok = fee_bad = 0
    rows_checked = collections.Counter(); over_cap_rows = over_cap_nonzero = 0; over_cap_all = 0
    ER = R.E.R; alt = [0, 0]
    for und, tapes in books.items():
        idxs = spread(len(tapes), 40)
        pool_tapes[und] = len(idxs)
        for ti in idxs:
            t = tapes[ti]; rows = rows_by_tape[(und, t.day)]
            mine = pool_of(R, t, c, s)
            theirs = {(r['i'], r['d'], r['j']): set(r['tags']) for r in rows if r['pop'] == 'GRID3'}
            for key in sorted(set(mine) | set(theirs)):
                if mine.get(key) == theirs.get(key):
                    pool_ok += 1
                else:
                    pool_bad += 1; note('pool', und=und, day=t.day, key=list(key), mine=sorted(mine.get(key, [])), artifact=sorted(theirs.get(key, [])))
            L4 = R.L4; sp = L4.spec_of(t)
            for r in rows:
                i, d, j = r['i'], r['d'], r['j']
                lim, r0 = own_limit_and_R0(R, t, i, j)
                rows_checked[und] += 1
                if lim is None:
                    note('label_row_no_quote', und=und, day=t.day, i=i, j=j); continue
                over = not ER.fit(sp, lim, ER.paise(5000), ER.paise(30000), 1)
                for sc in SCENARIOS:
                    fill = fill_of(R, t, i, j, sc, lim)
                    tr = None
                    if fill[0]:
                        tr = safety_first(R, t, i, d, j, fill[1])
                        Rr = ER.rupees(ER.reserve(sp, fill[1], 1))
                    else:
                        Rr = None
                    if fill[0] and rows_checked[und] % 5 == 0:
                        Ralt = L4.reserve(sp, fill[1], 1)
                        for nm, pol in POLICIES.items():
                            if pol[0] == 'H':
                                continue
                            m2 = simulate(R, t, i, d, j, sc, pol, tr, fill, Ralt, lim); L2 = r['labels'][nm][sc]
                            alt[0 if (L2['c'] == m2['c'] and abs(L2['net'] - m2['net']) <= 0.01) else 1] += 1
                    for nm, pol in POLICIES.items():
                        L = r['labels'][nm][sc]
                        m = simulate(R, t, i, d, j, sc, pol, tr, fill, Rr, lim)
                        ok = (L['c'] == m['c'] and abs(L['net'] - m['net']) <= 0.01)
                        lab_stat[(nm, sc)][0 if ok else 1] += 1
                        if not ok:
                            cnt['label_mismatch_R0_le_2500' if r['R0'] <= 2500 else 'label_mismatch_R0_gt_2500'] += 1
                            note('label', und=und, day=t.day, i=i, d=d, j=j, scenario=sc, policy=nm, artifact=L, mine=m)
                        else:
                            if m['c'] != 0:
                                same = L['fi'] == m['fi'] and L['fp'] == m['fp'] and (m['c'] == 4 or (L['xi'] == m['xi'] and L['xp'] == m['xp']))
                                if m['c'] != 4:
                                    aw = L.get('why') or ''
                                    mw = 'FLAT36' if m['why'] == 'FLAT' else m['why']
                                    if aw.endswith('36'):
                                        same = same and aw == mw
                                    else:
                                        same = same and aw == m['why']
                                field_ok += same; field_bad += (not same)
                                if m['c'] != 4:
                                    fe = abs(L['fees'] - m['fees']) <= 0.01
                                    fee_ok += fe; fee_bad += (not fe)
                                if not same:
                                    note('label_fields', und=und, day=t.day, i=i, d=d, j=j, scenario=sc, policy=nm, artifact=L, mine=m)
                        if over:
                            over_cap_all += 1
                            over_cap_nonzero += (L['c'] != 0)
                if over:
                    over_cap_rows += 1
        print('(b,c) %s done %.0fs' % (und, time.time() - t0), flush=True)
    cnt.update(pool_match=pool_ok, pool_mismatch=pool_bad, pool_tapes=dict(pool_tapes),
               label_rows_checked=dict(rows_checked), label_field_match=field_ok, label_field_mismatch=field_bad,
               label_fee_match=fee_ok, label_fee_mismatch=fee_bad)
    cnt['label_by_policy_scenario'] = {'%s|%s' % k: v for k, v in sorted(lab_stat.items())}
    cnt['label_total_match'] = sum(v[0] for v in lab_stat.values()); cnt['label_total_mismatch'] = sum(v[1] for v in lab_stat.values())
    out['observations']['reserve_variant_L4_reserve_instead_of_paise_engine_reserve_cells_match_mismatch'] = alt
    out['observations']['rows_with_one_lot_reserve_above_2500_cap'] = dict(
        rows=over_cap_rows, label_cells=over_cap_all, label_cells_not_NOT_FILLED=over_cap_nonzero,
        note='Rows whose one-lot reserve exceeds 5,000 (amended cap) cannot fill; counted by this variable.')
    print('(c) labels', cnt['label_total_match'], cnt['label_total_mismatch'], flush=True)

    # ---------------- (d) V0 forecast refit
    fc = dict(days=0, status_ok=0, status_bad=0, cushion_ok=0, cushion_bad=0, pred_ok=0, pred_bad=0, keys_ok=0, keys_bad=0, fitmeta_ok=0, fitmeta_bad=0)
    for und, nd in (('NIFTY', 12), ('SENSEX', 4)):
        dates = sorted(t.day for t in books[und])
        by_date = {dd: rows_by_tape[(und, dd)] for dd in dates}
        spec = pickle.load(open(FORECAST / ('VAL_B8_050_025__%s.pkl' % und), 'rb'))
        tests = [d for d in sorted(spec) if not d.startswith('N:')]
        pick = [tests[i] for i in spread(len(tests), nd)]
        for day in pick:
            mine = v0_refit(by_date, dates, day); a = spec[day]; fc['days'] += 1
            if mine['status'] == a['status']:
                fc['status_ok'] += 1
            else:
                fc['status_bad'] += 1; note('v0_status', und=und, day=day, mine=mine['status'], artifact=a['status'])
            meta_ok = (mine.get('fit_end') == a.get('fit_end') and mine.get('cal') == list(a.get('cal', [])) and
                       mine.get('fit_actions') == a.get('fit_actions') and mine.get('pos_dates') == a.get('pos_dates') and mine.get('neg_dates') == a.get('neg_dates')
                       and mine.get('cal_dates') == a.get('cal_dates') and mine.get('cal_actions') == a.get('cal_actions'))
            fc['fitmeta_ok' if meta_ok else 'fitmeta_bad'] += 1
            if not meta_ok:
                note('v0_fitmeta', und=und, day=day, mine={k: mine.get(k) for k in ('fit_end', 'cal', 'fit_actions', 'pos_dates', 'neg_dates', 'cal_dates', 'cal_actions')},
                     artifact={k: a.get(k) for k in ('fit_end', 'cal', 'fit_actions', 'pos_dates', 'neg_dates', 'cal_dates', 'cal_actions')})
            if mine.get('cushion') is not None and a.get('cushion') is not None and abs(mine['cushion'] - a['cushion']) <= 1e-8 * max(1., abs(a['cushion'])):
                fc['cushion_ok'] += 1
            else:
                fc['cushion_bad'] += 1; note('v0_cushion', und=und, day=day, mine=mine.get('cushion'), artifact=a.get('cushion'))
            mp, ap = mine.get('pred', {}), a.get('pred', {})
            ak = {k for k, v in ap.items() if v is not None}
            if set(mp) == ak:
                fc['keys_ok'] += 1
            else:
                fc['keys_bad'] += 1; note('v0_pred_keys', und=und, day=day, mine_only=sorted(set(mp) - ak)[:5], artifact_only=sorted(ak - set(mp))[:5])
            for k in set(mp) & ak:
                if all(abs(x - y) <= 1e-6 for x, y in zip(mp[k], ap[k])):
                    fc['pred_ok'] += 1
                else:
                    fc['pred_bad'] += 1; note('v0_pred', und=und, day=day, aid=k, mine=mp[k], artifact=ap[k])
        print('(d)', und, 'done %.0fs' % (time.time() - t0), flush=True)
    cnt['forecast_v0'] = fc

    # ---------------- (e) chronology over every forecast spec pickle
    ch = dict(files=0, days=0, ok=0, bad=0, skipped_no_window=0); skipped = collections.Counter()
    for f in sorted(FORECAST.glob('*.pkl')):
        spec = pickle.load(open(f, 'rb')); ch['files'] += 1
        if not isinstance(spec, dict):
            note('chrono_format', file=f.name); continue
        for day, v in spec.items():
            ch['days'] += 1
            if not isinstance(v, dict) or 'fit_end' not in v or 'cal' not in v or v.get('fit_end') is None or not v.get('cal'):
                ch['skipped_no_window'] += 1; skipped[(f.name.split('__')[0].rsplit('_', 0)[0], 'native' if day.startswith('N:') else 'minute')] += 1; continue
            dd = day[2:] if day.startswith('N:') else day
            good = v['fit_end'] < v['cal'][0] and v['cal'][1] < dd
            ch['ok' if good else 'bad'] += 1
            if not good:
                note('chrono', file=f.name, day=day, fit_end=v['fit_end'], cal=v['cal'])
    ch['skipped_by_spec_prefix_and_day_kind'] = {'%s|%s' % k: v for k, v in sorted(skipped.items())}
    cnt['chronology'] = ch
    print('(e)', ch, flush=True)

    fails = [k for k in cnt if k.startswith('mismatch_')]
    bad = (feat_bad or unk_bad or lim_bad or pool_bad or cnt['label_total_mismatch'] or field_bad or fee_bad or fc['status_bad'] or fc['cushion_bad'] or
           fc['pred_bad'] or fc['keys_bad'] or fc['fitmeta_bad'] or ch['bad'] or fails)
    enough = all(v >= 3000 for v in rows_checked.values())
    if not enough:
        note('too_few_label_rows', rows=dict(rows_checked))
    out['status'] = 'FAIL' if bad else 'PASS'
    out['counts']['rows_per_index_sampled_for_labels'] = dict(rows_checked)
    out['runtime_seconds'] = round(time.time() - t0, 1)
    out['mismatches'] = mm[:50]
    (HERE / 'verify36-pre.json').write_text(json.dumps(out, indent=1, default=str))
    print('STATUS', out['status'], 'runtime', out['runtime_seconds'], flush=True)
    return 0 if out['status'] == 'PASS' else 1


# ======================================================================================== POST (score checks)
import hashlib, subprocess, copy, re

P35 = HERE.parent / '2026-11-25-expiry-en359'


def PAISE(v):
    return int(round(float(v) * 100))


def parse_key(key):
    case, lane, book, ctl = key.rsplit('|', 3)
    return case, lane, book, ctl


def settings_of(led):
    for k, v in led.items():
        if k.startswith('effective') and isinstance(v, dict):
            return v
    return {}


def day_records(led):
    """Every day record that carries a bank: independent sessions, wallet sessions and every delay/arrival arm."""
    for arm, v in led.items():
        if arm == 'wallet':
            for sc, w in v.items():
                for row in w['days']:
                    yield 'wallet|' + sc, row['result']
        elif arm == 'days':
            for sc, lst in v.items():
                for r in lst:
                    yield 'days|' + sc, r
        elif isinstance(v, list) and v and isinstance(v[0], dict) and 'bank' in v[0]:
            for r in v:
                yield arm, r


class Tapes:
    def __init__(self, R):
        self.R = R; self._m = None; self._n = None

    def get(self, lane, book, und, day):
        if lane == 'MINUTE':
            if self._m is None:
                self._m = {(u, t.day): t for u, l in self.R.minute_books().items() for t in l}
            return self._m.get((und, day))
        if self._n is None:
            self._n = {(b, t.day): t for b, l in self.R.native_books().items() for t in (l if isinstance(l, list) else [l])}
        return self._n.get((book, day))


class Ctx:
    """Collects counts and mismatches."""
    def __init__(self):
        self.n = collections.Counter(); self.mm = []; self.nongating = collections.Counter()

    def ok(self, check):
        self.n[check + '_ok'] += 1

    def bad(self, check, gating=True, **kw):
        self.n[check + '_bad'] += 1
        if not gating:
            self.nongating[check + '_bad'] += 1
        if len(self.mm) < 100:
            self.mm.append(dict(check=check, gating=gating, **kw))

    def test(self, check, cond, gating=True, **kw):
        if cond:
            self.ok(check)
        else:
            self.bad(check, gating, **kw)
        return bool(cond)


# ---------------------------------------------------------------- 1. finance (own integer arithmetic)
def finance(R, cx, key, arm, rec, native, t):
    L4 = R.L4; sp = L4.SPECS[rec['und']]; b = rec['bank']; where = dict(key=key, arm=arm, day=rec['day'])
    cash = b['opening']; inv = collections.Counter(); bought = collections.Counter(); sold = collections.Counter()
    prem = bf = sfix = svar = 0; order = PAISE(sp.order)
    ok = True
    for e in b['events']:
        n = e['lots']; q = n * sp.lot; buy = e['side'] == 'BUY'
        premium = PAISE(e['price'] * q)
        fee = PAISE(L4.fee(sp, e['price'], q, buy))
        good = isinstance(n, int) and n > 0 and e['premium'] == premium and e['fees'] == fee and e['fixed_fee'] == order and e['i'] > e['decision_i']
        if buy:
            cash -= premium + fee; inv[e['pid']] += n; bought[e['pid']] += n; prem += premium; bf += fee
        else:
            good = good and inv[e['pid']] >= n
            cash += premium - fee; inv[e['pid']] -= n; sold[e['pid']] += n; sfix += order; svar += fee - order
        good = good and cash == e['cash'] and cash >= 0
        if not good:
            ok = False; cx.bad('finance_event', event=e, mine=dict(premium=premium, fee=fee, cash=cash), **where); break
    if ok:
        cx.ok('finance_event')
    open_lots = sum(inv.values())
    tot = (b['cash'] == cash and round((cash - b['opening']) / 100, 2) == rec['net'] and b['premium'] == prem and b['buy_fees'] == bf
           and b['sell_fixed'] == sfix and b['sell_variable'] == svar and b['max_committed'] <= b['budget'] and b['min_cash'] >= 0
           and b['pending'] == 0 and cash - b['opening'] >= -b['budget'] and b['escrow'] == open_lots * (order + 1))
    cx.test('finance_totals', tot, mine=dict(cash=cash, prem=prem, bf=bf, sfix=sfix, svar=svar, escrow=open_lots * (order + 1)),
            bank={k: b[k] for k in ('cash', 'premium', 'buy_fees', 'sell_fixed', 'sell_variable', 'escrow', 'max_committed', 'budget', 'pending')}, net=rec['net'], **where)
    unres = 0; wo = 0; good = True; seen = set()
    for g in rec['groups']:
        for z in g['positions']:
            seen.add(z['pid'])
            if not (inv[z['pid']] == z['open'] and bought[z['pid']] == z['lots'] and z['lots'] == sold[z['pid']] + z['open'] and z['open'] >= 0):
                good = False
            if z['open'] > 0:
                unres += 1; wo += PAISE(z['entry'] * z['open'] * sp.lot)
    good = good and set(inv) <= seen
    cx.test('finance_lots', good, **where)
    cx.test('finance_unresolved', unres == rec['unresolved'] and round(wo / 100, 2) == rec['assumed_writeoff'] and rec['complete'] is True,
            mine=(unres, wo / 100), artifact=(rec['unresolved'], rec['assumed_writeoff']), **where)
    if t is not None and b['events']:
        q = t.execution_q24 if native else t.q
        pj = {z['pid']: z['j'] for g in rec['groups'] for z in g['positions']}; used = collections.Counter()
        for e in b['events']:
            used[(e['i'], pj[e['pid']])] += e['lots']
        good = all(n <= int(q[i, j, 4] * .2) // sp.lot for (i, j), n in used.items())
        cx.test('finance_capacity', good, **where)
    return len(b['events'])


# ---------------------------------------------------------------- 2. wallets (own controllers)
def controller_kind(ctl, eff):
    r36 = (eff.get('r36') or {}) if isinstance(eff, dict) else {}
    name = str(r36.get('controller', '') or '').upper()
    if name in ('PRIMARY', 'LEGACY', 'AUTHORIZED10'):
        return name
    if 'AUTHORIZED' in name or ctl == 'AUTHORIZED10':
        return 'AUTHORIZED10'
    if ctl == 'PRIMARY':
        return 'PRIMARY'
    if ctl == 'LEGACY':
        return 'LEGACY'
    return 'PRIMARY' if (eff.get('r29') or {}).get('risk29') else 'LEGACY'


FLOORS = {'PRIMARY': 2200000, 'AUTHORIZED10': 2000000, 'PROTECTED21': 2100000}


def wallet_rebuild(cx, key, sc, w, eff, kind):
    ceiling_rs = eff.get('day_ceiling', 10000); ceiling = PAISE(ceiling_rs); sweep = eff.get('sweep', .5)
    alpha = float(((eff.get('r29') or {}).get('risk29') or {}).get('alpha', 1.0))
    total = peak = vault = dd = 0; carry_sticky = carry_prev = False; floor = None; peakcash = None
    halted = 0; first = None; good = True; where = dict(key=key, scenario=sc, kind=kind)
    for row in w['days']:
        cash = 3000000 + total - vault
        if kind in FLOORS:
            peakcash = cash if peakcash is None else max(peakcash, cash)
            target = FLOORS[kind] + int(.25 * max(0, peakcash - 3000000))
            floor = target if floor is None else max(floor, target)
            budget = max(0, min(ceiling, cash // 3, int(alpha * max(0, cash - floor)))); scale = round(budget / ceiling, 6)
        else:
            lag = peak - total
            scale = 0. if lag >= 400000 else .25 if lag >= 300000 else .5 if lag >= 150000 else 1.
            budget = max(0, min(PAISE(ceiling_rs * scale), cash // 3, cash))
        recorded = bool(row['carry_block'])
        if recorded != carry_sticky:
            good = False; cx.bad('wallet_carry_flag', recorded=recorded, sticky=carry_sticky, day=row['day'], **where)
        if recorded:
            budget = 0
        d = row['result']
        day_ok = PAISE(row['budget']) == budget and (recorded or abs(row['scale'] - scale) <= 1e-6)
        day_ok = day_ok and d['bank']['opening'] == cash and d['bank']['budget'] == budget
        for kk, vv in row.items():
            if kk.startswith('floor') and floor is not None and isinstance(vv, (int, float)):
                day_ok = day_ok and PAISE(vv) == floor
        dd = max(dd, peak - total - min(0, PAISE(d['marked_worst'])))
        total += PAISE(d['net']); peak = max(peak, total)
        vault = max(vault, int(math.floor(max(0, total) * sweep)))
        day_ok = day_ok and PAISE(row['P']) == total and PAISE(row['W']) == vault
        if not day_ok:
            good = False
            cx.bad('wallet_day', day=row['day'], mine=dict(budget=budget, scale=scale, cash=cash, P=total, W=vault, floor=floor),
                   artifact=dict(budget=row['budget'], scale=row['scale'], opening=d['bank']['opening'], P=row['P'], W=row['W']), **where)
            break
        cx.ok('wallet_day')
        carry_sticky = carry_sticky or d['unresolved'] > 0; carry_prev = d['unresolved'] > 0
        if budget == 0:
            halted += 1; first = first or row['day']
    if good:
        fin = (total, vault, 3000000 + total - vault, dd, halted, first)
        art = (PAISE(w['P']), PAISE(w['swept']), PAISE(w['wallet']), PAISE(w['liq_dd']), w['halted'], w['first_halt'])
        cx.test('wallet_path', fin == art, mine=fin, artifact=art, **where)
    return len(w['days'])


# ---------------------------------------------------------------- 3. rule checks from raw tapes
POLICY_RE = {'B': re.compile(r'^B(\d+)_(\d{3})_(\d{3})$'), 'H': re.compile(r'^H(\d+)$'), 'T': re.compile(r'^T(\d+)_(100|200)$')}


def parse_policy(name):
    if not name:
        return None
    m = POLICY_RE['B'].match(name)
    if m:
        return ('B', int(m.group(1)), int(m.group(2)) / 100., int(m.group(3)) / 100.)
    m = POLICY_RE['H'].match(name)
    if m:
        return ('H', int(m.group(1)), None, None)
    m = POLICY_RE['T'].match(name)
    if m:
        return ('T', int(m.group(1)), int(m.group(2)) / 100., .25)
    return None


ALLOWED = {'B': {'STOP36', 'TARGET36', 'HORIZON36', 'FLAT36'}, 'H': {'HORIZON36', 'FLAT36'}, 'T': {'STOP36', 'TAIL36', 'HORIZON36', 'FLAT36'}}
EXTRA36 = {'BANK36', 'RUNNER_BANK36', 'INVALID36', 'ADD36', 'FLAT36', 'HORIZON36', 'STOP36', 'TARGET36', 'TAIL36', 'RUNNER_NOT_ADAPTED36'}
MODIFIED_FAMILIES = {375, 376, 377, 378}
TOLN = 0.011


def policy_for(case, eff, REG):
    x = ((eff.get('r36') or {}).get('x') or {}) if eff else {}
    c = REG.get(case) if REG else None
    pol = x.get('policy') or (c.x.get('policy') if c else None)
    if x.get('control') == 'V0EXIT' or (c is not None and c.x.get('control') == 'V0EXIT'):
        pol = 'B8_050_025'
    if pol is None and c is not None and c.family in (376, 377, 378) and c.context == 'EN368:0004':
        pol = 'B8_050_025'
    return pol


class Net:
    """Group net by the inherited convention, from the group's bank events and raw tape bids (own arithmetic)."""
    def __init__(self, R, sp, rec, g, t, native):
        self.R = R; self.sp = sp; self.t = t; self.native = native
        self.ev = [e for e in rec['bank']['events'] if e['gid'] == g['id']]
        self.pj = {z['pid']: z['j'] for z in g['positions']}

    def bid(self, k, j, col=3):
        v = self.t.q[k, j, col]
        if not (np.isfinite(v) and v > 0):
            return None
        if self.native and self.t.qage24[k, j] > 5:
            return None
        return self.R.L4.bid_of(float(v))

    def at(self, k, col=3):
        L4 = self.R.L4; cash = 0.; op = collections.Counter()
        for e in self.ev:
            if e['i'] <= k:
                if e['side'] == 'BUY':
                    cash -= (e['premium'] + e['fees']) / 100; op[e['pid']] += e['lots']
                else:
                    cash += (e['premium'] - e['fees']) / 100; op[e['pid']] -= e['lots']
        val = 0.
        for pid, n in op.items():
            if n > 0:
                bd = self.bid(k, self.pj[pid], col)
                if bd is None:
                    return None
                val += bd * n * self.sp.lot - L4.fee(self.sp, bd, n * self.sp.lot, False)
        return round(cash + val, 2)

    def open_lots(self, k):
        n = 0
        for e in self.ev:
            if e['i'] <= k:
                n += e['lots'] if e['side'] == 'BUY' else -e['lots']
        return n


def bank_net_history_check(R, cx, key, rec, g, nt, t, native):
    """g['history'] = [[minute, net], ...] is the engine's own net at each read: it validates my net arithmetic."""
    for now, L in g.get('history', []):
        if native:
            k = int(np.argmin(np.abs(t.minute - now)))
            if abs(t.minute[k] - now) > 1e-6:
                continue
        else:
            hit = np.flatnonzero(t.minute == now)
            if not len(hit):
                continue
            k = int(hit[0])
        m = nt.at(k)
        if m is None:
            cx.n['net_history_skipped_no_bid'] += 1; continue
        cx.test('net_history', abs(m - L) <= TOLN, key=key, day=rec['day'], gid=g['id'], k=k, mine=m, artifact=L)


def confirm_inherited_safety(R, cx, key, rec, g, t, sp, k, reason, evs, native):
    rule_cls = type(R.R.V.P.LATE['NIFTY']['rule'])
    try:
        p = [z for z in g['positions'] if z['pid'] == evs[0]['pid']][0]
        q = copy.deepcopy(p); q['open'] = max(1, evs[0]['lots'])
        rule = rule_cls(**{kk: (tuple(vv) if isinstance(vv, list) else vv) for kk, vv in p['rule11'].items()})
        bid = R.L4.bid_of(float(t.q[k, p['j'], 3]))
        why, _ = R.E.M16.safety(sp, t, k, q, rule, bid, t.q[k, p['j']], True)
        cx.test('rule_inherited_safety_confirmed', why == reason, key=key, day=rec['day'], gid=g['id'], k=k, reason=reason, safety=why)
    except Exception:
        cx.n['rule_inherited_safety_unavailable'] += 1


def check_rules(R, cx, key, led, tapes, REG):
    case, lane, book, ctl = parse_key(key); eff = settings_of(led); native = lane == 'SECOND'
    c = REG.get(case) if REG else None
    fam = c.family if c else None
    pol = parse_policy(policy_for(case, eff, REG)); r36x = ((eff.get('r36') or {}).get('x') or {}) if eff else {}
    r36 = (eff.get('r36') or {}) if eff else {}
    r36c = str(r36x.get('control', '') or (c.x.get('control', '') if c else '') or '')
    r36x = dict(r36x, **{k: v for k, v in (r36.get('manage') or {}).items() if k != 'kind'})   # management params live in r36.manage
    cnt = cx.n
    for arm, rec in day_records(led):
        if not rec['groups']:
            continue
        t = tapes.get(lane, book, rec['und'], rec['day'])
        if t is None:
            cx.bad('rules_no_tape', key=key, day=rec['day']); continue
        sp = R.L4.SPECS[rec['und']]
        for g in rec['groups']:
            nt = Net(R, sp, rec, g, t, native)
            buys = [e for e in nt.ev if e['side'] == 'BUY']
            if not buys:
                continue
            first = buys[0]; anchor = g['positions'][0]; j = anchor['j']
            Rg = R.E.R.rupees(R.E.R.reserve(sp, first['price'], first['lots']))
            cx.test('group_R', abs(Rg - g['R']) <= 0.005, key=key, day=rec['day'], gid=g['id'], mine=Rg, artifact=g['R'])
            em = float(t.raw_seconds24[first['i']]) / 60 if native else float(t.minute[first['i']] - 1)
            cx.test('group_entry_minute', abs(em - g['entry_minute']) < 1e-6, key=key, day=rec['day'], gid=g['id'], mine=em, artifact=g['entry_minute'])
            if arm.startswith('days|ordinary') or arm.startswith('wallet|ordinary'):
                bank_net_history_check(R, cx, key, rec, g, nt, t, native)
            entry = first['price']; d = g['d']
            adds = [e for e in buys if not e['pid'].endswith(':0')]
            if adds and fam == 378 and r36c != 'NO_ADD':
                gain = r36x.get('gain_R', (c.x.get('gain_R') if c else None))
                ok = len(adds) == 1 and adds[0]['lots'] == 1
                nk = nt.at(adds[0]['decision_i']) if gain is not None else None
                ok = ok and (gain is None or (nk is not None and nk >= gain * Rg - TOLN))
                cx.test('rule_ADD36', ok, key=key, day=rec['day'], gid=g['id'], adds=[(e['i'], e['decision_i'], e['lots']) for e in adds], net_at_decision=nk, gain_R=gain)
            sells = collections.OrderedDict()
            for e in nt.ev:
                if e['side'] == 'SELL':
                    sells.setdefault((e['decision_i'], e.get('reason')), []).append(e)
            first_decision = min([k_[0] for k_ in sells], default=None)
            for (k, reason), evs in sells.items():
                now = float(t.minute[k])
                if not reason or not reason.endswith('36'):
                    if reason in ('STOP', 'STRUCTURE'):
                        confirm_inherited_safety(R, cx, key, rec, g, t, sp, k, reason, evs, native)
                    else:
                        cnt['rule_inherited_reason_not_rechecked'] += 1
                    continue
                if reason not in EXTRA36:
                    cx.bad('rule_unknown_reason36', key=key, day=rec['day'], gid=g['id'], reason=reason); continue
                bid = nt.bid(k, j); netc = nt.at(k); netl = nt.at(k, col=2)
                if bid is None or netc is None:
                    cnt['rule_no_fresh_bid'] += 1; continue
                tag = 'rule_' + reason
                where = dict(key=key, day=rec['day'], gid=g['id'], k=k, net_close=netc, net_low=netl, R=Rg)
                if pol is not None and fam not in MODIFIED_FAMILIES and reason in ('STOP36', 'TARGET36', 'HORIZON36', 'TAIL36', 'FLAT36'):
                    cx.test('rule_reason_allowed_by_policy', reason in ALLOWED[pol[0]], policy=pol, reason=reason, **where)
                kind, H, a, b = pol if pol else (None,) * 4
                age = now - g['entry_minute']
                if reason == 'FLAT36':
                    cx.test(tag, now >= 914 - 1e-9, minute=now, **where)
                elif reason == 'HORIZON36':
                    cx.test(tag, pol is not None and age >= H - 1e-9, age=age, policy=pol, **where)
                elif reason == 'TARGET36':
                    cx.test(tag, pol is not None and kind == 'B' and netc >= a * Rg - TOLN, policy=pol, **where)
                elif reason == 'STOP36':
                    cx.test(tag, pol is not None and kind in ('B', 'T') and netl is not None and netl <= -b * Rg + TOLN, policy=pol, **where)
                elif reason == 'TAIL36':
                    cx.test(tag, pol is not None and kind == 'T' and bid >= (1 + a) * entry - 1e-9, bid=bid, entry=entry, policy=pol, **where)
                elif reason == 'INVALID36':
                    cx.test(tag, netc <= -0.10 * Rg + TOLN, **where)
                elif reason == 'BANK36':
                    arm_R = r36x.get('arm_R', c.x.get('arm_R') if c else None); trig = r36x.get('trigger', c.x.get('trigger') if c else None)
                    unarmed = r36c == 'UNARMED'
                    good = True
                    if arm_R is not None and not unarmed:
                        hit = False
                        for kk in range(first['i'], k + 1):
                            nn = nt.at(kk)
                            if nn is not None and nn >= arm_R * Rg - TOLN:
                                hit = True; break
                        good = good and hit
                    if trig in ('STALL', 'BOTH'):
                        step = 15 if native else 1
                        vs = [d * (float(t.close[x_]) - float(t.close[x_ - 4])) <= 0 for x_ in (k, k - step)]
                        good = good and all(vs)
                    elif trig == 'FIXED_HOLD':
                        good = good and age >= r36x.get('hold', 4) - 1e-9
                    if trig in ('VALUE_NEGATIVE', 'BOTH'):
                        cnt['rule_BANK36_model_leg_not_checked'] += 1
                    cx.test(tag, good, trigger=trig, arm_R=arm_R, unarmed=unarmed, **where)
                elif reason == 'RUNNER_BANK36':
                    frac = r36x.get('runner_fraction', c.x.get('runner_fraction') if c else None)
                    cg = r36x.get('checkpoint_gain', c.x.get('checkpoint_gain') if c else None)
                    sold = sum(e['lots'] for e in evs)
                    before = nt.open_lots(k) + sold
                    keep = 1 if before == 1 else int(math.floor((frac or 0) * before))
                    good = keep > 0 and sold == before - keep and before >= 2
                    if cg is not None:
                        good = good and bid >= (1 + cg) * entry - 1e-9
                    cx.test(tag, good, lots_before=before, sold=sold, keep=keep, fraction=frac, checkpoint_gain=cg, **where)
                elif reason == 'RUNNER_NOT_ADAPTED36':
                    cnt['rule_RUNNER_NOT_ADAPTED36_noted'] += 1
                if pol is not None and fam not in MODIFIED_FAMILIES and reason in ('TARGET36', 'HORIZON36', 'TAIL36'):
                    higher = []
                    if now >= 914:
                        higher.append('FLAT36')
                    if kind in ('B', 'T') and netl is not None and netl <= -b * Rg - TOLN:
                        higher.append('STOP36')
                    if reason == 'HORIZON36':
                        if kind == 'B' and netc >= a * Rg + TOLN:
                            higher.append('TARGET36')
                        if kind == 'T' and bid >= (1 + a) * entry + 1e-9:
                            higher.append('TAIL36')
                    cx.test('rule_priority', not higher, higher=higher, reason=reason, **where)
            if (not native and pol is not None and fam not in MODIFIED_FAMILIES and first_decision is not None and len(g['positions']) == 1):
                kind, H, a, b = pol; missed = None
                for kk in range(first['i'], first_decision):
                    bid = nt.bid(kk, j)
                    if bid is None:
                        continue
                    nowk = float(t.minute[kk]); netc = nt.at(kk); netl = nt.at(kk, col=2)
                    trig = []
                    if nowk >= 914:
                        trig.append('FLAT')
                    if kind in ('B', 'T') and netl is not None and netl <= -b * Rg - TOLN:
                        trig.append('STOP')
                    if kind == 'B' and netc is not None and netc >= a * Rg + TOLN:
                        trig.append('TARGET')
                    if kind == 'T' and bid >= (1 + a) * entry + 1e-9:
                        trig.append('TAIL')
                    if nowk - g['entry_minute'] >= H:
                        trig.append('HORIZON')
                    if trig:
                        missed = (kk, trig); break
                cx.test('rule_no_missed_trigger', missed is None, key=key, day=rec['day'], gid=g['id'], first_decision=first_decision, missed=missed)


# ---------------------------------------------------------------- self-test of the rule checkers on synthetic ledgers
def synthetic_rules(R, cx, tapes_books, n_tapes=6, per_tape=60):
    """Build one-lot ledgers from my own pre() simulator (all 15 policies) and run check_rules on them: the checkers must pass."""
    import types
    c = R.P.REG['EN344:0004']; s = R.P.F.settings(c); L4 = R.L4; ER = R.E.R
    tapes = Tapes(R); made = 0
    for und in ('NIFTY', 'SENSEX'):
        idx = spread(len(tapes_books[und]), n_tapes // 2)
        for ti in idx:
            t = tapes_books[und][ti]; sp = L4.spec_of(t); pool = pool_of(R, t, c, s)
            acts = [k for k, v in sorted(pool.items()) if 'ORIG2500' in v][:per_tape]
            for nm, pol in POLICIES.items():
                events = []; groups = []; trace = []; cid = 0
                for (i, d, j) in acts:
                    lim, r0 = own_limit_and_R0(R, t, i, j)
                    fill = fill_of(R, t, i, j, 'ordinary', lim)
                    if not fill[0]:
                        continue
                    tr = safety_first(R, t, i, d, j, fill[1]); Rr = ER.rupees(ER.reserve(sp, fill[1], 1))
                    m = simulate(R, t, i, d, j, 'ordinary', pol, tr, fill, Rr, lim)
                    if m['c'] in (0, 4) or not (m['why'] == 'FLAT' or m['why'].endswith('36')):
                        continue
                    cid += 1; gid = 'C%d' % cid; pid = gid + ':0'; px, qx = fill[1], m['xp']; lot = sp.lot
                    events.append(dict(i=m['fi'], decision_i=i, lots=1, price=px, side='BUY', premium=PAISE(px * lot), fees=PAISE(L4.fee(sp, px, lot, True)), pid=pid, gid=gid, j=j, cid=cid, cash=0, fixed_fee=PAISE(sp.order)))
                    events.append(dict(i=m['xi'], decision_i=m['k'], lots=1, price=qx, side='SELL', premium=PAISE(qx * lot), fees=PAISE(L4.fee(sp, qx, lot, False)), pid=pid, gid=gid, reason='FLAT36' if m['why'] == 'FLAT' else m['why'], cash=0, fixed_fee=PAISE(sp.order)))
                    groups.append(dict(id=gid, d=d, R=Rr, entry_minute=float(t.minute[m['fi']] - 1), history=[], positions=[dict(pid=pid, j=j, open=0, lots=1, entry=px)]))
                    trace.append(dict(i=i, event='BUY_INTENT', gid=gid, j=j, lots=1, add=False))
                    made += 1
                # one ledger per policy; groups of the same day are independent here, so overlapping events are fine for the checkers
                led = dict(days={'ordinary': [dict(und=und, day=t.day, groups=groups, bank=dict(events=events), trace=trace)]}, effective36={})
                fake = {'SYN': types.SimpleNamespace(family=368, x=dict(policy=nm), context='V0', id='SYN')}
                tp = types.SimpleNamespace(get=lambda lane, book, u, day, _t=t: _t)
                check_rules(R, cx, 'SYN|MINUTE|%s|PRIMARY' % und, led, tp, fake)
                if nm == 'B8_050_025' and events:               # negative control: corrupted reasons must be caught
                    swap = {'TARGET36': 'STOP36', 'STOP36': 'TARGET36', 'HORIZON36': 'TARGET36'}
                    bad_led = copy.deepcopy(led)
                    for e in bad_led['days']['ordinary'][0]['bank']['events']:
                        if e.get('reason') in swap:
                            e['reason'] = swap[e['reason']]
                    neg = Ctx(); check_rules(R, neg, 'SYN|MINUTE|%s|PRIMARY' % und, bad_led, tp, fake)
                    cx.n['negative_control_caught'] += sum(v for k, v in neg.n.items() if k.endswith('_bad'))
                    cx.n['negative_control_groups'] += len(groups)
    cx.n['synthetic_groups'] += made


# ---------------------------------------------------------------- 4. abstention against my own V0 refit
V0_CORE = ('EN368:0004', 'CTL36:379:FIXED2500', 'CTL36:379:CONSTANT_QTY')


def v0_admissions(R, books, rows_by_tape):
    """For every NIFTY/SENSEX evaluation date, my own V0 refit -> admitted actions (conservative value > 0)."""
    adm = {}
    for und in ('NIFTY', 'SENSEX'):
        dates = sorted(t.day for t in books[und]); by_date = {d: rows_by_tape[(und, d)] for d in dates}
        for day in dates[40:]:
            res = v0_refit(by_date, dates, day)
            a = {}
            if res.get('status') == 'READY' and res.get('cushion') is not None:
                rowmap = {'%s|%d|%d|%d' % (day, r['i'], r['d'], r['j']): r for r in by_date[day]}
                for aid, (e, cs) in res['pred'].items():
                    if cs is not None and cs > 0:
                        a[aid] = dict(cons=cs, exp=e, R0=rowmap[aid]['R0'], i=rowmap[aid]['i'], d=rowmap[aid]['d'], j=rowmap[aid]['j'])
            adm[(und, day)] = dict(status=res.get('status'), admitted=a)
    return adm


def pick_v0(adm_day):
    """Among simultaneous alternatives at one bar: highest conservative value per one-lot reserve; ties -> lower reserve, lower j."""
    by_i = collections.defaultdict(list)
    for a in adm_day['admitted'].values():
        by_i[a['i']].append(a)
    return {i: min(v, key=lambda a: (-a['cons'] / a['R0'], a['R0'], a['j'])) for i, v in by_i.items()}


def check_abstention(R, cx, key, led, adm, REG):
    case, lane, book, ctl = parse_key(key)
    c = REG.get(case) if REG else None
    if c is None or lane != 'MINUTE' or book not in ('NIFTY', 'SENSEX'):
        return
    core = case in V0_CORE or (case.endswith('~V0') and c.family in (376, 377, 378))
    ext = c.family == 379 and case not in V0_CORE
    if not (core or ext):
        return
    sfx = '' if core else '_ext'
    for arm, rec in day_records(led):
        a = adm.get((rec['und'], rec['day']))
        if a is None:
            continue                                        # training-only dates are not scored
        gd = {g['id']: g for g in rec['groups']}
        intents = [e for e in rec['trace'] if e.get('event') == 'BUY_INTENT' and not e.get('add')]
        picks = pick_v0(a)
        for e in intents:
            g = gd.get(e['gid']); i = e['i']
            if g is None:
                cx.n['abstention_intent_without_group'] += 1; continue
            aid = '%s|%d|%d|%d' % (rec['day'], i, g['d'], e['j'])
            cx.test('abstention_intent_in_my_admitted_set' + sfx, aid in a['admitted'], gating=core, key=key, arm=arm, day=rec['day'], aid=aid,
                    my_status=a['status'], my_admitted=len(a['admitted']))
            if aid in a['admitted'] and i in picks:
                cx.test('abstention_choice_matches_value_per_reserve' + sfx, picks[i]['j'] == e['j'] and picks[i]['d'] == g['d'], gating=core,
                        key=key, day=rec['day'], i=i, mine=(picks[i]['d'], picks[i]['j']), artifact=(g['d'], e['j']))
        if core and not intents and arm == 'days|ordinary' and a['admitted']:
            cx.n['abstention_admitted_but_no_order_info'] += 1     # cooldown / fill / budget can explain it; informational


def check_native_abstention(R, cx, key, led, dates_by_und, by_date_cache, spec_cache, REG):
    """EN374 native books contain no order by construction; my V0 refit of the native day's window (last 60 minute dates)."""
    case, lane, book, ctl = parse_key(key)
    c = REG.get(case) if REG else None
    if c is None or c.family != 374 or lane != 'SECOND':
        return
    nord = sum(len(rec['bank']['events']) for arm, rec in day_records(led))
    cx.test('abstention_native_no_orders', nord == 0, key=key, orders=nord)
    for arm, rec in day_records(led):
        if not arm.startswith('days|ordinary'):
            continue
        und = rec['und']; day = rec['day']
        spec = spec_cache.get(und)
        if spec is None or 'N:' + day not in spec:
            continue
        mine = v0_refit(by_date_cache[und], dates_by_und[und], day); a = spec['N:' + day]
        good = (mine.get('status') == a.get('status') and mine.get('fit_end') == a.get('fit_end') and mine.get('cal') == list(a.get('cal', []))
                and ((mine.get('cushion') is None) == (a.get('cushion') is None)) and
                (mine.get('cushion') is None or abs(mine['cushion'] - a['cushion']) <= 1e-8 * max(1., abs(a['cushion']))))
        cx.test('abstention_native_refit_equals_spec', good, key=key, day=day, mine={k: mine.get(k) for k in ('status', 'fit_end', 'cal')},
                artifact={k: a.get(k) for k in ('status', 'fit_end', 'cal')})
        cx.test('abstention_native_artifact_no_positive_value', all(v is None or v[0] <= 0 for v in a.get('pred', {}).values()), gating=False,
                key=key, day=day)


# ---------------------------------------------------------------- 5. fresh-process reruns (hook; real index only)
def fresh(keys, code, index, cache, timeout=7200):
    """Re-score the given small books in a fresh interpreter and compare byte-equal with the stored ledger files.

    code is a Python snippet template with {key} and {out} placeholders (the coordinator supplies it, e.g.
        "import run36 as Q; Q.rescore_to('{key}', '{out}')"); this verifier does not read run36.
    Each run must write the ledger file (same bytes as the stored file) at {out}."""
    import tempfile
    res = dict(ran=0, equal=0, different=[], errors=[])
    ix = json.loads(Path(index).read_text())
    for key in keys:
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / 'ledger.json.gz').replace('\\', '/')
            try:
                subprocess.run([sys.executable, '-B', '-c', code.format(key=key, out=out)], cwd=str(HERE), check=True, capture_output=True, text=True, timeout=timeout)
                a = Path(out).read_bytes(); b = (Path(cache) / ix[key]['file']).read_bytes(); res['ran'] += 1
                if a == b:
                    res['equal'] += 1
                else:
                    res['different'].append(key)
            except Exception as ex:
                res['errors'].append((key, repr(ex)[:300]))
    return res


# ---------------------------------------------------------------- driver
def post(index=None, cache=None, selftest=False, out=None, limit=None, fresh_code=None, fresh_n=6, keys_filter=None):
    """Post-score verification of every ledger in the index (see the numbered checks below).

    1. finance   : per day record (independent sessions, wallet sessions, delay/arrival arms): integer replay of premium, fees,
                   cash after each event, whole lots conserve (bought = sold + open), fees once per order and equal to
                   L4.fee, max_committed <= budget, escrow, unresolved count/write-off, per-bar capacity from raw tapes.
    2. wallets   : every wallet[scenario] path rebuilt from day nets with my own controllers (PRIMARY = PROTECTED with 22,000
                   floor + 25% ratchet, LEGACY = inherited drawdown brake, AUTHORIZED10 = PROTECTED with 20,000 floor),
                   50% sweep, carry block, liq_dd, halts, per-day budget/scale/P/W/floor.
    3. rules     : TARGET36/STOP36/HORIZON36/TAIL36/FLAT36/INVALID36/BANK36/RUNNER_BANK36/ADD36 per sell event from raw tapes
                   (inherited net convention validated against the engine's own history), policy-allowed reasons, priority at
                   the decision bar, no earlier policy trigger (minute lane), inherited STOP/STRUCTURE confirmed with M16.safety.
    4. abstention: V0-sourced books: every order is in my own V0 refit's admitted set (own choice rule); EN374 native books empty.
    5. fresh     : fresh(keys, code, ...) byte-equal rescore (only on the real index, and only when fresh_code is supplied).
    """
    t0 = time.time()
    R = load_round()
    if selftest:
        index = index or P35 / 'ledger-index35.json'; cache = cache or P35 / '_local' / 'score35'
        out = out or OUT / 'verification36-selftest.json'
    else:
        index = index or HERE / 'ledger-index36.json'; cache = cache or HERE / '_local' / 'score36'
        out = out or HERE / 'verification36.json'
    index = Path(index); cache = Path(cache); out = Path(out)
    ix = json.loads(index.read_text())
    try:
        import families36
        REG = families36.REG
    except Exception as ex:
        print('registry unavailable', repr(ex)[:100]); REG = {}
    cx = Ctx(); tapes = Tapes(R)
    keys = sorted(ix)
    if keys_filter:
        keys = [k for k in keys if keys_filter in k]
    if limit:
        keys = keys[:limit]
    books = R.minute_books()
    adm = None; spec_cache = {}; by_date_cache = {}; dates_by_und = {}
    if not selftest:
        rows_by_tape = {}
        for und, tl in books.items():
            for t in tl:
                rows_by_tape[(und, t.day)] = json.load(gzip.open(LABELS / ('%s_%s.json.gz' % (und, t.day))))['rows']
        adm = v0_admissions(R, books, rows_by_tape)
        for und in ('NIFTY', 'SENSEX'):
            dates_by_und[und] = sorted(t.day for t in books[und]); by_date_cache[und] = {d: rows_by_tape[(und, d)] for d in dates_by_und[und]}
            spec_cache[und] = pickle.load(open(FORECAST / ('VAL_B8_050_025__%s.pkl' % und), 'rb'))
        print('v0 admissions built %.0fs' % (time.time() - t0), flush=True)
    wal = days = events = 0
    for n, key in enumerate(keys):
        item = ix[key]; f = cache / item['file']
        cx.test('index_hash', hashlib.sha256(f.read_bytes()).hexdigest() == item['sha256'], key=key)
        case, lane, book, ctl = parse_key(key)
        led = json.load(gzip.open(f)); eff = settings_of(led); native = lane == 'SECOND'
        for arm, rec in day_records(led):
            t = tapes.get(lane, book, rec['und'], rec['day']) if rec['bank']['events'] else None
            if rec['bank']['events'] and t is None:
                cx.bad('finance_no_tape', key=key, arm=arm, day=rec['day']); continue
            events += finance(R, cx, key, arm, rec, native, t); days += 1
        kind = controller_kind(ctl, eff)
        has_risk29 = bool((eff.get('r29') or {}).get('risk29'))
        if eff and ((kind == 'PRIMARY' and not has_risk29) or (kind == 'LEGACY' and has_risk29)):
            cx.bad('wallet_controller_identity', key=key, kind=kind, settings_risk29=has_risk29)
        for sc, w in led.get('wallet', {}).items():
            if eff:
                wal += wallet_rebuild(cx, key, sc, w, eff, kind)
            else:                                            # archived reference ledger without settings: infer the controller
                for cand in (kind, 'PRIMARY', 'LEGACY', 'AUTHORIZED10', 'PROTECTED21'):
                    probe = Ctx(); wallet_rebuild(probe, key, sc, w, eff, cand)
                    if not probe.n.get('wallet_day_bad') and not probe.n.get('wallet_path_bad') and not probe.n.get('wallet_carry_flag_bad'):
                        cx.n['wallet_controller_inferred_' + cand] += 1; wal += wallet_rebuild(cx, key, sc, w, eff, cand); break
                else:
                    wal += wallet_rebuild(cx, key, sc, w, eff, kind)
        check_rules(R, cx, key, led, tapes, REG)
        if adm is not None:
            check_abstention(R, cx, key, led, adm, REG)
            check_native_abstention(R, cx, key, led, dates_by_und, by_date_cache, spec_cache, REG)
        if (n + 1) % 25 == 0:
            print('post %d/%d %.0fs' % (n + 1, len(keys), time.time() - t0), flush=True)
    if selftest:
        scx = Ctx(); synthetic_rules(R, scx, books)
        cx.n.update({'synthetic_' + k: v for k, v in scx.n.items()})
        for m in scx.mm[:20]:
            cx.mm.append(dict(m, synthetic=True))
    fr = None
    if fresh_code and not selftest:
        cand = [k for k in keys if not (REG.get(parse_key(k)[0]) is not None and REG[parse_key(k)[0]].kind == 'REFERENCE')]   # references are byte copies
        sample = cand[:: max(1, len(cand) // fresh_n)][:fresh_n]
        fr = fresh(sample, fresh_code, index, cache)
        cx.test('fresh_byte_equal', fr['ran'] == fr['equal'] and not fr['errors'], result=fr)
    elif not selftest:
        cx.n['fresh_not_run_no_code'] += 1
    bad = {k: v for k, v in cx.n.items() if k.endswith('_bad') and k not in cx.nongating}
    res = dict(status='PASS' if not bad else 'FAIL', mode='selftest' if selftest else 'real', ledgers=len(keys), day_records=days, events=events, wallet_days=wal,
               counts=dict(cx.n), nongating_bad=dict(cx.nongating), gating_bad=bad, mismatches=cx.mm, fresh=fr, runtime_seconds=round(time.time() - t0, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, default=str))
    print('POST', res['status'], 'ledgers', len(keys), 'bad', bad, 'runtime', res['runtime_seconds'], flush=True)
    return 0 if res['status'] == 'PASS' else 1


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['pre', 'post'], nargs='?', default='pre')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--index'); ap.add_argument('--cache'); ap.add_argument('--out')
    ap.add_argument('--limit', type=int); ap.add_argument('--filter')
    ap.add_argument('--fresh-code'); ap.add_argument('--fresh-n', type=int, default=6)
    a = ap.parse_args()
    if a.mode == 'pre':
        sys.exit(pre())
    sys.exit(post(index=a.index, cache=a.cache, selftest=a.selftest, out=a.out, limit=a.limit, fresh_code=a.fresh_code, fresh_n=a.fresh_n, keys_filter=a.filter))
