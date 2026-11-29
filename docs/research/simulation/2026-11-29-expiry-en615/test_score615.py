"""Synthetic minute tapes for the EN615 yardstick. No retained input is opened."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
import unittest

import score615 as E
import causal615 as C
from docs.research.simulation.expiry_replay.bars import BarSession, BarTape, BarView
from docs.research.simulation.expiry_replay.evidence import Calendar, File, Tariff
from docs.research.simulation.expiry_replay.workflow import RESEARCH, digest

DAY = "2026-11-05"   # the engine fixtures' date; all rows here are synthetic
CAL = Calendar(556, 914, 780 * 60, 900 * 60, 912 * 60, 914 * 60)
TARIFF = Tariff(2360, .0004, .0009, 20, "synthetic")
STRIKES = (79800, 79900, 80000, 80100, 80200)
CUE = 800 * 60   # 13:20


def stamp(second):
    return f"{DAY} {second // 3600:02d}:{second % 3600 // 60:02d}:00"


def fixture(path, spot=80030, price=lambda s, k, t: 100.0, skip=lambda s, k, t: False,
            volume=lambda s, k, t: 50):
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("CREATE TABLE candles(kind TEXT, underlying TEXT, expiry TEXT, strike REAL, opt TEXT,"
                     " interval TEXT, datetime TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL)")
        rows = []
        for second in range(555 * 60, 930 * 60, 60):
            if not skip(second, 0, "index"):
                rows.append(("index", "SENSEX", "", 0, "", "1minute", stamp(second), spot, spot, spot, spot, 1))
            for strike in STRIKES:
                for kind in ("CE", "PE"):
                    if skip(second, strike, kind):
                        continue
                    value = price(second, strike, kind)
                    rows.append(("option", "SENSEX", DAY, strike, kind, "1minute", stamp(second), value, value,
                                 value, value, volume(second, strike, kind)))
        conn.executemany("INSERT INTO candles VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    return BarSession(DAY, "SENSEX", 20, 5, "synthetic fixture", 60, 0, None, CAL, TARIFF,
                      File(path, digest(path)))


class Fixture(unittest.TestCase):
    def tape(self, **kwargs):
        folder = TemporaryDirectory(dir=RESEARCH)
        self.addCleanup(folder.cleanup)
        return BarTape(fixture(Path(folder.name) / "bars.sqlite", **kwargs))

    def pick(self, tape, clock, side, offset):
        intent = E.random_intent(BarView(tape, clock, 60, True), side, offset, 100, tape.spec.tariff)
        if intent is None:
            return None
        meta = tape.options[intent.token]
        return meta["strike"], meta["type"], intent.limit


class Contract(Fixture):
    def test_moneyness_is_kept_on_either_side(self):
        tape = self.tape()
        self.assertEqual(self.pick(tape, CUE, 1, 1), (80100, "CE", 10800))
        self.assertEqual(self.pick(tape, CUE, -1, 1), (79900, "PE", 10800))
        self.assertEqual(self.pick(tape, CUE, 1, -1), (79900, "CE", 10800))
        intent = E.random_intent(BarView(tape, CUE, 60, True), -1, 2, 100, tape.spec.tariff)
        self.assertEqual(E.moneyness(tape, intent, CUE, -1, 100), 2)

    def test_needs_fresh_traded_bars_a_listed_strike_and_the_allowance(self):
        last = CUE - 60
        for kwargs in (dict(skip=lambda s, k, t: s == last and t == "index"),
                       dict(skip=lambda s, k, t: s == last and k == 80100 and t == "CE"),
                       dict(volume=lambda s, k, t: 0 if s == last else 5),
                       dict(price=lambda s, k, t: 480.0)):
            self.assertIsNone(self.pick(self.tape(**kwargs), CUE, 1, 1))
        self.assertIsNone(self.pick(self.tape(), CUE, 1, 5))

    def test_half_hour_buckets(self):
        self.assertEqual((E.half_hour(809 * 60)[0], E.half_hour(809 * 60)[-1]), (780 * 60, 809 * 60))
        self.assertEqual((E.half_hour(899 * 60)[0], E.half_hour(899 * 60)[-1]), (870 * 60, 899 * 60))
        self.assertEqual(len(E.half_hour(810 * 60)), 30)


class Purchase(Fixture):
    def enter(self, tape):
        return E.null_enter(tape, 1, 1, 100)

    def test_isolated_buys_this_cue_only_and_prices_it(self):
        tape = self.tape()
        row = E.isolated(tape, self.enter(tape), CUE, 1)
        buy, sale = 10005 * 20, 9995 * 20
        expected = sale - tape.spec.tariff.all(sale, False) - buy - tape.spec.tariff.all(buy, True)
        self.assertEqual((row["net"], row["entry"], row["exit"], row["reason"]),
                         (expected, CUE, CUE + 480, "H480"))
        twenty = E.isolated(tape, self.enter(tape), CUE, 20)
        self.assertEqual(twenty["premium"] - row["premium"], 19 * 5 * 20)

    def test_horizons_move_only_the_time_exit(self):
        tape = self.tape(price=lambda s, k, t: 160.0 if s >= CUE + 60 else 100.0)
        standard = E.isolated(tape, self.enter(tape), CUE, 1)
        self.assertEqual((standard["reason"], standard["exit"]), ("NET_TARGET", CUE + 120))
        three = E.horizon_sale(tape, self.enter(tape), CUE, 1, 180)
        close = E.horizon_sale(tape, self.enter(tape), CUE, 1, 10 ** 6)
        self.assertEqual((three["reason"], close["reason"]), ("H180", "FLAT"))
        self.assertEqual(three["premium"], standard["premium"])
        self.assertEqual(three["net"], close["net"])

    def test_a_cue_outside_the_window_is_not_bought(self):
        tape = self.tape()
        self.assertIsNone(E.intent_at(tape, self.enter(tape), 779 * 60))
        self.assertEqual(E.isolated(tape, self.enter(tape), 900 * 60, 1),
                         dict(attempted=False, filled=False, net=None))


class Statistics(unittest.TestCase):
    def test_edge_uses_pairs_and_date_sums(self):
        row = E.edge([("2025-01-02", 10, -2), ("2025-01-02", 0, 4), ("2026-01-01", 5, 5)])
        self.assertEqual((row["pairs"], row["dates"]), (3, 2))
        self.assertAlmostEqual(row["edge_per_pair"], 4 / 3)
        self.assertAlmostEqual(row["t"], 1.0)
        self.assertEqual(row["by_year"]["2026"]["edge_per_pair"], 0)

    def test_draws_repeat_and_skip_an_empty_side(self):
        eligible = [{1: [60, 120], -1: []}, {1: [180], -1: [240]}]
        first, second = E.draw(eligible, 200), E.draw(eligible, 200)
        self.assertEqual(first, second)
        sides = [r[0] for r in first]
        self.assertTrue(any(x is None for x in sides))
        self.assertTrue(all(x is None or x[1] == 1 for x in sides))
        self.assertEqual({r[1][2] for r in first}, {180, 240})

    def test_above_null_needs_the_tail_and_both_years(self):
        replicates = [dict(net=n, fills=1, skipped=0, by_year={"2025": n, "2026": 0}) for n in range(100)]
        above = E.null_summary(replicates, 1000, {"2025": 999, "2026": 1})
        one_year = E.null_summary(replicates, 1000, {"2025": 1000, "2026": 0})
        weak = E.null_summary(replicates, 90, {"2025": 80, "2026": 10})
        self.assertEqual((above["verdict"], one_year["verdict"], weak["verdict"]),
                         ("ABOVE_NULL", "NOT_ABOVE_NULL", "NOT_ABOVE_NULL"))


class Causal(Fixture):
    def test_later_rows_change_nothing_and_the_signal_bar_does(self):
        tape = self.tape()
        before = self.pick(tape, CUE, 1, 1)
        cut = C.altered(tape, lambda t, b: None if b.start >= CUE else b)
        self.assertEqual(self.pick(cut, CUE, 1, 1), before)
        self.assertIsNone(self.pick(cut, CUE + 60, 1, 1))
        moved = C.altered(tape, lambda t, b: type(b)(b.start, b.end, 50, 50, 50, 50, 5)
                          if b.start == CUE - 60 and tape.meta[t]["type"] != "index" else b)
        self.assertEqual(self.pick(moved, CUE, 1, 1)[2], 5400)
        self.assertEqual(self.pick(tape, CUE, 1, 1), before)


if __name__ == "__main__":
    unittest.main()
