"""Start_I_Sensex_NonExpiry_Both (30 Dec 2026), on paper in the evening check: the calls of Start_I_Sensex_NonExpiry_30 as there
(class 1), and the ones it leaves out once they rose 15 and came back 5 (class 2)."""
from datetime import timedelta
from decimal import Decimal as D
from types import SimpleNamespace

import pytest

import teacher_daycheck as dc
import teacher_sensex_rules as sx
import teacher_trader as tr
from teacher_trade import (BUY, BUYING, CANCELLED, CLOSED, MOVE_STOP, OPEN, SELLING, SENSEX_GUARDIAN, SET_STOP, WAITING, CallLevels,
                           Quote, TeacherTrade, TradeRules)
from tests.test_teacher_daycheck import at, packet, quiet  # noqa: F401 (quiet: a fixture)
from tests.test_teacher_sensex_non_expiry import made
from tests.test_teacher_sensex_paper import POSTS, SENSEX, STOKEN, paper  # noqa: F401 (paper: a fixture)
from tests.test_teacher_sensex_rules import held, limited, see
from tests.test_teacher_trader import CALL, CH, EXP, T0, run

NEW, OLD = sx.NON_EXPIRY_BOTH, sx.NON_EXPIRY_30
RULES = sx.rules_for(TradeRules.from_env({"TE_STRATEGY": SENSEX_GUARDIAN}.get))
P = sx.PullbackTrade


def go(t, sec, px, *, bid=None, ask=None, oi=0):
    d = lambda x: None if x is None else D(str(x))
    return t.on_quote(Quote(T0 + timedelta(seconds=sec), d(px), d(px if bid is None else bid), d(px if ask is None else ask)), oi)


def called(entry=100, sl=85, t1=140, sec=0, start=T0):
    """A class 2 call whose price has been noted: the option stood at `entry` when it came."""
    t = P(CallLevels(D(entry), D(entry), (D(t1), D(t1 + 20)), D(sl)), RULES, start, expiry=EXP, underlying="SENSEX")
    assert go(t, sec, entry) == [] and t.history == []
    return t


def bought(price=None, *, cost=1, least=None, **kw):
    """... and bought after the proof: 115, a second later 116, back to 110."""
    t = called(**kw)
    e = int(t.called)
    assert go(t, 60, e + 15) == go(t, 61, e + 16) == go(t, 90, e + 10.55) == [] and t.state == WAITING
    buy, = go(t, 91, e + 10.5)
    assert (buy.kind, buy.price) == (BUY, D(str(e + 11.8))) and t.state == BUYING
    first, = t.bought(D(str(price or e + 10.5)), T0 + timedelta(seconds=91), cost=D(cost), least_stop=least)
    assert first.kind == SET_STOP and first.price == t.stop and t.state == OPEN
    return t


# ============================================================================= the buy
def test_its_numbers():
    assert sx.NAMES[NEW] == "Start_I_Sensex_NonExpiry_Both" and (sx.HOLD[NEW], sx.KEEP[NEW]) == (sx.HOLD[OLD], sx.KEEP[OLD])
    m = lambda n: timedelta(minutes=n)
    assert (P.RISE, P.PROOF, P.BACK, P.PULL) == (15, m(15), 5, m(3)) and f"{P.START:%H:%M}" == "09:45"
    assert (P.NEAR, P.FAR, P.ARM, P.KEPT, P.TARGET, P.LONGEST) == (5, D("0.15"), 25, D("0.3"), 60, m(30)) and dc.JUDGE_CLASS_2 == 25


def test_the_price_of_the_call_is_only_noted():
    t = called()
    assert (t.state, t.called, t.called_at, t.call_stop) == (WAITING, 100, T0, 85)
    assert called(sl=60).call_stop == held(None, sl=60).stop                     # Start_I's own first stop of such a buy


def test_a_price_outside_the_range_is_waited_for_as_always():
    t = P(CallLevels(D(100), D(100), (D(140),), D(85)), RULES, T0, expiry=EXP, underlying="SENSEX")
    assert go(t, 0, 130) == [] and t.called is None and go(t, 5, 104) == [] and t.called == 104
    assert go(P(t.levels, RULES, T0, expiry=EXP, underlying="SENSEX"), 0, 85)[0].reason == "stop_hit_before_entry"


def test_it_needs_a_bid_15_higher_and_a_second_later_the_top():
    t = called()
    assert go(t, 10, 116, bid=114.95) == [] and t.proved_at is None
    go(t, 20, 114, bid=115)
    assert t.proved_at == T0 + timedelta(seconds=20) and go(t, 20.9, 130) == [] and t.top is None
    go(t, 21, 117, bid=118)
    assert (t.top, t.top_at, t.band_high) == (118, T0 + timedelta(seconds=21), D("113.8"))


@pytest.mark.parametrize("sec,state", [(900, WAITING), (900.5, CANCELLED)])
def test_the_rise_has_fifteen_minutes(sec, state):
    t = called()
    go(t, sec, 115)
    assert t.state == state and (state == WAITING or t.end_reason == "no_rise_of_15")
    assert (t.proved_at is None) == (state == CANCELLED)


@pytest.mark.parametrize("sec,state", [(241, BUYING), (241.5, CANCELLED)])
def test_the_way_back_has_three_minutes(sec, state):
    t = called()
    go(t, 60, 115), go(t, 61, 116)
    go(t, sec, 110.5)
    assert t.state == state and (state == BUYING or t.end_reason == "did_not_come_back_5")


def test_never_above_its_limit():
    t = called()
    go(t, 60, 115), go(t, 61, 116)
    assert go(t, 70, 110.5, ask=111.85) == go(t, 71, 110.5, ask=0) == [] and go(t, 72, 110.55, ask=110.6) == [] and t.state == WAITING
    assert go(t, 73, 110.5, ask=111.8)[0].price == D("111.8")


@pytest.mark.parametrize("before", [(), ((60, 115),), ((60, 115), (61, 116))])
def test_the_first_stop_of_the_call_ends_the_wait(before):
    t = called()
    [go(t, *x) for x in before]
    assert go(t, 70, 85.05, ask=200) == [] and go(t, 71, 85)[0].reason == "stop_hit_before_entry" and t.state == CANCELLED


def test_not_before_a_quarter_to_ten_nor_after_three():
    early = called(start=T0 - timedelta(minutes=15, seconds=1))
    assert T0.hour == 10 and early.state == WAITING                              # noted at 10:00 (posted 9:44:59)
    t = P(early.levels, RULES, T0, expiry=EXP, underlying="SENSEX")
    assert go(t, -901, 100)[0].reason == "before_9_45" and t.state == CANCELLED
    assert called(start=T0 - timedelta(minutes=15), sec=-900).state == WAITING
    late = T0.replace(hour=14, minute=59)
    t = called(start=late, sec=(late - T0).total_seconds())
    assert go(t, 5 * 3600, 100)[0].reason == "entry_cutoff"


def test_an_order_that_bought_nothing_may_try_again_in_time():
    t = called()
    go(t, 60, 115), go(t, 61, 116), go(t, 70, 110)
    assert t.state == BUYING and t.buy_unfilled() == [] and go(t, 75, 109)[0].kind == BUY


# ============================================================================= held
@pytest.mark.parametrize("kw,price,stop", [
    ({}, 110.5, "93.90"), (dict(sl=97), 101, "96"), (dict(entry=300, sl=290, t1=400), 311, "290"), (dict(entry=300, sl=200, t1=400), 311, "264.35")])
def test_its_first_stop(kw, price, stop):
    """The call's, at least 5 under the buy, at most 15% of it."""
    t = bought(price, **kw)
    assert (t.stop, t.stop_reason) == (D(stop), "stop")
    assert see(t, t.stop + D("0.05"), minutes=2) == [] and see(t, t.stop, minutes=3)[0].reason == "stop" and t.state == SELLING


def test_the_days_limit_may_hold_the_stop_up():
    t = bought(least=D("100.02"))
    assert (t.stop, t.stop_reason) == (D("100.05"), "day_limit_stop")
    assert bought(least=D(50)).stop_reason == "stop" and bought(least=D(120)).stop == D("110.45")      # (always below the buy)


def test_from_25_up_it_keeps_30_percent_of_the_best_gain():
    t = bought(110)
    assert see(t, 134.95, minutes=2) == [] and t.stop == D("93.50")
    move, = see(t, 135, minutes=3)
    assert (move.kind, move.price, move.reason) == (MOVE_STOP, D("117.50"), "kept_30")
    assert see(t, 118, minutes=4) == [] and see(t, 150, minutes=5)[0].price == 122 and see(t, 122.05, minutes=6) == []
    assert t.stop == 122 and see(t, 123, bid=122, minutes=7)[0].reason == "kept_30"


def test_the_bid_counts_and_not_the_last_price():
    t = bought(110)
    assert see(t, 140, bid=134, minutes=2) == [] and t.stop == D("93.50")
    assert see(t, 117, bid=136, minutes=3)[0].reason == "kept_30"                # the last price is already below the new stop


def test_never_below_the_buy_and_its_costs():
    t = bought(110, cost=9)
    assert see(t, 135, minutes=2)[0].price == D("119.05")


def test_it_is_sold_60_above_or_after_thirty_minutes():
    assert see(bought(110), 169.95, minutes=2)[0].kind == MOVE_STOP and see(bought(110), 170, minutes=2)[0].reason == "rose_60"
    t = bought(110)
    assert see(t, 111, minutes=31.5) == [] and see(t, 111, minutes=31.52)[0].reason == "thirty_minutes"       # bought at 1:31


def test_open_interest_does_not_sell_and_a_missing_price_waits():
    t = bought(110)
    assert see(t, 94, minutes=2, oi=-1) == [] and go(t, 130, None) == [] and go(t, 131, 100, bid=0) == [] and t.state == OPEN
    assert t.on_quote(Quote(T0.replace(hour=15, minute=15), None, None, None))[0].reason == "square_off"


def test_a_deleted_call_is_sold_or_held_above_the_buy():
    t = bought(110)
    t.orphan = True
    assert see(t, 109, minutes=2)[0].reason == "teacher_deleted"
    t = bought(110)
    t.orphan = True
    assert see(t, 120, minutes=2)[0].reason == "break_even" and t.stop > 110 and see(t, 135, minutes=3)[0].price == D("117.50")


# ============================================================================= class 1 is NonExpiry_30
@pytest.mark.parametrize("path", [(85.05, 85, 71, 102), (110, 120, 180, 150, 120), (120, 119, 119, 119), (70,)])
def test_class_1_is_the_thirty_minute_run(path):
    a, b = held(NEW), held(OLD)
    for n, px in enumerate(path):
        assert [(i.kind, i.price, i.reason) for i in see(a, px, minutes=12 * n)] == [(i.kind, i.price, i.reason) for i in see(b, px, minutes=12 * n)]


# ============================================================================= slots and lots
def book():
    b = sx.TwoClassBook(RULES.for_day(T0.date()))
    b.rules = SimpleNamespace(**{**{k: getattr(b.rules, k) for k in ("max_open", "max_day_loss", "giveback_arm", "giveback_keep")},
                                 "takes": lambda *a: True})
    return b


def test_a_class_2_call_takes_a_slot_only_when_it_buys(monkeypatch):
    b, lv = book(), CallLevels(D(100), D(100), (D(140),), D(85))
    monkeypatch.setattr("teacher_trade.TeacherTrade", lambda levels, rules, *a, **k: TeacherTrade(levels, RULES, *a, **k))
    monkeypatch.setattr(sx, "PullbackTrade", lambda levels, rules, *a, **k: P(levels, RULES, *a, **k))
    b.second = {"x", "y", "z"}
    add = lambda key, option: b.admit(key, option, lv, T0, expiry=EXP, underlying="SENSEX")
    (x, _), (y, _), (z, _) = add("x", "X"), add("y", "Y"), add("z", "A")
    assert all(type(t) is P for t in (x, y, z)) and not b.trades
    a, _ = add("a", "A")                                                         # class 1: as always
    assert type(a) is TeacherTrade and list(b.trades) == ["a"]
    assert b.take_slot("z", "A", z) == "already_in_this_option" and b.take_slot("x", "X", x) is None
    assert b.take_slot("y", "Y", y) == "max_open_trades" and list(b.trades) == ["a", "x"] and add("b", "B") == (None, "max_open_trades")
    x.state = CLOSED
    assert b.take_slot("y", "Y", y) is None and b.take_slot("y", "Y", y) is None         # (its own place does not count against it)
    b.halt()
    b.second.add("w")
    assert add("w", "W") == (None, "day_loss_limit")


def second_lots(x, price, qty=40, entry=300, sl=200):
    t = called(entry=entry, sl=sl, t1=2 * entry)
    live = SimpleNamespace(contract=SimpleNamespace(underlying="SENSEX", lot_size=20, exchange="BFO"), levels=t.levels, trade=t)
    return x._lots_in_day_limit(live, None, qty, D(price))


def test_its_lots_fit_the_days_limit_at_its_own_stop_or_nothing_is_bought():
    n = lambda booked: second_lots(limited(booked, name=NEW), 310)               # 46.50 to its stop: 930 a lot, and costs
    assert [n(b) for b in (0, -2850, -3000, -3800, -4000)] == [2, 2, 1, 1, 0]


def test_one_lot_for_the_first_of_the_day_then_two():
    x, t = limited(0, name=NEW), called()
    live = SimpleNamespace(contract=SimpleNamespace(underlying="SENSEX"), trade=t)
    other = lambda trade, qty=20, day=T0.date(): SimpleNamespace(trade=trade, bought_qty=qty, day=day)
    ask = lambda *lives: (x.__dict__.update(live={n: v for n, v in enumerate((live, *lives))}), x._even_lots(live, None, D(100))[0])[1]
    live.bought_qty, live.day = 0, T0.date()
    assert ask() == ask(other(held(NEW))) == ask(other(P(t.levels, RULES, T0, expiry=EXP), 0)) == 1
    assert ask(other(bought())) == 2 and ask(other(bought(), day=T0.date() - timedelta(days=1))) == 1
    live.trade = held(NEW)
    assert ask(other(bought())) == 3                                             # class 1
    assert x.oi_signal(SimpleNamespace(trade=t), T0) == 1


def test_a_fresh_call_never_takes_the_place_of_one_of_the_other_class(monkeypatch):
    async def yes(self, *a):
        return True
    monkeypatch.setattr(tr.Trader, "_replace_with_fresh", yes)
    x, c = limited(0, name=NEW), SimpleNamespace(tradingsymbol="X")
    waiting = lambda trade, option="X": {"w": SimpleNamespace(trade=trade, contract=SimpleNamespace(tradingsymbol=option))}
    first = TeacherTrade(called().levels, RULES, T0, expiry=EXP, underlying="SENSEX")
    ask = lambda call, lives: (x.__dict__.update(live=lives, book=SimpleNamespace(second={"two"})), run(x._replace_with_fresh(call, c, None, T0)))[1]
    assert ask("one", waiting(first)) and not ask("two", waiting(first)) and not ask("one", waiting(called())) and not ask("two", waiting(called()))
    assert ask("one", waiting(called(), "Y")) and ask("one", {})


# ============================================================================= the evening check
OTHER = SENSEX.replace("PE", "CE").replace("79000", "79300")                     # (no prices: it only makes the next one class 2)
PROOF = (("10:00:30", 95), ("10:01:00", 111), ("10:01:01", 112), ("10:01:30", 106), ("10:03:00", 135))


def after(monkeypatch, prices, **kw):
    """The SENSEX option's recorded prices from the call on."""
    real = dc.records
    mine = [(int(at(t).timestamp()) * 10**9, STOKEN, packet(STOKEN, px, **kw)) for t, px in prices]
    monkeypatch.setattr(dc, "records", lambda *a: sorted(
        [*(x for x in real(*a) if x[1] != STOKEN or x[0] < at("10:00:03").timestamp() * 1e9), *mine], key=lambda x: x[0]))


def test_a_class_2_call_is_bought_on_its_way_back_and_told(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    after(monkeypatch, (*PROOF, ("10:04:00", 113), ("10:05:00", 90)))
    d, folder = made(tmp_path, ((1, "new", CALL, None), (2, "new", OTHER, None), (3, "new", SENSEX, None)))
    res = dc.check_day(d, folder)
    p = res["non_expiry_both"]
    a, = p["trades"]
    assert p["rule"] == NEW and p["trouble"] == [] and not res["non_expiry_30"]["trades"] and not res["non_expiry"]["trades"]
    assert (a["class"], a["lots"], D(a["buy"]), D(a["sell"]), a["why"]) == (2, 1, 106, 113, "kept_30") and a["bought_at"][11:19] == "10:01:30"
    text, net = dc.message(res, [{**res, "day": "2026-12-17", "rows": []}]), D(a["net"])
    assert f"🧪 Start_I_Sensex_NonExpiry_Both on paper (no real money): 1 trade, 1 won, {tr.money(net)}." in text
    assert f"• SENSEX 79000 PE 24 Dec, 1 lot (class 2): {tr.money(net)}." in text
    assert f"Class 2 so far: 2 of 25 buys, 2 won, {tr.money(2 * net)}." in text and text.count("(class 2)") == 1
    assert "Start_I_Sensex_NonExpiry_30's rules on the same days: ₹0" in text.replace("+", "")


def test_neither_the_index_nor_open_interest_is_asked(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    """Start_I refuses a buy when the index ran without open interest. Class 2 does not ask, class 1 still does."""
    no = SimpleNamespace(skip=True, single=False, reason="index ran without OI")
    real = tr.Trader.__init__

    def refusing(self, *a, **k):
        real(self, *a, **k)
        ask = self.index_history.entry
        self.index_history.entry = lambda u, side, when, oi, early: no if oi <= 0 else ask(u, side, when, oi, early)
    monkeypatch.setattr(tr.Trader, "__init__", refusing)
    after(monkeypatch, PROOF)
    [(tmp_path / x).mkdir() for x in "ab"]
    bought_in = lambda x, posts: dc.sensex_run(*made(tmp_path / x, posts), NEW)["trades"]
    assert len(bought_in("a", ((1, "new", CALL, None), (2, "new", OTHER, None), (3, "new", SENSEX, None)))) == 1 and not bought_in("b", POSTS)


def test_a_class_2_call_that_does_not_prove_itself_is_not_bought(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    after(monkeypatch, (("10:00:30", 95), ("10:05:00", 104), ("10:16:00", 112)))
    p = dc.check_day(*made(tmp_path, ((2, "new", OTHER, None), (3, "new", SENSEX, None))))["non_expiry_both"]
    assert not p["trades"] and p["not_bought"][f"{CH}:3"] == "no_rise_of_15" and p["trouble"] == []


def test_no_slot_no_buy(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    after(monkeypatch, PROOF)
    monkeypatch.setattr(sx.TwoClassBook, "take_slot", lambda *a: "max_open_trades")
    p = dc.check_day(*made(tmp_path, ((2, "new", OTHER, None), (3, "new", SENSEX, None))))["non_expiry_both"]
    assert not p["trades"] and p["not_bought"][f"{CH}:3"] == "max_open_trades" and p["trouble"] == []


def test_a_buy_that_got_nothing_gives_the_slot_back_and_tries_again(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    after(monkeypatch, (*PROOF[:3], ("10:01:30", 106), ("10:01:31", 106), ("10:01:36", 105), ("10:03:00", 85)))
    real, take, seen = tr.PaperBroker.buy, sx.TwoClassBook.take_slot, []

    async def nothing_first(self, c, *a):
        seen.append(c.tradingsymbol)
        return tr.Fill() if len([s for s in seen if s[:6] == "SENSEX"]) == 1 else await real(self, c, *a)

    def look(self, *a):
        slots.append(list(self.trades))
        return take(self, *a)
    slots = []
    d, folder = made(tmp_path, ((2, "new", OTHER, None), (3, "new", SENSEX, None)))
    monkeypatch.setattr(tr.PaperBroker, "buy", nothing_first)
    monkeypatch.setattr(sx.TwoClassBook, "take_slot", look)
    p = dc.sensex_run(d, folder, NEW)
    a, = p["trades"]
    assert D(a["buy"]) == 105 and p["trouble"] == [] and len(slots) >= 2
    assert all(f"{CH}:3" not in trades for trades in slots)


def test_the_other_runs_and_class_1_are_as_they_were(tmp_path, quiet, paper):  # noqa: F811
    res = dc.check_day(*made(tmp_path, POSTS))
    a, b = res["non_expiry_both"], res["non_expiry_30"]
    assert a["trades"] == b["trades"] and a["trades"][0]["lots"] == 3 and a["net"] == b["net"] and "class" not in a["trades"][0]
    assert "Class 2 so far: 0 of 25 buys, 0 won" in dc.message(res, [])


def test_not_on_a_sensex_expiry_day(tmp_path, quiet, paper):  # noqa: F811
    d, folder = made(tmp_path, ((1, "new", CALL, None), (2, "new", SENSEX.replace("24 DEC", "21 DEC"), None)), expiry="2026-12-21")
    res = dc.check_day(d, folder)
    assert "non_expiry_both" not in res and "NonExpiry" not in dc.message(res, []) and "Class 2" not in dc.message(res, [])


def test_a_failure_costs_only_its_own_run(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    real = dc.replay

    async def broken(*a, sensex=None, **k):
        if sensex == NEW:
            raise RuntimeError("x")
        return await real(*a, sensex=sensex, **k)
    monkeypatch.setattr(dc, "replay", broken)
    res = dc.check_day(*made(tmp_path, POSTS))
    assert res["non_expiry_both"] == {"failed": "RuntimeError", "rule": NEW} and res["non_expiry_30"]["trades"] and res["paper"]["trades"]
    assert "🧪 Start_I_Sensex_NonExpiry_Both on paper: today's result could not be made (RuntimeError)." in dc.message(res, [])
