"""Targeted regression fixtures for the synthetic inference and replay routes."""
import unittest
import numpy as np

from evidence45 import Evidence, BETS, OLD_BETS, bounds, gate_capacity, interval, masks, outcome, simulate


class EvidenceTests(unittest.TestCase):
    def test_inherited_bounds(self):
        self.assertEqual(bounds()["650"]["inherited_first"], 261)
        self.assertAlmostEqual(bounds()["650"]["inherited_max_at_200"], 13.462864581, places=5)
        self.assertTrue(all(not gate_capacity(m, len(m))["inherited_can_act"]
                            for name,m in masks().items() if name != "DENSE_CONTROL"))

    def test_predictability_and_loss_bound(self):
        e = Evidence(1, BETS)
        e.update(np.array([.2]), 1)
        self.assertEqual(e.log[0,-1],0)
        e.update(np.array([-1.]), 2)
        self.assertAlmostEqual(e.log[0,-1],np.log1p(-.2/.29))
        with self.assertRaises(ValueError):
            e.update(np.array([-1.01]), 3)

    def test_conditional_null_and_utility_are_distinct(self):
        draw = np.linspace(.0005,.9995,1000).reshape(500,2)
        cue = np.zeros(500)
        left = outcome(draw,cue,0,"left",1,np.zeros(500))
        self.assertAlmostEqual(np.mean(left),0)
        self.assertGreater(np.mean(np.clip(left/1000,-1,1)),0)
        self.assertEqual(interval(0,10000)[0],0)

    def test_dispatcher_has_structurally_different_eligible_dates(self):
        m = np.tile([True,False,False,False,False],10)
        result = simulate(m,"moderate_250",78,n=32,horizons=(10,100))
        self.assertEqual(result["10"]["earlier_event_gate_candidate_dates"],0)
        self.assertEqual(result["100"]["inherited_gate_candidate_dates"],0)
        self.assertGreater(result["100"]["earlier_event_gate_candidate_dates"],0)
        self.assertEqual(Evidence(1,OLD_BETS).log.shape,(1,4))


if __name__ == "__main__":
    unittest.main()
