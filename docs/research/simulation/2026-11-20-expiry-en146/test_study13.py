import unittest
import risk_audit13 as A

class Budget(unittest.TestCase):
    def test_lower_independent_ceiling(self):
        c=A.R.F.Config('X','EN148',dict(power=1,daily_ceiling=1250),'S')
        self.assertEqual(A.independent_budget(c),1250)
    def test_static_fraction_applies_to_independent_day(self):
        c=A.R.F.Config('X','EN148',dict(power=1,daily_ceiling=1250,risk_control='STATIC',fraction=.25),'S')
        self.assertEqual(A.independent_budget(c),312.5)
    def test_full_taper_has_no_reset_day_alpha(self):
        c=A.R.F.Config('X','EN148',dict(power=2,daily_ceiling=2500),'T')
        self.assertEqual(A.independent_budget(c),2500)

if __name__=='__main__':unittest.main()
