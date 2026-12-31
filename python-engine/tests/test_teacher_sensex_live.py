"""SENSEX with real money again from 30 December 2026 by the rules of TE_SENSEX_SECOND: the second chance, up to three lots
inside the day's limit, a later profit lock on the option's expiry day; NIFTY goes on as before. Paper and real.
The profit steps of 30 December (TE_SENSEX_STEPS) are off here: test_teacher_sensex_steps.py."""
import dataclasses
import math
import random
from datetime import date, timedelta
from decimal import Decimal as D

import pytest

import teacher_daycheck as dc
import teacher_sensex_rules as sx
import teacher_trade
import teacher_trader as tr
from teacher_trade import (CANCELLED, CLOSED, EXPIRY_SECOND, GUARDIANS, IST, MOVE_STOP, OPEN, SENSEX_GUARDIAN, SENSEX_PAPER_FROM,
                           SENSEX_REAL_FROM, SET_STOP, START_II, START_III, STRATEGIES, TOUCHED, USUAL_SECOND, WAITING, CallLevels,
                           Quote, SecondChance, TeacherTrade, TradeRules)
from tests.test_teacher_day_terms import MODES, world as base
from tests.test_teacher_deleted_call import delete
from tests.test_teacher_daycheck import at, ledgers, packet, quiet  # noqa: F401 (quiet: a fixture)
from tests.test_teacher_sensex_paper import POSTS, STOKEN, archive, paper  # noqa: F401 (paper: a fixture)
from tests.test_teacher_trader import (CALL, CH, EXP, T0, TOKEN, TwoKite, _kb,  # noqa: F401
                                       _never_more_sell_orders_than_held, _reset_timers, contract, run)

env = lambda name=START_II, **kw: TradeRules.from_env({"TE_STRATEGY": name, **kw}.get)
LIVE = env(TE_SENSEX_STEPS="off")
SENSEX = "BUY SENSEX 79000 PE 24 DEC @250 TARGET 300/340 SL 216"
THURSDAY, TODAY = date(2026, 12, 24), T0.date()              # the option's expiry: another day, or the day of the call
GO = type("Go", (), dict(skip=False, single=False, reason="test"))()


# ============================================================================= the settings
def test_who_trades_it_and_from_when():
    assert SENSEX_REAL_FROM == date(2026, 12, 30)
    for name in (START_II, START_III):
        r = env(name)
        assert (r.sensex_second, r.sensex_lots, r.most_lots("SENSEX"), r.always_two("SENSEX")) == (True, 3, 3, True)
        for day, real in ((date(2026, 12, 24), True), (SENSEX_PAPER_FROM, False), (date(2026, 12, 29), False),
                          (SENSEX_REAL_FROM, True), (date(2027, 3, 1), True)):           # (from the 30th only options expiring that day)
            assert r.for_day(day).takes("SENSEX", True) == real and r.for_day(day).takes("NIFTY")
            assert not env(name, TE_SENSEX_PAPER="on").for_day(day).takes("SENSEX", True) or day < SENSEX_PAPER_FROM
            assert env(name, TE_SENSEX_PAPER="off").for_day(day).takes("SENSEX")
        assert r.for_day(SENSEX_REAL_FROM).most_lots("NIFTY") == r.most_lots("NIFTY") and not r.hard_day_loss
        off = env(name, TE_SENSEX_SECOND="off")              # without the second chance it stays on paper, as it was
        assert (off.sensex_second, off.sensex_lots, off.always_two("SENSEX")) == (False, 1, False)
        assert not off.for_day(date(2027, 3, 1)).takes("SENSEX", True)
        assert env(name, TE_SENSEX_LOTS="2").most_lots("SENSEX") == 2
        assert env(name, TE_SECOND_LOT="off").most_lots("SENSEX") == 1 and not env(name, TE_SECOND_LOT="off").always_two("SENSEX")
    one = env(SENSEX_GUARDIAN)
    assert not one.sensex_second and not one.for_day(date(2027, 3, 1)).takes("SENSEX", True) and one.sensex_lots == 1
    for name in set(STRATEGIES) - set(GUARDIANS):
        assert not env(name).sensex_second
        with pytest.raises(ValueError):
            env(name, TE_SENSEX_SECOND="on")


def test_the_numbers_and_their_day():
    assert dataclasses.astuple(USUAL_SECOND) == (2, timedelta(minutes=60), D("0.8"), 20, D("0.5"))
    assert dataclasses.astuple(EXPIRY_SECOND) == (D("1.5"), timedelta(minutes=40), D("1.7"), 30, D("0.7"))
    lv = CallLevels(D(250), D(250), (D(300),), D(216))
    of = lambda rules, expiry, u="SENSEX": TeacherTrade(lv, rules, T0, expiry=expiry, underlying=u).second
    assert of(LIVE, TODAY) is EXPIRY_SECOND and of(LIVE, THURSDAY) is USUAL_SECOND
    assert of(LIVE, TODAY, "NIFTY") is of(env(SENSEX_GUARDIAN), TODAY) is of(env(TE_SENSEX_SECOND="off"), TODAY) is None
    for bad in (dict(far=D(1)), dict(wait=timedelta(0)), dict(lock_at=D(0)), dict(guard_arm=D(0)), dict(guard_keep=D(1))):
        with pytest.raises(ValueError):
            dataclasses.replace(USUAL_SECOND, **bad)


def test_what_it_says_about_itself():
    say = lambda r, day: tr.sensex_terms(r, day, "SENSEX at most {}")
    assert say(LIVE, date(2026, 12, 29)) == ", SENSEX on paper only (real money from 30 Dec, only on its expiry day)"
    real = (", SENSEX by Start_I_Sensex_Expiry: real money only on its expiry day (Thursday), on paper on all others (SENSEX at most 3 with the second chance "
            "and the later profit lock)")
    assert say(LIVE, SENSEX_REAL_FROM) == say(LIVE.for_day(SENSEX_REAL_FROM), SENSEX_REAL_FROM) == real
    assert say(env(TE_SENSEX_PAPER="on"), SENSEX_REAL_FROM) == ", SENSEX on paper only"
    assert say(env(TE_SENSEX_PAPER="off", TE_SENSEX_STEPS="off"), SENSEX_REAL_FROM) == ", SENSEX at most 3 with the second chance (later profit lock on its expiry day)"


# ============================================================================= the trade by itself
def held(expiry=THURSDAY, *, entry=100, sl=85, t1=140, cost=1, least=None, rules=LIVE, underlying="SENSEX"):
    t = TeacherTrade(CallLevels(D(str(entry)), D(str(entry)), (D(str(t1)), D(str(t1 + 20))), D(str(sl))), rules, T0, expiry=expiry,
                     underlying=underlying)
    t.on_quote(Quote(T0, D(str(entry)), D(str(entry)), D(str(entry))))
    first, = t.bought(D(str(entry)), T0, cost=D(str(cost)), least_stop=least)
    assert first.kind == SET_STOP and first.price == t.stop
    return t


def see(t, px, *, minutes=1.0, bid=None, oi=0):
    return t.on_quote(Quote(T0 + timedelta(minutes=minutes), D(str(px)), D(str(px if bid is None else bid)), D(str(px))), oi)


@pytest.mark.parametrize("expiry,deep,sl,first", [(THURSDAY, 70, 85, 85), (TODAY, "77.5", 85, 85), (THURSDAY, 50, 75, 80), (TODAY, 40, 60, 70)])
def test_the_stop_is_the_emergency_stop_and_the_first_one_is_watched(expiry, deep, sl, first):
    t = held(expiry, sl=sl)
    assert (t.stop, t.stop_reason, t.watched, t.touched) == (D(deep), "emergency", first, None) and t.waits_below


@pytest.mark.parametrize("expiry,minutes,deep", [(THURSDAY, 60, 70), (TODAY, 40, "77.5")])
def test_the_ways_out_after_the_touch(expiry, minutes, deep):
    def touched():
        t = held(expiry)
        assert see(t, 85.05) == [] and t.touched is None
        act, = see(t, 85, minutes=2)
        assert (act.kind, act.price) == (TOUCHED, None) and t.touched == T0 + timedelta(minutes=2) and t.stop == D(deep)
        assert see(t, 84, minutes=2.5) == [] and t.state == OPEN
        return t
    t = touched()
    assert see(t, 101.95, minutes=3) == [] and see(t, 103, bid=101.95, minutes=3) == []
    assert see(t, 102, minutes=4)[0].reason == "second_back"
    t = touched()
    assert see(t, float(deep) + .05, minutes=3) == [] and see(t, deep, minutes=4)[0].reason == "emergency"
    t = touched()
    assert see(t, 90, minutes=minutes + 1.99) == [] and see(t, 90, minutes=minutes + 2)[0].reason == "second_late"
    assert see(touched(), 88, minutes=3, oi=-1)[0].reason == "oi_exit"
    assert see(held(expiry), deep)[0].reason == "emergency"                        # through both at once


def test_the_later_lock_on_the_expiry_day():
    usual, late = held(), held(TODAY)                                              # D is 40
    assert see(usual, 121)[0].reason == "guardian" and see(late, 121) == []        # 20 points gained: only on the other days
    assert see(late, 129.95, minutes=2) == []
    act, = see(late, 130, minutes=3)
    assert (act.kind, act.price, act.reason) == (MOVE_STOP, 121, "guardian")       # 30 points: holds 70%
    act, = see(late, 160, minutes=4)
    assert (act.price, act.reason) == (142, "guardian")
    act, = see(late, 168, minutes=5)
    assert (act.price, act.reason) == (164, "protected")                           # 1.7 of the way: 10% of D behind
    assert see(late, 164, minutes=6)[0].reason == "protected"
    assert not late.waits_below


def test_a_locked_trade_gets_no_second_chance():
    t = held()
    assert see(t, 121)[0].kind == MOVE_STOP and not t.waits_below
    assert see(t, 110)[0].reason == "guardian" and t.touched is None


def test_the_days_limit_and_the_two_stops():
    t = held(least=D("78.02"))
    assert (t.stop, t.stop_reason, t.watched) == (D("78.05"), "emergency", 85)     # (rounded so the limit holds)
    t = held(least=D(90))
    assert (t.stop, t.stop_reason, t.watched) == (90, "day_limit_stop", None) and see(t, 90)[0].reason == "day_limit_stop"
    assert held(least=D(85)).watched is None and held(least=D(-50)).stop == 70


def test_a_refused_deep_stop_gives_the_second_chance_up():
    for sl, stop, why in ((85, 85, "stop"), (75, 80, "stop_raised")):
        t = held(sl=sl)
        act, = t.first_stop_only()
        assert (act.kind, act.price, act.reason) == (MOVE_STOP, stop, why) and t.first_stop_only() == [] and not t.waits_below
        assert see(t, stop)[0].reason == why
    t = held()
    see(t, 85)
    assert t.first_stop_only() == [] and t.stop == 70                              # touched already: never a sale now
    t = held()
    see(t, 121)
    assert t.first_stop_only() == [] and held(underlying="NIFTY").first_stop_only() == []


def test_nifty_is_left_alone():
    a, b = held(underlying="NIFTY", expiry=TODAY), held(underlying="NIFTY", expiry=TODAY, rules=env(TE_SENSEX_SECOND="off"))
    assert a.stop == b.stop == 85 and a.second is a.watched is None and a.snapshot() == b.snapshot() and "watched" not in a.snapshot()


# ----------------------------------------------------------------------------- against the paper rules, written on their own
def path(rng, entry, n=90):
    """Prices in ticks with calm, runs, falls and gaps."""
    px, out, drift, wide = entry, [], 0, rng.choice([.5, 2.5])
    for i in range(n):
        if rng.random() < .15:
            drift = rng.choice([-3, -1.5, 0, 0, 1.5, 3]) * wide / 2.5
        px = max(1, px + drift + rng.gauss(0, wide) + (rng.choice([-15, 15]) if rng.random() < .03 else 0))
        ltp = round(px * 20) / 20
        out.append((i * 1.1, ltp, round((ltp - rng.choice([0, .1, .5])) * 20) / 20,
                    -1 if rng.random() < .04 else 0))
    return out


def drive(t, prices):
    """(kind of end, minute, last lock level) and every lock move."""
    moves = []
    for minute, ltp, bid, oi in prices:
        for a in see(t, ltp, minutes=minute, bid=bid, oi=oi):
            if a.kind == MOVE_STOP:
                moves.append((minute, a.price, a.reason))
        if t.state != OPEN:
            return t.end_reason, minute, moves, t.touched
    return None, None, moves, t.touched


def test_on_usual_days_it_is_the_paper_rule_to_the_tick():
    rng, ends = random.Random(5), {}
    kind = sx.trade_class(sx.MAIN)
    for _ in range(3000):
        entry = rng.choice([40, 100, 250])
        sl, t1 = entry - rng.choice([8, 15, 25, 35]), entry + rng.choice([10, 25, 50])
        lv, cost, least = CallLevels(D(entry), D(entry), (D(t1), D(t1 + 20)), D(sl)), D(rng.choice([1, 2, 4])), None
        if rng.random() < .3:
            least = D(entry - rng.randint(5, 60))
        old = kind(lv, env(SENSEX_GUARDIAN), T0, expiry=THURSDAY, underlying="SENSEX")
        old.on_quote(Quote(T0, D(entry), D(entry), D(entry)))
        old.bought(D(entry), T0, cost=cost, least_stop=least)
        one_place = old.stop_reason != "day_limit_stop" and old.stop == old.deepest
        new, prices = held(entry=entry, sl=sl, t1=t1, cost=cost, least=least), path(rng, entry)
        a, b = drive(old, prices), drive(new, prices)
        if one_place:                                                              # (no room for two stops: only the name differs)
            continue
        assert a[:3] == b[:3] and (a[3] == b[3] or a[0] == "emergency"), (entry, sl, t1, least)     # (through both at once)
        ends[a[0]] = ends.get(a[0], 0) + 1
    assert min(ends.get(k, 0) for k in ("emergency", "second_back", "second_late", "guardian", "protected", "oi_exit",
                                        "day_limit_stop")) >= 5, ends


def by_hand(entry, sl, t1, cost, prices):
    """The expiry day's rule again in plain floats: (end, minute, touched?)."""
    gap, dist = t1 - entry, entry - sl
    first = sl + (10 if dist >= 30 else 5 if dist > 20 else 0)
    deep, floor, stop, why, peak, since = max(.05, entry - 1.5 * dist), entry + max(2, cost + .05), None, None, entry, None
    down = lambda x: int(x * 20 + 1e-6) / 20
    for minute, ltp, bid, oi in prices:
        if stop is not None:
            if ltp <= stop + 1e-9:
                return why, minute, since is not None
        elif ltp <= deep + 1e-9:
            return "emergency", minute, since is not None
        elif since is None and ltp <= first + 1e-9:
            since = minute
            continue
        elif since is not None and bid >= floor - 1e-9:
            return "second_back", minute, True
        elif since is not None and minute - since >= 40 - 1e-9:
            return "second_late", minute, True
        peak = max(peak, bid)
        if oi < 0 and bid <= entry - min(12, gap) + 1e-9:
            return "oi_exit", minute, since is not None
        gain, now = peak - entry, -1 if stop is None else stop
        if gain >= 1.7 * gap - 1e-9 and peak > floor:
            cand, name = down(max(floor, peak - gap * .1)), "protected"
            if cand > now + 1e-9:
                if min(ltp, bid) <= cand + 1e-9:
                    return "crossed_on_raise", minute, since is not None
                stop, why = cand, name
        elif gain >= 30 - 1e-9:
            cand = math.ceil(max(floor, entry + .7 * gain) * 20 - 1e-6) / 20
            if cand > now + 1e-9 and min(ltp, bid) > cand + 1e-9:
                stop, why = cand, "guardian"
    return None, None, since is not None


def test_on_the_expiry_day_it_is_the_rule_written_a_second_time():
    rng, ends = random.Random(6), {}
    for _ in range(3000):
        entry = rng.choice([40, 100, 250])
        sl, t1, cost = entry - rng.choice([8, 15, 25, 35]), entry + rng.choice([10, 25, 50]), rng.choice([1, 2, 4])
        prices = path(rng, entry)
        t = held(TODAY, entry=entry, sl=sl, t1=t1, cost=cost)
        end, minute, _, touch = drive(t, prices)
        assert (end, minute, touch is not None) == by_hand(entry, sl, t1, cost, prices), (entry, sl, t1, cost)
        ends[end] = ends.get(end, 0) + 1
    assert min(ends.get(k, 0) for k in ("emergency", "second_back", "second_late", "guardian", "protected", "oi_exit")) >= 5, ends


def test_a_restart_at_any_moment_changes_nothing():
    rng = random.Random(7)
    for _ in range(400):
        day = rng.choice([THURSDAY, TODAY])
        prices = path(rng, 100)
        a, b, cut = held(day), held(day), rng.randint(0, 60)
        one, two = drive(a, prices[:cut]), drive(b, prices[:cut])
        assert one == two
        if a.state != OPEN:
            continue
        again = held(day)
        again.restore(b.snapshot())
        assert (again.watched, again.touched, again.stop, again.stop_reason) == (a.watched, a.touched, a.stop, a.stop_reason)
        assert drive(a, prices[cut:]) == drive(again, prices[cut:])
    old = held().snapshot()                                                        # a snapshot from before these rules
    del old["watched"], old["touched"]
    t = held()
    t.restore({**old, "stop": "85", "stop_reason": "stop"})
    assert t.stop == 85 and not t.waits_below and see(t, 85)[0].reason == "stop"


# ============================================================================= the trader and Zerodha
class Account(TwoKite):
    """SENSEX options are on BFO. deepest: Zerodha refuses a stop order below this."""
    deepest = 0

    async def positions(self):
        if self.empty_positions > 0:
            self.empty_positions -= 1
            return {"net": []}
        rows = (await super().positions())["net"]
        for r in rows:
            r["exchange"] = "BFO" if r["tradingsymbol"].startswith("SENSEX") else "NFO"
        return {"net": rows}

    async def place(self, **kw):
        oid = await super().place(**kw)
        if kw["order_type"] == "SL" and float(kw["trigger_price"]) < self.deepest:
            self.orders_[oid].update(status="REJECTED", status_message="too far")
        return oid

    def working(self):
        return [o for o in self.orders_.values() if o["order_type"] == "SL" and o["status"] == "TRIGGER PENDING"]


class Options:
    def __init__(self, expiry):
        self.expiry = expiry

    async def resolve(self, underlying, strike, option_type, expiry, day):
        if underlying == "SENSEX":
            return contract(underlying="SENSEX", strike=strike, option_type=option_type, token=STOKEN + (strike - 79000) // 100,
                            tradingsymbol=f"SENSEX26D24{strike}{option_type}", expiry=self.expiry, exchange="BFO", lot_size=20)
        return contract(strike=strike, tradingsymbol=f"NIFTY25D22{strike}CE", token=TOKEN + strike - 26000, expiry=EXP)


def world(tmp_path, mode, expiry=THURSDAY, rules=LIVE, cash=100000):
    w = base(tmp_path, "paper", rules, cash)
    if mode == "real":
        w.fake = Account()
        w.settings = dataclasses.replace(w.settings, mode="real")
    return again(w, expiry)


def again(w, expiry=None):
    w.expiry = expiry or w.expiry
    w.trader = w.make(_kb(w.fake) if w.fake else None)
    w.trader.instruments, w.trader.oi_signal = Options(w.expiry), lambda *_: 0
    w.trader.index_history.entry = lambda *a: GO
    w.trader.s = dataclasses.replace(w.trader.s, delete_cancels=True, delete_exits=True)
    w.trader.ensure_day(w.now.date())
    return w


async def price(w, px, token=STOKEN, *, secs=1, n=500, spread=1):
    w.now += timedelta(seconds=secs)
    a, b = D(str(px)), D(str(px)) - spread
    q = Quote(w.now, a, b, a, 1000, ((n, b),), ((n, a),))
    w.feed.latest[token] = q
    await w.trader.on_quote(token, q)


async def bought(w, text=SENSEX, mid=1, px=250, token=STOKEN):
    w.post(mid, text)
    await w.poll()
    await price(w, px, token)
    return w.live(mid)


def at_zerodha(w, live):
    """The one working stop order of this trade, in the right place for all that is held."""
    if w.fake:
        o, = [x for x in w.fake.working() if x["tradingsymbol"] == live.contract.tradingsymbol]
        assert o["order_id"] == live.stop_order and o["trigger_price"] == live.trade.stop and o["quantity"] == live.held
        assert o["exchange"] == live.contract.exchange


@MODES
@pytest.mark.parametrize("expiry", [THURSDAY, TODAY])
def test_three_lots_the_deep_stop_at_zerodha_and_back_at_the_buy(tmp_path, mode, expiry):
    w = world(tmp_path, mode, expiry)

    async def go():
        live = await bought(w)
        t, far = live.trade, USUAL_SECOND.far if expiry == THURSDAY else EXPIRY_SECOND.far
        assert live.held == 60 and t.stop == t.entry - far * (t.entry - 216) and t.watched == 226
        at_zerodha(w, live)
        said = w.texts()
        assert any("3 lots (60), fewer if the day's loss limit" in x for x in said)
        assert any("First stop ₹226.00: a touch does not sell" in x and f"has {60 if expiry == THURSDAY else 40} min" in x for x in said)
        placed = len(w.fake.placed) if w.fake else 0
        await price(w, 226)
        assert t.state == OPEN and t.touched == w.now and "the first stop ₹226.00 was touched, no sale yet" in w.texts()[-1]
        assert not w.fake or len(w.fake.placed) == placed
        again(w)                                                                  # a restart in the middle of the wait
        live = w.live()
        assert live.trade.touched == t.touched and live.trade.watched == 226 and live.trade.stop == t.stop
        _reset_timers(w)
        await w.clock(1)
        at_zerodha(w, live)
        await price(w, 240)
        assert live.trade.state == OPEN
        back = float(live.trade.floor) + 1
        await price(w, back)
        assert (live.trade.state, live.trade.end_reason, live.held) == (CLOSED, "second_back", 0)
        assert any("Exit back at the buy after the first stop was touched" in x for x in w.texts())
        assert "back at the buy after" in w.trader.report_text(TODAY)
        assert not w.fake or (not w.fake.working() and w.fake.pos[live.contract.tradingsymbol] == 0)
    run(go())


@MODES
def test_the_wait_ends_at_the_next_price(tmp_path, mode):
    w = world(tmp_path, mode, TODAY)

    async def go():
        live = await bought(w)
        await price(w, 225)
        await price(w, 230, secs=40 * 60 - 1)
        assert live.trade.state == OPEN
        await price(w, 230)
        assert live.trade.end_reason == "second_late" and live.held == 0 and live.net < 0
        assert any("not back at the buy in time" in x for x in w.texts())
    run(go())


def test_zerodhas_own_order_sells_at_the_emergency_stop(tmp_path):
    w = world(tmp_path, "real")

    async def go():
        live = await bought(w)
        await price(w, 225)
        w.fake.trigger_stop(float(live.trade.stop))                               # e.g. this PC was slow
        _reset_timers(w)
        await w.clock(1)
        assert (live.trade.state, live.trade.end_reason, live.held) == (CLOSED, "emergency", 0)
        assert -5000 < live.net < -4000 and any("SENSEX emergency stop triggered" in x for x in w.texts())
    run(go())


@MODES
def test_the_lock_moves_zerodhas_order(tmp_path, mode):
    w = world(tmp_path, mode, TODAY)

    async def go():
        live = await bought(w)
        e = live.trade.entry
        await price(w, float(e) + 21)
        assert live.trade.stop_reason == "emergency"
        await price(w, float(e) + 32)
        assert live.trade.stop_reason == "guardian" and live.trade.stop > e + 20
        at_zerodha(w, live)
        await price(w, float(live.trade.stop))
        assert live.trade.end_reason == "guardian" and live.net > 0
    run(go())


# ----------------------------------------------------------------------------- the teacher deletes the call
@MODES
@pytest.mark.parametrize("px,end", [(240, "teacher_deleted"), (224, "teacher_deleted"), (265, "break_even")])
def test_a_deleted_call_that_we_hold(tmp_path, mode, px, end):
    """Losing, also below the watched first stop: sold at once. In profit: its stop goes to the buy plus costs, for good."""
    w = world(tmp_path, mode)

    async def go():
        live = await bought(w)
        await price(w, px)
        delete(w, 1)
        w.post(2, SENSEX.replace("79000", "79100"))
        await w.poll()
        if px < 250:
            assert live.trade.end_reason == end and live.held == 0
        else:
            assert live.trade.state == OPEN and live.trade.stop_reason == end and live.trade.stop > live.trade.entry
            at_zerodha(w, live)
            await price(w, float(live.trade.stop))
            assert live.trade.end_reason == end and live.trade.touched is None
        assert w.live(2).trade.state == WAITING
        delete(w, 2)
        await w.poll()
        assert w.live(2).trade.state == CANCELLED and w.live(2).bought_qty == 0
    run(go())


# ----------------------------------------------------------------------------- Zerodha refuses the deep stop
def test_refused_at_once(tmp_path):
    w = world(tmp_path, "real")
    w.fake.deepest = 200

    async def go():
        live = await bought(w)
        assert (live.trade.stop, live.trade.stop_reason, live.trade.watched) == (226, "stop_raised", None)
        at_zerodha(w, live)
        note, = [x for x in w.texts() if "no second chance for this trade" in x]
        assert "Bought" in note and "Stop loss (strategy SL) ₹226.00" in note
        await price(w, 226)
        assert live.trade.end_reason == "stop_raised" and live.held == 0
    run(go())


def test_refused_a_moment_later(tmp_path):
    w = world(tmp_path, "real")

    async def go():
        live = await bought(w)
        w.fake.orders_[live.stop_order].update(status="REJECTED", status_message="too far")
        w.fake.deepest = 200
        for _ in range(3):
            _reset_timers(w)
            await w.clock(5)
        assert (live.trade.stop, live.trade.stop_reason) == (226, "stop_raised")
        at_zerodha(w, live)
    run(go())


# ----------------------------------------------------------------------------- the day's limit
@MODES
@pytest.mark.parametrize("day_net,lots", [(0, 3), (-800, 2), (-2300, 1), (-3000, 1), (-4800, 0)])
def test_the_lots_that_fit_the_day(tmp_path, mode, day_net, lots):
    w = world(tmp_path, mode)
    w.trader.book.day_net = D(day_net)

    async def go():
        live = await bought(w)
        assert live.bought_qty == 20 * lots
        if not lots:
            assert live.trade.end_reason == "too_little_left_of_the_day_limit" and any("Skipped" in x for x in w.texts())
            return
        worst = w.trader._net_at(live, live.trade.stop) + day_net
        assert worst > -5000 and w.trader._worst_day() == worst
        at_zerodha(w, live)
    run(go())


@MODES
def test_money_and_offers_make_it_smaller(tmp_path, mode):
    async def go(cash, n, lots):
        folder = tmp_path / f"{cash}-{n}"
        folder.mkdir()
        w = world(folder, mode, cash=cash, rules=dataclasses.replace(LIVE, wallet_part=None))
        if w.fake:
            w.fake.cash = cash
        w.post(1, SENSEX)
        await w.poll()
        await price(w, 250, n=n)
        assert w.live().bought_qty == 20 * lots, (cash, n)
    for case in ((100000, 60, 3), (100000, 59, 2), (100000, 39, 1), (11000, 500, 2), (6000, 500, 1), (3000, 500, 0)):
        run(go(*case))


@MODES
def test_nifty_is_never_made_smaller_or_sold_by_it(tmp_path, mode):
    """NIFTY buys its two lots with its own stop whatever SENSEX risks. When open trades and the day reach the limit
    SENSEX is sold; the NIFTY trade goes on, and the day is not stopped by what is not booked."""
    w = world(tmp_path, mode)

    async def go():
        s = await bought(w)
        n = await bought(w, CALL.replace("SL 80", "SL 75"), 2, 98, TOKEN)
        assert n.held == 130 and n.trade.stop_reason in ("stop", "stop_raised") and n.trade.second is None and s.held == 60
        await price(w, 200)
        assert s.trade.touched and s.trade.state == OPEN
        await w.clock(1)
        assert s.trade.state == OPEN                                              # about -3,300 in all
        await price(w, 82, TOKEN)
        total = w.trader._net_at(s, D(200)) + w.trader._net_at(n, D(82))
        assert total < -5000
        await w.clock(1)
        assert (s.trade.end_reason, s.held) == ("day_loss_limit", 0) and n.trade.state == OPEN and n.held == 130
        assert not w.trader.book.stopped_for_the_day and w.store.get(f"halted_{mode}") is None
        assert any("reached with open trades counted" in x and "goes on by its own stop" in x for x in w.texts())
        said = len(w.texts())
        await w.clock(1)
        assert len(w.texts()) == said                                             # told once
        await price(w, 115, TOKEN)
        assert n.trade.stop > n.trade.entry
        late = await bought(w, SENSEX.replace("79000", "79100"), 3, 250, STOKEN + 1)
        assert late.bought_qty < 60                                               # what is left of the day decides again
    run(go())


@MODES
def test_alone_it_ends_the_day_at_the_limit(tmp_path, mode):
    w = world(tmp_path, mode)

    async def go():
        w.trader.book.day_net = D(-400)
        live = await bought(w)
        await price(w, 230)
        w.trader.book.day_net = D(-4000)
        await price(w, 228)
        await w.clock(1)
        assert live.trade.end_reason == "day_loss_limit" and w.trader.book.stopped_for_the_day
        assert w.store.get(f"halted_{mode}") == f"{TODAY}|5000" or w.store.get(f"halted_{mode}").startswith(TODAY.isoformat())
        assert any("everything open is sold, no new trades today" in x for x in w.texts())
    run(go())


@MODES
def test_a_day_with_nifty_alone_never_meets_the_hard_limit(tmp_path, mode):
    w = world(tmp_path, mode)

    async def go():
        n = await bought(w, CALL, 1, 98, TOKEN)
        w.trader.book.day_net = D(-4000)
        await price(w, 85, TOKEN)
        await w.clock(1)
        assert w.trader._net_at(n, D(84)) - 4000 < -5000 and n.trade.state == OPEN and not w.trader.book.stopped_for_the_day
    run(go())


@pytest.mark.parametrize("seed", range(24))
def test_random_days(tmp_path, seed):
    """Calls on both indices, deletions, refused stops, restarts, prices at any moment: what is held always has one stop
    order in the right place, SENSEX never leaves more to lose than the day allows, nothing is sold short."""
    rng, real = random.Random(2000 + seed), seed % 3 > 0
    w = world(tmp_path, "real" if real else "paper", rng.choice([THURSDAY, TODAY]))
    px = {STOKEN + i: 250. for i in range(4)} | {TOKEN + 100 * i: 98. for i in range(4)}

    async def go():
        n = 0
        for step in range(70):
            act = rng.random()
            if act < .15:
                n += 1
                w.post(n, rng.choice([SENSEX.replace("79000", str(79000 + 100 * rng.randint(0, 3))),
                                      CALL.replace("26000", str(26000 + 100 * rng.randint(0, 3)))]))
                await w.poll()
            elif act < .2 and n:
                delete(w, rng.randint(max(1, n - 2), n))
                await w.poll()
            elif act < .25:
                again(w)
            elif act < .29 and real:
                w.fake.deepest = rng.choice([0, 0, 200])
            elif act < .4:
                _reset_timers(w)
                await w.clock(rng.choice([1, 60, 900]))
            else:
                token = rng.choice(list(px))
                px[token] = max(5, round((px[token] + rng.choice([-1, 1]) * rng.uniform(0, 14 if token < 1000 and token >= STOKEN else 6)) * 20) / 20)
                await price(w, px[token], token)
            open_ = [lv for lv in w.trader.live.values() if lv.trade.state in tr.ACTIVE]
            assert len(open_) <= 2 and all(lv.held >= 0 for lv in w.trader.live.values())
            for lv in open_:
                t = lv.trade
                assert t.state != OPEN or t.second is None or t.watched is None or not t.waits_below or t.stop < t.watched
        _reset_timers(w)
        if real:
            w.fake.deepest = 0
        for _ in range(3):
            _reset_timers(w)
            await w.clock(31)
        for lv in w.trader.live.values():
            if lv.trade.state == OPEN and lv.held:
                at_zerodha(w, lv)
        if real:
            for lv in w.trader.live.values():
                assert w.fake.pos.get(lv.contract.tradingsymbol, 0) == sum(
                    x.held for x in w.trader.live.values() if x.contract.tradingsymbol == lv.contract.tradingsymbol)
    run(go())


# ============================================================================= the evening
@pytest.fixture
def real_day(tmp_path, quiet, monkeypatch):  # noqa: F811
    """SENSEX with real money: down to 71, below the first stop at 80 and above the emergency stop, then back above the buy."""
    monkeypatch.setattr(teacher_trade, "SENSEX_PAPER_FROM", TODAY - timedelta(days=5))
    monkeypatch.setattr(teacher_trade, "SENSEX_REAL_FROM", TODAY)
    real = dc.records
    monkeypatch.setattr(dc, "records", lambda *a: [*(x for x in real(*a) if x[1] != STOKEN or x[0] < at("10:00:28").timestamp() * 1e9), *(
        (int((at("10:00:50") + timedelta(seconds=5 * n)).timestamp()) * 10**9, STOKEN, packet(STOKEN, px))
        for n, px in enumerate((75, 90, 98, 101)))])
    d = dc.load_day(TODAY, *ledgers(tmp_path, posts=POSTS), CH)
    d.strategy = START_II
    return d, archive(tmp_path / "ticks")


def test_the_replay_trades_it_and_both_paper_runs_stay(real_day):
    d, folder = real_day
    res = dc.check_day(d, folder)
    s, = [x["replay"] for x in res["rows"] if x["replay"] and x["replay"]["what"].startswith("SENSEX")]
    main, = res["paper"]["trades"]
    shadow, = res["shadow"]["trades"]
    assert (s["why"], s["lots"], main["why"], shadow["why"]) == ("second_back", 2, "second_back", "stop") and res["trouble"] == []
    assert main["lots"] == 3                                                      # (the real one shares the money with NIFTY)
    assert (s["buy"], s["sell"], s["sold_at"]) == (main["buy"], main["sell"], main["sold_at"])
    assert any(x["what"].startswith("SENSEX") for x in res["beside"]["trades"])
    text = dc.message(res, [])
    assert "🧪 Start_I_Sensex_Expiry on paper (no real money): 1 trade, 1 won" in text
    assert "🧪 SENSEX shadow (Start_I) on paper (no real money): 1 trade, 0 won" in text
    assert f"🧪 Start_III on paper (no real money): {len(res['beside']['trades'])} trades (lots" in text


def test_a_day_on_paper_is_still_checked_as_one(real_day, monkeypatch):
    d, folder = real_day
    monkeypatch.setattr(teacher_trade, "SENSEX_REAL_FROM", TODAY + timedelta(days=1))
    res = dc.check_day(d, folder)
    assert not any((x["replay"] or {}).get("what", "").startswith("SENSEX") for x in res["rows"])
    assert res["paper"]["trades"] and res["shadow"]["trades"]
