"""SENSEX on its option's expiry day with four or five lots (TE_SENSEX_FIVE, 30 December 2026): when the day pays for them, the
own stop of the lots above three, and their sale while the other three go on. Paper, and real with a Zerodha that misbehaves."""
import dataclasses
import json
import random
from datetime import timedelta
from decimal import Decimal as D

import httpx
import pytest

import teacher_daycheck as dc
import teacher_kite as tk
import teacher_sensex_rules as sx
import teacher_trade
import teacher_trader as tr
from teacher_broker import side_charges, tag_prefix
from teacher_trade import (CLOSED, EXPIRY_STEPS, MORE_LOTS, MOVE_STOP, OPEN, SELL, SELL_PART, SENSEX_REAL_FROM, START_II, START_III,
                           STRATEGIES, MoreLots, Quote)
from tests.test_teacher_day_terms import MODES
from tests.test_teacher_daycheck import at, ledgers, packet, quiet  # noqa: F401 (quiet: a fixture)
from tests.test_teacher_deleted_call import delete
from tests.test_teacher_sensex_live import (SENSEX, STOKEN, THURSDAY, TODAY, again, at_zerodha, bought, env, held, path, price,
                                            see, world)
from tests.test_teacher_sensex_paper import POSTS, archive
from tests.test_teacher_sensex_steps import FAR, WIDE, twin
from tests.test_teacher_trader import (CALL, CH, T0, TOKEN, _never_more_sell_orders_than_held,  # noqa: F401 (a fixture)
                                       _reset_timers, run)

LIVE, THREE = env(), env(TE_SENSEX_FIVE="off")
LOT = 24 * 20 + 15                            # what a lot of SENSEX (stop 226) may lose, as the rule counts it: 495
MADE = 2 * LOT                                # so much must be earned for five lots of it


def trade(part=True, **kw):
    t = held(TODAY, **{"rules": LIVE, "entry": 250, "sl": 216, "t1": 300, **kw})
    t.part = part
    return t


def day(tmp_path, mode, made=MADE, **kw):
    w = world(tmp_path, mode, TODAY, **{"rules": LIVE, **kw})
    earned(w, made)
    return w


def earned(w, rupees):
    w.trader.book.steps_nets["before"] = D(str(rupees))


def stops(w):
    return [(o["quantity"], o["trigger_price"]) for o in w.fake.working()]


async def settled(w):
    """The 5 s check of Zerodha's orders, twice."""
    for _ in range(2):
        _reset_timers(w)
        for lv in w.trader.live.values():
            lv.next_part = 0.0
        await w.clock(1)


# ============================================================================= the setting
def test_who_has_it_and_its_numbers():
    assert dataclasses.astuple(MORE_LOTS) == (5, 2700, 15, 25, 8) and EXPIRY_STEPS.near_lots == 3
    for name in (START_II, START_III):
        assert env(name).sensex_five and not env(name, TE_SENSEX_FIVE="off").sensex_five
        assert not env(name, TE_SENSEX_STEPS="off").sensex_five and not env(name, TE_SENSEX_SECOND="off").sensex_five
        assert dataclasses.replace(env(name), sensex_five=False) == env(name, TE_SENSEX_FIVE="off")        # nothing else changes
        assert not sx.rules_for(env(name)).sensex_five                                                     # the paper runs
        with pytest.raises(ValueError, match="TE_SENSEX_FIVE needs"):
            env(name, TE_SENSEX_STEPS="off", TE_SENSEX_FIVE="on")
    for name in set(STRATEGIES) - {START_II, START_III}:
        assert not env(name).sensex_five
    for bad in (dict(most=0), dict(risk=D(0)), dict(fees=D(-1)), dict(arm=D(0)), dict(behind=D(0)), dict(behind=D(25))):
        with pytest.raises(ValueError):
            dataclasses.replace(MORE_LOTS, **bad)


@pytest.mark.parametrize("fall,made,lots", [
    (24, 990, 5), (24, "989.99", 4), (24, 495, 4), (24, "494.99", 3), (24, 0, 3), (24, -2000, 3), (24, 9999, 5),
    (26, 9999, 5), ("26.25", 9999, 5), ("26.3", 9999, 4), (33, 675, 4), (33, "674.99", 3), ("33.05", 9999, 3), (50, 9999, 3), (0, 30, 5)])
def test_how_many_lots(fall, made, lots):
    assert MORE_LOTS.lots(D(str(fall)), 20, 3, D(str(made))) == lots


def test_what_it_says_about_itself():
    say = tr.sensex_terms(LIVE, SENSEX_REAL_FROM, "SENSEX at most {}")
    assert ("own loss limit ₹3,500.00 a day; 4 or 5 lots when today's SENSEX profit covers what they can lose more and the trade loses at "
            "most ₹2,700.00 at its first stop, those above 3 sold 8 points behind the best price from +25)") in say
    assert "4 or 5 lots" not in tr.sensex_terms(THREE, SENSEX_REAL_FROM, "SENSEX at most {}")


# ============================================================================= the trade by itself
def test_their_own_stop_follows_from_25_points():
    t = trade()
    assert t.part_stop is None and see(t, "274.95") == [] and t.part_stop is None
    act, = see(t, 275, minutes=2)
    assert (act.kind, act.price) == (MOVE_STOP, 255) and t.part_stop == 267
    assert see(t, "267.05", minutes=3) == [] and t.part_stop == 267                # it never falls
    act, = see(t, "285.05", minutes=4)
    assert act.kind == MOVE_STOP and t.part_stop == D("277.05")
    act, = see(t, "277.05", minutes=5)
    assert (act.kind, act.price, act.reason) == (SELL_PART, D("277.05"), "own_stop") and t.state == OPEN and t.part_due
    assert see(t, 270, minutes=6) == [] and t.part_due                             # told once; the trader sells until it is done


def test_the_last_price_sells_and_a_new_stop_must_be_below_the_bid():
    t = trade()
    see(t, 280)
    assert t.part_stop == 272 and see(t, 273, bid=268, minutes=2) == []            # as with the other lots: the last price counts
    assert see(t, 271, bid=273, minutes=3)[0].kind == SELL_PART
    t = trade()
    part, move = see(t, 266, bid=275)                                              # raised above the last price at once
    assert (part.kind, move.kind, move.price) == (SELL_PART, MOVE_STOP, 255)
    t = trade()
    see(t, 275)
    part, move = see(t, 280, bid=290, minutes=2)                                   # above the old stop, below the new one
    assert (part.kind, move.price) == (SELL_PART, 258) and t.part_stop == 282


def test_a_price_that_jumps_below_it():
    t = trade()
    see(t, 300)
    act, = see(t, 276, minutes=2)
    assert act.kind == SELL_PART and t.state == OPEN and t.stop == 275
    t = trade()
    see(t, 300)
    act, = see(t, 275, minutes=2)                                                  # below the common stop too: all of it is sold
    assert (act.kind, act.reason) == (SELL, "profit_step") and not t.part_due


def test_not_below_the_costs():
    t = trade(cost=20)
    see(t, 275)
    assert t.floor == D("270.05") and t.part_stop == D("270.05") == t.stop


def test_only_with_more_than_three_lots_of_a_near_call():
    for t in (trade(part=False), trade(entry=100, sl=85, t1=140), held(THURSDAY, rules=LIVE, entry=250, sl=216, t1=300)):
        see(t, 1.3 * float(t.entry))
        assert t.part_stop is None and all(a.kind != SELL_PART for a in see(t, 1.2 * float(t.entry), minutes=2)) and not t.part_due


def test_the_whole_trade_sells_before_they_do():
    t = trade(sl=200)                                                              # 30 down once, then back at the buy
    see(t, 218)
    assert see(t, 280, minutes=2)[0].reason == "back_from_fall" and not t.part_due
    t = trade()
    see(t, 275)
    late = t.on_quote(Quote(T0.replace(hour=15, minute=15), D(260), D(259), D(260)))
    assert [a.reason for a in late] == ["square_off"] and not t.part_due
    t = trade()
    see(t, 275)
    t.part_due = True
    assert see(t, 255, minutes=2)[0].kind == SELL                                  # due but not sold yet: they go with the rest


def by_hand(entry, cost, prices, alive):
    """Their own stop again in plain floats: the minute they are sold (alive(minute): is the trade still open then?)."""
    peak, stop = entry, None
    for minute, ltp, bid, _ in prices:
        if not alive(minute):
            return None
        if stop is not None and ltp <= stop + 1e-9:
            return minute
        peak = max(peak, bid)
        if peak - entry >= 25 - 1e-9:
            stop = max(stop or 0, int(max(entry + max(2, cost + .05), peak - 8) * 20 + 1e-6) / 20)
            if ltp <= stop + 1e-9:
                return minute
    return None


def test_it_is_the_rule_written_a_second_time_and_the_other_lots_do_not_notice():
    rng, sold, ends, cuts = random.Random(21), 0, 0, 0
    for _ in range(4000):
        entry = rng.choice([100, 250, 400])
        sl, t1, cost = entry - rng.choice([8, 15, 25, 35, 50]), entry + entry * rng.choice([4, 10, 20]) // 100, rng.choice([1, 2, 4, 21])
        kw, prices = dict(entry=entry, sl=sl, t1=t1, cost=cost), path(rng, entry)
        t, alone, when, end = trade(**kw), trade(part=False, **kw), None, None
        cut = rng.randint(1, 80)
        for n, (minute, ltp, bid, oi) in enumerate(prices):
            if n == cut:                                                           # a restart: only what was saved is left
                t, cuts = twin(t), cuts + 1
                t.part = True
            acts, other = see(t, ltp, bid=bid, minutes=minute, oi=oi), see(alone, ltp, bid=bid, minutes=minute, oi=oi)
            assert [a for a in acts if a.kind != SELL_PART] == other and t.stop == alone.stop and t.state == alone.state
            if any(a.kind == SELL_PART for a in acts):
                assert when is None and acts[0].kind == SELL_PART
                when = minute
            if t.state != OPEN:
                end = minute
                break
        assert when == by_hand(entry, cost, prices, lambda m: end is None or m < end or m == end and when == end), kw
        sold, ends = sold + (when is not None), ends + (end is not None and when is None)
    assert sold > 300 and ends > 300 and cuts > 300


def test_a_restart_keeps_what_was_sold():
    t = trade()
    assert not {"part_due", "part_qty", "part_exit", "part_at"} & set(t.snapshot())        # nothing new is saved for the others
    see(t, 280)
    see(t, 272, minutes=2)
    new = twin(t)
    assert new.part_due and new.part_qty == 0 and new.snapshot() == t.snapshot()
    t.part_sold(20, D("271.5"), T0)
    t.part_sold(20, D("270.5"), T0 + timedelta(seconds=5))
    new = twin(t)
    assert (new.part_qty, new.part_exit, new.part_at) == (40, 271, T0 + timedelta(seconds=5)) and new.snapshot() == t.snapshot()
    new.state = CLOSED
    new.late_fill(D(250), T0, cost=D(1))                                           # a new holding starts without it
    assert (new.part_qty, new.part_exit, new.part_at, new.part_due) == (0, None, None, False)


# ============================================================================= how many the trader buys
@MODES
@pytest.mark.parametrize("made,lots", [(MADE, 5), (MADE - .01, 4), (LOT, 4), (LOT - .01, 3), (0, 3), (-1000, 3)])
def test_the_days_profit_pays(tmp_path, mode, made, lots):
    w = day(tmp_path, mode, made)

    async def go():
        live = await bought(w)
        assert live.held == 20 * lots and live.part == 20 * (lots - 3) and live.trade.stop == 226 and live.trade.part == (lots > 3)
        at_zerodha(w, live)
        said = w.texts()
        assert any(f"({lots} lots{': today' if lots > 3 else ')'}" in x for x in said)
        assert any("above 60: from +25 their own stop 8 points behind the best price" in x for x in said) == (lots > 3)
        assert any("else 1; up to 5 if today's SENSEX profit pays for them; fewer if" in x for x in said)
    run(go())


@MODES
@pytest.mark.parametrize("text,lots", [(SENSEX.replace("SL 216", "SL 214"), 5), (SENSEX.replace("SL 216", "SL 213"), 4),
                                       (WIDE, 3), (FAR, 1)])
def test_not_when_the_trade_could_lose_too_much(tmp_path, mode, text, lots):
    w = day(tmp_path, mode, 9000)

    async def go():
        live = await bought(w, text, 1, 100 if text == FAR else 250)
        assert live.held == 20 * lots and live.trade.near == (text != FAR)
        at_zerodha(w, live)
    run(go())


@pytest.mark.parametrize("env_,lots", [({"TE_SENSEX_FIVE": "off"}, 3), ({"TE_SENSEX_LOTS": "2"}, 2), ({"TE_SENSEX_LOTS": "1"}, 1),
                                       ({"TE_SECOND_LOT": "off"}, 1), ({}, 5)])
def test_the_other_settings_still_hold(tmp_path, env_, lots):
    w = day(tmp_path, "paper", rules=env(**env_))

    async def go():
        live = await bought(w)
        assert live.held == 20 * lots
        assert any("up to 5 if" in x for x in w.texts()) == (lots == 5)
    run(go())


@MODES
@pytest.mark.parametrize("cash,offered_,lots", [(25700, 500, 5), (25200, 500, 4), (20000, 500, 3), (15000, 500, 2), (99999, 99, 4), (99999, 79, 3)])
def test_money_and_offers_still_cut_them(tmp_path, mode, cash, offered_, lots):
    w = day(tmp_path, mode, cash=cash, rules=env(TE_WALLET_PART="off"))
    if w.fake:
        w.fake.cash = float(cash)

    async def go():
        w.post(1, SENSEX)
        await w.poll()
        await price(w, 250, n=offered_)
        assert w.live().held == 20 * lots
    run(go())


@MODES
def test_the_days_limit_still_cuts_them(tmp_path, mode):
    w = day(tmp_path, mode)
    w.trader.book.day_net = D(-2700)                                               # NIFTY lost: 2,300 left of the whole day's 5,000

    async def go():
        live = await bought(w)
        assert live.held == 80 and 226 <= live.trade.stop < 227                    # five would lose about 2,475
    run(go())


def test_nifty_and_the_other_days_are_left_alone(tmp_path):
    w = day(tmp_path, "paper", 9000)

    async def go():
        live = await bought(w, CALL, 1, 96, TOKEN)
        assert live.held == 65 * 2 and live.part == 0 and not live.trade.part
    run(go())
    (tmp_path / "b").mkdir()
    w = world(tmp_path / "b", "paper", THURSDAY, rules=env(TE_SENSEX_PAPER="off"))
    earned(w, 9000)

    async def other():
        live = await bought(w)
        assert live.held == 60 and live.part == 0
    run(other())
    live = w.live()
    live.trade.expiry_steps, live.bought_qty = None, 500                           # a trade without these rules, however large
    assert live.part == 0


def test_the_price_of_the_order_decides(tmp_path):
    """Real: the checks take time. At the first price five lots fit, at the one before the order only four, or the other way round."""
    for n, (first, last, lots) in enumerate(((250, 254, 4), (254, 250, 5))):
        (tmp_path / str(n)).mkdir()
        w = day(tmp_path / str(n), "real", 9000, rules=env(TE_ENTRY_ABOVE="5"))
        real = w.trader.broker.funds

        async def funds(c):
            w.feed.latest[STOKEN] = Quote(w.now, D(last), D(last) - 1, D(last), 1000, ((500, D(last) - 1),), ((500, D(last)),))
            return await real(c)
        w.trader.broker.funds = funds

        async def go():
            live = await bought(w, SENSEX, 1, first)
            assert live.held == 20 * lots
        run(go())


# ============================================================================= their sale
@MODES
def test_from_the_buy_to_both_sales(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        live = await bought(w)
        t, e = live.trade, float(live.trade.entry)
        await price(w, e + 31)                                                     # (the bid is 1 lower)
        assert t.part_stop == tr.to_tick(t.entry + 22, D("0.05")) and live.held == 100
        at_zerodha(w, live)
        before = len(w.texts())
        await price(w, float(t.part_stop) + .05)
        assert live.held == 100
        await price(w, float(t.part_stop))
        assert live.held == 60 and t.state == OPEN and live.part == 0 and not t.part_due and not t.part and t.part_stop is None
        assert t.part_qty == 40 and e + 14 < float(t.part_exit) < e + 22 and t.part_at == w.now
        at_zerodha(w, live)                                                        # one stop order, now for 60
        text = w.texts()[before]
        assert "Partial sale" in text and "· 40 at" in text and "These were the lots above 3, at their own stop" in text
        assert "60 still held" in text and "The others go on, stop" in text
        n = len(w.fake.placed) if w.fake else 0
        await settled(w)
        assert not w.fake or len(w.fake.placed) == n                               # nothing left to repair
        again(w)                                                                   # a restart: the others go on
        live = w.live()
        t = live.trade
        assert (live.held, live.part, t.part_qty, t.part) == (60, 0, 40, False)
        await settled(w)
        await price(w, e + 53)
        assert t.stop == tr.to_tick(t.entry + 26, D("0.05"))
        at_zerodha(w, live)
        await price(w, float(t.stop))
        assert (t.state, t.end_reason, live.held, live.sold_qty) == (CLOSED, "profit_step", 0, 100)
        assert (live.buy_orders, live.sell_orders) == (1, 2)
        gross = live.sell_value - live.buy_value
        assert live.net == (gross - side_charges("BFO", "BUY", live.buy_value) - side_charges("BFO", "SELL", live.sell_value, 2)).quantize(D("0.01"))
        rest = (live.sell_value - t.part_exit * 40) / 60
        assert abs(rest - t.stop) < 8
        assert any(f"on average: 40 earlier at {t.part_exit:.2f}, 60 now at {rest:.2f}\n" in x for x in w.texts())
        assert "40 of them were the lots above 3, sold earlier at" in w.trader.report_text(TODAY)
        if w.fake:
            assert not w.fake.working() and w.fake.pos[live.contract.tradingsymbol] == 0 and w.fake.low >= 0
            sale = json.loads(w.trader.store.db.execute("SELECT data FROM tt_sales").fetchone()[0])
            assert sale["part"]["qty"] == 40 and sale["qty"] == 100
    run(go())


@MODES
def test_what_they_made_pays_for_the_next_call(tmp_path, mode):
    w = day(tmp_path, mode, 0)

    async def go():
        w.trader.book.steps_nets["before"] = D(LOT)
        live = await bought(w)
        assert live.held == 80
        e = float(live.trade.entry)
        assert w.trader._steps_earned() == LOT
        await price(w, e + 41)
        await price(w, e + 30)
        assert live.held == 60 and live.trade.state == OPEN
        want = (live.sell_value - live.buy_value / 80 * 20 - side_charges("BFO", "BUY", live.buy_value) - side_charges("BFO", "SELL", live.sell_value))
        assert w.trader._steps_earned() == LOT + want and want > 300
        w.trader.book.steps_nets["before"] = D(MADE) - want                        # just enough together with it
        other = await bought(w, SENSEX.replace("79000", "79100"), 2, 250, STOKEN + 1)
        assert other.held == 100
    run(go())


@MODES
@pytest.mark.parametrize("sold", [False, True])
def test_the_ends_of_the_whole_trade(tmp_path, mode, sold):
    async def out(w, live, how):
        if how == "deleted":
            delete(w, 1)
            await w.poll()
            await price(w, float(live.trade.entry) + 27)                           # it earns: the stop is at the buy plus costs at least
            assert live.trade.state == OPEN and live.trade.stop >= live.trade.floor - D("0.05")
            await price(w, float(live.trade.stop))
        elif how == "teacher":
            await w.trader.exit_trade(live.call_id, "teacher_exit")
        elif how == "late":
            w.now = w.now.replace(hour=15, minute=15)
            await price(w, float(live.trade.entry) + 21)
        else:
            w.trader.book.day_net = D(-9000)
            await w.trader._hard_day_stop()
    for n, how in enumerate(("deleted", "teacher", "late", "limit")):
        (tmp_path / how).mkdir()
        w = day(tmp_path / how, mode)

        async def go():
            live = await bought(w)
            e = float(live.trade.entry)
            await price(w, e + 31)
            if sold:
                await price(w, e + 21)
            assert live.held == (60 if sold else 100)
            await out(w, live, how)
            await settled(w)
            assert live.trade.state == CLOSED and live.held == 0 and live.sell_orders == 1 + sold, how
            assert live.trade.part_qty == (40 if sold else 0)
            assert not w.fake or (not w.fake.working() and w.fake.position == 0 and w.fake.low == 0)
        run(go())


def test_paper_without_a_price_tries_again(tmp_path):
    w = day(tmp_path, "paper")

    async def go():
        live = await bought(w)
        e = float(live.trade.entry)
        await price(w, e + 31)
        real, w.trader._sell_quote = w.trader._sell_quote, lambda *a: None
        await price(w, e + 20)
        assert live.held == 100 and live.trade.part_due
        again(w)                                                                   # that they are due is saved
        live = w.live()
        assert live.trade.part_due and live.held == 100
        w.feed.latest[STOKEN] = Quote(w.now, D(268), D(268), D(269), 1000, ((500, D(268)),), ((500, D(269)),))
        await w.clock(1)
        assert live.held == 60 and live.trade.part_exit == 268
    run(go())


def test_only_the_offers_they_need_price_them_on_paper(tmp_path):
    w = day(tmp_path, "paper")

    async def go():
        live = await bought(w)
        e = float(live.trade.entry)
        await price(w, e + 31)
        w.now += timedelta(seconds=1)
        px = D(str(e + 20))
        q = Quote(w.now, px, px, px + 1, 1000, ((40, px), (500, px - 10)), ((500, px + 1),))
        w.feed.latest[STOKEN] = q
        await w.trader.on_quote(STOKEN, q)
        assert live.held == 60 and live.trade.part_exit == px
    run(go())


# ============================================================================= Zerodha misbehaves
async def up(w):
    """Bought five, 30 up: (the trade, the price that hits their own stop)."""
    live = await bought(w)
    e = float(live.trade.entry)
    await price(w, e + 31)
    assert live.held == 100 and stops(w) == [(100, live.trade.stop)]
    return live, e + 20


def all_right(w, live, held_=60):
    assert (live.held, live.trade.state, live.part) == (held_, OPEN, max(0, held_ - 60)) and w.fake.position == held_
    assert stops(w) == [(held_, live.trade.stop)] and w.fake.working()[0]["order_id"] == live.stop_order


@pytest.mark.parametrize("fault", ["refused", "ignored", "late", "very late", "lost reply", "no price change"])
def test_the_stop_order_is_not_made_smaller_at_once(tmp_path, fault):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        f, first = w.fake, live.stop_order
        real = f.modify
        if fault == "refused":
            f.reject_modify = True
        elif fault == "ignored":
            f.keeps_size = 99
        elif fault in ("late", "very late"):
            f.size_lag = 3 if fault == "late" else 30
        elif fault == "lost reply":
            async def lost(*a, **kw):
                await real(*a, **kw)
                raise tk.KiteError("no answer from Kite", certainty="AMBIGUOUS")
            f.modify = lost
        await price(w, hit)
        f.reject_modify, f.keeps_size, f.size_lag, f.modify = False, 0, 0, real
        same = fault in ("late", "lost reply", "no price change")
        assert (live.stop_order == first) == same
        all_right(w, live)
        await settled(w)
        all_right(w, live)
        assert f.low == 0 and live.trade.part_qty == 40
    run(go())


@pytest.mark.parametrize("sold", [100, 40, 20])
def test_the_stop_order_sells_at_the_same_moment(tmp_path, sold):
    """It triggers between the decision and the change of its size: whole, or only in part."""
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        f, real = w.fake, w.fake.modify

        async def triggered(oid, *a, **kw):
            o = f.orders_[oid]
            if o["status"] == "TRIGGER PENDING":
                o["status"] = "OPEN"
                f._fill(o, sold, 255.0, done=sold == 100)
            raise tk.KiteError("Order cannot be modified as it is being processed", certainty="REJECTED")
        f.modify = triggered
        await price(w, hit)
        f.modify = real
        await settled(w)
        assert f.low == 0 and f.position == live.held
        if sold == 100:
            assert live.trade.state == CLOSED and live.trade.end_reason == "profit_step" and live.sold_qty == 100 and live.net is not None
            assert live.trade.part_qty == 0
        else:
            all_right(w, live)
    run(go())


def test_the_stop_order_is_waiting_for_a_buyer(tmp_path):
    """It triggered and nobody has bought yet: it is selling everything, so it is left alone."""
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        o, placed = w.fake.orders_[live.stop_order], len(w.fake.placed)
        o["status"] = "OPEN"
        await price(w, hit)
        assert (o["quantity"], o["status"], live.held, len(w.fake.placed)) == (100, "OPEN", 100, placed) and live.trade.part_due
        w.fake._fill(o, 100, 254.0)
        await settled(w)
        assert live.trade.state == CLOSED and live.sold_qty == 100 and w.fake.position == 0
    run(go())


def test_the_position_lags_when_the_stop_order_is_placed_again(tmp_path):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        f, place = w.fake, w.fake.place

        async def then_blind(**kw):
            oid = await place(**kw)
            if kw["order_type"] == "LIMIT":
                f.empty_positions = 1
            return oid
        f.place, f.reject_modify = then_blind, True
        await price(w, hit)
        all_right(w, live)                                                         # at once, not only at the 5 s check
    run(go())


def test_a_stop_order_the_list_leaves_out_still_counts(tmp_path):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        w.fake.hide_ids.add(live.stop_order)
        w.trader.broker.pending.forget_working(live.stop_order)                    # (its confirmation came as a message: never read)
        f, place, seen = w.fake, w.fake.place, []

        async def looked(**kw):
            seen.append((kw["quantity"], f.orders_[live.stop_order]["quantity"]))
            return await place(**kw)
        f.place = looked
        await price(w, hit)
        assert seen == [(40, 60)]                                                  # made smaller before anything was sold
        w.fake.hide_ids.clear()
        await settled(w)
        all_right(w, live)
    run(go())


def test_an_earlier_try_is_still_working(tmp_path):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        f = w.fake
        f.orders_[live.stop_order].update(quantity=60, pending_quantity=60)
        f.sell_fill = False
        oid = await f.place(exchange="BFO", tradingsymbol=live.contract.tradingsymbol, side="SELL", quantity=40, order_type="LIMIT",
                            price=D(300), product="MIS", tag=tag_prefix(live.call_id) + "X77")
        f.sell_fill = True
        await price(w, hit)
        assert f.orders_[oid]["status"] == "CANCELLED" and live.trade.part_due
        await settled(w)
        all_right(w, live)
    run(go())


def test_some_were_sold_by_hand_a_moment_before(tmp_path):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        f = w.fake
        f.orders_[live.stop_order].update(quantity=80, pending_quantity=80)
        await f.place(exchange="BFO", tradingsymbol=live.contract.tradingsymbol, side="SELL", quantity=20, order_type="LIMIT", price=D(270),
                      product="MIS", tag="")
        placed = len(f.placed)
        await price(w, hit)
        assert stops(w)[0][0] == 80 and len(f.placed) == placed                    # not what it expected: nothing touched
        await settled(w)
        await settled(w)
        all_right(w, live)
        assert live.sold_qty == 40
    run(go())


def test_their_sale_does_not_lose_a_stop_move(tmp_path):
    w = day(tmp_path, "real")

    async def go():
        live = await bought(w)
        e = float(live.trade.entry)
        w.fake.empty_positions = 1                                                 # so the sale touches nothing at first
        await price(w, e + 16, spread=-14)                                         # the bid 30 up, the last price behind
        assert live.trade.part_due and live.held == 100 and stops(w) == [(100, live.trade.stop)] and live.trade.stop == live.trade.entry + 6
        await settled(w)
        all_right(w, live)
    run(go())


def test_the_stop_order_sold_before_the_price_was_looked_at(tmp_path):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        w.fake.trigger_stop(255.0)
        placed = len(w.fake.placed)
        await price(w, hit)
        await settled(w)
        assert live.trade.state == CLOSED and live.sold_qty == 100 and len(w.fake.placed) == placed and w.fake.position == 0
    run(go())


def test_nobody_buys_them_for_a_while(tmp_path):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        w.fake.sell_fill = False
        await price(w, hit)
        assert live.held == 100 and live.trade.part_due and live.trade.state == OPEN and w.fake.position == 100
        assert any("40 to sell at their own stop, not sold yet" in x for x in w.texts())
        _reset_timers(w)
        await w.clock(1)
        assert sum(n for n, _ in stops(w)) == 100                                  # until then all of it is protected
        w.fake.sell_fill = True
        await settled(w)
        all_right(w, live)
        assert live.trade.part_qty == 40
    run(go())


def test_only_some_of_them_are_bought(tmp_path):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        f, place = w.fake, w.fake.place
        f.sell_fill, n = False, []

        async def some(**kw):
            oid = await place(**kw)
            if kw["side"] == "SELL" and kw["order_type"] == "LIMIT" and not n:
                n.append(oid)
                f._fill(f.orders_[oid], 20, 268.0, done=False)
            return oid
        f.place = some
        await price(w, hit)
        assert live.held == 80 and live.part == 20 and live.trade.part_due and live.trade.part_qty == 20
        assert any("20 more to sell at their own stop: again in 5 s" in x for x in w.texts())
        f.sell_fill = True
        await settled(w)
        all_right(w, live)
        assert live.trade.part_qty == 40 and D(260) < live.trade.part_exit < D(272)
    run(go())


def test_the_common_stop_comes_while_they_are_still_unsold(tmp_path):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        w.fake.sell_fill = False
        await price(w, hit)
        w.fake.sell_fill = True
        await price(w, float(live.trade.stop))
        assert live.trade.state == CLOSED and live.trade.end_reason == "profit_step" and live.sold_qty == 100
        assert w.fake.position == 0 and w.fake.low == 0 and not w.fake.working()
    run(go())


@pytest.mark.parametrize("fault", ["lost and there", "lost and never there", "hidden list", "hidden position", "no reading of sells",
                                   "stale row"])
def test_an_unclear_answer_never_sells_twice(tmp_path, fault):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        f, place = w.fake, w.fake.place
        if fault == "lost and there":
            f.ambiguous_next_place = True
        elif fault == "lost and never there":
            async def lost(**kw):
                oid = await place(**kw)
                f.hide_ids.add(oid)
                raise tk.KiteError("no answer", certainty="AMBIGUOUS")
            f.place = lost
        elif fault == "hidden list":
            f.hide_orders = 1
        elif fault == "hidden position":
            f.empty_positions = 1
        elif fault == "no reading of sells":
            f.unreadable_sells = True
        elif fault == "stale row":
            f.stale_rows[live.stop_order] = dict(f.orders_[live.stop_order])       # the list goes on showing 100
        await price(w, hit)
        assert f.low == 0 and f.position >= 60
        f.place, f.unreadable_sells = place, False
        f.hide_ids.clear()
        f.stale_rows.clear()
        await settled(w)
        await settled(w)
        all_right(w, live)
        assert live.sold_qty == 40 and live.trade.part_qty == 40
    run(go())


def test_the_program_stops_right_after_the_order(tmp_path):
    """Zerodha has sold them, and the trader stops before it can note it. The next start finds and books it, once."""
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        save, broker = w.trader.store.save, w.trader.broker
        real = broker.sell_part

        async def gone(*a, **kw):
            await real(*a, **kw)
            w.trader.store.save = lambda *a, **kw: None                            # nothing after this moment is kept
            raise RuntimeError("stopped")
        broker.sell_part = gone
        await price(w, hit)
        w.trader.store.save = save
        assert w.fake.position == 60 and live.held == 100
        again(w)
        live = w.live()
        assert live.held == 100 and live.trade.part_due and live.part == 40
        placed = len(w.fake.placed)
        fill = await w.trader.broker.sell_part(live.contract, 40, 60, lambda: None, live.call_id, live.counted, live.stop_order, live.trade.stop)
        assert (fill.qty, fill.left, len(w.fake.placed)) == (40, 0, placed)        # already sold: counted at once
        live.next_part = float("inf")                                              # the 5 s check alone finds it
        _reset_timers(w)
        await w.clock(1)
        assert live.trade.part_qty == 40 and not live.trade.part_due
        await settled(w)
        all_right(w, live)
        assert live.trade.part_qty == 40 and live.sell_orders == 1 and not live.trade.part_due
        assert sum(o["side"] == "SELL" and o["order_type"] == "LIMIT" for o in w.fake.placed) == 1
    run(go())


def test_the_owner_sells_them_by_hand(tmp_path):
    """40 sold in Zerodha's app after the stop order was made smaller there: the other 60 go on as three lots."""
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        f = w.fake
        f.orders_[live.stop_order].update(quantity=60, pending_quantity=60)
        await f.place(exchange="BFO", tradingsymbol=live.contract.tradingsymbol, side="SELL", quantity=40, order_type="LIMIT", price=D(270),
                      product="MIS", tag="")
        await settled(w)
        all_right(w, live)
        assert live.trade.part_qty == 0
        await price(w, hit)
        all_right(w, live)
    run(go())


def test_without_a_stop_order_at_zerodha_they_are_sold_all_the_same(tmp_path):
    w = day(tmp_path, "real")

    async def go():
        live, hit = await up(w)
        await w.fake.cancel(live.stop_order)
        live.stop_order = None
        await price(w, hit)
        assert live.held == 60 and w.fake.position == 60
        await settled(w)
        all_right(w, live)
    run(go())


def test_random_days_with_faults_never_sell_too_much(tmp_path):
    """Any mix of the faults above, at any moment, with a restart now and then: in the end everything bought is sold once, no more was
    ever offered than held (the fixture), and the money is that of Zerodha's own executions."""
    rng, parts, closed = random.Random(31), 0, 0
    for n in range(60):
        (tmp_path / str(n)).mkdir()
        w = day(tmp_path / str(n), "real")
        f = w.fake

        async def go():
            nonlocal parts, closed
            live = await bought(w)
            px, e = float(live.trade.entry), float(live.trade.entry)
            for step in range(70):
                f.reject_modify, f.sell_fill = rng.random() < .1, rng.random() > .15
                f.keeps_size, f.size_lag = int(rng.random() < .1), rng.choice([0, 0, 0, 2, 9])
                f.hide_orders, f.empty_positions = int(rng.random() < .05), int(rng.random() < .05)
                f.unreadable_sells, f.ambiguous_next_place = rng.random() < .05, rng.random() < .05
                if rng.random() < .04 and w.live().trade.stop and px <= float(w.live().trade.stop) + 2:
                    f.trigger_stop(px)
                px = max(e - 60, px + rng.gauss(1.2 if step < 25 else -.4, 5))
                await price(w, round(px * 20) / 20)
                if rng.random() < .08:
                    again(w)
                if rng.random() < .5:
                    await settled(w)
                live = w.live()
                assert f.position == live.bought_qty - sum(o["filled_quantity"] for o in f.orders_.values() if o["transaction_type"] == "SELL")
                if live.trade.state == CLOSED:
                    break
            f.reject_modify, f.sell_fill, f.keeps_size, f.size_lag, f.hide_orders, f.empty_positions = False, True, 0, 0, 0, 0
            f.unreadable_sells = f.ambiguous_next_place = False
            for _ in range(3):
                await settled(w)
            live = w.live()
            if live.trade.state != CLOSED:
                assert sum(q for q, _ in stops(w)) == live.held == f.position      # all that is held is protected
                parts += live.trade.part_qty > 0
                await w.trader.exit_trade(live.call_id, "teacher_exit")
                for _ in range(3):
                    await settled(w)
            assert live.trade.state == CLOSED and f.position == 0 and f.low == 0 and not f.working()
            real = sum(t["average_price"] * t["quantity"] * (1 if t["transaction_type"] == "SELL" else -1) for t in f.trades_)
            assert abs(float(live.sell_value - live.buy_value) - real) < .5, n
            closed += 1
        run(go())
    assert closed == 60 and parts > 5


# ============================================================================= Zerodha's own words, and the evening
def test_the_request_that_makes_an_order_smaller():
    sent = []

    def answer(request):
        sent.append((request.method, request.url.path, dict(httpx.QueryParams(request.content.decode()))))
        return httpx.Response(200, json={"data": {"order_id": "7"}})

    async def go():
        http = httpx.AsyncClient(base_url="https://kite.invalid", transport=httpx.MockTransport(answer))
        rest = tk.KiteRest(tk.KiteConfig("k", "t"), read_http=http, order_http=http)
        await rest.modify("7", price=D("250.1"), trigger_price=D("263.3"), quantity=60)
        await rest.modify("7", price=D("250.1"), trigger_price=D("263.3"))
        for bad in (0, -20):
            with pytest.raises(tk.KiteError) as exc:
                await rest.modify("7", price=D(250), trigger_price=D(263), quantity=bad)
            assert exc.value.certainty == "NOT_SENT"
        await rest.close()
    run(go())
    same = {"order_type": "SL", "price": "250.10", "trigger_price": "263.30"}
    assert sent == [("PUT", "/orders/regular/7", {**same, "quantity": "60"}), ("PUT", "/orders/regular/7", same)]


def test_the_evening_replay_sells_them_too(tmp_path, quiet, monkeypatch):  # noqa: F811
    real, start = dc.records, at("10:00:10")
    monkeypatch.setattr(teacher_trade, "SENSEX_PAPER_FROM", TODAY - timedelta(days=5))
    monkeypatch.setattr(teacher_trade, "SENSEX_REAL_FROM", TODAY)
    monkeypatch.setattr(teacher_trade.TeacherBook, "steps_net", lambda self: D(9999))
    ticks = [(int((start + timedelta(seconds=n)).timestamp()) * 10**9, STOKEN, packet(STOKEN, px, px - .1, px))
             for n, px in enumerate((97, 98, 110, 125, 130, 121, 118, 130, 160, 110))]
    monkeypatch.setattr(dc, "records", lambda *a: sorted([*(x for x in real(*a) if x[1] != STOKEN), *ticks]))
    posts = (POSTS[0], (2, "new", POSTS[1][2].replace("24 DEC", "21 DEC"), None))
    folder = archive(tmp_path / "ticks")
    names = folder / "instruments.jsonl"
    names.write_text(names.read_text().replace('"2026-12-24"', '"2026-12-21"'))
    d = dc.load_day(TODAY, *ledgers(tmp_path, posts=posts), CH)
    d.strategy, d.cash = START_II, D(90000)
    res = dc.check_day(d, folder)
    row, = [x["replay"] for x in res["rows"] if x["replay"] and x["replay"]["what"].startswith("SENSEX")]
    assert row["lots"] == 5 and row["part"]["qty"] == 40 and D(row["part"]["price"]) > D(row["buy"]) and res["trouble"] == []
    assert all("part" not in x for x in res["paper"].get("trades", []) + res["shadow"].get("trades", []))
