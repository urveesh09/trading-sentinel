"""Exercise the corrected comparator through real reservation and fill dispatch."""
from dataclasses import replace
from types import SimpleNamespace
import unittest

import numpy as np

from repair41 import FIFO, F, gate_reason, select
from test_entry40 import fixture, candidate


class CorrectedComparator(unittest.TestCase):
    def setUp(self):
        self.t = fixture()
        self.call = candidate(self.t)
        self.put = F.C.bind(self.t, F.C.Event(24, -1, 24))[1]
        self.rows = [SimpleNamespace(index=self.t.und, date=self.t.day, action=a)
                     for a in (self.call, self.put)]

    def test_positive_and_self_comparison(self):
        y = np.array([[101., 100.], [99., 98.]])
        self.assertEqual(select(self.rows, y), [0])
        self.assertEqual(select(self.rows, y, y), [])
        self.assertEqual(F.best_actions(self.rows, y, y)[0], [])
        self.assertEqual(select(self.rows, -y), [])
        self.assertEqual(select(self.rows, np.array([[3., -1.], [-4., 2.]])), [])
        self.assertEqual(select(self.rows, np.ones((2, 2))), [0])
        self.assertEqual(select(self.rows[:1], y[:1]), [])

    def test_distinct_baseline_pays_through_dispatch(self):
        self.t.q[25:27, :, 0] = 78
        self.t.q[27, 0, 3] = 122
        self.t.q[28, 0, 0] = 102
        self.t.q[27, 1, 2] = 35
        self.t.x[27, 1] += 90
        self.t.q[28, 1, 0] = 39
        b = np.array([[15., 15.], [10., 10.]])
        y = np.array([[16., 16.], [21., 21.]])
        for arm in ("ordinary", "adverse"):
            baseline, learner = [F.W.book_day(self.t, [self.rows[i].action for i in p], arm,
                                               3_000_000, 800_000, FIFO)
                                 for p in (select(self.rows, b), select(self.rows, y, b))]
            self.assertEqual(len(baseline["orders"]), 2)
            self.assertGreater(baseline["net"], learner["net"])

    def test_gate_conjuncts(self):
        base = dict(net=100, funded_dates=6, campaigns=11, unresolved=0)
        candidate = dict(base, net=95)
        self.assertEqual(gate_reason([candidate]*2, [base]*2, 11)[0], "BELOW_CORRECTED_BASELINE")
        candidate = dict(base, net=105, campaigns=9)
        status, reasons = gate_reason([candidate]*2, [base]*2, 11)
        self.assertEqual(status, "POSITIVE_BUT_SPARSE")
        self.assertEqual(reasons[0], dict(positive=True, above_baseline=True, funded_dates=True,
                                         campaigns=False, resolved=True))
        self.assertEqual(gate_reason([dict(base, net=105)]*2, [base]*2, 11)[0],
                         "ECONOMICALLY_ADMITTED")

    def test_selected_nonfill_and_unresolved_are_distinct(self):
        y = np.array([[2., 1.], [-1., -1.]])
        actions = [self.rows[i].action for i in select(self.rows, y)]
        self.t.q[25:27, 0, 0] = 150
        canceled = F.W.book_day(self.t, actions, "ordinary", 3_000_000, 800_000, FIFO)
        self.assertEqual(canceled["actions"]["NONFILL"], 1)
        self.t.q[25:27, 0, 0] = 78
        unresolved = F.W.book_day(self.t, actions, "writeoff", 3_000_000, 800_000, FIFO)
        self.assertEqual(unresolved["unresolved"], 1)
        self.assertGreater(unresolved["unresolved_paid"], 0)


def run():
    tests = unittest.defaultTestLoader.loadTestsFromTestCase(CorrectedComparator)
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    assert result.wasSuccessful()
    return result.testsRun


if __name__ == "__main__":
    run()
