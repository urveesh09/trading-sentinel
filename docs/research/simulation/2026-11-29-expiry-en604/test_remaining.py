"""Open EN604/605 test cases, the EN610 registration and the new analysis rules. No market data."""
from itertools import product
from unittest import TestCase

import study604 as S
import phase605 as P
import remaining604 as R

T = P.OPEN


def cue(at, phase, side, spot=100, end=None):
    return (T + at, phase, side, spot, T + (at - 1 if end is None else end))


class NestedScopeTest(TestCase):
    """EN604: nested scopes and an exception inside the inner one."""

    def test_nested_scopes_leave_no_entry_and_spare_other_tapes(self):
        lab, direct = S.M.data8.L7.L4.M.L, S.M.data8.L7.L4.M.N
        tape, other = object(), object()
        keys = lambda cache: [k for k in cache if isinstance(k, tuple) and k and k[0] == id(tape)]
        stranger = (id(other), "keep")
        lab.CACHE[stranger] = 1
        self.addCleanup(lab.CACHE.pop, stranger, None)
        lab.CACHE[(id(tape), "stale")] = 9
        with S.own_signal_scope(tape):
            self.assertEqual(keys(lab.CACHE), [])
            lab.CACHE[(id(tape), "outer")] = 1
            with self.assertRaises(RuntimeError):
                with S.own_signal_scope(tape):
                    # The inner scope may not read what the outer one cached.
                    self.assertEqual(keys(lab.CACHE), [])
                    lab.CACHE[(id(tape), "inner")] = 2
                    direct._DIR[(id(tape), "inner")] = 3
                    raise RuntimeError("boom")
            self.assertEqual(keys(lab.CACHE) + keys(direct._DIR), [])
            lab.CACHE[(id(tape), "outer-again")] = 4
        self.assertEqual(keys(lab.CACHE) + keys(direct._DIR), [])
        self.assertEqual(lab.CACHE[stranger], 1)


class PhaseGapTest(TestCase):
    """EN605: delayed publication, and cues the old chain-linked clustering would have merged."""

    def test_stale_late_publication_cannot_vote(self):
        events = [cue(11, 10, 1), cue(80, 0, 1, end=1)]
        self.assertEqual(P.machine(events, 2), [])

    def test_fresh_late_publication_counts_only_from_arrival(self):
        events = [cue(11, 10, 1), cue(40, 0, 1, end=1)]
        got = P.machine(events, 2)
        self.assertEqual([(r["clock"], r["phases"]) for r in got], [(T + 40, [0, 10])])
        self.assertEqual(P.machine(events[:1], 2, stop=T + 40), [])

    def test_chain_linked_cues_do_not_extend_or_repeat_an_episode(self):
        # Successive gaps are under 60 s, so the retrospective clustering chains all three.
        chain = [cue(1, 0, 1), cue(55, 10, 1), cue(105, 20, 1)]
        got = P.machine(chain, 1)
        self.assertEqual([r["clock"] for r in got], [T + 1])
        self.assertEqual(got[0]["episode_end"], T + 61)

    def test_second_cue_needs_sixty_known_quiet_seconds(self):
        phases = (0, 10, 20, 30, 40, 50)
        quiet = [cue(70 + 10 * n, phases[n % 6], 0) for n in range(13)]  # 70 s to 190 s
        both = [cue(1, 0, 1)] + quiet + [cue(201, 0, 1)]
        self.assertEqual([r["clock"] for r in P.machine(both, 1)], [T + 1, T + 201])
        # Stopping the quiet evidence ten seconds early is not enough to rearm.
        short = [cue(1, 0, 1)] + quiet[:11] + [cue(171, 0, 1)]
        self.assertEqual([r["clock"] for r in P.machine(short, 1)], [T + 1])


class RegistrationTest(TestCase):
    """EN610: the offline registration matches the frozen study contract and holds no observation."""

    def test_registration_invariants(self):
        row = S.read(S.HERE / "EN610-forward.json")
        freeze = S.read(S.HERE / "money-freeze.json")
        self.assertEqual(row["entry_window_seconds"], [P.OPEN, P.END])
        self.assertEqual((row["flat_request_seconds"], row["last_sale_seconds"]), (912 * 60, 914 * 60))
        self.assertEqual((row["opening_cash_paise"], row["shared_session_allowance_paise"]),
                         (freeze["risk"]["opening"], freeze["risk"]["shared_allowance"]))
        self.assertEqual((row["observations"], row["money_metrics"], row["live_book_started"]), ([], None, False))
        self.assertTrue(row["expiry_only"])
        self.assertEqual(row["indices_separate"], ["NIFTY", "SENSEX"])
        self.assertEqual(row["first_session_strictly_after"], row["registered_on_ist"])
        self.assertEqual(row["source_freeze_sha256"], S.digest(S.HERE / "money-freeze.json"))
        for index, day in (("NIFTY", "2026-11-23"), ("SENSEX", "2026-11-19")):
            with self.assertRaises(PermissionError):
                S.admitted(index, day)


class RuleTest(TestCase):
    def screen(self, **change):
        row = dict(nets={"A": 5, "B": 4, "B5": 3}, without_best_two={"A": 3, "B": 2, "B5": 1},
                   funded_dates=3, unresolved=0)
        row.update(change)
        return row

    def test_each_gate_condition_can_fail_alone(self):
        self.assertTrue(R.eligible(self.screen())["passes"])
        for change in (dict(nets={"A": 5, "B": 0, "B5": 3}),
                       dict(without_best_two={"A": 3, "B": -1, "B5": 1}),
                       dict(funded_dates=2), dict(unresolved=1)):
            self.assertFalse(R.eligible(self.screen(**change))["passes"], change)

    def test_en611_only_replaces_a_failed_en606(self):
        bad = self.screen(unresolved=1)
        good = self.screen()
        self.assertEqual(R.decide(dict(EN606=good, EN608=bad, EN611=good))["opened_by"], ["EN606"])
        self.assertEqual(R.decide(dict(EN606=bad, EN608=bad, EN611=good))["opened_by"], ["EN611"])
        none = R.decide(dict(EN606=bad, EN608=bad, EN611=bad))
        self.assertEqual((none["EN612"], none["EN613"]),
                         ("NOT_OPENED_NO_ELIGIBLE_AUXILIARY", "NOT_OPENED_DEPENDENCY"))

    def test_exact_permutation_matches_brute_force(self):
        rows = [("d1", 10, True), ("d1", -4, False), ("d1", 3, False), ("d2", 7, True), ("d2", -9, False),
                ("d3", 5, False)]
        got = R.permutation(rows)
        sums = [a + b for a, b in product((10, -4, 3), (7, -9))]
        self.assertEqual(got["assignments"], len(sums))
        self.assertEqual(got["share_at_least_observed"], sum(s >= 17 for s in sums) / len(sums))
        self.assertEqual(got["share_at_most_observed"], sum(s <= 17 for s in sums) / len(sums))
        self.assertEqual(got["dates_with_both_labels"], 2)

    def test_cap_removal_effects_are_separated(self):
        e = lambda clock, strike, right="CE", dear=False: dict(clock=clock, strike=strike, right=right, dear=dear)
        capped = [e(100, 1), e(200, 2), e(300, 3)]
        expanded = [e(50, 2, dear=True), e(100, 1), e(300, 4, dear=True), e(400, 5)]
        got = R.classify(capped, expanded, lambda row: not row["dear"])
        self.assertEqual(got["same"], [(100, 1.0, "CE")])
        self.assertEqual([k[0] for k in got["added_above_cap"]], [50, 300])
        self.assertEqual([k[0] for k in got["added_within_cap"]], [400])
        self.assertEqual([r["reason"] for r in got["displaced"]],
                         ["STRIKE_ALREADY_USED_EARLIER", "OTHER_CONTRACT_CHOSEN_SAME_MINUTE"])
        with self.assertRaises(ValueError):
            R.classify([e(1, 1, dear=True)], [], lambda row: not row["dear"])

    def test_trade_money_reconciles(self):
        book = dict(orders=[dict(key="1", decision=1, contract="c", proxy_open=2, premium=100, fees=3),
                            dict(key="1", decision=4, contract="c", proxy_open=5, premium=130, fees=4)])
        row = R.trades(book, "2026-01-01")[0]
        self.assertEqual((row["gross"], row["fees"], row["net"]), (30, 7, 23))


if __name__ == "__main__":
    import unittest
    unittest.main()
