"""Synthetic acceptance for the round-20 mechanisms: cash, causality, lots, restart and alias invariants.

These prove mechanics, not alpha. Parity against the archived round-18 ledgers is parity20.json.
"""
import json, math, unittest
from dataclasses import replace
from unittest.mock import patch
import numpy as np
import round20 as V
from round20 import A, L4
import families20 as F, risk20 as K, engine20 as E, verify20 as VF
import data18 as D
from test18 import fixture, initialize
R = V.P18.R
REG = {c.id: c for c in F.registry()}


def run(t, plan, c, **kw):
    with patch.object(D, 'plans', return_value={32: plan}), patch.object(A.P, 'open_parent', side_effect=initialize):
        return E.run_day(t, c, **kw)


def rising(): p = np.full(90, 10.); p[34:] = np.linspace(12, 34, 56); return p


def kinds(a): return [m['kind'] for g in a['groups'] for m in g['mechanisms']]


def buys(a): return [e for e in a['bank']['events'] if e['side'] == 'BUY']


def cell(f, **x): return next(c for c in F.registry() if c.kind == 'CELL' and c.family == f and all(c.x.get(k) == v for k, v in x.items()))


class RegistryTests(unittest.TestCase):
    def test_finite_grid_matches_proposal(self):
        n = {}
        for c in F.registry():
            if c.kind == 'CELL': n[c.family] = n.get(c.family, 0) + 1
        self.assertEqual(n, {201: 12, 202: 9, 203: 6, 204: 6, 205: 6, 206: 6, 207: 8, 208: 6, 209: 6, 210: 16})
        self.assertEqual(sum(n.values()) - 2, 79)   # 79 proposed + 2 pre-registered EN207:r1 cells
    def test_every_comparator_exists(self):
        ids = {c.id for c in F.registry()}
        for c in F.registry():
            if c.kind == 'CELL': self.assertIn(c.comparator, ids)
    def test_declared_aliases(self):
        base = F.signature(REG['REF20:BASE'])
        for cid in ('EN202:0006', 'EN205:0006', 'EN206:0001', 'EN208:0004', 'EN210:0001', 'EN201:0002:LEGACY', 'EN203:0001:NO_CHECK'):
            self.assertEqual(F.signature(REG[cid]), base, cid)
        self.assertEqual(F.signature(REG['EN201:0001:WIDE']), F.signature(REG['EN201:0001:LEGACY']))
        self.assertEqual(F.signature(REG['EN201:0001:LEGACY']), F.signature(REG['REF20:UPFRONT']))
        self.assertEqual(F.signature(REG['EN203:0004:NO_ADD']), F.signature(REG['REF20:NO_ADD']))
    def test_central_settings_are_registered_cells(self):
        s = F.settings(REG['EN210:0016'])
        self.assertEqual((s['risk20'], s['cost20'], s['tranche20'], s['agg20']), (F.CENTRAL['risk20'], F.CENTRAL['cost20'], F.CENTRAL['tranche20'], F.CENTRAL['agg20']))
    def test_parent_contract_is_unchanged(self):
        for c in F.registry():
            s = F.settings(c)
            self.assertEqual((s['parent'], s['day_ceiling'], s['sweep'], s['guard_fraction']), ('LEASE', 10000, .5, .25))
            self.assertLessEqual(s['initial_cap'], 7500)


class AllowanceTests(unittest.TestCase):
    def test_legacy_delegates_exactly(self):
        s = F.settings(REG['REF20:BASE'])
        for cash in (3000000, 2400000, 900000):
            for dd in (0, 1499.99, 1500, 3000, 3999.99, 4000, 9000): self.assertEqual(K.allowance(s, cash, dd), R.allowance(s, cash, dd))
    def test_headroom_shrinks_with_drawdown_and_never_resets(self):
        s = dict(F.settings(REG['REF20:BASE']), risk20=dict(kind='HEADROOM', A=4000, use=.5))
        vals = [K.allowance(s, 3000000, dd)[0] for dd in (0, 500, 1000, 2000, 3999, 4000, 5000)]
        self.assertEqual(vals[:3], [200000, 175000, 150000]); self.assertEqual(vals[-2:], [0, 0]); self.assertEqual(vals, sorted(vals, reverse=True))
    def test_headroom_caps_ten_thousand_and_one_third_cash(self):
        s = dict(F.settings(REG['REF20:BASE']), risk20=dict(kind='HEADROOM', A=8000, use=1.))
        self.assertEqual(K.allowance(s, 3000000, 0)[0], 800000); self.assertEqual(K.allowance(s, 1500000, 0)[0], 500000)
    def test_wide_scales_legacy_steps(self):
        s = dict(F.settings(REG['REF20:BASE']), risk20=dict(kind='WIDE', A=8000))
        self.assertEqual([K.allowance(s, 3000000, dd)[0] for dd in (0, 2999, 3000, 6000, 8000)], [1000000, 1000000, 500000, 250000, 0])
    def test_constant_does_not_adjust(self):
        s = dict(F.settings(REG['REF20:BASE']), risk20=dict(kind='CONSTANT', A=4000, use=.25))
        self.assertEqual([K.allowance(s, 3000000, dd)[0] for dd in (0, 3999, 4000)], [100000, 100000, 0])
    def test_registered_controllers_reach_settings(self):
        self.assertEqual(F.settings(REG['EN201:0012'])['risk20'], dict(kind='HEADROOM', A=8000, use=1.))
        self.assertEqual(F.settings(REG['EN201:0012:CONSTANT'])['risk20'], dict(kind='CONSTANT', A=8000, use=1.))
        self.assertIsNone(F.settings(REG['EN201:0012:LEGACY'])['risk20'])


class SizingAndContractTests(unittest.TestCase):
    def test_one_lot_initial_and_one_lot_adds(self):
        t, p = fixture(rising()); a = run(t, p, cell(205, initial_size='ONE', add_size='ONE'))
        b = buys(a); self.assertEqual(b[0]['lots'], 1); self.assertTrue(len(b) > 1); self.assertTrue(all(e['lots'] == 1 for e in b))
    def test_half_original_rounded_up(self):
        t, p = fixture(rising()); base = run(t, p, REG['REF20:BASE']); n0 = buys(base)[0]['lots']
        t, p = fixture(rising()); a = run(t, p, cell(205, initial_size='FIT2500', add_size='HALF_UP'))
        self.assertEqual(buys(a)[0]['lots'], n0); self.assertTrue(all(e['lots'] <= math.ceil(n0 / 2) for e in buys(a)[1:])); self.assertTrue(len(buys(a)) > 1)
    def test_atm_and_beyond_choose_quoted_current_strikes(self):
        t, p = fixture(); i = 40; atm = round(t.close[i] / 50) * 50
        self.assertEqual(t.strikes[E.shifted(t, i, 0, 1, 'ATM')], atm); self.assertEqual(t.strikes[E.shifted(t, i, 0, 1, 'ATM_BEYOND')], atm + 50)
        t.strikes[1] = 900.; self.assertIsNone(E.shifted(t, i, 0, 1, 'ATM'))
    def test_atm_add_buys_a_different_contract_only_for_the_add(self):
        t, p = fixture(rising()); a = run(t, p, cell(206, add_contract='ATM', add_cap=2500)); g = a['groups'][0]
        self.assertEqual(g['positions'][0]['j'], 0); self.assertTrue(len(g['positions']) > 1); self.assertNotEqual(g['positions'][1]['j'], 0)


class CutoffTests(unittest.TestCase):
    def test_add_cutoff_values(self):
        r = replace(fixture()[1]['r'], end=870, flat=914)
        self.assertEqual(E.add_cutoff(r, {}), 870)
        self.assertEqual(E.add_cutoff(r, dict(cutoff20=dict(latest=905, remaining=8))), 905)
        self.assertEqual(E.add_cutoff(r, dict(cutoff20=dict(latest=910, remaining=8))), 906)
    def test_later_latest_time_permits_an_add_the_entry_window_blocked(self):
        t, p = fixture(rising()); p['r'] = replace(p['r'], end=790); base = run(t, p, REG['REF20:BASE'])
        self.assertEqual(len(buys(base)), 1); self.assertTrue(any(z['kind'] == 'CUTOFF_BLOCK' and z['binding'] == ['ENTRY_END'] for z in base['diag20']))
        t, p = fixture(rising()); p['r'] = replace(p['r'], end=790); a = run(t, p, cell(207, latest=895, remaining=4))
        self.assertGreater(len(buys(a)), 1); self.assertTrue(all(t.minute[e['i']] - 1 < 826 for e in buys(a)))
    def test_initial_entry_window_is_not_extended(self):
        t, p = fixture(); p['r'] = replace(p['r'], end=783); a = run(t, p, cell(207, latest=905, remaining=4), entry_delay=1)
        self.assertEqual(a['bank']['events'], [])


class RetryTests(unittest.TestCase):
    def spike(self):
        t, p = fixture(rising()); base = run(t, p, REG['REF20:BASE']); k = buys(base)[1]['i']
        t, p = fixture(rising()); t.q[k, :, 0] *= 3; return t, p, k
    def test_base_rejection_is_final(self):
        t, p, k = self.spike(); a = run(t, p, REG['REF20:BASE'])
        self.assertTrue(any(e['event'] == 'BUY_REJECT' for e in a['trace'])); self.assertEqual(len(buys(a)), 1)
    def test_hold_retries_once_at_the_old_limit(self):
        t, p, k = self.spike(); a = run(t, p, cell(208, chase=.08, retry='HOLD1')); b = buys(a)
        self.assertIn('HOLD_RETRY20', kinds(a)); self.assertEqual(b[1]['i'], k + 1); self.assertEqual(len([e for e in a['trace'] if e['event'] == 'BUY_INTENT']), len(b))
    def test_reprice_is_one_new_submission(self):
        t, p, k = self.spike(); a = run(t, p, cell(208, chase=.08, retry='REPRICE1')); b = buys(a)
        self.assertIn('REPRICE_SUBMIT20', kinds(a)); self.assertEqual(b[1]['i'], k + 1)
        self.assertEqual(len([e for e in a['trace'] if e['event'] == 'BUY_INTENT']), len(b) + 1); self.assertLessEqual(len(b), 6)
    def test_tighter_chase_lowers_the_add_limit(self):
        t, p = fixture(rising()); a = run(t, p, cell(208, chase=.04, retry='NONE')); self.assertTrue(len(buys(a)) >= 1)
        intents = [e for e in a['trace'] if e['event'] == 'BUY_INTENT' and e['add']]
        for e in intents: self.assertLessEqual(e['reservation'], R.paise(2500))


class CostTests(unittest.TestCase):
    def group(self, t):
        sp = L4.spec_of(t); p0 = dict(net=-L4.fee(sp, 8., 3 * sp.lot, True), open=3, j=0, entry=8.)
        return dict(positions=[p0], anchor=dict(p0), settings=dict(add=True), R=1600.)
    def test_requirement_is_monotone_in_cushion_and_basis(self):
        t, p = fixture(); g = self.group(t); i = 40
        allowed = [E.cost_lots(t, i, g, 0, 5, dict(cost20=dict(cushion_R=c, basis=b))) for b in ('ORDINARY', 'ADVERSE') for c in (0., .1, .25, .5)]
        self.assertEqual(allowed[:4], sorted(allowed[:4], reverse=True)); self.assertEqual(allowed[4:], sorted(allowed[4:], reverse=True))
        for o, a in zip(allowed[:4], allowed[4:]): self.assertGreaterEqual(o, a)
        self.assertEqual(E.cost_lots(t, i, g, 0, 5, dict(cost20=dict(cushion_R=10., basis='ORDINARY'))), 0)
    def test_floor_reference_uses_armed_net_floors_only(self):
        t, p = fixture(); g = self.group(t); self.assertEqual(E.floor_ref(g), 0.)
        g['anchor']['lease15'] = True; g['anchor']['floor15'] = 400.; self.assertEqual(E.floor_ref(g), 400.)
        g['agg20'] = dict(armed=True, floor=900.); self.assertEqual(E.floor_ref(g), 900.)
    def test_missing_quote_blocks_the_add(self):
        t, p = fixture(); g = self.group(t); t.q[40, 0, 3] = np.nan
        self.assertEqual(E.cost_lots(t, 40, g, 0, 5, dict(cost20=dict(cushion_R=0., basis='ORDINARY'))), 0)


class TrancheAndFloorTests(unittest.TestCase):
    def dip(self):
        pr = np.full(90, 10.); pr[34:43] = np.linspace(12, 18, 9); pr[43:] = 15.5; t, p = fixture(pr); p['r'] = replace(p['r'], hold=1000); return t, p
    def test_failed_add_is_sold_alone_and_core_survives(self):
        t, p = self.dip(); a = run(t, p, cell(204, loss_fraction=.10, reads=1)); g = a['groups'][0]
        self.assertIn('TRANCHE_STOP20', kinds(a)); self.assertIn('TRANCHE_SOLD20', kinds(a))
        stop = next(m for m in g['mechanisms'] if m['kind'] == 'TRANCHE_STOP20'); sells = [e for e in a['bank']['events'] if e['side'] == 'SELL']
        first = [e for e in sells if e['i'] == min(x['i'] for x in sells)]; self.assertEqual({e['pid'] for e in first}, {stop['pid']})
        self.assertGreater(max(e['i'] for e in sells), first[0]['i']); self.assertTrue(g['failed_add'])
        self.assertEqual(len(buys(a)), 2)   # no re-add after a tranche stop
    def test_two_reads_waits_one_more_minute(self):
        t, p = self.dip(); one = run(t, p, cell(204, loss_fraction=.10, reads=1)); t, p = self.dip(); two = run(t, p, cell(204, loss_fraction=.10, reads=2))
        i1 = next(m['i'] for g in one['groups'] for m in g['mechanisms'] if m['kind'] == 'TRANCHE_STOP20')
        i2 = next(m['i'] for g in two['groups'] for m in g['mechanisms'] if m['kind'] == 'TRANCHE_STOP20'); self.assertEqual(i2, i1 + 1)
    def test_tranche_sale_does_not_restore_commitment(self):
        t, p = self.dip(); a = run(t, p, cell(204, loss_fraction=.10, reads=1)); b = a['bank']
        self.assertEqual(b['premium'], sum(e['premium'] for e in buys(a))); self.assertLessEqual(b['max_committed'], b['budget'])
    def test_aggregate_floor_ratchets_and_exits_before_base(self):
        pr = np.full(90, 10.); pr[34:60] = np.linspace(12, 20, 26); pr[60:] = np.linspace(20, 14, 30); t, p = fixture(pr); p['r'] = replace(p['r'], hold=1000)
        base = run(t, p, REG['REF20:BASE']); t, p = fixture(pr); p['r'] = replace(p['r'], hold=1000); a = run(t, p, cell(209, arm_R=1., keep=.5))
        self.assertIn('AGG_ARM20', kinds(a)); self.assertIn('EXIT_AGG_FLOOR20', kinds(a))
        z = a['groups'][0]['agg20']; self.assertGreaterEqual(z['floor'], .5 * z['peak'] - 1e-9)
        last = lambda x: max(e['i'] for e in x['bank']['events'] if e['side'] == 'SELL'); self.assertLessEqual(last(a), last(base))


class InvariantTests(unittest.TestCase):
    def cells(self):
        out = []
        for f in range(201, 211):
            cs = [c for c in F.registry() if c.kind == 'CELL' and c.family == f]; out += [cs[0], cs[len(cs) // 2], cs[-1]]
        return out
    def test_cash_identity_and_independent_reconstruction(self):
        for c in self.cells():
            for prices in (rising(), np.linspace(10, 2, 90)):
                with self.subTest(cell=c.id):
                    t, p = fixture(prices); s = F.settings(c); a = run(t, p, c, budget=R.rupees(K.allowance(s, 3000000, 0)[0]))
                    VF.day(t, V.P18.trim(a), s); self.assertGreaterEqual(a['net'], -10000); self.assertLessEqual(a['bank']['max_committed'], a['bank']['budget'])
    def test_restart_mid_campaign_is_exact(self):
        for c in self.cells() + [cell(208, chase=.04, retry='HOLD1'), cell(209, arm_R=1., keep=.25)]:
            with self.subTest(cell=c.id):
                t, p = fixture(rising()); full = run(t, p, c)
                for k in (34, 46, 60):
                    t, p = fixture(rising()); part = run(t, p, c, stop_at=k); st = E.decode(E.encode(part['state'])); res = run(t, p, c, state=st)
                    self.assertEqual(full['bank'], res['bank']); self.assertEqual(full['trace'], res['trace']); self.assertEqual(full.get('diag20'), res.get('diag20'))
    def test_decisions_do_not_read_the_future(self):
        for c in self.cells():
            for k in (40, 50, 62):
                with self.subTest(cell=c.id, k=k):
                    t, p = fixture(rising()); full = run(t, p, c)
                    t2, p2 = fixture(rising()); t2.q[k + 1:, :, :4] *= 1.37; t2.close[k + 1:] -= 3; t2.f[k + 1:, :4] -= 3; alt = run(t2, p2, c)
                    pre = lambda a: [e for e in a['trace'] if e['i'] <= k]
                    self.assertEqual(pre(full), pre(alt))
                    self.assertEqual([m for g in full['groups'] for m in g['mechanisms'] if m['i'] <= k], [m for g in alt['groups'] for m in g['mechanisms'] if m['i'] <= k])
    def test_cash_translation_leaves_decisions_unchanged(self):
        for c in self.cells():
            with self.subTest(cell=c.id):
                t, p = fixture(rising()); a = run(t, p, c, cash=30000); t, p = fixture(rising()); b = run(t, p, c, cash=12000)
                self.assertEqual(a['trace'], b['trace']); self.assertEqual(a['net'], b['net'])


if __name__ == '__main__':
    import sys
    res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    if '--receipt' in sys.argv:
        V.atomic(V.HERE / 'test20.json', dict(status='PASS' if res.wasSuccessful() else 'FAIL', tests=res.testsRun, failures=len(res.failures), errors=len(res.errors)))
    sys.exit(0 if res.wasSuccessful() else 1)
