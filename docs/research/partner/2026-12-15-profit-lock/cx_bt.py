"""Synthetic trades on the NIFTY chain (cx_paths): each sell policy vs holding (25% stop / 60 min); per lot, charges."""
import sys, os
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cx_lib as L
from cx_paths import paths

S = sys.argv[1]; DAYS = sys.argv[2].split(','); OUT = sys.argv[3]
rows = []
for day in DAYS:
    for meta, t in paths(S, day):
        r = dict(meta)
        e = t['e']
        for name, pol in [('HOLD (stop/60 min)', None)] + list(L.POLICIES.items()):
            want = np.zeros(len(t['b']), bool) if pol is None else pol(t)
            jx, px, why = L.exit_of(t, want)
            r[name] = round((px - e) * L.LOT - L.charges(e, px), 1)
            r[name + '#why'] = why
        rows.append(r)
pd.DataFrame(rows).to_pickle(OUT)
print('paths', len(rows))
