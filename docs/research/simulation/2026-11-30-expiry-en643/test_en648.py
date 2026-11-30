"""Tests for EN648's reader, bars, cue rebuild, contract pick, ask measures, baseline and judgement.

Everything runs on an invented recorder day (synth648.py): no real forward date, no Nov 16-17 export, no provider.
"""
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import en648 as X  # noqa: E402
import synth648 as S  # noqa: E402

ASK_PATH = [(10, 11.9), (40, 11.0), (100, 11.2)]          # cue ask 12.0, 11.0 at +60 s, 11.2 at +120 s


def day(root, **kw):
    folder = S.build_day(root, **kw)
    return X.load_day(folder, S.DAY)


class Reader(unittest.TestCase):
    def test_reader_matches_the_recorders_own_read_chunk(self):
        with tempfile.TemporaryDirectory() as root:
            folder = S.build_day(root)
            chunk = next(folder.glob("chunk-*.bin.xz"))
            wanted = {S.INDEX_TOKEN, S.FUT_TOKEN}
            mine = X.read_rows(chunk, wanted)
            theirs = [r for r in X.TR.read_chunk(chunk) if r["token"] in wanted]
            self.assertEqual(len(mine), len(theirs))
            self.assertEqual([r["recv_ns"] for r in mine], [r["recv_ns"] for r in theirs])
            self.assertEqual([r["ltp"] for r in mine], [r["ltp"] for r in theirs])

    def test_receipt_time_is_ist_seconds_of_day(self):
        self.assertAlmostEqual(X.seconds_of_day(S.ns(13 * 3600 + 40 * 60 + 5.5)), 13 * 3600 + 40 * 60 + 5.5, places=3)

    def test_tokens_are_the_nearest_future_and_that_days_options(self):
        with tempfile.TemporaryDirectory() as root:
            d = day(root)
            self.assertEqual(d["future"], S.FUT_TOKEN)
            self.assertEqual(len(d["options"]), 8)
            self.assertTrue(all(m["expiry"] == S.DAY for m in d["options"].values()))


class Bars(unittest.TestCase):
    def test_ohlc_by_receipt_and_carry_forward(self):
        rows = [dict(sec=100 * 60 + 5, ltp=10.0), dict(sec=100 * 60 + 20, ltp=12.0), dict(sec=100 * 60 + 40, ltp=9.0),
                dict(sec=100 * 60 + 59.9, ltp=11.0), dict(sec=102 * 60 + 10, ltp=13.0)]
        bars = X.minute_bars(rows, 100 * 60, 102 * 60)
        self.assertEqual(bars[100 * 60], (10.0, 12.0, 9.0, 11.0, 4))
        self.assertEqual(bars[101 * 60], (11.0, 11.0, 11.0, 11.0, 0))                 # no tick: carried flat and flagged
        self.assertEqual(bars[102 * 60][3], 13.0)

    def test_a_tick_before_the_first_minute_seeds_the_carry(self):
        rows = [dict(sec=100 * 60 - 30, ltp=7.0), dict(sec=100 * 60 - 5, ltp=8.0)]
        self.assertEqual(X.minute_bars(rows, 100 * 60, 100 * 60)[100 * 60], (8.0, 8.0, 8.0, 8.0, 0))


class Cues(unittest.TestCase):
    def test_signal_fires_once_at_the_designed_minute_and_the_continuation_is_not_counted(self):
        with tempfile.TemporaryDirectory() as root:
            d = day(root)
            ib = X.minute_bars(d["series"][d["index"]], 12 * 3600 + 47 * 60, X.LAST_MINUTE)
            fb = X.minute_bars(d["series"][d["future"]], 12 * 3600 + 47 * 60, X.LAST_MINUTE)
            cues = X.find_cues(ib, fb)
            self.assertEqual(cues[0]["clock"], S.CUE)
            self.assertEqual(cues[0]["reading"].direction, 1)
            self.assertTrue(cues[0]["counted"])
            self.assertTrue(all(not c["counted"] for c in cues[1:] if c["clock"] - S.CUE < 8 * 60))
            self.assertFalse(any(c["clock"] < S.CUE for c in cues))

    def test_cadence_with_a_stub_signal(self):
        marks = {13 * 3600 + 5 * 60, 13 * 3600 + 10 * 60, 13 * 3600 + 13 * 60, 13 * 3600 + 30 * 60}
        stub = X.E.Reading(1, 24000.0, 10.0, 800, .8)
        original, X.E.signal = X.E.signal, lambda bars: stub if int(bars[-1]["end"][11:13]) * 3600 + int(bars[-1]["end"][14:16]) * 60 in marks else None
        try:
            flat = {s: (100.0, 101.0, 99.0, 100.0, 3) for s in range(12 * 3600 + 47 * 60, 15 * 3600, 60)}
            cues = X.find_cues(flat, flat)
        finally:
            X.E.signal = original
        self.assertEqual([(c["clock"] // 60 - 13 * 60, c["counted"]) for c in cues], [(5, True), (10, False), (13, True), (30, True)])

    def test_baseline_reading_matches_what_signal_computes(self):
        with tempfile.TemporaryDirectory() as root:
            d = day(root)
            ib = X.minute_bars(d["series"][d["index"]], 12 * 3600 + 47 * 60, X.LAST_MINUTE)
            fb = X.minute_bars(d["series"][d["future"]], 12 * 3600 + 47 * 60, X.LAST_MINUTE)
            bars = X.bar_dicts(ib, fb, S.CUE)
            reading = X.E.signal(bars)
            spot, atr = X.reading_basics(bars)
            self.assertAlmostEqual(spot, reading.spot)
            self.assertAlmostEqual(atr, reading.atr)


class Contract(unittest.TestCase):
    def pick(self, **kw):
        with tempfile.TemporaryDirectory() as root:
            d = day(root, **kw)
            ib = X.minute_bars(d["series"][d["index"]], 12 * 3600 + 47 * 60, X.LAST_MINUTE)
            fb = X.minute_bars(d["series"][d["future"]], 12 * 3600 + 47 * 60, X.LAST_MINUTE)
            reading = X.find_cues(ib, fb)[0]["reading"]
            return X.pick_contract(d, reading, S.CUE)

    def test_nearest_out_of_the_money_call(self):
        self.assertEqual(self.pick(), f"NIFTY{S.DAY}24100CE")

    def test_a_wide_spread_is_skipped_for_the_next_strike(self):
        self.assertEqual(self.pick(wide_spread_first=True), f"NIFTY{S.DAY}24150CE")

    def test_an_ask_above_the_premium_band_is_skipped(self):
        self.assertEqual(self.pick(ask_above_band_first=True), f"NIFTY{S.DAY}24150CE")


class Measures(unittest.TestCase):
    def test_asks_touches_and_index_after_the_cue(self):
        with tempfile.TemporaryDirectory() as root:
            d = day(root, ask_path=ASK_PATH)
            m = X.measure(d, f"NIFTY{S.DAY}24100CE", 1, S.CUE)
            self.assertAlmostEqual(m["ask0"], 12.0)
            self.assertAlmostEqual(m["ask60"], 11.0)
            self.assertAlmostEqual(m["ask120"], 11.2)
            self.assertAlmostEqual(m["drop60_rupees_per_lot"], 65.0)
            self.assertAlmostEqual(m["drop120_rupees_per_lot"], 52.0)
            self.assertEqual(m["touched"], {"5": True, "10": True, "20": True})
            self.assertAlmostEqual(m["index_plus_1m"], S.closes_by_minute()[S.CUE])        # the minute that starts at the cue
            self.assertIsNotNone(m["c8"])
            self.assertGreater(m["c30"], 0)                                  # the invented index keeps climbing

    def test_no_touch_when_the_ask_stays_put(self):
        with tempfile.TemporaryDirectory() as root:
            d = day(root, ask_path=[(30, 11.95)])
            m = X.measure(d, f"NIFTY{S.DAY}24100CE", 1, S.CUE)
            self.assertEqual(m["touched"], {"5": False, "10": False, "20": False})


class OneDay(unittest.TestCase):
    def test_process_day_end_to_end_and_seeded(self):
        with tempfile.TemporaryDirectory() as root:
            d = day(root, ask_path=ASK_PATH)
            a, b = X.process_day(d), X.process_day(d)
            self.assertEqual(a, b)
            counted = [c for c in a["cues"] if c["measured"]]
            self.assertEqual(counted[0]["clock"], S.CUE)
            self.assertAlmostEqual(counted[0]["drop60_rupees_per_lot"], 65.0)
            clocks = [c["clock"] for c in a["cues"]]
            self.assertTrue(all(y - x >= 8 * 60 for x, y in zip(clocks, clocks[1:])))      # book-like cadence
            self.assertGreaterEqual(a["excluded"].get("inside_8_minutes_of_previous_cue", 0), 1)
            self.assertEqual(len(a["baseline"]), 5)
            self.assertEqual(len({x["clock"] for x in a["baseline"]}), 5)
            self.assertTrue(all(x["side"] == counted[0]["direction"] for x in a["baseline"]))

    def test_a_recorder_gap_around_the_cue_excludes_it(self):
        with tempfile.TemporaryDirectory() as root:
            d = day(root, gap=True, ask_path=ASK_PATH)
            r = X.process_day(d)
            self.assertEqual([c for c in r["cues"] if c["clock"] == S.CUE], [])
            self.assertGreaterEqual(r["excluded"]["recorder_gap"], 1)
            self.assertTrue(r["recorder_gaps"])

    def test_baseline_clocks_are_seeded_per_day(self):
        a, side = X.baseline_clocks("2026-12-08")
        b, _ = X.baseline_clocks("2026-12-08")
        c, _ = X.baseline_clocks("2026-12-15")
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        self.assertEqual(len(set(a)), 5)
        self.assertTrue(all(X.FIRST_MINUTE <= x <= X.LAST_MINUTE and x % 60 == 0 for x in a))
        self.assertIn(side, (-1, 1))

    def test_dates_before_the_registration_start_are_refused(self):
        with tempfile.TemporaryDirectory() as root:
            old = Path(root) / "2026-11-17"
            old.mkdir()
            with self.assertRaises(ValueError):
                X.main(["day", str(old), str(Path(root) / "x.json")])


class DayNames(unittest.TestCase):
    def test_only_plain_dates_from_the_start_are_accepted(self):
        self.assertEqual(X.check_day_name("2026-12-08"), "2026-12-08")
        self.assertEqual(X.check_day_name("2027-03-02"), "2027-03-02")
        for bad in ("2026-12-07", "2026-11-17", "export-2026-11-17", "x2026-12-08", "2026-12-08-old", "2026-13-40", "", "latest"):
            with self.assertRaises(ValueError, msg=bad):
                X.check_day_name(bad)

    def test_a_prefixed_folder_name_is_refused_by_the_day_command(self):
        with tempfile.TemporaryDirectory() as root:
            odd = Path(root) / "export-2026-11-17"
            odd.mkdir()
            with self.assertRaises(ValueError):
                X.main(["day", str(odd), str(Path(root) / "x.json")])

    def test_judge_refuses_a_record_from_before_the_start(self):
        with self.assertRaises(ValueError):
            X.judge([record("2026-11-17", [80.0] * 20, [0.0] * 20)])


def record(day_str, cue_drops, base_drops, cue_ages=None, base_ages=None):
    cues = [dict(clock=49000 + i * 600, measured=True, drop60_rupees_per_lot=v, drop120_rupees_per_lot=v, c8=1.0, c30=2.0,
                 touched={"5": True, "10": False, "20": False}, **({} if cue_ages is None else dict(book_age_s=cue_ages[i])))
            for i, v in enumerate(cue_drops)]
    base = [dict(clock=1, measured=True, drop60_rupees_per_lot=v, touched={"5": False, "10": False, "20": False},
                 **({} if base_ages is None else dict(book_age_s=base_ages[i]))) for i, v in enumerate(base_drops)]
    return dict(day=day_str, cues=cues, baseline=base)


class Judgement(unittest.TestCase):
    def test_a_real_dip_passes(self):
        rng = np.random.default_rng(1)
        r = X.judge([record("2026-12-08", list(60 + rng.normal(0, 5, 20)), list(rng.normal(5, 5, 60)))])
        self.assertEqual(r["verdict"], "FORWARD_DIP")
        self.assertLess(r["p_one_sided"], .05)

    def test_no_difference_fails(self):
        rng = np.random.default_rng(2)
        r = X.judge([record("2026-12-08", list(rng.normal(10, 20, 20)), list(rng.normal(10, 20, 60)))])
        self.assertEqual(r["verdict"], "NO_FORWARD_DIP")

    def test_a_noisy_difference_above_the_fee_but_not_significant_fails(self):
        rng = np.random.default_rng(3)
        cues = list(rng.normal(60, 120, 20))
        r = X.judge([record("2026-12-08", cues, list(rng.normal(0, 10, 60)))])
        self.assertEqual(r["verdict"], "NO_FORWARD_DIP" if r["p_one_sided"] >= .05 else "FORWARD_DIP")
        self.assertIn(r["verdict"], ("NO_FORWARD_DIP", "FORWARD_DIP"))
        flat = X.judge([record("2026-12-08", [30.0] * 10 + [10.0] * 10, [0.0] * 5 + [100.0] * 5)])
        self.assertEqual(flat["verdict"], "NO_FORWARD_DIP")

    def test_fewer_than_twenty_cues_is_not_yet(self):
        self.assertEqual(X.judge([record("2026-12-08", [80.0] * 19, [0.0] * 20)])["verdict"], "NOT_YET")

    def test_only_the_first_twenty_cues_count_and_later_days_are_ignored(self):
        first = record("2026-12-08", [80.0] * 12, [0.0] * 10)
        second = record("2026-12-15", [80.0] * 12, [0.0] * 10)
        third = record("2026-12-22", [-500.0] * 12, [0.0] * 10)
        r = X.judge([third, second, first])
        self.assertEqual(r["cues"], 20)
        self.assertEqual(r["last_day"], "2026-12-15")
        self.assertAlmostEqual(r["mean_cue_drop60"], 80.0)

    def test_bootstrap_is_seeded(self):
        a = X.bootstrap_difference([1.0, 2, 3], [0.0, 1, 2], resamples=500)
        b = X.bootstrap_difference([1.0, 2, 3], [0.0, 1, 2], resamples=500)
        self.assertTrue((a == b).all())


class Amendment2(unittest.TestCase):
    """EN648 amendment 2: the picked book's age at T, and a side-by-side description without books older than 20 s."""

    def test_the_age_of_the_picked_book_at_the_cue_is_recorded(self):
        with tempfile.TemporaryDirectory() as root:
            d = day(root, ask_path=[(-10, 12.0), (10, 11.9), (40, 11.0), (100, 11.2)])      # a packet 10 s before the cue
            m = X.measure(d, f"NIFTY{S.DAY}24100CE", 1, S.CUE)
            self.assertAlmostEqual(m["book_age_s"], 10.0, places=3)
            self.assertAlmostEqual(m["drop60_rupees_per_lot"], 65.0)              # the measures themselves are unchanged
        with tempfile.TemporaryDirectory() as root:
            d = day(root, ask_path=ASK_PATH)                                       # the last packet was the minute's own, 59 s earlier
            self.assertAlmostEqual(X.measure(d, f"NIFTY{S.DAY}24100CE", 1, S.CUE)["book_age_s"], 59.0, places=3)

    def test_no_packet_at_or_before_the_clock_gives_no_age(self):
        with tempfile.TemporaryDirectory() as root:
            d = day(root, ask_path=ASK_PATH)
            m = X.measure(d, f"NIFTY{S.DAY}24100CE", 1, 12 * 3600)
            self.assertIsNone(m["book_age_s"])
            self.assertIsNone(m["ask0"])

    def test_cues_and_baseline_draws_carry_the_age_through_a_day(self):
        with tempfile.TemporaryDirectory() as root:
            d = day(root, ask_path=ASK_PATH)
            r = X.process_day(d)
            rows = [c for c in r["cues"] if c["measured"]] + [b for b in r["baseline"] if b["measured"]]
            self.assertTrue(rows)
            self.assertTrue(all(x["book_age_s"] is not None and 0 <= x["book_age_s"] <= 3600 for x in rows))

    def test_the_description_splits_at_twenty_seconds_and_twenty_is_fresh(self):
        cue_ages = [5.0, 20.0, 20.5, 40.0] * 5
        base_ages = [0.0, 19.9, 21.0, 30.0] * 5
        cue_drops = [100.0, 80.0, -40.0, -20.0] * 5
        base_drops = [10.0, 0.0, 50.0, 60.0] * 5
        r = X.judge([record("2026-12-08", cue_drops, base_drops, cue_ages, base_ages)])
        a = r["amendment2_book_age"]
        self.assertEqual(a["max_age_seconds"], 20)
        self.assertEqual(a["cue_ages"], dict(n=20, median=20.25, older_than_max=10))
        self.assertEqual(a["baseline_ages"], dict(n=20, median=20.45, older_than_max=10))
        self.assertEqual((a["all_books"]["cues"], a["all_books"]["baseline_draws"]), (20, 20))
        f = a["fresh_books_only"]
        self.assertEqual((f["cues"], f["baseline_draws"]), (10, 10))                  # 5.0 and 20.0 kept, 20.5 and 40.0 left out
        self.assertAlmostEqual(f["mean_cue_drop60"], 90.0)
        self.assertAlmostEqual(f["mean_baseline_drop60"], 5.0)
        self.assertAlmostEqual(f["difference"], 85.0)

    def test_the_verdict_and_every_old_figure_are_the_same_with_or_without_ages(self):
        rng = np.random.default_rng(7)
        cues, base = list(60 + rng.normal(0, 8, 20)), list(rng.normal(5, 8, 40))
        plain = X.judge([record("2026-12-08", cues, base)])
        aged = X.judge([record("2026-12-08", cues, base, [90.0] * 20, [90.0] * 40)])     # every book is old: the fresh set is empty
        self.assertEqual(aged["verdict"], plain["verdict"])
        self.assertEqual({k: v for k, v in aged.items() if k != "amendment2_book_age"},
                         {k: v for k, v in plain.items() if k != "amendment2_book_age"})
        self.assertEqual(aged["amendment2_book_age"]["fresh_books_only"]["cues"], 0)
        self.assertIsNone(aged["amendment2_book_age"]["fresh_books_only"]["difference"])
        self.assertIsNone(plain["amendment2_book_age"]["cue_ages"]["median"])            # no ages recorded: nothing to say, nothing fails

    def test_the_all_books_figures_equal_the_judgements_own(self):
        rng = np.random.default_rng(8)
        cues, base = list(40 + rng.normal(0, 10, 20)), list(rng.normal(0, 10, 30))
        r = X.judge([record("2026-12-08", cues, base, [10.0] * 20, [10.0] * 30)])
        a = r["amendment2_book_age"]["all_books"]
        self.assertAlmostEqual(a["mean_cue_drop60"], r["mean_cue_drop60"])
        self.assertAlmostEqual(a["mean_baseline_drop60"], r["mean_baseline_drop60"])
        self.assertAlmostEqual(a["difference"], r["difference"])
        self.assertAlmostEqual(a["p_one_sided"], r["p_one_sided"])
        self.assertEqual(r["amendment2_book_age"]["fresh_books_only"], a)                   # all books fresh: the two columns agree

    def test_not_yet_stays_not_yet(self):
        r = X.judge([record("2026-12-08", [80.0] * 19, [0.0] * 20, [1.0] * 19, [1.0] * 20)])
        self.assertEqual(r, dict(verdict="NOT_YET", cues=19, needed=20))


if __name__ == "__main__":
    unittest.main()
