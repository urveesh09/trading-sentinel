import unittest
import run19 as Q
from test18 import fixture,run
import numpy as np

class ExtendedCapTests(unittest.TestCase):
    def test_parameters_reach_existing_engine_without_new_policy(self):
        cs=[c for c in Q.registry() if c.kind=='CELL'];self.assertEqual(len(cs),8)
        for c in cs:
            p=Q.F.settings(c);self.assertIn(p['add_cap'],(5000,10000));self.assertIn(p['gain_fraction'],(2.,4.));self.assertEqual(p['day_ceiling'],10000)
    def test_high_per_add_limit_still_shares_the_one_day_budget(self):
        prices=np.full(90,5.);prices[34:]=np.linspace(6,24,56);t,p=fixture(prices);p['limit']=6.
        c=next(c for c in Q.registry() if c.kind=='CELL' and c.x['add_cap']==10000 and c.x['gain_fraction']==4 and c.x['first_arm_R']==.5)
        a=run(t,p,c);self.assertGreater(sum(e['side']=='BUY' for e in a['bank']['events']),1);self.assertLessEqual(a['bank']['max_committed'],1000000)
    def test_fixed_high_add_control_cannot_spend_a_second_budget(self):
        prices=np.full(90,5.);prices[34:]=np.linspace(6,24,56);t,p=fixture(prices);p['limit']=6.;c=next(c for c in Q.registry() if c.control=='FIXED_ADD' and c.x['add_cap']==10000)
        a=run(t,p,c);self.assertLessEqual(a['bank']['max_committed'],1000000);self.assertGreaterEqual(a['net'],-10000)
    def test_small_cap_control_is_a_real_parameter_override(self):
        for c in Q.registry():
            if c.id.endswith(':SMALL_CAP'):self.assertEqual(Q.F.settings(c)['add_cap'],2500)

if __name__=='__main__':unittest.main()
