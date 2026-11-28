"""Blocking checks for the opt-in parity underlying and the last-print buy stress."""
from contextlib import closing
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import sqlite3

from .audit import audit_bars
from .bar_replay import BarRules, simulate
from .bar_snapshot import mixed_snapshot
from .bars import BarTape, BarView
from .cp_underlying import FORMAT, ParityBarTape, ParitySession
from .engine import Intent, Settings
from .evidence import Calendar, File
from .test_bars import breeze_fixture, funded_signal
from .test_engine import FEE
from .workflow import RESEARCH, digest, execute, plan_at, write_new

DAY = "2026-11-05"
CAL = Calendar(555, 900, 33420, 33600, 33700, 33760)
COLUMNS = "kind, underlying, expiry, strike, opt, interval, datetime, open, high, low, close, volume, oi"


def stamp(second):
    return f"{DAY} {second // 3600:02d}:{second // 60 % 60:02d}:{second % 60:02d}"


def option(strike, side, second, close, volume=1, open_=None):
    open_ = close if open_ is None else open_
    return ("option", "SENSEX", DAY, strike, side, "1second", stamp(second), open_,
            max(open_, close), min(open_, close), close, volume, 0)


def index(second, price, interval="1minute"):
    return ("index", "SENSEX", "", 0, "", interval, stamp(second), price, price + 1, price - 1,
            price, 0, 0)


def archive(path, rows):
    """Same table shape as the Breeze archive, including its oi column."""
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("""CREATE TABLE candles(kind TEXT, underlying TEXT, expiry TEXT, strike REAL,
                     opt TEXT, interval TEXT, datetime TEXT, open REAL, high REAL, low REAL,
                     close REAL, volume REAL, oi REAL,
                     PRIMARY KEY(kind, underlying, expiry, strike, opt, interval, datetime))""")
        conn.executemany(f"INSERT INTO candles ({COLUMNS}) VALUES ({', '.join('?' * 13)})", rows)


def legs_and_minutes():
    """Strike 100: ages 0/1, a zero-volume bar and one-sided seconds."""
    call = [(33300, 10.0, 1), (33303, 11.0, 1), (33304, 12.0, 0), (33310, 13.0, 1)]
    put = [(33300, 5.0, 1), (33301, 6.0, 1), (33303, 5.5, 1), (33305, 7.0, 1), (33310, 5.0, 1),
           (33312, 8.0, 1)]
    rows = [option(100, "CE", *item) for item in call] + [option(100, "PE", *item) for item in put]
    rows += [option(110, "CE", 33300, 2.0), option(110, "PE", 33300, 12.0)]
    rows += [index(33300, 105.0), index(33360, 106.0), index(33420, 107.0), index(33480, 108.0)]
    return rows


class Fixture(TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=RESEARCH)
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.count = 0

    def session(self, rows, **changes):
        self.count += 1
        source = self.folder / f"archive{self.count}.sqlite"
        archive(source, rows)
        target = self.folder / f"mixed{self.count}.sqlite"
        sha, _ = mixed_snapshot(source, target, "SENSEX", DAY)
        values = dict(date=DAY, underlying="SENSEX", lot_units=10, tick_paise=5, lot_basis="fixture",
                      native_seconds=1, availability_lag=1, future_expiry=None, calendar=CAL,
                      tariff=FEE, database=File(target, sha))
        return ParitySession(**(values | changes))

    def tape(self, rows):
        return ParityBarTape(self.session(rows))


class Underlying(Fixture):
    def test_leg_age_zero_volume_and_missing_leg(self):
        tape = self.tape(legs_and_minutes())
        series = {bar.end: round(bar.close * 100) for bar in tape.raw[tape.spot]}
        # 33305 uses the call aged one second: its zero-volume 12.00 bar is ignored.
        self.assertEqual(series, {33301: 10500, 33302: 10400, 33304: 10550, 33305: 10550,
                                  33311: 10800, 33312: 10800})
        for bar in tape.raw[tape.spot]:
            self.assertEqual((bar.open, bar.high, bar.low, bar.volume, bar.start), (None,) * 4 + (bar.end - 1,))
        self.assertEqual(BarView(tape, 33305, 1, True).latest(tape.spot).end, 33304)
        self.assertEqual(tape.parity["open"], 105.0)
        self.assertEqual(BarView(tape, 33306, 1, True).latest(tape.spot).end, 33305)

    def test_underlying_is_the_left_to_right_double(self):
        # (100 + 0.35) - 0.2 and 100 + (0.35 - 0.2) are different doubles.
        rows = legs_and_minutes() + [option(100, "CE", 33380, 0.35), option(100, "PE", 33380, 0.2)]
        value = self.tape(rows).raw[1][-1].close
        self.assertEqual((value, round(value * 100)), ((100 + 0.35) - 0.2, 10015))
        self.assertNotEqual(value, 100.15)

    def test_strike_needs_both_legs_before_0916_and_ties_go_lower(self):
        rows = legs_and_minutes()
        # 105 is nearest O but its put first prints at 09:16:00; a zero-volume print does not count.
        rows += [option(105, "CE", 33310, 6.0), option(105, "PE", 33320, 6.0, 0),
                 option(105, "PE", 33360, 6.0)]
        tape = self.tape(rows)
        self.assertEqual((tape.parity["strike"], tape.parity["open_paise"], tape.parity["eligible_strikes"]),
                         (100, 10500, 2))
        rows += [option(105, "CE", 33359, 6.0), option(105, "PE", 33359, 6.0)]
        self.assertEqual(self.tape(rows).parity["strike"], 105)

    def test_later_bars_cannot_change_earlier_underlying(self):
        rows = legs_and_minutes()
        base = self.tape(rows)
        for cut in (33302, 33305, 33311):
            changed = [row[:7] + (50.0, 50.0, 50.0, 50.0) + row[11:] if row[0] == "option" and
                       row[6] >= stamp(cut) else row for row in rows]
            changed += [option(100, "CE", 33400, 90.0), option(100, "PE", 33400, 1.0)]
            other = self.tape(changed)
            before = [bar for bar in base.raw[base.spot] if bar.end <= cut]
            self.assertEqual([bar for bar in other.raw[other.spot] if bar.end <= cut], before)
            self.assertEqual(other.parity["strike"], base.parity["strike"])

    def test_opening_reference_is_hidden_before_0916(self):
        tape = self.tape(legs_and_minutes())
        self.assertIsNone(BarView(tape, 33359, 1, True).parity)
        self.assertEqual(BarView(tape, 33360, 1, True).parity["open_paise"], 10500)

    def test_minute_close_visible_only_after_end_plus_lag(self):
        tape = self.tape(legs_and_minutes())
        minute = BarView(tape, 33420, 1, True).minute_index
        self.assertEqual(BarView(tape, 33420, 1, True).latest(minute, 60).start, 33300)
        self.assertEqual(BarView(tape, 33421, 1, True).latest(minute, 60).start, 33360)
        self.assertEqual([b.start for b in BarView(tape, 33481, 1, True).bars(minute, 60)],
                         [33300, 33360, 33420])
        for token, width in ((minute, 1), (minute, 120), (tape.spot, 10)):
            with self.assertRaises(ValueError):
                BarView(tape, 33481, 1, True).latest(token, width)

    def test_prospective_session_needs_explicit_flag(self):
        session = self.session(legs_and_minutes(), exposure="PROSPECTIVE")
        with self.assertRaisesRegex(PermissionError, "Prospective"):
            ParityBarTape(session)
        self.assertTrue(ParityBarTape(session, allow_prospective=True).options)

    def test_snapshot_is_copy_only_repeatable_and_native_index_refused(self):
        rows = legs_and_minutes() + [index(33300, 105.0, "1second"), index(33301, 105.0, "1second"),
                                     ("option", "SENSEX", DAY, 100, "CE", "1minute", stamp(33300),
                                      1, 1, 1, 1, 1, 0)]
        source = self.folder / "source.sqlite"
        archive(source, rows)
        original = digest(source)
        first, counts = mixed_snapshot(source, self.folder / "one.sqlite", "SENSEX", DAY)
        second, _ = mixed_snapshot(source, self.folder / "two.sqlite", "SENSEX", DAY)
        self.assertEqual((first, digest(source)), (second, original))
        self.assertEqual(counts, {"index": 4, "option": 12})
        with self.assertRaisesRegex(PermissionError, "Prospective"):
            mixed_snapshot(source, self.folder / "three.sqlite", "SENSEX", DAY, exposure="PROSPECTIVE")
        with closing(sqlite3.connect(self.folder / "one.sqlite")) as conn, conn:
            conn.execute("INSERT INTO candles VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                         index(33301, 105.0, "1second")[:12])
        bad = self.session(legs_and_minutes(),
                           database=File(self.folder / "one.sqlite", digest(self.folder / "one.sqlite")))
        with self.assertRaisesRegex(ValueError, "unexpected evidence"):
            ParityBarTape(bad)


def stress_rows():
    """The call falls from a 1.20 decision close to a 1.05 next open."""
    rows = [option(100, "CE", 33300, 1.2), option(100, "PE", 33300, 1.0), index(33300, 100.0),
            index(33360, 100.0)]
    rows += [option(100, "CE", 33428, 1.2)]  # ends 33429, visible at 33430
    rows += [option(100, "CE", t, 1.05) for t in range(33431, 33460)]
    return rows


class LastPrintStress(Fixture):
    settings = Settings(0, hold=10, ttl=5)

    def run_book(self, tape, limit, stressed):
        rules = BarRules(1, 1, no_better_than_last=stressed)

        def enter(view):
            if view.clock == 33430:
                return Intent(view.parity["ce"], limit, "fixture")
        row = simulate(tape, self.settings, rules, enter, period=1)
        audit_bars(tape, self.settings, rules, row)
        return rules, row

    def test_dispatcher_and_audit_apply_the_same_rule(self):
        tape = self.tape(stress_rows())
        plain_rules, plain = self.run_book(tape, 130, False)
        rules, stressed = self.run_book(tape, 130, True)
        self.assertEqual([plain["orders"][0]["premium"], stressed["orders"][0]["premium"]], [1100, 1250])
        self.assertEqual(plain["orders"][1]["premium"], stressed["orders"][1]["premium"])
        self.assertEqual([plain["trace"][0]["decision_close"], stressed["trace"][0]["decision_close"]],
                         [1.2, 1.2])
        with self.assertRaisesRegex(ValueError, "Bar proxy fill"):
            audit_bars(tape, self.settings, plain_rules, stressed)
        with self.assertRaisesRegex(ValueError, "Bar proxy fill"):
            audit_bars(tape, self.settings, rules, plain)
        stressed["trace"][0]["decision_close"] = 1.05
        with self.assertRaisesRegex(ValueError, "decision close"):
            audit_bars(tape, self.settings, rules, stressed)

    def test_stress_above_ceiling_is_a_nonfill(self):
        tape = self.tape(stress_rows())
        self.assertEqual(len(self.run_book(tape, 120, False)[1]["orders"]), 2)
        stressed = self.run_book(tape, 120, True)[1]
        self.assertEqual((stressed["orders"], stressed["attempts"]), ([], {"ENTRY_NONFILL": 1}))
        self.assertEqual(stressed["trace"][0]["decision_close"], 1.2)

    def test_native_default_records_no_decision_close(self):
        tape = BarTape(breeze_fixture(self.folder / "native.sqlite"))
        rules = BarRules(1, 1)
        row = simulate(tape, Settings(0, hold=10, ttl=5), rules, funded_signal, period=1)
        audit_bars(tape, Settings(0, hold=10, ttl=5), rules, row)
        self.assertNotIn("decision_close", row["trace"][0])
        row["trace"][0]["decision_close"] = 1.05
        with self.assertRaisesRegex(ValueError, "without its opt-in"):
            audit_bars(tape, Settings(0, hold=10, ttl=5), rules, row)
        with self.assertRaisesRegex(ValueError, "native-width"):
            simulate(tape, Settings(0, hold=10, ttl=5), BarRules(10, 1, no_better_than_last=True),
                     funded_signal, period=10)

    def test_workflow_runs_parity_study_and_refuses_mixing(self):
        session = self.session(stress_rows())
        manifest = asdict(session)
        manifest["database"]["path"] = Path(manifest["database"]["path"]).name
        write_new(self.folder / "parity.json", manifest | {"format": FORMAT})
        (self.folder / "rules.py").write_text(
            "from docs.research.simulation.expiry_replay.engine import Intent\n"
            "def make_bar_entry(params):\n"
            "    return lambda v: Intent(v.parity['ce'], 130, 'p') if v.clock == 33430 else None\n",
            encoding="utf-8")
        arm = {"policy": "rules.py", "schedule": {"period": 1}, "settings": asdict(self.settings),
               "bar_rules": dict(feature_seconds=1, slippage_ticks=1, no_better_than_last=True)}
        spec = dict(family="parity", registration="isolated fixture", sessions=["parity.json"],
                    arms={"stressed": arm})
        write_new(self.folder / "study.json", spec)
        count, = execute(plan_at(self.folder / "study.json"), count=True).values()
        result, = execute(plan_at(self.folder / "study.json")).values()
        self.assertEqual((count["cues"], count["source_coverage"]["parity"]["strike"]), (1, 100))
        self.assertEqual((result["fidelity"], result["orders"][0]["premium"]), ("TRADE_BAR_PROXY", 1250))
        native = breeze_fixture(self.folder / "other.sqlite")
        other = asdict(replace(native, date="2026-11-12"))
        other["database"]["path"] = "other.sqlite"
        write_new(self.folder / "native.json", other | {"format": "breeze-sqlite-v1"})
        write_new(self.folder / "mixed-study.json", spec | {"sessions": ["parity.json", "native.json"]})
        with self.assertRaisesRegex(ValueError, "parity underlying and a native index"):
            plan_at(self.folder / "mixed-study.json")
