"""Tests for actual admission, confirmation, delayed fills and cash at the flat boundary."""
from dataclasses import replace
from types import SimpleNamespace
import json
import unittest

import numpy as np

import core40 as C
import wallet40 as W
from capital39 import Ledger


def fixture():
    index = np.linspace(10000., 10025., 64)
    x = np.column_stack((index, index + .4, index - .4, index))
    q = np.tile([80., 81., 79., 80., 2000.], (64, 2, 1))
    return SimpleNamespace(und="NIFTY", day="2026-10-27", n=64, minute=np.arange(870, 934),
                           x=x, close=index.copy(), q=q, strikes=np.array([9950., 10080.]),
                           kinds=np.array([1, -1]), symbols=["CE", "PE"])


def candidate(t, i=24):
    return C.bind(t, C.Event(i, 1, i))[1]


class EntryTest(unittest.TestCase):
    def test_funded_delayed_target_and_exact_rounding(self):
        t = fixture()
        a = candidate(t)
        self.assertIsNotNone(a)
        t.q[27, 0, 3] = 120.
        t.q[28, 0, 0] = 91.
        ordinary = W.book_day(t, [a], "ordinary", 3_000_000, 800_000)
        self.assertEqual([o["bar"] for o in ordinary["orders"]], [25, 28])
        self.assertEqual(ordinary["orders"][-1]["reason"], "TARGET")
        self.assertGreater(ordinary["orders"][-1]["mark"], ordinary["net"])
        self.assertEqual(ordinary["cash"], 3_000_000 + ordinary["net"])
        t.q[25:27, 0, 0] = 78.
        delay = W.book_day(t, [a], "initial_delay", 3_000_000, 800_000)
        self.assertEqual(delay["orders"][0]["bar"], 26)
        sale = W.book_day(t, [a], "sale_delay", 3_000_000, 800_000)
        self.assertEqual(sale["orders"][-1]["bar"], 29)

    def test_nonfill_and_unresolved_or_conservative_tie(self):
        t = fixture()
        a = candidate(t)
        t.q[25:27, 0, 0] = 99
        no = W.book_day(t, [a], "ordinary", 3_000_000, 800_000)
        self.assertFalse(no["orders"])
        self.assertEqual(no["actions"]["NONFILL"], 1)
        t.q[25:27, 0, 0] = 78
        t.x[26, 2] = t.x[25, 0] - 20
        t.q[26, 0, 3] = 120
        self.assertEqual(C.evaluate(t, a, "ordinary").reason, "LOSS")
        noexit = W.book_day(t, [a], "writeoff", 3_000_000, 800_000, "FIFO_LOT")
        self.assertEqual(noexit["unresolved"], 1)
        self.assertEqual(-noexit["net"], noexit["unresolved_paid"])
        snap = Ledger.restore(json.loads(json.dumps(noexit["journal"])))
        self.assertFalse(snap.apply(0, *snap.journal[0]))
        self.assertEqual(snap.cash, noexit["cash"])
        with self.assertRaises(ValueError):
            snap.apply(len(snap.journal)+1, "cancel", "fake")

    def test_empty_journal_under_both_mandates(self):
        t = fixture()
        for budget in (0, 800_000, 1_000_000):
            blank = W.book_day(t, [], "adverse", 3_000_000, budget)
            self.assertEqual((blank["net"], blank["risk_peak"], blank["orders"]), (0, 0, []))

    def test_capacity_and_no_read_of_arrival_candle_tail(self):
        t = fixture()
        a = candidate(t)
        before = C.execution(t, 25, a.j, "BUY", "ordinary")
        t.q[25, 0, 1:] = float("nan")
        self.assertEqual(C.execution(t, 25, a.j, "BUY", "ordinary"), before)
        t.q[24, 0, 4] = 99
        self.assertIsNone(C.execution(t, 25, a.j, "BUY", "ordinary"))

    def test_forward_mutation_and_episode_geometry(self):
        t = fixture()
        t.minute -= 67
        t.close[:] = 10020 + 5*np.sin(np.arange(t.n)/2)
        t.x[:] = np.column_stack((t.close, t.close + .4, t.close - .4, t.close))
        prefix = C.event_episodes(t, 1, False, 45)
        t.close[45:] += 4000
        after = C.event_episodes(t, 1, False)
        self.assertEqual(tuple(e for e in after[0] if e.bar < 45), prefix[0])
        self.assertTrue(prefix[0])
        self.assertEqual(len({e.bar for e in after[1]}), len(after[1]))
        a = C.bind(t, C.Event(24, -1, 24), policy="EPISODE_DAMAGE")[1]
        self.assertAlmostEqual(a.stop, max(t.x[22:25, 1]) + .25*a.atr)


def run():
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(EntryTest))
    assert result.wasSuccessful()
    return dict(passed=result.testsRun, scopes=["funded", "nonfill", "unresolved", "delay", "causal prefix",
                                               "duplicate and restart", "stop-first", "capacity and rounding"])


if __name__ == "__main__":
    run()
