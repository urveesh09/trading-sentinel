"""The synthetic trades of one day, as (meta, trade arrays) pairs; shared by the rule bench and the learned model."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cx_lib as L

END_SEC = 6 * 3600 + 10 * 60


def paths(S, day):
    j = json.load(open(f'{S}/cx/{day}.json'))
    ser = j['series']

    def arr(name, k):
        a = np.full(L.NSEC, np.nan)
        for s, v in ser[name].items():
            s = int(s)
            if 0 <= s < L.NSEC and v[k] is not None:
                a[s] = v[k]
        return a
    ix = L.index_features(arr('FUT', 0), arr('FUT', 1))
    spot = L.to_grid(L.ffill(arr('SPOT', 0))) if 'SPOT' in ser else ix['f']
    expiry_day = j['expiry'] == day
    opts = {}
    for sym, m in j['meta'].items():
        if sym in ser and ser[sym]:
            b, a, sig = L.option_grid(arr(sym, 0), arr(sym, 1))
            opts[(m['type'], float(m['strike']))] = (sym, b, a, sig)
    for t0 in range(900, 20401, 300):
        g0 = t0 // L.STEP
        sp = spot[g0]
        if np.isnan(sp):
            continue
        atm = round(sp / 50) * 50
        gend = min(g0 + 720, END_SEC // L.STEP)
        for typ, sd in (('CE', 1), ('PE', -1)):
            for off in (0, 1, 3):
                k = atm - sd * 50 * off
                if (typ, k) not in opts:
                    continue
                sym, b, a, sig = opts[(typ, k)]
                e = a[g0]; bb = b[g0]
                if np.isnan(e) or np.isnan(bb) or e <= 5 or (e - bb) > 0.05 * e:
                    continue
                sl = slice(g0 + 1, gend + 1)
                t = dict(b=b[sl], sig=sig[sl], e=float(e), side=sd, **{n: v[sl] for n, v in ix.items()})
                meta = dict(day=day, t0=t0, typ=typ, off=off, sym=sym, e=float(e), expiry=expiry_day,
                            mfe=float(np.nanmax(t['b']) - e) if np.isfinite(t['b']).any() else 0.0)
                yield meta, t
