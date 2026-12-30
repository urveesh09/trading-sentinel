"""TE_CLOSE_T1_LOCK (30 Dec 2026): NIFTY buys whose first target is close follow nearer after it, until 20 points of gain."""
import json
import random
from dataclasses import replace
from decimal import Decimal as D

import pytest

import teacher_trader as tr
from teacher_room import ROOM, T1, WIDE
from teacher_trade import (CLOSED, OPEN, SELL, SENSEX_GUARDIAN, START_II, START_III, CallLevels, TeacherTrade, TradeRules,
                           to_tick)
from tests.test_teacher_real_execution import SlowKite
from tests.test_teacher_room import EXPIRY, ON, T, WATCH, bid, held, quote, restart, row, start, walk, world
from tests.test_teacher_trader import _never_more_sell_orders_than_held, run  # noqa: F401

NEAR = replace(ON, close_t1=D(7))
CLOSE = CallLevels(D(84), D(84), (D(90), D(100), D(110)), D(60))      # D = 6


def test_the_steps_of_the_rule():
    t, today = held(NEAR, levels=CLOSE, fill="84", move="1"), held(levels=CLOSE, fill="84", move="1")
    assert t.close_t1 and not today.close_t1
    for x, near, wide in (("88.80", "86.80", "86.80"),                # 80% of D: 2 points behind, as today
                          ("90", "88.50", "88.50"),                   # T1: 75% of D held, as today
                          ("95", "89.00", "88.50"),                   # D behind the best bid, not 14 movements
                          ("100", "95.00", "95.00"),                   # T2: the middle of T1 and T2 is more
                          ("103.95", "97.95", "95.00"),
                          ("104", "97.95", "95.00"),                   # 20 gained: wide again, what was reached stays
                          ("111", "97.95", "97.00"),
                          ("113", "99.00", "99.00")):
        assert walk(t, [x]) is None and walk(today, [x]) is None
        assert (t.stop, today.stop) == (D(near), D(wide)), x
    assert walk(t, ["98.90"]) == D("98.90") and t.end_reason == "protected"


def test_a_run_that_comes_back():
    path = ["88.80", "90", "94", "97.50", "100.40", "96", "94.40", "92", "88.50"]
    lv = CallLevels(D(84), D(84), (D(90), D(120)), D(60))
    assert walk(held(NEAR, levels=lv, fill="84", move="1"), path) == D("94.40")
    assert walk(held(levels=lv, fill="84", move="1"), path) == D("88.50")


@pytest.mark.parametrize("fill,close", [("83", False), ("83.05", True), ("84", True), ("83.50", True)])
def test_seven_points_from_our_own_price(fill, close):
    t = held(NEAR, levels=CLOSE, fill=fill, move="1")
    assert t.close_t1 is close
    walk(t, ["90", "98"])
    today = held(levels=CLOSE, fill=fill, move="1")
    walk(today, ["90", "98"])
    assert (t.stop > today.stop) is close


def test_never_closer_than_the_smallest_trail_and_never_wider_than_today():
    tiny = CallLevels(D(84), D(84), (D("85"), D("130")), D(60))
    t = held(replace(NEAR, min_room=D("0.5")), levels=tiny, fill="84", move="1", cost="0.2")
    walk(t, ["91"])
    assert t.stop == D("89.50")                                          # 1.50 behind, though D is 1
    calm = held(NEAR, levels=CLOSE, fill="84", move="0.1")               # 14 movements are 1.40: less than D
    walk(calm, ["98"])
    assert calm.stop == D("96.50")


def test_only_nifty_and_only_with_the_roomier_lock():
    for t in (held(NEAR, "SENSEX", levels=CLOSE, fill="84"), held(replace(NEAR, nifty_room="off"), levels=CLOSE, fill="84"),
              held(replace(NEAR, nifty_room="watch"), levels=CLOSE, fill="84"),
              held(TradeRules(nifty_room="on", close_t1=D(7)), levels=CLOSE, fill="84")):
        assert not t.close_t1
    waiting = TeacherTrade(CLOSE, NEAR, T, expiry=EXPIRY, underlying="NIFTY")
    assert not waiting.close_t1                                           # not bought yet


def test_settings():
    env = lambda s, **kw: TradeRules.from_env({"TE_STRATEGY": s, **kw}.get).close_t1
    assert env(START_II) == env(START_III) == D(7)
    assert env(SENSEX_GUARDIAN) is env("pinnacle_g_stretch3") is env("gsafe_smarter") is TradeRules().close_t1 is None
    assert env(START_II, TE_CLOSE_T1_LOCK="off") is None and env(START_II, TE_CLOSE_T1_LOCK=" ") == D(7)
    assert env(SENSEX_GUARDIAN, TE_CLOSE_T1_LOCK="on") == D(7)
    with pytest.raises(ValueError):
        env(START_II, TE_CLOSE_T1_LOCK="maybe")
    for bad in (D(0), D(-1), D(21)):
        with pytest.raises(ValueError):
            TradeRules(close_t1=bad)
    on, off = (TradeRules.from_env({"TE_STRATEGY": START_II, "TE_CLOSE_T1_LOCK": x}.get) for x in ("on", "off"))
    assert replace(on, close_t1=None) == off                              # nothing else changes


def reference(fill, cost, targets, stop, move, bids):
    """The rule written again from its description: (index of the sale, stops)."""
    gap, floor, peak, stops = targets[0] - fill, fill + max(D(2), cost + D("0.05")), fill, []
    second = targets[1] if len(targets) > 1 else targets[0] + gap
    for i, b in enumerate(bids):
        if b <= stop:
            return i, stops
        peak = max(peak, b)
        if peak >= fill + gap * D("0.8") and peak > floor:
            least = max(gap / 10, D("1.5"))
            if peak < targets[0]:
                level = peak - (D(2) if gap < 10 else D(4) if gap <= 20 else max(least, D(4)))
            else:
                behind = max(least, 14 * move)
                if gap < 7 and peak < fill + 20:
                    behind = min(behind, max(gap, D("1.5")))
                level = max(fill + gap * D("0.75"), peak - behind)
                if peak >= second:
                    level = max(level, (targets[0] + second) / 2)
            level = to_tick(max(level, floor), D("0.05"))
            if level > stop:
                if b <= level:
                    return i, stops
                stop = level
        stops.append(stop)
    return None, stops


@pytest.mark.parametrize("seed", range(40))
def test_random_paths_match_the_description_across_restarts(seed):
    rnd, near = random.Random(1000 + seed), 0
    for _ in range(25):
        entry, d = D(rnd.randrange(20, 250)), D(rnd.choice([3, 4, 5, 6, 7, 8, 10, 15]))
        targets = tuple(entry + n * d for n in range(1, rnd.choice([2, 3, 4])))
        lv = CallLevels(entry, entry, targets, (entry * D("0.6")).quantize(D(1)))
        fill = min(entry + D(rnd.randrange(0, int(d * 10))) / 20, TeacherTrade(lv, NEAR, T, expiry=EXPIRY,
                                                                              underlying="NIFTY").band_high)
        cost, move = D(rnd.randrange(5, 150)) / 100, D(rnd.randrange(1, 40)) / 20
        x, bids = fill, []
        for _ in range(rnd.randrange(20, 160)):
            x = max(D("0.05"), x + D(rnd.randrange(-22, 30)) / 20 * (1 + d / 15))
            bids.append(to_tick(x, D("0.05")))
        t = held(NEAR, fill=fill, levels=lv, cost=cost, move=move)
        near += t.close_t1
        want, got, seen = reference(fill, cost, targets, t.stop, move, bids), None, []
        for i, b in enumerate(bids):
            before = t.stop
            if any(a.kind == SELL for a in t.on_quote(quote(b, i))):
                got = i
                break
            assert t.stop >= before
            seen.append(t.stop)
            if rnd.random() < .2:
                snap, known = json.loads(json.dumps(t.snapshot())), t.move is not None
                t = TeacherTrade(lv, NEAR, T, expiry=EXPIRY, underlying="NIFTY")
                t.restore(snap)
                t.movement = (lambda at: D(99)) if known else (lambda at: move)     # never measured again
        assert (got, seen) == want
    assert near


@pytest.mark.parametrize("seed", range(20))
def test_far_targets_trade_exactly_as_before(seed):
    rnd = random.Random(seed)
    lv = CallLevels(D(100), D(100), (D(107), D(114)), D(70))              # D = 7: not close
    a, b, x = held(NEAR, fill="100", levels=lv, move="0.6"), held(fill="100", levels=lv, move="0.6"), 100.0
    for i in range(400):
        x = max(40.0, x + rnd.choice([-1.5, -.6, -.2, .25, .7, 1.6]))
        q = quote(to_tick(D(str(round(x, 2))), D("0.05")), i)
        assert a.on_quote(q) == b.on_quote(q) and a.stop == b.stop
        if a.state != OPEN:
            break


# ------------------------------------------------------------------------------------------- in the trader
def near_world(tmp_path, fake=None, away=5, **kw):
    """CALL is bought at 97.10; its first target is put `away` points above that."""
    w = world(tmp_path, fake, rules=replace(NEAR, min_room=D(1)), **kw)

    async def go():
        live = await start(w)
        t = live.trade
        lv = CallLevels(live.levels.entry_low, live.levels.entry_high, (t.entry + away, t.entry + 30, t.entry + 60), live.levels.stop)
        live.levels = t.levels = lv
        live.room = None                                                  # begun again with these targets
        return live
    return w, go


@pytest.mark.parametrize("real", [False, True])
def test_it_sells_and_todays_lock_is_followed_beside_it(tmp_path, real):
    w, begin = near_world(tmp_path, SlowKite() if real else None)

    async def go():
        live = await begin()
        e = float(live.trade.entry)
        live.moves.value = lambda at: D(1)
        live.trade.movement = lambda at: D(1)
        for up in (4, 5, 12, 16):
            await bid(w, round(e + up, 2))
        assert live.room.kind == WIDE and live.trade.stop == live.trade.entry + 11
        assert live.room.trade.stop == live.trade.entry + D("3.75")       # 75% of D: 14 movements are further away
        await bid(w, round(e + 10.9, 2))
        assert live.trade.state == CLOSED and live.held == 0 and live.room.running
        await bid(w, round(e + 3.5, 2))
        assert not live.room.running and live.room.exit == live.trade.entry + D("3.5")
        got = row(w)
        assert got["kind"] == WIDE and got["locked"] == 1
        made = live.sell_value - live.room.exit * live.sold_qty
        text = w.trader.report_text(w.now.date())
        assert f"wide lock: about {tr.money(live.room.exit)}, the close-T1 lock made {tr.money(made)} more" in text
        assert f"Close-T1 NIFTY lock against the wide one, before charges: {tr.money(made)} today." in text
        assert "Roomier NIFTY lock against" not in text
    run(go())


def test_a_far_target_is_still_compared_with_the_earlier_lock(tmp_path):
    w, begin = near_world(tmp_path, away=12)

    async def go():
        live = await begin()
        await bid(w, float(live.trade.entry) + 2)
        assert live.room.kind == T1 and not live.trade.close_t1
    run(go())


@pytest.mark.parametrize("real", [False, True])
def test_a_restart_keeps_stop_and_kind(tmp_path, real):
    fake = SlowKite() if real else None
    w = world(tmp_path, fake, rules=replace(NEAR, close_t1=D(20)))        # CALL's own first target counts as close

    async def go():
        live = await start(w)
        e, d = float(live.trade.entry), float(live.levels.targets[0] - live.trade.entry)
        assert live.trade.close_t1 and d < 18
        for up in (d * .85, d, d + 1.5):
            await bid(w, round(e + up, 2))
        restart(w, fake)
        back = w.live()
        back.needs_recovery = False
        assert (back.trade.stop, back.trade.move, back.trade.close_t1, back.room.kind) == \
            (live.trade.stop, live.trade.move, True, WIDE)
        assert back.room.trade.rules.close_t1 is None and back.room.trade.room
    run(go())


def test_the_recorder_of_the_watch_setting_uses_the_whole_rule(tmp_path):
    w = world(tmp_path, rules=replace(WATCH, close_t1=D(20)))

    async def go():
        live = await start(w)
        await bid(w, 97.5)
        assert live.room.kind == ROOM and live.room.trade.close_t1 and not live.trade.close_t1
    run(go())
