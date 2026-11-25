"""Round-29 mechanics tests on real tapes and targeted perturbations. Prints PASS/FAIL only (no money).

    python -B test29.py            # run, print
    python -B test29.py --receipt  # also write test29.json
"""
from copy import copy, deepcopy
from collections import Counter
import hashlib, json, math, sys
import numpy as np
import run29 as Q
import families29 as F
import hooks29 as H
import oi29
V = Q.V; E = Q.E; R = V.R; L4 = V.L4; K = V.K
ROWS = []; BOOKS = None


def books():
    global BOOKS
    if BOOKS is None: BOOKS = Q.load()
    return BOOKS


def check(name, ok, **kw):
    ROWS.append(dict(test=name, status='PASS' if ok else 'FAIL', **kw)); print(('PASS ' if ok else 'FAIL ') + name, kw if not ok else '', flush=True)


def run(t, c, **kw):
    s = F.settings(c); return Q.engine_run(t, c, s, F.signature(c), c.id, kw.pop('scenario', 'adverse'), 30000, kw.pop('budget', 10000), **kw)


def funded(c, und='NIFTY', limit=3, pred=None):
    out = []
    for t in books()[und]:
        z = Q.day(t, c)
        if z['groups'] and (pred is None or pred(z)): out.append((t, z))
        if len(out) >= limit: break
    return out


def central(n):
    return next(c for c in Q.REG.values() if c.family == n and c.kind == 'CELL' and c.x == CENTRAL[n])


CENTRAL = {299: dict(concurrent_campaigns=2, trend_day_quota=5000), 300: dict(ttl_minutes=2, adverse_move_sigma=.5),
           301: dict(scout_cap=1250, scout_lease_minutes=3, promotion='MANAGE_ONLY'), 302: dict(cost_gate='EN287_0004', add_gain_R0=.5),
           303: dict(add_gain_R0=.5, retained_net_fraction=.25), 304: dict(progress_window_minutes=4, bank_fraction=.5),
           305: dict(forecast_horizon_minutes=2, uncertainty_multiple=.5), 306: dict(cue_ttl_minutes=2, price_anchor='ORIGINAL_CUE'),
           307: dict(oi_reading='FROZEN_EN87', action='VETO_OPPOSITION'), 308: dict(cost_quantity='PLANNED_SIZE', hurdle_multiple=1.5),
           309: dict(max_adverse_move_sigma=.5, unsent_action='CANCEL'), 310: dict(tail_cap=500, tail_exit='OWN_PREMIUM_STOP'),
           311: dict(added_strike='ONE_FURTHER_OTM', add_reservation_cap=2500), 312: dict(initial_cap=2500, headroom_fraction=.5),
           313: dict(cost_gate='EN287_0004', paid_add='GAIN_HALF_R', headroom_fraction=.5)}


# ------------------------------------------------------------------ registry and engine identity
def t_registry():
    cells = [c for c in Q.REG.values() if c.kind == 'CELL']
    grid = V.read(V.PROPOSAL / 'family-grids29.json')
    ids = [c['id'] for f in grid['families'] for c in f['cells']]
    check('registry_95_primary_cells_unique', len(cells) == 95 == len(set(c.id for c in cells)) and sorted(c.id for c in cells) == sorted(ids))
    check('registry_15_families', sorted({c.family for c in cells}) == list(range(299, 314)))
    bad = [c.id for c in Q.REG.values() if c.control in ('RANDOM_VETO', 'RANDOM_CANCEL') and F.CAL.exists() and F.calibration(c.id) is None]
    check('random_controls_calibrated_or_pending', not bad, missing=bad)


def t_engine_identity():
    """engine29 with no r29 key is engine27: complete day records equal on every NIFTY/SENSEX expiry."""
    import engine27 as E27
    bad = []
    for name in ('L', 'A50', 'HALF', 'LV2_5000', 'P'):
        c = Q.REG['REF29:' + name]; s = F.settings(c); sig = F.signature(c)
        for und in ('NIFTY', 'SENSEX'):
            for t in books()[und][::3]:
                pm = V.Q28.planmap(t, V.Q28.REG[F.REFS[name][1]]) if F.REFS[name][0] == 'R28' else V.Q27.planmap(t, V.Q27.REG[F.REFS[name][1]])
                with V.H28.install():
                    with V.Q27.scope(t, s):
                        a = E.encode(E.run(t, s, sig, c.id, planmap=pm)); b = E27.encode(E27.run(t, s, sig, c.id, planmap=pm))
                if a != b: bad.append((name, und, t.day))
    check('engine29_all_off_equals_engine27_complete_records', not bad, failures=bad[:5])


# ------------------------------------------------------------------ causality
def strip(t):
    z = copy(t); d = {}
    for k, v in t.__dict__.items():
        if k == 'oi8': continue
        d[k] = {} if k.startswith('cache') else v.copy() if isinstance(v, np.ndarray) else v
    z.__dict__ = d; return z


def perturb(t, k, seed):
    z = strip(t); rng = np.random.default_rng(seed)
    z.q = z.q.copy(); z.close = z.close.copy(); z.f = z.f.copy()
    z.q[k:, :, :4] *= rng.uniform(.5, 1.6, size=z.q[k:, :, :4].shape); z.close[k:] += rng.normal(0, 40, size=len(z.close[k:]))
    z.f[k:, :4] += rng.normal(0, 40, size=z.f[k:, :4].shape)
    return z


def t_no_lookahead():
    bad = []; n = 0
    for fam in sorted(CENTRAL):
        c = central(fam)
        for t, z in funded(c, limit=2):
            fills = sorted(e['i'] for e in z['bank']['events'])
            for k in {fills[0] + 1, fills[-1] - 1 if len(fills) > 1 else fills[0] + 3, min(t.n - 2, fills[0] + 12)}:
                if k <= 1: continue
                a = run(strip(t), c, stop_at=k); b = run(perturb(t, k, k), c, stop_at=k); n += 1
                if E.encode(a['state']) != E.encode(b['state']): bad.append((c.id, t.day, k))
    check('no_lookahead_future_perturbation_all_families', not bad and n > 20, cases=n, failures=bad[:5])


def t_restart():
    bad = []; n = 0
    for fam in sorted(CENTRAL):
        c = central(fam)
        for t, z in funded(c, limit=2):
            full = run(t, c)
            for k in sorted({e['i'] + 1 for e in z['trace']} | {e['i'] for e in z['bank']['events']}):
                a = run(t, c, stop_at=k); b = run(t, c, state=E.decode(E.encode(a['state']))); n += 1
                if E.encode(b) != E.encode(full): bad.append((c.id, t.day, k))
    check('restart_equality_at_every_state_transition', not bad and n > 50, cases=n, failures=bad[:5])


# ------------------------------------------------------------------ concurrency and depth
def spans(z, t):
    return [(g['positions'][0]['entry_i'], max([p.get('exit_i') or t.n for p in g['positions']]), g.get('stream29') or g.get('stream22') or 'P') for g in z['groups']]


def t_concurrency():
    bad = []; seen = Counter()
    for cid in ('EN299:0004', 'EN299:0005', 'EN299:0006', 'EN306:0001', 'EN300:0003:TWO_ACTIVE'):
        c = Q.REG[cid]
        for und in ('NIFTY', 'SENSEX'):
            for t in books()[und]:
                z = Q.day(t, c); sp = spans(z, t)
                for i in range(t.n):
                    live = [s for s in sp if s[0] <= i < s[1]]
                    seen[len(live)] += 1 if live else 0
                    if len(live) > 2 or max(Counter(s[2] for s in live).values(), default=0) > 1: bad.append((cid, t.day, i))
                # depth consumed once per bar and contract across all owners (buys + sells)
                spc = L4.spec_of(t); used = Counter(); pj = {p['pid']: p['j'] for g in z['groups'] for p in g['positions']}
                for e in z['bank']['events']: used[(e['i'], pj[e['pid']])] += e['lots']
                for (i, j), lots in used.items():
                    if j is not None and lots > int(t.q[i, j, 4] * .2) // spc.lot: bad.append((cid, t.day, i, 'depth'))
    check('concurrency_at_most_two_one_per_stream_and_depth_once', not bad and seen[2] > 0, two_live_bar_count=seen[2], failures=bad[:5])


def t_quota_and_one_account():
    """EN299 quotas are cumulative per stream within one 10,000 account; BOTH has one cap, never one per index."""
    bad = []
    c = Q.REG['EN299:0005']; s = F.settings(c); q = s['r27']['x']['trend_quota']
    for t in books()['NIFTY']:
        z = Q.day(t, c); sp = L4.spec_of(t); spent = Counter()
        streams = {g['id']: g.get('stream22', 'P') for g in z['groups']}
        for e in z['bank']['events']:
            # the inherited EN292 quota (hooks27.quota_cap) lapses at 14:30 in both arms; check it where it applies
            if e['side'] == 'BUY' and t.minute[e['decision_i']] < 870: spent[streams[e['gid']]] += R.reserve(sp, e['price'], e['lots'])
        if spent['N'] > R.paise(q) or spent['P'] > R.paise(10000 - q): bad.append(t.day)
        if z['bank']['max_committed'] > z['bank']['budget']: bad.append((t.day, 'cap'))
    both = [t.day for t in books()['BOTH']]
    check('quota_cumulative_and_single_account', not bad and len(both) == len(set(both)), failures=bad[:5])


# ------------------------------------------------------------------ family mechanics
def diags(c, und='NIFTY', **kw):
    out = []
    for t in books()[und]:
        z = Q.day(t, c, **kw)
        out.append((t, z, z.get('diag29', [])))
    return out


def t_retained():
    bad = []; n = Counter()
    for c in [x for x in Q.REG.values() if x.family == 300]:
        y = F.settings(c)['r29']['retain29']
        for t, z, d in diags(c):
            for e in d:
                n[e['kind']] += 1
                if e['kind'] == 'RETAIN_RECONSIDER29' and not 0 < e['i'] - e['sig'] <= y['ttl']: bad.append((c.id, t.day, e))
            for g in z['groups']:
                r = g.get('retained29')
                if r:
                    p = g['positions'][0]; ref = L4.ask_of(float(t.q[r['sig'], p['j'], 3]))
                    if p['entry'] > L4.E.down(ref * 1.01) + 1e-8: bad.append((c.id, t.day, 'limit rebased'))
    check('retained_signals_ttl_and_frozen_limit', not bad and n['RETAIN_QUEUED29'] > 0, stages=dict(n), failures=bad[:3])
    # score-attempt-1 regression: P21-stream signals (complete plans) reconsidered in every scenario/cohort/budget
    m = Counter()
    for c in [x for x in Q.REG.values() if x.family == 300]:
        for und in ('NIFTY', 'SENSEX', 'BOTH'):
            for t in books()[und]:
                for sc, b, kw in [(sc, b, {}) for sc in ('ordinary', 'adverse', 'catastrophe') for b in (10000, 2500)] +                                  [('adverse', 10000, k) for k in ({'entry_delay': 1}, {'sell_delay': 1}, {'entry_delay': 0, 'add_delay': 1})]:
                    m.update(e.get('stream') for e in Q.day(t, c, scenario=sc, budget=b, **kw).get('diag29', []) if e['kind'] == 'RETAIN_RECONSIDER29')
    check('retained_reconsideration_both_streams_all_scenarios', m['P'] > 0, reconsidered=dict(m))


def t_scouts():
    bad = []; n = Counter()
    for c in [x for x in Q.REG.values() if x.family in (301, 307)]:
        y = F.settings(c)['r29']['scout29']
        for t, z, d in diags(c):
            n.update(e['kind'] for e in d)
            for g in z['groups']:
                if g.get('role29') != 'SCOUT': continue
                p = g['positions'][0]
                if p['reserve'] > y['cap'] + 1e-6 or (y['one_lot'] and p['lots'] > 1): bad.append((c.id, t.day, 'cap'))
                sc = g['scout29']; ex = [e for e in z['bank']['events'] if e['gid'] == g['id'] and e['side'] == 'SELL']
                if sc['promoted'] is None and ex and ex[0]['reason'] == 'SCOUT_LEASE29' and t.minute[ex[0]['decision_i']] - g['entry_minute'] < y['lease']: bad.append((c.id, t.day, 'early lease'))
                if sc['promoted'] is not None and y['promotion'] == 'NONE': bad.append((c.id, t.day, 'promoted in control'))
    check('scout_cap_lease_and_promotion', not bad and n['SCOUT_PROMOTED29'] > 0, stages=dict(n), failures=bad[:3])


def t_oi():
    """Our tapes reproduce EN87's own S series exactly (hash) on every day; readings need a frozen threshold."""
    bad = []
    fz = oi29.frozen()
    for t in books()['NIFTY']:
        S = oi29.series(t)
        h = hashlib.sha256(np.nan_to_num(S, nan=-9e9).round(12).tobytes()).hexdigest()
        if h != fz[t.day]['S_sha256']: bad.append(t.day)
    check('oi_reading_equals_frozen_en87_series_all_days', not bad, days=len(books()['NIFTY']), failures=bad[:3])


def t_bank_hold_sat():
    bad = []; n = Counter()
    for c in [x for x in Q.REG.values() if x.family in (304, 305, 310)]:
        for t, z, d in diags(c):
            n.update(e['kind'] for e in d)
            for e in d:
                if e['kind'] == 'BANK29' and e['lots'] >= e['of'] and F.settings(c)['r29']['bank29']['fraction'] < 1: bad.append((c.id, t.day, 'half >= all'))
            if c.family == 310:
                for g in z['groups']:
                    for p in g['positions'][1:]:
                        if p.get('origin') == 'SAT29':
                            b = g['sat29']['banked']; cap = F.settings(c)['r29']['sat29']['cap']
                            if R.paise(p['reserve']) > min(b // 4, R.paise(cap)) + 1 or p['lots'] != 1: bad.append((c.id, t.day, 'sat reserve'))
    hd = Counter(); dbl = []
    for c in [x for x in Q.REG.values() if x.family == 305 and x.control == 'DOUBLE_CHARGE']:
        base = Q.REG[c.id.rsplit(':', 1)[0]]
        for t in books()['NIFTY']:
            a = {(e['i'], e['gid']): e['lb'] for e in Q.day(t, base).get('diag29', []) if e['kind'] == 'HOLD_READ29'}
            for e in Q.day(t, c).get('diag29', []):
                if e['kind'] == 'HOLD_READ29' and (e['i'], e['gid']) in a: hd['pairs'] += 1; dbl.append(e['lb'] <= a[(e['i'], e['gid'])] + 1e-9)
    check('bank_hold_satellite_rules', not bad and n['BANK29'] + n['BANK_UNAVAILABLE29'] > 0 and n['HOLD_READ29'] > 0, stages=dict(n), failures=bad[:3])
    check('sunk_cost_diagnostic_never_above_bound', all(dbl), pairs=hd['pairs'])


def t_v2_gate_presend():
    bad = []; n = Counter()
    for t, z, d in diags(Q.REG['REF29:V2']):
        n.update(e['kind'] for e in d)
        plans = {e['i']: e['lots'] for e in d if e['kind'] == 'V2_PLAN29'}
        for g in z['groups']:
            if g['positions'][0]['lots'] != plans.get(g['positions'][0]['entry_i'] - 1, g['positions'][0]['lots']): bad.append((t.day, 'v2 lots'))
    # PLANNED_SIZE at one lot equals the archived one-lot pays() decision
    import signals29 as S
    agree = tot = 0
    for t in books()['NIFTY'][::4]:
        for i, p in V.P23.planmap(t, F.settings(Q.REG['REF29:L'])).items():
            q = V.G.pick(t, i, p, 'ORIGINAL', 2500, 30000)
            if not q: continue
            sp = L4.spec_of(t); j = q['j']; u = S.forecast(t, i, j, p['d'])
            ask = L4.ask_of(float(t.q[i, j, 3])); bid = V.D.bid(t, i, j)
            mine = u is not None and bid is not None and u * sp.lot >= 1.5 * ((ask - bid) * sp.lot + L4.fee(sp, ask, sp.lot, True) + L4.fee(sp, bid, sp.lot, False))
            tot += 1; agree += mine == V.S27.pays(t, i, p, dict(horizon_minutes=2, cost_hurdle=1.5), '')
    check('planned_gate_at_one_lot_equals_archived_pays', tot > 10 and agree == tot, plans=tot)
    m = Counter()
    for t, z, d in diags(Q.REG['EN309:0002']): m.update(e['kind'] for e in d)
    check('presend_zero_delay_structurally_inert', sum(v for k, v in m.items() if k.startswith('PRESEND')) == 0)
    m = Counter()
    for t, z, d in diags(Q.REG['EN309:0002'], entry_delay=1): m.update(e['kind'] for e in d)
    check('presend_acts_under_send_delay', m['PRESEND_OK29'] + m['PRESEND_CANCEL29'] > 0, stages=dict(m))
    check('v2_lots_q_plus_one_or_infeasible', not bad, stages=dict(n), failures=bad[:3])


def t_controller():
    import random
    rng = random.Random(29); bad = 0
    s1 = dict(F.settings(Q.REG['REF29:L']), risk21=dict(F.PROTECTED)); s2 = F.settings(Q.REG['EN312:0006'])
    a = K.new_state(); b = K.new_state()
    for _ in range(3000):
        cash = R.paise(rng.uniform(5000, 90000))
        if Q.allowance(s1, cash, 0, a) != Q.allowance(s2, cash, 0, b): bad += 1
    check('alpha_one_controller_equals_risk21_protected', bad == 0)
    s = F.settings(Q.REG['EN312:0004']); st = K.new_state(); prev = None; mono = True
    for _ in range(500):
        d, _ = Q.allowance(s, R.paise(rng.uniform(20000, 60000)), 0, st)
        mono &= prev is None or st['floor'] >= prev; prev = st['floor']
    check('protected_floor_nondecreasing', mono)


def t_stress_paths():
    """Gap through stop, missing bids and pending-exit priority on a real funded L day (perturbed copies)."""
    c = Q.REG['REF29:A50']; bad = []
    for t, z in funded(c, limit=4):
        g = z['groups'][0]; p = g['positions'][0]; i0 = p['entry_i']; j = p['j']
        if i0 + 3 >= t.n: continue
        gap = strip(t); gap.q = gap.q.copy(); gap.q[i0 + 2:, j, :4] = np.minimum(gap.q[i0 + 2:, j, :4], p['stop'] * .5)
        a = run(gap, c)
        sells = [e for e in a['bank']['events'] if e['side'] == 'SELL' and e['pid'] == p['pid']]
        if not sells or sells[0]['price'] > p['stop']: bad.append((t.day, 'gap not filled at gap price'))
        miss = strip(t); miss.q = miss.q.copy(); miss.q[i0 + 2:i0 + 8, :, :] = np.nan
        b = run(miss, c)
        if any(i0 + 2 <= e['i'] < i0 + 8 for e in b['bank']['events'] if e['side'] == 'SELL'): bad.append((t.day, 'sold without a bid'))
        tr = a['trace']; first_exit = next((e['i'] for e in tr if e['event'] == 'EXIT_INTENT'), None)
        if first_exit is not None and any(e['event'] == 'BUY_INTENT' and e.get('add') and e['i'] >= first_exit for e in tr): bad.append((t.day, 'add after exit'))
    check('gap_through_stop_missing_bids_exit_priority', not bad, failures=bad[:3])


def main():
    for f in (t_registry, t_controller, t_engine_identity, t_concurrency, t_quota_and_one_account, t_retained, t_scouts, t_oi,
              t_bank_hold_sat, t_v2_gate_presend, t_stress_paths, t_no_lookahead, t_restart):
        try: f()
        except Exception as e: check(f.__name__, False, error=repr(e)[:300])
    ok = all(r['status'] == 'PASS' for r in ROWS)
    print('TEST29', 'PASS' if ok else 'FAIL', len(ROWS))
    if '--receipt' in sys.argv: V.atomic(Q.HERE / 'test29.json', dict(status='PASS' if ok else 'FAIL', tests=ROWS))


if __name__ == '__main__': main()
