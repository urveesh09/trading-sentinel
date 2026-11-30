"""Synthetic tests for EN647's stale-future count and recommendation."""
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import en647 as X  # noqa: E402


class Stale(unittest.TestCase):
    def test_missing_zero_or_empty_is_stale(self):
        self.assertTrue(X.is_stale(None))
        self.assertTrue(X.is_stale((81000.0, 0.0)))
        self.assertTrue(X.is_stale((81000.0, None)))
        self.assertTrue(X.is_stale((0.0, 5.0)))
        self.assertFalse(X.is_stale((81000.0, 20.0)))


class Recommendation(unittest.TestCase):
    def test_exactly_one_in_five_is_not_more_than_one_in_five(self):
        flags = [True] * 4 + [False] * 16
        self.assertEqual(X.recommend(flags, 1000)["recommendation"], "KEEP_SENSEX_WITH_CAVEAT")

    def test_more_than_one_in_five_drops_sensex(self):
        flags = [True] * 5 + [False] * 15
        r = X.recommend(flags, 1000)
        self.assertEqual(r["recommendation"], "NIFTY_ONLY")
        self.assertIn("one cue in five", r["reasons"][0])

    def test_a_non_positive_prompt_book_drops_sensex(self):
        self.assertEqual(X.recommend([False] * 20, 0)["recommendation"], "NIFTY_ONLY")
        self.assertEqual(X.recommend([False] * 20, -295_700)["recommendation"], "NIFTY_ONLY")

    def test_both_reasons_listed(self):
        self.assertEqual(len(X.recommend([True] * 20, -1)["reasons"]), 2)


if __name__ == "__main__":
    unittest.main()
