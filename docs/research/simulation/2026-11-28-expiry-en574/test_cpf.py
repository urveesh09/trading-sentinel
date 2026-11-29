"""EN574: synthetic checks of the CPF source (section 4.3) and the S1 policy (4.4).

    python -B test_cpf.py

Two clauses of section 4.3 can never change a result, so no case pretends to test
them. With H > L one price cannot be beyond both edges, so "up before down" has
no visible effect. A break price is strictly outside its edge, so the first price
back at or inside the edge always differs from the one before it.
"""
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]), str(HERE)]

from cpf import EXACT, FIRST_CLOCK, IEEE, LOOKBACK, day_direction, run_series, setup_at  # noqa: E402
from s1_policy import Policy, ceiling, make_bar_entry, s1_intent  # noqa: E402
from docs.research.simulation.expiry_replay.bars import Bar  # noqa: E402

T0 = FIRST_CLOCK                      # first setup selection clock


def band(low=100.0, high=101.0, start=T0 - LOOKBACK, stop=T0):
    """{bar end: U} alternating low/high for ends in [start, stop)."""
    return {end: high if end % 2 else low for end in range(start, stop)}


def at(clock_values, base=None):
    """Observation processed at a clock is U(clock - 1)."""
    series = band() if base is None else dict(base)
    for clock, value in clock_values.items():
        series[clock - 1] = value
    return series


def probes(series, opening=90.0, arithmetic=IEEE):
    return run_series(series, opening, arithmetic)


def brief(rows):
    return [(p["break"], p["side"], p["returned"], p["end"]) for p in rows]


class SetupRules(unittest.TestCase):
    def test_range_and_average_true_range(self):
        setup = setup_at(T0, sorted(band().items()))
        self.assertEqual((setup.high, setup.low, setup.sum_tr), (101.0, 100.0, 10.0))

    def test_true_range_uses_previous_segment_close(self):
        series = {end: 100.0 + (end - (T0 - LOOKBACK) - 1) // 60 for end in range(T0 - LOOKBACK + 1, T0)}
        setup = setup_at(T0, sorted(series.items()))
        self.assertEqual((setup.high, setup.low, setup.sum_tr), (110.0, 106.0, 10.0))

    def test_each_segment_needs_48_observations(self):
        series = band()
        first_segment = range(T0 - LOOKBACK + 1, T0 - LOOKBACK + 61)
        for end in first_segment[:12]:
            del series[end]
        self.assertIsNotNone(setup_at(T0, sorted(series.items())))
        del series[first_segment[12]]
        self.assertIsNone(setup_at(T0, sorted(series.items())))

    def test_ends_outside_the_window_are_ignored(self):
        series = band() | {T0 - LOOKBACK: 500.0, T0: 500.0, T0 + 1: 1.0}
        setup = setup_at(T0, sorted(series.items()))
        self.assertEqual((setup.high, setup.low), (101.0, 100.0))

    def test_flat_range_has_no_setup(self):
        self.assertIsNone(setup_at(T0, sorted(band(100.0, 100.0).items())))


class BreakAndReturn(unittest.TestCase):
    def test_buffer_is_strict_for_the_price_and_inclusive_for_the_previous(self):
        # ATR 1.0 gives a 0.25 buffer; these values are exact in binary.
        self.assertEqual(probes(at({T0 + 1: 101.25})), [])
        found = probes(at({T0 + 1: 101.25, T0 + 2: 101.5}))
        self.assertEqual(brief(found), [(T0 + 2, 1, None, "expired")])   # no later price at all

    def test_down_break_and_return(self):
        found = probes(at({T0 + 1: 99.5, T0 + 2: 99.9, T0 + 3: 100.0}), opening=90.0)
        self.assertEqual(brief(found), [(T0 + 1, -1, T0 + 3, "return")])
        self.assertEqual((found[0]["day_direction"], found[0]["counter_day"]), (1, True))
        with_day = probes(at({T0 + 1: 99.5, T0 + 3: 100.0}), opening=200.0)[0]
        self.assertEqual((with_day["day_direction"], with_day["counter_day"]), (-1, False))
        self.assertEqual(day_direction(100.0, 100.0), -1)

    def test_buffer_floor_is_five_paise(self):
        base = band(10000, 10010)
        self.assertEqual(probes(at({T0 + 1: 10015}, base), 9000, EXACT), [])
        self.assertEqual(len(probes(at({T0 + 1: 10016}, base), 9000, EXACT)), 1)

    def test_previous_price_must_be_processed_after_selection(self):
        series = at({T0 + 1: 101.5})
        del series[T0 - 1]                       # nothing processed at the selection clock
        self.assertEqual(probes(series), [])

    def test_gap_between_the_two_prices(self):
        # Processed clocks T0 and T0+5 are 5 s apart; T0 and T0+6 are not.
        self.assertEqual(brief(probes(at({T0 + 5: 101.5})))[0][:2], (T0 + 5, 1))
        series = at({T0 + 6: 101.5})
        self.assertEqual(probes(series), [])
        # The next price is within 5 s, but its previous price is already beyond the buffer.
        self.assertEqual(probes(series | {T0 + 6: 101.75}), [])

    def test_probe_lives_120_seconds(self):
        outside = {clock: 101.5 for clock in range(T0 + 1, T0 + 121)}
        found = probes(at(outside | {T0 + 121: 101.0}))
        self.assertEqual(brief(found)[0], (T0 + 1, 1, T0 + 121, "return"))
        found = probes(at(outside | {T0 + 121: 101.5, T0 + 122: 101.0}))
        self.assertEqual(brief(found)[0], (T0 + 1, 1, None, "expired"))

    def test_gap_drops_the_active_probe(self):
        found = probes(at({T0 + 1: 101.5, T0 + 7: 101.0}))
        self.assertEqual(brief(found), [(T0 + 1, 1, None, "gap")])
        found = probes(at({T0 + 1: 101.5, T0 + 6: 101.0}))
        self.assertEqual(brief(found), [(T0 + 1, 1, T0 + 6, "return")])

    def test_active_probe_keeps_its_edge_through_a_selection_clock(self):
        outside = {clock: 102.0 for clock in range(T0 + 1, T0 + 90)}
        found = probes(at(outside | {T0 + 90: 101.0}))
        self.assertEqual((brief(found)[0], found[0]["edge"], found[0]["setup"]),
                         ((T0 + 1, 1, T0 + 90, "return"), 101.0, T0))

    def test_no_second_break_while_locked(self):
        quiet = {clock: 100.5 for clock in range(T0 + 3, T0 + 119)}
        found = probes(at({T0 + 1: 101.5, T0 + 2: 101.0, **quiet, T0 + 119: 103.0}))
        self.assertEqual(len(found), 1)

    def test_next_setup_waits_for_the_lock(self):
        # Break at T0+1 locks until T0+121; the first eligible selection is T0+180.
        calm = {clock: 101.0 if clock % 2 else 100.0 for clock in range(T0 + 3, T0 + 190)}
        series = at({T0 + 1: 101.5, T0 + 2: 101.0, **calm})
        for clock in (T0 + 150, T0 + 185):
            found = probes(series | {clock - 1: 104.0})
            self.assertEqual([p["setup"] for p in found[1:]], [] if clock < T0 + 180 else [T0 + 180])


class ExactTies(unittest.TestCase):
    """Both prices are 100.15 rupees, but as doubles the later one is 1.4e-14 higher."""

    EDGE, SAME = (100 + 0.35) - 0.2, (100 + 0.15) - 0.0

    def series(self, convert):
        rows = at({T0 + 1: 100.65, T0 + 2: self.SAME, T0 + 3: 100.10},
                  band(99.15, self.EDGE))
        return {end: convert(value) for end, value in rows.items()}

    def test_the_two_arithmetics_differ_only_on_the_tie(self):
        self.assertGreater(self.SAME, self.EDGE)
        self.assertEqual(round(self.SAME * 100), round(self.EDGE * 100))
        ieee = run_series(self.series(float), 90.0, IEEE)[0]
        exact = run_series(self.series(lambda v: round(v * 100)), 9000, EXACT)[0]
        self.assertEqual((ieee["break"], exact["break"]), (T0 + 1, T0 + 1))
        self.assertEqual((exact["returned"], ieee["returned"]), (T0 + 2, T0 + 3))


class View:
    """The part of the engine bar view that the S1 policy uses, with a 1 s lag."""

    spot, tick = 1, 5
    CE, PE = 3, 4

    def __init__(self, clock, rows, opening=90.0):
        self.clock, self.rows = clock, rows
        self.parity = dict(open=opening, open_paise=round(opening * 100), ce=self.CE, pe=self.PE)

    def visible(self, token):
        return [bar for bar in self.rows.get(token, ()) if bar.end <= self.clock - 1]

    def latest(self, token):
        rows = self.visible(token)
        return rows[-1] if rows else None

    def recent(self, token, lookback):
        return [bar for bar in self.visible(token) if bar.end >= self.clock - 1 - lookback]


def u_bars(series):
    return [Bar(end - 1, end, None, None, None, value, None) for end, value in sorted(series.items())]


def leg_bar(end, close, volume=1):
    return Bar(end - 1, end, close, close, close, close, volume)


class S1Rules(unittest.TestCase):
    # Open 90 makes the day up, so a down probe is the counter-day one and S1 buys the call.
    SERIES = at({T0 + 1: 99.5, T0 + 2: 100.0})

    def run_policy(self, legs, series=None, opening=90.0):
        policy = Policy()
        rows = {View.spot: u_bars(self.SERIES if series is None else series), **legs}
        out = []
        for clock in range(FIRST_CLOCK, T0 + 4):
            intent = policy(View(clock, rows, opening))
            if intent is not None:
                out.append((clock, intent))
        return policy, out

    def test_counter_day_return_buys_the_day_leg(self):
        policy, out = self.run_policy({View.CE: [leg_bar(T0 + 1, 12.35)],
                                       View.PE: [leg_bar(T0 + 1, 7.0)]})
        (clock, intent), = out
        self.assertEqual((clock, intent.token, intent.limit, intent.anchor, intent.entry_deadline,
                          intent.direction), (T0 + 2, View.CE, 1245, T0 + 1, T0 + 121, 1))
        self.assertEqual(dict(policy.counts), {"EMITTED": 1})

    def test_down_day_buys_the_put(self):
        series = at({T0 + 1: 101.5, T0 + 2: 101.0})
        _, out = self.run_policy({View.CE: [leg_bar(T0 + 1, 12.0)], View.PE: [leg_bar(T0 + 1, 7.0)]},
                                 series, opening=200.0)
        self.assertEqual([(i.token, i.limit, i.direction) for _, i in out], [(View.PE, 705, -1)])

    def test_with_day_return_emits_nothing(self):
        policy, out = self.run_policy({View.PE: [leg_bar(T0 + 1, 7.0)]}, opening=200.0)
        self.assertEqual((out, dict(policy.counts)), ([], {}))

    def test_stale_or_untraded_leg_is_not_bought(self):
        for rows in ([leg_bar(T0, 12.0)], [leg_bar(T0, 12.0), leg_bar(T0 + 1, 12.0, 0)], []):
            policy, out = self.run_policy({View.CE: rows})
            self.assertEqual((out, dict(policy.counts)), ([], {"NO_FRESH_LEG": 1}))

    def test_ceiling_rounds_down_and_deadline_stops_at_three(self):
        self.assertEqual((ceiling(12.35, 5), ceiling(10.0, 5), ceiling(0.05, 5)), (1245, 1010, 5))
        view = View(53990, {View.CE: [leg_bar(53989, 10.0)]})
        intent = s1_intent(view, {"break": 53930, "day_direction": 1})
        self.assertEqual((intent.entry_deadline, intent.anchor), (54000, 53930))
        self.assertEqual(s1_intent(view, {"break": 53800, "day_direction": 1}).entry_deadline, 53920)

    def test_policy_needs_every_second_and_one_rule(self):
        policy = Policy()
        view = View(FIRST_CLOCK, {View.spot: u_bars(band())})
        policy(view)
        with self.assertRaisesRegex(ValueError, "every second"):
            policy(View(FIRST_CLOCK + 2, view.rows))
        with self.assertRaisesRegex(ValueError, "every second"):
            Policy()(View(FIRST_CLOCK + 1, view.rows))
        for parameters in ({"rule": "S2"}, {"rule": "S1", "extra": 1}):
            with self.assertRaises(ValueError):
                make_bar_entry(parameters)
        self.assertIsNone(Policy()(SimpleNamespace(clock=FIRST_CLOCK - 1)))


if __name__ == "__main__":
    unittest.main()
