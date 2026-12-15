"""The partner's real trades (sx/ data, per-second bids): each sell policy can only make them sell earlier than they
did (message, 15 s, the bid); their own exit otherwise. Per lot and as traded, charges included.
usage: cx_partner.py S DAYS OUT [model.pkl]"""
import json, sys, os, pickle
from datetime import datetime
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cx_lib as L
from cx_ml import FEATS, feats

S = sys.argv[1]; DAYS = sys.argv[2].split(','); OUT = sys.argv[3]
M = None
POLS = {}
for arm in (0.05, 0.08, 0.12):
    for give in (0.2, 0.3, 0.4, 0.5):
        POLS[f'arm{int(arm*100)} give{int(give*100)}'] = (lambda a, g: (lambda tt: (lambda b, e, pk, R, G, armed: (pk >= e * (1 + a)) & (G >= g * R))(*L.base(tt))))(arm, give)
D = json.load(open(f'{S}/sx/trips.json'))


def ch(orders, b, s):
    return 23.6 * orders + 0.00045 * b + 0.00192 * s


rows = []
for day in DAYS:
    j = json.load(open(f'{S}/sx/{day}.json')); day0 = j['day0']; ser = j['series']

    def arr(name, k):
        a = np.full(L.NSEC, np.nan)
        for s, v in ser[name].items():
            s = int(s)
            if 0 <= s < L.NSEC and v[k] is not None:
                a[s] = v[k]
        return a
    IX = {}
    for root in ('NIFTY', 'SENSEX'):
        if f'{root}_FUT' in ser:
            IX[root] = L.index_features(arr(f'{root}_FUT', 2), arr(f'{root}_FUT', 4))
    for tr in [t for t in D['trips'] if t['session_date'] == day and t['closed_at']]:
        sym = tr['tradingsymbol']; root = 'SENSEX' if sym.startswith('SENSEX') else 'NIFTY'
        if sym not in ser or root not in IX:
            continue
        i0 = int(datetime.fromisoformat(tr['first_at']).timestamp()) - day0
        i1 = int(datetime.fromisoformat(tr['closed_at']).timestamp()) - day0
        if not (0 <= i0 < 20700 and i1 > i0):
            continue
        b, a, sig = L.option_grid(arr(sym, 0), arr(sym, 1))
        g0, g1 = i0 // L.STEP, i1 // L.STEP
        gend = min(g0 + 720, 22200 // L.STEP)
        sl = slice(g0 + 1, gend + 1)
        side = 1 if sym.endswith('CE') else -1
        e = float(tr['entry']); q = tr['bought']; lot = 20 if root == 'SENSEX' else 65
        t = dict(b=b[sl], sig=sig[sl], e=e, side=side, **{n: v[sl] for n, v in IX[root].items()})
        own = max(0, min(g1 - g0 - 1, len(t['b']) - 1))
        r = dict(day=day, t0=tr['first_at'][11:19], sym=sym, q=q, lot=lot, e=e, x=tr['exit'], orders=tr['orders'])
        pols = list(POLS.items())
        if M is not None:
            step = 50 if root == 'NIFTY' else 100
            try:
                strike = float(sym[-7:-2]) if root == 'NIFTY' else float(sym[-7:-2])
            except ValueError:
                strike = None
            f0 = t['f'][0] if np.isfinite(t['f'][0]) else e
            off = 0.0 if strike is None else float(np.clip(round(side * (f0 - strike) / step), 0, 3))
            X, armed = feats(t, False, off, i0)
            pred = M['model'].predict(X[M['feats']])
            want_ml = np.asarray(armed & (X['give'].values >= M['consider']) & (pred > M['theta']))
            if M['floor']:
                want_ml = want_ml | np.asarray(armed & (t['b'] <= e * 1.01))
            pols.append(('ML', lambda tt, w=want_ml: w))
        r['actual'] = (tr['exit'] - e) * q - ch(tr['orders'], e * q, tr['exit'] * q)
        r['actual_lot'] = (tr['exit'] - e) * lot - ch(2, e * lot, tr['exit'] * lot)
        for name, pol in pols:
            want = pol(t)
            w = L.first(want)
            if w is not None and w + L.LAT_STEPS < own:
                px = t['b'][w + L.LAT_STEPS]
                if np.isnan(px):
                    px = tr['exit']
            else:
                px = tr['exit']
            r[name] = (px - e) * q - ch(tr['orders'], e * q, px * q)
            r[name + '#lot'] = (px - e) * lot - ch(2, e * lot, px * lot)
        # half: sell half the lots at the F1 signal, the rest at their own exit or a later wider giveback / break-even
        wf1 = L.first(L.pol_f1(t)); lots = max(1, q // lot)
        for hname, rest_pol in (('half: rest own exit', None), ('half: rest 50% giveback', lambda tt: L.pol_f1(tt, 0.5)),
                                ('half: rest break-even', L.pol_be)):
            if wf1 is None or wf1 + L.LAT_STEPS >= own or lots < 2:
                r[hname] = r['arm8 give30']; continue
            q1 = (lots // 2) * lot; q2 = q - q1
            p1 = t['b'][wf1 + L.LAT_STEPS]; p1 = tr['exit'] if np.isnan(p1) else p1
            if rest_pol is None:
                p2 = tr['exit']
            else:
                w2 = L.first(rest_pol(t)[wf1 + L.LAT_STEPS:])
                p2 = tr['exit'] if w2 is None or wf1 + 2 * L.LAT_STEPS + w2 >= own else t['b'][wf1 + 2 * L.LAT_STEPS + w2]
                p2 = tr['exit'] if np.isnan(p2) else p2
            r[hname] = (p1 - e) * q1 + (p2 - e) * q2 - ch(tr['orders'] + 1, e * q, p1 * q1 + p2 * q2)
        rows.append(r)
pd.DataFrame(rows).to_pickle(OUT)
print('partner trades', len(rows))
