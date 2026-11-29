"""Synthetic quote books for EN616. No retained file is opened."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

import spread616 as S

DAYS = ("2026-09-15", "2026-09-22", "2026-09-29", "2026-10-06", "2026-10-13")
STRIKES = (24900, 24950, 25000, 25050, 25100)
FUTURE = 25012.0
LOT = 65
M = S.MINUTES[0]


def record(mid, half, size=LOT * 4):
    full = lambda v: np.full(386, v, float)  # noqa: E731
    return dict(bid=full(mid - half), ask=full(mid + half), bq=full(size), aq=full(size),
                ltp=full(mid), usable=np.ones(386, bool))


def book(day, half=.1):
    options = {}
    for strike in STRIKES:
        call = max(FUTURE - strike, 0) + 10
        put = max(strike - FUTURE, 0) + 10
        options["NIFTY", day, strike, "CE"] = record(call, half)
        options["NIFTY", day, strike, "PE"] = record(put, half)
    future = dict(ltp=np.full(386, FUTURE))
    return dict(fut={("NIFTY", "2026-11-24"): future, ("NIFTY", "2026-09-01"): dict(ltp=np.zeros(386))},
                opt=options, lot={"NIFTY": LOT})


class Selection(unittest.TestCase):
    def test_three_strikes_nearest_the_synthetic_forward(self):
        rows, depth, counts = S.day_snapshots(book(DAYS[0]), "NIFTY", DAYS[0])
        at = [(r["strike"], r["type"]) for r in rows if r["minute"] == M]
        self.assertEqual(sorted({k for k, _ in at}), [24950, 25000, 25050])
        self.assertEqual((len(at), counts["minutes_used"], counts["selected"]), (6, 120, 720))
        self.assertEqual(len(depth), 720)
        self.assertTrue(all(abs(r["half"] - .1) < 1e-9 for r in rows))

    def test_each_exclusion_is_counted_by_reason(self):
        value = book(DAYS[0])
        call = value["opt"]["NIFTY", DAYS[0], 25050, "CE"]
        call["bq"][M] = LOT - 1
        call["ask"][M + 1] = call["bid"][M + 1]
        call["usable"][M + 2] = False
        call["ask"][M + 3] = np.nan
        for key in ("bid", "ask", "ltp"):
            call[key][M + 4] = np.nan
        rows, _, counts = S.day_snapshots(value, "NIFTY", DAYS[0])
        for reason in ("under_one_lot", "crossed_or_locked", "not_usable", "one_sided", "missing"):
            self.assertEqual(counts[reason], 1, reason)
        self.assertEqual((len(rows), counts["selected"]), (715, 720))

    def test_a_minute_without_the_forward_pair_is_skipped(self):
        value = book(DAYS[0])
        value["opt"]["NIFTY", DAYS[0], 25000, "PE"]["usable"][M] = False
        value["fut"]["NIFTY", "2026-11-24"]["ltp"][M + 1] = np.nan
        rows, _, counts = S.day_snapshots(value, "NIFTY", DAYS[0])
        self.assertEqual((counts["minute_without_synthetic_forward"], counts["minute_without_future_price"],
                          counts["minutes_used"]), (1, 1, 118))
        self.assertFalse([r for r in rows if r["minute"] in (M, M + 1)])


class Mark(unittest.TestCase):
    def measure(self, half, days=DAYS, broken=()):
        def loader(day):
            value = book(day, half)
            if day in broken:
                for item in value["opt"].values():
                    del item["bq"]
            return value
        return S.measure(loader, dict(NIFTY=days))[0]["NIFTY"]

    def test_measurement_above_the_floor_sets_the_mark(self):
        row = self.measure(.5)   # half spread 10 ticks
        self.assertTrue(row["gate"]["passed"])
        self.assertAlmostEqual(row["half_ticks_over_date_medians"]["H75"], 10, 6)
        self.assertEqual((row["mark"]["mark"], row["mark"]["basis"]), (11, "MEASUREMENT"))

    def test_a_low_measurement_cannot_go_below_the_floor(self):
        row = self.measure(.1)
        self.assertEqual((row["mark"]["mark"], row["mark"]["from_measurement"], row["mark"]["basis"]),
                         (6, 3, "FLOOR"))

    def test_too_few_dates_or_a_missing_field_give_the_floor(self):
        few = self.measure(.5, days=DAYS[:4])
        self.assertEqual((few["gate"]["passed"], few["mark"]["mark"]), (False, 6))
        lacking = self.measure(.5, broken=(DAYS[0],))
        self.assertEqual((lacking["gate"]["passed"], lacking["mark"]["basis"]), (False, "FLOOR_GATE_FAILED"))
        self.assertIn(DAYS[0], lacking["gate"]["structure_problems"])

    def test_percentiles_are_over_date_medians_not_snapshots(self):
        halves = dict(zip(DAYS, (.1, .2, .3, .4, 2.0)))
        row = S.measure(lambda d: book(d, halves[d]), dict(NIFTY=DAYS))[0]["NIFTY"]
        self.assertAlmostEqual(row["half_rupees_over_date_medians"]["H75"], .4, 9)
        self.assertAlmostEqual(row["half_rupees_over_date_medians"]["H50"], .3, 9)


class NearCue(unittest.TestCase):
    def test_takes_the_minute_starting_at_the_cue(self):
        clock = 810 * 60
        value = book(DAYS[0])
        item = value["opt"]["NIFTY", DAYS[0], 25100, "CE"]
        minute = clock // 60 - S.OPEN_MINUTE
        item["ask"][minute] = item["bid"][minute] + 3
        cues = [dict(index="NIFTY", day=DAYS[0], clock=clock, strike=25100.0, right="CE"),
                dict(index="NIFTY", day="2025-01-02", clock=clock, strike=25100.0, right="CE")]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cues.json"
            path.write_text(json.dumps(cues), encoding="utf-8")
            saved, S.CUES = S.CUES, path
            try:
                rows = S.near_cue({("NIFTY", DAYS[0]): value})
            finally:
                S.CUES = saved
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["state"], round(rows[0]["half"], 9)), ("counted", 1.5))


if __name__ == "__main__":
    unittest.main()
