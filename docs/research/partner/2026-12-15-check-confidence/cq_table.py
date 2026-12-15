"""CQ01: the frozen odds table (NIFTY front future, all years pooled, calls and puts pooled with mirrored levels).
ODDS[w][i][j] = (target first, stop first) for a stop STOPS[i] ATR away and a target TARGETS[j] ATR away within a
window of WINDOWS[w] minutes (the bucket's lower edge). Prints the module body and a fit/hold calibration check."""
import sys
import numpy as np
import pandas as pd

D = pd.read_pickle(sys.argv[1])
f, TU, TD, LV = D["f"], D["tu"].astype(int), D["td"].astype(int), list(D["levels"])
STOPS = [l for l in LV if l <= 3.0]
WIN = [20, 30, 40, 50]
wb = np.digitize(f.win.values, WIN[1:])      # 0: under 30, 1: 30-39, 2: 40-49, 3: 50-60
print("points per window bucket", np.bincount(wb), file=sys.stderr)


def outcome(side, si, ti):
    tt = TU[:, ti] if side > 0 else TD[:, ti]
    ts = TD[:, si] if side > 0 else TU[:, si]
    return np.where((tt < ts) & (tt < 999), 1, np.where(ts < 999, -1, 0))


def table(mask):
    out = []
    for w in range(len(WIN)):
        rows = []
        for si, s in enumerate(LV[:len(STOPS)]):
            cells = []
            for ti in range(len(LV)):
                o = np.concatenate([outcome(1, si, ti)[mask & (wb == w)], outcome(-1, si, ti)[mask & (wb == w)]])
                cells.append((round(float((o == 1).mean()), 3), round(float((o == -1).mean()), 3)))
            rows.append(cells)
        out.append(rows)
    return out


allm = np.ones(len(f), bool)
fit, hold = table((f.year <= 2022).values), table((f.year >= 2023).values)
err = [abs(fit[w][i][j][k] - hold[w][i][j][k]) for w in range(len(WIN)) for i in range(len(STOPS)) for j in range(len(LV))
       for k in (0, 1) if LV[j] >= STOPS[i]]
print(f"fit 2019-22 vs held-out 2023-26, target>=stop cells: mean abs diff {np.mean(err):.3f}, "
      f"95th pct {np.percentile(err, 95):.3f}, max {max(err):.3f}", file=sys.stderr)
T = table(allm)
print(f"STOPS = {tuple(STOPS)}\nTARGETS = {tuple(LV)}\nWINDOWS = {tuple(WIN)}\nODDS = (")
for w, rows in enumerate(T):
    print(f"    (  # window {WIN[w]}+ min")
    for i, cells in enumerate(rows):
        print("        (" + ", ".join(f"({a}, {b})" for a, b in cells) + f"),  # stop {STOPS[i]}")
    print("    ),")
print(")")
