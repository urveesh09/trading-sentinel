"""CQ01 analysis: P(target first), P(stop first) for a stop s ATR away and a target r*s away (the plan: r = 1.8),
by window length; fit 2019-22, check calibration 2023-26; does trend / run / time of day / OR side add anything?"""
import sys
import numpy as np
import pandas as pd

D = pd.read_pickle(sys.argv[1])
f, TU, TD, LV = D["f"], D["tu"].astype(int), D["td"].astype(int), list(D["levels"])
print("points", len(f), "years", sorted(f.year.unique()))


def outcome(side, si, ti):
    """side +1 call / -1 put; si/ti level indexes of stop and target. 1 target first, -1 stop first, 0 neither.
    Ties (same minute) go to the stop."""
    tt = np.where(side > 0, TU[:, ti], TD[:, ti])
    ts = np.where(side > 0, TD[:, si], TU[:, si])
    return np.where((tt < ts) & (tt < 999), 1, np.where(ts < 999, -1, 0))


fit = (f.year <= 2022).values
hold = ~fit
wb = pd.cut(f.win, [0, 20, 40, 61], labels=["<20", "20-40", "60"]).astype(str).values
rows = []
for si, s in enumerate(LV):
    for ti, t in enumerate(LV):
        if t < s or t > 3.5 * s or s > 3.0:
            continue
        for side in (1, -1):
            o = outcome(np.full(len(f), side), si, ti)
            for w in ("<20", "20-40", "60"):
                for part, m in (("fit", fit), ("hold", hold)):
                    mm = m & (wb == w)
                    rows.append(dict(s=s, t=t, side=side, w=w, part=part, n=int(mm.sum()),
                                     pt=(o[mm] == 1).mean(), ps=(o[mm] == -1).mean()))
R = pd.DataFrame(rows)
R = R[R.n > 0]
P = R.groupby(["s", "t", "w", "part"]).apply(lambda g: pd.Series(dict(
    pt=np.average(g.pt, weights=g.n), ps=np.average(g.ps, weights=g.n), n=g.n.sum()))).reset_index()
P["q"] = P.pt / (P.pt + P.ps)
W = P.pivot_table(index=["s", "t", "w"], columns="part", values=["pt", "ps", "q"])
W.columns = [f"{a}_{b}" for a, b in W.columns]
W = W.reset_index()
W["dq"] = W.q_hold - W.q_fit
W["dpt"] = W.pt_hold - W.pt_fit
print("calibration, all cells: |q hold - fit| mean %.3f max %.3f; |pt| mean %.3f max %.3f" % (
    W.dq.abs().mean(), W.dq.abs().max(), W.dpt.abs().mean(), W.dpt.abs().max()))
print(W[(W.w == "60") & np.isclose(W.t / W.s, 1.8, atol=0.25)].round(3).to_string())
pd.to_pickle(W, sys.argv[1].replace(".pkl", "_table.pkl"))

# --- do conditions move q? plan geometry s=1.0 / t=1.75 (r ~1.8) and s=0.5/t=1.0, 60-min window, all years
for si, ti in ((LV.index(1.0), LV.index(1.75)), (LV.index(0.5), LV.index(1.0)), (LV.index(1.5), LV.index(2.5))):
    base_rows = []
    for side in (1, -1):
        o = outcome(np.full(len(f), side), si, ti)
        trend = np.where(f.ema.values == side, "with", "against")
        run = side * np.where(side > 0, f.run15.values, -f.drop15.values)
        runb = pd.cut(np.where(side > 0, f.run15.values, f.drop15.values), [-1, 0.5, 1.0, 2.0, 99],
                      labels=["<0.5", "0.5-1", "1-2", ">2"]).astype(str)
        tod = pd.cut(f.tmin.values, [0, 630, 720, 840, 999], labels=["<10:30", "10:30-12", "12-14", ">14"]).astype(str)
        orside = np.where((f.above_or_lo.values if side > 0 else f.below_or_hi.values) < 0, "past OR", "inside/with")
        base_rows.append(pd.DataFrame(dict(o=o, trend=trend, run=runb, tod=tod, orside=orside, exp=f.fut_expiry.values,
                                           year=f.year.values, w=wb)))
    B = pd.concat(base_rows)
    B = B[B.w == "60"]
    print(f"\n== stop {LV[si]} ATR, target {LV[ti]} ATR (60-min windows, both sides): q = target first / resolved")
    q = lambda g: pd.Series(dict(n=len(g), pt=(g.o == 1).mean(), ps=(g.o == -1).mean(),
                                 q=(g.o == 1).sum() / max(1, (g.o != 0).sum())))
    print("all", q(B).round(3).to_dict())
    for col in ("trend", "run", "tod", "orside", "exp"):
        print(col, B.groupby(col).apply(q).round(3).to_dict("index"))
    print("trend by year", B.groupby(["year", "trend"]).apply(q)["q"].unstack().round(3).to_dict("index"))
