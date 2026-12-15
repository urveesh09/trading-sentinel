"""Train the calculated sell on the tuning days, pick its threshold by leave-days-out CV, score it on the test days.
usage: cx_mlrun.py S TUNE_DAYS TEST_DAYS OUT_PREFIX"""
import sys, os, pickle
import numpy as np
import pandas as pd
import lightgbm as lgb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cx_lib as L
from cx_paths import paths
from cx_ml import FEATS, feats, hold_value

S = sys.argv[1]; TUNE = sys.argv[2].split(','); TEST = sys.argv[3].split(','); OUT = sys.argv[4]
CONSIDER = 0.15                  # the model is asked only once 15% of the rise is given back (and armed)
THETAS = [0, 50, 100, 150, 250, 400]
PARAMS = dict(objective='huber', alpha=300.0, learning_rate=0.05, num_leaves=15, min_data_in_leaf=300,
              feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, lambda_l2=10.0, verbose=-1, seed=7)


def load_days(days):
    out = []
    for d in days:
        for meta, t in paths(S, d):
            X, armed = feats(t, meta['expiry'], meta['off'], meta['t0'])
            out.append((meta, t, X, armed))
    return out


def train_rows(items):
    xs, ys, ds = [], [], []
    for meta, t, X, armed in items:
        cand = np.flatnonzero(armed.values if hasattr(armed, 'values') else armed)
        cand = [j for j in cand[::3] if X['give'].iat[j] >= CONSIDER]
        for j in cand:
            ys.append(hold_value(t, j)); ds.append(meta['day'])
        if cand:
            xs.append(X.iloc[cand])
    X = pd.concat(xs) if xs else pd.DataFrame(columns=FEATS)
    return X[FEATS], np.clip(np.array(ys), -3000, 3000), np.array(ds)


def policy_pnl(items, model, theta, floor=False):
    res = []
    for meta, t, X, armed in items:
        pred = model.predict(X[FEATS]) if len(X) else np.array([])
        want = armed & (X['give'].values >= CONSIDER) & (pred > theta)
        if floor:
            want = want | (armed & (t['b'] <= t['e'] * 1.01))
        j, px, why = L.exit_of(t, np.asarray(want))
        res.append((meta['day'], (px - t['e']) * L.LOT - L.charges(t['e'], px)))
    return res


tune = load_days(TUNE)
X, y, d = train_rows(tune)
print('tuning rows', len(y), 'paths', len(tune))
days = sorted(set(TUNE)); folds = [days[i::4] for i in range(4)]
cv = {(th, fl): 0.0 for th in THETAS for fl in (False, True)}
for fold in folds:
    m = lgb.train(PARAMS, lgb.Dataset(X[~np.isin(d, fold)], y[~np.isin(d, fold)]), num_boost_round=300)
    part = [it for it in tune if it[0]['day'] in fold]
    for th in THETAS:
        for fl in (False, True):
            cv[(th, fl)] += sum(p for _, p in policy_pnl(part, m, th, fl))
best = max(cv, key=cv.get)
print('CV per lot by (theta, breakeven floor):', {f'{k[0]}{"+floor" if k[1] else ""}': round(v) for k, v in cv.items()})
print('chosen', best)
model = lgb.train(PARAMS, lgb.Dataset(X, y), num_boost_round=300)
pickle.dump(dict(model=model, theta=best[0], floor=best[1], feats=FEATS, consider=CONSIDER), open(OUT + '_model.pkl', 'wb'))
imp = sorted(zip(model.feature_importance('gain'), FEATS), reverse=True)
print('importance', [(f, round(g)) for g, f in imp[:10]])
test = load_days(TEST)
rows = []
for (meta, t, Xt, armed), (_, p) in zip(test, policy_pnl(test, model, best[0], best[1])):
    rows.append(dict(meta, ml=p))
pd.DataFrame(rows).to_pickle(OUT + '_test.pkl')
print('test paths', len(rows), 'ML total per lot', round(sum(r['ml'] for r in rows)))
