"""Tests for en642.py on synthetic data only (no evaluation date is opened)."""
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
import sqlite3
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import en642 as X  # noqa: E402
import est636 as E  # noqa: E402

OPEN = E.OPEN


def day(date="2025-07-24", level=22000.0, official=22003.0):
    bars = {m: (level + 1, level - 1, level) for m in range(E.PRE - 1, OPEN + 30)}
    return E.Day(date, bars, official)


def row(date, clock, official, **est):
    base = dict(date=date, year=date[:4], clock=clock, official=official, index=0.0, strike=0, qualifying=3,
                market=None, market3=None, market1=None, frozen=None, blend=None)
    base.update(est)
    return base


class Strikes(unittest.TestCase):
    def test_nearest_first_ties_to_lower(self):
        self.assertEqual(X.strikes_near(22123.4, 3), [22100, 22150, 22050])
        self.assertEqual(X.strikes_near(22125.0, 3), [22100, 22150, 22050])
        self.assertEqual(X.strikes_near(22150.0, 3), [22150, 22100, 22200])
        self.assertEqual(X.strikes_near(21999.9, 1), [22000])


class Parity(unittest.TestCase):
    last = OPEN + 19                      # the bar that started 15:19 is the latest at the 15:20 decision

    def book(self, **minutes):
        return {(22000, "CE"): minutes.get("ce", {}), (22000, "PE"): minutes.get("pe", {})}

    def test_value_is_strike_plus_call_minus_put(self):
        b = self.book(ce={self.last: 130.0}, pe={self.last: 20.0})
        self.assertEqual(X.parity(b, 22000, self.last, 2), 22110.0)

    def test_last_trade_up_to_two_minutes_old_is_used_the_latest_wins(self):
        b = self.book(ce={self.last - 1: 130.0, self.last: 131.0}, pe={self.last - 1: 20.0})
        self.assertEqual(X.parity(b, 22000, self.last, 2), 22000 + 131.0 - 20.0)

    def test_three_minutes_old_or_missing_leg_skips(self):
        b = self.book(ce={self.last: 130.0}, pe={self.last - 2: 20.0})
        self.assertIsNone(X.parity(b, 22000, self.last, 2))
        self.assertIsNone(X.parity(self.book(ce={self.last: 130.0}), 22000, self.last, 2))
        self.assertIsNone(X.parity({}, 22000, self.last, 2))

    def test_strict_variant_needs_the_last_minute_for_both_legs(self):
        b = self.book(ce={self.last: 130.0}, pe={self.last - 1: 20.0})
        self.assertIsNotNone(X.parity(b, 22000, self.last, 2))
        self.assertIsNone(X.parity(b, 22000, self.last, 1))

    def test_a_bar_that_starts_at_the_decision_is_never_seen(self):
        b = self.book(ce={self.last: 130.0, self.last + 1: 999.0}, pe={self.last: 20.0, self.last + 1: 1.0})
        self.assertEqual(X.parity(b, 22000, self.last, 2), 22110.0)
        est = X.market_estimates({k: dict(v) for k, v in b.items()}, 22000.0, 20)
        self.assertEqual(est["market"], 22110.0)


class Market(unittest.TestCase):
    def test_three_strike_median_needs_two_and_skips_stale(self):
        last = OPEN + 19
        book = {}
        for strike, c, p in ((22000, 100.0, 12.0), (22050, 70.0, 30.0), (22100, 45.0, 55.0)):
            book[(strike, "CE")] = {last: c}
            book[(strike, "PE")] = {last: p}
        est = X.market_estimates(book, 22040.0, 20)
        self.assertEqual(est["strike"], 22050)
        self.assertEqual(est["market"], 22050 + 70.0 - 30.0)
        self.assertEqual(est["market3"], sorted([22000 + 88.0, 22050 + 40.0, 22100 - 10.0])[1])
        self.assertEqual(est["qualifying"], 3)
        book[(22000, "PE")] = {last - 5: 12.0}                 # too old: that strike drops out
        book[(22100, "PE")] = {}
        est = X.market_estimates(book, 22040.0, 20)
        self.assertEqual(est["qualifying"], 1)
        self.assertIsNone(est["market3"])                      # only one strike qualifies
        self.assertEqual(est["market"], 22090.0)               # the nearest strike still does

    def test_nearest_strike_missing_skips_primary_only(self):
        last = OPEN + 14
        book = {}
        for strike in (22000, 22100):
            book[(strike, "CE")] = {last: 90.0}
            book[(strike, "PE")] = {last: 40.0}
        est = X.market_estimates(book, 22040.0, 15)            # 22050 has no rows
        self.assertEqual(est["strike"], 22050)
        self.assertIsNone(est["market"])
        self.assertEqual(est["qualifying"], 2)
        self.assertEqual(est["market3"], 22100.0)              # median of 22000+90-40 = 22050 and 22100+90-40 = 22150


class Means(unittest.TestCase):
    def test_blend_and_frozen_means_on_a_flat_day(self):
        d = day()
        model = E.Model(-2.0, 3.0, 1.0, {t: 1.0 for t in range(1, 29)})
        books = {d.date: {}}
        rows = X.rows_for(model, [d], books)
        self.assertEqual(len(rows), 4)
        for r in rows:
            w = r["clock"] / 30
            self.assertAlmostEqual(r["blend"], 22000.0 + 0 * w, places=9)       # a flat day: A = I
            self.assertAlmostEqual(r["frozen"], 22000.0 + w * -2.0, places=9)
            self.assertIsNone(r["market"])
            self.assertEqual(r["official"], 22003.0)


class Decision(unittest.TestCase):
    def rows(self, market, frozen, blend, n=40):
        out = []
        for i in range(n):
            for c in (20, 25):
                off = 22000.0
                out.append(row(f"2025-{i:03d}", c, off, market=off - market[c], frozen=off - frozen[c], blend=off - blend[c]))
        return out

    def test_close_when_the_market_is_at_or_below_both_of_ours_at_both_clocks(self):
        r = X.decide(self.rows({20: 2.0, 25: 1.0}, {20: 3.0, 25: 1.0}, {20: 2.0, 25: 4.0}))
        self.assertEqual(r["verdict"], "CLOSE")

    def test_lead_when_one_of_ours_beats_the_market_by_a_point_at_both_clocks(self):
        r = X.decide(self.rows({20: 3.0, 25: 2.0}, {20: 1.9, 25: 0.9}, {20: 5.0, 25: 5.0}))
        self.assertEqual(r["verdict"], "LEAD")
        self.assertEqual(r["lead_by"], ["frozen"])

    def test_exactly_one_point_counts(self):
        r = X.decide(self.rows({20: 3.0, 25: 2.0}, {20: 2.0, 25: 1.0}, {20: 5.0, 25: 5.0}))
        self.assertEqual(r["verdict"], "LEAD")

    def test_unclear_when_one_clock_only_or_mixed(self):
        r = X.decide(self.rows({20: 3.0, 25: 2.0}, {20: 1.0, 25: 1.8}, {20: 5.0, 25: 5.0}))
        self.assertEqual(r["verdict"], "UNCLEAR")
        r = X.decide(self.rows({20: 3.0, 25: 2.0}, {20: 4.0, 25: 1.0}, {20: 5.0, 25: 5.0}))   # market ahead at 15:20 only
        self.assertEqual(r["verdict"], "UNCLEAR")

    def test_too_few_common_dates_is_unclear(self):
        r = X.decide(self.rows({20: 1.0, 25: 1.0}, {20: 9.0, 25: 9.0}, {20: 9.0, 25: 9.0}, n=X.MIN_DATES - 1))
        self.assertEqual(r["verdict"], "UNCLEAR")

    def test_ours_is_compared_on_the_dates_the_market_exists(self):
        rows = self.rows({20: 2.0, 25: 2.0}, {20: 3.0, 25: 3.0}, {20: 3.0, 25: 3.0})
        for r in rows[:20]:                                    # the market misses 10 dates; ours would be huge there
            r["market"] = None
            r["frozen"] = r["official"] - 100.0
        out = X.decide(rows)
        self.assertEqual(out["verdict"], "CLOSE")
        self.assertEqual(out["common_dates"], {20: 30, 25: 30})

    def test_bootstrap_is_seeded_and_report_runs(self):
        rows = self.rows({20: 2.0, 25: 1.0}, {20: 3.0, 25: 1.0}, {20: 2.0, 25: 4.0}, n=35)
        rep1, rep2 = X.report(rows), X.report(rows)
        self.assertEqual(rep1["bootstrap_market_minus_ours"], rep2["bootstrap_market_minus_ours"])
        self.assertEqual(rep1["decision"]["verdict"], "CLOSE")
        self.assertEqual(rep1["per_clock"]["15:20"]["common_dates_with_market"]["market"]["rms"], 2.0)


class Loader(unittest.TestCase):
    def test_book_has_only_the_expiring_contracts_of_the_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s.sqlite"
            with closing(sqlite3.connect(path)) as db:
                db.execute("CREATE TABLE candles (kind TEXT, underlying TEXT, expiry TEXT, strike REAL, opt TEXT, interval TEXT, "
                           "datetime TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL)")
                rows = [
                    ("option", "NIFTY", "2025-07-24", 25000.0, "CE", "1minute", "2025-07-24 15:19:00", 1, 1, 1, 61.0, 10),
                    ("option", "NIFTY", "2025-07-24", 25000.0, "PE", "1minute", "2025-07-24 15:18:00", 1, 1, 1, 7.5, 10),
                    ("option", "NIFTY", "2025-07-31", 25000.0, "CE", "1minute", "2025-07-24 15:19:00", 1, 1, 1, 999.0, 10),
                    ("option", "NIFTY", "2025-07-24", 25000.0, "CE", "1minute", "2025-07-23 15:19:00", 1, 1, 1, 888.0, 10),
                    ("index", "NIFTY", "", 0.0, "", "1minute", "2025-07-24 15:19:00", 1, 1, 1, 25000.0, 0)]
                db.executemany("INSERT INTO candles VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", rows)
                db.commit()
            spec = SimpleNamespace(database=SimpleNamespace(path=path))
            with mock.patch.object(X.D, "session", return_value=spec):
                book = X.load_book("2025-07-24")
            self.assertEqual(book, {(25000, "CE"): {OPEN + 19: 61.0}, (25000, "PE"): {OPEN + 18: 7.5}})


if __name__ == "__main__":
    unittest.main()
