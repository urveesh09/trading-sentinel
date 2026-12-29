"""TE_DELETE_EXITS (29 Dec 2026): the teacher deletes a call we hold. Not in profit: sold at once and the slot is free
for the next call. In profit: the stop goes up to the buy plus costs. Paper and real."""
import asyncio
import random
from datetime import datetime, timedelta

import pytest

import teacher_trader as tr
from teacher_trade import (BUYING, CANCELLED, CLOSED, IST, MOVE_STOP, OPEN, SELL, WAITING, START_II, CallLevels, Quote, TeacherTrade,
                           TradeRules)
from tests.test_teacher_deleted_call import CALL3, TOKEN3, delete, go_to, restart, world as base
from tests.test_teacher_real_execution import SlowKite, price, quiet
from tests.test_teacher_sensex_rules import held as sensex_held
from tests.test_teacher_trader import (CALL, CALL2, CH, D, EXP, LOT, SMARTER, T0, TOKEN, TOKEN2, FakeKite,  # noqa: F401
                                       _never_more_sell_orders_than_held, run)

BOTH = pytest.mark.parametrize("real", [False, True])


def world(tmp_path, real, **kw):
    fake = SlowKite() if real else None
    w = base(tmp_path, fake, **{"delete_exits": True, **kw})
    w.fake = fake
    return w


async def bought(w, mid=1, text=CALL, token=TOKEN):
    w.post(mid, text)
    await w.poll()
    await go_to(w, 97, token)
    assert w.live(mid).trade.state == OPEN and w.live(mid).held == LOT
    return w.live(mid)


# ============================================================================= not in profit
@BOTH
@pytest.mark.parametrize("on", [False, True])
def test_the_29_december_sequence(tmp_path, real, on):
    """Two trades open, one of them losing; its post is deleted and the next call comes in the same read."""
    w = world(tmp_path, real, delete_exits=on)

    async def go():
        first, second = await bought(w), await bought(w, 2, CALL2, TOKEN2)
        await go_to(w, 88)
        delete(w, 1)
        w.post(3, CALL3)
        await w.poll()
        if not on:                                             # as it happened
            assert first.trade.state == OPEN and "all 2 slots are in use" in w.texts()[-1]
            return
        assert (first.trade.state, first.trade.end_reason, first.held) == (CLOSED, "teacher_deleted", 0)
        assert first.net < 0 and w.trader.book.day_net == first.net
        assert any("Exit the teacher deleted the call" in t for t in w.texts())
        assert any("not in profit: selling at once" in t for t in w.texts())
        assert w.live(3).trade.state == WAITING                # the slot was free
        await go_to(w, 97, TOKEN3)
        assert w.live(3).held == LOT and second.trade.state == OPEN
    run(go())


@BOTH
def test_a_gain_smaller_than_the_costs_is_sold_too(tmp_path, real):
    w = world(tmp_path, real)

    async def go():
        live = await bought(w)
        await go_to(w, 97.5)
        delete(w, 1)
        await w.poll()
        assert live.trade.end_reason == "teacher_deleted"
    run(go())


# ============================================================================= in profit
@BOTH
def test_in_profit_the_stop_goes_to_the_buy_plus_costs(tmp_path, real):
    w = world(tmp_path, real)

    async def go():
        live = await bought(w)
        await go_to(w, 104)
        assert live.trade.stop < live.trade.entry
        delete(w, 1)
        await w.poll()
        t = live.trade
        safe = t.entry + t.cost + D("0.05")
        assert (t.state, t.stop, t.stop_reason, live.held) == (OPEN, safe, "break_even", LOT)
        assert "the stop is now" in w.texts()[-1]
        if real:
            assert w.fake.modified[-1] == safe or any(o.get("trigger_price") == safe for o in w.fake.placed)
        await w.clock(1)
        await go_to(w, 103)
        assert t.state == OPEN and not t.orphan                # decided once
        await go_to(w, float(safe))
        assert (t.state, t.end_reason) == (CLOSED, "break_even")
        assert any("stop at the buy plus costs triggered" in x for x in w.texts())
    run(go())


@BOTH
def test_after_that_the_usual_lock_still_works(tmp_path, real):
    w = world(tmp_path, real)

    async def go():
        live = await bought(w)
        await go_to(w, 104)
        delete(w, 1)
        await w.poll()
        await go_to(w, 112)
        assert live.trade.stop_reason == "protected" and live.trade.stop > 104
        await go_to(w, 105)
        assert live.trade.end_reason == "protected" and live.net > 0
    run(go())


@BOTH
def test_a_profit_already_locked_stays_as_it_is(tmp_path, real):
    w = world(tmp_path, real)

    async def go():
        live = await bought(w)
        await go_to(w, 115)
        stop, order = live.trade.stop, live.stop_order
        delete(w, 1)
        await w.poll()
        assert (live.trade.state, live.trade.stop, live.trade.stop_reason) == (OPEN, stop, "protected")
        assert live.stop_order == order and "already holds some of it" in w.texts()[-1]
    run(go())


# ============================================================================= the awkward moments
@BOTH
@pytest.mark.parametrize("px", [88, 104])
def test_without_a_fresh_price_it_is_done_at_the_next_one(tmp_path, real, px):
    w = world(tmp_path, real)

    async def go():
        live = await bought(w)
        w.now += timedelta(seconds=120)
        delete(w, 1)
        await w.poll()
        assert live.trade.state == OPEN and live.trade.orphan and "No fresh price" in w.texts()[-1]
        await w.clock(1)
        assert live.trade.state == OPEN
        await go_to(w, px)
        assert live.trade.end_reason == "teacher_deleted" if px == 88 else live.trade.stop_reason == "break_even"
    run(go())


@BOTH
def test_a_restart_before_the_next_price_keeps_it(tmp_path, real):
    w = world(tmp_path, real)

    async def go():
        await bought(w)
        w.now += timedelta(seconds=120)
        delete(w, 1)
        await w.poll()
        restart(w, w.fake)
        w.feed.latest.clear()
        assert w.live().trade.orphan
        for _ in range(3):                                     # (real: Zerodha is asked first)
            w.live().next_retry = 0
            await w.clock(1)
        await go_to(w, 88)
        assert w.live().trade.end_reason == "teacher_deleted"
    run(go())


@BOTH
def test_deleted_while_the_trader_was_down(tmp_path, real):
    w = world(tmp_path, real)

    async def go():
        await bought(w)
        delete(w, 1)
        restart(w, w.fake)
        w.feed.latest.clear()
        for _ in range(3):
            w.live().next_retry = 0
            await w.clock(1)
        await w.poll()
        await go_to(w, 88)
        assert w.live().trade.end_reason == "teacher_deleted"
    run(go())


@pytest.mark.parametrize("fills", ["complete", "partial", "none"])
def test_deleted_while_the_buy_is_out(tmp_path, fills):
    """What filled is dealt with; nothing filled: the call ends. Never a second buy."""
    w = world(tmp_path, True)
    w.fake.buy_fill = fills

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 97, 96.5, 97)
        while not w.fake.buys():
            await asyncio.sleep(.001)
        delete(w, 1)
        await w.poll()
        await quiet(w)
        await go_to(w, 96)
        live = w.live()
        assert live.held == 0 and live.trade.end_reason == "teacher_deleted"
        assert live.trade.state == (CANCELLED if fills == "none" else CLOSED)
        await go_to(w, 97)
        await w.clock(5)
        assert len(w.fake.buys()) == 1
    run(go())


def test_a_buy_found_later_is_dealt_with_too(tmp_path):
    w = world(tmp_path, True)

    async def go():
        w.post(1, CALL)
        await w.poll()
        live = w.live()
        live.trade.state = BUYING                              # the reply never came
        await w.fake.place(side="BUY", order_type="LIMIT", quantity=LOT, price=97, exchange="NFO", product="MIS",
                           tradingsymbol=live.contract.tradingsymbol, tag=tr.order_tag(live.call_id, "B", 1))
        live.buy_attempts, live.needs_recovery = 1, True
        live.unclear_tag, live.unclear_until = tr.order_tag(live.call_id, "B", 1), float("inf")
        w.store.save("real", live)
        delete(w, 1)
        await w.poll()
        assert "it is sold unless it earns" in w.texts()[-1]
        for _ in range(3):
            live.next_retry = 0
            await w.clock(1)
        assert live.trade.state == OPEN and live.trade.orphan
        await go_to(w, 90)
        assert live.trade.end_reason == "teacher_deleted" and live.held == 0
    run(go())


def test_a_sale_that_does_not_fill_is_tried_again(tmp_path):
    w = world(tmp_path, True)

    async def go():
        live = await bought(w)
        await go_to(w, 88)
        w.fake.sell_fill = False
        delete(w, 1)
        await w.poll()
        assert live.held == LOT and live.retry_exit == "teacher_deleted"
        w.fake.sell_fill = True
        for _ in range(3):
            await price(w, 95, 94.5, 95, secs=1)               # better meanwhile: the decision stands
            live.next_retry = 0
            await w.clock(1)
        assert live.held == 0 and live.trade.state == CLOSED
    run(go())


@BOTH
def test_a_closed_trade_hears_nothing(tmp_path, real):
    w = world(tmp_path, real)

    async def go():
        live = await bought(w)
        await go_to(w, 79)
        said, net = len(w.texts()), live.net
        delete(w, 1)
        await w.poll()
        assert live.trade.end_reason == "stop" and live.net == net and len(w.texts()) == said
    run(go())


def test_only_with_the_cancel_switch_a_waiting_call_is_marked(tmp_path):
    w = world(tmp_path, False, delete_cancels=False)

    async def go():
        w.post(1, CALL)
        await w.poll()
        delete(w, 1)
        await w.poll()
        assert w.live().trade.state == WAITING and not w.live().trade.orphan
        await go_to(w, 97)
        await go_to(w, 96)
        assert w.live().trade.state == OPEN                    # never bought just to be sold
    run(go())


def test_the_other_lock_followed_beside_ends_too(tmp_path):
    w = world(tmp_path, False, rules=TradeRules(strategy="gsafe_smarter", t1_lock=True, nifty_room="on"))

    async def go():
        live = await bought(w)
        await go_to(w, 104)
        assert live.room.running
        delete(w, 1)
        await w.poll()
        await go_to(w, 103)
        assert live.room.trade.stop == live.trade.stop and live.room.trade.stop_reason == "break_even"
        await go_to(w, 97)
        await w.clock(1)
        assert live.trade.end_reason == "break_even" and not live.room.running
    run(go())


# ============================================================================= the rule by itself
def own(entry=100, sl=85, t1=120, cost=1, strategy=START_II):
    t = TeacherTrade(CallLevels(D(entry), D(entry), (D(t1),), D(sl)), TradeRules.from_env({"TE_STRATEGY": strategy}.get), T0,
                     expiry=EXP, underlying="NIFTY")
    t.on_quote(Quote(T0, D(entry), D(entry), D(entry)))
    t.bought(D(entry), T0, cost=D(cost))
    return t


def q(ltp, bid=None, at=T0 + timedelta(minutes=1)):
    return Quote(at, D(str(ltp)), D(str(ltp if bid is None else bid)), D(str(ltp)))


@pytest.mark.parametrize("ltp,bid,kind", [(90, 89.9, SELL), (101.05, 101.05, SELL), (101.1, 101.05, SELL), (101.05, 101.2, SELL),
                                          (101.1, 101.1, MOVE_STOP), (110, 109, MOVE_STOP)])
def test_the_border_is_the_buy_plus_costs_and_a_tick(ltp, bid, kind):
    t = own()
    act, = t.on_deleted(q(ltp, bid))
    assert act.kind == kind and act.price == (None if kind == SELL else D("101.05")) and not t.orphan


@pytest.mark.parametrize("at,ltp,reason", [("12:00", 85, "stop"), ("15:15", 110, "square_off"), ("15:15", 90, "square_off")])
def test_the_stop_and_the_square_off_keep_their_own_reason(at, ltp, reason):
    t = own()
    h, m = map(int, at.split(":"))
    when = datetime.combine(T0.astimezone(IST).date(), datetime.min.time(), IST).replace(hour=h, minute=m)
    assert t.on_deleted(q(ltp, at=when)) == []
    assert t.on_quote(q(ltp, at=when))[0].reason == reason


def test_it_never_lowers_a_stop_and_survives_a_snapshot():
    rng = random.Random(7)
    for _ in range(300):
        t = own(cost=rng.choice([0, 0.4, 3]))
        for i in range(rng.randint(0, 6)):
            t.on_quote(q(rng.randint(172, 250) / 2, at=T0 + timedelta(seconds=30 + i)))
        if t.state != OPEN:
            continue
        stop = t.stop
        t.orphan = True
        again = own()
        again.restore(t.snapshot())
        assert again.orphan
        px = q(rng.randint(172, 250) / 2, at=T0 + timedelta(minutes=2))
        a, b = t.on_quote(px), again.on_quote(px)
        assert [(x.kind, x.price, x.reason) for x in a] == [(x.kind, x.price, x.reason) for x in b]
        assert t.stop >= stop and not t.orphan or t.end_reason in ("stop", "stop_raised", "protected")
        assert t.state != OPEN or t.stop >= t.entry + t.cost


def test_an_ordinary_snapshot_is_unchanged():
    assert "orphan" not in own().snapshot()


@pytest.mark.parametrize("name", ["second_three", "start_i_two"])
@pytest.mark.parametrize("px", [92, 110])
def test_the_two_sensex_strategies_do_the_same(name, px):
    t = sensex_held(name)
    act, = t.on_deleted(q(px))
    assert act.reason == ("teacher_deleted" if px == 92 else "break_even")
    if px == 110:
        assert t.on_quote(q(101, at=T0 + timedelta(minutes=3)))[0].reason == "break_even"      # no second chance below it


def test_the_second_chance_ends_with_the_post():
    t = sensex_held("second_three")
    assert t.on_quote(q(84)) == [] and t.touched is not None
    assert t.on_deleted(q(83, at=T0 + timedelta(minutes=2)))[0].reason == "teacher_deleted"


def test_the_switch_is_on_unless_turned_off():
    assert tr.TraderSettings.from_env(lambda k: None).delete_exits
    assert not tr.TraderSettings.from_env(lambda k: "off" if k == "TE_DELETE_EXITS" else None).delete_exits


@pytest.mark.parametrize("seed", range(20))
def test_random_days(tmp_path, seed):
    """Calls, deletions, prices, restarts and orders that fill in part or not at all, at any moment: a deleted call never
    stays open below the buy plus costs once a price was seen, never more is sold than held, at most two trades."""
    rng = random.Random(1000 + seed)
    w = world(tmp_path, True)
    fake, read, n = w.fake, set(), 0

    async def go():
        nonlocal n
        for _ in range(45):
            act = rng.random()
            if act < .25:
                n += 1
                w.post(n, CALL.replace("26000", str(rng.choice([26000, 26100, 26200, 26300]))))
                await w.poll()
            elif act < .42 and n:
                m = rng.randint(max(1, n - 2), n)
                delete(w, m)
                await w.poll()
                read.add(f"{CH}:{m}")
            elif act < .48:
                await quiet(w)
                restart(w, fake)
            elif act < .58:
                await w.clock(rng.choice([1, 5]))
            else:
                fake.buy_fill = rng.choice(["complete", "complete", "partial", "none"])
                fake.sell_fill = rng.random() < .85
                px = rng.choice([88, 96, 97, 99, 103, 109])
                await price(w, px, px - .5, px, token=TOKEN + rng.choice([0, 100, 200, 300]), secs=rng.choice([1, 4]))
                await asyncio.sleep(rng.choice([0, .002, .15]))
            assert len([lv for lv in w.trader.live.values() if lv.trade.state in tr.ACTIVE]) <= 2
        await quiet(w)
        fake.buy_fill, fake.sell_fill = "complete", True
        for _ in range(4):
            for token in range(TOKEN, TOKEN + 400, 100):
                await price(w, 99.5, 99, 99.5, token=token, secs=1)
            await quiet(w)
            for lv in w.trader.live.values():
                lv.next_retry = 0
            await w.clock(1)
        for k, lv in w.trader.live.items():
            t = lv.trade
            assert k not in read or t.state in (CLOSED, CANCELLED) or (t.state == OPEN and t.stop >= t.entry + t.cost), \
                (k, t.state, t.entry, t.stop)
            assert lv.held >= 0
    run(go())
