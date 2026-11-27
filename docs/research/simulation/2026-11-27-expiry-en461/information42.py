"""Two bounded tests of aggregate candle information."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256

import numpy as np
from scipy.optimize import minimize

from common42 import A, ARMS, CELLS, HERE, R, books, freeze, guard, record, tapes
from action41 import C, bind, sources
from execution42 import action_for, evaluate
from models42 import FLOOR, reference_panel, run, score_paths, summary
from repair41 import gate_reason
from wallet41 import path

STAGE = "information"


def returns(t):
    close = np.array(t.close)
    valid = np.isfinite(close) & (close > 0)
    level = np.full_like(close, np.nan)
    level[valid] = np.log(close[valid])*10000
    return np.r_[np.nan, np.diff(level)]


def state_filter(series, theta, half, phi, retain=False):
    """Return prior-parameter likelihood or each after-observation posterior."""
    series = np.asarray(series)
    mean, var0, process, obs = theta
    decay = 2**(-1/half)
    loc = np.full(series.shape[0], mean)
    var = np.full(series.shape[0], var0)
    loss = 0.
    output = []
    for step in series.T:
        good = np.isfinite(step)
        pred = mean + phi*(loc-mean)
        prior = (phi*phi*var + process)/decay
        innovation = np.where(good, step-pred, 0)
        total = prior + obs
        gain = prior/total
        loc = pred + gain*innovation
        var = np.where(good, (1-gain)*prior, prior)
        loss += .5*np.where(good, np.log(total)+innovation**2/total, 0).sum()
        if retain:
            output.append(np.column_stack((loc, np.sqrt(var), innovation)))
    return np.asarray(output) if retain else loss


def estimate(series, half, mode):
    mean, scale = float(np.nanmean(series)), max(float(np.nanvar(series)), .01)
    shifts = np.log([scale/10, scale/100, scale])
    x = np.r_[(mean, *shifts), .6] if mode == "AR1" else np.r_[(mean, *shifts)]
    bounds = [(-20, 20), *((-12, 12),)*3, *((0,.99),)*(mode == "AR1")]

    def unpack(params):
        return (float(params[0]), *map(float, np.exp(params[1:4]))), float(params[4]) if len(params) == 5 else 1.

    def objective(p):
        theta, phi = unpack(p)
        return state_filter(series, theta, half, phi)/np.isfinite(series).sum()

    opt = minimize(objective, x, bounds=bounds, method="L-BFGS-B", options=dict(maxiter=100))
    if not opt.success or not np.isfinite(opt.fun):
        raise RuntimeError(f"drift initialization failed: {opt.message}")
    theta, phi = unpack(opt.x)
    return theta, phi, float(opt.fun)


def ewma(values, half):
    prior = 0.
    decay = 2**(-1/half)
    output = []
    for v in values:
        if np.isfinite(v):
            prior = decay*prior + (1-decay)*v
        output.append(prior)
    return np.asarray(output)


def update_transform(mp, u, half, mode):
    cache = {}

    def transform(fit_dates, *groups):
        key = tuple(fit_dates)
        theta = phi = likelihood = None
        if mode in ("AR1", "RANDOM_WALK"):
            if key not in cache:
                series = np.array([returns(mp[u,d]) for d in fit_dates])
                cache[key] = estimate(series, half, mode)
            theta, phi, likelihood = cache[key]
        history = {}

        def row_for(row):
            date = row.date
            if date not in history:
                obs = returns(mp[u,date])
                if theta is not None:
                    history[date] = state_filter(obs[None,:], theta, half, phi, True)[:,0,:]
                elif mode == "EWMA":
                    history[date] = ewma(obs, half)[:,None]
                else:
                    history[date] = np.zeros((len(obs),1))
            extra = list(history[date][row.action.bar])
            extra[0] *= row.action.side
            if len(extra) > 1:
                extra[2] *= row.action.side
            return replace(row, features=(*row.features, *extra))

        return (*([row_for(r) for r in g] for g in groups),
                dict(fit_dates=fit_dates, theta=theta, phi=phi, likelihood=likelihood, half=half, method=mode))
    return transform


def shocks(t, threshold):
    changes = returns(t)
    cap = np.array(changes)
    origin, embargo = [], -1
    for i in range(21, t.n-1):
        past = changes[i-20:i]
        if not np.isfinite(past).all() or not np.isfinite(changes[i]):
            continue
        vol = np.sqrt(np.mean(past**2))
        if vol <= 0 or abs(changes[i]) < threshold*vol:
            continue
        cap[i] = np.clip(changes[i], -threshold*vol, threshold*vol)
        if 780 <= t.minute[i+1] <= 885 and t.minute[i] >= embargo:
            origin.append((i, 1 if changes[i] > 0 else -1, abs(changes[i])/vol))
            embargo = t.minute[i]+15
    return origin, cap


def shock_actions(t, threshold, direction, lane):
    entries = []
    events, _ = shocks(t, threshold)
    for i, side, magnitude in events:
        bar = i+1
        sign = direction*side
        if lane == "RANDOM":
            sign = 1 if sha256(f"{t.und}|{t.day}|{i}|fixed".encode()).digest()[0] < 128 else -1
        if lane == "DELAY":
            bar += 1
        if lane == "VOLATILITY_MATCH":
            # Deterministic nearby pre-shock control requiring a completed non-jump.
            bar = i-1
            changes = returns(t)
            past = changes[bar-20:bar]
            if (bar < 21 or t.minute[bar] < 780 or not np.isfinite(past).all()
                    or not np.isfinite(changes[bar]) or abs(changes[bar]) >= threshold*np.sqrt(np.mean(past**2))):
                continue
            sign = int(np.sign(changes[bar]))
            if not sign:
                continue
        if bar >= t.n or t.minute[bar] > 885:
            continue
        _, a = bind(t, C.Event(bar,sign,i if lane != "VOLATILITY_MATCH" else bar), source="EN467",
                    horizon=20, take_profit=False)
        if a:
            entries.append(action_for(a,1))
    return entries


def trend(t):
    out = []
    for event in sources(t, "ACTIVE"):
        _, a = bind(t, event, source="ACTIVE", horizon=20, take_profit=False)
        if a:
            out.append(action_for(a, 1))
    return out


def shock_score(book, cfg):
    k = cfg["threshold"]
    side = 1 if cfg["direction"] == "CONTINUATION" else -1
    all_paths = {lane:{t.day:shock_actions(t,k,side,lane) for t in book}
                 for lane in ("FIXED", "RANDOM", "DELAY", "VOLATILITY_MATCH")}
    all_paths["TREND"] = {t.day: trend(t) for t in book}
    u = book[0].und
    admitted, control, outer = {}, {}, set()
    windows = []
    for start in range(45,len(book),5):
        hist, nxt = book[start-10:start], book[start:start+5]
        prior = {lane:score_paths(hist, {t.day:acts[t.day] for t in hist}, evaluate,
                                  floors={"PRIMARY":FLOOR})["PRIMARY"]
                 for lane, acts in all_paths.items() if lane in ("FIXED","RANDOM")}
        paired = [[p["metrics"] for p in prior[lane].values()] for lane in ("FIXED","RANDOM")]
        n = sum(len(all_paths["FIXED"][t.day]) for t in hist)
        status, reasons = gate_reason(*paired, n)
        if sum(bool(all_paths["FIXED"][t.day]) for t in hist) < 5:
            status = "INCONCLUSIVE_SHOCK_SUPPORT"
        windows.append(dict(index=u, gate_dates=[t.day for t in hist], outer_dates=[t.day for t in nxt],
                            gate=status, reasons=reasons, prior_wallets=prior))
        for t in nxt:
            outer.add(t.day)
            if status == "ECONOMICALLY_ADMITTED":
                admitted[t.day] = all_paths["FIXED"][t.day]
                control[t.day] = all_paths["RANDOM"][t.day]
    all_paths = {k:{d:v for d,v in z.items() if d in outer} for k,z in all_paths.items()}
    return dict(windows=windows, paths={k:score_paths(book,z,evaluate)
                              for k,z in (all_paths|{"ADMITTED":admitted,"ADMITTED_RANDOM":control}).items()})


def registry():
    for family in ("EN463","EN467"):
        for cell in CELLS[family]:
            p = cell["parameters"]
            if family == "EN463":
                for horizon in (40,20):
                    yield dict(id=cell["id"] if horizon == 40 else "TRANSFER_"+cell["id"], family=family,
                               horizon=horizon, mode=p["drift"], half=p["half_life_minutes"])
            else:
                yield dict(id=cell["id"], family=family, threshold=p["shock_sigma"], direction=p["hypothesis"])
    for h in (20,40):
        for mode, halves in (("EWMA",(5,15)),("ZERO",(5,))):
            for half in halves:
                yield dict(id=f"CTL463_{mode}_{h}_{half}",family="EN463",horizon=h,mode=mode,half=half)


def prepare():
    n = {}
    t = next(iter(books().values()))[0]
    raw = returns(t)
    theta = (0., 1., .2, 2.)
    full = state_filter(raw[None,:],theta,5,.8,True)
    np.testing.assert_allclose(full[:89],state_filter(raw[None,:89],theta,5,.8,True))
    np.testing.assert_allclose(state_filter(np.array([[2.]]), (0.,1.,0.,2.), 1,1,True)[0,0],
                               [1.,1.,2])
    for case in registry():
        if case["family"] == "EN467":
            n[case["id"]] = {u:{t.day:len(shock_actions(t,case["threshold"],1 if case["direction"] == "CONTINUATION" else -1,"FIXED"))
                                for t in seq} for u,seq in books().items()}
    freeze(STAGE, ("information42.py","execution42.py","models42.py","parity42.json"),
           list(registry()), dict(shock_counts=n, causal_fixture_prefix=89,
                                 initial_filter_sample="scalar update independently computed"))


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("phase",choices=("prepare","EN463","EN467"))
    phase = p.parse_args().phase
    if phase == "prepare":
        return prepare()
    guard(STAGE)
    out = HERE / (phase+"-index.json")
    assert not out.exists()
    mp = tapes()
    report = {}
    for case in registry():
        if case["family"] != phase:
            continue
        for u, book in books().items():
            if phase == "EN463":
                result = run(reference_panel(case["horizon"],1),mp,u,"SPLIT",
                             transform=update_transform(mp,u,case["half"],case["mode"]))
            else:
                result = shock_score(book,case)
                result["predictions"] = []
            key = f"{u}|{case['id']}"
            report[key] = {**record(STAGE,key,result),**summary(result)}
            print(key,flush=True)
    R.atomic(out,report)


if __name__ == "__main__":
    main()
