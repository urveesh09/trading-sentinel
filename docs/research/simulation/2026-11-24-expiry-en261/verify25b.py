"""Corrected round-25 verifier entry point. verify25.py is frozen (freeze25.json) and stays unchanged.

Correction (found by the first verification run, retained as _local/verify25-failed1.log): verify25.quote_finance
looked up the contract column of every event with e['j'], but SELL events carry only the position id. The
replacement below maps pid -> j from the position's BUY, exactly as verify24.finance does, and otherwise
re-walks every EN261 QUOTE fill unchanged.

Correction 2 (second run, retained as _local/verify25-failed2.log): verify25.rules asserted that no admitted
EN267 event was OPPOSES. That predicate does not apply to the RANDOM_VETO control, which vetoes master events
at random by design. For RANDOM_VETO the check is now: every admitted campaign starts at a master (B) event,
plus all of the base checks. No score, ledger or screen is touched by either correction."""
import numpy as np
import verify25 as VV
V = VV.V; L4 = VV.L4; VF = VV.VF


def quote_finance(t, d, mode):
    import quote25 as QQ
    QQ.load(t); sp = L4.spec_of(t); cols = QQ._CACHE['cols']; checks = 0; cash = d['bank']['opening']; js = {}
    for e in d['bank']['events']:
        side = e['side']; j = e.get('j', js.get(e['pid'])); assert j is not None, e; js[e['pid']] = j
        c = cols[j]; A = 33300 + e['i']
        ks = [k for k in range(int(np.searchsorted(c['recv'], A)), len(c['recv'])) if c['recv'][k] <= A + 2]
        k = next(k for k in ks if 0 <= c['recv'][k] - c['exch'][k] <= 2)
        px, q = (c['ap'][k], c['aq'][k]) if side == 'BUY' else (c['bp'][k], c['bq'][k])
        shares = [float(p) for p, z in zip(px, q) if np.isfinite(p) and p > 0 for _ in range(int(z))]
        assert len(shares) >= e['lots'] * sp.lot, e
        premium = round(e['price'] * e['lots'] * sp.lot * 100); assert premium == e['premium'], e
        assert e['fees'] == VF.fee(sp, e['price'], e['lots'], side == 'BUY'), e
        cash += (-premium - e['fees']) if side == 'BUY' else (premium - e['fees']); assert cash == e['cash'], e
        checks += 1
    assert cash == d['bank']['cash']
    return checks


ORIG_RULES = VV.rules


def rules(t, d, c):
    if c.family == 267 and c.control == 'RANDOM_VETO':
        import entry25 as N25
        master = set(N25.base_plans(t, 'B'))
        for g in d['groups']: assert g['positions'][0]['decision_i'] in master, (c.id, g['positions'][0]['decision_i'])
        return len(d['groups']) + ORIG_RULES(t, d, next(z for z in VV.F.registry() if z.id == 'REF25:B'))
    return ORIG_RULES(t, d, c)


VV.quote_finance = quote_finance
VV.rules = rules
if __name__ == '__main__':
    import sys
    VV.main()
