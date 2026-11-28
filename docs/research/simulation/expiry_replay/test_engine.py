"""Regression tests through the score entry points with deterministic evidence."""
from dataclasses import asdict, replace
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import json
import subprocess
import sys

import numpy as np

from .audit import audit
from .engine import (Cue, Intent, Settings, View, confirmed_boundary, matched_purchase, replay,
                     replay_cues)
from .evidence import Calendar, File, IST, Quote, Session, Tape, Tariff
from . import workflow

CLOCKS = Calendar(1, 3, 100, 119, 123, 128)
FEE = Tariff(20, .01, .02, 10, "synthetic")


def fixture_row(clock, bid=100, ask=105, qty=20, *, exch=None, trade=99):
    return clock, bid, ask, qty, int(clock) if exch is None else exch, trade


def synthetic(folder, quotes, *, spot=(), late=False, day="2026-11-05", underlying="SENSEX"):
    folder = Path(folder)
    paths = [folder / name for name in ("packets.npz", "instruments.jsonl", "export.json")]
    epoch = (date.fromisoformat(day) - date(1970, 1, 1)).days * 86400 - IST
    roster = [
        dict(token=1, type="INDEX", underlying=underlying if underlying == "SENSEX" else "NIFTY 50"),
        dict(token=2, type="FUT", underlying=underlying),
        dict(token=3, type="CE", underlying=underlying, expiry=day, strike=100,
             lot_size=10, tick_size=.05),
    ]
    streams = {1: list(spot) or [fixture_row(100), fixture_row(127)],
               2: [fixture_row(100)], 3: quotes}
    if late:
        roster.append(dict(roster[-1], token=4, strike=105))
        streams[4] = [fixture_row(108), fixture_row(109)]
    arrays = {}
    for m in roster:
        t = m["token"]
        m["added_at"] = day + ("T00:01:48+05:30" if t == 4 else "T00:00:00+05:30")
        r = streams[t]
        p = f"{t}_"
        arrays[p + "recv"] = np.array([epoch * 10**9 + round(a[0] * 1e9) for a in r], dtype="int64")
        arrays[p + "exch"] = np.array([epoch + a[4] for a in r], dtype="int64")
        arrays[p + "ltp"] = np.array([a[5] for a in r], dtype="float64")
        if t > 2:
            for side, col in (("b", 1), ("a", 2)):
                arrays[p + side + "p"] = np.array([[a[col] / 100, 0, 0, 0, 0] for a in r])
                arrays[p + side + "q"] = np.array([[a[3] if a[col] else 0, 0, 0, 0, 0] for a in r])
    np.savez(paths[0], **arrays)
    paths[1].write_text("\n".join(map(json.dumps, roster)), encoding="utf-8")
    paths[2].write_text("{}", encoding="utf-8")
    return Session(day, underlying, roster[0]["underlying"], 2, 10, 5, 5, 4, CLOCKS, FEE,
                   *(File(path, workflow.digest(path)) for path in paths))


def one_signal(view):
    if view.clock == 100:
        return Intent(3, 110, "test")


class Dispatch(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.settings = Settings(.25, hold=3)

    def score(self, quotes, settings=None, **kwargs):
        tape = Tape(synthetic(self.folder, quotes))
        settings = settings or self.settings
        row = replay(tape, settings, one_signal, tokens=(3,), **kwargs)
        audit(tape, settings, row)
        return tape, row

    def test_funded_and_matched_cash(self):
        tape, row = self.score([fixture_row(100), fixture_row(101), fixture_row(104),
                                fixture_row(105, 130, 135)])
        buy, sell = row["orders"]
        self.assertEqual([(x["recv"], x["units"], x["fees"]) for x in (buy, sell)],
                         [(101, 10, 30), (105, 10, 46)])
        self.assertEqual(row["realized_net"], 174)
        self.assertEqual(row["cash"], 3_000_174)
        self.assertEqual(row["retained_cash"], 3_000_087)
        paired = matched_purchase(tape, self.settings, row["trace"][0], buy)
        self.assertEqual(paired, row)
        with self.assertRaisesRegex(ValueError, "Matched purchase differs"):
            matched_purchase(tape, self.settings, row["trace"][0], buy | {"units": 20})

    def test_first_packet_and_ttl_nonfill(self):
        q = [fixture_row(100), fixture_row(101, 115, 120), fixture_row(102),
             fixture_row(105), fixture_row(106)]
        _, a = self.score(q, replace(self.settings, fill_mode="first_packet"))
        _, b = self.score(q)
        self.assertEqual(a["attempts"], {"ENTRY_NONFILL": 1})
        self.assertEqual(a["final_risk"]["used"], 0)
        self.assertEqual(b["orders"][0]["recv"], 102)

    def test_same_receipt_is_not_a_fill_even_at_zero_delay(self):
        _, row = self.score([fixture_row(100), fixture_row(100), fixture_row(103)], Settings(0))
        self.assertEqual(row["orders"], [])
        self.assertEqual(row["trace"][0]["result"], "NONFILL")

    def test_per_intent_entry_deadline(self):
        tape = Tape(synthetic(self.folder, [fixture_row(100), fixture_row(101), fixture_row(105)]))
        for deadline, funded in ((100, False), (100.2, False), (100.9, False), (101, True)):
            cue = Cue(100, 0, Intent(3, 110, "deadline", anchor=100, entry_deadline=deadline))
            row = replay_cues(tape, [cue], self.settings)
            audit(tape, self.settings, row)
            self.assertEqual(bool(row["orders"]), funded)
            if deadline > 100.25:
                self.assertEqual(row["trace"][0]["ttl"], deadline)
                self.assertEqual(row["trace"][0]["cue"]["intent"]["anchor"], 100)
            else:
                self.assertEqual(row["attempts"], {"NO_ENTRY_HEADROOM": 1})
        row["trace"][0]["cue"]["intent"]["anchor"] = 101
        with self.assertRaisesRegex(ValueError, "anchor"):
            audit(tape, self.settings, row)
        with self.assertRaisesRegex(ValueError, "deadline"):
            Intent(3, 110, "invalid", entry_deadline=float("nan"))

    def test_expired_and_stale_packets_do_not_fill(self):
        _, row = self.score([fixture_row(100), fixture_row(101, exch=95), fixture_row(103)])
        self.assertEqual(row["orders"], [])
        self.assertEqual(row["trace"][0]["result"], "NONFILL")

    def test_no_late_entry_or_sale(self):
        tape = Tape(synthetic(self.folder, [fixture_row(118), fixture_row(121),
                                            fixture_row(123), fixture_row(128), fixture_row(129)]))
        cue = Cue(118, 0, Intent(3, 110, "last"))
        row = replay_cues(tape, [cue], Settings(3))
        self.assertEqual([(x["recv"], x["reason"]) for x in row["orders"]], [(121, None), (128, "FLAT")])
        audit(tape, Settings(3), row)
        with self.assertRaisesRegex(ValueError, "arrival headroom"):
            replay_cues(tape, [cue], Settings(5))

    def test_unresolved_carries_full_risk_and_no_sweep(self):
        _, row = self.score([fixture_row(100), fixture_row(101), fixture_row(105, bid=0),
                             fixture_row(128, bid=0), fixture_row(129)])
        self.assertEqual(len(row["orders"]), 1)
        self.assertEqual(row["open_lots"], 1)
        self.assertEqual(row["final_risk"]["used"], 1100)
        self.assertEqual(row["sweep"], 0)
        self.assertEqual(row["attempts"], {"UNRESOLVED_EXIT": 1})

    def test_sliced_live_whole_lots_and_unchanged_bid_cannot_refill(self):
        qs = [fixture_row(100), fixture_row(101), fixture_row(105, qty=10),
              fixture_row(106, qty=10), fixture_row(107, 95, 105, qty=10)]
        cfg = replace(self.settings, sizing="full", sale_mode="sliced")
        _, row = self.score(qs, cfg)
        self.assertEqual([(x["recv"], x["units"]) for x in row["orders"]], [(101, 20), (105, 10), (107, 10)])
        _, whole = self.score(qs, replace(cfg, sale_mode="whole"))
        self.assertEqual(whole["open_lots"], 2)
        self.assertEqual(whole["closed_campaigns"], 0)

    def test_full_size_preserves_cash_and_fees(self):
        _, row = self.score([fixture_row(100), fixture_row(101), fixture_row(105)],
                            replace(self.settings, sizing="full", allowance=1500))
        self.assertEqual(row["orders"][0]["units"], 10)
        self.assertLessEqual(row["risk_peak"], 1500)

    def test_prefix_menu_and_cross_token_ties(self):
        tape = Tape(synthetic(self.folder, [fixture_row(100), fixture_row(108)], late=True))
        before = View(tape, 100, tape.row(1, 0))
        self.assertEqual(set(before.options), {3})
        self.assertIsNone(before.quote(3))
        self.assertEqual(list(before.history(3, 20)), [])
        self.assertEqual(View(tape, 108, tape.row(4, 0)).quote(4).recv, 108)
        self.assertEqual(set(View(tape, 109).options), {3, 4})

    def test_future_tail_does_not_change_prior_decisions(self):
        plans = []
        for end in (0, 1):
            rows = [fixture_row(100), fixture_row(101), fixture_row(110, 110 + end * 5)]
            tape = Tape(synthetic(self.folder, rows))
            observed = []

            def enter(view):
                if view.clock <= 101:
                    observed.append((view.clock, tuple(q.recv for q in view.history(3, 10)),
                                     tuple(view.bars(view.spot)), tuple(view.options)))
                return one_signal(view)

            replay(tape, self.settings, enter, tokens=(3,))
            plans.append(observed)
        self.assertEqual(*plans)

    def test_scheduled_checks_see_only_completed_minutes(self):
        spot = [fixture_row(t, trade=t) for t in range(0, 123)]
        session = synthetic(self.folder, [fixture_row(119), fixture_row(120)], spot=spot)
        tape = Tape(replace(session, calendar=Calendar(1, 3, 120, 121, 123, 128)))
        seen = []
        replay(tape, self.settings, lambda view: seen.append(dict(view.bars(view.spot))), period=60, first=0)
        self.assertEqual(seen[-1][2], (60., 119., 60., 119.))
        self.assertNotIn(2, seen[-2])

    def test_received_depth_reuses_tape_across_one_ten_sixty_second_checks(self):
        session = synthetic(self.folder, [fixture_row(119), fixture_row(120), fixture_row(121),
                                          fixture_row(125)])
        tape = Tape(replace(session, calendar=Calendar(1, 3, 120, 121, 126, 130)))

        def enter(view):
            if view.clock == 120 and view.quote(3) is not None:
                return Intent(3, 110, "checked")

        for width in (1, 10, 60):
            row = replay(tape, self.settings, enter, period=width)
            self.assertEqual([o["recv"] for o in row["orders"]], [121, 125])
            audit(tape, self.settings, row)

    def test_independent_audit_detects_tampering(self):
        tape, row = self.score([fixture_row(100), fixture_row(101), fixture_row(105)])
        row["orders"][-1]["fees"] += 1
        with self.assertRaisesRegex(ValueError, "Fee mismatch"):
            audit(tape, self.settings, row)

    def test_independent_audit_rejects_plausible_skipped_entry(self):
        tape, row = self.score([fixture_row(100), fixture_row(101), fixture_row(102), fixture_row(105)])
        order = row["orders"][0]
        order.update(packet=2, recv=102, exch=102)
        with self.assertRaisesRegex(ValueError, "First eligible execution"):
            audit(tape, self.settings, row)

    def test_bound_hash_and_reserved_inputs_checked_before_decode(self):
        session = synthetic(self.folder, [fixture_row(100)])
        with self.assertRaisesRegex(PermissionError, "Prospective"):
            Tape(replace(session, exposure="PROSPECTIVE"))
        session.instruments.path.write_text("modified", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            Tape(session)

    def test_source_dispatch_rejects_future_and_decreasing_intents(self):
        tape = Tape(synthetic(self.folder, [fixture_row(100), fixture_row(110)]))
        invalid = Cue(100, 1, Intent(3, 110, "future"))
        row = replay_cues(tape, [invalid], self.settings)
        self.assertEqual(row["attempts"], {"NO_FRESH_DECISION_QUOTE": 1})
        with self.assertRaisesRegex(ValueError, "causal order"):
            replay_cues(tape, [invalid, replace(invalid, clock=99)], self.settings)

    def test_explicit_archive_mode_for_confirmed_exit_tie(self):
        quotes = [fixture_row(100), fixture_row(101), fixture_row(102, 110, 115),
                  fixture_row(103, 90, 105), fixture_row(104, 90, 105), fixture_row(106, 90, 105)]
        index = [fixture_row(102, trade=98), fixture_row(103, trade=97), fixture_row(104, trade=96)]
        tape = Tape(synthetic(self.folder, quotes, spot=index))
        cue = Cue(100, 0, Intent(3, 110, "boundary", boundary=99, direction=1))
        cfg = replace(self.settings, hold=5)
        kwargs = dict(exit_tokens=(tape.spot,), exit_policy=confirmed_boundary)
        a = replay_cues(tape, [cue], cfg, **kwargs)
        b = replay_cues(tape, [cue], replace(cfg, exit_same_receipt_batch=True), **kwargs)
        self.assertEqual((a["orders"][1]["decision"], b["orders"][1]["decision"]), (104, 103))


class Workflow(TestCase):
    def test_normal_count_freeze_run_and_mutation_refusal(self):
        with TemporaryDirectory(dir=workflow.RESEARCH) as folder:
            folder = Path(folder)
            session = synthetic(folder, [fixture_row(100), fixture_row(101), fixture_row(105)])
            manifest = asdict(session)
            for name in ("packet", "instruments", "export_manifest"):
                manifest[name]["path"] = manifest[name]["path"].name
            workflow.write_new(folder / "session.json", manifest | {"format": "tr01-npz-v1"})
            rules = folder / "rules.py"
            rules.write_text(
                "from docs.research.simulation.expiry_replay.engine import Intent\n"
                "def make_entry(params):\n"
                "    return lambda view: Intent(3, 110, 'fixture') if view.clock == 100 else None\n",
                encoding="utf-8",
            )
            plan = folder / "study.json"
            workflow.write_new(plan, dict(family="fixture", registration="one isolated fixture",
                                           sessions=["session.json"], arms={"baseline": {
                "policy": "rules.py", "schedule": {"events": [3]},
                "settings": dict(delay=.25, hold=3),
            }}))
            output = folder / "result.json"
            sealed = folder / "freeze.json"

            def command(action, source, dest):
                with mock.patch.object(sys, "argv", ["workflow", action, str(source), "--out", str(dest)]):
                    workflow.main()

            command("count", plan, folder / "counts.json")
            command("freeze", plan, sealed)
            with mock.patch.object(workflow, "committed") as guard:
                command("run", sealed, output)
                guard.assert_called_once_with(sealed)
            result = workflow.read(output)["books"]
            self.assertEqual(len(next(iter(result.values()))["orders"]), 2)
            with self.assertRaises(FileExistsError):
                command("freeze", plan, sealed)
            rules.write_text("# amended\n", encoding="utf-8")
            with mock.patch.object(workflow, "committed"):
                with self.assertRaisesRegex(ValueError, "differ from the committed freeze"):
                    command("run", sealed, folder / "different.json")

    def test_commit_guard_accepts_only_current_committed_freeze(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "freeze.json"

            def git(*args):
                return subprocess.run(["git", *args], cwd=tmp, check=True, capture_output=True)

            git("init", "-q")
            path.write_text("{}", encoding="utf-8")
            git("add", "freeze.json")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
            with mock.patch.object(workflow, "ROOT", Path(tmp)):
                workflow.committed(path)
                path.write_text("[]", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Commit the exact freeze"):
                    workflow.committed(path)
