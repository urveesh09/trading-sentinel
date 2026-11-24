"""Independent paise/lot/fee/quote-mark/wallet reconstruction plus round-21 rule rechecks and fresh reruns.

day() is the round-20 reconstruction (cash, inventory, fees, marks, entry windows, add cutoffs) unchanged.
rules() independently recomputes each round-21 decision from the tape and the configuration, never from the
engine's own flags: unit permissions at each add decision, the rescue's timing/window/limit, the thesis stop
condition, the bank arm and partial quantity, the tail deadline, the earned floor, the initial chase limit and
the EARLY target level. wallet() recomputes every day allowance, including the PROTECTED floor state.
"""
import math
import numpy as np
import round21 as V
import families21 as F, risk21 as K
import verify20 as V20
R = V.P18.R; L4 = V.L4; D = V.P18.D
day = V20.day


def at(t, i, m):
    k = int(np.searchsorted(t.minute, float(t.minute[i]) - m))
    return k if k <= i and t.minute[k] == t.minute[i] - m and i - k == m else None


def bid(t, i, j):
    v = t.q[i, j, 3]
    return L4.bid_of(float(v)) if np.isfinite([v, t.q[i, j, 4]]).all() and v > 0 and t.q[i, j, 4] * .2 >= L4.spec_of(t).lot else None


def rms20(series, t, k):
    a = at(t, k, 20)
    if a is None: return None
    v = np.asarray(series[a:k + 1], float)
    if not np.isfinite(v).all(): return None
    r = float(np.sqrt(np.mean(np.diff(v) ** 2))); return r if r > 0 else None


def liq(sp, p, b, lots=None):
    n = p['open'] if lots is None else lots
    return (b - p['entry']) * n * sp.lot - L4.fee(sp, b, n * sp.lot, False)


def rules(t, d, s):
    """Round-21 decision rechecks on one trimmed day; returns the number of rule events checked."""
    sp = L4.spec_of(t); n = 0; buys = [e for e in d['bank']['events'] if e['side'] == 'BUY']
    by = {p['pid']: p for g in d['groups'] for p in g['positions']}
    for g in d['groups']:
        ps = g['positions']; core = ps[0]; mech = g['mechanisms']; R0 = g['R']
        gb = [e for e in buys if e['gid'] == g['id']]
        # Units: every added tranche's decision bar satisfies the registered permission (stage = tranche order).
        for k, p in enumerate(ps[1:], 1):
            e = next(x for x in gb if x['pid'] == p['pid']); i = e['decision_i']; u = s.get('unit21'); b0 = bid(t, i, core['j'])
            assert b0 is not None
            fee0 = L4.fee(sp, g['entry'], g['original_lots'] * sp.lot, True)
            L = -fee0 + (b0 - g['entry']) * g['original_lots'] * sp.lot - L4.fee(sp, b0, g['original_lots'] * sp.lot, False)
            if u is None: assert L >= k * s['first_arm_R'] * R0 - 1e-6, (g['id'], k)
            elif u['kind'] == 'PREMIUM': assert L > 0 and b0 / g['entry'] - 1 >= k * u['level'] - 1e-9
            else:
                z = g['fut21']; assert z is not None and abs(z['noise'] - rms20(t.f[:, 3], t, d_decision(g))) < 1e-9
                assert L > 0 and g['d'] * (t.f[i, 3] - z['f0']) >= k * u['level'] * z['noise'] - 1e-9
            n += 1
        # Rescue: one per campaign, decided after the rejected order, inside the entry window, at the registered limit.
        r = [m for m in mech if m['kind'] == 'RESCUE_FILLED21']
        if r:
            m = r[0]; assert len(r) == 1 and s.get('rescue21'); e = next(x for x in gb if x['pid'] == core['pid'])
            assert e['decision_i'] == m['rescue_decision'] > m['original_decision'] and t.minute[m['rescue_decision']] < core['rule11']['end']
            x = s['rescue21']; ask = L4.ask_of(float(t.q[m['rescue_decision'], core['j'], 3]))
            limit = m['original_limit'] if x['limit'] == 'ORIGINAL' else L4.E.down(ask * (1 + x['chase']))
            assert abs(limit - m['rescue_limit']) < 1e-9 and e['price'] <= limit + 1e-9
            k0 = m['original_decision']; i = m['rescue_decision']; dd = g['d']
            assert dd * (t.close[i] - t.close[k0]) >= 0 and dd * (t.f[i, 3] - t.f[k0, 3]) >= 0
            j1 = at(t, i, 1); assert j1 is not None and min(dd * (t.close[i] - t.close[j1]), dd * (t.f[i, 3] - t.f[j1, 3])) > 0; n += 1
        # Thesis stop: premium loss AND adverse futures (and index for JOINT), recomputed with noise frozen at the add decision.
        for m in mech:
            if m['kind'] != 'THESIS_STOP21': continue
            x = s['thesis21']; p = by[m['pid']]; i = m['i']; e = next(z for z in gb if z['pid'] == p['pid']); k = e['decision_i']
            nf, nc = rms20(t.f[:, 3], t, k), rms20(t.close, t, k); b = bid(t, i, p['j']); assert b is not None and nf and nc
            own = -e['fees'] / 100 + liq(sp, p, b, m['lots'])
            assert own <= -x['loss_fraction'] * R.rupees(R.reserve(sp, p['entry'], p['lots'])) + 1e-6
            assert g['d'] * (t.f[i, 3] - t.f[k, 3]) <= -nf + 1e-9
            if x['invalidation'] == 'JOINT': assert g['d'] * (t.close[i] - t.close[k]) <= -nc + 1e-9
            n += 1
        # Bank: arm reached on fresh bids, partial quantity rounded up, at least one lot kept.
        for m in mech:
            if m['kind'] == 'BANK_ARM21':
                assert core['meta14'].get('sleeve15') == 'EARLY' and not s['add']; n += 1
        sells = [e for e in d['bank']['events'] if e['side'] == 'SELL' and e['gid'] == g['id']]
        part = [e for e in sells if e['reason'] == 'BANK21']
        if part:
            lots0 = g['original_lots']; q = min(lots0 - 1, max(1, math.ceil(lots0 * s['bank21']['fraction'] - 1e-9)))
            assert sum(e['lots'] for e in part) == q and q < lots0; n += 1
        # Tail: retained tranches sold no later than the deadline decision; no purchase after the core exit decision.
        z = g.get('tail21_state')
        if z:
            assert all(e['decision_i'] < z['start'] for e in gb) and all(e['decision_i'] >= z['start'] for e in sells)
            for m in mech:
                if m['kind'] != 'TAIL_DEADLINE21': continue
                p = by[m['pid']]; ks = [k for k in range(z['start'], m['i']) if t.minute[k] >= z['deadline'] and bid(t, k, p['j']) is not None]
                assert t.minute[m['i']] >= z['deadline'] and not ks
            n += 1
        # Earned floor: armed at >= arm x R, exit decided below floor x R (campaign net on fresh bids).
        ex = [m for m in mech if m['kind'] == 'EXIT_EARNED_FLOOR21']
        if ex:
            x = s['floor21']; i = ex[0]['i']; assert any(m['kind'] == 'FLOOR_ARM21' and m['i'] < i for m in mech)
            L = 0.
            for p in ps:
                pe = [e for e in d['bank']['events'] if e['pid'] == p['pid'] and e['i'] <= i]
                lots = sum(e['lots'] if e['side'] == 'BUY' else -e['lots'] for e in pe)
                cash = sum((-e['premium'] - e['fees']) if e['side'] == 'BUY' else (e['premium'] - e['fees']) for e in pe) / 100
                if lots: b = bid(t, i, p['j']); assert b is not None; cash += b * lots * sp.lot - L4.fee(sp, b, lots * sp.lot, False)
                L += cash
            assert L < x['floor_R'] * R0 + 1e-6, (g['id'], L); n += 1
        # Initial chase limit and EARLY target level.
        if s.get('chase21') is not None and gb and gb[0]['pid'] == core['pid'] and not r:
            e = gb[0]; ask = L4.ask_of(float(t.q[e['decision_i'], core['j'], 3])); assert e['price'] <= L4.E.down(ask * (1 + s['chase21'])) + 1e-9; n += 1
        if s.get('target21') is not None and core['meta14'].get('sleeve15') == 'EARLY':
            assert core['rule11']['target'] == s['target21']; n += 1
    return n


def d_decision(g):
    """Decision bar of the core order (the noise reference for EN217 futures units)."""
    return g['positions'][0]['decision_i']


def wallet(tapes, w, settings):
    P = peak = W = DD = 0.; carry = False; n = [0, 0, 0]; state = K.new_state()
    for row in w['days']:
        cash = round(30000 + P - W, 2); budget, scale = K.allowance(settings, R.paise(cash), peak - P, state)
        if carry: budget = 0
        assert row['budget'] == R.rupees(budget) and row['scale'] == scale and row['result']['bank']['opening'] == R.paise(cash) and row['carry_block'] == carry
        if settings.get('risk21'): assert row['floor21'] == R.rupees(state['floor'])
        d = row['result']; t = tapes[d['und'] + d['day']]; e, m = day(t, d, settings); n[0] += e; n[1] += m; n[2] += rules(t, d, settings)
        DD = max(DD, peak - P - min(0, d['marked_worst'])); P = round(P + d['net'], 2); peak = max(peak, P); W = R.rupees(R.sweep(R.paise(P), R.paise(W), settings['sweep']))
        assert (P, W) == (row['P'], row['W']); carry = carry or d['unresolved'] > 0
    assert (P, W, round(30000 + P - W, 2), round(DD, 2)) == (w['P'], w['swept'], w['wallet'], w['liq_dd'])
    return n


def main():
    import run21 as Q, evaluate21 as EV
    Q.verify_freeze(); books, _ = Q.load(); reg = F.registry(); by = {c.id: c for c in reg}
    records = Q.Records(Q.read(Q.HERE / 'ledger-index21.json')); events = marks = checks = wallets = 0; seen = set()
    for key in records:
        f = records.index[key]['file']
        if f in seen: continue
        seen.add(f); cid, u = key.split('|'); c = by[cid]; s = F.settings(c); tapes = {t.und + t.day: t for t in books[u]}; a = records[key]
        assert a['days']['adverse'][0]['bank']['budget'] == R.paise(Q.budget0(s))
        for sc, ds in a['days'].items():
            assert V.P18.metric(ds) == a['metrics'][sc]
            for d in ds: t = tapes[d['und'] + d['day']]; e, m = day(t, d, s); events += e; marks += m; checks += rules(t, d, s)
        for arm in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1'):
            for d in a[arm]: t = tapes[d['und'] + d['day']]; e, m = day(t, d, s); events += e; marks += m; checks += rules(t, d, s)
        for w in a['wallet'].values(): e, m, k = wallet(tapes, w, s); events += e; marks += m; checks += k; wallets += 1
        print('checked', key, flush=True)
    out = Q.read(Q.HERE / 'results21.json'); ch, noms = EV.evaluate(records, reg); assert ch == out['checks'] and noms == out['nominated']
    samples = []
    for fam in sorted({c.family for c in reg if c.kind == 'CELL'}):
        cs = [c for c in reg if c.kind == 'CELL' and c.family == fam]
        for u in ('NIFTY', 'SENSEX'):
            keys = [c.id + '|' + u for c in cs]
            samples += [cs[0].id + '|' + u, cs[len(cs) // 2].id + '|' + u, cs[-1].id + '|' + u, max(keys, key=lambda k: records[k]['wallet']['adverse']['P'])]
    samples += ['REF21:P21|BOTH', 'REF21:NO_ADD|BOTH', 'EN220:0006|BOTH'] + list(noms) + [ch[k]['comparator'] for k in noms]; samples = list(dict.fromkeys(samples))
    for key in samples:
        cid, u = key.split('|'); assert Q.clean(Q.score_one(books[u], by[cid])) == records[key], key; print('reproduced', key, flush=True)
    Q.atomic(Q.HERE / 'verification21.json', dict(status='PASS', ledgers=len(records), unique_files=len(seen), fee_events=events, marked_paths=marks,
             rule_rechecks=checks, wallet_paths=wallets, fresh_reruns=samples, nominated=noms, source_sha=Q.source_sha(__file__)))
    print('VERIFICATION21 PASS', len(records), len(seen), events, marks, checks, flush=True)


if __name__ == '__main__':
    main()
