"""Synthetic checks for the EN594-596 mechanics. No market row is read."""
import ast
from datetime import datetime, timedelta
from itertools import permutations
import random
from unittest import TestCase

import common594 as C
import diagnose594 as D
import predicates594 as P

SIGNAL, _ = C.pure_signal()
FULL, _ = C.cloned_signal(0, 1440)


def tick(value):
    return round(round(value / .05) * .05, 2)


def history(rng, start="2026-01-06T10:00:00", bars=14):
    """A noisy walk shaped so that some twelve-bar windows satisfy the whole rule, with exact ties."""
    stamp = datetime.fromisoformat(start)
    side = rng.choice((1, -1))
    price = 20_000.0
    steps = [side * rng.choice((0, .05, 1, 2, 3, 5, 8)) for _ in range(bars - 3)]
    steps += [-side * rng.choice((0, .05, .5, 1, 2)), -side * rng.choice((0, .05, .5, 1)),
              side * rng.choice((-1, 0, .05, 1, 3, 6, 40))]
    if rng.random() < .5:                                                  # unstructured noise as well
        steps = [rng.choice((-3, -1, -.05, 0, .05, 1, 3)) for _ in range(bars)]
    out = []
    for k, step in enumerate(steps):
        opened, price = price, tick(price + step)
        high = tick(max(opened, price) + rng.choice((0, 0, .05, 1)))
        low = tick(min(opened, price) - rng.choice((0, 0, .05, 1)))
        future = tick(price + 20 + rng.choice((-.05, 0, .05, 1, -1)))
        out.append(dict(end=(stamp + timedelta(minutes=k)).isoformat(),
                        s=[opened, high, low, price], f=[future, future + 1, future - 1, future]))
    return out


def arrays(bars):
    stamps = [datetime.fromisoformat(b["end"]) for b in bars]
    return ([s.hour * 60 + s.minute for s in stamps], [b["s"] for b in bars], [b["f"] for b in bars])


def trend_pattern(start="2026-01-06T09:50:00"):
    """Clean rise, a small two-bar pullback and a resumption: the written rule passes on the last bar."""
    closes = [100, 106, 112, 118, 124, 130, 136, 142, 148, 150, 147, 153]
    stamp = datetime.fromisoformat(start)
    bars, previous = [], 99.0
    for k, close in enumerate(closes):
        bars.append(dict(end=(stamp + timedelta(minutes=k)).isoformat(),
                         s=[previous, max(previous, close) + 1, min(previous, close) - 1, close],
                         f=[close + 5, close + 6, close + 4, close + 5]))
        previous = close
    return bars


class Predicates(TestCase):
    def test_match_the_isolated_source_on_random_histories(self):
        rng = random.Random(594)
        seen = {}
        for _ in range(6000):
            bars = history(rng)
            if rng.random() < .1:
                bad = rng.randrange(len(bars))
                kind = rng.choice(("order", "zero", "gap", "nan"))
                if kind == "order":
                    bars[bad]["s"][1] = bars[bad]["s"][2] - 1
                elif kind == "zero":
                    bars[bad]["f"][0] = 0.0
                elif kind == "nan":
                    bars[bad]["s"][3] = float("nan")
                else:
                    shifted = datetime.fromisoformat(bars[bad]["end"]) + timedelta(seconds=30)
                    bars[bad]["end"] = shifted.isoformat()
            minute, spot, future = arrays(bars)
            if len({datetime.fromisoformat(b["end"]).second for b in bars}) > 1:
                minute = [m + datetime.fromisoformat(b["end"]).second / 60 for m, b in zip(minute, bars)]
            for i in range(len(bars)):
                reason, reading = C.verdict(FULL, bars, i)
                mine = P.evaluate(minute, spot, future, i)
                self.assertEqual(P.first_refusal(mine), reason, bars[:i + 1][-12:])
                self.assertEqual(P.passes_without(mine), reason == "passed")
                if reason == "passed":
                    self.assertEqual((mine["direction"], mine["er"], mine["atr"]),
                                     (reading.direction, reading.efficiency, reading.atr))
                seen[reason] = seen.get(reason, 0) + 1
        for needed in ("passed", "low_efficiency", "stretched", "no_pullback", "no_resume",
                       "future_disagrees", "invalid_bar", "bar_gap", "warmup"):
            self.assertGreater(seen.get(needed, 0), 0, needed)

    def test_reporting_order_cannot_change_the_failed_set(self):
        rng = random.Random(1)
        for _ in range(200):
            minute, spot, future = arrays(history(rng))
            result = P.evaluate(minute, spot, future, 13)
            for order in list(permutations(P.MARKET))[::97]:
                self.assertEqual(P.failed(result, order), P.failed(result))

    def test_removal_never_touches_validity_or_an_undefined_direction(self):
        flat = [dict(end=(datetime(2026, 1, 6, 13) + timedelta(minutes=k)).isoformat(),
                     s=[100.0, 101.0, 99.0, 100.0], f=[105.0, 106.0, 104.0, 105.0]) for k in range(12)]
        minute, spot, future = arrays(flat)
        self.assertFalse(P.passes_without(P.evaluate(minute, spot, future, 11), C.SOFT))
        broken = trend_pattern()
        broken[5]["s"][1] = broken[5]["s"][2] - 1
        minute, spot, future = arrays(broken)
        self.assertFalse(P.passes_without(P.evaluate(minute, spot, future, 11), C.SOFT))


class Clones(TestCase):
    def test_clone_changes_only_the_two_window_constants(self):
        def dump(low, high):
            functions = ast.parse(C.PROD.read_text(encoding="utf-8")).body
            signal = next(f for f in functions if isinstance(f, ast.FunctionDef) and f.name == "signal")
            text = ast.dump(signal)
            return text.replace("Constant(value=780)", f"Constant(value={low})").replace(
                "Constant(value=900)", f"Constant(value={high})"), text.count("Constant(value=780)"), \
                text.count("Constant(value=900)")
        _, lows, highs = dump(570, 780)
        self.assertEqual((lows, highs), (1, 1))
        self.assertNotEqual(C.cloned_signal(570, 780)[1], C.pure_signal()[1])
        self.assertEqual(C.cloned_signal(780, 900)[1], C.pure_signal()[1])

    def test_an_outer_window_only_clone_is_inert(self):
        bars = trend_pattern()                                             # completes at 10:01
        morning, _ = C.cloned_signal(570, 780)

        def dispatch(signal, low, high):
            hits = []
            for i, bar in enumerate(bars):
                stamp = datetime.fromisoformat(bar["end"])
                if low <= stamp.hour * 60 + stamp.minute < high:          # the outer dispatcher's window
                    if signal(bars[:i + 1]):
                        hits.append(stamp.strftime("%H:%M"))
            return hits

        self.assertEqual(dispatch(SIGNAL, 570, 780), [])                   # EN589's failure
        self.assertEqual(dispatch(morning, 570, 780), ["10:01"])
        self.assertEqual(C.verdict(SIGNAL, bars, 11)[0], "outside_window")


class Labels(TestCase):
    def test_unknown_is_never_reported_as_no_signal(self):
        base = dict(valid=True, e03=1, S=.4, threshold=None, m=800, full="passed")
        self.assertEqual(D.p21_early_state(base), "THRESHOLD_UNKNOWN")
        self.assertEqual(D.p21_early_state(dict(base, S=None)), "OI_FEATURE_UNAVAILABLE")
        self.assertEqual(D.p21_early_state(dict(base, valid=False)), "UNKNOWN_INPUT")
        self.assertEqual(D.p21_early_state(dict(base, threshold=.5)), "OI_MAGNITUDE_BELOW_THRESHOLD")
        self.assertEqual(D.p21_early_state(dict(base, threshold=.3)), "PASS")
        self.assertEqual(D.clock_state(dict(base, valid=False)), "UNKNOWN_INPUT")
        self.assertEqual(D.clock_state(dict(base, m=600)), "OUTSIDE_POLICY_PATTERN")

    def test_ablation_counts_only_episodes_without_an_original_cue(self):
        def row(m, failed=()):
            states = [P.FAIL if n in failed else P.PASS for n in P.MARKET]
            return dict(m=m, valid=True, invalid=None, d=1, states=states)
        day = {"rows": [row(800), row(801, ("efficiency",)),              # extends an original episode
                        row(810, ("efficiency",)), row(811, ("efficiency",)),  # one new episode
                        row(820, ("efficiency", "pullback"))]}
        got = D.ablation({"x": day}, ("efficiency",), (780, 900))
        self.assertEqual((got["added_clocks"], got["added_episodes_without_an_original_cue"],
                          got["new_dates_without_any_original_cue"]), (3, 1, 0))


class CacheScope(TestCase):
    def test_entries_for_one_tape_do_not_outlive_it(self):
        import table594
        cache = table594.M.data8.L7.L4.M.L.CACHE
        tape, other = object(), object()
        cache[(id(tape), "stale")] = 1
        cache[(id(other), "keep")] = 2
        self.addCleanup(cache.pop, (id(other), "keep"), None)
        with table594.own_signal_scope(tape):
            self.assertNotIn((id(tape), "stale"), cache)
            cache[(id(tape), "made inside")] = 3
        self.assertNotIn((id(tape), "made inside"), cache)
        self.assertIn((id(other), "keep"), cache)


def judged(minute, close=100.0, side=1, er=.8, atr=2.0, fail=(), valid=True):
    states = {n: (P.FAIL if n in fail else P.PASS) for n in P.MARKET}
    result = dict(valid=valid, invalid=None if valid else "invalid_bar", direction=side if valid else 0,
                  er=er * side if valid else None, atr=atr, states=states)
    return minute, close, result


class StagedMachine(TestCase):
    def run_machine(self, rows, grace):
        import entries594 as E
        minutes, closes, results = zip(*rows)
        cues, log = E.staged(minutes, closes, results, grace)
        return [(m, d, a) for m, d, a in cues], [kind for _, kind, _ in log]

    def arm(self, minute, **kw):
        return judged(minute, fail=("pullback", "resume"), **kw)             # strong, no pullback yet

    def ready(self, minute, **kw):
        return judged(minute, er=.5, fail=("efficiency",), **kw)             # only efficiency missing

    def test_grace_one_expires_where_grace_three_still_fires(self):
        rows = [self.arm(800), judged(801, er=.4, fail=("efficiency", "resume")), self.ready(802)]
        self.assertEqual(self.run_machine(rows, 1)[0], [])
        self.assertEqual(self.run_machine(rows, 3)[0], [(802, 1, 800)])

    def test_first_arm_wins_and_is_not_refreshed(self):
        rows = [self.arm(800), self.arm(801, close=105.0), self.ready(802, close=104.0)]
        cues, log = self.run_machine(rows, 1)
        self.assertEqual((cues, log[:2]), ([], ["ARM", "EXPIRED"]))

    def test_cancellations(self):
        for row, reason in ((judged(801, side=-1, er=.5, fail=("efficiency",)), "CANCEL_REVERSAL"),
                            (self.ready(801, close=97.9), "CANCEL_RETRACE"),
                            (judged(801, valid=False), "CANCEL_HISTORY")):
            cues, log = self.run_machine([self.arm(800), row, self.ready(802)], 3)
            self.assertIn(reason, log)
            self.assertEqual(cues, [], reason)
        self.assertEqual(self.run_machine([self.arm(800), self.ready(801, close=98.0)], 1)[0], [(801, 1, 800)])

    def test_one_cue_per_arm_and_the_source_cutoff(self):
        rows = [self.arm(800), self.ready(801), self.ready(802)]
        self.assertEqual(self.run_machine(rows, 3)[0], [(801, 1, 800)])
        self.assertEqual(self.run_machine([self.arm(899), self.ready(900)], 3)[0], [])
        self.assertEqual(self.run_machine([self.arm(779), self.ready(780)], 3)[0], [])

    def test_other_failures_block_the_cue(self):
        for broken in ("extension", "pullback", "resume", "futures"):
            rows = [self.arm(800), judged(801, er=.5, fail=("efficiency", broken))]
            self.assertEqual(self.run_machine(rows, 3)[0], [], broken)


class LateWindow(TestCase):
    """15:03 is the last cue that fills at 15:04 and still completes 480 s at the 15:12 flat request."""

    def test_timing_on_a_synthetic_minute_tape(self):
        from contextlib import closing
        from pathlib import Path
        import sqlite3
        from tempfile import TemporaryDirectory
        import entries594 as E
        from docs.research.simulation.expiry_replay.bars import BarSession, BarTape
        from docs.research.simulation.expiry_replay.engine import Settings
        from docs.research.simulation.expiry_replay.bar_replay import BarRules, simulate
        from docs.research.simulation.expiry_replay.evidence import File, Tariff
        from docs.research.simulation.expiry_replay.workflow import RESEARCH, digest

        day = "2030-01-01"
        with TemporaryDirectory(dir=RESEARCH) as folder:
            path = Path(folder) / "bars.sqlite"
            with closing(sqlite3.connect(path)) as conn, conn:
                conn.execute("CREATE TABLE candles(kind TEXT, underlying TEXT, expiry TEXT, strike REAL,"
                             " opt TEXT, interval TEXT, datetime TEXT, open REAL, high REAL, low REAL,"
                             " close REAL, volume REAL)")
                for start in range(555, 914):
                    stamp = f"{day} {start // 60:02d}:{start % 60:02d}:00"
                    for kind, strike, side, price in (("index", 0, "", 20_000.0), ("option", 20_100, "CE", 10.0)):
                        conn.execute("INSERT INTO candles VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                                     (kind, "NIFTY", day if side else "", strike, side, "1minute", stamp,
                                      price, price, price, price, 100))
            for low, high, cue, filled, decided, reason, sold in (
                    (900, 904, 903, 904, 912, "FLAT", 913), (900, 904, 902, 903, 911, "H480", 912),
                    (900, 904, 904, None, None, None, None), (570, 780, 779, 780, 788, "H480", 789)):
                spec = BarSession(day, "NIFTY", 65, 5, "synthetic", 60, 0, None, E.calendar(low, high),
                                  Tariff(2360, .0005, .0015, 65, "synthetic"), File(path, digest(path)))
                tape = BarTape(spec)
                enter = E.make_policy(tape, "x", [(cue * 60, 1)], (low, high))
                orders = simulate(tape, Settings(.25, ttl=60), BarRules(60, 1), enter, period=60)["orders"]
                if filled is None:
                    self.assertEqual(orders, [])
                    continue
                buy, sale = orders
                self.assertEqual((buy["proxy_open"], sale["decision"], sale["reason"], sale["proxy_open"]),
                                 (filled * 60, decided * 60, reason, sold * 60), cue)
