"""The opt-in fill at the open of the bar starting at the decision."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from .audit import audit_bars
from .bar_replay import BarRules, simulate, too_early
from .bars import BarTape
from .engine import Intent, Settings
from .test_bars import breeze_fixture, funded_signal
from .workflow import RESEARCH

LATE = BarRules(60, 1)
PROMPT = BarRules(60, 1, fill_at_decision_open=True)


def minute_signal(view):
    if view.clock == 120:
        return Intent(next(iter(view.options)), 200, "fixture")


class DecisionOpen(TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=RESEARCH)
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "bars.sqlite"

    def minute_tape(self, gap=None):
        return BarTape(replace(breeze_fixture(self.path, native=60, gap=gap), availability_lag=0))

    def test_only_the_decision_bar_changes(self):
        self.assertTrue(too_early(120, 120, LATE))
        self.assertFalse(too_early(120, 120, PROMPT))
        self.assertTrue(too_early(119, 120, PROMPT))
        self.assertFalse(too_early(121, 120, LATE))

    def test_default_waits_a_minute_and_prompt_does_not(self):
        tape = self.minute_tape()
        cfg = Settings(0, hold=60, ttl=60)
        late = simulate(tape, cfg, LATE, minute_signal, period=60)
        prompt = simulate(tape, cfg, PROMPT, minute_signal, period=60)
        audit_bars(tape, cfg, LATE, late)
        audit_bars(tape, cfg, PROMPT, prompt)
        self.assertEqual([o["proxy_open"] - o["decision"] for o in late["orders"]], [60])
        self.assertEqual([o["proxy_open"] - o["decision"] for o in prompt["orders"]], [0, 0])
        self.assertEqual([o["proxy_open"] for o in prompt["orders"]], [120, 180])

    def test_one_second_tape_buys_and_sells_on_the_decision(self):
        tape = BarTape(breeze_fixture(self.path))
        cfg = Settings(0, hold=10, ttl=5)
        rules = BarRules(1, 1, fill_at_decision_open=True)
        row = simulate(tape, cfg, rules, funded_signal, period=1)
        audit_bars(tape, cfg, rules, row)
        self.assertEqual([o["proxy_open"] for o in row["orders"]], [120, 130])
        self.assertEqual([o["premium"] for o in row["orders"]], [1100, 1150])

    def test_missing_decision_bar_takes_the_next_one_inside_the_ttl(self):
        tape = self.minute_tape(gap=120)
        cfg = Settings(0, hold=60, ttl=60)
        row = simulate(tape, cfg, PROMPT, lambda v: minute_signal(v) if v.latest(next(iter(v.options))) else None,
                       period=60)
        audit_bars(tape, cfg, PROMPT, row)
        self.assertEqual(row["orders"][0]["proxy_open"], 180)

    def test_ticks_move_both_sides_against_the_trader(self):
        tape = self.minute_tape()
        cfg = Settings(0, hold=60, ttl=60)
        one = simulate(tape, cfg, PROMPT, minute_signal, period=60)["orders"]
        ten = simulate(tape, cfg, replace(PROMPT, slippage_ticks=10), minute_signal, period=60)["orders"]
        lot, tick = tape.spec.tariff.lot, tape.spec.tick_paise
        self.assertEqual(ten[0]["premium"] - one[0]["premium"], 9 * tick * lot)
        self.assertEqual(one[1]["premium"] - ten[1]["premium"], 9 * tick * lot)

    def test_delay_is_refused_and_audit_rejects_the_other_rule(self):
        tape = self.minute_tape()
        cfg = Settings(0, hold=60, ttl=60)
        prompt = simulate(tape, cfg, PROMPT, minute_signal, period=60)
        late = simulate(tape, cfg, LATE, minute_signal, period=60)
        with self.assertRaises(ValueError):
            simulate(tape, Settings(.25, hold=60, ttl=60), PROMPT, minute_signal, period=60)
        with self.assertRaises(ValueError):
            audit_bars(tape, cfg, LATE, prompt)
        with self.assertRaises(ValueError):
            audit_bars(tape, cfg, PROMPT, late)
        with self.assertRaises(ValueError):
            BarRules(60, 1, fill_at_decision_open=1)
