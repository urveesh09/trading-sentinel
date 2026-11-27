"""Dispatcher, value-episode prefix and legal-exit boundary tests."""
from dataclasses import replace
import unittest

import numpy as np

from action41 import C, bind, outcomes, value_episodes
from common41 import A, F
from test_entry40 import fixture
import wallet41 as W


class ActionContracts(unittest.TestCase):
    def bound(self, t, **kwargs):
        return bind(t, C.Event(24, 1, 24), source="FIXTURE", **kwargs)[1]

    def test_oracle_must_obey_first_stop_and_later_quote(self):
        t = fixture()
        action = self.bound(t, exit_mode="LEGAL_EXIT")
        fixed = replace(action, exit_mode="FIXED")
        t.q[25:27, 0, 0] = 78
        t.q[28:, 0, 0] = 180
        t.x[26, 2] = action.stop - 1
        oracle = outcomes(t, action, "ordinary")
        self.assertLessEqual(oracle.decision, 26)
        self.assertLessEqual(oracle.sold, 27)
        self.assertGreaterEqual(oracle.net, outcomes(t, fixed, "ordinary").net)
        book = W.book_day(t, [action], "ordinary", 3_000_000, 800_000, evaluator=outcomes)
        self.assertEqual(book["net"], oracle.net)
        self.assertEqual(book["orders"][-1]["bar"], oracle.sold)

    def test_no_chase_releases_pending_only_at_expiry(self):
        t = fixture()
        immediate = self.bound(t)
        wait = self.bound(t, wait=6)
        self.assertEqual(wait.limit, immediate.limit)
        t.q[25:28, 0, 0] = 150
        t.q[28, 0, 0] = 78
        self.assertIsNone(outcomes(t, immediate, "ordinary").filled)
        self.assertEqual(outcomes(t, wait, "ordinary").filled, 28)
        no = W.book_day(t, [immediate], "ordinary", 3_000_000, 800_000, evaluator=outcomes)
        self.assertEqual(no["actions"]["NONFILL"], 1)
        lost = W.book_day(t, [wait], "writeoff", 3_000_000, 800_000, evaluator=outcomes)
        self.assertEqual(lost["unresolved"], 1)
        self.assertEqual(lost["unresolved_paid"], -lost["net"])

    def test_fixed_custom_dispatch_agrees_with_original(self):
        t = fixture()
        raw = C.bind(t, C.Event(24, 1, 24), policy="EPISODE_DAMAGE", source="FIXTURE")[1]
        a = self.bound(t)
        t.q[25:27, 0, 0] = 78
        for arm in C.ARMS:
            self.assertEqual(outcomes(t, a, arm), C.evaluate(t, raw, arm))

    def test_value_anchor_known_and_post_origin_prefix_invariant(self):
        t = fixture()
        t.minute -= 112
        px = 10000 + np.sin(np.arange(t.n))
        px[28:30] += 20
        t.f = np.column_stack((px, px+.8, px-.8, px))
        qty = np.ones(t.n)
        left = value_episodes(t, 10, qty, 31)
        self.assertTrue(left)
        after = t.f.copy()
        after[31:] += 5000
        t.f = after
        right = value_episodes(t, 10, qty)
        for ep in left:
            other = next(z for z in right if z["origin"] == ep["origin"])
            stop = ep["origin"]
            self.assertAlmostEqual(ep["anchor"], np.average(t.f[:stop+1, 1:4].mean(axis=1), weights=qty[:stop+1]))
            for key in ("anchor", "atr", "boundary", "side"):
                self.assertEqual(ep[key], other[key])
            for transition in ("ACCEPTANCE", "REJECTION"):
                observed = other[transition]
                self.assertEqual(ep[transition], observed if observed is not None and observed < 31 else None)


def run():
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ActionContracts))
    assert result.wasSuccessful()
    return result.testsRun


if __name__ == "__main__":
    run()
