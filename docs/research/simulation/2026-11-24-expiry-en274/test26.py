"""Round-26 mechanics, scope, retry, causality and accounting tests."""
import sys, unittest
import numpy as np
import round26 as V
import run26 as R
import families26 as F
import hooks26 as H
sys.path.insert(0, str(V.PREV))
import test25 as T25

BOOKS = R.load(); REG = R.reg(); L4 = V.L4
DAYS = BOOKS['NIFTY'][::6] + BOOKS['SENSEX'][::4]


def cfg(n, ctl='', **x): return REG[F.find(n, x) + (':' + ctl if ctl else '')]


def run_state(t, c, stop_at=None, state=None):
    import engine25 as E25
    with V.R24.native_scope(t):
        return E25.run(t, F.settings(c), F.signature(c), c.id, 'adverse', 30000, 10000, planmap=R.planmap(t, c), stop_at=stop_at, state=state)


class Registry(unittest.TestCase):
    def test_cells(self): self.assertEqual(sum(c.kind == 'CELL' for c in REG.values()), 30)
    def test_comparators(self):
        for c in REG.values():
            if c.kind == 'CELL': self.assertIn(F.comparator(c), REG)
    def test_round25_frozen(self): V.Q25.verify_freeze()


class Scope(unittest.TestCase):
    def test_stream_scope_leaves_parent(self):
        c = cfg(274, stream_exit='EARLY', cap=.01); seen = 0
        for t in DAYS:
            z = run_state(t, c)
            for g in z['groups']:
                m = g['anchor'].get('meta14', {}).get('limit26')
                if g.get('stream22') == 'N':
                    self.assertIsNotNone(m); seen += 1
                    i, j = g['anchor']['decision_i'], g['anchor']['j']
                    self.assertLessEqual(m['limit'], L4.E.down(L4.ask_of(float(t.q[i, j, 3])) * 1.01) + 1e-9)
                    self.assertLessEqual(g['anchor']['entry'], m['limit'] + 1e-9)
                else: self.assertIsNone(m)
        self.assertGreater(seen, 0)
    def test_all_scope_limits_parent(self):
        c = cfg(274, 'ALL_SCOPE', stream_exit='EARLY', cap=.02); seen = 0
        for t in DAYS:
            for g in run_state(t, c)['groups']:
                if g.get('stream22') == 'P': self.assertIsNotNone(g['anchor'].get('meta14', {}).get('limit26')); seen += 1
        self.assertGreater(seen, 0)
    def test_stream_cap_with_bigger_parent(self):
        c = cfg(278, cap0=5000, controller='PROTECTED22'); s = F.settings(c)
        self.assertEqual(s['stream_cap24'], 2500); self.assertEqual(s['initial_cap'], 5000); self.assertIn('risk21', s)
        for t in DAYS:
            z = run_state(t, c)
            for e in z['trace']:
                if e['event'] == 'BUY_INTENT' and e['gid'] in {g['id'] for g in z['groups'] if g.get('stream22') == 'N'}:
                    self.assertLessEqual(e['reservation'], 250000 + 1)


class Retry(unittest.TestCase):
    def test_retries_bounded_and_valid(self):
        c = cfg(276, W=5, cap=.01); x = F.settings(c)['retry26']; n = 0
        for t in BOOKS['NIFTY']:
            z = run_state(t, c)
            self.assertLessEqual(sum(e['event'] == 'BUY_INTENT' for e in z['trace']), 6)
            first = {}
            for e in z['trace']:
                if e['event'] == 'BUY_INTENT' and e['gid'] not in first: first[e['gid']] = e['i']
                if e['event'] == 'RETRY26':
                    n += 1; d = next(g['d'] for g in z['groups'] if g['id'] == e['gid']) if any(g['id'] == e['gid'] for g in z['groups']) else None
                    self.assertLessEqual(float(t.minute[e['i']]) - float(t.minute[first[e['gid']]]), x['W'])
                    if d is not None: self.assertTrue(H.trend_holds(t, e['i'], d, x))
        self.assertGreater(n, 0)
    def test_no_retry_control_never_retries(self):
        c = cfg(276, 'NO_RETRY', W=5, cap=.01)
        for t in DAYS: self.assertFalse(any(e['event'] == 'RETRY26' for e in run_state(t, c)['trace']))


class Accounting(unittest.TestCase):
    def test_cash_identity(self):
        for c in (cfg(274, stream_exit='LEASE', cap=.03), cfg(276, W=3, cap=.02), cfg(277, add_chase=.01, book='S60'), cfg(278, cap0=3750, controller='LEGACY')):
            for t in DAYS:
                b = R.day(t, c)['bank']; cash = b['opening']
                for e in b['events']: cash += (-1 if e['side'] == 'BUY' else 1) * e['premium'] - e['fees']
                self.assertEqual(cash, b['cash'])
    def test_restart_identical(self):
        import engine25 as E25
        c = cfg(276, W=5, cap=.01)
        for t in BOOKS['NIFTY'][::25]:
            full = run_state(t, c); first = run_state(t, c, stop_at=320)
            if first.get('complete'): continue
            self.assertEqual(E25.encode(full), E25.encode(run_state(t, c, state=E25.decode(E25.encode(first['state'])))))
    def test_no_lookahead(self):
        import engine25 as E25
        for c in (cfg(274, stream_exit='EARLY', cap=.02), cfg(275, b=.50, cap=.01), cfg(276, W=5, cap=.01),
                  cfg(277, add_chase=.02, book='S60'), cfg(278, cap0=5000, controller='PROTECTED22')):
            for t in DAYS[::2]:
                for K in (300, 330, 352):
                    a = run_state(t, c, stop_at=K); b = run_state(T25.perturbed(t, K - 1), c, stop_at=K)
                    self.assertEqual(E25.encode(a['state']), E25.encode(b['state']), (c.id, t.day, K))


def receipt():
    import time
    r = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    V.atomic(V.HERE / 'test26.json', dict(status='PASS' if r.wasSuccessful() else 'FAIL', tests=r.testsRun, failures=len(r.failures), errors=len(r.errors), utc=time.time()))
    assert r.wasSuccessful()


if __name__ == '__main__':
    if '--receipt' in sys.argv: receipt()
    else: unittest.main()
