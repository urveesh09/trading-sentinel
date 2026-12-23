"""A call the teacher deletes before we bought it ends and frees its slot (23 Dec 2026: a call was
deleted soon after it came, and its corrected post was refused because the deleted call still held the second slot). A trade already bought carries on."""
import asyncio
import random
from dataclasses import replace

import pytest

import teacher_observer as to
import teacher_trader as tr
from teacher_trade import BUYING, CANCELLED, CLOSED, OPEN, WAITING
from tests.test_teacher_real_execution import SlowKite, price, quiet, slow
from tests.test_teacher_trader import (CALL, CALL2, CH, D, LOT, OWNER_ID, SMARTER, TOKEN, TOKEN2, FakeKite, World,
                                       _never_more_sell_orders_than_held, _outside_sell, run)  # noqa: F401

CALL3 = CALL.replace("26000", "26200")
TOKEN3 = TOKEN + 200


def world(tmp_path, fake=None, **kw):
    kw = {"delete_cancels": True, "corrections": True, "fresh_replace": True, "rules": SMARTER, **kw}
    if fake is not None:
        kw.update(mode="real", broker=slow(fake))
    w = World(tmp_path, wallet=D(100000), **kw)
    w.trader.oi_signal = lambda *_: 0
    return w


def delete(w, mid):
    w.obs.process(to.ChannelEvent(CH, mid, "delete", w.now, w.now))


def restart(w, fake=None):
    w.trader = w.make(slow(fake) if fake is not None else None)
    w.trader.oi_signal = lambda *_: 0
    w.trader.ensure_day(w.now.date())


async def go_to(w, px, token=TOKEN):
    await price(w, px, px - .5, px, token=token, secs=1) if w.trader.mode == "real" else \
        await w.tick(px, bid=px - .5, ask=px, token=token)
    await quiet(w)


@pytest.mark.parametrize("real", [False, True])
@pytest.mark.parametrize("on", [False, True])
def test_the_23_december_sequence(tmp_path, real, on):
    w = world(tmp_path, SlowKite() if real else None, delete_cancels=on)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await go_to(w, 97)                                     # slot 1: bought
        assert w.live(1).trade.state == OPEN
        w.post(2, CALL2)                                       # slot 2: waiting (no price yet)
        await w.poll()
        delete(w, 2)
        w.post(3, CALL3, delay=2)                              # the corrected post, read in the same poll
        await w.poll()
        if not on:                                             # as it happened
            assert w.live(2).trade.state == WAITING and f"{CH}:3" not in w.trader.live
            assert "all 2 slots are in use" in w.texts()[-1]
            return
        gone = w.live(2)
        assert (gone.trade.state, gone.trade.end_reason) == (CANCELLED, "teacher_deleted")
        assert any("the teacher deleted this call. No buy attempted" in t for t in w.texts())
        assert w.live(3).trade.state == WAITING and TOKEN2 not in w.feed.tokens
        await go_to(w, 97, TOKEN2)
        await go_to(w, 97, TOKEN3)
        assert gone.bought_qty == 0 and w.live(3).bought_qty == LOT
        assert w.live(1).trade.state == OPEN                   # the open trade never noticed
    run(go())


@pytest.mark.parametrize("real", [False, True])
def test_a_bought_trade_carries_on(tmp_path, real):
    w = world(tmp_path, SlowKite() if real else None)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await go_to(w, 97)
        stop, order = w.live().trade.stop, w.live().stop_order
        delete(w, 1)
        await w.poll()
        await w.clock(1)
        live = w.live()
        assert (live.trade.state, live.trade.stop, live.stop_order, live.held) == (OPEN, stop, order, LOT)
        assert "The trade carries on by the rules" in w.texts()[-1]
        await go_to(w, 79)                                     # and still sells at its stop
        assert live.trade.state == CLOSED
    run(go())


def test_deleted_during_the_account_checks_sends_no_order(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 97, 96.5, 97)
        await asyncio.sleep(.02)
        assert w.live().trade.state == BUYING and not fake.placed
        delete(w, 1)
        await w.poll()
        assert w.live().trade.end_reason == "teacher_deleted" and not fake.placed
        await go_to(w, 97)
        await w.clock(1)
        assert not fake.placed
    run(go())


@pytest.mark.parametrize("fills", ["complete", "partial", "none"])
def test_deleted_while_the_order_is_out(tmp_path, fills):
    """Whatever filled is an ordinary trade with its stop; nothing filled: the call ends, no second try."""
    fake = SlowKite()
    fake.buy_fill = fills
    w = world(tmp_path, fake)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 97, 96.5, 97)
        while not fake.buys():
            await asyncio.sleep(.001)
        delete(w, 1)
        await w.poll()
        await quiet(w)
        live = w.live()
        if fills == "none":
            assert (live.trade.state, live.trade.end_reason) == (CANCELLED, "teacher_deleted")
        else:
            assert live.trade.state == OPEN and live.held == (LOT if fills == "complete" else LOT // 2)
            assert live.stop_order and any("carries on by the rules" in t for t in w.texts())
        fake.buy_fill = "complete"
        live.last_unfilled = 0
        await go_to(w, 97)
        await w.clock(5)
        assert len(fake.buys()) == 1
    run(go())


@pytest.mark.parametrize("filled", [False, True])
def test_deleted_while_the_buys_outcome_is_unknown(tmp_path, filled):
    fake = SlowKite()
    fake.buy_fill = "complete" if filled else "none"
    w = world(tmp_path, fake)

    async def go():
        w.post(1, CALL)
        await w.poll()
        w.live().trade.state = BUYING                          # the reply never came
        await fake.place(side="BUY", order_type="LIMIT", quantity=LOT, price=97, tradingsymbol=w.live().contract.
                         tradingsymbol, exchange="NFO", product="MIS", tag=tr.order_tag(w.live().call_id, "B", 1))
        live = w.live()
        live.buy_attempts, live.needs_recovery = 1, True
        live.unclear_tag, live.unclear_until = tr.order_tag(live.call_id, "B", 1), float("inf")
        w.store.save("real", live)
        delete(w, 1)
        await w.poll()
        assert live.trade.state == BUYING and "A buy order was already out" in w.texts()[-1]
        for _ in range(3):
            live.next_retry = 0
            await w.clock(1)
        assert live.trade.state == (OPEN if filled else CANCELLED) and len(fake.buys()) == 1
        assert live.trade.end_reason == (None if filled else "teacher_deleted")
    run(go())


@pytest.mark.parametrize("seen", [False, True])
def test_a_restart_ends_a_deleted_call_before_it_can_buy(tmp_path, seen):
    """seen: the older version had already read the deletion and kept waiting (as on 23 Dec)."""
    w = world(tmp_path, delete_cancels=not seen)

    async def go():
        w.post(1, CALL)
        await w.poll()
        delete(w, 1)
        if seen:
            await w.poll()
            assert w.live().trade.state == WAITING
            w.settings = replace(w.settings, delete_cancels=True)
        restart(w)
        assert w.live().withdrawn
        await w.tick(97, bid=96.5, ask=97)                     # a buyable price first
        assert w.live().bought_qty == 0
        await w.clock(1)
        await w.poll()
        assert w.live().trade.end_reason == "teacher_deleted"
        assert sum("the teacher deleted this call" in t for t in w.texts()) == 1
    run(go())


def test_after_a_restart_a_price_does_not_even_start_a_real_buy(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake)

    async def go():
        w.post(1, CALL)
        await w.poll()
        delete(w, 1)
        restart(w, fake)
        await price(w, 97, 96.5, 97)
        await asyncio.sleep(.02)
        assert w.live().trade.state == WAITING and w.trader.buying is None
        await w.clock(1)
        assert w.live().trade.end_reason == "teacher_deleted" and not fake.placed
    run(go())


def test_restart_leaves_an_open_trade_of_a_deleted_post_alone(tmp_path):
    w = world(tmp_path)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await w.tick(97, bid=96.5, ask=97)
        delete(w, 1)
        restart(w)
        await w.poll()
        await w.clock(1)
        assert w.live().trade.state == OPEN and not w.live().deleted
    run(go())


def test_deleted_before_the_trader_read_it(tmp_path):
    w = world(tmp_path)

    async def go():
        w.post(1, CALL)
        delete(w, 1)
        await w.poll()
        assert w.trader.live == {} and "deleted it before we could buy" in w.texts()[-1]
        assert "deleted before we could buy" in w.trader.report_text(w.now.date())
    run(go())


@pytest.mark.parametrize("answer", [None, "Use 26100 CE"])
def test_deleting_a_corrected_post_ends_whatever_is_not_bought(tmp_path, answer):
    w = world(tmp_path)

    async def go():
        w.post(1, CALL)
        await w.poll()
        w.post(2, "This trade is 26100 CE", reply_to=1)
        await w.poll()
        if answer:
            await w.trader.on_press(w.button(answer), "Owner", OWNER_ID)
        delete(w, 1)
        await w.poll()
        assert all(lv.trade.state == CANCELLED for lv in w.trader.live.values())
        if not answer:
            assert "closed" in await w.trader.on_press(w.button("Use 26100 CE"), "Owner", OWNER_ID)
        await w.tick(97, bid=96.5, ask=97, token=TOKEN2)
        assert not any(lv.bought_qty for lv in w.trader.live.values())
    run(go())


def test_the_same_option_can_be_called_again_after_a_deletion(tmp_path):
    w = world(tmp_path)

    async def go():
        w.post(1, CALL)
        await w.poll()
        delete(w, 1)
        w.post(2, CALL.replace("@95", "@96"))
        await w.poll()
        await w.tick(97, bid=96.5, ask=97)
        assert w.live(1).bought_qty == 0 and w.live(2).bought_qty == LOT
    run(go())


def test_deleting_any_other_message_changes_nothing(tmp_path):
    w = world(tmp_path)

    async def go():
        w.post(1, CALL)
        w.post(2, "95😞")
        await w.poll()
        delete(w, 2)
        await w.poll()
        assert w.live().trade.state == WAITING
    run(go())


def test_the_switch_is_on_unless_turned_off():
    assert tr.TraderSettings.from_env(lambda k: None).delete_cancels
    assert not tr.TraderSettings.from_env(lambda k: "off" if k == "TE_DELETE_CANCELS" else None).delete_cancels


@pytest.mark.parametrize("seed", range(25))
def test_random_days_with_slow_orders(tmp_path, seed):
    """Calls, deletions, prices and restarts at any moment of a slow buy: an order is never sent for a call whose
    deletion the trader has read, an unbought deleted call never keeps its slot, a bought one keeps running."""
    rng = random.Random(seed)
    fake = SlowKite()
    w = world(tmp_path, fake)
    read, late, n = set(), [], 0

    def guard():
        real = w.trader.broker.buy

        async def buy(c, qty, limit, q, call_id, attempt):
            if call_id in read:
                late.append(call_id)
            return await real(c, qty, limit, q, call_id, attempt)
        w.trader.broker.buy = buy

    async def go():
        nonlocal n
        guard()
        for _ in range(45):
            act = rng.random()
            if act < .25:
                n += 1
                strike = rng.choice([26000, 26100, 26200, 26300])
                w.post(n, CALL.replace("26000", str(strike)))
                await w.poll()
            elif act < .45 and n:
                m = rng.randint(max(1, n - 2), n)
                delete(w, m)
                read.add(f"{CH}:{m}")
                held = {k: lv.held for k, lv in w.trader.live.items() if lv.trade.state == OPEN}
                await w.poll()
                lv = w.trader.live.get(f"{CH}:{m}")
                assert lv is None or lv.trade.state != WAITING
                assert all(w.trader.live[k].held == h for k, h in held.items())
            elif act < .52:
                await quiet(w)
                restart(w, fake)
                guard()
            elif act < .62:
                await w.clock(rng.choice([1, 5]))
            else:
                fake.buy_fill = rng.choice(["complete", "complete", "partial", "none"])
                px = rng.choice([88, 96, 97, 99, 103])
                await price(w, px, px - .5, px, token=TOKEN + rng.choice([0, 100, 200, 300]), secs=rng.choice([1, 4]))
                await asyncio.sleep(rng.choice([0, .002, .15, .17]))
            active = [lv for lv in w.trader.live.values() if lv.trade.state in tr.ACTIVE]
            assert len(active) <= 2
        await quiet(w)
        await w.clock(5)
        assert not any(lv.trade.state == WAITING and k in read for k, lv in w.trader.live.items())
    run(go())
    assert not late
