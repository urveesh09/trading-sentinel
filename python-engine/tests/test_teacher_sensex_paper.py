"""SENSEX on paper only from 28 December 2026 (TE_SENSEX_PAPER): the real trader never orders it, by any way a call can
come in, and NIFTY goes on as if the SENSEX calls were not there. The evening check trades SENSEX on paper."""
import dataclasses
import json
from datetime import date, datetime, timedelta
from decimal import Decimal as D

import pytest

import teacher_daycheck as dc
import teacher_trade
import teacher_trader as tr
from teacher_trade import (CANCELLED, CLOSED, GUARDIANS, OPEN, SENSEX_GUARDIAN, SENSEX_PAPER_FROM, STRATEGIES, WAITING, TeacherBook,
                           CallLevels, TradeRules)
from tests.test_teacher_day_terms import MODES, USUAL, again, world
from tests.test_teacher_daycheck import at, ledgers, packet, quiet, write_archive  # noqa: F401 (quiet: a fixture)
from tests.test_teacher_trader import CALL, CH, EXP, T0, TOKEN, contract, depth_tick, run

SENSEX = "BUY SENSEX 79000 PE 24 DEC @95 TARGET 110/130 SL 80"
STOKEN = 777
GO = type("Go", (), dict(skip=False, single=False, reason="test"))()


@pytest.fixture
def paper(monkeypatch):
    """The test world's day is one with SENSEX on paper."""
    monkeypatch.setattr(teacher_trade, "SENSEX_PAPER_FROM", T0.date())


class Options:
    """NIFTY 26000/26100/... CE and SENSEX 79000 PE. (The fake account knows one exchange and one lot size.)"""
    async def resolve(self, underlying, strike, option_type, expiry, day):
        if underlying == "SENSEX":
            return contract(underlying="SENSEX", strike=strike, option_type=option_type, token=STOKEN,
                            tradingsymbol=f"SENSEX26D24{strike}{option_type}", expiry=date(2026, 12, 24))
        return contract(strike=strike, tradingsymbol=f"NIFTY25D22{strike}CE", token=TOKEN + strike - 26000, expiry=expiry or EXP)


def ready(w):
    w.trader.instruments = Options()
    w.trader.oi_signal = lambda *_: 1
    w.trader.index_history.entry = lambda *a: GO
    return w


async def price(w, px, token, n=500):
    await depth_tick(w, px, bids=[(n, px - 1)], asks=[(n, px)], token=token)


# ============================================================================= the setting
def test_the_setting_and_its_first_day():
    env = lambda **kw: TradeRules.from_env({"TE_STRATEGY": SENSEX_GUARDIAN, **kw}.get)
    assert SENSEX_PAPER_FROM == date(2026, 12, 28) and env().sensex_paper and not env(TE_SENSEX_PAPER="off").sensex_paper
    for i in range(-400, 400):
        day = SENSEX_PAPER_FROM + timedelta(days=i)
        rules = USUAL.for_day(day)
        assert rules.paper_only == (("SENSEX",) if i >= 0 else ()) and rules.takes("NIFTY")
        assert rules.takes("SENSEX") == (i < 0) and env(TE_SENSEX_PAPER="off").for_day(day).takes("SENSEX")
        side = dataclasses.replace(USUAL, paper_side=True).for_day(day)              # the evening's paper run
        assert side.takes("SENSEX") == (i >= 0) and not side.takes("NIFTY")
        if i >= 0:                                                                   # nothing else changes
            assert dataclasses.replace(rules, paper_only=()) == USUAL
    for name in set(STRATEGIES) - set(GUARDIANS):
        rules = TradeRules.from_env({"TE_STRATEGY": name}.get)
        assert not rules.sensex_paper and rules.for_day(SENSEX_PAPER_FROM) is rules
    with pytest.raises(ValueError):
        env(TE_SENSEX_PAPER="maybe")


def test_the_book_refuses_it_new_or_in_place_of_another_call():
    book = TeacherBook(USUAL.for_day(SENSEX_PAPER_FROM))
    lv, now = CallLevels(D(95), D(95), (D(110),), D(80)), datetime.combine(SENSEX_PAPER_FROM, T0.time(), T0.tzinfo)
    exp = SENSEX_PAPER_FROM + timedelta(days=1)
    assert book.admit("s", "S", lv, now, expiry=exp, underlying="SENSEX") == (None, "paper_only") and not book.trades
    trade, why = book.admit("n", "N", lv, now, expiry=exp, underlying="NIFTY")
    assert why is None
    assert book.replace("n", "s", "S", lv, now, expiry=exp, reason="x", underlying="SENSEX") == (None, "paper_only")
    assert trade.state == WAITING and list(book.trades) == ["n"]


def test_what_the_start_message_and_the_check_say():
    say = lambda rules, day: tr.sensex_terms(rules, day, "SENSEX at most {}")
    assert say(USUAL, date(2026, 12, 24)) == ", SENSEX at most 1 (on paper only from 28 Dec)"
    assert say(USUAL, date(2026, 12, 28)) == say(USUAL.for_day(date(2026, 12, 28)), date(2026, 12, 28)) == ", SENSEX on paper only"
    off = TradeRules.from_env({"TE_STRATEGY": SENSEX_GUARDIAN, "TE_SENSEX_PAPER": "off"}.get)
    assert say(off, date(2026, 12, 28)) == ", SENSEX at most 1" and say(TradeRules(), date(2026, 12, 28)) == ""


def test_a_trader_wholly_on_paper_still_trades_sensex(tmp_path, monkeypatch):
    monkeypatch.setattr(tr, "TRADER_DB", tmp_path / "t.db")
    monkeypatch.setattr(tr.Ledger, "max_event", lambda self: 0)
    for mode, there in (("paper", True), ("real", False)):
        r = tr.Runtime(tr.TraderSettings(mode=mode), USUAL)
        assert r.rules.for_day(SENSEX_PAPER_FROM).takes("SENSEX") == there == r.trader.usual.for_day(SENSEX_PAPER_FROM).takes("SENSEX")


# ============================================================================= the real trader
@MODES
def test_no_order_no_slot_and_nifty_as_if_it_were_not_there(tmp_path, paper, mode):
    async def go(name, with_sensex):
        w = ready(world(tmp_path, mode, name=name))
        for mid in (1, 2, 3):                                        # more of them than there are slots
            if with_sensex:
                w.post(mid, SENSEX.replace("79000", str(79000 + 100 * mid)))
            else:
                w.now += timedelta(seconds=1)
            await w.poll()
        if with_sensex:
            assert not w.trader.live and STOKEN not in w.feed.tokens and not (w.fake and w.fake.placed)
            await price(w, 95, STOKEN)
            assert not w.trader.live
            said = [x for x in w.texts() if "on paper only, no real order" in x]
            assert len(said) == 3 and "🧪 Call SENSEX 79100 PE" in said[0]
            notes = w.store.call_notes(mode)
            assert [notes[f"{CH}:{m}"] for m in (1, 2, 3)] == ["SENSEX is on paper only"] * 3
        for mid, strike in ((4, 26000), (5, 26100)):                 # both slots are free for NIFTY
            w.post(mid, CALL.replace("26000", str(strike)))
            await w.poll()
        await price(w, 98, TOKEN)
        a = w.live(4)
        assert a.trade.state == OPEN and a.held == 195 and w.live(5).trade.state == WAITING
        await price(w, 70, TOKEN)
        return a.bought_qty, a.buy_value, a.trade.stop, w.trader.book.day_net, w.trader.book.last_loss
    assert run(go("with", True)) == run(go("without", False))


@MODES
def test_the_day_before_it_is_bought_as_always(tmp_path, monkeypatch, mode):
    monkeypatch.setattr(teacher_trade, "SENSEX_PAPER_FROM", T0.date() + timedelta(days=1))
    w = ready(world(tmp_path, mode))

    async def go():
        w.post(1, SENSEX)
        await w.poll()
        await price(w, 98, STOKEN)
        assert w.live().trade.state == OPEN and w.live().held == 65
    run(go())


@MODES
def test_a_call_already_waiting_never_buys_and_a_held_one_is_still_sold(tmp_path, monkeypatch, mode):
    """Setting switched while SENSEX calls are in the trader: the last guard, right before an order."""
    monkeypatch.setattr(teacher_trade, "SENSEX_PAPER_FROM", T0.date() + timedelta(days=1))
    w = ready(world(tmp_path, mode))

    async def go():
        w.post(1, SENSEX)
        await w.poll()
        await price(w, 98, STOKEN)
        held = w.live(1)
        assert held.held == 65
        w.post(2, SENSEX.replace("79000", "79100"))
        await w.poll()
        assert w.live(2).trade.state == WAITING
        monkeypatch.setattr(teacher_trade, "SENSEX_PAPER_FROM", T0.date())
        w.trader = again(w)
        ready(w)
        placed = len(w.fake.placed) if w.fake else 0
        held, waiting = w.live(1), w.live(2)
        assert held.held == 65 and waiting.trade.state == WAITING
        await waiting_buy(w, waiting)
        assert waiting.trade.state == CANCELLED and waiting.bought_qty == 0 and waiting.trade.end_reason == "paper_only"
        assert any("SENSEX is on paper only, no real order" in x for x in w.texts())
        assert not w.fake or not any(o["side"] == "BUY" for o in w.fake.placed[placed:])
        assert held.held == 65 and held.trade.state == OPEN          # what is held carries on by its rules
        w.post(3, "exit here", reply_to=1)                           # ... and the teacher's word on it is still asked
        await w.poll()
        assert len(w.trader.approvals) == 1 and "Exit SENSEX 79000 PE" in w.texts()[-1]
        await w.trader.on_press(w.button("Exit now"), "Owner", next(iter(w.settings.owner_ids)))
        assert held.held == 0 and held.trade.state == CLOSED
    run(go())


async def waiting_buy(w, live):
    q = tr.Quote(w.now + timedelta(seconds=1), D(98), D(97), D(98), 1, ((500, D(97)),), ((500, D(98)),))
    w.now += timedelta(seconds=1)
    acts = live.trade.on_quote(q)
    assert [a.kind for a in acts] == [tr.BUY]
    async with live.lock:
        await w.trader.execute(live, acts, q)


# ============================================================================= the teacher's follow-ups
def test_a_reply_to_a_sensex_call_never_asks_about_our_nifty_trade(tmp_path, paper):
    w = ready(world(tmp_path))

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 98, TOKEN)
        w.post(2, SENSEX)
        await w.poll()
        before = len(w.texts())
        w.post(3, "exit here", reply_to=2)
        await w.poll()
        assert len(w.texts()) == before and not w.trader.approvals and w.live(1).trade.state == OPEN
        w.post(4, "exit all positions now")                          # not about SENSEX alone: asked as before
        await w.poll()
        assert len(w.trader.approvals) == 1
        w.trader.approvals.clear()
        w.post(5, "exit here", reply_to=1)                           # and a reply to our own trade
        await w.poll()
        assert len(w.trader.approvals) == 1
    run(go())


def test_a_nifty_call_corrected_to_sensex_is_not_watched(tmp_path, paper):
    w = ready(world(tmp_path))
    w.trader.s = dataclasses.replace(w.settings, corrections=True)

    async def go():
        w.post(1, CALL)
        await w.poll()
        lv = w.live(1).levels
        await w.trader.propose(w.live(1), "SENSEX", 79000, "PE", lv, "sorry SENSEX 79000 PE")
        said = await w.trader.on_press(w.button("Use 79000 PE"), "Owner", next(iter(w.settings.owner_ids)))
        assert "Not watched: paper only" in said and w.live(1).trade.state == CANCELLED
        assert list(w.trader.live) == [f"{CH}:1"]
    run(go())


# ============================================================================= the evening's paper run
def archive(root):
    """A NIFTY and a SENSEX option, both 96 then down through their stops (SENSEX a little lower)."""
    out = []
    for n, px in enumerate([95, 96, 97, 97, 96, 90, 80, 70, 66, 60]):
        t = at("10:00:02") + timedelta(seconds=5 * (n - 1))
        out += [(t, TOKEN, packet(TOKEN, px, px - .1, px)), (t + timedelta(seconds=1), STOKEN, packet(STOKEN, px + 1, px + .9, px + 1))]
    folder = write_archive(root, out)
    rows = [json.loads(x) for x in (folder / "instruments.jsonl").read_text().splitlines()]
    s = {**rows[1], "exchange": "BFO", "expiry": "2026-12-24", "lot_size": 20, "strike": 79000.0, "token": STOKEN,
         "tradingsymbol": "SENSEX26D2479000PE", "type": "PE", "underlying": "SENSEX"}
    (folder / "instruments.jsonl").write_text("\n".join(json.dumps(r) for r in (*rows, s)))
    return folder


POSTS = ((1, "new", CALL, None), (2, "new", SENSEX, None))


def test_the_evening_check_trades_it_on_paper_beside_the_real_comparison(tmp_path, quiet, paper):  # noqa: F811
    reader, trader = ledgers(tmp_path, posts=POSTS)
    d = dc.load_day(T0.date(), reader, trader, CH)
    res = dc.check_day(d, archive(tmp_path / "ticks"))
    row, = res["rows"]                                               # the real comparison: NIFTY alone
    assert "NIFTY" in row["real"]["what"] and row["replay"] and res["trouble"] == []
    p = res["paper"]
    one, = p["trades"]
    assert p["rule"] == "second_three" and "SENSEX 79000 PE" in one["what"] and (one["qty"], one["lots"]) == (60, 3)
    assert D(one["buy"]) in (97, 98) and D(p["net"]) == D(one["net"]) < 0 and p["trouble"] == []
    assert p["not_bought"] == {f"{CH}:1": "not part of the paper run"}
    assert json.loads((dc.OUT / f"{T0.date()}.json").read_text(encoding="utf-8")) == res
    text = dc.message(res, [])
    assert "🧪 Start_I_Sensex_Expiry on paper (no real money): 1 trade, 0 won, -₹" in text
    assert "• SENSEX 79000 PE" in text and "3 lots: -₹" in text
    assert "Since" not in text and "Real -₹2,165.12 on 1 trade" in text
    won = {**one, "net": "500.00"}
    earlier = [{**res, "day": "2026-12-17", "rows": [], "paper": {**p, "trades": [won, won], "net": "1000.00"}},
               {**res, "day": "2026-12-16", "rows": [], "paper": {"failed": "ValueError", "rule": "second_three"}},
               {k: v for k, v in res.items() if k != "paper"} | {"day": "2026-12-15", "rows": []}]
    total = tr.money(D(1000) + D(one["net"]))
    assert f"Since 17 Dec, expiry days by the rules of other days: 3 trades, 2 won, {total}, worst day {tr.money(D(one['net']))}." in dc.message(res, earlier)
    assert "🧪 Start_I_Sensex_Expiry on paper (no real money): no trades today." in dc.message({**res, "paper": {**p, "trades": [], "net": "0"}}, [])


def test_before_the_first_day_nothing_is_on_paper(tmp_path, quiet, monkeypatch):  # noqa: F811
    reader, trader = ledgers(tmp_path, posts=POSTS)
    res = dc.check_day(dc.load_day(T0.date(), reader, trader, CH), archive(tmp_path / "ticks"))
    assert "paper" not in res and "on paper" not in dc.message(res, [])
    assert sorted((r["replay"]["what"][:6]) for r in res["rows"]) == ["NIFTY ", "SENSEX"]        # both in the comparison


def test_a_failed_paper_run_keeps_the_real_comparison(tmp_path, quiet, paper, monkeypatch, capsys):  # noqa: F811
    reader, trader = ledgers(tmp_path, posts=POSTS)
    real = dc.replay

    async def broken(*a, paper_side=False, **kw):
        if paper_side:
            raise ValueError("x")
        return await real(*a, **kw)
    monkeypatch.setattr(dc, "replay", broken)
    res = dc.check_day(dc.load_day(T0.date(), reader, trader, CH), archive(tmp_path / "ticks"))
    assert len(res["rows"]) == 1 and res["paper"] == {"failed": "ValueError", "rule": "second_three"}
    assert "could not be made (ValueError)" in dc.message(res, []) and "Start_I_Sensex_Expiry by its rules of other days failed: ValueError" in capsys.readouterr().out


def test_the_setting_can_put_it_back(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    monkeypatch.setattr(dc.tt, "read_setting", {"TE_SENSEX_PAPER": "off"}.get)
    d = dc.load_day(T0.date(), *ledgers(tmp_path, posts=POSTS), CH)
    assert dc.day_rules(d, {"TE_SENSEX_PAPER": "off"}.get).for_day(d.day).takes("SENSEX")
