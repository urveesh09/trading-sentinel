"""Cohorts, official tariff-component boundaries and independent reserve fixtures."""
from types import SimpleNamespace
import unittest

from economics43 import lot_for, nifty_lot, old_risk, spec_for, volume_to_units


class EconomicsTests(unittest.TestCase):
    def test_circular_boundaries(self):
        self.assertEqual(nifty_lot("2024-04-25","2024-05-30","MONTHLY"),50)
        self.assertEqual(nifty_lot("2024-04-26","2024-05-30","MONTHLY"),25)
        self.assertEqual(nifty_lot("2024-12-26","2024-12-26","MONTHLY"),25)
        self.assertEqual(nifty_lot("2024-12-26","2025-03-27","LONG"),25)
        self.assertEqual(nifty_lot("2024-12-27","2025-03-27","LONG"),75)
        self.assertEqual(nifty_lot("2025-01-09","2025-01-30","MONTHLY"),25)
        self.assertEqual(nifty_lot("2025-01-02","2025-01-02","WEEKLY"),75)
        self.assertEqual(nifty_lot("2025-12-30","2025-12-30","MONTHLY"),75)
        self.assertEqual(nifty_lot("2025-12-31","2026-01-27","MONTHLY"),65)
        self.assertEqual(nifty_lot("2025-10-29","2026-01-27","MONTHLY","2025-10-29"),65)
        self.assertIsNone(nifty_lot("2025-01-02","2025-01-02","UNKNOWN"))
        self.assertIsNone(lot_for("SENSEX","2024-12-27"))
        self.assertEqual(lot_for("SENSEX","2026-10-08"),20)

    def test_tariff_and_reserve(self):
        t=SimpleNamespace(und="NIFTY",day="2026-03-30")
        pre=spec_for(t,"DATED","DATED_PROXY")
        t.day="2026-04-07"
        post=spec_for(t,"DATED","DATED_PROXY")
        self.assertEqual(pre.buy_rate,post.buy_rate)
        self.assertAlmostEqual(post.sell_rate-pre.sell_rate,.0005)
        self.assertEqual(old_risk.fee(post,50,2,False)-old_risk.fee(pre,50,2,False),325)
        buy=old_risk.fee(post,50,2,True)
        self.assertEqual(buy,round(round(post.order+6500*post.buy_rate,2)*100))
        self.assertGreaterEqual(old_risk.reserve(post,50,2),650000+buy+2*old_risk.paise(post.order))
        self.assertIsNone(spec_for(SimpleNamespace(und="NIFTY",day="2023-01-25"),"DATED","DATED_PROXY"))

    def test_volume_refuses_unauthenticated_unit(self):
        self.assertIsNone(volume_to_units(13,"UNVERIFIED",25))
        self.assertEqual(volume_to_units(13,"RAW_AS_UNITS",25),13)
        self.assertEqual(volume_to_units(13,"RAW_AS_LOTS",25),325)
