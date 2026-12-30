"""SENSEX with real money only when the option expires on the day of the call (the owner's choice of 29 December 2026, night):
every other SENSEX call is on paper, takes no slot and leaves NIFTY as if it were not there. Paper and real mode."""
import dataclasses
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal as D

import pytest

import teacher_daycheck as dc
import teacher_trade
import teacher_trader as tr
from teacher_trade import (CANCELLED, EXPIRY_SECOND, GUARDIANS, OPEN, SENSEX_EXPIRY_ONLY_FROM, SENSEX_GUARDIAN, SENSEX_PAPER_FROM,
                           SENSEX_REAL_FROM, START_II, START_III, STRATEGIES, WAITING, CallLevels, TeacherBook, TradeRules)
from tests.test_teacher_day_terms import MODES, world
from tests.test_teacher_daycheck import ledgers, quiet  # noqa: F401 (quiet: a fixture)
from tests.test_teacher_sensex_paper import GO, POSTS, STOKEN, archive, price, waiting_buy
from tests.test_teacher_trader import (CALL, CH, EXP, T0, TOKEN, _never_more_sell_orders_than_held,  # noqa: F401
                                       contract, run)

env = lambda name=START_II, **kw: TradeRules.from_env({"TE_STRATEGY": name, **kw}.get)
TODAY, LATER = T0.date(), date(2026, 12, 24)
SAY = "SENSEX is on paper only except on its expiry day (Start_I_Sensex_Expiry), no real order"


def call(expiry="21 DEC ", strike=79000):
    return f"BUY SENSEX {strike} PE {expiry}@95 TARGET 110/130 SL 80"


@pytest.fixture
def rules(monkeypatch):
    """The test world's day is one with the new rule."""
    monkeypatch.setattr(teacher_trade, "SENSEX_PAPER_FROM", TODAY - timedelta(days=5))
    monkeypatch.setattr(teacher_trade, "SENSEX_REAL_FROM", TODAY - timedelta(days=1))
    monkeypatch.setattr(teacher_trade, "SENSEX_EXPIRY_ONLY_FROM", TODAY)
    return env()


class Options:
    """SENSEX options of today and of the 24th; nearest: the expiry a call without a date gets."""
    def __init__(self, nearest=TODAY):
        self.nearest = nearest

    async def resolve(self, underlying, strike, option_type, expiry, day):
        if underlying == "SENSEX":
            expiry = expiry or self.nearest
            return contract(underlying="SENSEX", strike=strike, option_type=option_type, token=STOKEN + strike - 79000 + expiry.day - 21,
                            tradingsymbol=f"SENSEX26D{expiry.day}{strike}{option_type}", expiry=expiry)
        return contract(strike=strike, tradingsymbol=f"NIFTY25D22{strike}CE", token=TOKEN + strike - 26000, expiry=expiry or EXP)


def ready(tmp_path, mode, rules, nearest=TODAY, name="w"):
    w = world(tmp_path, mode, rules=rules, name=name)
    w.trader.instruments = Options(nearest)
    w.trader.oi_signal = lambda *_: 1
    w.trader.index_history.entry = lambda *a: GO
    return w


# ============================================================================= the setting
def test_which_calls_are_real_on_which_day():
    assert SENSEX_EXPIRY_ONLY_FROM == SENSEX_REAL_FROM == date(2026, 12, 30)
    for name in (START_II, START_III):
        for i in range(-30, 400):
            day = SENSEX_REAL_FROM + timedelta(days=i)
            r = env(name).for_day(day)
            assert r.takes("NIFTY") and r.takes("NIFTY", True)
            assert r.takes("SENSEX", True) == (i >= 0 or day < SENSEX_PAPER_FROM)
            assert r.takes("SENSEX") == r.takes("SENSEX", False) == (day < SENSEX_PAPER_FROM)
            on, off = env(name, TE_SENSEX_PAPER="on").for_day(day), env(name, TE_SENSEX_PAPER="off").for_day(day)
            assert off.takes("SENSEX") and off.takes("SENSEX", True)
            assert on.takes("SENSEX", True) == on.takes("SENSEX") == (day < SENSEX_PAPER_FROM)
            if i >= 0:                                               # nothing else changes
                assert r.expiry_only == ("SENSEX",) and dataclasses.replace(r, expiry_only=()) == env(name)
    for name in set(STRATEGIES) - {START_II, START_III}:
        r = env(name).for_day(SENSEX_REAL_FROM)
        assert r.expiry_only == () and r.sensex_expiry_from is None
        assert r.takes("SENSEX", True) == r.takes("SENSEX") == (name not in GUARDIANS)
    assert not env(SENSEX_GUARDIAN).for_day(SENSEX_REAL_FROM).takes("SENSEX", True)
    off = env(TE_SENSEX_SECOND="off").for_day(date(2027, 3, 4))       # without the second chance always on paper, as before
    assert not off.takes("SENSEX", True) and off.paper_only == ("SENSEX",)


def test_a_trader_wholly_on_paper_trades_every_sensex_call(tmp_path, monkeypatch):
    monkeypatch.setattr(tr, "TRADER_DB", tmp_path / "t.db")
    monkeypatch.setattr(tr.Ledger, "max_event", lambda self: 0)
    for mode, there in (("paper", True), ("real", False)):
        r = tr.Runtime(tr.TraderSettings(mode=mode), env()).rules.for_day(SENSEX_REAL_FROM)
        assert r.takes("SENSEX") == there and r.takes("SENSEX", True)


@pytest.mark.parametrize("hour", [0, 10, 23])
def test_the_book_decides_by_the_day_of_the_call_in_india(hour):
    day = SENSEX_REAL_FROM + timedelta(days=1)
    book = TeacherBook(env().for_day(day))
    lv, now = CallLevels(D(95), D(95), (D(110),), D(80)), datetime(day.year, day.month, day.day, hour, 1, tzinfo=T0.tzinfo)
    now = now.astimezone(timezone.utc)
    for n, expiry in enumerate((day + timedelta(days=7), day + timedelta(days=1), day - timedelta(days=1))):
        assert book.admit(f"s{n}", "S", lv, now, expiry=expiry, underlying="SENSEX") == (None, "paper_only") and not book.trades
    n, why = book.admit("n", "N", lv, now, expiry=day, underlying="NIFTY")
    assert why is None
    assert book.replace("n", "s", "S", lv, now, expiry=day + timedelta(days=7), reason="x", underlying="SENSEX") == (None, "paper_only")
    assert n.state == WAITING and list(book.trades) == ["n"]
    trade, why = book.admit("s", "S", lv, now, expiry=day, underlying="SENSEX")
    assert why is None and trade.second is EXPIRY_SECOND             # real money and the expiry day's exits go together


# ============================================================================= the trader
@MODES
def test_a_call_of_a_later_expiry_leaves_everything_to_nifty(tmp_path, rules, mode):
    async def go(name, with_sensex):
        w = ready(tmp_path, mode, rules, nearest=LATER, name=name)
        texts = [call("24 DEC "), call("", 79100), call("24 DEC ", 79200)]             # (with and without a date in the post)
        for mid, text in enumerate(texts, 1):
            if with_sensex:
                w.post(mid, text)
            else:
                w.now += timedelta(seconds=1)
            await w.poll()
        if with_sensex:
            assert not w.trader.live and not (w.fake and w.fake.placed)
            said = [x for x in w.texts() if SAY in x]
            assert len(said) == 3 and "🧪 Call SENSEX 79100 PE 24 Dec" in said[1] and "evening's check" in said[1]
            notes = w.store.call_notes(mode)
            assert [notes[f"{CH}:{m}"] for m in (1, 2, 3)] == ["SENSEX is on paper only except on its expiry day (Start_I_Sensex_Expiry)"] * 3
        for mid, strike in ((4, 26000), (5, 26100)):                 # both slots are free for NIFTY
            w.post(mid, CALL.replace("26000", str(strike)))
            await w.poll()
        await price(w, 98, TOKEN)
        a = w.live(4)
        assert a.trade.state == OPEN and a.held == 130 and w.live(5).trade.state == WAITING
        await price(w, 70, TOKEN)
        return a.bought_qty, a.buy_value, a.trade.stop, w.trader.book.day_net, w.trader.book.last_loss
    assert run(go("with", True)) == run(go("without", False))


@MODES
@pytest.mark.parametrize("dated", ["21 DEC ", ""])
def test_a_call_expiring_today_is_bought_with_the_expiry_days_exits(tmp_path, rules, mode, dated):
    w = ready(tmp_path, mode, rules)

    async def go():
        w.post(1, call(dated))
        await w.poll()
        await price(w, 98, STOKEN)
        lv = w.live(1)
        assert lv.trade.state == OPEN and lv.held > 0 and lv.trade.near and lv.trade.second is None       # (T1 is near: TE_SENSEX_STEPS)
        assert not any("on paper only" in x for x in w.texts())
        assert not w.fake or [o["side"] for o in w.fake.placed] == ["BUY", "SELL"]     # the buy and its stop order
    run(go())


@MODES
def test_the_last_guard_before_an_order(tmp_path, rules, mode, monkeypatch):
    """A call already waiting when the setting comes (TE_SENSEX_PAPER=off before): no order leaves."""
    w = ready(tmp_path, mode, env(TE_SENSEX_PAPER="off"))

    async def go():
        for mid, text in ((1, call("24 DEC ")), (2, call())):
            w.post(mid, text)
            await w.poll()
        w.trader.rules = rules.for_day(TODAY)
        later, today = w.live(1), w.live(2)
        assert later.trade.state == today.trade.state == WAITING
        await waiting_buy(w, later)
        assert later.trade.state == CANCELLED and later.trade.end_reason == "paper_only" and not later.bought_qty
        assert not w.fake or not w.fake.placed
        await price(w, 98, STOKEN)
        assert today.trade.state == OPEN
    run(go())


def test_without_a_kite_login_nothing_is_bought_or_asked(tmp_path, rules):
    w = ready(tmp_path, "real", rules)
    w.trader.instruments = None

    async def go():
        w.post(1, call(""))
        await w.poll()
        assert not w.trader.live and not w.fake.placed and "no Kite login yet" in w.texts()[-1]
        w.post(2, "exit here", reply_to=1)
        await w.poll()
        assert not w.trader.approvals
    run(go())


# ============================================================================= the teacher's follow-ups
@pytest.mark.parametrize("dated,nearest,ours", [("24 DEC ", TODAY, False), ("", LATER, False), ("21 DEC ", LATER, True), ("", TODAY, True)])
def test_a_reply_to_a_paper_call_never_asks_about_our_nifty_trade(tmp_path, rules, dated, nearest, ours):
    w = ready(tmp_path, "paper", rules, nearest=nearest)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 98, TOKEN)
        w.post(2, call(dated))
        await w.poll()
        assert (len(w.trader.live) == 2) == ours
        before = len(w.texts())
        w.post(3, "exit here", reply_to=2)
        await w.poll()
        if ours:                                                     # a SENSEX call of ours: about that one
            assert w.live(2).trade.state == CANCELLED or [a.call_id for a in w.trader.approvals.values()] == [f"{CH}:2"]
        else:
            assert len(w.texts()) == before and not w.trader.approvals
        assert w.live(1).trade.state == OPEN and w.live(1).held == 130
        w.trader.approvals.clear()
        w.post(4, "exit here", reply_to=1)                           # and a reply to our own trade is asked as before
        await w.poll()
        assert [a.call_id for a in w.trader.approvals.values()] == [f"{CH}:1"]
    run(go())


@pytest.mark.parametrize("dated", ["21 DEC ", ""])
def test_a_reply_to_a_skipped_call_of_today_is_handled_as_with_sensex_always_real(tmp_path, rules, dated):
    async def go(name, r):
        w = ready(tmp_path, "paper", r, name=name)
        for mid, strike in ((1, 26000), (2, 26100)):                 # both slots taken
            w.post(mid, CALL.replace("26000", str(strike)))
            await w.poll()
        await price(w, 98, TOKEN)
        w.post(3, call(dated))
        await w.poll()
        assert f"{CH}:3" not in w.trader.live and "slots are in use" in w.texts()[-1]
        w.post(4, "exit here", reply_to=3)
        await w.poll()
        return w.texts(), sorted(a.call_id for a in w.trader.approvals.values())
    assert run(go("new", rules)) == run(go("always", env(TE_SENSEX_PAPER="off")))
    assert run(go("asked", rules))[1]                                # (it is asked about, not passed over)


def test_a_call_corrected_to_a_later_sensex_option_is_not_watched(tmp_path, rules):
    w = ready(tmp_path, "paper", rules, nearest=LATER)
    w.trader.s = dataclasses.replace(w.settings, corrections=True)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await w.trader.propose(w.live(1), "SENSEX", 79000, "PE", w.live(1).levels, "sorry SENSEX 79000 PE")
        said = await w.trader.on_press(w.button("Use 79000 PE"), "Owner", next(iter(w.settings.owner_ids)))
        assert "Not watched: paper only" in said and list(w.trader.live) == [f"{CH}:1"]
    run(go())


# ============================================================================= the evening
@pytest.mark.parametrize("expiry,real", [("2026-12-21", True), ("2026-12-24", False)])
def test_the_evening_check_follows_the_same_rule_and_keeps_both_paper_runs(tmp_path, quiet, rules, expiry, real):  # noqa: F811
    folder = archive(tmp_path / "ticks")
    listed = folder / "instruments.jsonl"
    listed.write_text(listed.read_text(encoding="utf-8").replace("2026-12-24", expiry), encoding="utf-8")
    posts = (POSTS[0], (2, "new", call("" if real else "24 DEC "), None))
    d = dc.load_day(TODAY, *ledgers(tmp_path, posts=posts), CH)
    d.strategy = START_II
    res = dc.check_day(d, folder)
    in_replay = [x["replay"]["what"] for x in res["rows"] if (x["replay"] or {}).get("what", "").startswith("SENSEX")]
    assert bool(in_replay) == real and res["trouble"] == []
    assert len(res["paper"]["trades"]) == len(res["shadow"]["trades"]) == 1
    text = dc.message(res, [])
    name = "Start_I_Sensex_Expiry" + (" by its rules of other days" if real else "")      # (no later lock on the other days anyway)
    assert f"🧪 {name} on paper (no real money): 1 trade" in text and "SENSEX shadow (Start_I) on paper" in text
