"""Test defer/cancel choices and the final zero waiting value."""
from dataclasses import replace
import unittest

import numpy as np

from action41 import C, bind
from test_entry40 import fixture
from wait41 import State, actions


class WaitFixture(unittest.TestCase):
    def test_wait_to_next_then_enter_at_original_cap(self):
        t = fixture()
        a = bind(t, C.Event(24, 1, 24), source="FIXTURE")[1]
        next_a = replace(a, bar=25, decision_minute=a.decision_minute+1)
        book = {t.day: [(State(t.day, a, (0.,), 0), State(t.day, next_a, (1.,), 1))]}
        now = lambda x: np.array([30.+v[0] for v in x])
        wait = lambda x: np.full(len(x), 100.)
        chosen, decisions = actions(book, [t.day], [(now, {0: wait})]*2)
        self.assertEqual(chosen[t.day], [next_a])
        self.assertEqual(decisions["WAIT"], 1)
        self.assertEqual(decisions["DEFERRED_ENTER"], 1)
        self.assertEqual(chosen[t.day][0].limit, a.limit)
        bad = lambda x: np.full(len(x), -1.)
        chosen, decisions = actions(book, [t.day], [(now, {}), (bad, {})])
        self.assertEqual(chosen[t.day], [])
        self.assertEqual(decisions["CANCEL"], 1)


def run():
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(WaitFixture))
    assert result.wasSuccessful()
    return result.testsRun
