"""Synthetic tests for EN582. No market data is read.

    python -B -m unittest test_582    (from this folder)
"""
from pathlib import Path
from random import Random
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]), str(HERE.parent / "2026-11-28-expiry-en574"), str(HERE)]

import recompute582  # noqa: E402
import score582  # noqa: E402
import stamp582  # noqa: E402
from cpf import EXACT, IEEE, run_series  # noqa: E402


def one_second_rows(first, count):
    return {first + i: (100.0 + i, 101.0 + i, 99.0 + i, 100.5 + i) for i in range(count)}


class StampA(unittest.TestCase):
    def test_a_complete_minute_matches_only_under_the_start_reading(self):
        seconds = one_second_rows(36000, 120)
        minutes = {36060: (160.0, 220.0, 159.0, 219.5)}
        self.assertEqual(stamp582.tally(seconds, minutes),
                         {"stamp_is_start": [1, 1], "stamp_is_end": [1, 0]})

    def test_a_minute_missing_one_second_is_not_compared(self):
        seconds = one_second_rows(36000, 60)
        del seconds[36031]
        self.assertIsNone(stamp582.built(seconds, 36000))
        self.assertEqual(stamp582.tally(seconds, {36000: (100.0, 160.0, 99.0, 159.5)})["stamp_is_start"], [0, 0])
        self.assertEqual(stamp582.incomplete(seconds, {})["incomplete"], 1)

    def test_one_price_off_by_more_than_the_tolerance_is_unequal(self):
        seconds = one_second_rows(36000, 60)
        for delta, equal in ((1e-10, 1), (1e-8, 0)):
            bar = (100.0, 160.0, 99.0 + delta, 159.5)
            self.assertEqual(stamp582.tally(seconds, {36000: bar})["stamp_is_start"], [1, equal])

    def test_floors_and_thresholds(self):
        decide = stamp582.decide
        self.assertEqual(decide([299, 299], [510, 0]), "STAMP_UNAVAILABLE")
        self.assertEqual(decide([510, 510], [299, 0]), "STAMP_UNAVAILABLE")
        self.assertEqual(decide([510, 510], [510, 25]), "PASS")
        self.assertEqual(decide([510, 509], [510, 0]), "FAIL")        # one miss in 510 is below 99.9%
        self.assertEqual(decide([510, 510], [510, 26]), "FAIL")       # 5.1% under the end reading
        self.assertEqual(decide([1000, 999], [1000, 50]), "PASS")


class Rules(unittest.TestCase):
    def test_the_verdict_needs_both_readings(self):
        self.assertEqual(score582.verdict("TRANSFERRED", "TRANSFERRED"), "SENSEX_PASS")
        for pair in (("TRANSFERRED", "SIGN_ONLY"), ("SIGN_ONLY", "TRANSFERRED")):
            self.assertEqual(score582.verdict(*pair), "ARITHMETIC_DISAGREEMENT")
        for label in ("FALSIFIED", "PULLBACK_ONLY", "SIGN_ONLY"):
            self.assertEqual(score582.verdict(label, "SIGN_ONLY"), label)

    def test_both_label_implementations_agree_on_the_edges(self):
        for T, p, without, matched, label in (
                (0.0, 0.01, 0.1, 0.1, "FALSIFIED"), (0.1, 0.01, 0.1, 0.0, "PULLBACK_ONLY"),
                (0.1, 0.05, 0.1, 0.1, "TRANSFERRED"), (0.1, 0.0501, 0.1, 0.1, "SIGN_ONLY"),
                (0.1, 0.01, 0.0, 0.1, "SIGN_ONLY")):
            values = dict(T=T, p_one_sided=p, T_without_top2=without, T_pb=matched)
            self.assertEqual(score582.label_of(values), label)
            self.assertEqual(recompute582.label_of(values), label)
        self.assertEqual(recompute582.combine("TRANSFERRED", "SIGN_ONLY"), "ARITHMETIC_DISAGREEMENT")
        self.assertEqual(recompute582.combine("TRANSFERRED", "TRANSFERRED"), "SENSEX_PASS")


def walk(seed):
    """A coarse random walk in whole paise with gaps, so exact edge ties are common."""
    random, value, series = Random(seed), 8_000_000, {}
    for end in range(12 * 3600 + 45 * 60, 15 * 3600):
        value += random.choice((-50, -25, -5, 0, 0, 5, 25, 50))
        if random.random() > 0.04:
            series[end] = value
    return series


def tester_rows(probes):
    return [[p["break"], p["side"], p["returned"], p["day_direction"]] for p in probes]


class ProbeSources(unittest.TestCase):
    """The scorer's source and the second calculation's source, on the same synthetic series."""

    def check(self, arithmetic, reading):
        floor = recompute582.READINGS[reading]["floor"]
        found = returned = 0
        for seed in range(40):
            series = walk(seed)
            if arithmetic == IEEE:
                series = {end: 80000.0 + (value - 8_000_000) / 100 for end, value in series.items()}
                opening = 80000.0
            else:
                opening = 8_000_000
            mine = [[p["at"], p["side"], p["ret"], p["day"]]
                    for p in recompute582.probes_of(series, opening, floor)]
            self.assertEqual(tester_rows(run_series(series, opening, arithmetic)), mine, seed)
            found += len(mine)
            returned += sum(row[2] is not None for row in mine)
        self.assertGreater(found, 100)
        self.assertGreater(returned, 50)

    def test_exact_paise(self):
        self.check(EXACT, "exact_paise")

    def test_ieee_doubles(self):
        self.check(IEEE, "ieee_double")


if __name__ == "__main__":
    unittest.main()
