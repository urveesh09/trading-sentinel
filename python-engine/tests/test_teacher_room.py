"""TE_NIFTY_ROOM (23 Dec 2026): the roomier NIFTY lock, and the recorder that follows it beside real trades."""
import json
import random
from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal as D

import pytest

import teacher_trader as tr
from teacher_room import ROOM, T1, Moves, Twin
from teacher_trade import (BUYING, CLOSED, IST, OPEN, SELL, SENSEX_GUARDIAN, CallLevels, Quote, TeacherTrade,
                           TradeRules, to_tick)
from tests.test_teacher_real_execution import SlowKite, price, quiet, slow
from tests.test_teacher_trader import CALL, CH, TOKEN, World, _never_more_sell_orders_than_held, run  # noqa: F401

T = datetime(2026, 12, 24, 10, 0, tzinfo=IST)
EXPIRY = date(2026, 12, 29)
WATCH = TradeRules(strategy="gsafe_smarter", t1_lock=True, nifty_room="watch")
ON, OFF = replace(WATCH, nifty_room="on"), replace(WATCH, nifty_room="off")
LEVELS = CallLevels(D(50), D(50), (D(60), D(70), D(80)), D(25))


def quote(bid, i=0, ltp=None):
    bid = D(str(bid))
    return Quote(T + timedelta(seconds=i), D(str(ltp)) if ltp is not None else bid, bid, bid + D("0.10"))


def held(rules=ON, underlying="NIFTY", fill="50", levels=LEVELS, cost="0.8", move="0.2"):
    t = TeacherTrade(levels, rules, T, expiry=EXPIRY, underlying=underlying)
    t.state = BUYING
    t.bought(D(fill), T, D(cost))
    t.movement = lambda at: None if move is None else D(move)
    return t


def walk(t, bids):
    for i, b in enumerate(bids, 1):
        if any(a.kind == SELL for a in t.on_quote(quote(b, i))):
            return D(str(b))
    return None


# ------------------------------------------------------------------------------------------------ the rule
def test_the_steps_of_the_rule():
    t = held()                                                       # D = 10: lock from 58, gap 4
    assert walk(t, ["57.95"]) is None and t.stop == 30               # 25 raised by 5
    assert walk(t, ["58.00"]) is None and t.stop == D("54.00")
    assert walk(t, ["59.50"]) is None and t.stop == D("55.50")
    assert walk(t, ["60.00"]) is None and t.stop == D("57.50")       # T1: 75% of D held
    assert walk(t, ["61.00", "59.00"]) is None and t.stop == D("58.20")    # 14 x 0.20 below the best
    assert walk(t, ["70.00"]) is None and t.stop == D("67.20")
    assert walk(t, ["67.20"]) == D("67.20") and t.end_reason == "protected"


def test_after_t2_the_middle_is_held():
    t = held(move="1")
    assert walk(t, ["69.95"]) is None and t.stop == D("57.50")
    assert walk(t, ["70.00"]) is None and t.stop == D("65.00")
    one = held(levels=CallLevels(D(50), D(50), (D(60),), D(25)), move="1")       # no T2: T1 + D stands in
    assert walk(one, ["70.00"]) is None and one.stop == D("65.00")


@pytest.mark.parametrize("d,gap", [("9.95", "2"), ("10", "4"), ("20", "4"), ("20.05", "4"), ("45", "4.50")])
def test_the_gap_before_t1_follows_d(d, gap):
    t = held(levels=CallLevels(D(100), D(100), (100 + D(d), 200, 300), D(60)), fill="100")
    peak = to_tick(100 + D(d) * D("0.9"), D("0.05"))
    assert walk(t, [peak]) is None and t.stop == to_tick(peak - D(gap), D("0.05"))


def test_the_movement_is_measured_once_and_has_a_stand_in():
    t, seen = held(), []
    t.movement = lambda at: seen.append(at) or D("0.3")
    walk(t, ["55", "58", "61", "62"])
    assert seen == [T + timedelta(seconds=2)] and t.move == D("0.3")
    for blind in (held(move=None), held()):
        blind.movement = blind.movement if blind.movement(T) is None else None
        assert walk(blind, ["61"]) is None and blind.move == D("0.50") and blind.stop == D("57.50")   # 1% of 50


def reference(fill, cost, targets, stop, move, bids):
    """The rule written again from its description: (index of the sale, stops)."""
    gap, floor, peak, stops = targets[0] - fill, fill + max(D(2), cost + D("0.05")), fill, []
    second = targets[1] if len(targets) > 1 else targets[0] + gap
    near = max(gap / 10, D("1.5"))
    for i, b in enumerate(bids):
        if b <= stop:
            return i, stops
        peak = max(peak, b)
        if peak >= fill + gap * D("0.8") and peak > floor:
            if peak < targets[0]:
                level = peak - (D(2) if gap < 10 else D(4) if gap <= 20 else max(near, D(4)))
            else:
                level = max(fill + gap * D("0.75"), peak - max(near, 14 * move))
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
    rnd = random.Random(seed)
    for _ in range(25):
        entry, d = D(rnd.randrange(20, 250)), D(rnd.choice([4, 5, 8, 10, 15, 20, 30, 45]))
        targets = tuple(entry + n * d for n in range(1, rnd.choice([2, 3, 4])))
        lv = CallLevels(entry, entry, targets, (entry * D("0.6")).quantize(D(1)))
        t = TeacherTrade(lv, ON, T, expiry=EXPIRY, underlying="NIFTY")
        fill = min(entry + D(rnd.randrange(0, int(d * 10))) / 20, t.band_high)
        cost, move = D(rnd.randrange(5, 150)) / 100, D(rnd.randrange(1, 40)) / 20
        x, bids = fill, []
        for _ in range(rnd.randrange(20, 160)):
            x = max(D("0.05"), x + D(rnd.randrange(-22, 28)) / 20 * (1 + d / 15))
            bids.append(to_tick(x, D("0.05")))
        t = held(fill=fill, levels=lv, cost=cost, move=move)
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
                t = TeacherTrade(lv, ON, T, expiry=EXPIRY, underlying="NIFTY")
                t.restore(snap)
                t.movement = (lambda at: D(99)) if known else (lambda at: move)     # never measured again
        assert (got, seen) == want


def test_only_nifty_and_only_when_on():
    path = [54, 57, 59, "58.4", 60, 61, "60.2", 63]
    for rules, u in ((ON, "SENSEX"), (ON, ""), (WATCH, "NIFTY"), (WATCH, "SENSEX")):
        t, ref = held(rules, u), held(OFF, u)
        assert not t.room and walk(t, path) == walk(ref, path)
        assert t.history == ref.history and t.snapshot() == ref.snapshot() and "move" not in t.snapshot()
    assert not held(TradeRules(nifty_room="on")).room                # classic has its own trail
    assert held(ON).room and not held(ON).t1_lock


def test_settings():
    env = lambda s, **kw: TradeRules.from_env({"TE_STRATEGY": s, **kw}.get).nifty_room
    assert env(SENSEX_GUARDIAN) == "on"                              # the owner's choice of 23 Dec
    assert env("pinnacle_g_stretch3") == env("gsafe_smarter") == TradeRules().nifty_room == "off"
    assert env(SENSEX_GUARDIAN, TE_NIFTY_ROOM=" Watch ") == "watch" and env(SENSEX_GUARDIAN, TE_NIFTY_ROOM="off") == "off"
    for bad in ("maybe", "yes", "1"):
        with pytest.raises(ValueError):
            env(SENSEX_GUARDIAN, TE_NIFTY_ROOM=bad)
    for bad in ({"room_moves": D(0)}, {"room_hold": D(1)}, {"room_gaps": (D(0), D(4))}, {"room_d": (D(20), D(10))}):
        with pytest.raises(ValueError):
            TradeRules(**bad)


# -------------------------------------------------------------------------------------------- the movement
@pytest.mark.parametrize("seed", range(30))
def test_the_movement_matches_a_plain_calculation(seed):
    rnd = random.Random(seed)
    since, m, ticks, at = T, Moves(T), [], T + timedelta(milliseconds=rnd.randrange(0, 4000))
    for _ in range(rnd.randrange(3, 900)):
        ticks.append((at, D(rnd.randrange(900, 1100)) / 10))
        m.note(*ticks[-1])
        at += timedelta(milliseconds=rnd.randrange(50, 2500))
    end = ticks[-1][0] - timedelta(seconds=rnd.choice([0, 0, 3]))     # also as of a price still queued
    start = max(since, end - timedelta(seconds=300))
    points = [start + timedelta(seconds=5 * k) for k in range(61) if start + timedelta(seconds=5 * k) <= end]
    seen = [[b for a, b in ticks if a <= p][-1] for p in points if ticks[0][0] <= p]
    if len(seen) < 6:
        assert m.value(end) is None
    else:
        want = (sum(float(b - a) ** 2 for a, b in zip(seen, seen[1:])) / (len(seen) - 1)) ** .5
        assert abs(float(m.value(end)) - want) < 1e-4


def test_the_movement_keeps_little_and_ignores_bad_prices():
    m = Moves(T)
    for i in range(20000):
        m.note(T + timedelta(milliseconds=250 * i), D(100 + i % 3))
    assert len(m._bids) < 1500
    last = m._bids[-1]
    m.note(T, D(5))                                                  # late
    m.note(T + timedelta(hours=3), None)                             # no bid
    assert m._bids[-1] == last
    flat = Moves(T)
    for i in range(60):
        flat.note(T + timedelta(seconds=i), D(100))
    assert flat.value(T + timedelta(seconds=59)) is None             # never moved: the stand-in is used


# -------------------------------------------------------------------------------------- beside a real trade
def world(tmp_path, fake=None, rules=WATCH, **kw):
    if fake is not None:
        kw.update(mode="real", broker=slow(fake))
    w = World(tmp_path, wallet=D(100000), rules=rules, **kw)
    w.trader.oi_signal = lambda *_: 0
    return w


def restart(w, fake=None):
    w.trader = w.make(slow(fake) if fake is not None else None)
    w.trader.oi_signal = lambda *_: 0
    w.trader.ensure_day(w.now.date())


async def bid(w, px, secs=1):
    """One price; the ask a little above."""
    if w.trader.mode == "real":
        await price(w, px, px, px + .1, secs=secs)
    else:
        await w.tick(px, bid=px, ask=px + .1, secs=secs)
    await quiet(w)


def row(w, mid=1):
    return w.store.room(w.trader.mode, f"{CH}:{mid}")


async def start(w, px=97):
    w.post(1, CALL)
    await w.poll()
    await bid(w, px)
    assert w.live().trade.state == OPEN
    return w.live()


# CALL: NIFTY 26000 CE 95-100. Bought at 97.10; what follows uses its own targets.
def marks(live):
    e, t1 = live.trade.entry, live.levels.targets[0]
    return float(e), float(t1), float(t1 - e)


@pytest.mark.parametrize("real", [False, True])
def test_it_watches_on_after_our_sale_and_reports(tmp_path, real):
    w = world(tmp_path, SlowKite() if real else None)

    async def go():
        live = await start(w)
        e, t1, d = marks(live)
        await bid(w, t1 - .1)                                        # the lock starts; the gaps differ
        assert live.trade.stop > live.room.trade.stop and live.room.kind == ROOM
        await bid(w, t1 - 1.8)                                       # our lock sells, the roomier one holds
        assert live.trade.state == CLOSED and live.trade.end_reason == "protected"
        sold = (live.net, live.sell_value, live.bought_qty, live.sold_qty, live.stop_order)
        orders = w.trader.broker and (live.buy_orders, live.sell_orders)
        assert live.room.running and TOKEN in w.feed.tokens          # still listening
        assert len([lv for lv in w.trader.live.values() if lv.trade.state in tr.ACTIVE]) == 0      # no slot held
        for px in (t1 + 5, t1 + 30, t1 + 60):
            await bid(w, px)
        assert live.room.running and row(w)["exit"] is None
        await bid(w, t1 + 5)
        assert not live.room.running and live.room.exit == D(str(t1 + 5))
        await w.clock(1)
        assert TOKEN not in w.feed.tokens
        assert (live.net, live.sell_value, live.bought_qty, live.sold_qty, live.stop_order) == sold
        assert (live.buy_orders, live.sell_orders) == orders
        more = D(str(t1 + 5)) * live.sold_qty - live.sell_value
        text = w.trader.report_text(w.now.date())
        assert f"roomier lock, recording only: about {tr.money(D(str(t1 + 5)))}, {tr.money(more)} more" in text
        assert f"Roomier NIFTY lock, recording only, before charges: {tr.money(more)} today." in text
        assert "on 1 trade, 1 better, 0 worse" in text
    run(go())


def test_the_real_trade_is_the_same_with_and_without_the_recorder(tmp_path):
    rnd = random.Random(5)
    for n in range(12):
        path, x = [], 97.0
        for _ in range(150):
            x = max(60.0, round(x + rnd.choice([-1.5, -.6, -.2, .2, .7, 1.6]), 2))
            path.append(x)
        out = []
        for rules in (OFF, WATCH):
            (tmp_path / f"{n}{rules.nifty_room}").mkdir()
            w = world(tmp_path / f"{n}{rules.nifty_room}", rules=rules)

            async def go():
                live = await start(w)
                for px in path:
                    await bid(w, px)
                r = w.store.db.execute("SELECT snap, net, stop_moves, buy_orders, sell_orders FROM tt_trades").fetchall()
                return [tuple(x) for x in r], [a for a in live.trade.history], w.texts()
            out.append(run(go()))
        assert out[0] == out[1]


def test_both_end_together_when_the_lock_never_started(tmp_path):
    w = world(tmp_path)

    async def go():
        live = await start(w)
        await bid(w, 99)
        await bid(w, float(live.trade.stop) - 1)                     # the teacher's stop: the same for both
        assert live.trade.state == CLOSED
        await w.clock(1)
        assert not live.room.running and live.room.exit == live.trade.exit and not live.room.locked
        assert TOKEN not in w.feed.tokens and "roomier" not in w.trader.report_text(w.now.date()).lower()
    run(go())


def test_an_exit_by_hand_ends_both(tmp_path):
    w = world(tmp_path)

    async def go():
        live = await start(w)
        await bid(w, marks(live)[1] - .1)
        await w.trader.exit_trade(live.call_id, "owner_exit")
        assert live.trade.state == CLOSED
        await w.clock(1)
        assert live.room.exit == live.trade.exit
        assert "recording only: about" in w.trader.report_text(w.now.date()) and "the same" in w.trader.report_text(w.now.date())
    run(go())


def test_the_teachers_exit_after_our_sale_ends_the_recorder(tmp_path):
    w = world(tmp_path)

    async def go():
        live = await start(w)
        t1 = marks(live)[1]
        for px in (t1 - .1, t1 - 1.8, t1 + 20):
            await bid(w, px)
        assert live.trade.state == CLOSED and live.room.running
        said = len(w.texts())
        w.post(2, "Exit", reply_to=1)
        await w.poll()
        assert len(w.texts()) == said and live.room.leave_at is not None      # nobody is asked anything
        await bid(w, t1 + 21)
        assert live.room.running                                     # a held trade waits for an answer first
        await bid(w, t1 + 22, secs=w.settings.approval_sec)
        assert live.room.exit == D(str(t1 + 22)) and live.room.trade.end_reason == "teacher_exit"
    run(go())


@pytest.mark.parametrize("real", [False, True])
def test_a_restart_goes_on_and_says_prices_were_missed(tmp_path, real):
    fake = SlowKite() if real else None
    w = world(tmp_path, fake)

    async def go():
        live = await start(w)
        t1 = marks(live)[1]
        for px in (t1 - .1, t1 - 1.8, t1 + 30):
            await bid(w, px)
        await bid(w, t1 + 31, secs=6)                                # saved at most every 5 s
        stop = live.room.trade.stop
        restart(w, fake)
        again = w.live()
        assert again is not live and again.trade.state == CLOSED and again.net == live.net
        assert again.room.running and again.room.trade.stop == stop and again.room.trade.move == live.room.trade.move
        await bid(w, t1 + 2)
        assert again.room.exit == D(str(t1 + 2))
        assert "(some prices were missed)" in w.trader.report_text(w.now.date())
        restart(w, fake)                                             # ended: stays ended
        assert not w.live().room.running and w.live().room.exit == D(str(t1 + 2))
    run(go())


def test_the_day_ends_it_without_a_price(tmp_path):
    w = world(tmp_path)

    async def go():
        live = await start(w)
        t1 = marks(live)[1]
        for px in (t1 - .1, t1 - 1.8, t1 + 30):
            await bid(w, px)
        w.now = w.now.replace(hour=15, minute=14, second=58)
        await w.clock(1)
        assert live.room.running
        await w.clock(1)
        assert not live.room.running and live.room.trade.end_reason == "square_off"
        assert live.room.exit == D(str(t1 + 30)) and row(w)["exit"] == str(D(str(t1 + 30)))
    run(go())


@pytest.mark.parametrize("real", [False, True])
@pytest.mark.parametrize("where", ["note", "start", "on_quote", "save"])
def test_an_error_in_the_recorder_never_reaches_the_trade(tmp_path, monkeypatch, real, where):
    w = world(tmp_path, SlowKite() if real else None)

    def boom(*a, **kw):
        raise RuntimeError("broken")

    async def go():
        w.post(1, CALL)
        await w.poll()
        monkeypatch.setattr(*{"note": (Moves, "note"), "start": (Twin, "start"), "on_quote": (Twin, "on_quote"),
                              "save": (tr.Store, "save_room")}[where], boom)
        await bid(w, 97)
        live = w.live()
        t1 = marks(live)[1]
        await bid(w, t1 - .1)
        assert live.room_broken and live.room is None and live.trade.stop > live.trade.entry
        await bid(w, t1 - 1.8)
        assert live.trade.state == CLOSED and live.trade.end_reason == "protected" and live.held == 0
        await w.clock(1)
        assert TOKEN not in w.feed.tokens and "roomier" not in w.trader.report_text(w.now.date()).lower()
    run(go())


def test_a_broken_record_does_not_stop_a_restart(tmp_path):
    w = world(tmp_path)

    async def go():
        live = await start(w)
        await bid(w, marks(live)[1] - .1)
        w.store.db.execute("UPDATE tt_room SET snap='{}'")
        restart(w)
        assert w.live().trade.state == OPEN and w.live().trade.stop == live.trade.stop and w.live().room_broken
    run(go())


def test_sensex_and_off_are_not_followed(tmp_path):
    w = world(tmp_path, rules=OFF)

    async def go():
        live = await start(w)
        await bid(w, marks(live)[1] - .1)
        assert live.room is None and live.moves is None and row(w) is None
        live.contract = replace(live.contract, underlying="SENSEX")
        w.trader.rules = WATCH
        await bid(w, marks(live)[1] - .2)
        assert live.room is None and row(w) is None
    run(go())


def test_a_day_ledger_from_before_the_release_opens(tmp_path):
    w = world(tmp_path)

    async def go():
        await start(w)
        w.store.db.execute("DROP TABLE tt_room")
        w.store = tr.Store(tmp_path / "tt.db")
        restart(w)
        live = w.live()
        assert live.trade.state == OPEN and live.room is None
        await bid(w, marks(live)[1] - .1)                            # followed from here, from the same buy
        assert live.room.entry_at == live.trade.entry_at and live.room.running
    run(go())


# -------------------------------------------------------------------------------------------- switched on
@pytest.mark.parametrize("real", [False, True])
def test_switched_on_it_trades_and_the_earlier_lock_is_recorded(tmp_path, real):
    fake = SlowKite() if real else None
    w = world(tmp_path, fake, rules=ON)

    async def go():
        live = await start(w)
        e, t1, d = marks(live)
        await bid(w, t1 - .1)
        assert live.room.kind == T1 and live.room.trade.stop > live.trade.stop
        await bid(w, t1 - 1.8)                                       # the earlier lock is out, we hold
        assert live.trade.state == OPEN and live.room.exit == D(str(t1 - 1.8))
        for px in (t1 + 5, t1 + 30, t1 + 60):
            await bid(w, px)
        assert live.trade.move is not None
        restart(w, fake)
        w.live().needs_recovery = False
        assert w.live().trade.stop == live.trade.stop and w.live().trade.move == live.trade.move
        await bid(w, t1 + 5)
        live = w.live()
        assert live.trade.state == CLOSED and live.held == 0
        made = live.sell_value - D(str(t1 - 1.8)) * live.sold_qty
        text = w.trader.report_text(w.now.date())
        assert f"earlier lock: about {tr.money(D(str(t1 - 1.8)))}, the roomier lock made {tr.money(made)} more" in text
        assert f"Roomier NIFTY lock against the earlier one, before charges: {tr.money(made)} today." in text
    run(go())


@pytest.mark.parametrize("seed", range(20))
def test_the_recorder_sells_exactly_where_the_switched_on_trade_does(tmp_path, seed):
    rnd, x, path = random.Random(seed), 97.0, []
    for _ in range(400):
        x = max(60.0, round(x + rnd.choice([-1.5, -.6, -.2, .25, .7, 1.6]), 2))
        path.append(x)
    ends = []
    for rules in (WATCH, ON):
        (tmp_path / rules.nifty_room).mkdir()
        w = world(tmp_path / rules.nifty_room, rules=rules)

        async def go():
            live = await start(w)
            for px in path:
                await bid(w, px)
            await w.clock(1)
            t = live.room.trade if rules is WATCH else live.trade
            return t.state, t.exit, t.exit_at, t.move, t.end_reason
        ends.append(run(go()))
    assert ends[0] == ends[1]


def test_a_buy_zerodha_filled_late_is_followed_anew(tmp_path):
    """The trade closed, then an earlier buy order turns out filled: a new holding, a new comparison."""
    w = world(tmp_path)

    async def go():
        live = await start(w)
        t1 = marks(live)[1]
        for px in (t1 - .1, t1 - 1.8):
            await bid(w, px)
        first = live.room
        w.now += timedelta(seconds=5)
        live.trade.late_fill(D("100"), w.now, cost=D(1))
        live.sold_qty = 0
        await bid(w, 101)
        assert live.room is not first and live.room.trade.entry == 100 and live.room.entry_at == live.trade.entry_at
    run(go())


def test_it_keeps_listening_only_while_it_must(tmp_path):
    """A second trade on the same option still needs the price when the recorder of the first one ends."""
    w = world(tmp_path)

    async def go():
        live = await start(w)
        t1 = marks(live)[1]
        for px in (t1 - .1, t1 - 1.8, t1 + 20):
            await bid(w, px)
        await w.trader.unsubscribe_if_unused(live)
        assert TOKEN in w.feed.tokens                                # the recorder still needs it
        w.post(2, CALL.replace("@95", "@94"))
        await w.poll()
        assert w.live(2).trade.state in tr.ACTIVE
        await bid(w, 90)                                             # the recorder ends; the new call waits
        await w.clock(1)
        assert not live.room.running and TOKEN in w.feed.tokens
    run(go())


def test_the_movement_needs_six_readings():
    m = Moves(T)
    for i in range(30):
        m.note(T + timedelta(seconds=i), D(100 + i % 7))
    assert m.value(T + timedelta(seconds=24)) is None                # readings at 0, 5, 10, 15, 20
    assert m.value(T + timedelta(seconds=25)) is not None


def test_a_late_fill_measures_the_movement_again():
    t = held(move="0.2")
    walk(t, ["58", "50"])
    assert t.state != OPEN and t.move == D("0.2")
    t.sold(D(50), T)
    t.late_fill(D(50), T, cost=D("0.8"))
    assert t.move is None
    t.movement = lambda at: D("0.4")
    assert walk(t, ["66"]) is None and t.move == D("0.4") and t.stop == D("60.40")


def test_the_price_is_given_back_once(tmp_path):
    w = world(tmp_path)

    async def go():
        live = await start(w)
        t1, gone = marks(live)[1], []
        for px in (t1 - .1, t1 - 1.8, t1 + 20, t1 - 5):
            await bid(w, px)
        free = w.feed.unsubscribe

        async def count(token):
            gone.append(token)
            await free(token)
        w.feed.unsubscribe = count
        for _ in range(4):
            await w.clock(1)
        assert gone == [TOKEN]
    run(go())
