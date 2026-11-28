"""Synthetic dispatch and rule tests for the new adapter, source, book and audit."""
from copy import deepcopy
from dataclasses import asdict, replace
import json
import unittest

import adapter554 as A
import audit554
import book554 as B
import source554 as S
from harness554 import (CE, H13, KNOWN_CE, KNOWN_INDEX, PE, PUT, SPOT, FEE, SynthTape, hand_cue,
                        index_rows, known, option_rows, run)

TARIFF = dict(fixed=FEE.fixed, buy_rate=FEE.buy_rate, sell_rate=FEE.sell_rate)


class Raw:
    """The audit's raw interface over a synthetic tape."""

    def __init__(self, tape):
        self.tape = tape

    @staticmethod
    def pack(q):
        return None if q is None else dict(k=q.packet, recv=q.recv, exch=q.exch, bids=dict(q.bid),
                                           asks=dict(q.ask), ltp=q.trade)

    def quote(self, token, k):
        return self.pack(self.tape.row(token, k))

    def at(self, token, clock):
        return self.pack(self.tape.at(token, clock))

    def span(self, token, first, last):
        for q in self.tape.events(token, first, last):
            yield self.pack(q)


def check(tape, row, profile="one", delay=.25, fill_mode="ttl", sizing=True, frozen=False, tariff=None):
    calendar = tape.spec.calendar
    return audit554.audit(Raw(tape), json.loads(json.dumps(row)), tariff or TARIFF, lot=65, tick=5,
                          delay=delay, last_sale=calendar.last_sale, flat=calendar.flat,
                          profile=profile, fill_mode=fill_mode, sizing=sizing, frozen=frozen)


def episode(tape, **changes):
    src = S.generate(tape, FEE)
    base = next(iter(src.episodes.values()))
    return replace(base, **changes) if changes else base


def episode_cue(tape, ep, clock=None):
    clock = ep.return_clock if clock is None else clock
    q = tape.at(ep.token, clock)
    cue = S.Cue(ep.token, clock, q.packet, ep.break_clock, "retest", ep.break_limit)
    return S.Thesis(cue, ep.episode, ep.side, ep.return_price, None, ep.break_clock, None)


def index_path(*changes):
    return [(H13, 25000.0), (H13 + 20, 25012.0), (H13 + 40, 25003.0), *changes]


def option_path(*changes):
    return [(0, (1995, 2000)), (H13 + 20, (2195, 2200)), (H13 + 40, (2095, 2100)), *changes]


def one_exit(tape, policy, ep=None):
    ep = ep or episode(tape)
    row, _ = B.replay(tape, [episode_cue(tape, ep)], FEE, .25, "one", policy=policy,
                      episodes={ep.episode: ep})
    return row, ep


class Adapter(unittest.TestCase):
    def test_reserved_and_other_index_refused(self):
        spec = A.nov17()
        for change in (dict(date="2026-11-23"), dict(underlying="SENSEX")):
            with self.assertRaises((PermissionError, ValueError)):
                A.guard_scope(replace(spec, **change))

    def test_catalogue_supplies_physical_units(self):
        spec = A.nov17()
        rows = [dict(underlying="NIFTY", type=kind, expiry=spec.date, lot_size=65, tick_size=.05,
                     strike=strike) for strike in (25000, 25050, 25100) for kind in ("CE", "PE")]
        self.assertEqual(A.verify_units(spec, rows)["increment"], 50)
        for change in (dict(lot_units=75), dict(tick_paise=10), dict(strike_increment=100)):
            with self.assertRaises(ValueError):
                A.verify_units(replace(spec, **change), rows)


class Dispatch(unittest.TestCase):
    def test_funded_nonfill_unresolved_reach_audit(self):
        tape = known()
        funded, _ = B.replay(tape, S.generate(tape, FEE).arms["retest"], FEE, .25, "one")
        self.assertEqual((funded["trace"][0]["result"], check(tape, funded)), ("FUNDED", 2))
        away = known(ce=option_path((H13 + 41, (2395, 2400))))
        theses = S.generate(away, FEE).arms["retest"]
        nonfill, _ = B.replay(away, theses, FEE, 3.0, "one")
        self.assertEqual((nonfill["trace"][0]["result"], check(away, nonfill, delay=3.0)), ("NONFILL", 0))
        dry = known(ce=option_path((H13 + 42, (None, 2100))))
        stuck, _ = B.replay(dry, S.generate(dry, FEE).arms["retest"], FEE, .25, "one")
        self.assertEqual((stuck["open_lots"], check(dry, stuck)), (1, 1))

    def test_audit_rejects_tampering(self):
        tape = known()
        row, _ = B.replay(tape, S.generate(tape, FEE).arms["retest"], FEE, .25, "full")
        self.assertEqual(check(tape, row, "full"), 2)
        self.assertGreater(row["trace"][0]["lots"], 1)
        for mutate in (lambda r: r["orders"][0].__setitem__("fees", r["orders"][0]["fees"] + 1),
                       lambda r: r["orders"][1].__setitem__("packet", r["orders"][1]["packet"] + 1),
                       lambda r: r.__setitem__("realized_net", r["realized_net"] + 1)):
            bad = deepcopy(json.loads(json.dumps(row)))
            mutate(bad)
            with self.assertRaises(AssertionError):
                check(tape, bad, "full")
        # A hidden one-lot clamp must be caught by the sizing recomputation.
        clamped, _ = B.replay(tape, S.generate(tape, FEE).arms["retest"], FEE, .25, "one")
        with self.assertRaises(AssertionError):
            check(tape, clamped, "full")

    def test_shared_allowance_bounds_full_size(self):
        tape = known()
        row, _ = B.replay(tape, S.generate(tape, FEE).arms["retest"], FEE, .25, "full")
        reserve = row["journal"]["journal"][0][4]
        lots = row["trace"][0]["lots"]
        self.assertLessEqual(lots * (reserve + FEE.fixed), B.ALLOWANCE)
        self.assertGreater(lots, 3)


class Reclaim(unittest.TestCase):
    def test_reclaim_needs_return_and_new_state_above_k(self):
        tape = known(index=index_path((H13 + 50, 25007.4), (H13 + 60, 25007.6)))
        ep = episode(tape)
        self.assertEqual(ep.K, 2.5)
        self.assertEqual(S.reclaim_state(tape, ep).recv, H13 + 60.5)
        self.assertIsNone(S.reclaim_state(tape, replace(ep, return_packet=None)))
        arm, _ = S.reclaim_arm(tape, S.generate(tape, FEE))
        self.assertEqual([t.cue.clock for t in arm], [H13 + 60.5])
        self.assertEqual(arm[0].cue.limit, ep.break_limit)

    def test_reclaim_window_ends_with_episode(self):
        tape = known(index=index_path((H13 + 141, 25020.0)))
        self.assertIsNone(S.reclaim_state(tape, episode(tape)))

    def test_band_needs_earlier_distinct_state_above_k(self):
        # In band directly from the break: no witness yet. It fires only after a state above K.
        tape = known(index=[(H13, 25000.0), (H13 + 20, 25012.0), (H13 + 30, 25006.0),
                            (H13 + 35, 25013.0), (H13 + 40, 25006.5)])
        state, above, first = S.band_state(tape, episode(tape))
        self.assertEqual((first.recv, above.recv, state.recv), (H13 + 30.5, H13 + 35.5, H13 + 40.5))
        direct = known(index=[(H13, 25000.0), (H13 + 20, 25012.0), (H13 + 30, 25006.0),
                              (H13 + 33, 25000.0)])
        self.assertIsNone(S.band_state(direct, episode(direct))[0])

    def test_band_excludes_below_edge_and_repeated_break_price(self):
        tape = known(index=[(H13, 25000.0), (H13 + 20, 25012.0), (H13 + 40, 25004.9),
                            (H13 + 45, 25020.0), (H13 + 50, 25005.0)])
        self.assertEqual(S.band_state(tape, episode(tape))[0].recv, H13 + 50.5)


class Excursion(unittest.TestCase):
    def cross(self, side, packet, clock, high, low):
        return S.Cross(side, packet, clock, high + 5 if side == 1 else low - 5, high, low)

    def test_midpoint_reset_and_independent_sides(self):
        logic = S.ExcursionTracker()
        first = logic.on_break(self.cross(1, 1, 10.0, 110.0, 90.0))
        logic.observe(11.0, 100.5)
        self.assertEqual(logic.on_break(self.cross(1, 2, 20.0, 120.0, 108.0)), first)
        put = logic.on_break(self.cross(-1, 3, 25.0, 125.0, 115.0))
        logic.observe(26.0, 100.0)
        self.assertNotEqual(logic.on_break(self.cross(1, 4, 30.0, 105.0, 95.0)), first)
        self.assertNotEqual(put, first)
        self.assertEqual(logic.on_break(self.cross(-1, 5, 40.0, 104.0, 98.0)), put)
        logic.observe(41.0, 120.0)
        self.assertNotEqual(logic.on_break(self.cross(-1, 6, 50.0, 119.0, 111.0)), put)

    def test_split_restart_matches_and_dedup_consumes_nonfill(self):
        tape = known(index=index_path((H13 + 200, 25016.0)))
        crosses = [S.Cross(1, 920, H13 + 20.5, 25012.0, 25005.0, 24995.0),
                   S.Cross(1, 1100, H13 + 200.5, 25016.0, 25012.0, 25003.0)]
        whole = S.excursion_labels(tape, crosses)[0]
        self.assertEqual(len(set(whole.values())), 1)
        for split in (1, 20, 100, 300, 600):
            self.assertEqual(S.excursion_labels(tape, crosses, split=split)[0], whole)
        away = known(ce=option_path((H13 + 41, (2395, 2400)), (H13 + 100, (2095, 2100))))
        cues = [hand_cue(away, H13 + 40.5, H13 + 20.5, "a"), hand_cue(away, H13 + 120.5, H13 + 110.0, "b")]
        plain, _ = B.replay(away, cues, FEE, .25, "one")
        dedup, _ = B.replay(away, cues, FEE, .25, "one", excursions=dict(a="X1", b="X1"))
        self.assertEqual([t["result"] for t in plain["trace"]], ["NONFILL", "FUNDED"])
        self.assertEqual([t["result"] for t in dedup["trace"]], ["NONFILL"])
        self.assertEqual(dedup["attempts"]["DEDUP_CONSUMED"], 1)


class Limits(unittest.TestCase):
    def test_tight_limit_uses_return_quote_and_never_loosens(self):
        tape = known()
        src = S.generate(tape, FEE)
        self.assertEqual(S.tight_arm(tape, src)[0].cue.limit, 2120)
        rich = known(ce=[(0, (1995, 2000)), (H13 + 20, (2195, 2200)), (H13 + 40, (2210, 2215))])
        self.assertEqual(S.tight_arm(rich, S.generate(rich, FEE))[0].cue.limit, 2220)

    def test_first_packet_only_versus_ttl(self):
        tape = known(ce=option_path((H13 + 41, (2395, 2400)), (H13 + 42, (2095, 2100))))
        theses = S.generate(tape, FEE).arms["retest"]
        ttl, _ = B.replay(tape, theses, FEE, .75, "one")
        ioc, _ = B.replay(tape, theses, FEE, .75, "one", fill_mode="first_packet")
        self.assertEqual((ttl["trace"][0]["result"], ioc["trace"][0]["result"]), ("FUNDED", "NONFILL"))
        self.assertEqual(ioc["trace"][0]["ttl"], ttl["trace"][0]["ttl"])
        check(tape, ttl, delay=.75)
        check(tape, ioc, delay=.75, fill_mode="first_packet")
        with self.assertRaises(AssertionError):
            check(tape, ioc, delay=.75)


class Routes(unittest.TestCase):
    def tape(self, itm_gap=()):
        series = {SPOT: index_rows(KNOWN_INDEX), CE: option_rows(KNOWN_CE), PE: option_rows(PUT),
                  12: option_rows([(0, (3995, 4000)), (H13 + 40, (3795, 3800))]),
                  13: option_rows([(0, (6995, 7000)), (H13 + 40, (6695, 6700))], gaps=itm_gap),
                  14: option_rows(PUT), 15: option_rows(PUT)}
        return SynthTape(series)

    def test_atm_and_one_step_itm_follow_the_side(self):
        tape = self.tape()
        src = S.generate(tape, FEE)
        ep = next(iter(src.episodes.values()))
        self.assertEqual(S.route_selection(tape, FEE, ep, 0)["token"], 12)
        self.assertEqual(S.route_selection(tape, FEE, ep, -1)["token"], 13)
        put = replace(ep, side=-1)
        self.assertEqual(S.route_selection(tape, FEE, put, -1)["token"], 15)
        arm, rows = S.route_arm(tape, FEE, src, "ITM1")
        self.assertEqual((arm[0].cue.token, rows[0]["status"], rows[0]["break_limit"]), (13, "SELECTED", 7070))
        row, _ = B.replay(tape, arm, FEE, .25, "full")
        self.assertEqual(check(tape, row, "full"), len(row["orders"]))

    def test_selection_is_strictly_before_and_affordable(self):
        tape = self.tape(itm_gap=[(H13 - 3, H13)])
        src = S.generate(tape, FEE)
        ep = next(iter(src.episodes.values()))
        self.assertEqual(S.route_selection(tape, FEE, ep, -1)["status"], "NO_STRICT_QUOTE")
        dear = SynthTape({SPOT: index_rows(KNOWN_INDEX), CE: option_rows(KNOWN_CE), PE: option_rows(PUT),
                          12: option_rows([(0, (19995, 20000))])})
        self.assertEqual(S.route_selection(dear, FEE, ep, 0)["status"], "NOT_AFFORDABLE")


class Boundary(unittest.TestCase):
    def test_level_never_tighter_than_return(self):
        ep = episode(known())
        self.assertEqual(B.adverse_level(ep), min(ep.range_edge - ep.K, ep.return_price))
        deep = replace(ep, return_price=ep.range_edge - 9)
        self.assertEqual(B.adverse_level(deep), ep.range_edge - 9)
        put = replace(ep, side=-1, range_edge=100.0, K=2.0, return_price=100.5)
        self.assertEqual(B.adverse_level(put), 102.0)
        self.assertEqual(B.adverse_level(replace(put, return_price=104.0)), 104.0)

    def test_move_between_return_and_level_only_exits_the_old_boundary(self):
        # Return 25003.0, level 25002.5: states at 25002.8/.7 are adverse to the return only.
        tape = known(index=index_path((H13 + 50, 25002.8), (H13 + 52, 25002.7)),
                     ce=option_path((H13 + 45, (1995, 2000))))
        old, ep = one_exit(tape, "boundary_confirm")
        new, _ = one_exit(tape, "adverse_confirm")
        self.assertEqual(old["trace"][0]["exit"]["reason"], "CONFIRMED_BOUNDARY")
        self.assertEqual(new["trace"][0]["exit"]["reason"], "H480")
        self.assertEqual((check(tape, old), check(tape, new)), (2, 2))

    def test_confirmed_adverse_needs_two_states_and_damaged_value(self):
        tape = known(index=index_path((H13 + 50, 25002.0), (H13 + 52, 25001.0)),
                     ce=option_path((H13 + 45, (1995, 2000))))
        row, _ = one_exit(tape, "adverse_confirm")
        self.assertEqual((row["trace"][0]["exit"]["reason"], row["trace"][0]["exit"]["decided"]),
                         ("CONFIRMED_BOUNDARY", H13 + 52.5))
        rising = known(index=index_path((H13 + 50, 25002.0), (H13 + 52, 25001.0)),
                       ce=option_path((H13 + 45, (2150, 2155))))
        held, _ = one_exit(rising, "adverse_confirm")
        self.assertEqual(held["trace"][0]["exit"]["reason"], "H480")
        dry = known(index=index_path((H13 + 50, 25002.0), (H13 + 52, 25001.0)),
                    ce=option_path((H13 + 45, (None, 2100))))
        self.assertEqual(one_exit(dry, "adverse_confirm")[0]["open_lots"], 1)


class Deadline(unittest.TestCase):
    def state(self, tape, policy="deadline_unproven", ep=None):
        row, _ = one_exit(tape, policy, ep)
        return row, row["trace"][0]["exit"]["detail"]["state"], row["trace"][0]["exit"]["reason"]

    def test_request_reclaim_and_value_variants(self):
        flat = known(index=index_path(), ce=option_path((H13 + 100, (1995, 2000))))
        row, state, reason = self.state(flat)
        self.assertEqual((state, reason, row["trace"][0]["exit"]["decided"]),
                         ("REQUEST", "DEADLINE_UNPROVEN", H13 + 140.5))
        self.assertGreater(row["orders"][1]["recv"], H13 + 140.5)
        self.assertEqual(check(flat, row), 2)
        self.assertEqual(self.state(flat, "deadline_damaged")[2], "DEADLINE_UNPROVEN")
        lifted = known(index=index_path(), ce=option_path((H13 + 100, (2200, 2205))))
        self.assertEqual(self.state(lifted, "deadline_damaged")[1:], ("VALUE_NOT_DAMAGED", "H480"))
        proven = known(index=index_path((H13 + 90, 25009.0), (H13 + 95, 25000.0)))
        proven.series[CE] = known(ce=option_path()).series[CE]
        self.assertEqual(self.state(proven)[1:], ("RECLAIMED", "H480"))

    def test_unknown_not_applicable_and_earlier_exit(self):
        gap = known(index=index_path(), ce=option_path(), index_gaps=[(H13 + 80, H13 + 90)])
        self.assertEqual(self.state(gap)[1:], ("UNKNOWN_NO_DECISION", "H480"))
        blind = known(index=index_path(), ce=option_path((H13 + 135, (None, 2100)), (H13 + 150, (2095, 2100))))
        self.assertEqual(self.state(blind, "deadline_damaged")[1:], ("UNKNOWN_NO_DECISION", "H480"))
        base = known(index=index_path(), ce=option_path())
        ep = episode(base)
        # The episode check (break + 120s) falls before the fill; the cue itself is unchanged.
        late = replace(ep, break_clock=ep.return_clock - 119.9)
        row, _ = B.replay(base, [episode_cue(base, ep)], FEE, .25, "one", policy="deadline_unproven",
                          episodes={ep.episode: late})
        self.assertEqual((row["trace"][0]["exit"]["detail"]["state"], row["trace"][0]["exit"]["reason"]),
                         ("DEADLINE_NOT_APPLICABLE", "H480"))
        winner = known(index=index_path())
        self.assertEqual(self.state(winner)[1:], ("EXITED_BEFORE_CHECK", "NET_TARGET"))
        dry = known(index=index_path(), ce=option_path((H13 + 100, (None, 2100))))
        self.assertEqual(self.state(dry)[0]["open_lots"], 1)


class Target(unittest.TestCase):
    def test_level_and_new_post_fill_crossing(self):
        ep = episode(known())
        self.assertEqual(B.range_target(ep), 25015.0)
        # Beyond the level at the fill: it must fall below and cross again.
        tape = known(index=[(H13, 25000.0), (H13 + 20, 25012.0), (H13 + 40, 25003.0),
                            (H13 + 41, 25016.0), (H13 + 60, 25010.0), (H13 + 80, 25015.0)],
                     ce=option_path())
        row, _ = B.replay(tape, [episode_cue(tape, episode(tape))], FEE, 3.0, "one",
                          policy="range_target", episodes={episode(tape).episode: episode(tape)})
        self.assertEqual((row["trace"][0]["exit"]["reason"], row["trace"][0]["exit"]["decided"]),
                         ("RANGE_TARGET", H13 + 80.5))
        self.assertEqual(check(tape, row, delay=3.0), 2)

    def test_premium_target_removed_and_stop_kept(self):
        rich = known(index=index_path(), ce=option_path((H13 + 60, (3395, 3400))))
        self.assertEqual(one_exit(rich, "c0")[0]["trace"][0]["exit"]["reason"], "NET_TARGET")
        self.assertEqual(one_exit(rich, "range_target")[0]["trace"][0]["exit"]["reason"], "H480")
        self.assertEqual(one_exit(rich, "no_target")[0]["trace"][0]["exit"]["reason"], "H480")
        crash = known(index=index_path(), ce=option_path((H13 + 60, (995, 1000))))
        for policy in ("range_target", "no_target"):
            self.assertEqual(one_exit(crash, policy)[0]["trace"][0]["exit"]["reason"], "NET_STOP")
        dry = known(index=index_path(), ce=option_path((H13 + 42, (None, 2100))))
        self.assertEqual(one_exit(dry, "no_target")[0]["open_lots"], 1)

    def test_unknown_policy_refused(self):
        with self.assertRaises(ValueError):
            one_exit(known(), "trail")


class PureStress(unittest.TestCase):
    def test_same_packets_higher_fees(self):
        tape = known()
        base, _ = B.replay(tape, S.generate(tape, FEE).arms["retest"], FEE, .25, "one")
        pure = B.reprice(tape, base, FEE)
        keys = ("side", "token", "packet", "units", "premium", "decision")
        self.assertEqual([[o[k] for k in keys] for o in pure["orders"]],
                         [[o[k] for k in keys] for o in base["orders"]])
        self.assertEqual(pure["total_fees"], base["total_fees"] + 1000)
        self.assertEqual(pure["realized_net"], base["realized_net"] - 1000)
        self.assertEqual(pure["feasibility"]["refused"], 0)
        check(tape, pure, frozen=True, sizing=False, tariff=TARIFF | dict(fixed=FEE.fixed + 500))

    def test_higher_reserve_that_cannot_fit_is_not_funded(self):
        # 6,900 rupee premium per lot: one lot fits at base fees; the room is then cut to the reserve.
        tape = known()
        base, _ = B.replay(tape, S.generate(tape, FEE).arms["retest"], FEE, .25, "full")
        intent = base["trace"][0]
        need = intent["lots"] * (B.reserve(intent["lots"], intent["limit"], FEE) + FEE.fixed)
        original = B.ALLOWANCE
        try:
            B.ALLOWANCE = need
            pure = B.reprice(tape, base, FEE)
        finally:
            B.ALLOWANCE = original
        self.assertEqual(pure["feasibility"]["refused"], 1)
        self.assertEqual((pure["orders"], pure["cash"], pure["trace"][0]["result"]),
                         ([], B.OPENING, "REFUSED_HIGHER_RESERVE"))


class Restart(unittest.TestCase):
    def test_book_snapshot_between_campaigns(self):
        flat = known(ce=option_path((H13 + 100, (3395, 3400)), (H13 + 102, (2095, 2100))))
        cues = [hand_cue(flat, H13 + 40.5, H13 + 20.5, "a"), hand_cue(flat, H13 + 180.5, H13 + 170.0, "b")]
        whole, _ = B.replay(flat, cues, FEE, .25, "one")
        first = B.Book(flat, FEE, .25, "one")
        first.attempt(cues[0])
        second = B.Book(flat, FEE, .25, "one")
        second.restore(json.loads(json.dumps(first.snapshot())))
        self.assertTrue(second.admissible(cues[1].cue))
        second.attempt(cues[1])
        self.assertEqual(json.dumps(second.result(), sort_keys=True), json.dumps(whole, sort_keys=True))


class ScoreDispatch(unittest.TestCase):
    """Every registered arm through the real score, repricing and comparison paths."""

    def test_every_arm_and_summary_on_synthetic_depth(self):
        from types import SimpleNamespace
        import compare554
        import money554
        tape = Routes().tape()
        fees = {"base": FEE, "extra_fee": FEE.plus(500)}
        src = {name: S.generate(tape, fee) for name, fee in fees.items()}
        ctx = compare554.Context.__new__(compare554.Context)
        ctx.spec = SimpleNamespace(lot_units=65, calendar=tape.spec.calendar)
        ctx.tape, ctx.arms, ctx.c0_exit = tape, fees, {}
        reference = {}
        records = {}
        every = [arm for family, (arms, _) in money554.FAMILIES.items() if family != "REF" for arm in arms]
        self.assertEqual(len(every), 24)
        for profile in ("one", "full"):
            for scenario, delay in (("ordinary", .25), ("adverse", 3.0)):
                plain, _ = B.replay(tape, src["base"].arms["retest"], FEE, delay, profile)
                for treatment, row in (("base", plain), ("pure5", B.reprice(tape, plain, FEE)),
                                       ("adaptive5", B.replay(tape, src["extra_fee"].arms["retest"],
                                                              fees["extra_fee"], delay, profile)[0])):
                    reference[f"{profile}|{scenario}|{treatment}"] = compare554.metrics(ctx, row, treatment)
                for arm in every:
                    base = money554.run_arm(tape, arm, src["base"], FEE, delay, profile)
                    check(tape, base, profile, delay,
                          "first_packet" if arm == "EN557-C" else "ttl")
                    pure = B.reprice(tape, base, FEE)
                    adaptive = money554.run_arm(tape, arm, src["extra_fee"], fees["extra_fee"], delay, profile)
                    for treatment, row in (("base", base), ("pure5", pure), ("adaptive5", adaptive)):
                        records[f"{arm}|{profile}|{scenario}|{treatment}"] = row
                        value = compare554.metrics(ctx, row, treatment)
                        compare554.versus(value, reference[f"{profile}|{scenario}|{treatment}"])
        self.assertEqual(len(records), 24 * 12)
        summary = compare554.phase_summary(ctx, records, reference)
        self.assertEqual(len(summary), 2 * 2 * 2 * 3)
        for family, opened in (("EN559", ["EN559-C"]), ("EN560", ["EN560-B", "EN560-C"])):
            node = money554.paired_cohort(tape, family, opened, fees, src)["one|ordinary"]
            self.assertEqual(len(node["C0"]), len(node["purchases"]))
        lines = compare554.paired_summary(ctx, node, "EN560", "one|ordinary", {})
        self.assertIn("EN560-B", lines)
        base_cohort = money554.reset_cohort(tape, "A", src["base"], FEE, .25)
        for arm in ("EN555-B", "EN557-C", "EN558-ITM1"):
            rows = money554.reset_cohort(tape, arm, src["base"], FEE, .25)
            compare554.cohort_summary(ctx, rows, base_cohort)


class Harness(unittest.TestCase):
    def test_synthetic_schedule_cases(self):
        report = run()
        self.assertTrue(report["PASS"], {k: v for k, v in report["cases"].items() if not v["ok"]})


if __name__ == "__main__":
    unittest.main()
