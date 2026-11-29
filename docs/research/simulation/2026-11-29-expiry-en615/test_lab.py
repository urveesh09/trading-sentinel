"""Synthetic days for the direction lab. No market data is opened."""
from dataclasses import replace
import unittest

import numpy as np

import check617 as Check
import lab_load as Load
import lab_roster as Roster
import lab_rules as Rules
import lab_run as Run

DAY = "2019-07-04"
BASE, BASIS = 20010.0, 10.0
AT = 250          # slot stamped 13:25; decision at 13:26
TICK = 1e-9


def flat(day=DAY, noise=5.0):
    n = Rules.SLOTS
    close = np.full(n, BASE)
    fut = np.repeat((close + BASIS)[:, None], 4, axis=1)
    return Rules.Day(day, 50, np.arange(556, 556 + n), close.copy(), close, fut, np.full(n, noise))


def move(day, at, spot=None, future=None):
    """Hold a new level from slot `at` onwards; the basis follows unless given."""
    close, fut = day.close.copy(), day.fut.copy()
    if spot is not None:
        close[at:] = spot
        fut[at:] = spot + BASIS
    if future is not None:
        fut[at:] = future
    return replace(day, close=close, fut=fut, open=close.copy())


def cues(found):
    return [(e["i"], e["side"], e["level"]) for e in found]


class Grid(unittest.TestCase):
    def test_a_crossing_the_future_confirms_is_a_cue_once(self):
        day = move(move(move(flat(), AT, 20052), AT + 20, 20010), AT + 40, 20052)
        self.assertEqual(cues(Rules.grid(day)), [(AT, 1, 20050.0)])
        self.assertEqual(Rules.grid(day)[0]["clock"], (556 + AT) * 60)

    def test_the_future_must_agree_and_sigma_must_exist(self):
        short = move(flat(), AT, 20052)
        short.fut[AT, 3] = 20049 + BASIS
        self.assertEqual(Rules.grid(short), [])
        silent = replace(move(flat(), AT, 20052), noise=np.full(Rules.SLOTS, np.nan))
        self.assertEqual(Rules.grid(silent), [])

    def test_only_three_levels_each_way_from_the_one_oclock_anchor(self):
        day = move(flat(), AT, 20230)
        self.assertEqual(cues(Rules.grid(day)), [(AT, 1, 20100.0)])
        self.assertEqual(cues(Rules.lattice(day)), [(AT, 1, 20200.0)])

    def test_half_step_versions_use_levels_25_away(self):
        day = move(flat(), AT, 20052)
        self.assertEqual(cues(Rules.grid(day, .5)), [(AT, 1, 20025.0)])
        self.assertEqual(cues(Rules.lattice(day, .5)), [(AT, 1, 20025.0)])

    def test_decisions_start_after_one_and_end_before_three(self):
        late = move(flat(), 344, 20052)    # slot 344 ends at 15:00
        self.assertEqual(Rules.lattice(late) + Rules.grid(late), [])
        last = move(flat(), 343, 20052)
        self.assertEqual(len(Rules.lattice(last)), 1)


class Lattice(unittest.TestCase):
    def test_reversals_are_new_cues_and_each_side_once(self):
        day = move(move(move(flat(), AT, 20052), AT + 20, 20010), AT + 40, 20052)
        self.assertEqual(cues(Rules.lattice(day)), [(AT, 1, 20050.0), (AT + 20, -1, 20050.0)])


class FuturesLead(unittest.TestCase):
    def lead_day(self):
        day = move(flat(), AT, spot=20040)
        day = move(day, AT, future=20052 + BASIS)
        return day

    def test_future_through_the_level_while_the_index_is_not(self):
        found = Rules.lead(self.lead_day())
        self.assertEqual(cues(found)[0], (AT, 1, 20050.0))
        self.assertEqual(Rules.lead(move(flat(), AT, spot=20052)), [])

    def test_hindsight_records_when_the_index_arrives(self):
        day = move(self.lead_day(), AT + 3, spot=20055)
        row = Rules.spot_after_lead(day, Rules.lead(day)[0])
        self.assertEqual((row["minutes_to_spot"], row["through_within_window"]), (3, True))
        never = self.lead_day()
        self.assertEqual(Rules.spot_after_lead(never, Rules.lead(never)[0])["minutes_to_spot"], None)


class Close(unittest.TestCase):
    def test_sign_from_the_open_to_the_1429_close(self):
        day = flat()
        day.open[0] = BASE - 1
        found = Rules.day_direction(day)
        self.assertEqual((cues(found), found[0]["clock"]), ([(314, 1, None)], 870 * 60))
        day.open[0] = BASE
        self.assertEqual(Rules.day_direction(day), [])


class Outcomes(unittest.TestCase):
    def setUp(self):
        self.day = flat()
        self.day.fut[:, 0] = np.arange(Rules.SLOTS, dtype=float)

    def test_entry_is_the_bar_stamped_at_the_decision(self):
        found = Rules.event(self.day, AT, -1, 20000)
        row = Rules.outcome(self.day, found, 8)
        self.assertEqual(row["points"], -8)
        self.assertAlmostEqual(row["value"], -8 / (5 * np.sqrt(8)))
        self.day.fut[AT + 1, 0] = 0
        self.assertEqual(Rules.outcome(self.day, found, 8)["points"], -(AT + 9))
        self.assertEqual(Rules.outcome(self.day, found, 8, skip=1)["points"], -8)

    def test_close_hold_exits_at_the_bar_stamped_1512(self):
        found = Rules.event(self.day, 314, 1, None)
        self.assertEqual(Rules.outcome(self.day, found, Rules.CLOSE_HOLD)["points"], 357 - 315)

    def test_missing_bars_drop_the_cue(self):
        found = Rules.event(self.day, AT, 1, None)
        self.day.fut[AT + 9, 0] = np.nan
        self.assertIsNone(Rules.outcome(self.day, found, 8))
        self.assertIsNotNone(Rules.outcome(self.day, found, 8, skip=1))


class Loading(unittest.TestCase):
    def test_slots_and_invalid_rows(self):
        self.assertEqual((Load.slot_of("09:15:00"), Load.slot_of("12:59:00")), (0, 224))
        raw = dict(index={0: (10, 12, 9, 11), 1: (10, 9, 9, 11), 2: (10, 12, 9, None)}, future={})
        day = Load.build(DAY, raw)
        self.assertEqual((day.open[0], day.close[0], int(day.minute[224])), (10, 11, 780))
        self.assertTrue(np.isnan(day.close[1]) and np.isnan(day.close[2]))

    def test_sigma_excludes_the_signal_bar(self):
        fut = {s: (100 + s % 2, 102, 99, 100 + s % 2) for s in range(60)}
        before = Load.build(DAY, dict(index={}, future=fut)).noise[40]
        fut[40] = (500, 500, 500, 500)
        self.assertEqual(Load.build(DAY, dict(index={}, future=fut)).noise[40], before)

    def test_the_reader_refuses_dates_it_was_not_given(self):
        roster = dict(dates=[dict(day=DAY, admitted=True), dict(day="2019-07-11", admitted=True),
                             dict(day="2019-07-18", admitted=False)], mirrors={})
        lab = Load.Lab(roster, [DAY])
        with self.assertRaises(PermissionError):
            lab.raw("2019-07-11")
        with self.assertRaises(PermissionError):
            Load.Lab(roster, ["2019-07-18"])
        with self.assertRaises(PermissionError):
            Roster.check_day("2023-01-05")
        with self.assertRaises(PermissionError):
            Roster.stamps(None, "option", "2019-07-04", DAY)


def summary(mean, t, skip, dates, **extra):
    primary = dict(mean=mean, t=t, dates=dates, **extra)
    return dict(primary=primary, skip=dict(mean=skip))


class Choice(unittest.TestCase):
    def test_two_largest_t_that_clear_every_bar(self):
        out = Run.choose(dict(L2=summary(.1, 1.0, .1, 60), L4=summary(.2, 2.0, .1, 60),
                              L5=summary(.3, 3.0, -.1, 60)))
        self.assertEqual((out["chosen"], out["goes_to_b"]), (["L4", "L2"], ["L1", "L4", "L2"]))
        self.assertEqual(out["status"]["L5"], "NOT_OPENED")
        few = Run.choose(dict(L2=summary(.1, 1.0, .1, 39), L4=summary(-.2, -2.0, .1, 60),
                              L5=summary(0.0, 0.0, .1, 60)))
        self.assertEqual((few["chosen"], few["status"]["L4"]), ([], "NOT_CHOSEN_A_MEAN_NOT_POSITIVE"))

    def test_confirm_needs_every_check(self):
        good = summary(.3, 3.0, .2, 90, p_bootstrap=.01, mean_without_best_two=.2,
                       by_year={"2021": dict(mean=.1), "2022": dict(mean=.4)})
        self.assertEqual(Run.confirm(good)["verdict"], "SHOWN")
        for change in (dict(p_bootstrap=.017), dict(mean_without_best_two=-.1),
                       dict(by_year={"2021": dict(mean=-.1), "2022": dict(mean=.4)})):
            bad = dict(good, primary=dict(good["primary"], **change))
            self.assertEqual(Run.confirm(bad)["verdict"], "NOT_SHOWN")
        self.assertEqual(Run.confirm(dict(good, skip=dict(mean=-.01)))["verdict"], "NOT_SHOWN")


def random_walk(seed, days=(DAY,), lead=0, jitter=0.0):
    """jitter gives the future moves of its own, so that it can lead a level."""
    rng = np.random.default_rng(seed)
    raws = {}
    for name in days:
        path = 20000 + np.cumsum(rng.normal(0, 12, Rules.SLOTS + 2))
        raws[name] = {}
        for kind, shift, add in (("index", 1, 0.0), ("future", 1 + lead, BASIS)):
            rows = {}
            wiggle = rng.normal(0, jitter, Rules.SLOTS + 2) if jitter and kind == "future" else np.zeros(Rules.SLOTS + 2)
            for slot in range(Rules.SLOTS):
                opened = path[slot + shift - 1] + wiggle[slot + shift - 1] + add
                closed = path[slot + shift] + wiggle[slot + shift] + add
                rows[slot] = (opened, max(opened, closed) + 2, min(opened, closed) - 2, closed)
            raws[name][kind] = rows
    return raws


class StampAndCausal(unittest.TestCase):
    names = ("2019-07-04", "2019-07-11", "2019-07-18", "2019-07-25", "2019-08-01", "2019-08-08")

    def build(self, raws):
        return {d: Load.build(d, raws[d]) for d in raws}

    def test_lag_zero_is_largest_only_for_aligned_stamps(self):
        aligned = Run.lag_correlation(list(self.build(random_walk(1, self.names)).values()))
        shifted = Run.lag_correlation(list(self.build(random_walk(1, self.names, lead=1)).values()))
        self.assertTrue(aligned["2019"]["passes"])
        self.assertGreater(aligned["2019"]["lag_0"], .99)
        self.assertFalse(shifted["2019"]["passes"])
        self.assertGreater(shifted["2019"]["lag_minus_1"], .99)

    def test_every_rule_passes_and_a_leaking_rule_is_caught(self):
        raws = random_walk(7, self.names, jitter=8.0)
        days = self.build(raws)
        scores = Run.score(days, Run.A_RULES, set(self.names))
        self.assertTrue(all(scores[n]["records"] for n in Run.A_RULES))
        out = Run.causal(raws, days, scores)
        self.assertTrue(all(v["control_changed"] and not v["changed_by_later_rows"] for v in out.values()))

        def leaking(day):
            return [e for e in Rules.lattice(day) if np.isfinite(day.close[e["i"] + 1])
                    and e["side"] * (day.close[e["i"] + 1] - day.close[e["i"]]) > 0]

        leaked = {d: leaking(days[d]) for d in days}
        bad = dict(LEAK=dict(records=[dict(day=d, **e) for d, found in leaked.items() for e in found]))
        with self.assertRaisesRegex(AssertionError, "Later rows changed"):
            Run.causal(raws, days, bad, rules=dict(LEAK=leaking))

    def test_the_independent_rebuild_agrees_on_synthetic_days(self):
        raws = random_walk(11, self.names, jitter=8.0)
        days = self.build(raws)
        seen = set()
        for name in Run.A_RULES:
            for key in self.names:
                data = {kind: Check.series(rows) for kind, rows in raws[key].items()}
                arrays = Check.arrays(data)
                found = Rules.RULES[name](days[key])
                self.assertEqual(Check.rule_cues(name, arrays), cues(found), (name, key))
                for item in found:
                    seen.add(name)
                    for _, skip, source in Run.MEASURES:
                        mine = Rules.outcome(days[key], item, Rules.HOLDS[name], skip, source)
                        other = Check.move(arrays, item["i"], item["side"], Rules.HOLDS[name], skip, source)
                        self.assertEqual(mine is None, other is None)
                        if mine is not None:
                            self.assertAlmostEqual(mine["value"], other[0], 9)
        self.assertEqual(seen, set(Run.A_RULES))

    def test_summary_is_over_dates_not_cues(self):
        records = [dict(day=d, side=1, **{m: dict(value=v, points=v) for m, *_ in Run.MEASURES})
                   for d, v in (("2019-07-04", 1.0), ("2019-07-04", 1.0), ("2019-07-04", 1.0),
                                ("2019-07-11", -1.0))]
        row = Run.summarize(records, 2)["primary"]
        self.assertEqual((row["cues"], row["dates"], row["mean"]), (4, 2, 0.0))
        contrast = Run.contrast(records, records[:3])
        self.assertEqual((contrast["dates"], contrast["mean_difference"]), (1, 0.0))


if __name__ == "__main__":
    unittest.main()
