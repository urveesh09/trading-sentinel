"""Owner's trade rules (18 Dec 2026): entry band, stop bump, profit lock, target ladder,
peak trail, expiry entry cutoff, one trade per message."""
from datetime import date, datetime, timedelta
from decimal import Decimal as D

import pytest

import teacher_parser as tp
import teacher_trade as tt
from teacher_trade import (BUY, BUYING, CANCEL, CANCELLED, CLOSED, MOVE_STOP, OPEN, SELL, SET_STOP, WAITING,
                           Action, Amount, CallLevels, Quote, TeacherBook, TeacherTrade, TradeRules)

T0 = datetime(2026, 12, 16, 10, 0, tzinfo=tt.IST)        # a Wednesday
TUE = datetime(2026, 12, 15, 10, 0, tzinfo=tt.IST)       # NIFTY expiry
THU = datetime(2026, 12, 17, 10, 0, tzinfo=tt.IST)       # SENSEX expiry
EXP = date(2026, 12, 22)                                  # the options in most tests expire next week
NO_TRAIL = TradeRules(trail=Amount(D(1000)))


def TT(levels, rules, at, expiry=EXP):
    return TeacherTrade(levels, rules, at, expiry=expiry)


def lv(low, high, targets, stop):
    return CallLevels(D(low), D(high), tuple(D(t) for t in targets), D(stop))


def q(minutes, ltp=None, bid=None, ask=None, base=T0):
    f = lambda v: None if v is None else D(str(v))
    return Quote(base + timedelta(minutes=minutes), f(ltp), f(bid), f(ask))


def opened(levels, fill, rules=TradeRules(), base=T0, expiry=EXP):
    t = TT(levels, rules, base, expiry)
    acts = t.on_quote(q(0, ltp=fill, ask=fill, base=base))
    assert acts[0].kind == BUY
    t.bought(D(str(fill)), base)
    return t


# ---------------------------------------------------------------- the stop
@pytest.mark.parametrize("entry,stop,expected", [
    (85, 65, 65),      # gap 20: teacher's SL as is
    (86, 65, 70),      # gap 21: +5
    (94, 65, 70),      # gap 29: +5
    (95, 65, 75),      # gap 30: +10
    (150, 65, 75),     # gap 85: still +10
    (12, 5, 5),        # small premium: untouched
])
def test_initial_stop_bump(entry, stop, expected):
    assert TradeRules().initial_stop(D(entry), D(stop)) == D(expected)


def test_stop_bump_uses_our_buy_price():
    t = opened(lv(95, 95, [110, 125], 74), 95)        # gap 21 -> 79
    assert t.stop == D(79) and t.history[-1] == Action(SET_STOP, D(79), "stop_raised")


# ---------------------------------------------------------------- the entry
def test_band_is_the_called_price_to_plus_5_never_lower():
    t = TT(lv(95, 95, [110], 65), TradeRules(), T0)
    assert (t.band_low, t.band_high) == (D(95), D(100))
    t = TT(lv(115, 120, [130, 150, 180], 70), TradeRules(), T0)
    assert (t.band_low, t.band_high) == (D(115), D(125))


def test_above_the_band_the_call_is_ignored_at_once():
    t = TT(lv(95, 95, [110], 65), TradeRules(), T0)
    assert t.on_quote(q(0, ltp=100, ask="100.05")) == [Action(CANCEL, None, "price_above_band")]
    assert t.state == CANCELLED and t.on_quote(q(1, ltp=97, ask=97)) == []


def test_below_the_called_price_it_waits_then_buys_when_it_rises():
    t = TT(lv(95, 95, [110], 65), TradeRules(), T0)
    assert t.on_quote(q(0, ltp=92, ask="94.95")) == []
    assert t.on_quote(q(3, ltp=96, ask=96)) == [Action(BUY, D(100), "ask 96 inside 95.00-100.00")]
    assert t.state == BUYING


def test_band_never_reaches_the_first_target_or_the_stop():
    t = TT(lv(12, 12, [15, 20, 25, 30], 5), TradeRules(), T0)     # "FROM 12 / 15 20 25 30 / SL 05"
    assert (t.band_low, t.band_high) == (D(12), D(13))
    assert TT(lv(95, 95, [110], 94), TradeRules(), T0).band_low == D(96)


def test_no_room_to_buy_cancels_at_once():
    t = TT(lv(14, 14, [15], 10), TradeRules(), T0)     # T1 - 2 = 13 < 14
    assert t.state == CANCELLED and t.end_reason == "no_room_to_buy"
    assert t.on_quote(q(1, ltp=14, ask=14)) == []


def test_buying_state_ignores_quotes_and_unfilled_returns_to_waiting():
    t = TT(lv(80, 80, [90], 65), TradeRules(), T0)
    t.on_quote(q(0, ltp=80, ask=80))
    assert t.on_quote(q(1, ltp=60, ask=60)) == []            # an order is out: the executor decides
    t.buy_unfilled()
    assert t.state == WAITING
    assert t.on_quote(q(2, ltp=81, ask=81))[0].kind == BUY


@pytest.mark.parametrize("quote,reason", [
    (q(3, ltp=65, ask=65.5), "stop_hit_before_entry"),
    (q(61, ltp=78, ask=78), "entry_wait_over"),
])
def test_entry_given_up(quote, reason):
    t = TT(lv(80, 80, [90], 65), TradeRules(), T0)
    assert t.on_quote(quote) == [Action(CANCEL, None, reason)] and t.state == CANCELLED


def test_no_new_buy_after_15_00():
    late = T0.replace(hour=14, minute=50)
    t = TT(lv(80, 80, [90], 65), TradeRules(), late)
    assert t.on_quote(Quote(late + timedelta(minutes=10), D(80), None, D(80)))[0].reason == "entry_cutoff"


def test_missing_or_zero_prices_never_buy():
    t = TT(lv(80, 80, [90], 65), TradeRules(), T0)
    assert t.on_quote(q(0, ltp=80)) == [] and t.on_quote(q(0, ltp=80, ask=0)) == []
    assert t.state == WAITING


def test_fill_above_the_limit_is_refused():
    t = TT(lv(80, 80, [90], 65), TradeRules(), T0)
    t.on_quote(q(0, ltp=80, ask=80))
    with pytest.raises(ValueError):
        t.bought(D("85.05"), T0)


# ---------------------------------------------------------------- after the buy
def test_profit_lock_after_3_points_keeps_1():
    t = opened(lv(95, 95, [110, 125], 65), 95)               # stop 75 (gap 30)
    assert t.on_quote(q(1, ltp="97.95")) == []
    assert t.on_quote(q(2, ltp=98)) == [Action(MOVE_STOP, D(96), "profit_lock")]
    assert t.on_quote(q(3, ltp=105)) == []                    # armed once; no trail before T1
    assert t.on_quote(q(4, ltp=96)) == [Action(SELL, None, "profit_lock")]


def test_profit_lock_as_share_of_the_way_to_target_1():
    rules = TradeRules(lock_arm=Amount.parse("66%"), lock_keep=Amount.parse("33%"))
    t = opened(lv(95, 95, [110, 125], 65), 95, rules)        # distance 15: arm 104.9, keep 99.95
    assert t.on_quote(q(1, ltp="104.85")) == []
    assert t.on_quote(q(2, ltp=105)) == [Action(MOVE_STOP, D("99.95"), "profit_lock")]


def test_target_ladder_moves_the_stop_to_target_minus_3_and_never_down():
    t = opened(lv(80, 80, [90, 105, 120], 65), 80, NO_TRAIL)
    assert t.stop == D(65)
    assert t.on_quote(q(1, ltp=82)) == []
    assert t.on_quote(q(1, ltp=83)) == [Action(MOVE_STOP, D(81), "profit_lock")]
    assert t.on_quote(q(2, ltp=90)) == [Action(MOVE_STOP, D(87), "target_1")]
    assert t.on_quote(q(3, ltp=95)) == []
    assert t.on_quote(q(4, ltp=106)) == [Action(MOVE_STOP, D(102), "target_2")]
    assert t.on_quote(q(5, ltp=103)) == []                      # below T2 again: stop stays
    assert t.on_quote(q(6, ltp=102)) == [Action(SELL, None, "target_2")]
    t.sold(D("101.5"), T0)
    assert t.state == CLOSED and t.points == D("21.5")


def test_jump_over_two_targets_uses_the_higher():
    t = opened(lv(80, 80, [90, 105, 120], 65), 80, NO_TRAIL)
    assert t.on_quote(q(1, ltp=107)) == [Action(MOVE_STOP, D(102), "target_2")]
    assert t.targets_hit == 2


def test_after_the_first_target_the_stop_trails_the_peak_by_5():
    t = opened(lv(80, 80, [90, 105], 65), 80)
    t.on_quote(q(1, ltp=83))                                     # lock 81
    assert t.on_quote(q(2, ltp=89)) == [] and t.stop == D(81)   # no trail before T1
    assert t.on_quote(q(3, ltp=90)) == [Action(MOVE_STOP, D(87), "target_1")]
    assert t.on_quote(q(4, ltp=96)) == [Action(MOVE_STOP, D(91), "peak_trail")]
    assert t.on_quote(q(5, ltp=94)) == []                        # falling, peak stays 96
    assert t.on_quote(q(6, ltp=91)) == [Action(SELL, None, "peak_trail")]


def test_trail_as_share_of_peak():
    t = opened(lv(80, 80, [90], 65), 80, TradeRules(trail=Amount.parse("10%")))
    t.on_quote(q(1, ltp=90))
    assert t.on_quote(q(2, ltp=110)) == [Action(MOVE_STOP, D(99), "peak_trail")]


def test_still_rising_at_the_end_of_day_sells_at_square_off():
    t = opened(lv(80, 80, [90], 65), 80)
    t.on_quote(q(1, ltp=140))
    assert t.on_quote(Quote(T0.replace(hour=15, minute=15), D(150))) == [Action(SELL, None, "square_off")]


def test_target_lock_below_a_higher_profit_lock_does_not_lower_the_stop():
    rules = TradeRules(lock_arm=Amount.parse("1"), lock_keep=Amount.parse("0.5"), trail=Amount(D(1000)))
    t = opened(lv(98, 98, [100, 130], 70), 98, rules)            # T1-3 = 97 is below entry
    t.on_quote(q(1, ltp=99))                                     # lock -> 98.5
    assert t.stop == D("98.5")
    assert t.on_quote(q(2, ltp=100)) == [] and t.stop == D("98.5")


def test_stop_exit_and_retry():
    t = opened(lv(80, 80, [90], 65), 80)
    assert t.on_quote(q(1, ltp=65)) == [Action(SELL, None, "stop")]
    assert t.on_quote(q(2, ltp=60)) == []                        # selling: no second exit
    t.sell_failed()
    assert t.state == OPEN


def test_lifecycle_misuse_raises():
    t = TT(lv(80, 80, [90], 65), TradeRules(), T0)
    with pytest.raises(RuntimeError):
        t.bought(D(80), T0)
    with pytest.raises(RuntimeError):
        t.sold(D(80), T0)


# ---------------------------------------------------------------- the option's own expiry day, from 14:30
@pytest.mark.parametrize("day", [TUE, THU])
def test_expiry_day_no_new_buys_from_14_30(day):
    start = day.replace(hour=14, minute=20)
    t = TT(lv(80, 80, [90], 65), TradeRules(), start, day.date())
    assert t.on_quote(Quote(start + timedelta(minutes=10), D(80), None, D(80))) == [
        Action(CANCEL, None, "expiry_day_stop")]


def test_expiry_day_open_trade_keeps_profit_lock_after_cutoff():
    start = TUE.replace(hour=13)
    t = opened(lv(80, 80, [90], 65), 80, base=start, expiry=TUE.date())
    assert t.on_quote(Quote(TUE.replace(hour=14, minute=29), D(84))) == [Action(MOVE_STOP, D(81), "profit_lock")]
    assert t.on_quote(Quote(TUE.replace(hour=14, minute=30), D(84))) == []
    assert t.on_quote(Quote(TUE.replace(hour=14, minute=31), D(81))) == [Action(SELL, None, "profit_lock")]


def test_expiry_day_trade_recovering_to_par_keeps_its_stop():
    start = THU.replace(hour=13)
    t = opened(lv(80, 80, [90], 65), 80, base=start, expiry=THU.date())
    at = THU.replace(hour=14, minute=30)
    assert t.on_quote(Quote(at, D(75))) == []
    assert t.on_quote(Quote(at + timedelta(minutes=5), D("79.95"))) == []
    assert t.on_quote(Quote(at + timedelta(minutes=9), D(80))) == []
    assert t.state == OPEN and t.stop == D(65)


@pytest.mark.parametrize("day,cutoff", [(TUE, (14, 30)), (THU, (14, 30)), (T0, (15, 0))])
def test_stretch_entry_cutoff_preserves_trail_and_oi_after_restore(day, cutoff):
    at = day.replace(hour=cutoff[0], minute=cutoff[1])
    expiry = EXP if day == T0 else day.date()
    start = at - timedelta(minutes=1)
    rules = TradeRules(strategy="pinnacle_g_stretch3")
    levels = lv(80, 80, [90], 65)
    waiting = TT(levels, rules, start, expiry)
    reason = "entry_cutoff" if day == T0 else "expiry_day_stop"
    assert waiting.on_quote(Quote(at, D(80), D(79), D(80))) == [Action(CANCEL, None, reason)]
    t = opened(levels, 80, rules, start, expiry)
    snap = t.snapshot()
    assert t.on_quote(Quote(at, D(88), D(88))) == [Action(MOVE_STOP, D(87), "protected")]
    higher = at + timedelta(seconds=1)
    assert t.on_quote(Quote(higher, D(93), D(93))) == [Action(MOVE_STOP, D(92), "protected")]
    assert t.on_quote(Quote(higher + timedelta(seconds=1), D(92), D(92))) == [Action(SELL, None, "protected")]
    restored = TT(levels, rules, start, expiry)
    restored.restore(snap)
    assert restored.on_quote(Quote(at, D(80), D(80))) == []
    assert restored.on_quote(Quote(higher, D(70), D(70)), oi=-1) == [Action(SELL, None, "oi_exit")]


def test_expiry_day_trade_in_loss_still_has_its_stop_and_square_off():
    start = TUE.replace(hour=13)
    t = opened(lv(80, 80, [90], 65), 80, base=start, expiry=TUE.date())
    assert t.on_quote(Quote(TUE.replace(hour=14, minute=40), D(65))) == [Action(SELL, None, "stop")]
    t2 = opened(lv(80, 80, [90], 65), 80, base=start, expiry=TUE.date())
    assert t2.on_quote(Quote(TUE.replace(hour=15, minute=15), D(70))) == [Action(SELL, None, "square_off")]


def test_not_expiry_for_this_option_trades_normally_after_14_30():
    start = TUE.replace(hour=14, minute=35)                  # NIFTY expires today, this SENSEX option on Thursday
    t = TT(lv(80, 80, [90], 65), TradeRules(), start, THU.date())
    assert t.on_quote(Quote(start, D(80), None, D(80)))[0].kind == BUY


def test_holiday_moved_expiry_follows_the_real_date():
    monday = datetime(2026, 12, 21, 14, 30, tzinfo=tt.IST)  # an expiry moved to a Monday
    t = TT(lv(80, 80, [90], 65), TradeRules(), monday - timedelta(minutes=5), monday.date())
    assert t.on_quote(Quote(monday, D(80), None, D(80))) == [Action(CANCEL, None, "expiry_day_stop")]


def test_expiry_must_be_a_date():
    with pytest.raises(ValueError):
        TeacherTrade(lv(80, 80, [90], 65), TradeRules(), T0, expiry=T0)


# ---------------------------------------------------------------- the teacher's exit, after the owner's answer
def test_teacher_exit_sells_a_held_trade_and_cancels_a_waiting_one():
    t = opened(lv(80, 80, [90], 65), 80)
    assert t.teacher_exit() == [Action(SELL, None, "teacher_exit")]
    assert t.teacher_exit() == []                            # the sale is already out
    w = TT(lv(80, 80, [90], 65), TradeRules(), T0)
    assert w.teacher_exit("teacher_cancel") == [Action(CANCEL, None, "teacher_cancel")]


# ---------------------------------------------------------------- near the first target (optional, off by default)
def test_pre_target_trail_is_off_by_default():
    t = opened(lv(95, 95, [110], 65), 95)
    t.on_quote(q(1, ltp=108))
    assert t.stop == D(96)                                   # only the +1 profit lock


def test_pre_target_trail_keeps_most_of_a_near_miss():
    rules = TradeRules(pre_trail_arm=Amount.parse("50%"), pre_trail=Amount.parse("3"))
    t = opened(lv(95, 95, [110], 65), 95, rules)             # arms at 102.5
    t.on_quote(q(1, ltp=98))                                  # +1 lock -> 96
    assert t.on_quote(q(2, ltp=102)) == []
    assert t.on_quote(q(3, ltp="102.5")) == [Action(MOVE_STOP, D("99.5"), "pre_target_trail")]
    assert t.on_quote(q(4, ltp=108)) == [Action(MOVE_STOP, D(105), "pre_target_trail")]
    assert t.on_quote(q(5, ltp=105)) == [Action(SELL, None, "pre_target_trail")]


def test_after_the_first_target_the_owner_trail_takes_over():
    rules = TradeRules(pre_trail_arm=Amount.parse("50%"))
    t = opened(lv(95, 95, [110], 65), 95, rules)
    t.on_quote(q(1, ltp=109))                                 # pre-trail stop 106
    assert t.on_quote(q(2, ltp=111)) == [Action(MOVE_STOP, D(107), "target_1")]
    assert t.on_quote(q(3, ltp=113)) == [Action(MOVE_STOP, D(108), "peak_trail")]   # 113 - 5


# ---------------------------------------------------------------- one trade per message, daily loss limit
def test_book_one_trade_per_message_per_option_and_max_two():
    book = TeacherBook(TradeRules())
    a, why = book.admit(1, "NIFTY 25850 CE", lv(80, 80, [90], 65), T0, expiry=EXP)
    assert a and why is None
    assert book.admit(1, "NIFTY 25850 CE", lv(80, 80, [90], 65), T0, expiry=EXP) == (None, "already_traded")
    assert book.admit(2, "NIFTY 25850 CE", lv(80, 80, [90], 65), T0, expiry=EXP) == (None, "already_in_this_option")
    assert book.admit(3, "SENSEX 82100 PE", lv(290, 290, [310], 250), T0, expiry=EXP)[0]
    assert book.admit(4, "NIFTY 25900 CE", lv(100, 100, [110], 84), T0, expiry=EXP) == (None, "max_open_trades")
    a.on_quote(q(1, ltp=60))                                     # call 1 gives up
    assert book.admit(5, "NIFTY 25850 CE", lv(80, 80, [90], 65), T0, expiry=EXP)[0]   # the option is free again


def _close(trade, buy, sell):
    trade.on_quote(q(0, ltp=buy, ask=buy))
    trade.bought(D(buy), T0)
    trade.on_quote(q(1, ltp=sell))
    trade.sold(D(sell), T0)


def test_daily_loss_limit_stops_new_trades_and_cancels_waiting_ones():
    book = TeacherBook(TradeRules())
    a, _ = book.admit(1, "A", lv(80, 80, [90], 60), T0, expiry=EXP)
    w, _ = book.admit(2, "B", lv(200, 200, [220], 180), T0, expiry=EXP)
    _close(a, 80, 60)
    assert book.record_result(1, "-3000") == [] and not book.stopped_for_the_day
    with pytest.raises(ValueError):
        book.record_result(1, "-3000")                      # once only
    c, _ = book.admit(3, "C", lv(80, 80, [90], 60), T0, expiry=EXP)
    _close(c, 80, 60)
    assert book.record_result(3, "-2000.50") == [(2, [Action(CANCEL, None, "day_loss_limit")])]
    assert book.stopped_for_the_day and w.state == CANCELLED
    assert book.admit(4, "D", lv(80, 80, [90], 60), T0, expiry=EXP) == (None, "day_loss_limit")


def test_result_only_for_a_closed_trade():
    book = TeacherBook(TradeRules())
    book.admit(1, "A", lv(80, 80, [90], 60), T0, expiry=EXP)
    with pytest.raises(ValueError):
        book.record_result(1, "-100")


# ---------------------------------------------------------------- settings and inputs
def test_defaults_are_the_owner_rules():
    r = TradeRules()
    assert (r.lots, r.entry_above, r.max_open, r.target_lock) == (1, D(5), 2, D(3))
    assert (r.lock_arm, r.lock_keep, r.trail) == (Amount(D(3)), Amount(D(1)), Amount(D(5)))
    assert (str(r.entry_cutoff), str(r.square_off), str(r.early_stop)) == ("15:00:00", "15:15:00", "14:30:00")
    assert r.max_day_loss == D(5000) and r.pre_trail_arm is None


def test_rules_from_env():
    env = {"TE_LOTS": "2", "TE_ENTRY_ABOVE": "3", "TE_LOCK_ARM": "10", "TE_LOCK_KEEP": "3", "TE_TRAIL": "8%",
           "TE_ENTRY_WAIT_MIN": "30", "TE_SQUARE_OFF": "15:10", "TE_MAX_OPEN": " ", "TE_TARGET_LOCK": "2.5",
           "TE_EARLY_STOP": "14:00", "TE_MAX_DAY_LOSS": "4000", "TE_PRE_TRAIL_ARM": "50%", "TE_PRE_TRAIL": "4"}
    r = TradeRules.from_env(env.get)
    assert (r.lots, r.entry_above, r.lock_arm, r.lock_keep) == (2, D(3), Amount(D(10)), Amount(D(3)))
    assert r.trail == Amount(D(8), True) and r.max_day_loss == D(4000)
    assert (r.pre_trail_arm, r.pre_trail) == (Amount(D(50), True), Amount(D(4)))
    assert r.entry_wait == timedelta(minutes=30) and r.square_off.hour == 15 and r.max_open == 2
    assert r.target_lock == D("2.5") and r.early_stop.hour == 14
    assert TradeRules.from_env({}.get) == TradeRules(strategy="gsafe_smarter")   # the owner's choice, 19 Dec
    assert TradeRules.from_env({"TE_STRATEGY": "classic"}.get) == TradeRules()
    assert TradeRules.from_env({"TE_PRE_TRAIL_ARM": "off"}.get).pre_trail_arm is None


@pytest.mark.parametrize("env", [
    {"TE_LOTS": "0"}, {"TE_LOTS": "11"}, {"TE_LOTS": "1.5"}, {"TE_LOCK_ARM": "5", "TE_LOCK_KEEP": "5"},
    {"TE_LOCK_ARM": "150%"}, {"TE_ENTRY_ABOVE": "-1"}, {"TE_ENTRY_ABOVE": "nan"}, {"TE_TRAIL": "0"},
    {"TE_SQUARE_OFF": "14:00"}, {"TE_EARLY_STOP": "15:20"}, {"TE_MAX_DAY_LOSS": "0"}, {"TE_PRE_TRAIL": "0"},
])
def test_bad_settings_refuse_to_start(env):
    with pytest.raises(ValueError):
        TradeRules.from_env(env.get)


@pytest.mark.parametrize("args", [
    (80, 80, [], 65), (80, 80, [90], 85), (85, 80, [90], 65), (80, 80, [80], 65), (80, 80, [95, 90], 65),
])
def test_bad_levels_refused(args):
    with pytest.raises(ValueError):
        lv(*args)


def test_levels_from_real_shaped_calls():
    day = date(2026, 12, 15)
    p = tp.parse_message("Buy Nifty 25850 ce @80\nTarget 90,105+\n65", day)
    assert CallLevels.from_parsed(p) == lv(80, 80, [90, 105], 65)
    p = tp.parse_message("#ZEROHERO #17_DEC....\nNIFTY 24250 CE FROM 70//75\nTARGET - 90 100 130\nSL - 50", day)
    assert CallLevels.from_parsed(p) == lv(70, 75, [90, 100, 130], 50)
    with pytest.raises(ValueError):
        CallLevels.from_parsed(tp.parse_message("Buy Nifty 25850 ce @80", day))


def test_naive_times_refused():
    with pytest.raises(ValueError):
        Quote(datetime(2026, 12, 15, 10, 0), D(1))
    with pytest.raises(ValueError):
        TT(lv(80, 80, [90], 65), TradeRules(), datetime(2026, 12, 15, 10, 0))


def test_rules_module_stays_pure():
    src = open(tt.__file__, encoding="utf-8").read()
    for banned in ("import kite", "import httpx", "telethon", "sqlite3", "place_order", "requests"):
        assert banned not in src


# ---------------------------------------------------------------- gsafe_smarter (owner's choice, 19 Dec 2026)
SMART = TradeRules(strategy="gsafe_smarter")
SL = lv(95, 95, [110, 130], 80)          # band 95-100, chase cap min(95 + 15/2, 108) = 102.5


def test_smarter_chases_up_to_halfway_and_waits_above():
    t = TT(SL, SMART, T0)
    assert t.on_quote(q(1, ltp=104, ask=104)) == []                # above the cap: keep waiting
    assert t.state == WAITING and not t.chased
    acts = t.on_quote(q(2, ltp=102, ask=102.5))                    # within the cap: buy up to it
    assert acts == [Action(BUY, D("102.5"), acts[0].reason)] and t.chased and t.band_high == D("102.5")
    t.bought(D("102.5"), T0)
    assert t.state == OPEN


def test_classic_still_ignores_a_price_above_the_band():
    t = TT(SL, TradeRules(), T0)
    assert t.on_quote(q(1, ltp=101, ask=101))[0] == Action(CANCEL, None, "price_above_band")


def test_smarter_oi_exit_only_a_full_distance_down_with_oi_against():
    t2 = opened(SL, 97, SMART)                                      # D = 13: a full D down is a bid of 84
    assert t2.on_quote(q(1, ltp=85, bid=84.05), oi=-1) == []       # not a full D down
    assert t2.on_quote(q(2, ltp=85, bid=84), oi=0) == []           # OI unknown: no exit
    assert t2.on_quote(q(3, ltp=85, bid=84), oi=1) == []           # OI favours: no exit
    assert t2.on_quote(q(4, ltp=85, bid=84), oi=-1) == [Action(SELL, None, "oi_exit")]


def test_smarter_oi_exit_at_exactly_d():
    t = opened(SL, 97, SMART)
    acts = t.on_quote(q(1, ltp=84.5, bid=84), oi=-1)
    assert acts == [Action(SELL, None, "oi_exit")]


def test_smarter_hard_stop_and_no_profit_lock_or_target_lock():
    t = opened(SL, 97, SMART)
    assert t.stop == D(80)
    assert t.on_quote(q(1, ltp=100.5, bid=100.2)) == []            # +3 no longer locks a profit
    assert t.on_quote(q(2, ltp=80, bid=79.5)) == [Action(SELL, None, "stop")]


def test_smarter_protects_from_80_percent_and_trails_10_percent_of_d():
    t = opened(SL, 97, SMART)                                       # D 13: arms at a bid of 97 + 10.4
    t.cost = D("1.5")
    assert t.on_quote(q(1, ltp=107.5, bid=107.35)) == []           # 10.35 < 10.4
    acts = t.on_quote(q(2, ltp=107.6, bid=107.4))                  # armed: max(floor 99, 107.4 - 1.3)
    assert acts == [Action(MOVE_STOP, D("106.10"), "protected")] and t.stop == D("106.10")
    assert t.on_quote(q(3, ltp=107, bid=106.9)) == []              # never lowered
    acts = t.on_quote(q(4, ltp=112, bid=111.9))                    # peak 111.9: 110.6
    assert acts == [Action(MOVE_STOP, D("110.60"), "protected")] and t.targets_hit == 1
    assert t.on_quote(q(5, ltp=110.6, bid=110.5)) == [Action(SELL, None, "protected")]


def test_smarter_floor_uses_costs_and_a_raise_already_crossed_sells():
    t = opened(lv(20, 20, [24], 10), 20, SMART)                    # D 4: arms at 23.2, trail 0.4
    t.cost = D("2.5")                                               # floor 20 + max(2, 2.55) = 22.55
    acts = t.on_quote(q(1, ltp=23.25, bid=23.2))
    assert acts == [Action(MOVE_STOP, D("22.80"), "protected")]
    t2 = opened(lv(20, 20, [24], 10), 20, SMART)
    t2.cost = D(0)
    t2.on_quote(q(1, ltp=23.5, bid=23.5))                           # stop 23.1
    assert t2.on_quote(q(2, ltp=23.0, bid=23.0)) == [Action(SELL, None, "stop")] or t2.stop == D("23.10")
    t3 = opened(lv(20, 20, [24], 10), 20, SMART)
    t3.peak = D("23.5")                                              # the peak was reached between quotes
    assert t3.on_quote(q(1, ltp=23.05, bid=23.0)) == [Action(SELL, None, "crossed_on_raise")]


def test_smarter_snapshot_keeps_chase_cost_and_peak():
    t = TT(SL, SMART, T0)
    t.on_quote(q(1, ltp=102, ask=102))
    t.bought(D(102), T0, cost=D("1.35"))
    t.on_quote(q(2, ltp=104, bid=104))
    back = TT(SL, SMART, T0)
    back.restore(t.snapshot())
    assert (back.band_high, back.chased, back.cost, back.peak) == (D("102.5"), True, D("1.35"), D(104))
    old = dict(t.snapshot())
    for k in ("band_high", "cost", "chased"):
        old.pop(k)
    again = TT(SL, SMART, T0)
    again.restore(old)                                               # saved before 19 Dec: defaults
    assert (again.band_high, again.cost, again.chased) == (D(100), D(0), False)


def test_book_tracks_last_loss_and_the_give_back_point():
    b = TeacherBook(SMART)
    def close(key, net):
        t = TT(SL, SMART, T0)
        b.restore(key, key, t)
        t.state = CLOSED
        b.record_result(key, D(net))
    close("a", 1000)
    assert not b.last_loss and b.peak_net == D(1000) and not b.gave_back
    close("b", 700)                                                 # best 1700
    close("c", -800)                                                # 900 > 850: not yet
    assert b.last_loss and not b.gave_back
    close("d", -50)                                                 # 850 = half of 1700
    assert b.gave_back
    close("e", 2000)                                                # latched for the day
    assert b.gave_back and not b.last_loss


def test_give_back_needs_the_arm():
    b = TeacherBook(SMART)
    t = TT(SL, SMART, T0)
    b.restore("a", "a", t, D(1400))
    t2 = TT(SL, SMART, T0)
    b.restore("b", "b", t2, D(-1400))
    assert not b.gave_back and b.last_loss


@pytest.mark.parametrize("env", [{"TE_STRATEGY": "bold"}, {"TE_SECOND_LOT": "maybe"}, {"TE_GIVEBACK_ARM": "0"}])
def test_bad_strategy_settings_refused(env):
    with pytest.raises(ValueError):
        TradeRules.from_env(env.get)


def test_strategy_settings_from_env():
    r = TradeRules.from_env({"TE_SECOND_LOT": "off", "TE_GIVEBACK_ARM": "2000"}.get)
    assert r.smarter and not r.second_lot and r.giveback_arm == D(2000)


def test_depth_price_and_sized_quote():
    levels = ((50, D(10)), (100, D("10.5")), (0, D(0)), (0, D(0)), (0, D(0)))
    assert tt.depth_price(levels, 50) == D(10)
    assert (tt.depth_price(levels, 130) * 130).quantize(D("0.01")) == D(50 * 10) + D(80) * D("10.5")
    assert tt.depth_price(levels, 151) is None
    full = Quote(T0, D(10), D(10), D(11), 5, levels, ((65, D(11)), (65, D(12))))
    s = tt.sized(full, 130)
    assert s.bid == tt.depth_price(levels, 130) and s.ask == D("11.5") and s.bids == levels
    plain = Quote(T0, D(10), D(10), D(11))
    assert tt.sized(plain, 130) is plain
