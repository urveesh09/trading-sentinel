"""Synthetic tests for EN643's re-pricing (no saved book, no real price)."""
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common643 as C  # noqa: E402
import en643 as X  # noqa: E402

RATES = (0.00045, 0.00142)


def trade(buy_premium, sell_premium, day="2025-02-06", key="1"):
    buy = dict(side="BUY", key=key, premium=buy_premium, fees=C.FIXED_NOW + round(buy_premium * RATES[0]), units=75)
    sell = None if sell_premium is None else dict(side="SELL", key=key, premium=sell_premium,
                                                  fees=C.FIXED_NOW + round(sell_premium * RATES[1]), units=75)
    return dict(day=day, buy=buy, sell=sell, rates=RATES, saved=0)


class Reprice(unittest.TestCase):
    def test_gst_rounding(self):
        self.assertEqual([C.brokerage_paise(b) for b in (0, 10, 15, 20)], [0, 1180, 1770, 2360])

    def test_rs20_one_lot_equals_saved_fees(self):
        t = trade(100_000, 150_000)
        net = X.reprice(t["buy"], t["sell"], RATES, 20, 1)
        self.assertEqual(net, 150_000 - t["sell"]["fees"] - 100_000 - t["buy"]["fees"])

    def test_lots_scale_premium_and_percentage_not_brokerage(self):
        t = trade(100_000, 150_000)
        one = X.reprice(t["buy"], t["sell"], RATES, 0, 1)
        three = X.reprice(t["buy"], t["sell"], RATES, 0, 3)
        self.assertAlmostEqual(three, 3 * one, delta=3)          # no brokerage: linear up to rounding
        with_b = X.reprice(t["buy"], t["sell"], RATES, 20, 3)
        self.assertEqual(with_b, three - 2 * 2360)               # brokerage is paid once per order, not per lot

    def test_unsold_lot_loses_its_cost(self):
        t = trade(100_000, None)
        self.assertEqual(X.reprice(t["buy"], None, RATES, 20, 1), -(100_000 + 2360 + round(100_000 * RATES[0])))

    def test_lower_brokerage_never_lowers_net(self):
        t = trade(80_000, 120_000)
        nets = [X.reprice(t["buy"], t["sell"], RATES, b, 1) for b in (20, 15, 10, 0)]
        self.assertEqual(nets, sorted(nets))


class BreakEven(unittest.TestCase):
    def test_closed_form_matches_search(self):
        rows = [trade(100_000, 130_000), trade(90_000, 85_000, key="2")]
        be = X.breakeven(rows)
        b = be["break_even_brokerage_rupees_before_gst"]
        lo = sum(X.reprice(r["buy"], r["sell"], r["rates"], b - 0.05, 1) for r in rows)
        hi = sum(X.reprice(r["buy"], r["sell"], r["rates"], b + 0.05, 1) for r in rows)
        self.assertGreater(lo, 0)
        self.assertLess(hi, 0)

    def test_negative_before_brokerage_has_no_break_even(self):
        be = X.breakeven([trade(100_000, 90_000)])
        self.assertIsNone(be["break_even_brokerage_rupees_before_gst"])
        self.assertIsNone(be["break_even_lots_at"])

    def test_break_even_lots_is_where_net_crosses_zero(self):
        rows = [trade(100_000, 112_000)]
        k = X.breakeven(rows)["break_even_lots_at"]["20"]
        lots = 1
        while X.reprice(rows[0]["buy"], rows[0]["sell"], RATES, 20, lots) <= 0:
            lots += 1
        self.assertLessEqual(k, lots)
        self.assertGreater(k + 1, lots - 1 + 1e-9)


class Summary(unittest.TestCase):
    def test_by_year_and_best_two(self):
        rows = [trade(100_000, 150_000, day="2025-02-06"), trade(100_000, 90_000, day="2026-02-05"),
                trade(100_000, 95_000, day="2026-03-05")]
        s = X.summarise(rows, 20, 1)
        self.assertEqual(s["trades"], 3)
        self.assertEqual(set(s["by_year"]), {"2025", "2026"})
        self.assertEqual(s["winners"], 1)
        self.assertLess(s["net_without_best_two_dates"], 0)


if __name__ == "__main__":
    unittest.main()
