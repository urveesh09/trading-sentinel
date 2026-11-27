"""Validate ordered state, tree region chronology and decomposition identities."""
import unittest

import numpy as np

from action41 import C, bind, outcomes
from learn41 import component, nonlinear, ordered
from test_entry40 import fixture


class LearnFixtures(unittest.TestCase):
    def test_order_removed_and_future_prefix(self):
        t = fixture()
        a = bind(t, C.Event(30, 1, 30), source="FIXTURE")[1]
        val = ordered(t, a, 12, True)
        t.close[31:] = 60000.
        self.assertEqual(val, ordered(t, a, 12, True))
        self.assertEqual(len(val), 11)
        self.assertEqual(len(ordered(t, a, 12, False)), 11)
        self.assertAlmostEqual(sum(val[:4]), val[4])

    def test_nonlinear_uses_prior_when_region_dates_too_few(self):
        x = np.arange(400).reshape(-1, 1) / 400
        y = np.where(x[:, 0] < .5, -1, 1)
        w = np.ones(400)
        dates = np.repeat(np.arange(4), 100)
        predict, report, classes = nonlinear(x, y, w, dates, True)
        self.assertTrue(report["regions"]["fallback"])
        self.assertEqual(list(classes), [-1, 1])
        np.testing.assert_array_equal(predict(x[:10]), np.full((10, 2), .5))
        predict, report, _ = nonlinear(x, y, w, np.tile(np.arange(20), 20), True)
        self.assertTrue(report["regions"]["supported"])
        self.assertGreater(predict(x[:10])[0, 0], .5)

    def test_realized_components_close_to_gross_before_costs(self):
        t = fixture()
        # Give the fixed contract a known causal sensitivity.
        t.q[:, 0, 3] = 76 + .6*(t.close-t.close[0])
        a = bind(t, C.Event(24, 1, 24), source="FIXTURE", take_profit=False)[1]
        t.q[25:27, 0, 0] = 77
        out = outcomes(t, a, "ordinary")
        index, erosion, charges = component(t, a, out)
        self.assertIsNotNone(out.sold)
        self.assertIsNotNone(a.beta)
        self.assertAlmostEqual(index + erosion - charges, out.net)
        self.assertNotEqual(index, 0)


def run():
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LearnFixtures))
    assert result.wasSuccessful()
    return result.testsRun


if __name__ == "__main__":
    run()
