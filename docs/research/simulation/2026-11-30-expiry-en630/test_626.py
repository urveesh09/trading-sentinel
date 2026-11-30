"""Synthetic tests of the one-second rules. No market data."""
import unittest

import seconds626 as K
from docs.research.simulation.expiry_replay.evidence import Tariff

TARIFF = Tariff(2360, 0.0004, 0.0014, 20, "test")
T = 47000 - 47000 % 60


def bar(second, price, high=None, low=None):
    return (second, price, high or price, low or price, price)


class Entry(unittest.TestCase):
    def test_entry_is_the_high_of_the_first_second_from_k_inside_30(self):
        bars = [bar(T, 100), bar(T + 2, 101, high=101.02), bar(T + 4, 103, high=104)]
        self.assertEqual(K.entry_at(bars, T, 3), (T + 4, 10400))
        self.assertEqual(K.entry_at(bars, T, 1), (T + 2, 10105))        # rounded up to a tick
        self.assertIsNone(K.entry_at([bar(T + 30, 100)], T, 3))

    def test_untraded_seconds_are_dropped(self):
        rows = [("2026-01-01 13:00:00", 1, 1, 1, 1, 0), ("2026-01-01 13:00:01", 1, 1, 1, 1, 5)]
        self.assertEqual([b[0] for b in K.bars_of(rows)], [13 * 3600 + 1])

    def test_limit_needs_a_print_one_tick_through_between_1_and_30(self):
        at = [bar(T, 99, low=99), bar(T + 5, 100, low=100)]             # at T, and only touching
        self.assertIsNone(K.limit_fill(at, T, 10000))
        self.assertEqual(K.limit_fill(at + [bar(T + 30, 100, low=99.95)], T, 10000), (T + 30, 10000))
        self.assertIsNone(K.limit_fill([bar(T + 31, 90, low=90)], T, 10000))


def trade(second=T + 3, price=10000):
    return K.Trade(TARIFF, second, price)


class Exits(unittest.TestCase):
    def test_stop_sells_at_the_next_traded_open(self):
        bars = [bar(T + 3, 100), bar(T + 10, 60), bar(T + 14, 55)]
        got = K.e_sec(trade(), bars, 20)
        self.assertEqual((got["reason"], got["sale_second"]), ("NET_STOP", T + 14))
        self.assertEqual(got["net"], trade().value(55, 20))

    def test_the_entry_second_itself_is_never_checked(self):
        bars = [bar(T + 3, 10), bar(T + 600, 100)]
        self.assertEqual(K.e_sec(trade(), bars, 20)["reason"], "H480")

    def test_time_exit_and_unresolved(self):
        got = K.e_sec(trade(), [bar(T + 3, 100), bar(T + 490, 100)], 20)
        self.assertEqual((got["reason"], got["sale_second"]), ("H480", T + 490))
        got = K.e_sec(trade(), [bar(T + 3, 100)], 20)
        self.assertEqual((got["reason"], got["net"]), ("UNRESOLVED", -trade().premium - trade().buy_fee))

    def test_quick_target_only_inside_120_seconds(self):
        early = [bar(T + 3, 100), bar(T + 50, 115), bar(T + 51, 115), bar(T + 490, 100)]
        self.assertEqual(K.e_sec(trade(), early, 20, quick=True)["reason"], "QUICK_10")
        self.assertEqual(K.e_sec(trade(), early, 20)["reason"], "H480")
        late = [bar(T + 3, 100), bar(T + 200, 115), bar(T + 201, 115), bar(T + 490, 100)]
        self.assertEqual(K.e_sec(trade(), late, 20, quick=True)["reason"], "H480")

    def test_sixty_second_sale_ignores_stops(self):
        got = K.sixty(trade(), [bar(T + 3, 100), bar(T + 10, 1), bar(T + 64, 90)], 20)
        self.assertEqual(got["sale_second"], T + 64)

    def test_causal_check_catches_a_look_ahead(self):
        bars = [bar(T + 3, 100), bar(T + 10, 60), bar(T + 14, 55), bar(T + 900, 200)]
        rule = lambda b: K.e_sec(trade(), b, 20)
        self.assertTrue(K.causal(bars, rule, rule(bars)))
        peek = lambda b: dict(rule(b), net=int(b[-1][4] * 100))
        self.assertFalse(K.causal(bars, peek, peek(bars)))


class Arithmetic(unittest.TestCase):
    def test_fixed_exit_changes_only_the_buy(self):
        premium, gross = 200000, 30000
        sale_fee = TARIFF.all(premium + gross, False)
        fees = TARIFF.all(premium, True) + sale_fee
        record = dict(premium=premium, gross=gross, fees=fees, net=gross - fees)
        self.assertEqual(K.fixed_exit_net(TARIFF, record, premium // 20), record["net"])
        dearer = K.fixed_exit_net(TARIFF, record, premium // 20 + 100)
        self.assertEqual(record["net"] - dearer, 2000 + TARIFF.all(premium + 2000, True) - TARIFF.all(premium, True))


if __name__ == "__main__":
    unittest.main()
