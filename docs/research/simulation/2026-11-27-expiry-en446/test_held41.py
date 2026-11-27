"""Check timed reviews, sunk entry cost and held funded dispatch."""
from dataclasses import replace
import unittest

import numpy as np

from action41 import C, bind, outcomes
from held41 import evaluate_policy, observations, reviews, sell_after, weighting
from test_entry40 import fixture
import wallet41 as W


class HeldFixture(unittest.TestCase):
    def test_pair_is_incremental_and_exit_respects_mandatory_stop(self):
        t = fixture()
        a = bind(t, C.Event(24, 1, 24), source="TEST")[1]
        t.q[25:27, 0, 0] = 78
        t.q[33, 0, 0] = 83
        t.x[35, 2] = a.stop-1
        out = outcomes(t, a, "ordinary")
        pair = observations(t, a, 2, "ordinary")
        self.assertTrue(pair)
        self.assertLess(max(z.review for z in pair), out.decision)
        k = pair[0].review
        immediate = sell_after(t, a, out, k, "ordinary")
        later = sell_after(t, a, out, k+2, "ordinary")
        self.assertEqual(pair[0].difference, later.net-immediate.net)
        self.assertAlmostEqual(weighting(pair).sum(), 1.)
        policy = evaluate_policy({(t.day, "ordinary"): lambda rows: -np.ones(len(rows))}, 2)
        early = W.book_day(t, [a], "ordinary", 3_000_000, 800_000, evaluator=policy)
        self.assertEqual(early["orders"][-1]["reason"], "MODEL_EXIT")
        self.assertEqual(early["net"], immediate.net)


def run():
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(HeldFixture))
    assert result.wasSuccessful()
    return result.testsRun
