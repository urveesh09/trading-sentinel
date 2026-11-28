"""Second-path checks of completed features, source cues, prefix and dispatcher clocks."""
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
import json
import sqlite3
from contextlib import closing

from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, bar_cues, simulate
from docs.research.simulation.expiry_replay.bars import BarSession, BarTape, BarView
from docs.research.simulation.expiry_replay.engine import Settings
from docs.research.simulation.expiry_replay.evidence import Calendar, File, Tariff
from docs.research.simulation.expiry_replay.workflow import digest

from retest import AFTERNOON, Retest, minute_features

DAY = "2026-11-17"
T = AFTERNOON
FEE = Tariff(2360, .00045, .0019, 65, "fixture")
RULES = BarRules(1, 1)


def fixture(folder, missing=(), suffix=True, break_offset=10, return_offset=16):
    file = Path(folder)/(f"full-{break_offset}.sqlite" if suffix else "prefix.sqlite")
    with closing(sqlite3.connect(file)) as conn, conn:
        conn.execute("""CREATE TABLE candles(kind TEXT,underlying TEXT,expiry TEXT,strike REAL,
            opt TEXT,interval TEXT,datetime TEXT,open REAL,high REAL,low REAL,close REAL,volume REAL)""")
        for sec in range(T-660, T+(250 if suffix else 21)):
            stamp = f"{DAY} {sec//3600:02}:{sec//60%60:02}:{sec%60:02}"
            prices = [("index", "", 0, "", (103 if T+break_offset <= sec < T+return_offset else
                      100.5 if sec == T+return_offset else 100 + sec % 2)),
                      ("option", DAY, 100, "CE", 50.4 if sec >= T+19 else 50.), ("option", DAY, 100, "PE", 48.)]
            if suffix and sec >= T+30:
                prices.append(("option", DAY, 50, "CE", 1.))
            for kind, expiry, strike, side, close in prices:
                if kind == "index" and sec in missing:
                    continue
                conn.execute("INSERT INTO candles VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                             (kind, "NIFTY", expiry, strike, side, "1second", stamp,
                              close, close, close, close, 1))
    return BarTape(BarSession(DAY, "NIFTY", 65, 5, "fixture", 1, 1, None,
                              Calendar(555, 914, T-60, T+190, T+200, T+215),
                              FEE, File(file, digest(file))))


def independent_window(tape, clock, partial=False):
    # Raw native rows, no view or family feature builder used by this witness.
    bins = []
    for i in range(11, 0, -1):
        lower = clock-1-60*i
        block = [b for b in tape.raw[tape.spot] if lower <= b.start < lower+60 and b.end+1 <= clock]
        seconds = {b.start for b in block}
        if not partial and seconds != set(range(lower, lower+60)):
            return
        if partial:
            if len(seconds) < 54 or max(seconds) < lower+57 or min(seconds) > lower+5:
                return
            if any(not (set(range(sec, sec+5)) & seconds)
                   for sec in range(min(seconds), max(seconds)-3)):
                return
        bins.append((max(b.high for b in block), min(b.low for b in block), block[-1].close))
    end_five = bins[6:]
    ranges = [max(bins[i][0], bins[i-1][2]) - min(bins[i][1], bins[i-1][2]) for i in range(1, 11)]
    return max(x[0] for x in end_five), min(x[1] for x in end_five), max(.05, sum(ranges)/40)


def physical_prefix(tape, prefix, *, start=AFTERNOON, mode="STRICT", refresh=60):
    source = Retest(mode, tape.spec.tariff, 50, start=start, refresh=refresh)
    records = []
    for clock in range(tape.spec.calendar.entry_open, prefix+1):
        view = BarView(tape, clock, 1, True)
        source(view)
    for row in source.events:
        if "intent" in row:
            intent = row["intent"]
            meta = tape.meta[intent.token]
            records.append((row["clock"], row["rule"], meta["type"], meta["strike"],
                            intent.limit, intent.anchor, intent.entry_deadline))
        else:
            episode = row["episode"]
            setup = episode["setup"]
            records.append((row["clock"], "break", episode["side"], episode["edge"], episode["k"],
                            setup["clock"], setup["menu"]["spot"]))
    return records


class Bridge(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def test_exact_completed_features_and_prices(self):
        tape = fixture(self.folder)
        clock = T+1
        actual = minute_features(BarView(tape, clock, 1, True), "STRICT")
        self.assertEqual((actual["high"], actual["low"], actual["k"]),
                         independent_window(tape, clock))
        s = Retest("STRICT", FEE, 50)
        cues = list(bar_cues(tape, s, RULES, period=1))
        clock, order = cues[0]
        self.assertEqual((clock, order.anchor, order.limit, order.entry_deadline),
                         (T+18, T+12, 5050, T+132))
        self.assertGreater(order.limit * 65, 250_000)
        wanted = next(e for e in s.events if e["rule"] == "episode")["episode"]
        self.assertEqual(wanted["acceptance"], "ACCEPTED")
        opposite = next(e for e in s.events if e["rule"] == "opposite")["intent"]
        self.assertEqual((tape.meta[opposite.token]["type"], opposite.limit), ("PE", 4845))

    def test_causal_suffix_changes_catalogue_but_not_prefix(self):
        full = fixture(self.folder)
        truncated = fixture(self.folder, suffix=False)
        self.assertNotEqual(set(full.options), set(truncated.options))
        for stop in (T+1, T+12, T+20):
            self.assertEqual(physical_prefix(full, stop), physical_prefix(truncated, stop))
        early = fixture(self.folder, break_offset=4)
        a = physical_prefix(early, T+8, refresh=60)
        b = physical_prefix(early, T+8, refresh=10)
        self.assertEqual(a[:1], b[:1])

    def test_missing_bridge_does_not_become_nonacceptance(self):
        gapped = fixture(self.folder, (T+12,))
        src = Retest("STRICT", FEE, 50)
        list(bar_cues(gapped, src, RULES, period=1))
        self.assertIn("UNDETERMINED_GAP", [e["rule"] for e in src.events])
        self.assertNotIn("NOT_ACCEPTED_COMPLETE", [e["rule"] for e in src.events])

    def test_missing_large_gap_destroys_episode(self):
        gapped = fixture(self.folder, tuple(range(T+11, T+16)))
        src = Retest("STRICT", FEE, 50)
        self.assertEqual(list(bar_cues(gapped, src, RULES, period=1)), [])
        event = next(e["episode"] for e in src.events if e["rule"] == "episode")
        self.assertEqual(event["end_state"], "GAP")

    def test_partial_coverage_and_aligned_features(self):
        gapped = fixture(self.folder, (T-55, T-54, T-1))
        clock = T+1
        v = BarView(gapped, clock, 1, True)
        self.assertIsNone(minute_features(v, "STRICT"))
        result = minute_features(v, "OBSERVED_PARTIAL")
        self.assertEqual((result["high"], result["low"], result["k"]),
                         independent_window(gapped, clock, True))

    def test_same_policy_enters_dispatcher_and_reconciles(self):
        tape = fixture(self.folder)
        for delay in (.25, 3):
            for ticks in (1, 3):
                rules = BarRules(1, ticks)
                cfg = Settings(delay, hold=10)
                row = simulate(tape, cfg, rules, Retest("STRICT", FEE, 50), period=1)
                audit_bars(tape, cfg, rules, row)
                if ticks == 1:
                    self.assertEqual([o["side"] for o in row["orders"]], ["BUY", "SELL"])
                    self.assertLess(row["risk_peak"], cfg.allowance)
                else:
                    self.assertEqual(row["attempts"], {"ENTRY_NONFILL": 1})


if __name__ == "__main__":
    main()
