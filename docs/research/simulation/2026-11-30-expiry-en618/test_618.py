"""Synthetic panels and money tapes for EN618/EN619. No retained input is opened."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import mock
import random
import unittest

import numpy as np

import cross608
import cues618 as C
import money618 as M
import study618 as Study
import test_score615 as F
from docs.research.simulation.expiry_replay.workflow import RESEARCH

SETTINGS = dict(approach_noise=0, premium_confirmation=2)
BASE = 25020.0
STRIKES = tuple(range(24600, 25500, 50))
CUE = F.CUE


def index_of(minute):
    return minute - 556


def panel(path=None, strikes=STRIKES):
    """A NIFTY panel flat at 25020 with every option at 50, then moved by `path` {end minute: close}."""
    n = 375
    close = np.full(n, BASE)
    last = BASE
    for i in range(n):
        last = (path or {}).get(556 + i, last)
        close[i] = last
    f = np.repeat((close + 40.0)[:, None], 4, axis=1)
    chain = [(float(k), d) for d in (1, -1) for k in strikes]
    q = np.full((n, len(chain), 5), 50.0)
    return SimpleNamespace(und="NIFTY", n=n, minute=np.arange(556, 931), close=close, f=f, q=q,
                           noise13=np.full(n, 2.0), strikes=np.array([k for k, _ in chain]),
                           kinds=np.array([d for _, d in chain]),
                           symbols=[f"NIFTY-x-{k:g}-{d}" for k, d in chain])


def rise(tape, minute, strike, side):
    """Two rising option closes into the bar that ends at `minute`."""
    j = next(j for j in range(len(tape.strikes)) if tape.strikes[j] == strike and tape.kinds[j] == side)
    tape.q[index_of(minute) - 1, j, :4] = 52.0
    tape.q[index_of(minute), j, :4] = 54.0


def brief(events):
    return [(e["clock"] // 60, e["side"], e["strike"]) for e in events]


class Lattice(unittest.TestCase):
    def test_up_cross_buys_a_call_and_down_cross_the_nearest_put(self):
        tape = panel({800: 25060.0, 820: 24990.0})
        rise(tape, 800, 25050, 1)
        rise(tape, 820, 25050, -1)
        rise(tape, 820, 25000, -1)
        self.assertEqual(brief(C.lattice(tape, SETTINGS)), [(800, 1, 25050.0), (820, -1, 25000.0)])

    def test_each_strike_and_side_once_but_the_other_one_stays_open(self):
        tape = panel({800: 25060.0, 810: 24990.0, 820: 25060.0, 830: 24990.0})
        for minute in (800, 820):
            rise(tape, minute, 25050, 1)
        for minute in (810, 830):
            rise(tape, minute, 25000, -1)
            rise(tape, minute, 25050, -1)
        self.assertEqual(brief(C.lattice(tape, SETTINGS)),
                         [(800, 1, 25050.0), (810, -1, 25000.0), (830, -1, 25050.0)])

    def test_premium_future_noise_and_window_each_block(self):
        base = {800: 25060.0}
        self.assertEqual(C.lattice(panel(base), SETTINGS), [])                 # premium did not rise
        tape = panel(base)
        rise(tape, 800, 25050, 1)
        self.assertEqual(len(C.lattice(tape, SETTINGS)), 1)
        tape.f[index_of(800), 3] -= 20                                          # implied level stays below
        self.assertEqual(C.lattice(tape, SETTINGS), [])
        tape.f[index_of(800), 3] += 20
        tape.noise13[index_of(800)] = 0
        self.assertEqual(C.lattice(tape, SETTINGS), [])
        for minute, found in ((780, 0), (781, 1), (899, 1), (900, 0)):
            tape = panel({minute: 25060.0})
            rise(tape, minute, 25050, 1)
            self.assertEqual(len(C.lattice(tape, SETTINGS)), found, minute)

    def test_availability_needs_the_four_strikes_beyond_spot(self):
        tape = panel({800: 25060.0}, strikes=tuple(range(24600, 25250, 50)))     # 25250 absent
        rise(tape, 800, 25050, 1)
        self.assertEqual(C.lattice(tape, SETTINGS), [])
        self.assertEqual(len(C.lattice(tape, SETTINGS, available=None)), 1)

    def test_limited_to_six_contracts_it_is_cross13_on_random_days(self):
        total = 0
        for seed in range(150):
            rng = random.Random(seed)
            level, path = BASE, {}
            for minute in range(556, 931):
                level += rng.gauss(0, 14)
                path[minute] = round(level, 2)
            tape = panel(path)
            walk = np.maximum(50 + np.cumsum(np.random.default_rng(seed).normal(0, 1, tape.q.shape[:2]), axis=0), 5)
            tape.q[:, :, :4] = np.round(walk / .05)[:, :, None] * .05
            tape.f[:, 3] = tape.close + 40 + np.random.default_rng(seed + 1).normal(0, 6, tape.n)
            mine = C.lattice(tape, SETTINGS, only=C.cross13_contracts(tape, 50))
            theirs = cross608.events(tape, SETTINGS, C.L4.spec_of(tape), None)
            self.assertEqual(mine, theirs, seed)
            total += len(theirs)
        self.assertGreater(total, 60)


class Classes(unittest.TestCase):
    def label(self, path, minute, strike, side):
        tape = panel(path)
        event = dict(source_index=index_of(minute), side=side, strike=strike)
        return C.classify(tape, C.crossings(tape, 50), event)

    def test_first_cascade_and_the_thirty_minute_edge(self):
        self.assertEqual(self.label({800: 25060.0}, 800, 25050.0, 1), "FIRST")
        self.assertEqual(self.label({800: 25060.0, 830: 25110.0}, 830, 25100.0, 1), "CASCADE")
        self.assertEqual(self.label({800: 25060.0, 831: 25110.0}, 831, 25100.0, 1), "FIRST")

    def test_the_latest_earlier_crossing_must_agree(self):
        path = {800: 25060.0, 810: 24990.0, 820: 25110.0}
        self.assertEqual(self.label(path, 820, 25100.0, 1), "FIRST")

    def test_recross_beats_cascade_and_ignores_the_current_minute(self):
        path = {700: 25060.0, 710: 24990.0, 790: 25060.0, 800: 25110.0}
        self.assertEqual(self.label(path, 790, 25050.0, 1), "RECROSS")
        self.assertEqual(self.label(path, 800, 25100.0, 1), "CASCADE")


class Added(unittest.TestCase):
    def test_only_the_exact_clock_strike_and_right_is_removed(self):
        a = dict(clock=48000, strike=25050.0, right="CE")
        later = dict(a, clock=48060)
        put = dict(a, right="PE")
        self.assertEqual(C.incremental([a, later, put], [a]), [later, put])


# ---------------------------------------------------------------- money
def cue(clock, side=1, strike=80100.0):
    return dict(clock=clock, side=side, strike=strike, right="CE" if side == 1 else "PE")


class Money(F.Fixture):
    def test_chosen_is_the_cue_contract_and_opposite_the_other_right(self):
        tape = self.tape()
        events = [cue(CUE), cue(CUE + 900, -1, 79900.0)]
        for side, wanted in (("CHOSEN", [(80100.0, "CE"), (79900.0, "PE")]),
                             ("OPPOSITE", [(80100.0, "PE"), (79900.0, "CE")])):
            book = M.whole_book(tape, events, side, 1)
            got = [(tape.options[a["token"]]["strike"], tape.options[a["token"]]["type"]) for a in book["trace"]]
            self.assertEqual(got, wanted)

    def test_a_wrong_contract_is_caught(self):
        tape = self.tape()
        events = [cue(CUE)]
        book = M.whole_book(tape, events, "CHOSEN", 1)
        with self.assertRaises(AssertionError):
            M.check_wiring(tape, events, "OPPOSITE", book)

    def test_a_lot_above_the_old_ticket_limits_is_bought(self):
        tape = self.tape(price=lambda s, k, t: 440.0)       # Rs 8,800 a lot, above 1,250 and 2,500
        book = M.whole_book(tape, [cue(CUE)], "CHOSEN", 1)
        self.assertEqual([a["result"] for a in book["trace"]], ["FUNDED"])
        tape = self.tape(price=lambda s, k, t: 480.0)       # the 8% ceiling no longer fits Rs 10,000
        events = [cue(CUE)]
        book = M.whole_book(tape, events, "CHOSEN", 1)
        self.assertEqual((book["trace"], M.dispositions(tape, events, "CHOSEN", book)),
                         ([], {CUE: "NO_USABLE_CONTRACT"}))

    def test_busy_cooldown_six_attempts_and_a_missing_strike_are_labelled(self):
        tape = self.tape()
        events = [cue(CUE + 600 * k) for k in range(8)]
        events += [cue(CUE + 120), cue(CUE + 480), cue(CUE + 540, 1, 90000.0)]
        book = M.whole_book(tape, events, "CHOSEN", 1)
        labels = M.dispositions(tape, events, "CHOSEN", book)
        self.assertEqual((labels[CUE], labels[CUE + 120], labels[CUE + 480], labels[CUE + 540]),
                         ("BOUGHT", "POSITION_OPEN", "COOLDOWN", "NO_USABLE_CONTRACT"))
        self.assertEqual(Counter(labels.values())["BOUGHT"], 6)
        self.assertEqual([labels[CUE + 600 * k] for k in (6, 7)], ["SIX_ATTEMPTS"] * 2)

    def test_the_day_allowance_refusal_is_labelled(self):
        tape = self.tape(price=lambda s, k, t: 250.0 if CUE + 60 <= s < CUE + 600 else 440.0)
        events = [cue(CUE), cue(CUE + 660)]
        book = M.whole_book(tape, events, "CHOSEN", 1)
        self.assertEqual(list(M.dispositions(tape, events, "CHOSEN", book).values()),
                         ["BOUGHT", "CASH_OR_DAY_ALLOWANCE"])

    def test_an_unfilled_buy_is_labelled(self):
        # The buy stays open through the bar that starts at its expiry, one minute later.
        tape = self.tape(price=lambda s, k, t: 200.0 if CUE <= s <= CUE + 60 else 100.0)
        events = [cue(CUE)]
        book = M.whole_book(tape, events, "CHOSEN", 1)
        self.assertEqual(M.dispositions(tape, events, "CHOSEN", book), {CUE: "UNFILLED"})

    def test_drawdown_runs_in_date_order(self):
        self.assertEqual(M.drawdown({"b": -5, "a": 10, "c": -7, "d": 20}), 12)
        self.assertEqual(M.drawdown({"a": -3}), 3)


class ScoringPathDryRun(F.Fixture):
    """The whole scoring path on synthetic tapes, so the one real score cannot stop half way."""

    def test_books_summaries_yardstick_and_report_tables_serialise(self):
        tape = self.tape(price=lambda s, k, t: 100.0 + (s // 600) % 3 * 20)
        base = [cue(CUE), cue(CUE + 120, -1, 79900.0), cue(CUE + 1500)]
        wide = [dict(e, **{"class": "FIRST"}) for e in base]
        wide += [dict(cue(CUE + 900, 1, 80200.0), **{"class": "RECROSS"})]
        days = ("2025-01-02", "2026-11-05")                      # labels only; one synthetic tape
        cues = {"SENSEX": {d: dict(CROSS13=base, LATTICE=wide, INCR=C.incremental(wide, base)) for d in days}}
        source = M.Source(Study.lists_of(cues))
        source.tape = lambda arm, index, day: tape
        folder = TemporaryDirectory(dir=RESEARCH)
        self.addCleanup(folder.cleanup)
        with mock.patch.object(Study, "LOCAL", Path(folder.name)), \
                mock.patch.dict(Study.PLAN_OF, EN619=dict(indices=("SENSEX",), arms=Study.ARMS, yardstick="INCR")):
            stored, hashes = Study.score_books("EN619", cues, source, "dry")
            again, _ = Study.score_books("EN619", cues, source, "dry")
            with self.assertRaises(FileExistsError):
                Study.score_books("EN619", cues, source, "another freeze")
            books = Study.summaries_of("EN619", stored)
        self.assertEqual((again, len(hashes), len(books)), (stored, 2, 3 * 2 * 4))
        yard, rows = Study.yardstick(source, "INCR", "SENSEX")
        report = Study.compare_lists(cues, stored, "SENSEX", 20)
        verdict = M.lead_rule("SENSEX", books["INCR|SENSEX|CHOSEN|20"], yard["levels"]["20"]["edge"], 1, 0)
        self.assertEqual(verdict["verdict"], "GATE_NOT_MET")
        self.assertIn("RECROSS", " ".join(report["classes"]))
        self.assertEqual(len(rows), 2)
        Study.plain(dict(books=books, yard=yard, rows=rows, report=report, verdict=verdict,
                         flag=Study.lab_l2_flag()))

    def test_the_old_ticket_row_reads_only_listed_cues(self):
        counts = dict(c9_within_old_reserve=[dict(day="d", clock=1, within_at_dated_lot=True, within_at_lot_65=False)])
        days = {"d": {"CROSS13|CHOSEN|6": dict(bought=[dict(clock=1, net=-5), dict(clock=2, net=9)])}}
        rows = [dict(day="d", clock=1, isolated={"6": {"CHOSEN": dict(filled=True, net=-7)}})]
        out = Study.report_only_c9(counts, days, rows)
        self.assertEqual((out["at_dated_lot"]["account_net"], out["at_dated_lot"]["isolated_net"],
                          out["at_lot_65"]["cues"]), (-5, -7, 0))


class Rules(unittest.TestCase):
    def row(self, **change):
        base = dict(net=100, by_year={"2024": {"net": -500}, "2025": {"net": 60}, "2026": {"net": 40}},
                    net_without_best_two=10, trades=40, funded_dates=20)
        return dict(base, **change)

    def test_pass_ignores_2024_and_needs_every_other_check(self):
        edge = dict(edge_per_pair=1.0)
        self.assertEqual(M.pass_rule(self.row(), edge)["verdict"], "PASS")
        for change in (dict(net=0), dict(net_without_best_two=0), dict(trades=9), dict(funded_dates=2),
                       dict(by_year={"2025": {"net": 1}}), dict(by_year={"2025": {"net": 0}, "2026": {"net": 1}})):
            self.assertEqual(M.pass_rule(self.row(**change), edge)["verdict"], "FAIL", change)
        for value in (0.0, -1.0, None):
            self.assertEqual(M.pass_rule(self.row(), dict(edge_per_pair=value))["verdict"], "FAIL")

    def test_lead_needs_the_gate_the_added_trades_and_a_better_lattice(self):
        edge = dict(edge_per_pair=1.0)
        self.assertEqual(M.lead_rule("SENSEX", self.row(), edge, 11, 10)["verdict"], "LEAD")
        self.assertEqual(M.lead_rule("SENSEX", self.row(), edge, 10, 10)["verdict"], "NOT_A_LEAD")
        self.assertEqual(M.lead_rule("SENSEX", self.row(trades=39), edge, 11, 10)["verdict"], "GATE_NOT_MET")
        self.assertEqual(M.lead_rule("NIFTY", self.row(trades=20), edge, 11, 10)["verdict"], "LEAD")
        self.assertTrue(M.lead_rule("SENSEX", self.row(net=0), edge, 11, 10)["falsified_added_net_not_positive"])


if __name__ == "__main__":
    unittest.main()
