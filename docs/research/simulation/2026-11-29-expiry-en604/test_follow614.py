from unittest import TestCase
from follow614 import veto


class CounterResponse(TestCase):
    def test_decline_passes_both(self):
        out=veto([30,29,28],[100,100,100])
        self.assertTrue(out['net']);self.assertTrue(out['each'])

    def test_net_and_consecutive_are_distinct(self):
        out=veto([30,32,29],[100,100,100])
        self.assertTrue(out['net']);self.assertFalse(out['each'])

    def test_rising_opposite_fails(self):
        out=veto([28,29,30],[100,100,100])
        self.assertFalse(out['net']);self.assertFalse(out['each'])

    def test_missing_is_unknown(self):
        for prices,volume in (([30,29,28],[100,0,100]),([30,float('nan'),28],[100]*3),([30,29],[100]*2)):
            self.assertIsNone(veto(prices,volume))

    def test_equal_is_not_increasing(self):
        out=veto([30,30,30],[100]*3)
        self.assertTrue(out['net']);self.assertTrue(out['each'])
