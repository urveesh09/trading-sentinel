"""Synthetic tests of the EN623 map arithmetic and its test rule. No market data."""
from types import SimpleNamespace
import unittest

import numpy as np

import cheap623 as K
from docs.research.simulation.expiry_replay.evidence import Tariff


def panel():
    n = 60
    close = np.array([80000.0 + (i % 2) * 10 for i in range(n)])      # 10-point moves
    strikes = np.array([79900.0, 79900.0, 80000.0, 80000.0])
    kinds = np.array([1, -1, 1, -1])
    q = np.full((n, 4, 5), np.nan)
    for j in range(4):
        q[:, j] = (50.0, 50.0, 50.0, 50.0, 5)
    return SimpleNamespace(n=n, close=close, q=q, strikes=strikes, kinds=kinds,
                           minute=np.arange(750, 750 + n))       # slot 30 ends at 13:00


class FakeMoney:
    def __init__(self, bars):
        self.spec = SimpleNamespace(tick_paise=5, lot_units=20, tariff=Tariff(2360, .0004, .0014, 20, "test"))
        self.bars = bars

    def openings(self, token, arrival, last):
        for start, (price, volume) in sorted(self.bars[token].items()):
            if arrival <= start <= last and volume > 0:
                yield 0, SimpleNamespace(open=price)


class Ratio(unittest.TestCase):
    def test_ratio_is_straddle_over_sigma_root_time(self):
        facts, why = K.ratio_at(panel(), K.pairs_listed(panel()), 40)
        self.assertIsNone(why)
        sigma = 10 / .67449
        self.assertAlmostEqual(facts["ratio"], 100 / (sigma * np.sqrt(930 - facts["minute"])))
        self.assertEqual(facts["strike"], 80000.0)

    def test_untraded_leg_skips_the_minute(self):
        t = panel()
        t.q[40, 3, 4] = 0
        self.assertEqual(K.ratio_at(t, K.pairs_listed(t), 40), (None, "LEG_NOT_TRADED"))

    def test_decision_minutes_and_cells(self):
        found, _ = K.minutes_of(panel())
        self.assertEqual(found[0]["minute"], 780)
        self.assertEqual([K.cell_of(m) for m in (780, 809, 810, 840, 869, 870, 879)], [0, 0, 1, 2, 2, 3, 3])
        with self.assertRaises(ValueError):
            K.cell_of(880)

    def test_causal_check_sees_the_signal_bar(self):
        out = K.causal([("2099-01-01", panel())], per_day=3)
        self.assertEqual(out["changed_by_later_rows"], 0)
        self.assertEqual(out["control_changed"], out["minutes_checked"])


class Money(unittest.TestCase):
    def test_leg_buys_at_decision_open_and_sells_at_plus_8(self):
        tape = FakeMoney({1: {780 * 60: (100.02, 3), 788 * 60: (110.04, 2)}})
        paid, net = K.leg(tape, 1, 780, 8, 20)
        buy = (2001 + 20) * 5                      # 100.02 rounds up to 2001 ticks
        sell = (2200 - 20) * 5                     # 110.04 rounds down to 2200 ticks
        self.assertEqual(paid, buy * 20)
        gross = sell * 20
        self.assertEqual(net, gross - (2360 + round(gross * .0014)) - paid - (2360 + round(paid * .0004)))

    def test_missing_or_untraded_bar_drops_the_leg(self):
        self.assertIsNone(K.leg(FakeMoney({1: {780 * 60: (100.0, 3)}}), 1, 780, 8, 20))
        self.assertIsNone(K.leg(FakeMoney({1: {780 * 60: (100.0, 0), 788 * 60: (1.0, 1)}}), 1, 780, 8, 20))

    def test_sale_at_zero_loses_premium_and_buy_fee(self):
        tape = FakeMoney({1: {780 * 60: (1.0, 3), 788 * 60: (0.5, 2)}})
        paid, net = K.leg(tape, 1, 780, 8, 20)
        self.assertEqual(net, -paid - (2360 + round(paid * .0004)))


class Test(unittest.TestCase):
    def days(self, cheap, other, count=5):
        row = dict(minutes=[dict(cheap=True, returns={"8": cheap})] * count
                   + [dict(cheap=False, returns={"8": other})] * 5)
        return {"2026-01-01": row}

    def test_a_date_needs_five_minutes_in_each_group(self):
        self.assertEqual(K.date_differences(self.days(.1, -.1, count=4), ("2026",), 8), {})
        out = K.date_differences(self.days(.1, -.1), ("2026",), 8)
        self.assertAlmostEqual(out["2026-01-01"][0], .2)

    def test_pass_needs_both_indices_and_en633_needs_a_positive_cheap_return(self):
        good = dict(dates=25, p_one_sided=.01, mean_difference=.05, mean_without_best_two=.01)
        weak = dict(good, p_one_sided=.03)
        self.assertTrue(K.index_pass(good)["passes"])
        self.assertFalse(K.index_pass(weak)["passes"])
        self.assertFalse(K.index_pass(dict(good, dates=19))["passes"])
        both = {i: dict(K.index_pass(good), cheap_mean_return=-.01) for i in ("NIFTY", "SENSEX")}
        self.assertEqual(K.verdict(both), dict(verdict="PASS", sensex_2026_cheap_mean_return=-.01,
                                               en633_test_j_opens=False))


if __name__ == "__main__":
    unittest.main()
