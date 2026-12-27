"""24 December 2026: SENSEX at most one lot under the guardian strategy, and the owner's terms for that one day
(day limit 6,000 that counts open trades and the owner's own one, NIFTY profit steps before the 80% protection)."""
import dataclasses
import random
from datetime import date, datetime, timedelta
from decimal import Decimal as D

import pytest

import teacher_trade
import teacher_trader as tr
from teacher_broker import side_charges
from teacher_trade import (BUYING, CANCELLED, CLOSED, IST, OPEN, SELL, SENSEX_GUARDIAN,
                           SENSEX_PAPER_FROM, SPECIAL_DAYS, WAITING, CallLevels,
                           Quote, TeacherTrade, TradeRules, to_tick)
from tests.test_teacher_trader import (CALL, CALL2, T0, TOKEN, TOKEN2, TwoKite, World, _kb, _reset_timers, contract,
                                       depth_tick, run, stretch_call)

DAY = date(2026, 12, 24)
USUAL = TradeRules.from_env({"TE_STRATEGY": SENSEX_GUARDIAN}.get)
TODAY = USUAL.for_day(DAY)
TERMS = {**SPECIAL_DAYS[DAY], "max_day_loss": D(7500), "outside_net": D(0)}      # (round numbers for the tests)
MODES = pytest.mark.parametrize("mode", ["paper", "real"])


@pytest.fixture
def special(monkeypatch):
    """The test world's day gets the terms of 24 December (or others)."""
    def set_(**terms):
        monkeypatch.setitem(SPECIAL_DAYS, T0.date(), {**TERMS, **terms})
    set_()
    return set_


def world(tmp_path, mode="paper", rules=USUAL, cash=100000, name="w"):
    (tmp_path / name).mkdir()
    fake = TwoKite() if mode == "real" else None
    w = World(tmp_path / name, rules=rules, mode=mode, wallet=D(cash), broker=_kb(fake) if fake else None)
    w.fake = fake
    return w


def again(w):
    """A restart: the same database and the same Zerodha."""
    w.trader = w.make(_kb(w.fake) if w.fake else None)
    w.trader.ensure_day(w.now.date())
    return w.trader


# ============================================================================= the settings
def test_the_terms_hold_for_one_day_and_one_strategy_only():
    assert (TODAY.max_day_loss, TODAY.outside_net, TODAY.hard_day_loss, TODAY.early_steps) == (D(6000), D(1900), True, True)
    assert dataclasses.replace(TODAY, max_day_loss=D(5000), outside_net=D(0), hard_day_loss=False, early_steps=False) == USUAL
    assert list(SPECIAL_DAYS) == [DAY]
    for i in range(-400, 400):
        day = DAY + timedelta(days=i)
        if i and day < SENSEX_PAPER_FROM:
            assert USUAL.for_day(day) is USUAL
        elif i:                                                      # SENSEX on paper (test_teacher_sensex_paper.py)
            assert USUAL.for_day(day) == dataclasses.replace(USUAL, paper_only=("SENSEX",))
    assert USUAL.outside_net == 0 and (USUAL.max_day_loss, USUAL.hard_day_loss, USUAL.early_steps) == (D(5000), False, False)
    for name in set(teacher_trade.STRATEGIES) - set(teacher_trade.GUARDIANS):
        rules = TradeRules.from_env({"TE_STRATEGY": name}.get)
        assert rules.for_day(DAY) is rules and rules.sensex_lots is None


def test_the_sensex_setting():
    env = lambda **kw: TradeRules.from_env({"TE_STRATEGY": SENSEX_GUARDIAN, **kw}.get)
    assert (env().sensex_lots, env().most_lots("SENSEX"), env().most_lots("NIFTY")) == (1, 1, 3)
    assert env(TE_SENSEX_LOTS="2").most_lots("SENSEX") == 2 and env(TE_SENSEX_LOTS="3").most_lots("SENSEX") == 3
    assert env(TE_SECOND_LOT="off").most_lots("NIFTY") == 1
    for bad in ("0", "4", "x"):
        with pytest.raises(ValueError):
            env(TE_SENSEX_LOTS=bad)


# ============================================================================= lots
@MODES
@pytest.mark.parametrize("underlying,cap,lots", [("NIFTY", 1, 3), ("SENSEX", 1, 1), ("SENSEX", 2, 2), ("SENSEX", None, 3)])
def test_sensex_buys_one_lot_and_nifty_up_to_three(tmp_path, mode, underlying, cap, lots):
    w = world(tmp_path, mode, dataclasses.replace(USUAL, sensex_lots=cap))
    if underlying == "SENSEX":
        async def sensex(*_, **__):
            return contract(underlying="SENSEX")            # (the fake account knows one exchange and one lot size)
        w.trader.instruments.resolve = sensex
        w.trader.index_history.entry = lambda *a: type("X", (), dict(skip=False, single=False, reason="test"))()
    live = run(stretch_call(w, [(500, 98)]))
    assert live.bought_qty == 65 * lots and live.contract.underlying == underlying
    if mode == "real":
        assert w.fake.pos["NIFTY25D2226000CE"] == w.fake.orders_[live.stop_order]["quantity"] == 65 * lots
    bought = next(x for x in w.texts() if "Bought" in x)
    assert ("1 lot: the limit for SENSEX" in bought) == (lots == 1)
    watching = next(x for x in w.texts() if "Watching for entry" in x)
    assert (f"up to {lots} with OI" in watching) == (lots > 1) and "1 lot (65)" in watching


# ============================================================================= the day limit
def test_a_restart_after_the_usual_limit_goes_on_only_under_a_larger_one(tmp_path, monkeypatch):
    w = world(tmp_path)
    today = T0.date().isoformat()
    for saved, limit, stopped in [(today, None, True), (today, 7500, False), (f"{today}|7500", 7500, True),
                                  (f"{today}|7500", None, True), (f"{today}|7500", 8000, False), (today, 5000, True),
                                  ("2026-12-18", None, False), ("2026-12-18|7500", 7500, False), (None, 7500, False)]:
        if limit is None:
            monkeypatch.delitem(SPECIAL_DAYS, T0.date(), raising=False)
        else:
            monkeypatch.setitem(SPECIAL_DAYS, T0.date(), {**TERMS, "max_day_loss": D(limit)})
        w.store.put("halted_paper", saved or "")
        assert again(w).book.stopped_for_the_day == stopped, (saved, limit)


@MODES
def test_the_whole_day(tmp_path, monkeypatch, mode):
    """Stopped at the usual limit, the owner's larger one for the day, one more trade, and nothing past it."""
    w = world(tmp_path, mode, dataclasses.replace(USUAL, max_day_loss=D(3000)))

    async def go():
        live = await stretch_call(w, [(500, 98)])
        assert (live.held, live.trade.stop, live.trade.stop_reason) == (195, 80, "stop")
        await depth_tick(w, 80, bids=[(500, 80)], asks=[(500, 81)])
        first = w.trader.book.day_net
        assert live.trade.state == CLOSED and -3900 < first < -3000 and w.trader.book.stopped_for_the_day
        assert w.store.get(f"halted_{mode}") == T0.date().isoformat()

        monkeypatch.setitem(SPECIAL_DAYS, T0.date(), {**TERMS, "max_day_loss": -first + 1150})
        t = again(w)
        assert not t.book.stopped_for_the_day and t.book.day_net == first and t.book.last_loss
        t.oi_signal = lambda *_: 1
        t.index_history.entry = lambda *a: type("X", (), dict(skip=False, single=False, reason="test"))()
        w.post(2, CALL2)
        await w.poll()
        await depth_tick(w, 98, bids=[(500, 97)], asks=[(500, 98)], token=TOKEN2)
        second = w.live(2)
        assert second.held == 65 and second.trade.stop_reason == "day_limit_stop"
        costs = side_charges("NFO", "BUY", D(98 * 65)) + side_charges("NFO", "SELL", D(98 * 65))
        assert second.trade.stop == to_tick(98 - (1050 - costs) / 65, D("0.05"), up=True) and 82 < second.trade.stop < 86
        if w.fake:                            # Zerodha's own order holds the limit
            assert w.fake.orders_[second.stop_order]["trigger_price"] == second.trade.stop
        assert any("Stop placed closer so the day stays within" in x for x in w.texts())
        stop = second.trade.stop
        assert again(w).live[second.call_id].trade.stop == stop
        await depth_tick(w, stop, bids=[(500, stop)], asks=[(500, stop + 1)], token=TOKEN2)
        limit, net = w.trader.rules.max_day_loss, w.trader.book.day_net
        assert w.live(2).trade.state == CLOSED and -limit < net <= -limit + 200

        w.post(3, CALL.replace("26000", "26200"))                    # too little is left for another
        await w.poll()
        await depth_tick(w, 98, bids=[(500, 97)], asks=[(500, 98)], token=TOKEN + 200)
        assert w.live(3).trade.end_reason == "too_little_left_of_the_day_limit" and w.live(3).bought_qty == 0
        assert any("Skipped" in x and "loss limit" in x for x in w.texts()) and w.trader.book.day_net == net

        w.now += timedelta(days=1)                                   # tomorrow: the usual rules
        again(w)
        assert w.trader.rules is w.trader.usual and not w.trader.book.stopped_for_the_day
    run(go())


@MODES
@pytest.mark.parametrize("net,lots,stop", [
    ("0", 3, None), ("-3000", 3, None), ("-4500", 3, "83.65"), ("-5000", 2, "80.15"), ("-5198.73", 2, "81.70"), ("-6150", 1, None),
    ("-6400", 1, "83.60"), ("-6600", 0, None), ("-7600", 0, None)])
def test_the_most_lots_whose_stop_fits(tmp_path, special, mode, net, lots, stop):
    w = world(tmp_path, mode)
    w.trader.ensure_day(T0.date())
    w.trader.book.day_net = D(net)
    live = run(stretch_call(w, [(500, 98)]))
    assert live.bought_qty == 65 * lots
    if not lots:
        assert live.trade.state == CANCELLED and not (w.fake and w.fake.placed)
        return
    if stop is None:
        assert (live.trade.stop, live.trade.stop_reason) == (80, "stop")
    else:
        assert live.trade.stop_reason == "day_limit_stop" and live.trade.stop == D(stop)
    worst = w.trader._net_at(live, live.trade.stop) + D(net)
    assert worst >= -7500 + 95                                       # (the reserve, to a tick)


@MODES
def test_the_owners_own_trade_counts(tmp_path, special, mode):
    """24 December as it stands: 5,198.73 lost by the trader, about 1,900 made by hand, 6,000 allowed."""
    async def go():
        special(max_day_loss=D(6000), outside_net=D(1900))
        w = world(tmp_path, mode)
        w.store.put(f"halted_{mode}", T0.date().isoformat())         # (stopped at the usual 5,000 earlier)
        w.trader.ensure_day(T0.date())
        w.trader.book._add_result(D("-5198.73"))
        assert not w.trader.book.stopped_for_the_day and w.trader.book.counted_net == D("-3298.73")
        live = await stretch_call(w, [(500, 98)], last_loss=False)
        assert live.held == 195 and live.trade.stop_reason == "day_limit_stop" and live.trade.stop == D("85.15")
        assert -6000 + 95 <= w.trader._worst_day() < -5890
        if w.fake:
            w.fake.trigger_stop(85.15)                               # Zerodha's own order sells at its trigger
            _reset_timers(w)
            await w.clock(1)
        else:
            await depth_tick(w, "85.15", bids=[(500, "85.15")], asks=[(500, 86)])
        assert live.trade.state == CLOSED and not w.trader.book.stopped_for_the_day
        assert -6000 + 95 <= w.trader.book.counted_net < -5890
        assert any("with your own trade" in x for x in w.texts())
        w.trader.book._add_result(D(-150))
        assert w.trader.book.stopped_for_the_day
    run(go())


def test_two_open_trades_share_what_is_left(tmp_path, special):
    async def go():
        w = world(tmp_path)
        a = await stretch_call(w, [(500, 98)])
        assert a.held == 195 and a.trade.stop == 80
        w.trader.book.day_net = D(-2700)
        w.post(2, CALL2)
        await w.poll()
        await depth_tick(w, 98, bids=[(500, 97)], asks=[(500, 98)], token=TOKEN2)
        b = w.live(2)
        assert b.trade.state == OPEN and b.held == 65 and b.trade.stop > 80
        assert w.trader._worst_day() >= -7500 + 95
        await depth_tick(w, 107.7, bids=[(500, 107.7)], asks=[(500, 108)])
        assert a.trade.stop > a.trade.entry and w.trader._worst_day() > -4000    # a locked trade risks nothing more
    run(go())


@MODES
def test_the_hard_stop_sells_everything(tmp_path, special, mode):
    async def go():
        w = world(tmp_path, mode)
        a = await stretch_call(w, [(500, 98)])
        w.post(2, CALL2)
        await w.poll()
        w.trader.book.day_net = D(-6600)                             # (e.g. an earlier sale far below its stop)
        await depth_tick(w, 95, bids=[(500, 95)], asks=[(500, 96)])
        await w.clock(1)
        now = 6600 - w.trader._net_at(a, D(95))
        assert 7200 < now < 7500 and a.trade.state == OPEN and w.live(2).trade.state == WAITING
        await depth_tick(w, 94, bids=[(500, 90)], asks=[(500, 96)])  # one thin bid is not a loss of the day ...
        await w.clock(1)
        assert a.trade.state == OPEN
        await depth_tick(w, 92, bids=[(500, 92)], asks=[(500, 93)])  # ... this is
        await w.clock(1)
        assert a.trade.state == CLOSED and a.trade.end_reason == "day_loss_limit" and a.held == 0
        assert w.live(2).trade.state == CANCELLED and w.trader.book.stopped_for_the_day
        assert w.fake is None or not any(w.fake.pos.values())
        assert w.store.get(f"halted_{mode}") == f"{T0.date()}|7500"
        assert sum("🛑" in x for x in w.texts()) == 1
        assert again(w).book.stopped_for_the_day
    run(go())


def test_the_hard_stop_counts_the_owners_own_trade(tmp_path, special):
    async def go():
        special(max_day_loss=D(6000), outside_net=D(1900))
        w = world(tmp_path)
        a = await stretch_call(w, [(500, 98)])
        w.trader.book.day_net = D(-7000)
        await depth_tick(w, 95, bids=[(500, 95)], asks=[(500, 96)])
        await w.clock(1)
        assert a.trade.state == OPEN                                 # -5,100 booked and about -680 open
        w.trader.book.day_net = D(-7500)
        await w.clock(1)
        assert a.trade.state == CLOSED and a.trade.end_reason == "day_loss_limit"
    run(go())


def test_on_a_usual_day_open_trades_do_not_count(tmp_path):
    async def go():
        w = world(tmp_path)
        w.trader.ensure_day(T0.date())
        w.trader.book.day_net = D(-4900)
        a = await stretch_call(w, [(500, 98)])
        assert a.held == 195 and a.trade.stop == 80
        await depth_tick(w, 81, bids=[(500, 81)], asks=[(500, 82)])
        await w.clock(1)
        assert a.trade.state == OPEN and not w.trader.book.stopped_for_the_day
    run(go())


# ============================================================================= NIFTY's early steps
LEVELS = CallLevels(D(100), D(100), (D(120), D(140)), D(80))


def held(rules=TODAY, underlying="NIFTY", levels=LEVELS, cost="1.5", least=None):
    at = datetime(2026, 12, 24, 10, 0, tzinfo=IST)
    t = TeacherTrade(levels, rules, at, expiry=date(2026, 12, 29), underlying=underlying)
    t.state = BUYING
    t.bought(levels.entry_low, at, D(cost), least_stop=least)
    return t, at


def test_the_steps():
    t, at = held()
    for i, (bid, stop, why) in enumerate([
            ("105.95", "80", "stop"), ("106", "102", "early_lock"), ("109.95", "102", "early_lock"),
            ("110", "106", "early_lock"), ("108", "106", "early_lock"), ("112", "108", "early_lock"),
            ("113.95", "108", "early_lock"), ("114", "110", "early_lock"), ("116", "112", "protected")]):
        t.on_quote(Quote(at + timedelta(seconds=i), D(bid), D(bid), D(bid) + 1))
        assert (t.stop, t.stop_reason) == (D(stop), why), bid
    t, at = held()
    t.on_quote(Quote(at, D(106), D(106), D(107)))
    assert [a.kind for a in t.on_quote(Quote(at, D(102), D(102), D(103)))] == [SELL] and t.end_reason == "early_lock"


def test_a_step_above_the_price_waits():
    t, at = held()
    t.on_quote(Quote(at, D("101.95"), D(106), D(107)))               # last trade still below the step
    assert (t.state, t.stop) == (OPEN, 80)
    t.on_quote(Quote(at, D("102.05"), D("102.05"), D(103)))
    assert (t.state, t.stop, t.stop_reason) == (OPEN, 102, "early_lock")


def test_no_steps_on_sensex_or_another_day():
    for rules, underlying in ((TODAY, "SENSEX"), (USUAL, "NIFTY")):
        t, at = held(rules, underlying)
        for bid in (106, 110, 114):
            t.on_quote(Quote(at, D(bid), D(bid), D(bid) + 1))
        assert (t.stop, t.stop_reason) == (80, "stop")


@pytest.mark.parametrize("seed", range(4))
def test_random_paths_differ_from_the_usual_rules_only_by_the_steps(seed):
    """Beside a plain second calculation: the stop is the higher of the usual one and the step; it never falls."""
    rnd, seen = random.Random(seed), set()
    for _ in range(150):
        e = D(rnd.randint(40, 200))
        lv = CallLevels(e, e, (e + rnd.randint(5, 40), e + 90), max(D(1), e - rnd.randint(8, 35)))
        cost = rnd.choice(["0.8", "1.5", "2.4"])
        (new, at), (old, _) = held(levels=lv, cost=cost), held(USUAL, levels=lv, cost=cost)
        gap, floor = lv.targets[0] - e, e + max(D(2), D(cost) + D("0.05"))
        p, best, step = e, e, D(0)
        for i in range(250):
            p = max(D(1), p + D(rnd.randint(-24, 25)) / 20)
            q = Quote(at + timedelta(seconds=i), p + D(rnd.randint(-2, 2)) / 20, p, p + 1)
            before = new.stop
            new.on_quote(q)
            if old.state == OPEN:
                old.on_quote(q)
            if new.state != OPEN:
                assert q.ltp <= before or new.end_reason == "crossed_on_raise"
                seen.add(new.end_reason)
                break
            assert old.state == OPEN                             # never sold later than under the usual rules
            best = max(best, p)
            gain = best - e
            if gap * D("0.3") <= gain < gap * D("0.8"):
                tenths = max(x for x in range(3, 8) if gain * 10 >= gap * x)
                want = floor if tenths < 5 else max(floor, e + gap * (tenths - 2) / 10)
                want = to_tick(want, D("0.05"), up=True)
                if min(q.ltp, p) > want:
                    step = max(step, want)
            assert new.stop == max(old.stop, step) and new.stop >= before
    assert {"early_lock", "protected"} <= seen


def test_the_first_stop_is_never_below_the_least_and_never_at_the_price():
    for least, stop, why in ((None, "80", "stop"), ("70", "80", "stop"), ("91.01", "91.05", "day_limit_stop"),
                             ("100", "99.95", "day_limit_stop"), ("130", "99.95", "day_limit_stop")):
        t, _ = held(least=None if least is None else D(least))
        assert (t.stop, t.stop_reason) == (D(stop), why)
