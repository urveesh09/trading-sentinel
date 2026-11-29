from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

import archives
import benchmark
import forward
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, simulate
from docs.research.simulation.expiry_replay.bars import BarTape
from docs.research.simulation.expiry_replay.engine import Settings
from docs.research.simulation.expiry_replay.evidence import Calendar
from docs.research.simulation.expiry_replay.test_bars import breeze_fixture


class StudyTests(TestCase):
    def test_archive_selects_only_admitted_rows(self):
        day = "2026-11-17"
        rows = {"2024-01-11": {"secret": 1}, day: {"value": 2}}
        wrapped = json.dumps({"times": rows, "list": [
            dict(day=key, **value) for key, value in rows.items()]}, indent=2)
        with patch.object(json, "loads", wraps=json.loads) as loader:
            self.assertEqual(archives.day_map(archives.section(wrapped, ("times",)), {day}, 2),
                             {day: {"value": 2}})
            self.assertEqual(archives.day_list(archives.section(wrapped, ("list",)), {day}, 2),
                             {day: {"day": day, "value": 2}})
            self.assertTrue(all("secret" not in x.args[0] for x in loader.call_args_list))
        for fn in (archives.legacy_orders, archives.owner_orders, archives.archived_theses, archives.reachable):
            with self.assertRaises(PermissionError):
                fn("NIFTY", {"2024-01-11"})

    def test_frozen_cues_reject_clock_or_identity_drift(self):
        day = "2026-11-17"
        row = {"exact_p21": True, "p21": [{"clock": 781, "side": 1}], "e032": [(781, -1)]}
        record = dict(day=day, index="NIFTY", source="P21", minute=781, side=1,
                      observed_at=day + "T13:01:00+05:30")
        self.assertEqual(benchmark.events("NIFTY", day, row, {"market": {"i": record}}),
                         {"E03.2_RAW": [(46860, -1)], "P21_ARCHIVED_THESIS": [(46860, 1)]})
        with self.assertRaisesRegex(ValueError, "discrepancy"):
            benchmark.events("NIFTY", day, row, {"market": {"i": record | {"side": -1}}})
        self.assertEqual(benchmark.group([(120, 1), (180, 1), (240, -1), (360, -1)]), 3)

    def test_common_policy_funded_nonfill_and_unresolved(self):
        names = benchmark.SOURCES
        rules = BarRules(60, 1)
        settings = Settings(.25, hold=10, ttl=60)
        for scenario in ("closed", "nonfill", "unresolved"):
            with self.subTest(scenario=scenario), TemporaryDirectory() as folder:
                source = breeze_fixture(Path(folder) / "seed.sqlite", native=60)
                tape = BarTape(replace(source, availability_lag=0,
                               calendar=Calendar(1, 6, 120, 200, 300, 420)))
                token = next(iter(tape.options))
                tape.meta[token]["strike"] = 200
                rows = tape.raw[token]
                prices = tuple(replace(b, open=1.05, close=1.05, low=1.05, high=1.05,
                                       volume=0 if scenario == "unresolved" and b.start > 180 else b.volume)
                               if scenario != "nonfill" else b for b in rows)
                tape.raw[token] = prices
                results = []
                for name in names:
                    book = simulate(tape, settings, rules, benchmark.policy(tape, name, [(120, 1)]), period=60)
                    audit_bars(tape, settings, rules, book)
                    results.append((len(book["orders"]), book["open_lots"], book["realized_net"]))
                self.assertEqual(results[0], results[1])
                self.assertEqual(results[0][:2], {"closed": (2, 0), "nonfill": (0, 0),
                                                 "unresolved": (1, 1)}[scenario])

    def test_scoreboard_rejects_old_and_duplicate_dates_before_receipt(self):
        sources = {forward.PRIMARY: {}}
        row = dict(date="2026-11-29", index="NIFTY", calendar_attestation="test",
                   books={forward.PRIMARY: None})
        with patch.object(forward, "receipt", side_effect=AssertionError("opened receipt")):
            with self.assertRaises(PermissionError):
                forward.summarize([row], "2026-11-29", sources)
            with self.assertRaises(ValueError):
                forward.summarize([row, row], "2026-11-27", sources)
        empty = forward.summarize([row], "2026-11-27", sources)
        self.assertEqual(empty["expected_expiries"], 1)
        self.assertIsNone(empty["economic_review_through"])
        self.assertEqual(empty["mechanics_complete"], [])

    def test_forward_horizon_uses_distinct_session_keys_and_never_zeros_missing(self):
        sources = {forward.PRIMARY: {}, "secondary": {}}
        rows = [dict(date=f"2026-12-{d:02}", index="NIFTY", calendar_attestation="fixture",
                     books={forward.PRIMARY: {}, "secondary": None}) for d in range(1, 22)]
        outcome = {"net_paise": 100, "closed": 1, "open_lots": 0, "risk_peak_paise": 250}
        fake = Mock(side_effect=lambda _, __, row, *args: None if row is None else
                    {"ordinary": outcome, "adverse": outcome})
        with patch.object(forward, "receipt", fake):
            report = forward.summarize(rows, "2026-11-29", sources)
        self.assertEqual(report["economic_review_through"], ("2026-12-20", "NIFTY"))
        self.assertEqual(len(report["mechanics_complete"]), 10)
        self.assertEqual(report["known_net_paise"]["NIFTY/P21-10K/ordinary"], 2000)
        self.assertEqual(report["unknown_sessions"]["NIFTY/secondary/ordinary"], 20)
