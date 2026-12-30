"""SENSEX on its option's expiry day by profit steps (TE_SENSEX_STEPS, 30 December 2026): near calls and far ones, the steps,
no open interest exit, a loss limit of their own, and the two rules against big losses (one lot on late calls with a far stop, out at
the buy after a deep fall). NIFTY, SENSEX on other days and the paper runs stay as they were."""
import dataclasses
import json
import random
import sqlite3
from datetime import timedelta
from decimal import Decimal as D
from types import SimpleNamespace

import pytest

import teacher_sensex_rules as sx
import teacher_trade
import teacher_trader as tr
from teacher_broker import Fill
from teacher_trade import (CANCELLED, CLOSED, EXPIRY_SECOND, EXPIRY_STEPS, FELL, MOVE_STOP, OPEN, SENSEX_GUARDIAN, SENSEX_REAL_FROM,
                           START_II, START_III, STRATEGIES, TOUCHED, USUAL_SECOND, WAITING, CallLevels, Quote, TeacherBook, TeacherTrade)
from tests.test_teacher_day_terms import MODES
from tests.test_teacher_deleted_call import delete
from tests.test_teacher_sensex_live import (SENSEX, STOKEN, THURSDAY, TODAY, again, at_zerodha, bought, env, held, path, price,
                                            see, world)
from tests.test_teacher_trader import (CALL, T0, TOKEN, _never_more_sell_orders_than_held,  # noqa: F401 (a fixture)
                                       _reset_timers, run)

LIVE, OLD = env(), env(TE_SENSEX_STEPS="off")
FAR = "BUY SENSEX 79000 PE 24 DEC @100 TARGET 125/150 SL 85"          # T1 is 25% above the price
WIDE = "BUY SENSEX 79000 PE 24 DEC @250 TARGET 300/340 SL 200"          # its first stop is 210: 40 away
OTHER = SENSEX.replace("79000", "79100")
trade = lambda **kw: held(TODAY, **{"rules": LIVE, "entry": 250, "sl": 216, "t1": 300, **kw})


def day(tmp_path, mode, **kw):
    return world(tmp_path, mode, TODAY, **{"rules": LIVE, **kw})


# ============================================================================= the setting
def test_who_has_it_and_its_numbers():
    assert dataclasses.astuple(EXPIRY_STEPS) == (D("0.2"), ((25, D("0.2")), (50, D("0.5")), (100, D("0.8"))), 3, 1, 3, 28, 30, 3500)
    for name in (START_II, START_III):
        assert env(name).sensex_steps and not env(name, TE_SENSEX_STEPS="off").sensex_steps
        assert not env(name, TE_SENSEX_SECOND="off").sensex_steps
        assert dataclasses.replace(env(name), sensex_steps=False, sensex_five=False) == env(name, TE_SENSEX_STEPS="off")      # nothing else changes
        assert not sx.rules_for(env(name)).sensex_steps                                                    # the paper runs
        with pytest.raises(ValueError):
            env(name, TE_SENSEX_SECOND="off", TE_SENSEX_STEPS="on")
    for name in set(STRATEGIES) - {START_II, START_III}:
        assert not env(name).sensex_steps
    for bad in (dict(near=D(0)), dict(near=D(1)), dict(steps=()), dict(steps=((D(50), D("0.5")), (D(25), D("0.6")))),
                dict(steps=((D(25), D("0.5")), (D(50), D("0.5")))), dict(steps=((D(0), D("0.5")),)), dict(steps=((D(25), D(0)),)),
                dict(steps=((D(25), D(1)),)), dict(near_lots=0), dict(far_lots=0), dict(day_limit=D(0)), dict(late_after=-1), dict(far_stop=D(0)), dict(fell=D(0))):
        with pytest.raises(ValueError):
            dataclasses.replace(EXPIRY_STEPS, **bad)


def test_only_sensex_on_the_expiry_day():
    lv = CallLevels(D(250), D(250), (D(300),), D(216))
    of = lambda rules, expiry, u="SENSEX": TeacherTrade(lv, rules, T0, expiry=expiry, underlying=u)
    assert of(LIVE, TODAY).expiry_steps is EXPIRY_STEPS and of(LIVE, TODAY).near is None
    for t in (of(LIVE, THURSDAY), of(LIVE, TODAY, "NIFTY"), of(OLD, TODAY), of(env(SENSEX_GUARDIAN), TODAY)):
        second = t.second
        t.choose(D(250))
        assert t.expiry_steps is None and t.near is None and t.second is second and "near" not in t.snapshot()
    assert of(LIVE, THURSDAY).second is USUAL_SECOND


def test_what_it_says_about_itself():
    say = tr.sensex_terms(LIVE, SENSEX_REAL_FROM, "SENSEX at most {}")
    assert say.startswith(", SENSEX by Start_I_Sensex_Expiry: real money only on its expiry day (Thursday), on paper on all others (SENSEX at "
                          "most 3 when T1 is at most 20% above the price, else 1; profit steps +25 keeps 20%, +50 keeps 50%, +100 keeps 80%")
    assert ("; 1 lot after more than 3 SENSEX calls that day when the stop is over 28 points away; once 30 points down sold back at the buy "
            "price; own loss limit ₹3,500") in say and "later profit lock" not in say
    assert "(profit steps on its expiry day)" in tr.sensex_terms(env(TE_SENSEX_PAPER="off"), SENSEX_REAL_FROM, "SENSEX at most {}")


# ============================================================================= the trade by itself
@pytest.mark.parametrize("entry,t1,near", [(250, 300, True), (250, D("300.05"), False), (100, 110, True), (100, 121, False), (249.95, 300, False)])
def test_near_or_far_by_the_price_paid(entry, t1, near):
    t = trade(entry=entry, t1=t1, sl=float(entry) - 20)
    assert t.near is near and (t.second is None) == near and t.waits_below != near


def test_a_near_call_is_sold_at_its_first_stop():
    t = trade()
    assert (t.stop, t.stop_reason, t.watched) == (226, "stop_raised", None)
    assert see(t, "226.05") == []
    act, = see(t, 226, minutes=2)
    assert act.reason == "stop_raised" and t.touched is None


def test_the_steps():
    t = trade()
    assert see(t, "274.95") == [] and t.stop == 226
    for n, (px, stop) in enumerate(((275, 255), (290, 258), ("299.95", "259.95"), (300, 275), (340, 295), ("349.95", "299.95"), (350, 330), (450, 410)), 2):
        act, = see(t, px, minutes=n)
        assert (act.kind, act.price, act.reason) == (MOVE_STOP, D(str(stop)), "profit_step"), px
        assert see(t, float(stop) + .05, minutes=n + .5) == [] and t.stop == D(str(stop))      # it never falls
    assert see(t, 410, minutes=20)[0].reason == "profit_step" and t.state != OPEN


def test_the_bid_counts_and_a_step_never_sells_below_the_costs():
    t = trade(entry=30, sl=20, t1=36, cost=8)
    assert see(t, 60, bid=54) == [] and t.stop == 20                               # 24 points at the bid
    act, = see(t, 56, minutes=2)
    assert act.price == D("38.05") == t.floor                                      # 20% would be 35.20
    a = trade()
    assert see(a, 274, bid=275)[0].price == 255 and see(a, 256, bid=251, minutes=2) == []       # sold by the last price only
    jump = trade()
    assert see(jump, 270, bid=350)[0].reason == "crossed_on_raise"                 # already below where the stop would go


@pytest.mark.parametrize("t1", [300, 320])
def test_open_interest_never_sells(t1):
    t, old = trade(t1=t1, sl=200), trade(t1=t1, sl=200, rules=OLD)
    assert see(t, 230, oi=-1) == [] and see(old, 230, oi=-1)[0].reason == "oi_exit"


def test_a_far_call_has_the_second_chance_and_the_later_lock():
    t = trade(entry=100, sl=85, t1=140)
    assert t.near is False and t.second is EXPIRY_SECOND and (t.stop, t.stop_reason, t.watched) == (D("77.5"), "emergency", 85)
    assert see(t, 85, minutes=2)[0].kind == TOUCHED and see(t, 102, minutes=4)[0].reason == "second_back"
    t = trade(entry=100, sl=85, t1=140)
    assert see(t, 126) == [] and t.stop == D("77.5")                               # no step at 25
    act, = see(t, 130, minutes=2)
    assert (act.price, act.reason) == (121, "guardian") and see(t, 168, minutes=3)[0].reason == "protected"


def test_once_far_down_it_is_sold_back_at_the_buy():
    t = trade(sl=200)                                                              # its first stop is 210
    assert t.stop == 210 and see(t, "220.05") == [] and not t.fell
    act, = see(t, 220, minutes=2)
    assert (act.kind, act.price, act.reason) == (TOUCHED, None, FELL) and t.fell and t.state == OPEN and t.stop == 210
    assert see(t, 215, minutes=3) == [] and see(t, "249.95", minutes=4) == [] and see(t, 251, bid="249.95", minutes=5) == []
    act, = see(t, 250, minutes=6)
    assert (act.kind, act.reason) == ("SELL", "back_from_fall")
    t = trade(sl=200)
    see(t, 218)
    assert see(t, 290, minutes=2)[0].reason == "back_from_fall"                    # (over the first step at once: sold, no new stop)
    t = trade(sl=200)
    see(t, 218)
    assert see(t, 210, minutes=2)[0].reason == "stop_raised"                       # or at its stop
    assert see(trade(sl=200), 205)[0].reason == "stop_raised"                      # through both at once


def test_the_bid_tells_the_fall_but_a_hole_in_the_order_book_does_not():
    t = trade(sl=200)
    assert see(t, 262, bid=200) == see(t, "250.05", bid=200) == [] and not t.fell and see(t, 262, minutes=2) == [] and t.state == OPEN
    assert see(t, 215, bid=None, minutes=3)[0].reason == FELL
    t = trade(sl=200)
    assert t.on_quote(Quote(T0 + timedelta(minutes=1), D(215), None, D(216))) == [] and not t.fell      # no bid at all
    assert see(t, 240, bid=220)[0].reason == FELL


def test_a_fall_before_a_gain_only_and_never_on_the_others():
    t = trade(sl=200)
    see(t, 276)
    assert t.stop == D("255.2") and see(t, 255, minutes=2)[0].reason == "profit_step"      # it cannot fall far any more
    far = trade(entry=100, sl=40, t1=140)
    assert see(far, 65) == [] and see(far, 101, minutes=2) == [] and not far.fell          # a far call
    for t in (trade(sl=200, rules=OLD), held(THURSDAY, rules=LIVE, entry=250, sl=200, t1=300), held(TODAY, underlying="NIFTY", entry=250, sl=200, t1=300)):
        see(t, 219)
        assert not t.fell and "fell" not in t.snapshot() and all(a.reason != "back_from_fall" for a in see(t, 250, minutes=2))


def test_a_fall_is_forgotten_by_a_new_fill_only():
    t = trade(sl=200)
    see(t, 219)
    new = twin(t)
    assert new.fell and new.snapshot() == t.snapshot() and see(new, 250, minutes=3)[0].reason == "back_from_fall"
    assert not twin(t, drop=("fell",)).fell                                        # saved before this rule
    new.sold(D(250), T0)
    new.late_fill(D(240), T0, cost=D(1))
    assert not new.fell and see(new, 241, minutes=4) == []


def test_a_sale_that_failed_is_tried_again_at_the_buy():
    t = trade(sl=200)
    see(t, 219)
    assert see(t, 250, minutes=2)[0].reason == "back_from_fall"
    t.sell_failed()
    assert see(t, 248, minutes=3) == [] and see(t, 251, minutes=4)[0].reason == "back_from_fall"


def near_by_hand(entry, sl, cost, prices):
    """The near call again in plain floats: (end, minute)."""
    fell = False
    dist = entry - sl
    stop, why, peak = sl + (10 if dist >= 30 else 5 if dist > 20 else 0), "stop" if dist <= 20 else "stop_raised", entry
    for minute, ltp, bid, _ in prices:
        if ltp <= stop + 1e-9:
            return why, minute
        peak = max(peak, bid)
        if fell and bid >= entry:
            return "back_from_fall", minute
        if not fell and bid <= entry - 30 and ltp <= entry:
            fell = True
            continue
        gain = peak - entry
        keep = .8 if gain >= 100 - 1e-9 else .5 if gain >= 50 - 1e-9 else .2 if gain >= 25 - 1e-9 else None
        if keep:
            cand = int(max(entry + max(2, cost + .05), entry + keep * gain) * 20 + 1e-6) / 20
            if cand > stop + 1e-9:
                if min(ltp, bid) <= cand + 1e-9:
                    return "crossed_on_raise", minute
                stop, why = cand, "profit_step"
    return None, None


def test_it_is_the_rule_written_a_second_time():
    rng, ends = random.Random(11), {}
    for _ in range(3000):
        entry = rng.choice([100, 250, 400])
        sl, t1, cost = entry - rng.choice([8, 15, 25, 35, 50, 70]), entry + entry * rng.choice([4, 10, 20]) // 100, rng.choice([1, 2, 4])
        prices, t, end = path(rng, entry), trade(entry=entry, sl=sl, t1=t1, cost=cost), (None, None)
        prices = [(m, ltp - 60 if rng.random() < .2 and ltp > entry + 24 else ltp, bid, oi) for m, ltp, bid, oi in prices]     # an old last price
        for minute, ltp, bid, oi in prices:
            see(t, ltp, bid=bid, minutes=minute, oi=oi)
            if t.state != OPEN:
                end = t.end_reason, minute
                break
        assert t.near and end == near_by_hand(entry, sl, cost, prices), (entry, sl, t1, cost)
        ends[end[0]] = ends.get(end[0], 0) + 1
    assert min(ends.get(k, 0) for k in ("stop", "stop_raised", "profit_step", "crossed_on_raise", "back_from_fall")) >= 5, ends


# ----------------------------------------------------------------------------- restarts
def twin(t, rules=LIVE, drop=()):
    new = TeacherTrade(t.levels, rules, T0, expiry=TODAY, underlying="SENSEX")
    new.restore({k: v for k, v in json.loads(json.dumps(t.snapshot())).items() if k not in drop})
    return new


def test_a_restart_keeps_its_kind():
    for t in (trade(), trade(entry=100, sl=85, t1=140)):
        new = twin(t)
        assert new.near is t.near and new.second is t.second and new.expiry_steps is EXPIRY_STEPS and new.snapshot() == t.snapshot()
    waiting = TeacherTrade(trade().levels, LIVE, T0, expiry=TODAY, underlying="SENSEX")
    assert twin(waiting).near is None and twin(waiting, drop=("near",)).expiry_steps is EXPIRY_STEPS


def test_a_trade_bought_by_the_old_rules_ends_by_them():
    old = trade(rules=OLD)
    new = twin(old)                                                                # saved before the change: no "near" in it
    assert "near" not in old.snapshot() and new.expiry_steps is None and new.second is EXPIRY_SECOND and new.watched == 226
    assert see(new, 226)[0].kind == TOUCHED and see(new, 276, minutes=2)[0].reason == "second_back"
    back = twin(trade(), rules=OLD)                                                # the switch turned off meanwhile
    assert back.state == OPEN and back.stop == 226 and see(back, 226)[0].reason == "stop_raised"


def test_a_buy_found_later_gets_its_kind_from_its_price():
    for price_, near in ((250, True), (240, False)):
        t = TeacherTrade(CallLevels(D(250), D(250), (D(300),), D(216)), LIVE, T0, expiry=TODAY, underlying="SENSEX")
        t.late_fill(D(price_), T0, cost=D(1))
        assert t.near is near and (t.watched is None) == near


# ============================================================================= the day's book
def test_the_book_stops_sensex_alone():
    b, lv = TeacherBook(LIVE), CallLevels(D(250), D(250), (D(300),), D(216))
    add = lambda k, u="SENSEX", expiry=TODAY: b.admit(k, k, lv, T0, expiry=expiry, underlying=u)

    def closed(k, net, u="SENSEX"):
        t, _ = add(k, u)
        t.state = CLOSED
        return b.record_result(k, net)
    closed("n1", -4000, "NIFTY")
    assert b.steps_net() == 0 and not b.steps_halted                               # NIFTY's losses are not SENSEX's
    closed("s0", 500)
    closed("s1", D("-3999.99"))
    assert b.steps_net() == D("-3499.99") and not b.steps_halted and b.halted      # (the whole day is over by then)
    b.halted = False
    n, _ = add("n2", "NIFTY")
    s, _ = add("s2")
    b.reopen("s1", D("-3999.99"))
    assert b.steps_net() == 500
    b.trades["s1"][1].state = CLOSED
    b.day_net = D(0)
    assert [(k, a[0].reason) for k, a in b.record_result("s1", -4000)] == [("s2", "sensex_loss_limit")]
    assert b.steps_halted and not b.halted and (n.state, s.state) == (WAITING, CANCELLED)
    assert (b.over_for(n), b.over_for(s)) == (None, "sensex_loss_limit")
    assert add("s3") == (None, "sensex_loss_limit") and add("s4", expiry=THURSDAY)[1] is None
    b.trades["s4"][1].stop_waiting("x")
    assert b.replace("n2", "s5", "s5", lv, T0, expiry=TODAY, reason="r", underlying="SENSEX") == (None, "sensex_loss_limit")
    assert n.state == WAITING and b.replace("n2", "n3", "n3", lv, T0, expiry=TODAY, reason="r", underlying="NIFTY")[1] is None
    b.halt()
    assert b.over_for(n) == b.over_for(s) == "day_loss_limit"


def test_with_the_setting_off_there_is_no_such_limit():
    b = TeacherBook(OLD)
    t, _ = b.admit("a", "a", CallLevels(D(250), D(250), (D(300),), D(216)), T0, expiry=TODAY, underlying="SENSEX")
    t.state = CLOSED
    b.record_result("a", -4000)
    assert b.steps_net() == 0 and not b.steps_halted and b.over_for(t) is None


# ============================================================================= the trader, paper and real
@MODES
def test_a_near_call_from_the_buy_to_the_steps(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        live = await bought(w)
        t, e = live.trade, live.trade.entry
        assert t.near and live.held == 60 and t.stop == 226
        at_zerodha(w, live)
        said = w.texts()
        assert any("3 lots (60) if T1 is at most 20% above the price, else 1; up to 5 if today's SENSEX profit pays for them; "
                   "fewer if the day's loss limit" in x for x in said)
        assert any("Profit steps: from +25 keeps 20%, from +50 keeps 50%, from +100 keeps 80%" in x and "a touch does not sell" not in x
                   for x in said)
        await price(w, float(e) + 53)                                              # (the bid is 1 lower)
        assert t.stop_reason == "profit_step" and t.stop == tr.to_tick(e + 26, D("0.05"))
        at_zerodha(w, live)
        again(w)                                                                   # a restart
        live = w.live()
        assert live.trade.near and live.trade.stop == t.stop
        await price(w, float(e) + 103)
        assert live.trade.stop == tr.to_tick(e + D("81.6"), D("0.05"))
        _reset_timers(w)
        await w.clock(1)
        at_zerodha(w, live)
        await price(w, float(live.trade.stop))
        assert (live.trade.end_reason, live.held) == ("profit_step", 0) and live.net > 4000
        assert any("Exit profit step triggered" in x for x in w.texts()) and "(profit step)" in w.trader.report_text(TODAY)
        assert not w.fake or not w.fake.working()
    run(go())


@MODES
def test_a_far_call_is_one_lot(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        live = await bought(w, FAR, 1, 100)
        assert live.trade.near is False and live.held == 20 and live.trade.waits_below
        at_zerodha(w, live)
        assert any("(1 lot: T1 is more than 20% above the price)" in x for x in w.texts())
        assert not any("Profit steps" in x for x in w.texts())
    run(go())


@pytest.mark.parametrize("env_,lots", [({"TE_SENSEX_LOTS": "2"}, 2), ({"TE_SENSEX_LOTS": "1"}, 1), ({"TE_SECOND_LOT": "off"}, 1), ({}, 3)])
def test_the_other_lot_settings_still_hold(tmp_path, env_, lots):
    w = day(tmp_path, "paper", rules=env(**env_))

    async def go():
        live = await bought(w)
        assert live.held == 20 * lots and live.trade.near and live.trade.stop == 226
    run(go())


def test_the_price_of_the_order_decides_the_kind(tmp_path):
    """Real: the checks take time. The first price made it far, the one just before the order near, or the other way round."""
    for n, (first, last, lots, near) in enumerate(((249, 250, 60, True), (250, 249, 20, False))):
        (tmp_path / str(n)).mkdir()
        w = day(tmp_path / str(n), "real", rules=env(TE_ENTRY_ABOVE="5"))
        real = w.trader.broker.funds

        async def funds(c):
            q = Quote(w.now, D(last), D(last) - 1, D(last), 1000, ((500, D(last) - 1),), ((500, D(last)),))
            w.feed.latest[STOKEN] = q
            return await real(c)
        w.trader.broker.funds = funds

        async def go():
            live = await bought(w, SENSEX.replace("@250", "@248-250"), 1, first)
            assert live.trade.near is near and live.held == lots
        run(go())


# ----------------------------------------------------------------------------- the two rules against big losses
def earlier(w, n, first=1, text="BUY SENSEX 79300 PE 24 DEC @250 TARGET 251/252 SL 216"):
    """n calls before, none of them bought: no room to the first target."""
    for i in range(n):
        w.post(first + i, text)


@MODES
@pytest.mark.parametrize("before,text,lots", [(3, WIDE, 3), (4, WIDE, 1), (9, WIDE, 1), (4, SENSEX, 3), (4, WIDE.replace("SL 200", "SL 212"), 3),
                                              (4, WIDE.replace("SL 200", "SL 211"), 1)])
def test_a_late_call_with_a_far_stop_is_one_lot(tmp_path, mode, before, text, lots):
    w = day(tmp_path, mode)

    async def go():
        earlier(w, before)
        live = await bought(w, text, 20)
        assert live.trade.near and live.held == 20 * lots and live.before == before
        at_zerodha(w, live)
        why = "(1 lot: a late call (more than 3 SENSEX calls before it) with its stop more than 28 points away)"
        assert any(why in x for x in w.texts()) == (lots == 1)
        assert any("above the price and the stop at most 28 points away, else 1; up to 5" in x for x in w.texts()) == (before > 3)
    run(go())


def test_which_calls_count_as_earlier(tmp_path):
    w = day(tmp_path, "paper")

    async def go():
        earlier(w, 2)
        earlier(w, 5, 3, CALL.replace("26000", "26300").replace("TARGET", "target"))       # NIFTY
        w.post(8, "good morning, sensex looks weak")
        earlier(w, 1, 9)
        await w.poll()
        delete(w, 9)                                                               # deleted, but he had posted it
        w.post(20, WIDE)
        await w.poll()
        earlier(w, 5, 21)                                                          # these come after it
        await w.poll()
        live = w.live(20)
        assert live.before == 3 and not w.trader._late(live)
        live.before = None                                                         # (as after a restart)
        assert not w.trader._late(live) and live.before == 3
        w.live(20).before = 4
        assert w.trader._late(live)
    run(go())


@MODES
def test_a_restart_counts_them_again(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        earlier(w, 4)
        w.post(20, WIDE)
        await w.poll()
        again(w)
        assert w.live(20).before is None
        await price(w, 250)
        assert w.live(20).held == 20 and w.live(20).before == 4
    run(go())


def test_a_corrected_call_keeps_its_place_in_the_day(tmp_path):
    w = day(tmp_path, "paper")

    async def go():
        earlier(w, 4)
        w.post(20, WIDE)
        await w.poll()
        live = w.live(20)
        live.call_id, live.before = live.call_id + "/c", None
        assert w.trader._late(live) and live.before == 4
    run(go())


def test_when_the_calls_cannot_be_counted_it_is_one_lot(tmp_path, monkeypatch):
    for n, (text, held_) in enumerate(((WIDE, 20), (SENSEX, 60))):
        (tmp_path / str(n)).mkdir()
        w = day(tmp_path / str(n), "paper")

        def broken(day):
            raise sqlite3.OperationalError("database is locked")

        async def go():
            w.trader.ledger.day_calls = broken
            live = await bought(w, text)
            assert live.held == held_ and live.before is None
        run(go())


def test_the_price_of_the_order_decides_whether_the_stop_is_far(tmp_path):
    """Real: the checks take time. The stop is 26 points away at the first price and 30 at the one before the order, or the other way round."""
    for n, (first, last, lots) in enumerate(((246, 250, 20), (250, 246, 60))):
        (tmp_path / str(n)).mkdir()
        w = day(tmp_path / str(n), "real", rules=env(TE_ENTRY_ABOVE="5"))
        real = w.trader.broker.funds

        async def funds(c):
            w.feed.latest[STOKEN] = Quote(w.now, D(last), D(last) - 1, D(last), 1000, ((500, D(last) - 1),), ((500, D(last)),))
            return await real(c)
        w.trader.broker.funds = funds

        async def go():
            earlier(w, 4)
            live = await bought(w, "BUY SENSEX 79000 PE 24 DEC @245-250 TARGET 290/340 SL 210", 20, first)
            assert live.trade.near and live.held == lots
        run(go())


@MODES
def test_back_at_the_buy_after_a_deep_fall(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        live = await bought(w, WIDE)
        e = live.trade.entry
        assert live.held == 60 and live.trade.stop == 210
        await price(w, float(e) - 32)                                              # (the bid is 1 lower)
        assert live.trade.fell and live.trade.state == OPEN
        await price(w, float(e) - 34)
        told = [x for x in w.texts() if "30 points under the buy price" in x]
        assert len(told) == 1 and "sold as soon as it is back there, or at its stop ₹210.00" in told[0]
        at_zerodha(w, live)
        again(w)                                                                   # a restart
        live = w.live()
        assert live.trade.fell
        await price(w, float(e) + .5)
        assert live.trade.state == OPEN                                            # the bid is not there yet
        _reset_timers(w)
        await w.clock(1)
        at_zerodha(w, live)
        await price(w, float(e) + 1)
        assert (live.trade.end_reason, live.held) == ("back_from_fall", 0) and -600 < live.net < 0
        assert any("Exit back at the buy price after a fall of 30 points" in x for x in w.texts())
        assert "back at the buy price after a fall of 30 points" in w.trader.report_text(TODAY)
        assert not w.fake or not w.fake.working()
    run(go())


# ----------------------------------------------------------------------------- the two loss limits
def booked(w, net):
    """A closed trade of these rules earlier today with this result."""
    t = trade()
    t.state = CLOSED
    w.trader.book.trades["earlier"] = ("X", t)
    w.trader.book.record_result("earlier", D(net))


@MODES
def test_fewer_lots_when_its_own_limit_leaves_less(tmp_path, mode):
    for n, (net, lots) in enumerate(((0, 60), (-1900, 40), (-2600, 20), (-3300, 0))):
        (tmp_path / str(n)).mkdir()
        w = day(tmp_path / str(n), mode)

        async def go():
            booked(w, net)
            live = await bought(w)
            assert live.bought_qty == lots, net
            if lots:
                assert w.trader._worst_day() > -3500 and w.trader._day_room(live)[1:] == (3500, "SENSEX")
            else:
                assert live.trade.end_reason == "too_little_left_of_the_day_limit"
                assert any("only ₹200.00 is left of today's ₹3,500.00 SENSEX loss limit" in x for x in w.texts())
            nifty = await bought(w, CALL, 2, 98, TOKEN)
            assert nifty.held == 130                                               # NIFTY does not see that limit
        run(go())


@MODES
def test_the_whole_days_limit_still_holds_for_it(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        w.trader.book.day_net = D(-4200)                                           # lost by NIFTY
        live = await bought(w)
        assert live.held == 20 and w.trader._day_room(live) == (800, 5000, "")
        w.trader.book.day_net = D(-4900)
        assert (await bought(w, OTHER, 2, 250, STOKEN + 1)).bought_qty == 0
        assert any("left of today's ₹5,000.00 loss limit" in x for x in w.texts())
    run(go())


@MODES
def test_an_open_trade_counts_at_its_stop_in_its_own_limit(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        booked(w, -700)
        first = await bought(w)
        assert first.held == 60
        second = await bought(w, OTHER, 2, 250, STOKEN + 1)
        lost = -w.trader._net_at(first, first.trade.stop)
        assert 0 < second.held < 60 and w.trader._day_room(second)[0] == 2800 - lost
        assert w.trader._worst_day() > -3500
        await price(w, 320)                                                        # the first one is safe now
        assert w.trader._day_room(second)[0] == 2800
    run(go())


@MODES
def test_at_its_limit_sensex_stops_and_nifty_goes_on(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        booked(w, -2200)
        live = await bought(w)
        assert live.held == 40
        w.post(2, OTHER)
        await w.poll()
        waiting = w.live(2)
        assert waiting.trade.state == WAITING
        await price(w, 190)                                                        # far through its stop
        assert live.trade.state == CLOSED and w.trader.book.steps_halted and not w.trader.book.stopped_for_the_day
        assert waiting.trade.end_reason == "sensex_loss_limit"
        assert sum("SENSEX loss limit ₹3,500.00 reached: no new SENSEX trades today. NIFTY goes on." in x for x in w.texts()) == 1
        assert any("Entry watch cancelled: today's SENSEX loss limit of ₹3,500.00 is reached" in x for x in w.texts())
        w.post(3, SENSEX.replace("79000", "79200"))
        await w.poll()
        assert f"{live.call_id.split(':')[0]}:3" not in w.trader.live
        assert any("not traded: today's SENSEX loss limit of ₹3,500.00 is reached" in x for x in w.texts())
        n = await bought(w, CALL, 4, 98, TOKEN)
        assert n.held == 130 and w.store.get(f"halted_{mode}") is None
    run(go())


@MODES
def test_a_restart_knows_the_limit_was_reached(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        live = await bought(w)
        await price(w, 180)
        assert live.net < -3500 and w.trader.book.steps_halted
        again(w)
        assert w.trader.book.steps_halted and w.trader.book.steps_net() == live.net and not w.trader.book.stopped_for_the_day
    run(go())


@MODES
def test_open_trades_at_the_limit_are_sold_even_if_no_stop_was_met(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        n = await bought(w, CALL, 1, 98, TOKEN)
        live = await bought(w, SENSEX, 2)
        await price(w, 230)
        booked(w, -2300)
        await w.clock(1)
        assert live.trade.state == CLOSED and live.trade.end_reason == "sensex_loss_limit"
        assert n.trade.state == OPEN and n.held == 130 and not w.trader.book.stopped_for_the_day and w.trader.book.steps_halted
        assert sum("SENSEX loss limit ₹3,500.00 reached with open trades counted" in x and "NIFTY goes on" in x for x in w.texts()) == 1
        assert any("Exit today's SENSEX loss limit reached with open trades counted" in x for x in w.texts())
        assert "(SENSEX loss limit)" in w.trader.report_text(TODAY)
        said = len(w.texts())
        await w.clock(1)
        assert len(w.texts()) == said
    run(go())


@MODES
def test_both_limits_at_once_tell_and_sell_once(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        live = await bought(w)
        await price(w, 230)
        booked(w, -3000)
        w.trader.book.day_net = D(-4500)
        await w.clock(1)
        await w.clock(1)
        assert live.trade.state == CLOSED and w.trader.book.stopped_for_the_day
        assert sum("is sold" in x for x in w.texts()) == 1
        assert not w.fake or sum(o["side"] == "SELL" and o["order_type"] != "SL" for o in w.fake.placed) == 1
    run(go())


@MODES
def test_a_buy_under_way_does_not_slip_past_the_limit(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        w.post(1, SENSEX)
        await w.poll()
        w.trader.book.steps_halted = True
        await price(w, 250)
        assert w.live().trade.end_reason == "sensex_loss_limit" and not w.live().bought_qty
        assert w.trader._day_mark() != (*w.trader._day_mark()[:-1], False)
    run(go())


# ============================================================================= random days
@pytest.mark.parametrize("seed", range(20))
def test_random_days(tmp_path, seed):
    """Calls on both indices, restarts, prices at any moment: the stop order is where the trade has it, a near trade never waits
    below its stop, SENSEX never leaves more to lose than its own limit and the day's, nothing is sold short."""
    rng, real = random.Random(4000 + seed), seed % 3 > 0
    w = day(tmp_path, "real" if real else "paper")
    px = {STOKEN + i: 250. for i in range(4)} | {TOKEN + 100 * i: 98. for i in range(4)}

    async def go():
        n = 0
        for _ in range(70):
            act = rng.random()
            if act < .2:
                n += 1
                w.post(n, rng.choice([rng.choice([SENSEX, WIDE]).replace("79000", str(79000 + 100 * rng.randint(0, 3))),
                                      CALL.replace("26000", str(26000 + 100 * rng.randint(0, 3)))]))
                await w.poll()
            elif act < .27:
                again(w)
            elif act < .37:
                _reset_timers(w)
                await w.clock(rng.choice([1, 60, 900]))
            else:
                token = rng.choice(list(px))
                px[token] = max(5, round((px[token] + rng.choice([-1, 1]) * rng.uniform(0, 14 if STOKEN <= token < STOKEN + 4 else 6)) * 20) / 20)
                before = {lv.call_id: lv.bought_qty for lv in w.trader.live.values()}
                await price(w, px[token], token)
                for lv in w.trader.live.values():
                    if lv.bought_qty and not before.get(lv.call_id) and lv.trade.expiry_steps and lv.held:      # just bought
                        assert w.trader.book.steps_net() + sum(min(D(0), w.trader._net_at(x, x.trade.stop))
                                                               for x in w.trader._steps_open()) >= -3500
                        late = sum(x["what"].startswith("SENSEX") and x["message_id"] < int(lv.call_id.split(":")[1])
                                   for x in w.ledger.day_calls(TODAY)) > 3
                        careful = late and lv.trade.entry - lv.trade.rules.initial_stop(lv.trade.entry, lv.trade.levels.stop) > 28
                        assert lv.held <= (60 if lv.trade.near and not careful else 20)
            for lv in w.trader.live.values():
                t = lv.trade
                if t.state == OPEN and t.near:
                    assert not t.waits_below and t.touched is None and t.second is None
                    assert t.stop >= t.rules.initial_stop(t.entry, t.levels.stop) - D("0.05")
        for _ in range(3):
            _reset_timers(w)
            await w.clock(31)
        for lv in w.trader.live.values():
            if lv.trade.state == OPEN and lv.held:
                at_zerodha(w, lv)
    run(go())


# ============================================================================= rare moments
def test_a_later_win_does_not_reopen_the_day_for_sensex(tmp_path):
    w = day(tmp_path, "paper")
    booked(w, -3600)
    t = trade()
    t.state = CLOSED
    w.trader.book.trades["later"] = ("Y", t)
    w.trader.book.record_result("later", D(3000))
    assert w.trader.book.steps_net() == -600 and w.trader.book.steps_halted and w.trader.book.over_for(t) == "sensex_loss_limit"


def test_more_lots_never_buy_a_closer_stop(tmp_path):
    """T1 is only 10 away: one lot may have a stop that close, three lots with 24 points to the first stop may not."""
    w = day(tmp_path, "paper")

    async def go():
        booked(w, -1900)
        live = await bought(w, "BUY SENSEX 79000 PE 24 DEC @250 TARGET 260/340 SL 216")
        assert live.held == 40 and live.trade.stop == 226
    run(go())


def test_the_hard_stop_ends_sensex_even_before_the_sale_is_booked(tmp_path, monkeypatch):
    w = day(tmp_path, "paper")

    async def go():
        await bought(w)
        w.post(2, OTHER)
        await w.poll()
        await price(w, 230)
        booked(w, -2300)

        async def later(call_id, reason):
            assert reason == "sensex_loss_limit"
        monkeypatch.setattr(w.trader, "exit_trade", later)
        await w.clock(1)
        assert w.trader.book.steps_halted and w.live(2).trade.end_reason == "sensex_loss_limit"
    run(go())


@MODES
def test_the_limit_is_told_once(tmp_path, mode):
    w = day(tmp_path, mode)

    async def go():
        first, second = await bought(w), await bought(w, OTHER, 2, 250, STOKEN + 1)
        await price(w, 180)
        assert first.trade.state == CLOSED and second.trade.state == OPEN and w.trader.book.steps_halted
        await price(w, 310, STOKEN + 1)
        await price(w, 270, STOKEN + 1)
        assert second.trade.state == CLOSED and second.net > 0 and not w.trader.book.stopped_for_the_day
        assert sum("no new SENSEX trades today" in x for x in w.texts()) == 1
    run(go())


def test_a_waiting_call_is_ended_after_a_restart_for_the_right_reason(tmp_path):
    w = day(tmp_path, "paper")

    async def go():
        w.post(1, SENSEX)
        w.post(2, OTHER)
        await w.poll()
        w.store.save("paper", w.live(2))
        await price(w, 250)
        await price(w, 180)
        t = w.live(2).trade
        assert t.end_reason == "sensex_loss_limit"
        t.state, t.end_reason = WAITING, None                                      # the restart came before this was saved
        w.store.save("paper", w.live(2))
        again(w)
        assert w.live(2).trade.end_reason == "sensex_loss_limit"
        note, = [x for x, _ in w.trader.notices if "Checked after restart" in x]
        assert "SENSEX loss limit" in note
    run(go())


@pytest.mark.parametrize("over", [True, False])
def test_a_buy_with_an_unclear_end_after_the_limit(tmp_path, over):
    """Real: nothing had filled, so the call ends; or it filled after all, and what was bought is sold again."""
    w = day(tmp_path, "real")

    async def go():
        w.post(1, SENSEX)
        await w.poll()
        live = w.live()
        live.trade.state, live.needs_recovery, live.unclear_tag = teacher_trade.BUYING, True, None
        w.trader.book.steps_halted = over

        async def nothing(*a):
            return Fill()
        w.trader.broker.recover_buy = nothing
        await w.trader.recover(live)
        assert (live.trade.state, live.trade.end_reason) == ((CANCELLED, "sensex_loss_limit") if over else (WAITING, None))

        w.post(2, OTHER)
        await w.poll()
        if over:
            assert f"{live.call_id.rsplit(':', 1)[0]}:2" not in w.trader.live
        late = live if not over else None
        if late is None:
            live.trade.state, live.trade.end_reason = WAITING, None
        await w.trader._absorb(live, SimpleNamespace(bought=Fill(60, D(15000), 0, 1, ["b1"]), sold=Fill(), outside=Fill()))
        assert live.trade.near and live.held == 60 and (live.retry_exit == "late_fill") == over
    run(go())
