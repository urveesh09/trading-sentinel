"""verify22 with one corrected recheck (post-score; no score, ledger or screen changes).

verify22.hold_recheck looked up the saved model receipt with integer batch keys while models22.json stores
them as strings (so every lookup returned 'no model'), and it passed trimmed ledger groups, which store the
anchor position by id, to models22.hold_features. This module replaces only that function: the model comes
from the loaded receipt (models22.FITS) and the anchor is restored from 'anchor_pid'. Everything else is
verify22 unchanged.
    python -B verify22b.py
"""
import verify22 as VB
import round22 as V

L4 = V.L4


def hold_recheck(t, g, k, why, x, fits):
    import models22 as MD
    g = dict(g, anchor=next(p for p in g['positions'] if p['pid'] == g['anchor_pid']))
    b = MD.batch(t); m = MD.FITS.get(f"234|{t.und}|{x['H']}", {}).get(b)
    p = g['anchor']; n = 0; sp = L4.spec_of(t)
    for i in range(p['entry_i'], k + 1):
        if t.minute[i] - g['entry_minute'] >= x['cap'] or t.minute[i] >= g['r']['flat']: break
        bid = VB.VF.bid(t, i, p['j'])
        if bid is None: continue
        if m is None: v = None
        elif x.get('rule') == 'UNCOND': v = m['mean']
        else:
            f = MD.hold_features(t, i, g); v = None if f is None else MD.predict(m, f)
        opened = sum(z['lots'] for z in g['positions'])        # no partial sales before the exit decision
        mg = 0. if not x['margin'] else L4.fee(sp, bid, opened * sp.lot, False) / g['R']
        stay = v is not None and v > mg
        if i < k: assert stay, (t.day, i, v, mg)
        if i == k and why == 'HOLD_EXIT22': assert not stay, (t.day, k, v, mg)
        n += 1
    return n


VB.hold_recheck = hold_recheck


def check_file(job):
    return VB.check_file(job)


if __name__ == '__main__':
    VB.check_file = check_file
    VB.main()
