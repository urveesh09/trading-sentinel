from types import SimpleNamespace
import unittest
import numpy as np

from mechanism45 import ImmediateCross, complete_blocks


class MechanismTests(unittest.TestCase):
    def test_complete_intervals_require_all_observations(self):
        rows = np.ones((20,2,5))
        rows[9,1,0] = np.nan
        self.assertEqual(complete_blocks(rows).tolist(),[[True,False],[True,True]])

    def test_marketability_and_expiry(self):
        adversary = SimpleNamespace(now=lambda i:i,delay=.25,first=lambda *_:None)
        order = dict(decided=10,plan=dict(j=0,limit=20))
        self.assertEqual(ImmediateCross.buy_ready(adversary,11,order),"WAIT")
        self.assertEqual(ImmediateCross.buy_ready(adversary,13,order),"DROP")
        adversary.first = lambda *_:(4,2)
        adversary.marketable = lambda *_:False
        self.assertEqual(ImmediateCross.buy_ready(adversary,11,order),"DROP")
        adversary.marketable = lambda *_:True
        self.assertEqual(ImmediateCross.buy_ready(adversary,11,order),"READY")
        self.assertEqual(adversary.current,(order,10.25,(4,2)))


if __name__ == "__main__":
    unittest.main()
