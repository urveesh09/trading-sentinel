"""Synthetic acceptance for the round-21 mechanisms: cash, causality, lots, restart and alias invariants.

These prove mechanics, not alpha. Parity against archived round-20 ledgers and the auditor's split-delay
records is parity21.json.
"""
import math, unittest
from dataclasses import replace
from unittest.mock import patch
import numpy as np
import round21 as V
from round21 import A, L4
import families21 as F, risk21 as K, engine21 as E
import verify20 as VF
import data18 as D
from test18 import fixture, initialize
R = V.P18.R
REG = {c.id: c for c in F.registry()}


def run(t, plan, c, **kw):
    with patch.object(D, 'plans', return_value={32: plan}), patch.object(A.P, 'open_parent', side_effect=initialize):
        return E.run_day(t, c, **kw)


def rising(): p = np.full(90, 10.); p[34:] = np.linspace(12, 34, 56); return p
def slow(): p = np.full(90, 10.); p[33:] = np.linspace(10.2, 30, 57); return p


def early(prices=None, **rule):
    t, p = fixture(rising() if prices is None else prices); p['meta'] = dict(sleeve15='EARLY'); p['r'] = replace(p['r'], **rule) if rule else p['r']
    return t, p


def kinds(a): return [m['kind'] for g in a['groups'] for m in g['mechanisms']]
def buys(a): return [e for e in a['bank']['events'] if e['side'] == 'BUY']
def sells(a): return [e for e in a['bank']['events'] if e['side'] == 'SELL']
def cell(f, **x): return next(c for c in F.registry() if c.kind == 'CELL' and c.family == f and all(c.x.get(k) == v for k, v in x.items()))
def ctl(f, name, **x): return next(c for c in F.registry() if c.kind == 'CONTROL' and c.family == f and c.control == name and all(c.x.get(k) == v for k, v in x.items()))
def budget(c): return R.rupees(K.allowance(F.settings(c), 3000000, 0, K.new_state())[0])
P21 = REG['REF21:P21']


class RegistryTests(unittest.TestCase):
    def test_finite_grid(self):
        n = {}
        for c in F.registry():
            if c.kind == 'CELL': n[c.family] = n.get(c.family, 0) + 1
        self.assertEqual(n, {212: 6, 213: 6, 214: 8, 215: 8, 216: 4, 217: 9, 218: 6, 220: 8, 221: 4, 223: 3, 224: 3})
        self.assertEqual(sum(v for k, v in n.items() if k <= 220), 55)   # the 69 proposed minus EN211 (8) and EN219 (6)
    def test_every_comparator_exists(self):
        ids = {c.id for c in F.registry()}
        for c in F.registry():
            if c.kind == 'CELL': self.assertIn(c.comparator, ids)
    def test_declared_aliases(self):
        sig = lambda k: F.signature(REG[k])
        for k in ('EN212:0003', 'EN217:0002', 'EN220:0001', 'EN213:0001:ABANDON', 'EN214:0001:NO_STOP', 'EN216:0001:WITH_CORE', 'EN218:0001:LEGACY',
                  'EN221:0001:NO_FLOOR', 'EN223:0001:BASE_LIMIT', 'EN224:0001:BASE_TARGET', 'EN217:0001:P21'):
            self.assertEqual(sig(k), sig('REF21:P21'), k)
        self.assertEqual(sig('EN217:0001'), sig('EN212:0001')); self.assertEqual(sig('EN217:0003'), sig('EN212:0005'))
        self.assertEqual(sig('EN215:0001:UNCHANGED'), sig('REF21:NO_ADD')); self.assertEqual(sig('EN216:0001:NO_ADD'), sig('REF21:NO_ADD'))
        self.assertEqual(sig('EN213:0001:KEEP_LIMIT'), sig('EN213:0003:KEEP_LIMIT'))
        self.assertEqual(sig('EN214:0001:PREMIUM_ONLY'), sig('EN214:0003:PREMIUM_ONLY'))
        self.assertEqual(sig('EN215:0001:BANK_ALL'), sig('EN215:0004:BANK_ALL'))
        self.assertNotEqual(sig('EN212:0004'), sig('EN212:0003'))
    def test_central_and_parent_contract(self):
        self.assertEqual(F.settings(cell(220, first_arm_R=.25, add_contract='SAME', controller='PROTECTED'))['risk21'], F.PROTECTED_CENTRAL)
        for c in F.registry():
            s = F.settings(c)
            if c.id == 'REF21:NATIVE': continue
            self.assertEqual((s['parent'], s['day_ceiling'], s['sweep'], s['guard_fraction']), ('LEASE', 10000, .5, .25), c.id)
            self.assertLessEqual(s['initial_cap'], 7500)
            if c.family in (212, 213, 214, 216, 217, 218, 220, 221, 223, 224) and c.control not in ('NO_ADD', 'LEAD18'):
                self.assertTrue(s['add'] and s['time_add'] and s['add_cap'] == 2500, c.id)
    def test_native_reference_is_round18_native(self):
        s = F.settings(REG['REF21:NATIVE']); self.assertEqual((s['parent'], s['day_ceiling'], s['lot_cap']), ('NATIVE', 2500, 'ONE'))


class AllowanceTests(unittest.TestCase):
    def s(self, F0=24000, ratchet=.25): return dict(F.settings(P21), risk21=dict(kind='PROTECTED', F0=F0, ratchet=ratchet))
    def test_non_protected_delegates_exactly(self):
        for c in (P21, REG['EN218:0001:HEADROOM_MATCHED']):
            s = F.settings(c)
            for cash in (3000000, 2400000, 900000):
                for dd in (0, 1500, 3000, 4000, 9000): self.assertEqual(K.allowance(s, cash, dd, K.new_state()), V.P20.K.allowance(s, cash, dd))
    def test_protected_floor_ratchets_and_never_falls(self):
        s = self.s(); st = K.new_state(); out = [K.allowance(s, R.paise(c), 0, st)[0] for c in (30000, 36000, 33000, 25000, 40000)]
        self.assertEqual(out, [600000, 1000000, 750000, 0, 1000000]); self.assertEqual(st['floor'], R.paise(24000 + .25 * 10000))
    def test_protected_zero_ratchet_is_a_fixed_floor_with_one_third_cap(self):
        s = self.s(F0=26000, ratchet=0.); st = K.new_state()
        self.assertEqual([K.allowance(s, R.paise(c), 0, st)[0] for c in (30000, 27000, 40000, 26000)], [400000, 100000, 1000000, 0])
    def test_matched_headroom_starts_at_the_same_allowance(self):
        for F0 in (24000, 26000):
            a = K.allowance(F.settings(cell(218, F0=F0, ratchet=0.)), 3000000, 0, K.new_state())[0]
            b = K.allowance(F.settings(ctl(218, 'HEADROOM_MATCHED', F0=F0, ratchet=0.)), 3000000, 0, K.new_state())[0]
            self.assertEqual(a, b)


class DelayTests(unittest.TestCase):
    def test_initial_only_and_add_only_delays_are_separate(self):
        t, p = fixture(slow()); base = run(t, p, P21); b0 = buys(base); self.assertGreater(len(b0), 1)
        t, p = fixture(slow()); ini = run(t, p, P21, entry_delay=1, add_delay=0)
        t, p = fixture(slow()); add = run(t, p, P21, entry_delay=0, add_delay=1)
        t, p = fixture(slow()); joint = run(t, p, P21, entry_delay=1)
        self.assertTrue(len(buys(ini)) > 1 and len(buys(add)) > 1 and len(buys(joint)) > 1)
        self.assertEqual(buys(ini)[0]['i'], buys(ini)[0]['decision_i'] + 2); self.assertTrue(all(e['i'] == e['decision_i'] + 1 for e in buys(ini)[1:]))
        self.assertEqual(buys(add)[0]['i'], b0[0]['i']); self.assertTrue(all(e['i'] == e['decision_i'] + 2 for e in buys(add)[1:]))
        self.assertTrue(all(e['i'] == e['decision_i'] + 2 for e in buys(joint)))


class UnitTests(unittest.TestCase):
    def first_add(self, c, prices=None):
        t, p = fixture(rising() if prices is None else prices); a = run(t, p, c); b = buys(a); return t, a, (b[1] if len(b) > 1 else None)
    def test_premium_unit_waits_for_the_return(self):
        for lvl in (.15, .45):
            t, a, e = self.first_add(cell(217, unit='PREMIUM', level=lvl)); g = a['groups'][0]; k = e['decision_i']
            self.assertGreaterEqual(D.bid(t, k, 0) / g['entry'] - 1, lvl); self.assertLess(D.bid(t, k - 1, 0) / g['entry'] - 1, lvl)
    def test_futures_unit_uses_noise_frozen_at_admission(self):
        t, a, e = self.first_add(cell(217, unit='FUTURES', level=1.5)); g = a['groups'][0]; z = g['fut21']
        self.assertAlmostEqual(z['noise'], .2, places=9); k = e['decision_i']
        self.assertGreaterEqual(t.f[k, 3] - z['f0'], 1.5 * z['noise']); self.assertLess(t.f[k - 1, 3] - z['f0'], 1.5 * z['noise'])
    def test_missing_futures_history_means_no_permission(self):
        t, p = fixture(rising()); t.f[20:25, 3] = np.nan; a = run(t, p, cell(217, unit='FUTURES', level=.5))
        self.assertIsNone(a['groups'][0]['fut21']); self.assertEqual(len(buys(a)), 1)
    def test_units_still_need_positive_core_net(self):
        flat = np.full(90, 10.); flat[34:] = 10.4      # premium +4% but below fee-inclusive break-even
        t, p = fixture(flat); a = run(t, p, cell(217, unit='FUTURES', level=.5)); self.assertEqual(len(buys(a)), 1)


class RescueTests(unittest.TestCase):
    def spiked(self, at=33, prices=None):
        t, p = fixture(slow() if prices is None else prices); t.q[at, :, 0] *= 3; return t, p
    def test_abandon_is_final_and_rescue_fills_once(self):
        t, p = self.spiked(); a = run(t, p, ctl(213, 'ABANDON', window=1, chase=.08)); self.assertEqual(buys(a), [])
        t, p = self.spiked(); a = run(t, p, cell(213, window=1, chase=.08)); b = buys(a)
        self.assertEqual(len([e for e in b if e['pid'].endswith(':0')]), 1)
        self.assertEqual(b[0]['decision_i'], 33); self.assertEqual(b[0]['i'], 34); self.assertIn('RESCUE_FILLED21', kinds(a))
        self.assertEqual(a['groups'][0]['positions'][0]['entry'], b[0]['price'])
    def test_second_rejection_ends_the_rescue(self):
        t, p = fixture(slow()); t.q[33:35, :, 0] *= 3; a = run(t, p, cell(213, window=2, chase=.08))
        self.assertEqual(buys(a), []); self.assertEqual(sum(z['kind'] == 'RESCUE_SUBMIT' for z in a['diag21']), 1)
    def test_fresh_limit_versus_original_limit_on_a_runaway(self):
        pr = np.full(90, 10.); pr[33:] = 15.; t, p = fixture(pr); t.q[33, :, 0] *= 3
        a = run(t, p, cell(213, window=1, chase=.08)); self.assertEqual(len(buys(a)), 1); self.assertGreater(buys(a)[0]['price'], 11.)
        t, p = fixture(pr); t.q[33, :, 0] *= 3; k = run(t, p, ctl(213, 'KEEP_LIMIT', window=1, chase=.08)); self.assertEqual(buys(k), [])
    def test_reversal_invalidates(self):
        t, p = self.spiked(); t.close[33:] = t.close[32] - 1; a = run(t, p, cell(213, window=2, chase=.12))
        self.assertEqual(buys(a), []); self.assertIn('INVALIDATED', [z.get('reason') for z in a['diag21']])
    def test_pause_waits_only_inside_the_window(self):
        t, p = self.spiked(); t.close[33] = t.close[32]; t.f[33, 3] = t.f[32, 3]; one = run(t, p, cell(213, window=1, chase=.08)); self.assertEqual(buys(one), [])
        t, p = self.spiked(); t.close[33] = t.close[32]; t.f[33, 3] = t.f[32, 3]; two = run(t, p, cell(213, window=2, chase=.08))
        self.assertEqual(buys(two)[0]['decision_i'], 34); self.assertEqual(buys(two)[0]['i'], 35)
    def test_rescue_pays_the_initial_delay_and_consumes_submissions(self):
        t, p = self.spiked(34); a = run(t, p, cell(213, window=1, chase=.08), entry_delay=1, add_delay=0); b = buys(a)
        self.assertEqual((b[0]['decision_i'], b[0]['i']), (34, 36))
        self.assertEqual(len([e for e in a['trace'] if e['event'] == 'BUY_INTENT']), len(b) + 1); self.assertLessEqual(len(b) + 1, 6)
    def test_rescue_respects_the_entry_window(self):
        t, p = self.spiked(); p['r'] = replace(p['r'], end=783); a = run(t, p, cell(213, window=2, chase=.12)); self.assertEqual(buys(a), [])


class ThesisTests(unittest.TestCase):
    def dip(self, index_falls):
        pr = np.full(90, 10.); pr[34:43] = np.linspace(12, 18, 9); pr[43:] = 15.5; t, p = fixture(pr); p['r'] = replace(p['r'], hold=1000)
        t.f[43:, :4] = t.f[42, 3] - 1.
        if index_falls: t.close[43:] = t.close[42] - 1.
        return t, p
    def test_futures_invalidation_sells_only_the_tranche(self):
        t, p = self.dip(False); a = run(t, p, cell(214, loss_fraction=.10, invalidation='FUTURES', reads=1))
        self.assertIn('THESIS_STOP21', kinds(a)); self.assertIn('THESIS_SOLD21', kinds(a)); stop = next(m for g in a['groups'] for m in g['mechanisms'] if m['kind'] == 'THESIS_STOP21')
        first = [e for e in sells(a) if e['i'] == min(x['i'] for x in sells(a))]; self.assertEqual({e['pid'] for e in first}, {stop['pid']})
    def test_joint_needs_the_index_too(self):
        t, p = self.dip(False); a = run(t, p, cell(214, loss_fraction=.10, invalidation='JOINT', reads=1)); self.assertNotIn('THESIS_STOP21', kinds(a))
        t, p = self.dip(True); a = run(t, p, cell(214, loss_fraction=.10, invalidation='JOINT', reads=1)); self.assertIn('THESIS_STOP21', kinds(a))
    def test_premium_loss_alone_never_triggers(self):
        pr = np.full(90, 10.); pr[34:43] = np.linspace(12, 18, 9); pr[43:] = 15.5; t, p = fixture(pr); p['r'] = replace(p['r'], hold=1000)
        a = run(t, p, cell(214, loss_fraction=.10, invalidation='FUTURES', reads=1)); self.assertNotIn('THESIS_STOP21', kinds(a))
        t, p = fixture(pr); p['r'] = replace(p['r'], hold=1000); b = run(t, p, ctl(214, 'PREMIUM_ONLY', loss_fraction=.10, invalidation='FUTURES', reads=1))
        self.assertIn('TRANCHE_STOP20', kinds(b))
    def test_whole_scope_exits_the_campaign(self):
        t, p = self.dip(False); a = run(t, p, ctl(214, 'WHOLE', loss_fraction=.10, invalidation='FUTURES', reads=1))
        self.assertIn('EXIT_THESIS_ALL21', kinds(a)); self.assertEqual(len({e['i'] for e in sells(a)}), 1)
    def test_two_reads_waits_a_minute_and_missing_history_never_stops(self):
        t, p = self.dip(False); one = run(t, p, cell(214, loss_fraction=.10, invalidation='FUTURES', reads=1))
        t, p = self.dip(False); two = run(t, p, cell(214, loss_fraction=.10, invalidation='FUTURES', reads=2))
        i1 = next(m['i'] for g in one['groups'] for m in g['mechanisms'] if m['kind'] == 'THESIS_STOP21'); i2 = next(m['i'] for g in two['groups'] for m in g['mechanisms'] if m['kind'] == 'THESIS_STOP21')
        self.assertEqual(i2, i1 + 1)
        t, p = self.dip(False); t.close[25:30] = np.nan; a = run(t, p, cell(214, loss_fraction=.10, invalidation='FUTURES', reads=1)); self.assertNotIn('THESIS_STOP21', kinds(a))


class BankTests(unittest.TestCase):
    def test_split_banks_a_third_and_keeps_a_runner(self):
        t, p = early(); a = run(t, p, cell(215, arm_R=.25, fraction=1 / 3, reads=1)); s = sells(a); n = buys(a)[0]['lots']
        self.assertGreaterEqual(n, 2); self.assertIn('BANK_PARTIAL_FILLED21', kinds(a)); self.assertEqual(s[0]['lots'], math.ceil(n / 3) if n > 1 else n)
        self.assertGreater(len({e['i'] for e in s}), 1); self.assertTrue(a['groups'][0]['positions'][0]['lease15'])
    def test_bank_all_and_keep_all_controls(self):
        t, p = early(); b = run(t, p, ctl(215, 'BANK_ALL', arm_R=.25, fraction=1 / 3, reads=1)); self.assertEqual(len({e['i'] for e in sells(b)}), 1); self.assertIn('EXIT_BANK_ALL21', kinds(b))
        t, p = early(); k = run(t, p, ctl(215, 'KEEP_ALL', arm_R=.25, fraction=1 / 3, reads=1)); self.assertIn('KEEP_RUNNER21', kinds(k))
        arm = next(m['i'] for g in k['groups'] for m in g['mechanisms'] if m['kind'] == 'BANK_ARM21'); self.assertTrue(all(e['i'] > arm + 1 for e in sells(k)))
    def test_unconfirmed_banks_everything_and_late_sleeve_is_untouched(self):
        pr = rising(); t, p = early(pr); t.f[:, :4] = 1000.; a = run(t, p, cell(215, arm_R=.25, fraction=1 / 2, reads=1))
        self.assertIn('BANK_UNCONFIRMED21', kinds(a)); self.assertIn('EXIT_BANK_ALL21', kinds(a))
        t, p = fixture(rising()); b = run(t, p, cell(215, arm_R=.25, fraction=1 / 2, reads=1)); t, p = fixture(rising()); c = run(t, p, REG['REF21:NO_ADD'])
        self.assertEqual(b['bank']['events'], c['bank']['events'])
    def test_one_lot_banks_all(self):
        t, p = early(); t.q[:, :, :4] *= 2.5; p['limit'] *= 2.5; a = run(t, p, cell(215, arm_R=.25, fraction=1 / 2, reads=1))
        self.assertEqual(buys(a)[0]['lots'], 1); self.assertIn('PARTIAL_UNAVAILABLE21', kinds(a))
    def test_two_reads_decides_one_minute_later(self):
        t, p = early(); one = run(t, p, cell(215, arm_R=.25, fraction=1 / 2, reads=1)); t, p = early(); two = run(t, p, cell(215, arm_R=.25, fraction=1 / 2, reads=2))
        self.assertEqual(sells(two)[0]['decision_i'], sells(one)[0]['decision_i'] + 1)


class TailTests(unittest.TestCase):
    def test_tranches_outlive_the_core_until_the_deadline(self):
        t, p = early(hold=10); base = run(t, p, P21); t, p = early(hold=10); a = run(t, p, cell(216, extra=3, proof='NET'))
        self.assertIn('EXIT_TIME', kinds(base)); self.assertIn('TAIL_KEEP21', kinds(a)); self.assertGreater(len(buys(a)), 1)
        core = next(m['i'] for g in a['groups'] for m in g['mechanisms'] if m['kind'] == 'EXIT_TIME')
        anchor = [e for e in sells(a) if e['pid'].endswith(':0')]; tail = [e for e in sells(a) if not e['pid'].endswith(':0')]
        self.assertEqual(anchor[0]['i'], core + 1); self.assertTrue(all(e['i'] > core + 1 for e in tail))
        self.assertTrue(all(e['decision_i'] <= core + 3 for e in tail)); self.assertEqual(sum(e['lots'] for e in sells(a)), sum(e['lots'] for e in buys(a)))
    def test_failed_proof_keeps_nothing(self):
        pr = np.full(90, 10.); pr[34:44] = np.linspace(12, 20, 10); pr[44:] = 20.; t, p = early(pr, hold=14)
        a = run(t, p, cell(216, extra=6, proof='NET')); self.assertNotIn('TAIL_KEEP21', kinds(a))
        t, p = early(pr, hold=14); u = run(t, p, ctl(216, 'UNCONDITIONAL', extra=6, proof='NET')); self.assertIn('TAIL_KEEP21', kinds(u))
    def test_no_new_purchase_after_core_banks(self):
        t, p = early(hold=10); a = run(t, p, cell(216, extra=6, proof='JOINT'))
        core = next(m['i'] for g in a['groups'] for m in g['mechanisms'] if m['kind'] == 'EXIT_TIME'); self.assertTrue(all(e['decision_i'] < core for e in buys(a)))


class FloorTargetChaseTests(unittest.TestCase):
    def test_earned_floor_exits_after_giving_back(self):
        pr = np.full(90, 10.); pr[34:40] = np.linspace(11, 13.5, 6); pr[40:] = np.linspace(13.5, 7, 50); t, p = fixture(pr); p['r'] = replace(p['r'], hold=1000)
        base = run(t, p, P21); t, p = fixture(pr); p['r'] = replace(p['r'], hold=1000); a = run(t, p, cell(221, arm_R=.15, floor_R=0.))
        self.assertIn('FLOOR_ARM21', kinds(a)); self.assertIn('EXIT_EARNED_FLOOR21', kinds(a)); self.assertLess(max(e['i'] for e in sells(a)), max(e['i'] for e in sells(base)))
    def test_target_multiple_changes_only_the_early_sleeve(self):
        t, p = early(target=1., hold=1000); base = run(t, p, P21); t, p = early(target=1., hold=1000); a = run(t, p, cell(224, target=1.5))
        self.assertIn('EXIT_TARGET', kinds(base)); self.assertIn('TARGET21', kinds(a)); self.assertGreater(min(e['i'] for e in sells(a)), min(e['i'] for e in sells(base)))
        t, p = fixture(rising()); p['r'] = replace(p['r'], target=1., hold=1000); x = run(t, p, P21); t, p = fixture(rising()); p['r'] = replace(p['r'], target=1., hold=1000); y = run(t, p, cell(224, target=1.5))
        self.assertEqual(x['bank']['events'], y['bank']['events'])
    def test_wider_initial_limit_fills_a_gap_and_never_adds_lots(self):
        t, p = fixture(rising()); t.q[33, :, 0] *= 1.12; base = run(t, p, P21); self.assertEqual(buys(base), [])
        t, p = fixture(rising()); t.q[33, :, 0] *= 1.12; a = run(t, p, cell(223, chase=.16)); self.assertEqual(buys(a)[0]['i'], 33)
        t, p = fixture(rising()); n0 = buys(run(t, p, P21))[0]['lots']; t, p = fixture(rising()); n1 = buys(run(t, p, cell(223, chase=.25)))[0]['lots']
        self.assertLessEqual(n1, n0)


class InvariantTests(unittest.TestCase):
    def cells(self):
        out = []
        for f in sorted({c.family for c in F.registry() if c.kind == 'CELL'}):
            cs = [c for c in F.registry() if c.kind == 'CELL' and c.family == f]; out += [cs[0], cs[len(cs) // 2], cs[-1]]
        return out
    def paths(self):
        dip = np.full(90, 10.); dip[34:43] = np.linspace(12, 18, 9); dip[43:] = 15.5
        return dict(rising=rising(), falling=np.linspace(10, 2, 90), dip=dip)
    def make(self, name, c):
        t, p = (early if c.family in (215, 216, 224) else fixture)(self.paths()[name])
        if c.family == 213: t.q[33, :, 0] *= 3
        if c.family == 214: t.f[43:, :4] = t.f[42, 3] - 1.
        return t, p
    def test_cash_identity_and_independent_reconstruction(self):
        for c in self.cells():
            for name in self.paths():
                with self.subTest(cell=c.id, path=name):
                    t, p = self.make(name, c); s = F.settings(c); a = run(t, p, c, budget=budget(c))
                    VF.day(t, V.P18.trim(a), s); self.assertGreaterEqual(a['net'], -10000); self.assertLessEqual(a['bank']['max_committed'], a['bank']['budget'])
    def test_restart_mid_campaign_is_exact(self):
        for c in self.cells():
            for name in ('rising', 'dip'):
                with self.subTest(cell=c.id, path=name):
                    t, p = self.make(name, c); full = run(t, p, c)
                    for k in (33, 34, 46, 60):
                        t, p = self.make(name, c); part = run(t, p, c, stop_at=k); st = E.decode(E.encode(part['state'])); t, p = self.make(name, c); res = run(t, p, c, state=st)
                        self.assertEqual(full['bank'], res['bank']); self.assertEqual(full['trace'], res['trace']); self.assertEqual(full.get('diag21'), res.get('diag21'))
    def test_decisions_do_not_read_the_future(self):
        for c in self.cells():
            for k in (33, 40, 50, 62):
                with self.subTest(cell=c.id, k=k):
                    t, p = self.make('rising', c); full = run(t, p, c)
                    t2, p2 = self.make('rising', c); t2.q[k + 1:, :, :4] *= 1.37; t2.close[k + 1:] -= 3; t2.f[k + 1:, :4] -= 3; alt = run(t2, p2, c)
                    pre = lambda a: [e for e in a['trace'] if e['i'] <= k]
                    self.assertEqual(pre(full), pre(alt))
                    self.assertEqual([m for g in full['groups'] for m in g['mechanisms'] if m['i'] <= k], [m for g in alt['groups'] for m in g['mechanisms'] if m['i'] <= k])
    def test_cash_translation_leaves_decisions_unchanged(self):
        for c in self.cells():
            with self.subTest(cell=c.id):
                t, p = self.make('rising', c); a = run(t, p, c, cash=30000); t, p = self.make('rising', c); b = run(t, p, c, cash=12000)
                self.assertEqual(a['trace'], b['trace']); self.assertEqual(a['net'], b['net'])


class WalletTests(unittest.TestCase):
    """Score a synthetic five-session book through run21.score_one and rebuild every wallet independently."""
    def book(self):
        out = []; plans = {}
        for k, pr in enumerate((rising(), np.linspace(10, 2, 90), slow(), np.linspace(10, 3, 90), rising())):
            t, p = fixture(pr); t.day = f'2026-01-0{k + 1}'; out.append(t); plans[t.day] = p
        return out, plans
    def test_wallets_rebuild_including_the_protected_floor(self):
        import run21 as Q, verify21 as W
        for c in (P21, cell(218, F0=24000, ratchet=.5), cell(220, first_arm_R=.25, add_contract='SAME', controller='PROTECTED'), REG['EN218:0001:HEADROOM_MATCHED']):
            with self.subTest(cell=c.id):
                book, plans = self.book()
                with patch.object(D, 'plans', side_effect=lambda t, parent: {32: plans[t.day]}), patch.object(A.P, 'open_parent', side_effect=initialize):
                    a = Q.score_one(book, c)
                tapes = {t.und + t.day: t for t in book}; s = F.settings(c)
                for w in a['wallet'].values(): W.wallet(tapes, w, s)
                for arm in ('entry_plus1', 'initial_plus1', 'add_plus1', 'sell_plus1'):
                    for t, d in zip(book, a[arm]): VF.day(t, d, s); W.rules(t, d, s)
                if s.get('risk21'): self.assertTrue(all('floor21' in r for r in a['wallet']['adverse']['days']))


if __name__ == '__main__':
    import sys
    res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    if '--receipt' in sys.argv:
        V.atomic(V.HERE / 'test21.json', dict(status='PASS' if res.wasSuccessful() else 'FAIL', tests=res.testsRun, failures=len(res.failures), errors=len(res.errors)))
    sys.exit(0 if res.wasSuccessful() else 1)
