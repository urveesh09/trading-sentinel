"""Independent clock fixtures and chronological residual isolation."""
from dataclasses import replace
from types import SimpleNamespace
import unittest

import numpy as np

from action41 import bind, C, outcomes
from execution42 import Clock, action_for, evaluate
from models42 import calibration, weighted_fit
from test_entry40 import fixture
from wallet41 import book_day


class ResearchTests(unittest.TestCase):
    def test_late_exit_delay_and_real_missing_bid(self):
        t = fixture()
        a = bind(t, C.Event(28, 1, 28), source="FIXTURE", horizon=40, take_profit=False)[1]
        t.q[:, :, 0] = 75.
        old = outcomes(t, a, "sale_delay")
        self.assertEqual(old.reason, "UNRESOLVED")
        self.assertEqual(t.minute[old.decision], 914)
        for reserve in (1, 2):
            tuned = action_for(a, reserve)
            for arm in ("sale_delay", "missing_exit"):
                out = evaluate(t, tuned, arm)
                self.assertEqual(out.reason, "FLAT")
                self.assertEqual(Clock().arrival(t, out.sold), 915-reserve)
                day = book_day(t, [tuned], arm, 3_000_000, 800_000, evaluator=evaluate)
                self.assertEqual(day["orders"][-1]["bar"], out.sold)
            self.assertEqual(evaluate(t, tuned, "ordinary", missing_all=True).reason, "UNRESOLVED")

    def test_pending_cancel_prevents_new_deadline_entry(self):
        t = fixture()
        a = bind(t, C.Event(42, 1, 42), source="FIXTURE", horizon=40, take_profit=False)[1]
        t.q[:, :, 0] = 75.
        a = action_for(a, 2)
        row = book_day(t, [a], "ordinary", 3_000_000, 800_000, evaluator=evaluate)
        self.assertEqual(row["actions"], {"ATTEMPT": 1, "NONFILL": 1})
        self.assertFalse(row["orders"])

    def test_prefix_update_never_judges_its_own_date(self):
        row = lambda day: SimpleNamespace(date=day)
        seed = [row("1"), row("1"), row("2")]
        gate = [row("3"), row("4"), row("4")]
        v = np.array([[0,0],[4,8],[6,12]])
        y = np.array([[40,80],[100,200],[120,240]])
        series, final, audit = calibration("PREQUENTIAL", seed, v, gate, y, ["3", "4"])
        np.testing.assert_allclose(series, [[4,8],[16,32],[16,32]])
        np.testing.assert_allclose(final, [39.5,79])
        self.assertEqual(audit["4"]["dates"], ["1","2","3"])
        split, fixed, _ = calibration("SPLIT", seed, v, gate, y, ["3","4"])
        np.testing.assert_allclose(split, [[4,8]]*3)
        np.testing.assert_allclose(fixed, [4,8])

    def test_pooled_side_fit_distinguishes_mirrored_features(self):
        x = np.array([[-1., side, -side] for side in [-1,1]*6])
        y = np.column_stack((100*x[:,1], 50*x[:,1]))
        w = np.ones(len(x))
        mu, sd, beta = weighted_fit(x, y, w, "PARTIAL_SIDE_POOLING")
        value = beta[0] + (x-mu)/sd @ beta[1:]
        self.assertLess(value[0,0], 0)
        self.assertGreater(value[1,0], 0)


def run_tests():
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ResearchTests))
    assert result.wasSuccessful()
    return result.testsRun
