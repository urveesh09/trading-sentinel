"""Synthetic tests for EN644 rules and the B2 wrapper. No real price or evaluation date is read."""
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import en644 as X  # noqa: E402


class Routing(unittest.TestCase):
    def test_index_dip_passes(self):
        v = [-1.0] * 24 + [1.0] * 16                       # 60% negative, median negative
        self.assertEqual(X.route(v)["verdict"], "INDEX_DIP")

    def test_option_only_fails_the_gate(self):
        v = [-1.0] * 21 + [1.0] * 19                       # 52.5% < 55%
        self.assertEqual(X.route(v)["verdict"], "OPTION_ONLY")

    def test_boundaries(self):
        self.assertEqual(X.route([-1.0] * 11 + [1.0] * 9)["verdict"], "MIXED")        # exactly 55% is not "under 55%"
        self.assertEqual(X.route([-1.0] * 23 + [1.0] * 17)["verdict"], "MIXED")       # 57.5% sits in the band
        self.assertEqual(X.route([-1.0] * 3 + [1.0] * 2)["verdict"], "INDEX_DIP")     # exactly 60%, median negative

    def test_median_condition_never_changes_the_verdict(self):
        # 60% or more strictly negative values force a negative median, so the plan's second condition is implied.
        rng = np.random.default_rng(1)
        for _ in range(200):
            v = list(rng.normal(0, 3, 40) - rng.uniform(0, 1.5))
            r = X.route(v)
            if r["share_negative"] >= 0.60:
                self.assertLess(r["median"], 0)
                self.assertEqual(r["verdict"], "INDEX_DIP")

    def test_mostly_flat_values_are_not_a_dip(self):
        v = [-0.5] * 3 + [0.0] * 7                          # zero is not a retrace: 30% negative
        self.assertEqual(X.route(v)["verdict"], "OPTION_ONLY")

    def test_empty_is_mixed(self):
        self.assertEqual(X.route([])["verdict"], "MIXED")


class DecayAndSize(unittest.TestCase):
    def test_decay_only_passes_and_fails(self):
        self.assertTrue(X.decay_only([30.0, 10.0], [0.0, 1.0]))                 # 20 <= 0.5 + 23.6
        self.assertFalse(X.decay_only([30.0, 20.0], [0.0, 1.0]))                # 25 > 24.1
        self.assertFalse(X.decay_only([60.0, 50.0], [0.0, 1.0]))
        self.assertTrue(X.decay_only([23.6], [0.0]))                            # equality counts as decay only
        self.assertIsNone(X.decay_only([], [1.0]))

    def test_useful_size_from_slope(self):
        units = [75] * 6
        points = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        y = [0.3 * p * 75 + 2.0 for p in points]                                 # slope 0.3, intercept 2
        r = X.useful_size(points, y, units, [24000.0] * 6)
        self.assertAlmostEqual(r["slope"], 0.3, places=9)
        self.assertAlmostEqual(r["points"], 23.6 / (0.3 * 75), places=9)
        self.assertAlmostEqual(r["raw_bp"], r["points"] / 24000 * 1e4, places=9)
        self.assertEqual(r["bp"], max(r["raw_bp"], 0.5))

    def test_floor_when_slope_not_positive_or_too_few(self):
        for pts, ys in (([1, 2, 3], [5.0, 5.0, 5.0]), ([1, 2, 3], [9.0, 5.0, 1.0]), ([1], [3.0])):
            r = X.useful_size(pts, ys, [75] * len(pts), [24000.0] * len(pts))
            self.assertEqual(r["bp"], 0.5)
            self.assertTrue(r["floor_used"])

    def test_steep_slope_floors_and_warns(self):
        pts = [1.0, 2.0, 3.0, 4.0]
        r = X.useful_size(pts, [3.0 * p * 75 for p in pts], [75] * 4, [24000.0] * 4)
        self.assertEqual(r["bp"], 0.5)
        self.assertTrue(r["warning_slope_above_one"])

    def test_d_measures_sign(self):
        up = X.d_measures(1, 100.0, 99.0, 98.0)                                   # a call cue, index fell back
        self.assertAlmostEqual(up["d1"], -100.0)
        down = X.d_measures(-1, 100.0, 99.0, 98.0)                                # a put cue, index kept falling
        self.assertAlmostEqual(down["d1"], 100.0)


def order(side, key, decision, premium, units=75, token=7, proxy_open=None, fees=2400):
    return dict(side=side, key=key, decision=decision, premium=premium, units=units, token=token, fees=fees,
                proxy_open=decision if proxy_open is None else proxy_open)


class Matching(unittest.TestCase):
    def test_shift_maps_late_buy_to_its_cue(self):
        book = dict(orders=[order("BUY", "1", 49_800, 1000), order("SELL", "1", 50_000, 1200)])
        self.assertEqual(list(X.lane_trades(book, 60)), [49_740])
        self.assertEqual(list(X.lane_trades(book, 0)), [49_800])

    def test_compare_needs_same_contract_and_signs_the_dip(self):
        a = X.lane_trades(dict(orders=[order("BUY", "1", 100, 150_000, token=7)]), 0)
        cheaper = X.lane_trades(dict(orders=[order("BUY", "1", 100, 135_000, token=7, proxy_open=160)]), 0)
        other = X.lane_trades(dict(orders=[order("BUY", "1", 100, 135_000, token=8, proxy_open=160)]), 0)
        got = X.compare(a, cheaper, 5)
        self.assertAlmostEqual(got[100]["ticks"], 200 / 5)                              # 200 paise a unit = 40 ticks
        self.assertAlmostEqual(got[100]["rupees_per_lot"], 150.0)                       # 200 paise x 75 / 100
        self.assertEqual(X.compare(a, other, 5), {})

    def test_baseline_clocks_are_distinct_in_window_and_seeded(self):
        a, b = X.draw_clocks(np.random.default_rng(644)), X.draw_clocks(np.random.default_rng(644))
        self.assertEqual(a, b)
        self.assertEqual(len(set(a)), 20)
        self.assertTrue(all(13 * 3600 <= c <= 14 * 3600 + 57 * 60 and c % 60 == 0 for c in a))


class FakeView:
    """The few things B.choose and the B2 wrapper read from a bar view."""
    def __init__(self, clock, bars, tick=5):
        self.clock, self.tick, self._bars, self.spot = clock, tick, bars, "spot"
        self.options = {1: dict(strike=24050.0, type="CE"), 2: dict(strike=24100.0, type="CE")}

    def latest(self, token):
        return self._bars.get(token)


def bar(end, close, volume=10):
    return SimpleNamespace(end=end, close=close, volume=volume)


class LateLane(unittest.TestCase):
    def setUp(self):
        import benchmark as B
        from docs.research.simulation.expiry_replay.engine import Intent, reserve
        from docs.research.simulation.expiry_replay.evidence import Tariff
        self.B, self.Intent, self.reserve = B, Intent, reserve
        self.tape = SimpleNamespace(spec=SimpleNamespace(tariff=Tariff(2360, .00045, .00142, 75, "fixture")))

    def policy(self, cues):
        return X.late_policy(self.tape, "E03.2_RAW", cues, self.B, self.Intent, self.reserve)

    def views(self, t):
        at_t = FakeView(t, {"spot": bar(t, 24000.0), 1: bar(t, 40.0), 2: bar(t, 60.0)})
        later = FakeView(t + 60, {"spot": bar(t + 60, 23990.0), 1: bar(t + 60, 35.0), 2: bar(t + 60, 55.0)})
        return at_t, later

    def test_nothing_at_the_cue_then_the_same_contract_with_a_fresh_limit(self):
        enter = self.policy([(50_000, 1)])
        at_t, later = self.views(50_000)
        self.assertIsNone(enter(at_t))
        intent = enter(later)
        self.assertEqual(intent.token, 1)                                    # nearest out-of-the-money, as at the cue
        self.assertEqual(intent.limit, 3780)                                 # 35.00 rupees = 3500 paise, +8% = 3780
        self.assertIsNone(enter(FakeView(50_120, {"spot": bar(50_120, 24000.0)})))   # nothing waits any more

    def test_stale_quote_is_refused_not_chased(self):
        enter = self.policy([(50_000, 1)])
        at_t, later = self.views(50_000)
        enter(at_t)
        later._bars[1] = bar(50_000, 35.0)                                   # the contract did not trade in the last minute
        self.assertIsNone(enter(later))
        enter2 = self.policy([(50_000, 1)])
        enter2(at_t)
        later._bars[1] = bar(50_060, 35.0, volume=0)
        self.assertIsNone(enter2(later))

    def test_no_cue_no_order(self):
        enter = self.policy([])
        at_t, later = self.views(50_000)
        self.assertIsNone(enter(at_t))
        self.assertIsNone(enter(later))

    def test_back_to_back_cues_wait_in_turn(self):
        enter = self.policy([(50_000, 1), (50_060, 1)])
        at_t, later = self.views(50_000)
        self.assertIsNone(enter(at_t))
        first = enter(later)                                                 # serves the first cue at T+60
        self.assertIsNotNone(first)
        third = FakeView(50_120, {"spot": bar(50_120, 24000.0), 1: bar(50_120, 33.0), 2: bar(50_120, 50.0)})
        self.assertIsNotNone(enter(third))                                   # the second cue waits until T+120


if __name__ == "__main__":
    unittest.main()
