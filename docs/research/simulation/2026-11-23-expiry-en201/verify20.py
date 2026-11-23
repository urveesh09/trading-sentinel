"""Independent paise/lot/fee/quote-mark/wallet reconstruction and fresh reruns for round 20.

day() is the round-18 reconstruction with one registered change: an ADDED tranche is checked against
its own add cutoff (recomputed here from the configuration, never read from the ledger), an initial
buy against its entry window. Wallet days are recomputed with the round-20 allowance controller.
"""
from collections import defaultdict
import json, sys
import numpy as np
import round20 as V
import families20 as F, risk20 as K, engine20 as E
R = V.P18.R; L4 = V.L4


def expected_add_cutoff(rule, settings):
    c = settings.get('cutoff20')
    return min(c['latest'], rule['flat'] - c['remaining']) if c else min(rule['end'], 895, rule['flat'] - 4)


def day(t, d, settings):
    sp = L4.spec_of(t); bank = d['bank']; cash = bank['opening']; premium = buyfees = sellfixed = variable = escrow = 0
    lots = defaultdict(int); pmap = {p['pid']: p for g in d['groups'] for p in g['positions']}; fees = defaultdict(int); pnets = defaultdict(int)
    events = bank['events']; at = 0; worst = 0
    assert d['und'] == t.und and d['day'] == t.day
    for e in events:
        assert e['lots'] >= 1 and isinstance(e['lots'], int); p = pmap[e['pid']]; qty = e['lots'] * sp.lot
        expected = int(round(round(sp.order + e['price'] * qty * (sp.buy_rate if e['side'] == 'BUY' else sp.sell_rate), 2) * 100))
        assert expected == e['fees'] and e['i'] >= e['decision_i'] + 1
        value = int(round(e['price'] * qty * 100)); assert value == e['premium']; fees[e['pid']] += expected
        if e['side'] == 'BUY':
            assert lots[e['pid']] == 0; lots[e['pid']] += e['lots']; premium += value; buyfees += expected; escrow += e['lots'] * (int(round(sp.order * 100)) + 1); cash -= value + expected; pnets[e['pid']] -= expected
            assert e['i'] == p['entry_i'] and e['price'] == p['entry']
            limit = p['rule11']['end'] if p['part'] == 0 else expected_add_cutoff(p['rule11'], settings)
            assert t.minute[e['i']] - 1 < limit, (e, limit)
        else:
            assert lots[e['pid']] >= e['lots']; lots[e['pid']] -= e['lots']; fixed = int(round(sp.order * 100)); sellfixed += fixed; variable += expected - fixed; escrow -= e['lots'] * (fixed + 1); cash += value - expected
            pnets[e['pid']] += int(round((e['price'] - p['entry']) * qty * 100)) - expected
            assert t.minute[e['i']] - 1 < 930
        assert cash == e['cash'] and cash >= 0 and premium + buyfees + sellfixed + escrow <= bank['budget']
    assert (cash, premium, buyfees, sellfixed, variable, escrow) == tuple(bank[k] for k in ('cash', 'premium', 'buy_fees', 'sell_fixed', 'sell_variable', 'escrow'))
    assert bank['pending'] == 0 and bank['max_committed'] <= bank['budget']
    for pid, p in pmap.items(): assert lots[pid] == p['open'] and fees[pid] == int(round(p['fees'] * 100)) and abs(pnets[pid] - int(round(p['net'] * 100))) <= 1
    assert round((cash - bank['opening']) / 100, 2) == d['net'] and cash - bank['opening'] >= -bank['budget']
    inventory = defaultdict(int); c = bank['opening']
    for m in d['marks']:
        while at < len(events) and events[at]['i'] <= m['i']:
            e = events[at]; sign = 1 if e['side'] == 'BUY' else -1; inventory[e['pid']] += sign * e['lots']; c += -e['premium'] - e['fees'] if sign == 1 else e['premium'] - e['fees']; at += 1
        values = []
        for col in (2, 3):
            val = c
            for pid, n in inventory.items():
                if not n: continue
                raw = t.q[m['i'], pmap[pid]['j'], col]
                if np.isfinite(raw) and raw > 0:
                    bid = L4.bid_of(float(raw)); val += int(round(bid * n * sp.lot * 100)) - int(round(round(sp.order + bid * n * sp.lot * sp.sell_rate, 2) * 100))
            values.append(val - bank['opening'])
        assert values == [m['low'], m['close']] and c == m['cash']; worst = min(worst, values[0])
        value = c; fresh = True
        for pid, n in inventory.items():
            if not n: continue
            j = pmap[pid]['j']; raw = t.q[m['i'], j, 3]; volume = t.q[m['i'], j, 4]
            if not np.isfinite([raw, volume]).all() or raw <= 0 or volume * .2 < sp.lot: fresh = False; continue
            bid = L4.bid_of(float(raw)); value += int(round(bid * n * sp.lot * 100)) - int(round(round(sp.order + bid * n * sp.lot * sp.sell_rate, 2) * 100))
        assert value - bank['opening'] == m['decision'] and fresh == m['decision_fresh']
    assert R.rupees(worst) == d['marked_worst']
    return len(events), len(d['marks'])


def wallet(tapes, w, settings):
    P = peak = W = DD = 0.; carry = False; n = [0, 0]
    for row in w['days']:
        cash = round(30000 + P - W, 2); budget, scale = K.allowance(settings, R.paise(cash), peak - P)
        if carry: budget = 0
        assert row['budget'] == R.rupees(budget) and row['scale'] == scale and row['result']['bank']['opening'] == R.paise(cash) and row['carry_block'] == carry
        d = row['result']; e, m = day(tapes[d['day']], d, settings); n[0] += e; n[1] += m
        DD = max(DD, peak - P - min(0, d['marked_worst'])); P = round(P + d['net'], 2); peak = max(peak, P); W = R.rupees(R.sweep(R.paise(P), R.paise(W), settings['sweep']))
        assert (P, W) == (row['P'], row['W']); carry = carry or d['unresolved'] > 0
    assert (P, W, round(30000 + P - W, 2), round(DD, 2)) == (w['P'], w['swept'], w['wallet'], w['liq_dd'])
    return n


def main():
    import run20 as Q, evaluate20 as EV
    Q.verify_freeze(); books, _ = Q.load(); reg = F.registry(); by = {c.id: c for c in reg}
    records = Q.Records(Q.read(Q.HERE / 'ledger-index20.json')); events = marks = wallets = 0; seen = set()
    for key in records:
        f = records.index[key]['file']
        if f in seen: continue
        seen.add(f); cid, u = key.split('|'); c = by[cid]; s = F.settings(c); tapes = {t.day: t for t in books[u]}; a = records[key]
        assert a['days']['adverse'][0]['bank']['budget'] == R.paise(Q.budget0(s))
        for sc, ds in a['days'].items():
            assert V.P18.metric(ds) == a['metrics'][sc]
            for d in ds: e, m = day(tapes[d['day']], d, s); events += e; marks += m
        for ds in (a['entry_plus1'], a['sell_plus1']):
            for d in ds: e, m = day(tapes[d['day']], d, s); events += e; marks += m
        for w in a['wallet'].values(): e, m = wallet(tapes, w, s); events += e; marks += m; wallets += 1
        print('checked', key, flush=True)
    out = Q.read(Q.HERE / 'results20.json'); checks, noms = EV.evaluate(records, reg); assert checks == out['checks'] and noms == out['nominated']
    samples = []
    for fam in sorted({c.family for c in reg if c.kind == 'CELL'}):
        cs = [c for c in reg if c.kind == 'CELL' and c.family == fam]
        for u in ('NIFTY', 'SENSEX'):
            keys = [c.id + '|' + u for c in cs]
            samples += [cs[0].id + '|' + u, cs[len(cs) // 2].id + '|' + u, cs[-1].id + '|' + u, max(keys, key=lambda k: records[k]['wallet']['adverse']['P'])]
    samples += [k for k in noms]; samples += [checks[k]['comparator'] for k in noms]; samples = list(dict.fromkeys(samples))
    for key in samples:
        cid, u = key.split('|'); assert Q.clean(Q.score_one(books[u], by[cid])) == records[key], key; print('reproduced', key, flush=True)
    Q.atomic(Q.HERE / 'verification20.json', dict(status='PASS', ledgers=len(records), unique_files=len(seen), fee_events=events, marked_paths=marks,
             wallet_paths=wallets, fresh_reruns=samples, nominated=noms, source_sha=Q.source_sha(__file__)))
    print('VERIFICATION20 PASS', len(records), len(seen), events, marks, flush=True)


if __name__ == '__main__':
    main()
