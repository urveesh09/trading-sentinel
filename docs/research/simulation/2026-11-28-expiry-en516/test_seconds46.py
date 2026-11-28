from unittest import TestCase
from seconds46 import minute_bars,usable,clocks

class SecondTests(TestCase):
    def test_aggregate_never_uses_same_or_future_interval(self):
        bins,n=minute_bars([(1,100,102,99,101),(9,101,103,100,102),(10,103,104,102,104)],10)
        self.assertEqual(bins[10],[9,100,103,99,102])
        self.assertEqual(n[10],2)
        self.assertTrue(usable(bins,10,10))
        self.assertFalse(usable(bins,20,10))

    def test_case_without_futures_is_not_a_cash_result(self):
        self.assertEqual(clocks({("index",None,None,None):[]}, "2026-11-17")["status"],
                         "MARKET_OR_OPTION_SERIES_UNAVAILABLE")
