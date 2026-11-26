"""Pre-score tests exercising the actual adapter and ledger path."""
from copy import copy, deepcopy
from dataclasses import replace
from unittest.mock import patch
import unittest
import numpy as np

import replay37 as L
import run37 as Run
import repair37 as Repair


class Mechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = Run.BY_ID['EN381:0001|H_SAFE37|ONE']
        for t in Run.books()['NIFTY']:
            with L.P.scope(t, L.settings(cls.case), L.B):
                plans, opportunity = L.plans(t, cls.case)
            if plans:
                cls.t = t
                cls.i, cls.plan = next(iter(plans.items()))
                cls.opportunity = [r for r in opportunity if r['i'] == cls.i]
                return
        raise AssertionError('No contract for fixture')

    def fixture(self, mode, case):
        t = copy(self.t)
        t.cache34 = {}
        t.q = np.array(t.q, copy=True)
        i, p = self.i, deepcopy(self.plan)
        j = p['j']
        p['meta']['action37']['management_policy_id'] = case.management
        p['meta']['action37']['quantity_policy_id'] = case.quantity
        p['limit'] = 25.
        t.q[i:, j] = [20., 20., 20., 20., 100000.]
        if mode == 'nonfill':
            t.q[i + 1:i + 3, j, :4] = 40
        elif mode == 'late_second':
            t.q[i + 1, j, :4] = 40
        elif mode == 'unresolved':
            t.q[i + 2:, j] = np.nan
        return t, ({i: p}, [dict(self.opportunity[0], limit=p['limit'])])

    def test_distinct_policy_paths(self):
        for c in (self.case, replace(self.case, management='BASE_LEASE37', horizon=None, quantity='FIT')):
            for mode in ('funded', 'nonfill', 'unresolved'):
                t, p = self.fixture(mode, c)
                d = L.ledger(t, c, L.replay(t, c, 'ordinary', injected=p))
                self.assertEqual(d['activity']['funded'], int(mode != 'nonfill'))
                self.assertEqual(d['unresolved'], int(mode == 'unresolved'))
                self.assertEqual(d['activity']['not_filled'], int(mode == 'nonfill'))
                self.assertEqual(L.R.clean(d), L.R.read(self.roundtrip(d)))
                self.assertLessEqual(d['commitment'], d['budget'])
                self.assertEqual(d['cash'] - d['opening'], round(d['net'] * 100))
                if mode == 'funded' and c.management == 'H_SAFE37':
                    self.assertNotIn('TARGET', [o.get('reason') for o in d['orders']])

    def roundtrip(self, value):
        path = Run.LOCAL / 'fixture.json.gz'
        path.parent.mkdir(exist_ok=True)
        L.R.atomic(path, L.R.clean(value))
        return path

    def test_second_observation_and_delayed_entry(self):
        t, p = self.fixture('late_second', self.case)
        for arm in ('ordinary', 'initial_plus1'):
            z = L.replay(t, self.case, arm, injected=p)
            self.assertEqual(z['bank']['events'][0]['i'], self.i + 2)
        t.q[self.i + 2, self.plan['j'], :4] = 40
        z = L.replay(t, self.case, 'ordinary', injected=p)
        self.assertFalse(z['bank']['events'])

    def test_restart_while_entry_pending(self):
        t, p = self.fixture('late_second', self.case)
        original = L.replay(t, self.case, 'ordinary', injected=p)
        part = L.replay(t, self.case, 'ordinary', injected=p, stop_at=self.i + 2)
        self.assertEqual(len(part['state']['pending']), 1)
        state = L.E.decode(L.E.encode(part['state']))
        resumed = L.replay(t, self.case, 'ordinary', injected=p, state=state)
        self.assertEqual(L.R.clean(L.ledger(t, self.case, original)), L.R.clean(L.ledger(t, self.case, resumed)))

    def test_future_bars_do_not_change_sources(self):
        t = self.t
        cut = int(np.searchsorted(t.minute, 830))
        altered = copy(t)
        altered.close, altered.x, altered.f = (np.array(v, copy=True) for v in (t.close, t.x, t.f))
        altered.close[cut + 1:] = np.nan
        altered.x[cut + 1:] = np.nan
        altered.f[cut + 1:] = np.nan
        for c in Run.BY_ID.values():
            control = 'MAIN' if c.control in ('H8', 'UNCONDITIONAL') else c.control
            a = L.S.events(t, c.family, c.parameters, control)
            b = L.S.events(altered, c.family, c.parameters, control)
            self.assertEqual([e for e in a if e.bar <= cut], [e for e in b if e.bar <= cut])

    def test_registry_bindings_and_action_identity(self):
        reg = L.registry()
        self.assertEqual(set(reg), set(Run.BY_ID))
        for row in reg.values():
            self.assertEqual(set(row['controllers']), {'PRIMARY', 'LEGACY'})
            self.assertEqual(set(row['scenarios']), set(L.SCENARIOS))
        t, p = self.fixture('funded', self.case)
        z = L.ledger(t, self.case, L.replay(t, self.case, injected=p, controller='LEGACY'))
        self.assertEqual(z['orders'][0]['action']['controller_id'], 'LEGACY')
        self.assertEqual(z['orders'][0]['action']['contract_id'], z['orders'][0]['contract'])

    def test_hook_cleanup(self):
        entry = L.H.entry
        with self.assertRaisesRegex(RuntimeError, 'fixture'):
            with L.hooks(self.case, 'ordinary', 'PRIMARY'):
                raise RuntimeError('fixture')
        self.assertIs(L.H.entry, entry)

    def test_supported_before_runner_rounding(self):
        x = dict(checkpoint_gain=.5, retain='MEAN', runner_fraction=.25)
        t = self.t
        i = self.i
        for lots in (1, 2, 3, 4):
            state = dict(runner=None, checkpoint=None)
            g = dict(anchor=dict(j=0, entry=10), id='fixture', positions=[{'open': lots}])
            st = dict(trace=[])
            with patch.object(Repair.H, 'state', return_value=state), patch.object(Repair.H, 'head', return_value=None):
                self.assertEqual(Repair.supported_runner(t, i, st, g, {0: 15}, 0, x), (None, None))
                self.assertIsNone(state['checkpoint'])
            with patch.object(Repair.H, 'state', return_value=state), patch.object(Repair.H, 'head', return_value={'status': 'READY'}), patch.object(Repair.H, 'held_x', return_value=[1]), patch.object(Repair.H, 'predict', return_value=(1., 1., None)):
                expected = {1: (None, None), 2: ('CHECK_SELL36', 2), 3: ('CHECK_SELL36', 3), 4: ('RUNNER_BANK36', 3)}
                self.assertEqual(Repair.supported_runner(t, i, st, g, {0: 15}, 0, x), expected[lots])

    def test_intended_v0_policy_is_explicit(self):
        for name in ('EN376:0001~V0', 'EN377:0001~V0', 'EN378:0001~V0'):
            c = Repair.Old.REG[name]
            with patch.object(Repair, 'ORIGINAL_MAP', return_value={1: {'j': 0}}):
                self.assertEqual(Repair.intended_policy(self.t, c, {}, 2500)[1]['policy36'],
                                 Repair.Labels.POLICIES[Repair.Labels.V0_POLICY])


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Mechanics))
    if result.wasSuccessful():
        L.R.atomic(L.HERE / 'tests.json', dict(status='PASS', tests=result.testsRun,
                   source={n: L.R.sha(L.HERE / n) for n in Run.FILES}))
    raise SystemExit(not result.wasSuccessful())
