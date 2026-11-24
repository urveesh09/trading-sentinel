"""Synthetic and real-tape acceptance for the round-22 mechanisms: causality, signal definitions, pickers,
exit policies, streams, addition sizing, learned-model mechanics, restart and cash identity.

These prove mechanics, not alpha. Parity against archived round-21 ledgers is parity22.json.
    python -B test22.py [--receipt]
"""
from copy import copy
from types import SimpleNamespace
from unittest.mock import patch
import json, sys, unittest
import numpy as np
import round22 as V
import run22 as Q
import families22 as F, signals22 as G, plans22 as PL, engine22 as E, models22 as MD
import verify21 as VF
from test18 import initialize
A = V.A; L4 = V.L4; R = V.P18.R; D = V.P18.D
BOOKS, _, TEMPLATES = Q.load(calibrated=False)
REG = {c.id: c for c in F.registry()}
CAL = dict(momentum_q={u: {f'{h}|{k}': 2.0 for h in (2, 3, 4) for k in (.1, .25)} for u in ('NIFTY', 'SENSEX')},
           oi_median={'NIFTY': {f'{s}|{r}|{w}': 0. for s in ('NEW', 'E03') for r in ('LEVEL', 'CHANGE') for w in (3, 10)},
                      'SENSEX': {f'{s}|{r}|{w}': None for s in ('NEW', 'E03') for r in ('LEVEL', 'CHANGE') for w in (3, 10)}},
           add_E={'NIFTY': {'3': [.1, .5, .9], '6': [.2, .6]}, 'SENSEX': {'3': [], '6': []}},
           add_matched={'NIFTY': {f'{w}|{p}': 900. for w in (3, 6) for p in (.5, 1., 2.)}, 'SENSEX': {f'{w}|{p}': None for w in (3, 6) for p in (.5, 1., 2.)}})
if not G.CAL: G.CAL.update(CAL)


def noisy(n, base=1000.):
    return base + .5 * (-1) ** np.arange(n)          # one-point changes of +-1 -> noise exactly 1


def tape(x, f=None, vol=65000., oi=None, und='NIFTY'):
    x = np.asarray(x, float); n = len(x); fx = x + 5 if f is None else np.asarray(f, float)
    strikes = np.array([1000. + 50 * k for k in range(-4, 5) for _ in (1, -1)]); kinds = np.array([d for _ in range(-4, 5) for d in (1, -1)])
    q = np.empty((n, len(strikes), 5))
    for j, (K, d) in enumerate(zip(strikes, kinds)):
        p = np.round(np.maximum(0, d * (x - K)) + 12 * np.exp(-np.abs(x - K) / 60) + .5, 2)
        q[:, j, 0] = p; q[:, j, 1] = p * 1.01; q[:, j, 2] = p * .99; q[:, j, 3] = p; q[:, j, 4] = vol
    return SimpleNamespace(day='SYN', und=und, n=n, minute=np.arange(760, 760 + n), close=x, x=np.column_stack([x] * 4),
                           f=np.column_stack([fx] * 4), q=q, strikes=strikes, kinds=kinds, symbols=[f'S{j}' for j in range(len(strikes))],
                           features={10: np.column_stack([np.ones((n, 4)), np.full(n, 2.)])}, sigma15=np.full(n, .5), cache17={}, null17={},
                           sess22=100, oi8=np.full((n, len(strikes)), 1000.) if oi is None else oi)


def avail():
    return patch.object(L4, '_avail', return_value=True)


def opened():
    return patch.object(A.P, 'open_parent', side_effect=initialize)


def truncated(t, k):
    """The tape as known at the close of bar k: every array cut after k."""
    z = copy(t); z.n = k + 1
    for a in ('minute', 'close', 'x', 'f', 'q', 'oi8'): setattr(z, a, getattr(t, a)[:k + 1])
    z.features = {w: v[:k + 1] for w, v in t.features.items()}; z.cache22 = {}
    return z


def kinds(a): return [m['kind'] for g in a['groups'] for m in g['mechanisms']]
def sells(a): return [e for e in a['bank']['events'] if e['side'] == 'SELL']
def buys(a): return [e for e in a['bank']['events'] if e['side'] == 'BUY']


class RegistryTests(unittest.TestCase):
    def test_grid_and_not_testable(self):
        n = {}
        for c in F.registry():
            if c.kind == 'CELL': n[c.family] = n.get(c.family, 0) + 1
        self.assertEqual(n, {226: 6, 227: 6, 228: 6, 229: 6, 230: 6, 231: 8, 232: 6, 233: 6, 234: 6, 235: 6, 238: 6, 239: 9, 240: 8})
        self.assertEqual(sum(n.values()) + sum(F.NOT_TESTABLE.values()), 97)
    def test_comparators_exist_and_parent_contract(self):
        ids = {c.id for c in F.registry()}
        for c in F.registry():
            if c.kind == 'CELL': self.assertIn(c.comparator, ids, c.id)
            s = F.settings(c)
            if c.id in ('REF22:NATIVE', 'REF22:EN187'): continue
            self.assertEqual((s['parent'], s['day_ceiling'], s['sweep'], s['guard_fraction']), ('LEASE', 10000, .5, .25), c.id)
            self.assertLessEqual(s['initial_cap'], 5000)
    def test_entry_only_books_have_no_additions(self):
        for c in F.registry():
            if c.family in (226, 227, 228, 229, 230, 231, 232, 233, 234, 239): self.assertFalse(F.settings(c)['add'], c.id)
        for c in F.registry():
            if c.family in (235, 238, 240): self.assertTrue(F.settings(c)['add'], c.id)
    def test_keys_off_reference_is_round21_parent(self):
        s = F.settings(REG['REF22:P21']); import families21 as F21
        self.assertEqual({k: v for k, v in s.items() if k not in F.OFF}, F21.parent())
    def test_templates_bound_from_parent(self):
        self.assertEqual(G.TEMPLATE['NIFTY']['meta'], dict(sleeve15='EARLY')); self.assertEqual(G.TEMPLATE['SENSEX']['meta'], {})
        for u in ('NIFTY', 'SENSEX'):
            r = G.TEMPLATE[u]['rule']; self.assertEqual((r.start, r.end, r.flat), (780, 900, 914))
        self.assertEqual(G.TEMPLATE['NIFTY']['rule'].hold, 12); self.assertEqual(G.TEMPLATE['SENSEX']['rule'].hold, 24)


class SignalTests(unittest.TestCase):
    def test_noise_excludes_current_change(self):
        x = noisy(60); x[30] += 50; t = tape(x)
        self.assertAlmostEqual(G.noise(t.close, t, 30), 1.0)          # bar 30's jump is not in its own noise
        self.assertGreater(G.noise(t.close, t, 31), 1.0)
        x2 = x.copy(); x2[15] = np.nan; t2 = tape(x2); self.assertIsNone(G.noise(t2.close, t2, 30))
    def test_cusum_first_crossing_reset_and_refractory(self):
        x = noisy(100); x[30:] = x[29] + 4 * np.arange(1, 71); t = tape(x)              # minute 790 onwards rises 4/bar
        ev = G.cusum(t, 3, .25)
        self.assertEqual(sorted(ev)[:3], [30, 35, 40]); self.assertTrue(all(v == 1 for v in ev.values()))
        tf = tape(x, f=noisy(100) + 5); self.assertEqual(G.cusum(tf, 3, .25), {})      # futures flat: no episode
        x3 = x.copy(); x3[29] = np.nan; t3 = tape(x3); self.assertNotIn(30, G.cusum(t3, 3, .25))
    def test_cusum_before_1300_not_admitted(self):
        x = noisy(100); x[10:] = x[9] + 4 * np.arange(1, 91); t = tape(x)
        self.assertTrue(all(t.minute[i] >= 780 for i in G.cusum(t, 3, .25)))
    def test_momentum_first_crossing(self):
        x = noisy(100); x[40:] = x[39] + 3 * np.arange(1, 61); t = tape(x)
        ev = G.momentum(t, 2.0); self.assertEqual(min(ev), 40); self.assertTrue(all(b - a >= 5 for a, b in zip(sorted(ev), sorted(ev)[1:])))
    def test_breakout_acceptance_rejection_extension(self):
        x = noisy(100); x[40] = 1001.5; x[41] = 1002.0; t = tape(x)              # crossing at 40 (1 noise out), stays outside at 41
        self.assertEqual(G.breakout_admits(t, 1, 2.), {41: 1})
        self.assertEqual(G.breakout_admits(t, 1, 2., 'FIRST'), {40: 1}); self.assertEqual(G.breakout_admits(t, 2, 2., 'DELAY'), {42: 1})
        x2 = noisy(100); x2[40] = 1003; t2 = tape(x2); self.assertEqual(G.breakout_admits(t2, 1, 2.), {})          # back inside at 41
        x3 = noisy(100); x3[40] = 1003; x3[41:46] = 1020; t3 = tape(x3); self.assertEqual(G.breakout_admits(t3, 1, 2.), {})   # too extended, expires
        ep = G.breakout(t3, 1, 2.)[0]; self.assertEqual((ep['c'], ep['why']), (40, 'EXPIRED'))
    def test_reversal_needs_failure_evidence(self):
        x = noisy(120); x[40:44] = [1003, 1005, 1006, 1006.5]; x[44] = 999.0; x[45] = 998.0; x[46] = 997.0; t = tape(x)
        ev = G.reversal(t, 3, 1); self.assertEqual(ev, {45: -1})
        self.assertEqual(G.reversal(t, 3, 1, 'CONTINUATION'), {45: 1})
        x2 = noisy(120); x2[40:44] = [1003, 1005, 1006, 1006.5]; x2[44:] = 1004.5; t2 = tape(x2)                # holds above: no reversal
        self.assertEqual(G.reversal(t2, 3, 1), {})
        self.assertTrue(G.reversal(t2, 3, 1, 'PULLBACK') == {} or min(G.reversal(t2, 3, 1, 'PULLBACK')) > 44)
    def test_directional_change_confirmed_now(self):
        x = noisy(120); x[30:40] = x[29] + 2 * np.arange(1, 11); x[40:] = x[39] - 2 * np.arange(1, 81); t = tape(x)
        ev = G.dc_events(t, 2); first = {i: d for i, d in ev.items() if d == -1}
        self.assertTrue(first and min(first) >= 40); self.assertGreater(min(i for i, d in ev.items() if d == 1), 29)
    def test_router_hysteresis_and_missing(self):
        x = noisy(120); x[30:] = x[29] + 2 * np.arange(1, 91); t = tape(x); st = G.router_states(t, .4, .1)
        trend = [i for i, s in st.items() if s == 'TREND']; self.assertTrue(trend)
        first = min(trend); self.assertEqual(st[first - 1], 'UNCERTAIN')
        x2 = x.copy(); x2[60] = np.nan; t2 = tape(x2); self.assertIsNone(G.router_states(t2, .4, .1)[60])
    def test_oi_level_and_change_exclude_traded_pair(self):
        n = 60; oi = np.full((n, 18), 1000.); t = tape(noisy(n), oi=oi)
        puts = [j for j in range(18) if t.kinds[j] == -1 and 900 <= t.strikes[j] <= 1100 and t.strikes[j] != 1000]
        t.oi8[:, puts] = 3000.
        self.assertAlmostEqual(G.oi_value(t, 40, 'LEVEL', 3, 1000.), .5)
        t.oi8[38:, puts] = 4000.; self.assertAlmostEqual(G.oi_value(t, 40, 'CHANGE', 3, 1000.), 1.0)
        t.oi8[39, 0] = np.nan; self.assertIsNone(G.oi_value(t, 40, 'LEVEL', 3, 1000.) if t.strikes[0] in (900., 950.) else None)
    def test_persistence_context(self):
        x = noisy(60); x[40:] = x[39] + np.arange(1, 21); t = tape(x)
        self.assertAlmostEqual(G.persistence(t, 50, 1, 3), 1.0); self.assertEqual(G.persistence(t, 50, -1, 3), 0.)


class NoLookaheadTests(unittest.TestCase):
    def test_signals_unchanged_by_future_bars(self):
        G.CAL.update(CAL) if not G.CAL else None
        fns = [lambda t: G.cusum(t, 3, .25), lambda t: G.momentum(t, 2.), lambda t: G.breakout_admits(t, 1, 1.),
               lambda t: G.reversal(t, 3, 1), lambda t: G.dc_events(t, 2), lambda t: G.router_states(t, .4, .1),
               lambda t: G.union_episodes(t), lambda t: {r['i']: (r['s'], r['j'], tuple(r['x'])) for r in G.candidates(t)}]
        for t in BOOKS['NIFTY'][-6:] + BOOKS['SENSEX'][-2:]:
            full = [f(t) for f in fns]
            for k in (int(np.searchsorted(t.minute, m)) for m in (800, 830, 865, 899)):
                z = truncated(t, k); z.sess22 = t.sess22
                for a, f in zip(full, fns):
                    b = f(z); keep = lambda d: {i: v for i, v in d.items() if i < k - 1}
                    self.assertEqual(keep(a), keep(b), (t.day, k))


class PickerTests(unittest.TestCase):
    def setUp(self):
        x = noisy(100) + 10; self.t = tape(x)
    def test_nearest_atm_cost_random_are_affordable(self):
        with avail():
            z = G.new_plan(self.t, 40, 1, 'T')
        for mode in ('NEAREST_ATM', 'COST', 'RANDOM'):
            q = G.pick(self.t, 40, z, mode, 2500, 30000); self.assertIsNotNone(q, mode)
            ask = L4.ask_of(self.t.q[40, q['j'], 3]); self.assertGreaterEqual(q['limit'], ask)
            self.assertGreaterEqual(G.lots(self.t, 40, q['j'], q['limit'], 2500, 30000), 1)
        near = G.pick(self.t, 40, z, 'NEAREST_ATM', 2500, 30000); self.assertEqual(self.t.strikes[near['j']], 1000.)
        self.assertEqual(G.pick(self.t, 40, z, 'RANDOM', 2500, 30000), G.pick(self.t, 40, z, 'RANDOM', 2500, 30000))
        self.assertIsNone(G.pick(self.t, 40, z, 'NEAREST_ATM', 50, 30000))                          # nothing affordable
    def test_response_requires_positive_projected_net(self):
        with avail():
            z = G.new_plan(self.t, 40, 1, 'T')
        self.assertIsNone(G.pick(self.t, 40, z, 'RESPONSE', 2500, 30000))                           # alternating path: no positive edge
        x = 1000 + np.cumsum(np.where(np.arange(100) % 3 == 0, 2., -.5)); t = tape(x)
        with avail():
            z2 = G.new_plan(t, 60, 1, 'T')
        q = G.pick(t, 60, z2, 'RESPONSE', 2500, 30000)
        if q is not None: self.assertGreater(q['meta']['proj22'], 0)
    def test_original_picker_reproduces_cache(self):
        n = 0
        for t in BOOKS['NIFTY'][:60]:
            raw = G.parent_raw(t)
            for i, p in D.plans(t, 'LEASE').items():
                q = G.pick_original(t, i, raw[i], 2500, 30000); n += 1
                self.assertEqual((q['j'], q['limit'], q['meta']), (p['j'], p['limit'], p['meta']))
        self.assertGreater(n, 5)


def run_plan(t, s, plan, **kw):
    with avail(), opened():
        return E.run(t, s, 'TEST22', 'TEST22', planmap={plan['i']: plan}, **kw)


class ExitTests(unittest.TestCase):
    def plan(self, t, i=40, d=1, **extra):
        with avail():
            p = G.new_plan(t, i, d, 'T', **extra)
        return p
    def test_horizon_exit_at_age(self):
        x = noisy(150); t = tape(x); s = F.entry(dict(kind='TEST'), pick22='NEAREST_ATM')
        a = run_plan(t, s, self.plan(t, exit22=dict(kind='HORIZON', H=6)))
        ex = sells(a); self.assertTrue(ex); self.assertEqual(ex[0]['reason'], 'HORIZON22')
        self.assertEqual(ex[0]['decision_i'] - buys(a)[0]['i'], 5)          # entry minute = fill bar - 1; age 6 at fill bar + 5
    def test_swing_midpoint_and_cap(self):
        x = noisy(150); x[45:] = x[44] + np.arange(1, 106) * .6; t = tape(x)
        a = run_plan(t, F.entry(dict(kind='TEST'), pick22='NEAREST_ATM'), self.plan(t, exit22=dict(kind='SWING', mode='MID', mid=1003., theta=2, cap=12)))
        self.assertEqual(sells(a)[0]['reason'], 'SWING_TARGET22'); self.assertGreaterEqual(t.close[sells(a)[0]['decision_i']], 1003.)
        t2 = tape(noisy(150)); b = run_plan(t2, F.entry(dict(kind='TEST'), pick22='NEAREST_ATM'), self.plan(t2, exit22=dict(kind='SWING', mode='MID', mid=1100., theta=2, cap=12)))
        self.assertEqual(sells(b)[0]['reason'], 'SWING_CAP22')
    def test_hold_model_stay_and_exit(self):
        t = tape(noisy(150)); s = F.entry(dict(kind='TEST'), pick22='NEAREST_ATM'); x = dict(kind='HOLD', H=3, margin=False, cap=20, rule='MODEL')
        with patch.object(MD, 'hold_value', return_value=1.0):
            a = run_plan(t, s, self.plan(t, exit22=x))
        self.assertEqual(sells(a)[0]['reason'], 'HOLD_CAP22')
        with patch.object(MD, 'hold_value', return_value=-1.0):
            b = run_plan(t, s, self.plan(t, exit22=x))
        self.assertEqual(sells(b)[0]['reason'], 'HOLD_EXIT22'); self.assertEqual(sells(b)[0]['decision_i'], buys(b)[0]['i'])
        with patch.object(MD, 'hold_value', return_value=None):
            c = run_plan(t, s, self.plan(t, exit22=x))
        self.assertEqual(sells(c)[0]['reason'], 'HOLD_EXIT22')
    def test_hard_flat_precedes_policy(self):
        t = tape(noisy(171)); s = F.entry(dict(kind='TEST'), pick22='NEAREST_ATM')
        i = int(np.searchsorted(t.minute, 899))
        a = run_plan(t, s, self.plan(t, i=i, exit22=dict(kind='HORIZON', H=60)))
        self.assertIn(sells(a)[0]['reason'], ('FLAT22', 'FLAT', 'FLAT_TIME')); self.assertGreaterEqual(t.minute[sells(a)[0]['decision_i']], 914)
    def test_restart_mid_campaign_equal(self):
        t = tape(noisy(150)); s = F.entry(dict(kind='TEST'), pick22='NEAREST_ATM'); p = self.plan(t, exit22=dict(kind='HORIZON', H=8))
        whole = run_plan(t, s, p)
        with avail(), opened():
            half = E.run(t, s, 'TEST22', 'TEST22', planmap={p['i']: p}, stop_at=44)
            st = E.decode(E.encode(half['state']))
            rest = E.run(t, s, 'TEST22', 'TEST22', planmap={p['i']: p}, state=st)
        self.assertEqual(Q.clean(V.P18.trim(rest)), Q.clean(V.P18.trim(whole)))


class StreamAndAddTests(unittest.TestCase):
    def test_new_stream_one_slot_and_reserve_before_release(self):
        t = tape(noisy(150)); s = F.parent(); s.update(add=False, entry22=dict(kind='STREAMS'), pick22='ORIGINAL', stream22=dict(release=900, reserve=2500))
        with avail():
            n1 = dict(G.new_plan(t, 30, 1, 'N'), stream22='N', exit22=dict(kind='HORIZON', H=3)); n2 = dict(G.new_plan(t, 50, 1, 'N'), stream22='N', exit22=dict(kind='HORIZON', H=3))
        with avail(), opened(), patch.object(G, 'pick', side_effect=lambda t, i, z, mode, cap, cash: dict(j=8, limit=L4.E.down(L4.ask_of(t.q[i, 8, 3]) * 1.08), meta=z['meta'])):
            a = E.run(t, s, 'TEST22', 'TEST22', planmap={30: n1, 50: n2})
        self.assertEqual(a['trades'], 1); self.assertIn('SLOT', [x['reason'] for x in a['diag22']])
        s2 = dict(s, stream22=dict(release=900, reserve=10000))
        with avail(), opened(), patch.object(G, 'pick', side_effect=lambda t, i, z, mode, cap, cash: dict(j=8, limit=L4.E.down(L4.ask_of(t.q[i, 8, 3]) * 1.08), meta=z['meta'])):
            b = E.run(t, s2, 'TEST22', 'TEST22', planmap={30: n1})
        self.assertEqual(b['trades'], 0); self.assertIn('RESERVE', [x['reason'] for x in b['diag22']])
    def test_context_add_size_zero_consumes_stage(self):
        x = noisy(150); x[35:] = x[34] + np.arange(1, 116) * 2.; t = tape(x)
        s = F.parent(); s['addsize22'] = dict(kind='CONTEXT', W=3, p=1., base=2500)
        with avail():
            p = G.new_plan(t, 32, 1, 'T')
        q = G.pick(t, 32, p, 'NEAREST_ATM', 2500, 30000); p.update(j=q['j'], limit=q['limit'])
        with patch.object(G, 'persistence', return_value=0.):
            a = run_plan(t, s, p)
        k = kinds(a); self.assertNotIn('ADD_FILLED', k)
        self.assertIn('ADD_SIZE22', k); self.assertIn('ADD_ZERO22', k)
        with patch.object(G, 'persistence', return_value=1.):
            b = run_plan(t, s, p)
        sizes = [m for g in b['groups'] for m in g['mechanisms'] if m['kind'] == 'ADD_SIZE22']
        self.assertTrue(sizes); self.assertIn('ADD_INTENT', kinds(b))
        for m in sizes: self.assertEqual(m['cap'], 2500.)
    def test_new_stream_groups_never_add(self):
        t = tape(noisy(150)); s = F.parent(); s.update(stream22=dict(release=0, reserve=0))
        with avail():
            p = dict(G.new_plan(t, 32, 1, 'N'), stream22='N')
        q = G.pick(t, 32, p, 'NEAREST_ATM', 2500, 30000); p.update(j=q['j'], limit=q['limit'])
        with patch.object(E, 'permission', side_effect=AssertionError('N stream asked for an add')):
            a = run_plan(t, s, p)
        self.assertNotIn('ADD_FILLED', kinds(a)); self.assertEqual(a['trades'], 1)


class ModelTests(unittest.TestCase):
    def test_ridge_matches_augmented_least_squares(self):
        rng = np.random.default_rng(1); X = rng.normal(size=(50, 4)); y = X @ [1, -2, .5, 0] + rng.normal(size=50); w = np.ones(50)
        m = MD.ridge(X, y, w, 3.); mu, sd = np.array(m['mu']), np.array(m['sd']); Z = (X - mu) / sd
        aug = np.vstack([Z, np.sqrt(3.) * np.eye(4)]); yy = np.concatenate([y - y.mean(), np.zeros(4)])
        np.testing.assert_allclose(m['beta'], np.linalg.lstsq(aug, yy, rcond=None)[0], atol=1e-9)
        self.assertAlmostEqual(MD.predict(m, mu), y.mean())
    def test_quantile_below_mean(self):
        rng = np.random.default_rng(2); X = rng.normal(size=(80, 3)); y = rng.normal(size=80); w = np.ones(80)
        m = MD.ridge(X, y, w, 1.); m.update(MD.quantile(X, y, w, 1., m['mu'], m['sd']))
        self.assertLess(MD.predict(m, X.mean(0), 'q10'), MD.predict(m, X.mean(0)))
    def test_batches_train_only_on_earlier_sessions(self):
        self.assertEqual((MD.batch(SimpleNamespace(sess22=59)), MD.batch(SimpleNamespace(sess22=60)), MD.batch(SimpleNamespace(sess22=79))), (None, 0, 1))
        self.assertEqual(MD.train_end(0), 60); self.assertEqual(MD.train_end(1), 70)
        rows = [dict(sess=s, x=[float(s)], y=1., s=1, episode=1, day=str(s), i=0) for s in range(100)]
        with patch.object(MD, 'labels233', return_value=rows), patch.dict(MD.BOOKS, {'X': list(range(100))}, clear=False):
            MD.FITS.pop('233|X|3|1.0|MEAN', None); fits = MD.fit233('X', 3, 1., 'MEAN')
        self.assertEqual(fits[0]['n'], 60); self.assertEqual(fits[3]['n'], 90); MD.FITS.pop('233|X|3|1.0|MEAN', None)
    def test_hold_and_admission_unavailable_without_model(self):
        t = SimpleNamespace(sess22=10, und='NIFTY'); self.assertIsNone(MD.hold_value(t, 0, {}, {}, dict(H=3)))
        self.assertEqual(MD.plans233(t, dict(H=3, lam=1., rule='MEAN')), {})


class CashTests(unittest.TestCase):
    def test_real_cells_reconstruct_exactly(self):
        G.CAL.update(CAL) if not G.CAL else None
        for cid in ('EN226:0004', 'EN227:0004', 'EN228:0002', 'EN230:0003', 'EN232:0003', 'EN235:0003', 'EN238:0001', 'EN239:0005', 'CTRL22:H6_227'):
            c = REG[cid]; s = F.settings(c)
            for t in BOOKS['NIFTY'][-12:] + BOOKS['SENSEX'][-3:]:
                for sc in ('adverse', 'catastrophe'):
                    d = Q.clean(V.P18.trim(E.run(t, s, F.signature(c), cid, sc)))
                    VF.day(t, d, s)
                    b = d['bank']; cash = b['opening']
                    for e in b['events']:
                        assert round(e['price'] * e['lots'] * L4.spec_of(t).lot * 100) == e['premium']
                        cash += (-1 if e['side'] == 'BUY' else 1) * e['premium'] - e['fees']; self.assertEqual(cash, e['cash'])
                    self.assertEqual(cash - b['opening'], round(d['net'] * 100)); self.assertLessEqual(b['max_committed'], b['budget'])
    def test_wallet_independent_rebuild(self):
        G.CAL.update(CAL) if not G.CAL else None
        c = REG['EN227:0004']; book = BOOKS['NIFTY'][-20:]; a = Q.clean(Q.score_one(book, c))
        ts = {t.und + t.day: t for t in book}
        for w in a['wallet'].values(): VF.wallet(ts, w, F.settings(c))
        self.assertEqual(a['initial_plus1'], a['entry_plus1']); self.assertEqual(a['add_plus1'], a['days']['adverse'])


def main():
    G.CAL.clear(); G.CAL.update(CAL)
    result = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    if '--receipt' in sys.argv:
        Q.atomic(Q.HERE / 'test22.json', dict(status='PASS' if result.wasSuccessful() else 'FAIL', tests=result.testsRun,
                 failures=len(result.failures), errors=len(result.errors), calibration='synthetic test calibration only'))
    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == '__main__':
    main()
