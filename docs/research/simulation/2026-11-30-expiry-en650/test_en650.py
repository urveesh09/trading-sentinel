"""Tests for EN650: the burst rule, the quote reader, the windows, E03.2's pick, the measures, the gate and a full run on an invented day.

No real date, no quote export and no history database is opened: everything runs on synth650.py.
"""
from pathlib import Path
import ast
import sqlite3
import sys
import tempfile
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "2026-11-30-expiry-en643"))
import en650 as P  # noqa: E402
import synth648 as S648  # noqa: E402
import synth650 as S  # noqa: E402

DAY = S.DAY
T820 = 820 * 60
SEED_NOISY = 2


class Fixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.db = S.build_db(root / "h.sqlite")
        cls.export, cls.digest = S.build_export(root / "export")
        cls.conn = sqlite3.connect(str(cls.db))
        cls.ix, cls.fu = P.read_bars(cls.conn, DAY)
        cls.path = next((cls.export / "quotes" / DAY).glob("*.jsonl.gz"))
        cls.data = P.read_day(cls.path, DAY)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.tmp.cleanup()

    def reading(self, t, direction):
        return P.reading_for(DAY, self.ix, self.fu, t, direction)


class Bursts(Fixture):
    def test_the_designed_day_has_exactly_the_designed_bursts(self):
        found = P.find_bursts(self.ix, self.fu)
        self.assertEqual([(b["t"], b["side"]) for b in found], S.EXPECTED_BURSTS)

    def test_each_filter_removes_its_own_candidate(self):
        times = {b["t"] for b in P.find_bursts(self.ix, self.fu)}
        for t, why in ((791, "0.8 bp wiggle"), (822, "two minutes after a burst"), (872, "sign of the 12-move sum is wrong"),
                       (873, "efficiency 0.33"), (891, "the future disagrees")):
            self.assertNotIn(t, times, why)
        self.assertGreaterEqual(abs(1e4 * np.log(self.ix[872][3] / self.ix[871][3])), 3.0)          # 873 passes the move rule and fails on efficiency alone
        self.assertGreaterEqual(abs(1e4 * np.log(self.ix[890][3] / self.ix[889][3])), 3.0)          # 891 passes the move rule and fails on the future alone

    def test_the_spacing_is_three_minutes_from_the_last_counted_burst(self):
        times = [b["t"] for b in P.find_bursts(self.ix, self.fu)]
        self.assertIn(824, times)                                                                    # 4 minutes after 820
        self.assertNotIn(822, times)                                                                 # 2 minutes after 820

    def test_the_move_threshold_is_three_basis_points(self):
        def series(jump):
            ix = {s: (24000.0,) * 3 + (24000.0 + (jump if s >= 819 else 0.0),) for s in range(760, 900)}
            return ix, {s: (24030.0,) * 3 + (24030.0 + (jump if s >= 819 else 0.0),) for s in range(760, 900)}
        self.assertEqual(P.find_bursts(*series(7.0)), [])                                            # 2.9 bp
        self.assertEqual([b["t"] for b in P.find_bursts(*series(7.5))], [820])                       # 3.1 bp

    def test_a_missing_minute_in_the_window_skips_that_decision(self):
        ix = dict(self.ix)
        del ix[815]
        self.assertNotIn(820, [b["t"] for b in P.find_bursts(ix, self.fu)])

    def test_only_the_front_future_is_read(self):
        self.assertEqual(len(self.fu), len(self.ix))
        self.assertAlmostEqual(self.fu[780][3], S.BASE + S.FUTURE_OFFSET)

    def test_cues_come_from_e032s_own_signal_on_the_same_bars(self):
        closes = S648.closes_by_minute()
        ix, fu, prev = {}, {}, None
        for sec, c in sorted(closes.items()):
            o = c if prev is None else prev
            ix[sec // 60] = (o, max(o, c) + 2, min(o, c) - 2, c)
            fu[sec // 60] = (o + 3, max(o, c) + 5, min(o, c) + 1, c + 3)
            prev = c
        self.assertEqual([c["t"] for c in P.find_cues(DAY, ix, fu)], [S648.CUE // 60, S648.CUE // 60 + 1])   # raw passes, as EN584's clocks: the next minute passes too
        self.assertEqual(P.find_cues(DAY, self.ix, self.fu), [])                                    # the invented bursts are not E03.2 cues

    def test_signal_and_plan_are_imported_not_copied(self):
        tree = ast.parse((HERE / "en650.py").read_text(encoding="utf-8"))
        names = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        self.assertFalse(names & {"plan", "signal", "_lots", "usable"})
        self.assertEqual(P.E.plan.__module__, "expiry_e02")
        self.assertEqual(P.E.signal.__module__, "expiry_e02")
        self.assertEqual(P.X.reading_basics.__module__, "en648")


class Baseline(unittest.TestCase):
    def test_thirty_distinct_sorted_minutes_seeded_by_the_day(self):
        a = P.base_minutes("2026-09-15")
        self.assertEqual(a, P.base_minutes("2026-09-15"))
        self.assertNotEqual(a, P.base_minutes("2026-09-22"))
        self.assertEqual(len(a), 30)
        self.assertEqual(len(set(a)), 30)
        self.assertEqual(a, sorted(a))
        self.assertTrue(all(P.FIRST_T <= m <= P.LAST_T for m in a))
        self.assertEqual(a, sorted(int(m) for m in np.random.default_rng([650, 20260915]).choice(np.arange(780, 898), size=30, replace=False)))


class Reader(Fixture):
    def test_only_usable_nifty_options_of_the_day_inside_the_window_are_kept(self):
        counts = self.data["counts"]
        self.assertEqual(len(self.data["meta"]), 8)
        self.assertEqual(counts["unusable_CROSSED"], 1)
        self.assertEqual(counts["unusable_LOCKED"], 1)
        self.assertEqual(counts["unusable_MISSING_OR_UNUSABLE"], 1)
        self.assertEqual(counts["outside_window_or_day"], 3)             # 12:59:59, 15:05:01 and a provider time on another day
        self.assertEqual(counts["usable"], 8 * 125 + 1)                  # one a minute from 13:00 to 15:04, plus the extra later snapshot
        for rows in self.data["snaps"].values():
            self.assertTrue(all(P.WINDOW[0] <= sec <= P.WINDOW[1] for sec, _ in rows))
            self.assertEqual([s for s, _ in rows], sorted(s for s, _ in rows))

    def test_the_first_usable_snapshot_by_provider_second_is_taken(self):
        rows = self.data["snaps"][(24050.0, "CE")]
        snap = P.first_in(rows, T820, T820 + 60)
        self.assertEqual(snap["sec"], T820 + 20)                          # not the crossed, locked or empty ones at +5..+7, not the later one at +58
        self.assertEqual(snap["ask"], 14.0)
        self.assertAlmostEqual(snap["bid"], 13.5)
        self.assertEqual(len(snap["asks"]), 5)

    def test_windows_use_the_provider_second_never_a_minute_label(self):
        rows = self.data["snaps"][(24050.0, "CE")]
        self.assertEqual(P.first_in(rows, T820 + 60, T820 + 120)["sec"], T820 + 80)
        self.assertEqual(P.first_in(rows, T820 + 20, T820 + 21)["sec"], T820 + 20)                  # the lower bound is inclusive
        self.assertIsNone(P.first_in(rows, T820 + 21, T820 + 22))                                    # no snapshot there: nothing is carried forward

    def test_seconds_of_refuses_another_day(self):
        self.assertEqual(P.seconds_of("2030-01-08T13:00:05+05:30", DAY), 13 * 3600 + 5)
        self.assertIsNone(P.seconds_of("2030-01-07T13:00:05+05:30", DAY))
        self.assertIsNone(P.seconds_of(None, DAY))


class Pick(Fixture):
    def test_the_nearest_out_of_the_money_contract_of_the_right_type(self):
        self.assertEqual(P.pick(DAY, self.data, self.reading(820, 1), T820), (24050.0, "CE"))
        self.assertEqual(P.pick(DAY, self.data, self.reading(850, -1), 850 * 60), (23950.0, "PE"))

    def test_a_book_stamped_after_the_decision_is_accepted(self):
        diagnostics = {}
        key = P.pick(DAY, self.data, self.reading(820, 1), T820, diagnostics)
        self.assertIsNotNone(key)
        self.assertNotIn("quote_missing_or_stale", diagnostics.get("contract", {}))

    def _data_with(self, **changes):
        records = []
        for r in S.day_records(DAY, extras=False):
            c = r["contract"]
            if (c["instrument_type"], c["strike"]) == ("CE", 24050.0):
                r = dict(r, **changes(r)) if callable(changes) else r
            records.append(r)
        return records

    def test_a_wide_spread_is_skipped_for_the_next_strike(self):
        records = [dict(r, buy_depth=S.levels(r["sell_depth"][0]["price"] - 3.0, "bid")) if (r["contract"]["instrument_type"], r["contract"]["strike"]) == ("CE", 24050.0) else r
                   for r in S.day_records(DAY, extras=False)]
        with tempfile.TemporaryDirectory() as root:
            export, _ = S.build_export(root, records=records)
            data = P.read_day(next((export / "quotes" / DAY).glob("*.jsonl.gz")), DAY)
        self.assertEqual(P.pick(DAY, data, self.reading(820, 1), T820), (24100.0, "CE"))

    def test_an_ask_above_the_premium_band_is_skipped(self):
        records = [dict(r, sell_depth=S.levels(25.0, "ask"), buy_depth=S.levels(24.5, "bid")) if (r["contract"]["instrument_type"], r["contract"]["strike"]) == ("CE", 24050.0) else r
                   for r in S.day_records(DAY, extras=False)]
        with tempfile.TemporaryDirectory() as root:
            export, _ = S.build_export(root, records=records)
            data = P.read_day(next((export / "quotes" / DAY).glob("*.jsonl.gz")), DAY)
        self.assertEqual(P.pick(DAY, data, self.reading(820, 1), T820), (24100.0, "CE"))

    def test_nothing_eligible_gives_no_pick(self):
        reading = P.E.Reading(1, 24010.0, 0.1, 820, 0.0)                    # expected move under one point: every strike is too far
        self.assertIsNone(P.pick(DAY, self.data, reading, T820))
        empty = dict(snaps={}, meta={}, counts={})
        row = P.evaluate(DAY, empty, self.conn, self.ix, self.fu, 820, 1)
        self.assertEqual((row["picked"], row["reason"]), (False, "no_eligible_contract"))
        self.assertNotIn("drop60", row)
        self.assertEqual(P.evaluate(DAY, self.data, self.conn, self.ix, self.fu, 700, 1)["reason"], "no_bars")      # no twelve bars before 11:40: counted, not guessed

    def test_the_lot_must_equal_economics43(self):
        self.assertEqual(P.lot_check("2026-10-27", 65), "economics43.lot_for")
        self.assertEqual(P.lot_check("2026-11-17", 65), "e032_underlyings")      # economics43 does not cover expiries after 2026-10-27
        for day in ("2026-10-27", "2026-11-17", DAY):
            with self.assertRaises(ValueError):
                P.lot_check(day, 75)


class Measures(Fixture):
    def test_the_first_burst_values_by_hand(self):
        m = P.measure(self.data, (24050.0, "CE"), T820, P.bar_opens_for(self.conn, DAY, (24050.0, "CE")))
        self.assertEqual((m["ask0"], m["ask60"], m["ask120"]), (14.0, 13.0, 13.25))
        self.assertAlmostEqual(m["drop60"], 65.0)
        self.assertAlmostEqual(m["drop120"], 48.75)
        self.assertEqual(m["snapshot_seconds"], [20, 80, 140])                  # offsets after T of the three snapshots
        self.assertAlmostEqual(m["spread0_ticks"], 10.0)
        self.assertAlmostEqual(m["pos0"], 0.6)                                # (13.8 - 13.5) / 0.5
        self.assertAlmostEqual(m["pos60"], -1.0)                              # (12.0 - 12.5) / 0.5: the last print was under the bid
        self.assertAlmostEqual(m["ltp_drop60"], 117.0)                        # (13.8 - 12.0) x 65
        self.assertEqual(m["touch"], {"5": True, "10": True, "20": True})
        self.assertTrue(m["touch_mid"])                                        # 13.0 <= mid 13.75
        self.assertAlmostEqual(m["bar_drop60"], 65.0)                          # (13.75 - 12.75) x 65
        self.assertEqual(m["lot"], 65)

    def test_a_half_rupee_drop_touches_ten_ticks_not_twenty(self):
        m = P.measure(self.data, (24050.0, "CE"), 824 * 60)
        self.assertAlmostEqual(m["drop60"], 32.5)
        self.assertEqual(m["touch"], {"5": True, "10": True, "20": False})
        self.assertNotIn("bar_drop60", m)

    def test_no_move_is_no_touch(self):
        m = P.measure(self.data, (23950.0, "PE"), 850 * 60)
        self.assertEqual(m["drop60"], 0.0)
        self.assertEqual(m["touch"], {"5": False, "10": False, "20": False})
        self.assertFalse(m["touch_mid"])

    def test_a_missing_snapshot_is_unmeasured_never_filled(self):
        records = [r for r in S.day_records(DAY, extras=False)
                   if not ((r["contract"]["instrument_type"], r["contract"]["strike"]) == ("CE", 24050.0)
                           and r["provider_timestamp_raw"][11:16] == "13:41")]
        with tempfile.TemporaryDirectory() as root:
            export, _ = S.build_export(root, records=records)
            data = P.read_day(next((export / "quotes" / DAY).glob("*.jsonl.gz")), DAY)
        m = P.measure(data, (24050.0, "CE"), T820)
        self.assertIsNone(m["ask60"])
        self.assertIsNone(m["drop60"])
        self.assertIsNone(m["touch"]["5"])
        self.assertEqual(m["ask120"], 13.25)                                   # the +120 s horizon is still its own snapshot
        self.assertAlmostEqual(m["drop120"], 48.75)

    def test_ask60_is_read_on_the_contract_picked_at_t(self):
        other = P.measure(self.data, (24100.0, "CE"), T820)
        self.assertEqual((other["ask0"], other["ask60"]), (9.0, 9.0))          # another strike has its own path
        self.assertEqual(P.measure(self.data, (24050.0, "CE"), T820)["ask60"], 13.0)


class Gate(unittest.TestCase):
    DAYS = [f"2026-10-{d:02d}" for d in range(1, 11)]

    def make(self, cue_mean, base_mean, per_day=4, days=None, noise=5.0, seed=1, day_noise=0.0, burst_day_noise=0.0):
        rng = np.random.default_rng(seed)
        days = days or self.DAYS
        bursts, base = [], {}
        for d in days:
            shift = rng.normal(0, day_noise) if day_noise else 0.0                    # the day's own level, in the bursts and in their baseline
            effect = rng.normal(0, burst_day_noise) if burst_day_noise else 0.0       # an effect only the bursts of that day have
            for side in ("CALL", "PUT"):
                base[(d, side)] = list(base_mean + shift + rng.normal(0, noise, 12))
            for k in range(per_day):
                bursts.append(dict(day=d, side="CALL" if k % 2 else "PUT", drop60=float(cue_mean + shift + effect + rng.normal(0, noise))))
        return bursts, base, days

    def test_a_clear_dip_is_ask_dip(self):
        bursts, base, days = self.make(80.0, 5.0)
        g = P.gate(bursts, base, days)
        self.assertEqual(g["outcome"], "ASK_DIP")
        self.assertGreaterEqual(g["E"], P.THRESHOLD)
        self.assertLess(g["p"], .05)
        self.assertGreater(g["se"], 0)

    def test_no_difference_is_no_ask_dip(self):
        bursts, base, days = self.make(5.0, 5.0, noise=20.0, day_noise=15.0, seed=3)
        g = P.gate(bursts, base, days)
        self.assertEqual(g["outcome"], "NO_ASK_DIP")
        self.assertGreaterEqual(g["p"], .05)

    def test_a_significant_but_small_dip_is_small_ask_dip(self):
        bursts, base, days = self.make(18.0, 5.0, noise=3.0, seed=4)             # excess about 13, tight
        g = P.gate(bursts, base, days)
        self.assertEqual(g["outcome"], "SMALL_ASK_DIP")
        self.assertLess(g["E"], P.THRESHOLD)
        self.assertLess(g["p"], .05)

    def test_a_noisy_dip_above_the_fee_that_is_not_significant_fails(self):
        bursts, base, days = self.make(40.0, 5.0, noise=10.0, burst_day_noise=120.0, seed=SEED_NOISY)
        g = P.gate(bursts, base, days)
        self.assertGreaterEqual(g["E"], P.THRESHOLD)                              # the average gap is above one order's brokerage ...
        self.assertGreaterEqual(g["p"], .05)                                      # ... but days disagree too much for it to count
        self.assertEqual(g["outcome"], "NO_ASK_DIP")

    def test_fewer_than_thirty_bursts_is_underpowered(self):
        bursts, base, days = self.make(80.0, 5.0, per_day=2)                       # 20 bursts
        g = P.gate(bursts, base, days)
        self.assertEqual(g["outcome"], "UNDERPOWERED")
        self.assertIsNone(g["p"])

    def test_fewer_than_six_days_is_underpowered(self):
        bursts, base, days = self.make(80.0, 5.0, per_day=10, days=self.DAYS[:5])  # 50 bursts on 5 days
        self.assertEqual(P.gate(bursts, base, days)["outcome"], "UNDERPOWERED")

    def test_unmeasured_bursts_do_not_count_toward_the_thirty(self):
        bursts, base, days = self.make(80.0, 5.0, per_day=4)                      # 40 bursts
        for b in bursts[:12]:
            b["drop60"] = None
        self.assertEqual(P.gate(bursts, base, days)["outcome"], "UNDERPOWERED")    # 28 measured

    def test_the_baseline_is_the_same_day_and_the_same_side_never_pooled(self):
        days = self.DAYS
        base = {(d, "CALL"): [100.0] * 5 for d in days} | {(d, "PUT"): [0.0] * 5 for d in days}
        bursts = [dict(day=d, side="CALL", drop60=100.0) for d in days for _ in range(3)] + [dict(day=d, side="PUT", drop60=0.0) for d in days]
        pooled = np.mean([b["drop60"] for b in bursts]) - np.mean([x for v in base.values() for x in v])
        self.assertGreater(pooled, 0)                                               # a pooled baseline would call this a dip of 25
        g = P.gate(bursts, base, days)
        self.assertAlmostEqual(g["E"], 0.0)
        self.assertEqual(g["outcome"], "NO_ASK_DIP")

    def test_same_day_baselines_not_a_pooled_day_mean(self):
        days = self.DAYS[:8]
        base = {}
        for i, d in enumerate(days):
            for side in ("CALL", "PUT"):
                base[(d, side)] = [200.0 if i % 2 else 0.0] * 4
        bursts = [dict(day=d, side=s, drop60=200.0 if i % 2 else 0.0) for i, d in enumerate(days) for s in ("CALL", "PUT") for _ in range(2)]
        self.assertAlmostEqual(P.gate(bursts, base, days)["E"], 0.0)

    def test_a_burst_with_no_baseline_for_its_day_and_side_is_left_out(self):
        bursts = [dict(day="d1", side="CALL", drop60=50.0), dict(day="d1", side="PUT", drop60=50.0)]
        rows = P.excess_rows(bursts, {("d1", "CALL"): [10.0]})
        self.assertEqual([(r["side"], r["excess"]) for r in rows], [("CALL", 40.0)])

    def test_the_bootstrap_is_seeded_and_resamples_days(self):
        bursts, base, days = self.make(80.0, 5.0)
        rows = P.excess_rows(bursts, base)
        a, _ = P.bootstrap(rows, days, resamples=400)
        b, _ = P.bootstrap(rows, days, resamples=400)
        self.assertTrue((a == b).all())
        self.assertEqual(len(a), 400)
        one_day = [dict(r, day=days[0]) for r in rows]
        c, _ = P.bootstrap(one_day, days, resamples=200)
        self.assertEqual(len(set(np.round(c, 9))), 1)                              # one day's bursts only: every resample that has them is the same mean

    def test_resamples_without_a_burst_are_reported_not_hidden(self):
        rows = [dict(day="d1", excess=10.0)]
        e, empty = P.bootstrap(rows, ["d1", "d2", "d3"], resamples=500)
        self.assertGreater(empty, 0)
        self.assertEqual(len(e) + empty, 500)
        self.assertTrue((e == 10.0).all())


class Sealed(unittest.TestCase):
    def test_a_sealed_day_stops_the_run(self):
        with self.assertRaises(SystemExit):
            P.refuse_sealed(["2026-11-23"])
        P.refuse_sealed(list(P.DAYS))

    def test_the_export_must_have_the_listed_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            good = {}
            for name in ("20261130T103004Z", "20261201T103004Z"):
                for d in P.DAYS:
                    folder = root / name / "quotes" / d
                    folder.mkdir(parents=True)
                    (folder / "q.jsonl.gz").write_bytes(b"a" if name == "20261130T103004Z" else b"b")
            ev = lambda content: dict(per_day={d: dict(archive=dict(sha256=__import__("hashlib").sha256(content).hexdigest())) for d in P.DAYS})
            self.assertEqual(P.locate_export(root, "20261130T103004Z", ev(b"a")).name, "20261130T103004Z")
            self.assertEqual(P.locate_export(root, "20261130T103004Z", ev(b"b")).name, "20261201T103004Z")     # replaced: a newer export only on matching hashes
            with self.assertRaises(SystemExit):
                P.locate_export(root, "20261130T103004Z", ev(b"c"))
            (root / "20261130T103004Z" / "quotes" / P.DAYS[0] / "q.jsonl.gz").write_bytes(b"x")
            with self.assertRaises(SystemExit):
                P.locate_export(root, "20261130T103004Z", ev(b"a"))                                           # one day file differs: stop
            with self.assertRaises(SystemExit):
                P.locate_export(root / "missing", "20261130T103004Z", ev(b"a"))


class EndToEnd(Fixture):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.out = P.score_days([DAY], cls.export, cls.conn, {DAY: cls.digest})

    def test_bursts_are_picked_and_measured_as_designed(self):
        rows = {(r["t"], r["side"]): r for r in self.out["bursts"]}
        self.assertEqual(sorted(rows), sorted(S.EXPECTED_BURSTS))
        self.assertEqual({k: r["symbol"] for k, r in rows.items()},
                         {(820, "CALL"): f"NIFTY{DAY}24050CE", (824, "CALL"): f"NIFTY{DAY}24050CE", (850, "PUT"): f"NIFTY{DAY}23950PE", (871, "CALL"): f"NIFTY{DAY}24050CE"})
        self.assertEqual([rows[k]["drop60"] for k in sorted(rows)], [65.0, 32.5, 0.0, 0.0])
        self.assertEqual(self.out["description"]["counts"]["bursts_unpicked"], 0)

    def test_the_baseline_is_both_sides_for_thirty_minutes_and_is_a_pure_function_of_the_ask_path(self):
        base = self.out["base"]
        self.assertEqual(len(base), 60)
        self.assertEqual({(r["t"], r["side"]) for r in base}, {(m, s) for m in P.base_minutes(DAY) for s in ("CALL", "PUT")})
        picked = [r for r in base if r["picked"]]
        self.assertGreater(len(picked), 20)
        self.assertEqual(len(picked) + sum(not r["picked"] for r in base), 60)     # every draw is either measured or counted as unpicked
        for r in picked:
            kind, strike = r["type"], int(r["strike"])
            want = (S.ask_at(kind, strike, r["t"]) - S.ask_at(kind, strike, r["t"] + 1)) * 65
            self.assertAlmostEqual(r["drop60"], want, places=6)

    def test_the_verdict_uses_same_day_same_side_means(self):
        base = {}
        for r in self.out["base"]:
            if r["picked"]:
                base.setdefault((r["day"], r["side"]), []).append(r["drop60"])
        rows = P.excess_rows(self.out["bursts"], base)
        self.assertEqual(len(rows), 4)
        for r in rows:
            self.assertAlmostEqual(r["excess"], r["drop60"] - np.mean(base[(r["day"], r["side"])]))
        self.assertEqual(self.out["verdict"]["outcome"], "UNDERPOWERED")          # four bursts on one day
        self.assertAlmostEqual(self.out["verdict"]["E_naive"], np.mean([r["excess"] for r in rows]))

    def test_the_read_file_hash_and_counts_are_recorded_and_checked(self):
        f = self.out["day_files"][DAY]
        self.assertEqual(f["sha256"], self.digest)
        self.assertEqual(f["unusable_CROSSED"], 1)
        with self.assertRaises(SystemExit):
            P.score_days([DAY], self.export, self.conn, {DAY: "0" * 64})

    def test_the_burst_list_must_equal_the_one_recounted_before_any_quote(self):
        planned = {DAY: dict(bursts=[dict(t=820, side="CALL")])}
        with self.assertRaises(SystemExit):
            P.score_days([DAY], self.export, self.conn, {DAY: self.digest}, planned)
        planned = {DAY: dict(bursts=[dict(t=t, side=s) for t, s in S.EXPECTED_BURSTS])}
        P.score_days([DAY], self.export, self.conn, {DAY: self.digest}, planned)

    def test_the_description_has_every_part_the_plan_asks_for(self):
        d = self.out["description"]
        for key in ("counts", "drop120", "drop60", "by_side", "by_day", "by_time", "by_spread", "cue_set", "concentration", "spread", "position_in_spread",
                    "prints", "touches", "book_age"):
            self.assertIn(key, d)
        self.assertEqual(d["spread"]["engine_cost_ticks_round_trip"], 2)
        self.assertEqual(d["spread"]["bursts_median_ticks"], 10.0)
        self.assertEqual(d["prints"]["paired_n"], 4)
        self.assertEqual(set(d["by_side"]), {"CALL", "PUT"})


if __name__ == "__main__":
    unittest.main()
