"""Multi-resolution and recorder integration checks."""
from contextlib import closing
from dataclasses import asdict, replace
from datetime import date
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import json
import lzma
import sqlite3
import struct

from .audit import audit_bars
from .bar_replay import BarRules, matched_bar_purchase, simulate
from .bar_snapshot import snapshot
from .bars import BarSession, BarTape, BarView, INTERVAL
from .engine import Intent, Settings, View
from .evidence import Calendar, File, IST, Tape
from .recorder import RECORD
from .test_engine import FEE
from .workflow import RESEARCH, digest, execute, plan_at, write_new

CAL = Calendar(1, 5, 120, 200, 240, 320)


def breeze_fixture(path, native=1, gap=None, volume_end=300):
    day = "2026-11-05"
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("""CREATE TABLE candles(kind TEXT, underlying TEXT, expiry TEXT, strike REAL,
                     opt TEXT, interval TEXT, datetime TEXT, open REAL, high REAL, low REAL,
                     close REAL, volume REAL)""")
        for kind in ("index", "option"):
            for t in range(0, 300, native):
                if t == gap:
                    continue
                stamp = f"{day} 00:{t // 60:02d}:{t % 60:02d}"
                option = kind == "option"
                price = (1.20 if t >= 130 else 1.05) if option else 100 + t
                conn.execute("INSERT INTO candles VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                             (kind, "SENSEX", day if option else "", 100 if option else 0,
                              "CE" if option else "", INTERVAL[native], stamp, price, price,
                              price, price, int(t < volume_end)))
    return BarSession(day, "SENSEX", 10, 5, "synthetic fixture", native, 1, None, CAL, FEE,
                      File(path, digest(path)))


def funded_signal(view):
    if view.clock == 120:
        latest = view.latest(view.spot)
        if latest and latest.end <= view.clock - 1:
            return Intent(next(iter(view.options)), 115, "fixture")


class TradeBars(TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=RESEARCH)
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "bars.sqlite"
        self.cfg = Settings(0, hold=10, ttl=5)

    def test_one_ten_sixty_same_native_tape(self):
        tape = BarTape(breeze_fixture(self.path))
        for width in (1, 10, 60):
            rules = BarRules(width, 1)
            row = simulate(tape, self.cfg, rules, funded_signal, period=width)
            audit_bars(tape, self.cfg, rules, row)
            self.assertEqual([o["proxy_open"] for o in row["orders"]], [121, 132])
            self.assertEqual([o["premium"] for o in row["orders"]], [1100, 1150])

    def test_gap_kept_and_no_early_completion(self):
        tape = BarTape(breeze_fixture(self.path, gap=118))
        self.assertEqual(BarView(tape, 120, 10, True).latest(tape.spot).end, 110)
        self.assertEqual(BarView(tape, 121, 10, True).latest(tape.spot).end, 110)
        loose = BarView(tape, 121, 10, False).latest(tape.spot)
        self.assertEqual((loose.end, loose.leaves), (120, 9))

    def test_native_minute_cannot_become_seconds(self):
        tape = BarTape(breeze_fixture(self.path, native=60))
        with self.assertRaisesRegex(ValueError, "Cannot infer"):
            simulate(tape, self.cfg, BarRules(10, 1), funded_signal, period=10)
        cfg = replace(self.cfg, ttl=60)
        def minute_entry(view):
            intent = funded_signal(view)
            return replace(intent, limit=125) if intent is not None else None

        row = simulate(tape, cfg, BarRules(60, 1), minute_entry, period=60)
        self.assertEqual([o["proxy_open"] for o in row["orders"]], [180, 240])
        audit_bars(tape, cfg, BarRules(60, 1), row)

    def test_native_ten_second_table_is_not_resampled(self):
        session = breeze_fixture(self.path, native=10)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""CREATE TABLE expiry_ten_second_v2 AS
                        SELECT underlying, expiry, strike, opt, datetime, open, high, low, close, volume
                        FROM candles WHERE kind='option'""")
            db.execute("DELETE FROM candles WHERE kind='option'")
        tape = BarTape(replace(session, database=File(self.path, digest(self.path))))
        opt, = tape.options
        self.assertEqual(tape.raw[opt][0].end, 10)
        cfg = replace(self.cfg, ttl=10)
        row = simulate(tape, cfg, BarRules(10, 1), funded_signal, period=10)
        self.assertEqual(row["attempts"], {"ENTRY_NONFILL": 1})
        audit_bars(tape, cfg, BarRules(10, 1), row)

    def test_per_intent_entry_deadline_and_recent_view(self):
        tape = BarTape(breeze_fixture(self.path))
        settings, rules = replace(self.cfg, delay=.25), BarRules(1, 1)
        for deadline, expected in ((120, 0), (120.2, 0), (120.9, 1), (121, 1)):
            def entry(view):
                if intent := funded_signal(view):
                    self.assertEqual([bar.end for bar in view.recent(view.spot, 2)], [117, 118, 119])
                    return replace(intent, anchor=120, entry_deadline=deadline)
            row = simulate(tape, settings, rules, entry, period=1)
            audit_bars(tape, settings, rules, row)
            self.assertEqual(len(row["trace"]), expected)
            self.assertEqual(bool(row["orders"]), deadline == 121)
            if expected:
                self.assertEqual((row["trace"][0]["ttl"], row["trace"][0]["anchor"]), (deadline, 120))
        row["trace"][0]["entry_deadline"] = 120.9
        with self.assertRaisesRegex(ValueError, "buy window"):
            audit_bars(tape, settings, rules, row)

    def test_matched_buy_and_filled_exit_state(self):
        tape = BarTape(breeze_fixture(self.path))
        rules = BarRules(1, 1)
        base = simulate(tape, self.cfg, rules, funded_signal, period=1)
        buy = base["orders"][0]
        intent = funded_signal(BarView(tape, 120, 1, True))
        def overlay(view, pos):
            self.assertEqual((view.clock, pos.entered, pos.units, pos.premium, pos.fees),
                             (buy["proxy_open"], buy["proxy_open"], buy["units"], buy["premium"], buy["fees"]))
            def exit_check(now, value):
                if now.clock == pos.entered + 3:
                    self.assertEqual(value, 960)
                    return "FIXTURE_OVERLAY"
            return exit_check
        match = matched_bar_purchase(tape, self.cfg, rules, 120, intent, buy, filled_exit_policy=overlay)
        audit_bars(tape, self.cfg, rules, match)
        self.assertEqual(match["orders"][0], buy)
        self.assertEqual(match["trace"][0]["exit"]["reason"], "FIXTURE_OVERLAY")
        with self.assertRaisesRegex(ValueError, "Matched bar purchase differs"):
            matched_bar_purchase(tape, self.cfg, rules, 120, intent, buy | {"fees": -1})

    def test_missing_sale_carries_inventory_and_cash(self):
        tape = BarTape(breeze_fixture(self.path, volume_end=125))
        row = simulate(tape, self.cfg, BarRules(1, 1), funded_signal, period=1)
        self.assertEqual((len(row["orders"]), row["open_lots"], row["sweep"]), (1, 1, 0))
        audit_bars(tape, self.cfg, BarRules(1, 1), row)
        row["orders"][0]["proxy_open"] += 1
        with self.assertRaisesRegex(ValueError, "Bar proxy fill"):
            audit_bars(tape, self.cfg, BarRules(1, 1), row)

    def test_bar_workflow_count_snapshot_and_audited_run(self):
        session = breeze_fixture(self.path)
        opts = dict(underlying=session.underlying, day=session.date)
        mirror = self.path.with_name("mirror.sqlite")
        digest_before = digest(self.path)
        sha = snapshot(self.path, mirror, [(opts["underlying"], opts["day"])], 1)
        self.assertEqual(digest(self.path), digest_before)
        narrow = self.path.with_name("spot-and-options.sqlite")
        indexed_hash = snapshot(self.path, narrow, [(opts["underlying"], opts["day"])], 1,
                                spot_and_options=True)
        self.assertEqual(indexed_hash, sha)
        manifest = asdict(replace(session, database=File(mirror, sha)))
        manifest["database"]["path"] = mirror.name
        write_new(self.path.with_name("session.json"), manifest | {"format": "breeze-sqlite-v1"})
        self.path.with_name("rules.py").write_text(
            "from docs.research.simulation.expiry_replay.engine import Intent\n"
            "def make_bar_entry(params):\n"
            "    return lambda view: Intent(next(iter(view.options)), 115, 'bar') if view.clock == 120 else None\n",
            encoding="utf-8",
        )
        plan = self.path.with_name("study.json")
        spec = dict(family="bars", registration="isolated fixture", sessions=["session.json"],
                    arms={"ten": {"policy": "rules.py", "schedule": {"period": 10},
                                  "settings": asdict(self.cfg),
                                  "bar_rules": dict(feature_seconds=10, slippage_ticks=1)}})
        write_new(plan, spec)
        count = next(iter(execute(plan_at(plan), count=True).values()))
        result = next(iter(execute(plan_at(plan)).values()))
        self.assertEqual(count["cues"], 1)
        self.assertEqual(result["fidelity"], "TRADE_BAR_PROXY")
        self.assertEqual(len(result["orders"]), 2)

    def test_sealed_2023_not_opened(self):
        s = breeze_fixture(self.path)
        with self.assertRaisesRegex(PermissionError, "Sealed NIFTY"):
            BarTape(replace(s, date="2023-12-28", underlying="NIFTY"), allow_prospective=True)


class RawRecorder(TestCase):
    def test_sealed_chunk_decode_hash_and_native_clocks(self):
        from .evidence import Session

        with TemporaryDirectory() as folder:
            out = Path(folder)
            day = "2026-11-17"
            epoch = (date.fromisoformat(day) - date(1970, 1, 1)).days * 86400 - IST
            roster = [
                dict(token=265, type="INDEX", underlying="NIFTY 50"),
                dict(token=2, type="FUT", underlying="NIFTY"),
                dict(token=258, type="CE", underlying="NIFTY", strike=20000,
                     expiry=day, lot_size=10, tick_size=.05),
            ]
            raw = []
            for m in roster:
                m["added_at"] = day + "T00:00:00+05:30"
                is_index = m["type"] == "INDEX"
                for t in (100, 101):
                    p = bytearray(32 if is_index else 184)
                    struct.pack_into(">II", p, 0, m["token"], 105)
                    struct.pack_into(">I", p, 28 if is_index else 60, epoch + t)
                    if not is_index:
                        struct.pack_into(">IIH", p, 64, 20, 100, 1)
                        struct.pack_into(">IIH", p, 124, 20, 105, 1)
                    raw.append(RECORD.pack((epoch + t) * 10**9, len(p)) + p)
            chunk = out / "chunk-000000-1.bin.xz"
            chunk.write_bytes(lzma.compress(b"".join(raw)))
            manifest = out / "manifest.json"
            manifest.write_text(json.dumps(dict(complete=True, format="kite-full-v1",
                chunks={chunk.name: dict(sha256=sha256(chunk.read_bytes()).hexdigest(), records=6)})))
            instruments = out / "instruments.jsonl"
            instruments.write_text("\n".join(map(json.dumps, roster)), encoding="utf-8")
            session = Session(day, "NIFTY", "NIFTY 50", 2, 10, 5, 50, 4, CAL, FEE, None,
                              File(instruments, digest(instruments)), File(manifest, digest(manifest)),
                              format="tr01-kite-full-v1")
            tape = Tape(session)
            option, = tape.options
            self.assertEqual(tape.row(option, 0).bid, ((100, 20),))
            self.assertEqual(View(tape, 101).recent_bars(option, 1, 1)[101][3], 1.05)
            chunk.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Recorder manifest hash"):
                Tape(session)
