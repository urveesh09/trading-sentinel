"""EN575: synthetic checks of the direction estimand, its labels and the second calculation.

    python -B test_estimand575.py
"""
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]), str(HERE)]

import recompute575  # noqa: E402
from estimand import (CLOCKS, Day, directional, excess, move, placebo, pullback,  # noqa: E402
                      reference_start, summary)
from score575 import IndexDay, decide, parity_versus_cash  # noqa: E402

T = 13 * 3600 + 600                     # 13:10:00, on a minute boundary


def minutes(slope=1.0):
    return {start: 100.0 + slope * (start - 46800) / 60 for start in range(12 * 3600 + 49 * 60, 15 * 3600 + 15 * 60, 60)}


def probe(returned, side=-1, day=1, atr=2.0):
    return {"break": returned - 5, "side": side, "returned": returned, "day_direction": day,
            "counter_day": side != day, "atr": atr, "edge": 0, "setup": 0, "end": "return"}


def full_day(date="2024-01-04", probes=None):
    series = {e: 101.0 + (e % 7) * 0.05 for e in range(33300, 15 * 3600 + 1)}
    return Day(date, series, 100.0, 1, minutes(), [probe(T + 3)] if probes is None else probes)


def empty_day(date="2024-07-11"):
    """U exists only in the morning, as on the truncated source date."""
    series = {e: 101.0 for e in range(33300, 41300)}
    return Day(date, series, 100.0, 1, minutes(), [])


class Moves(unittest.TestCase):
    def test_reference_is_the_first_bar_ending_at_or_after_the_cue(self):
        self.assertEqual((reference_start(T), reference_start(T + 1), reference_start(T + 59),
                          reference_start(T + 60)), (T - 60, T, T, T))
        self.assertEqual(move(minutes(), T + 1), 8.0)          # eight one-point minutes
        gap = minutes()
        del gap[T + 480]
        self.assertIsNone(move(gap, T + 1))

    def test_recompute_uses_the_same_reference(self):
        closes = minutes()
        for clock in (T, T + 1, T + 59, T + 60, 46801, 53999):
            self.assertEqual(recompute575.change(closes, clock), move(closes, clock))

    def test_scale_is_the_upper_median_of_all_returns(self):
        day = full_day(probes=[probe(T, atr=a) for a in (4.0, 1.0, 3.0, 2.0)])
        self.assertEqual(day.scale, 3.0)

    def test_top_two_are_removed(self):
        self.assertEqual(summary([5, 1, 9, 2, 3])["without_top2"], 2.0)


class EmptyDate(unittest.TestCase):
    def test_a_date_without_afternoon_u_adds_nothing_and_does_not_fail(self):
        days = [full_day(), full_day("2024-01-18", [probe(T + 100)]), full_day("2024-02-01", [probe(T + 200)])]
        self.assertIsNone(empty_day().null_mean())
        self.assertEqual(pullback([empty_day()]), ({}, []))
        self.assertEqual(excess([empty_day()], Day.counter), {})
        alone = directional(days, 50)
        mixed = directional(days + [empty_day()], 50)
        self.assertEqual(alone["primary"], mixed["primary"])
        self.assertEqual(alone["placebo"], mixed["placebo"])
        self.assertEqual(alone["pullback"], mixed["pullback"])

    def test_second_calculation_accepts_the_empty_date(self):
        day = empty_day()
        row = recompute575.one_date(day.opening, day.minutes, day.series)
        self.assertEqual((row["probes"], row["x"], row["pullback_x"], row["null"]), ([], None, None, None))


class Labels(unittest.TestCase):
    def test_decision_precedence(self):
        self.assertEqual(decide(0.0, 0.001, 1.0, 1.0), "FALSIFIED")
        self.assertEqual(decide(-0.1, 0.001, 1.0, -1.0), "FALSIFIED")
        self.assertEqual(decide(0.4, 0.001, 0.2, 0.0), "PULLBACK_ONLY")
        self.assertEqual(decide(0.4, 0.05, 0.2, 0.1), "TRANSFERRED")
        self.assertEqual(decide(0.4, 0.051, 0.2, 0.1), "SIGN_ONLY")
        self.assertEqual(decide(0.4, 0.001, 0.0, 0.1), "SIGN_ONLY")

    def test_index_direction_uses_the_last_completed_minute(self):
        day = full_day()
        other = IndexDay(day.date, day.series, 100.0, 1, {T - 120: 99.0, T - 60: 101.0}, day.probes)
        self.assertEqual((other.direction(T), other.direction(T + 1), other.direction(T + 60)), (-1, 1, 1))
        self.assertGreater(parity_versus_cash([day, empty_day()])["cue_direction_agreement"]["cues"], 0)


class Shuffle(unittest.TestCase):
    def test_placebo_is_repeatable_and_bounded(self):
        days = [full_day(), full_day("2024-01-18", [probe(T + 100)])]
        first, second = placebo(days, 200, 0.0), placebo(list(reversed(days)), 200, 0.0)
        self.assertEqual(first, second)
        self.assertTrue(0 < first["p_one_sided"] <= 1)
        self.assertEqual(len(CLOCKS), 7199)


if __name__ == "__main__":
    unittest.main()
