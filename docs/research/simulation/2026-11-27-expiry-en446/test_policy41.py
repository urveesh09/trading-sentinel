"""Check campaign-policy gate and realized turnover objective."""
from types import SimpleNamespace
import unittest

from action41 import C, bind
from policy41 import Rule, active_exit, admissions, score_objective
from test_entry40 import fixture
import wallet41 as W


class CampaignFixture(unittest.TestCase):
    def test_policy_dispatch_and_extra_friction(self):
        t = fixture()
        a = bind(t, C.Event(24, 1, 24), source="FIXTURE")[1]
        feat = [0.2] * 19
        feat[8] = 3.
        row = SimpleNamespace(features=tuple(feat), event=True, action=a)
        data = {(t.und, t.day): [row]}
        rule = Rule("PROGRESS", (1., 0., 0.), "PRE_FLAT_LOSS")
        by = admissions(data, t.und, [t.day], rule)
        self.assertEqual(by[t.day], [a])
        t.q[25:27, 0, 0] = 78.
        t.q[30:, 0, 3] = 72.
        wallet = W.book_day(t, [a], "ordinary", 3_000_000, 800_000,
                            evaluator=active_exit({t.day: rule}))
        self.assertEqual(wallet["orders"][-1]["reason"], "MODEL_EXIT")
        base, n = score_objective({"days": [wallet]}, by, False)
        penalized, k = score_objective({"days": [wallet]}, by, True)
        self.assertEqual(n, 2)
        self.assertEqual(n, k)
        self.assertGreaterEqual(base - penalized, a.cost)


def run():
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(CampaignFixture))
    assert result.wasSuccessful()
    return result.testsRun
