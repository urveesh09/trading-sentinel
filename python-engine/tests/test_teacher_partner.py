"""TE_PARTNER_BUYS: one lot of the teacher's calls in the partner's own account, with a stop order at the teacher's SL, also
when our own slots or money do not allow the call. At most one buy a call, never when they hold the option or lack the money,
never a sale beyond the holding, and our own trades never notice. No network."""
import asyncio
import dataclasses
import json
import random
import time
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from types import SimpleNamespace

import httpx
import pytest

import teacher_broker as tb
import teacher_kite as tk
import teacher_observer as to
import teacher_partner as tp
import teacher_trade
import teacher_trader as tr
from teacher_trade import BUYING, CLOSED, IST, OPEN, START_II, WAITING, TradeRules
from tests.test_teacher_deleted_call import delete
from tests.test_teacher_sensex_paper import GO
from tests.test_teacher_trader import (CALL, CALL2, CH, LOT, SYM, SYM2, T0, OWNER_ID, TOKEN, TOKEN2, FakeKite, TwoKite, World, _kb,  # noqa: F401
                                       _never_more_sell_orders_than_held, contract, run)

RULES = TradeRules.from_env({"TE_STRATEGY": START_II}.get)
KEY = f"partner:{CH}:1"
NO = tk.KiteError


class Theirs(FakeKite):
    """The partner's Zerodha: positions in any product, their own orders, a profile."""

    def __init__(self, cash=100000.0, rows=()):
        super().__init__(cash)
        self.rows, self.user, self.denied, self.closed = [dict(r) for r in rows], "AB1234", False, False
        self.reads, self.fail, self.on_look, self.allowed = 0, [], None, None

    async def profile(self, *, via_proxy=False):
        return {"user_id": self.user, "exchanges": ["NFO", "BFO"], "products": ["NRML", "MIS"], "order_types": ["LIMIT", "SL"]}

    async def close(self):
        self.closed = True

    def allow(self, c, qty, product, limit, trigger):
        self.allowed = (c.exchange, c.tradingsymbol, qty, product, limit, trigger)

    async def place(self, **kw):
        if kw["side"] == "SELL":                                     # only what was announced, and only once
            assert (kw["exchange"], kw["tradingsymbol"], kw["quantity"], kw["product"], kw["price"], kw.get("trigger_price")) == self.allowed
            self.allowed = None
        return await super().place(**kw)

    def stop(self, sym=SYM):
        """The newest of our stop orders on this option."""
        return [o for o in self.orders_.values() if o["tradingsymbol"] == sym and o["tag"] and o["transaction_type"] == "SELL"][-1]

    async def margins(self):
        self.reads += 1
        if self.on_look is not None:
            self.on_look(self)
        if self.fail:
            exc = self.fail.pop(0)
            if exc is not None:
                self.denied = self.denied or exc.error_type == "TokenException"
                raise exc
        return await super().margins()

    async def positions(self):
        got = {}
        for t in self.trades_:
            r = got.setdefault((t["tradingsymbol"], t["product"]), {"tradingsymbol": t["tradingsymbol"], "exchange": t["exchange"],
                               "product": t["product"], "quantity": 0, "overnight_quantity": 0, "average_price": 96.0})
            r["quantity"] += t["quantity"] * (1 if t["transaction_type"] == "BUY" else -1)
        return {"net": [dict(r) for r in (*self.rows, *got.values())]}

    async def trades(self):
        return [dict(t) for t in self.trades_]

    async def by_hand(self, side="BUY", qty=LOT, sym=SYM, product="NRML", status=None):
        """An order the partner places alone."""
        o = {"order_id": f"H{len(self.orders_)}", "tag": None, "transaction_type": side, "order_type": "LIMIT", "tradingsymbol": sym,
             "exchange": "NFO", "product": product, "quantity": qty, "price": 96.0, "status": "OPEN", "filled_quantity": 0,
             "average_price": 0, "pending_quantity": qty, "order_timestamp": self.ts()}
        self.orders_[o["order_id"]] = o
        if status is None:
            self._fill(o, qty, 96.0)
        else:
            o["status"] = status


class Clock:
    """Real time plus what the code slept."""
    def __init__(self):
        self.extra, self.hook = 0.0, None

    def mono(self):
        return time.monotonic() + self.extra

    async def sleep(self, seconds):
        self.extra += seconds
        if self.hook is not None:
            await self.hook(self)
        await asyncio.sleep(0)


def login(token="t1", user="AB1234", until=None):
    return tp.Login(tk.KiteConfig("key", token, order_proxy="http://x"), user, until or datetime(2026, 12, 22, 6, tzinfo=IST), False)


def place(tmp_path, theirs, mode="on", rules=RULES, name="w", ours=None, load=None, first=False, **kw):
    """A real-mode trader with a partner. first: message 1 is the day's first call; else another one came before it."""
    (tmp_path / name).mkdir(exist_ok=True)
    w = World(tmp_path / name, mode="real", rules=rules, broker=_kb(ours or TwoKite()))
    w.fake, w.theirs = w.trader.broker.rest, theirs
    w.trader.oi_signal = lambda *_: 1
    w.trader.index_history.entry = lambda *a: GO
    w.t = Clock()
    if not first:
        real = w.ledger.day_calls
        w.ledger.day_calls = lambda day: [dict(call_id=f"{CH}:0", message_id=0), *real(day)]
    desk(w, mode, load, **kw)
    return w


def desk(w, mode="on", load=None, **kw):
    w.logins = []

    def connect(cfg):
        w.logins.append(cfg.access_token)
        w.theirs.denied = False
        return w.theirs

    def broker(rest, settings, log):
        return tb.KiteBroker(rest, dataclasses.replace(settings, buy_wait_sec=1), sleep=w.t.sleep, log=log)
    w.trader.partner = tp.PartnerBuys(w.trader, tp.PartnerSettings(mode, **kw), load=load or (lambda now: login()), connect=connect,
                                      broker=broker, sleep=w.t.sleep, mono=w.t.mono)
    return w.trader.partner


async def price(w, px, token=TOKEN, n=500):
    w.now += timedelta(seconds=1)
    q = tr.Quote(w.now, D(str(px)), D(str(px - 1)), D(str(px)), 1, ((n, D(str(px - 1))),), ((n, D(str(px))),))
    w.feed.latest[token] = q
    await w.trader.on_quote(token, q)


async def settle(w):
    p = w.trader.partner
    for _ in range(4000):
        if not p.tasks:
            return
        await asyncio.sleep(0)
    raise AssertionError("the partner's task does not end")


async def again(w, px=98, token=TOKEN, times=1):
    """Later prices, after the pause that follows a try which sent nothing."""
    for _ in range(times):
        w.t.extra += 3
        await price(w, px, token)
        await settle(w)


async def buy_ours(w, px=98, mid=1, text=CALL, token=TOKEN):
    w.post(mid, text)
    await w.poll()
    await price(w, px, token)
    assert w.live(mid).trade.state == OPEN and w.live(mid).held > 0


def row(w, mid=1):
    r = w.store.db.execute("SELECT * FROM tt_partner WHERE call_id=?", (f"{CH}:{mid}",)).fetchone()
    return None if r is None else dict(r)


def said(w, watched=False):
    """What the group reads about them. watched: with the line that a call is watched for them, as every call is."""
    return [x.split("Partner: ", 1)[1] for x in w.texts() if "Partner: " in x and (watched or "is watched for them" not in x)]


def buys(w):
    return [o for o in w.theirs.placed if o["side"] == "BUY"]


def sells(w):
    return [o for o in w.theirs.placed if o["side"] == "SELL"]


async def watch(w, times=1):
    """The look every three seconds."""
    for _ in range(times):
        w.t.extra += 3
        await w.trader.partner.watch()
        await settle(w)


# ============================================================================= it buys the same
def test_one_lot_after_ours_and_a_stop_order_at_the_teachers_sl(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        assert [o["side"] for o in w.fake.placed] == ["BUY", "SELL"] and not w.theirs.placed      # ours and its stop order first
        await settle(w)
        o, stop = w.theirs.placed
        ours = w.fake.placed[0]
        same = ("exchange", "tradingsymbol", "side", "order_type", "price")
        assert {k: o[k] for k in same} == {k: ours[k] for k in same} and ours["quantity"] == 130
        assert o["quantity"] == 65 and o["product"] == "NRML" and o["tag"] == tb.order_tag(KEY, "B", 1) != ours["tag"]
        assert {k: stop[k] for k in ("exchange", "tradingsymbol", "side", "order_type", "quantity", "product", "trigger_price", "price")} == dict(
            exchange="NFO", tradingsymbol=SYM, side="SELL", order_type="SL", quantity=65, product="NRML", trigger_price=D(80), price=D(76))
        r = row(w)
        assert (r["state"], r["qty"], r["filled"], D(r["value"]), r["limit_price"]) == ("BOUGHT", 65, 65, 98 * 65, "100.00")
        assert (r["stop_state"], r["stop_order"], r["alone"]) == ("WORKING", w.theirs.stop()["order_id"], 1)
        text, = said(w)
        assert text.startswith("bought NIFTY 26000 CE 22 Dec · 65 at ₹98.00.\n") and "Stop order at the teacher's SL ₹80.00" in text
        assert "To sell: in Orders change that stop order to Market, or cancel it first and then sell." in text
        assert w.theirs.reads == 2                                   # two looks at their account
        # our trade goes on, is sold and booked: theirs stays, with its stop order
        for px in (104, 109, 98, 90):
            await price(w, px)
        await watch(w, 3)
        assert w.live().trade.state == CLOSED and len(w.theirs.placed) == 2 and w.theirs.position == 65
        assert w.theirs.stop()["status"] == "TRIGGER PENDING" and len(said(w)) == 1
        w.theirs.trigger_stop(79.5)
        await watch(w)
        assert said(w)[1:] == ["sold NIFTY 26000 CE 22 Dec · 65 at ₹79.50, the teacher's SL was reached."]
        assert not w.trader.partner.stops and row(w)["stop_state"] == "" and TOKEN not in w.feed.tokens
        await watch(w, 3)
        assert len(said(w)) == 2 and len(w.theirs.placed) == 2
    run(go())


@pytest.mark.parametrize("mode,partner,there", [("paper", "on", True), ("paper", "trial", True), ("paper", "off", False), ("real", "off", False), ("real", "trial", True), ("real", "on", True)])
def test_when_the_partner_is_there(tmp_path, monkeypatch, mode, partner, there):
    monkeypatch.setattr(tr, "TRADER_DB", tmp_path / "t.db")
    monkeypatch.setattr(tr.Ledger, "max_event", lambda self: 0)
    r = tr.Runtime(tr.TraderSettings(mode=mode), RULES, tp.PartnerSettings(partner))
    assert (r.trader.partner is not None) == there
    on_paper = mode == "paper" or partner == "trial"                                         # never real beside our own paper
    assert ("Partner" in r.partner_says) == there and (not there or ("no order is sent" in r.partner_says) == on_paper)
    assert not there or r.trader.partner.s.mode == ("trial" if on_paper else "on")
    assert tr.Runtime(tr.TraderSettings(mode=mode), RULES).trader.partner is None            # off unless it is said


PAPER = "BUY SENSEX 79000 PE 24 DEC @95 TARGET 110/130 SL 80"                                # on paper for us on 21 Dec


def sensex_on_paper(tmp_path, monkeypatch, theirs=None, **kw):
    """A day on which SENSEX is on paper for us, as on every day but its expiry since 30 Dec 2026."""
    for name in ("SENSEX_PAPER_FROM", "SENSEX_REAL_FROM", "SENSEX_EXPIRY_ONLY_FROM"):
        monkeypatch.setattr(teacher_trade, name, T0.date())
    w = place(tmp_path, theirs or Theirs(), rules=TradeRules.from_env({"TE_STRATEGY": START_II}.get), **kw)

    class Options:
        async def resolve(self, u, strike, kind, expiry, day):
            more = {} if u == "NIFTY" else dict(exchange="BFO", token=777, lot_size=20)
            return contract(underlying=u, strike=strike, option_type=kind, expiry=expiry, tradingsymbol=f"{u}{strike}", **more)
    w.trader.instruments = Options()
    return w


def test_sensex_on_paper_for_us_is_real_for_them(tmp_path, monkeypatch):
    """The owner's word of 30 Dec 2026: one lot, the stop order at the teacher's SL, and nothing at all in our account."""
    w = sensex_on_paper(tmp_path, monkeypatch)

    async def go():
        w.post(1, PAPER)
        await w.poll()
        await settle(w)
        assert list(w.trader.partner.alone) == [f"{CH}:1"]
        assert said(w, True) == ["SENSEX 79000 PE 24 Dec is watched for them, one lot. It is bought as soon as the price is between ₹95.00 and ₹100.00 (higher up to halfway to T1)."]
        assert not w.theirs.placed and any("SENSEX is on paper only except on its expiry day" in x for x in w.texts())
        await price(w, 98, 777)
        await settle(w)
        b, s = w.theirs.placed
        assert (b["side"], b["exchange"], b["tradingsymbol"], b["quantity"], b["product"]) == ("BUY", "BFO", "SENSEX79000", 20, "NRML")
        assert (s["side"], s["exchange"], s["quantity"], s["trigger_price"]) == ("SELL", "BFO", 20, D(80))
        assert row(w, 1)["state"] == "BOUGHT" and not w.trader.partner.alone
        await price(w, 99, 777)
        await settle(w)
        assert len(w.theirs.placed) == 2                             # once, whatever the price does
        assert not w.fake.placed and not w.trader.live and not w.trader.book.trades           # ours: no order, no slot
    run(go())


@pytest.mark.parametrize("what", ["first", "trial", "off", "deleted", "exit", "late", "stop", "poor", "held"])
def test_sensex_on_paper_for_us_is_not_bought_for_them_when(tmp_path, monkeypatch, what):
    held = dict(tradingsymbol="SENSEX79000", exchange="BFO", product="NRML", quantity=20, overnight_quantity=0, average_price=90.0)
    w = sensex_on_paper(tmp_path, monkeypatch, Theirs(cash=500.0 if what == "poor" else 100000.0, rows=[held] if what == "held" else ()),
                        first=what == "first", mode=what if what in ("trial", "off") else "on")

    async def go():
        if what == "late":
            w.now = w.now.replace(hour=14, minute=59, second=30)
        w.post(1, PAPER)
        await w.poll()
        await settle(w)
        if what == "deleted":
            delete(w, 1)
            await w.poll()
        if what == "exit":
            w.post(2, "Exit now", reply_to=1)
            await w.poll()
        if what == "late":
            w.now = w.now.replace(hour=15, minute=0, second=0)
        if what == "stop":
            await price(w, 80, 777)
        await price(w, 98, 777)
        await settle(w)
        assert not w.theirs.placed and not w.fake.placed and not w.trader.partner.alone
        words = dict(first=LEFT_OUT, trial="on paper, no order sent", deleted="the teacher deleted the call", exit="the teacher said",
                     late="it is too late in the day", stop="the price touched the teacher's stop first", poor="not enough free money",
                     held="they already hold this option").get(what)
        assert (words is None and not said(w)) or words in said(w)[-1]
    run(go())


def test_sensex_for_them_and_nifty_for_both_side_by_side(tmp_path, monkeypatch):
    w = sensex_on_paper(tmp_path, monkeypatch)

    async def go():
        w.post(1, PAPER)
        w.post(2, CALL)
        await w.poll()
        await settle(w)
        await price(w, 98)
        await settle(w)
        await price(w, 98, 777)
        await settle(w)
        assert sorted(o["quantity"] for o in w.theirs.placed if o["side"] == "BUY") == [20, LOT] and len(sells(w)) == 2
        assert {o["exchange"] for o in w.fake.placed} == {"NFO"} and w.live(2).held == 130
    run(go())


def test_sensex_for_them_is_watched_on_after_a_restart(tmp_path, monkeypatch):
    w = sensex_on_paper(tmp_path, monkeypatch)

    async def go():
        w.post(1, PAPER)
        await w.poll()
        await settle(w)
        desk(w, "on")                                                # a new run on the same tables
        assert not w.trader.partner.alone
        await w.trader.partner.keep(w.now)
        await settle(w)
        assert list(w.trader.partner.alone) == [f"{CH}:1"]
        await price(w, 98, 777)
        await settle(w)
        assert len(buys(w)) == 1 and w.theirs.placed[0]["quantity"] == 20 and not w.fake.placed
    run(go())


# ============================================================================= when nothing may be bought
HELD = dict(tradingsymbol=SYM, exchange="NFO", product="NRML", quantity=65, overnight_quantity=0, average_price=90.0)


@pytest.mark.parametrize("rows", [[HELD], [{**HELD, "product": "MIS"}], [{**HELD, "overnight_quantity": 65}],
                                  [{**HELD, "quantity": 0}, {**HELD, "product": "MIS", "quantity": 65}]])
def test_they_hold_it_already_in_any_product(tmp_path, rows):
    w = place(tmp_path, Theirs(rows=rows))

    async def go():
        await buy_ours(w)
        await settle(w)
        assert not w.theirs.placed and row(w)["state"] == "NOT_BOUGHT" and "they already hold this option" in said(w)[0]
    run(go())


def test_what_else_makes_the_option_not_free():
    c, o = contract(), dict(tradingsymbol=SYM, exchange="NFO", product="NRML", transaction_type="BUY", filled_quantity=65, status="COMPLETE")
    free = {"net": []}
    assert tp.taken([], free, c) == "" and tp.taken([], {"net": [{**HELD, "tradingsymbol": SYM2}]}, c) == ""
    assert tp.taken([], {"net": [{**HELD, "exchange": "BFO"}]}, c) == ""
    assert "already hold" in tp.taken([o], free, c)                                          # the positions lag behind
    assert tp.taken([o, {**o, "transaction_type": "SELL"}], free, c) == ""                   # bought and sold again: free
    assert tp.taken([{**o, "product": "MIS"}, {**o, "transaction_type": "SELL"}], free, c) == ""       # converted in between
    assert "already hold" in tp.taken([], {"net": [{**HELD, "quantity": -65}]}, c)
    for status in ("OPEN", "TRIGGER PENDING", "OPEN PENDING", "SOMETHING NEW"):
        for side in ("BUY", "SELL"):
            assert "still working" in tp.taken([{**o, "filled_quantity": 0, "status": status, "transaction_type": side}], free, c)
    assert tp.taken([{**o, "filled_quantity": 0, "status": "CANCELLED"}, {**o, "filled_quantity": 0, "status": "REJECTED"}], free, c) == ""
    for orders, positions in ((None, free), ([], None), ([], {}), ([], {"net": None}), ([], {"net": [{**HELD, "quantity": None}]}),
                              ([None], free), ([{**o, "filled_quantity": "x"}], free), ([{k: v for k, v in o.items() if k != "status"}], free)):
        with pytest.raises(tb.BrokerError):
            tp.taken(orders, positions, c)


def test_they_buy_it_by_hand_between_the_two_looks(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        done = []

        async def hook(clock):
            if w.theirs.reads == 1 and not done:
                done.append(1)
                await w.theirs.by_hand()
        w.t.hook = hook
        await buy_ours(w)
        await settle(w)
        assert done and not w.theirs.placed and "they already hold this option" in said(w)[0]
    run(go())


@pytest.mark.parametrize("cash,qty,words", [(100000, 65, "bought"), (6577, 65, "bought"),
                                            (6576, 0, "not enough free money (one lot needs ₹6,576.53)"), (0, 0, "not enough free money")])
def test_their_money_decides(tmp_path, cash, qty, words):
    w = place(tmp_path, Theirs(cash=float(cash)))

    async def go():
        await buy_ours(w)
        await settle(w)
        assert [o["quantity"] for o in buys(w)] == ([qty] if qty else []) and len(sells(w)) == bool(qty)
        assert w.live().held == 130 and words in said(w)[0]
        assert f"₹{cash:,.2f}" not in said(w)[0]                       # what they have is not told
    run(go())


def account(**available):
    return {"equity": {"available": available, "utilised": {"m2m_realised": 0.0}}}


OPEN_ROW = {"tradingsymbol": SYM2, "exchange": "NFO", "product": "NRML", "quantity": 65, "overnight_quantity": 0, "average_price": 100.0}


@pytest.mark.parametrize("available,rows,free", [
    (dict(cash=2000, opening_balance=2000, intraday_payin=30000, live_balance=32000), [], 32000),          # paid in today
    (dict(cash=32000, opening_balance=2000, intraday_payin=30000, live_balance=32000), [], 32000),         # were it in cash already: once
    (dict(cash=32000, opening_balance=2000, intraday_payin=30000, live_balance=50000), [], 32000),
    (dict(cash=2000, opening_balance=2000, intraday_payin=30000, live_balance=25500), [OPEN_ROW], 25500),  # one is open
    (dict(cash=2000, opening_balance=2000, intraday_payin=30000, live_balance=9000), [], 9000),            # lost today: only what is there
    (dict(cash=2000, opening_balance=2000, intraday_payin=30000, live_balance=50000), [], 32000),          # a profit of today is not counted
    (dict(cash=2000, opening_balance=2000, intraday_payin=0, live_balance=2000), [], 2000),
    (dict(cash=2000, intraday_payin=30000), [], 2000),                                                     # nothing to hold it against
    (dict(cash=2000, opening_balance=2000, intraday_payin=-5, live_balance=2000), [], None),
    (dict(cash=2000, opening_balance=2000, intraday_payin="x", live_balance=2000), [], None),
    (dict(cash=2000, opening_balance=2000, intraday_payin=float("nan"), live_balance=2000), [], None),
    (dict(cash=2000, opening_balance=2000, intraday_payin=float("inf"), live_balance=2000), [], None),
    (dict(cash=2000, opening_balance=float("nan"), intraday_payin=30000, live_balance=2000), [], None),
    (dict(cash=2000, opening_balance=2000, intraday_payin=30000, live_balance="x"), [], None),
    (dict(opening_balance=2000, live_balance=2000), [], None)])
def test_what_is_free_in_their_account(available, rows, free):
    assert tp.free_money(account(**available), {"net": rows}, []) == (None if free is None else D(free))


@pytest.mark.parametrize("margins", [None, {}, {"equity": None}, {"equity": {}}, [], {"equity": {"enabled": False, "available": {"cash": 9}}}])
def test_an_account_that_cannot_be_read_has_no_free_money(margins):
    assert tp.free_money(margins, {"net": []}, []) is None


@pytest.mark.parametrize("payin,live,qty", [(20000, 21000, 65), (6000, 7000, 65), (20000, 5000, 0), (0, 1000, 0)])
def test_money_paid_in_today_buys(tmp_path, payin, live, qty):
    class PaidIn(Theirs):
        async def margins(self):
            await super().margins()
            return account(cash=1000.0, opening_balance=1000.0, intraday_payin=float(payin), live_balance=float(live))
    w = place(tmp_path, PaidIn())

    async def go():
        await buy_ours(w)
        await settle(w)
        assert [o["quantity"] for o in buys(w)] == ([qty] if qty else [])
        assert qty or "not enough free money" in said(w)[0]
    run(go())


@pytest.mark.parametrize("rows,cash,qty", [
    ([{**HELD, "tradingsymbol": SYM2, "average_price": 100.0}], 13100, 65),                  # 6,500 of today's cash is in it
    ([{**HELD, "tradingsymbol": SYM2, "average_price": 100.0}], 13000, 0),
    ([{**HELD, "tradingsymbol": SYM2, "overnight_quantity": 65}], 6600, 65),                 # paid for on an earlier day
    ([{**HELD, "tradingsymbol": SYM2, "quantity": 195, "overnight_quantity": 130, "average_price": 100.0}], 13100, 65),
    ([{**HELD, "tradingsymbol": SYM2, "quantity": 195, "overnight_quantity": 130, "average_price": 100.0}], 13000, 0),
    ([{**HELD, "tradingsymbol": SYM2, "quantity": -65}], 100000, 0)])                        # sold short: cannot be told
def test_what_other_positions_leave(tmp_path, rows, cash, qty):
    w = place(tmp_path, Theirs(cash=float(cash), rows=rows))

    async def go():
        await buy_ours(w)
        await settle(w)
        assert [o["quantity"] for o in buys(w)] == ([qty] if qty else [])
    run(go())


def test_two_calls_at_once_never_spend_their_cash_twice(tmp_path):
    w = place(tmp_path, Theirs(cash=12800.0))

    async def go():
        for mid, text in ((1, CALL), (2, CALL2)):
            w.post(mid, text)
            await w.poll()
        await price(w, 98, TOKEN)
        await price(w, 98, TOKEN2)
        await settle(w)
        assert [(o["tradingsymbol"], o["quantity"]) for o in buys(w)] == [(SYM, 65)] and "not enough free money" in said(w)[-1]
    run(go())


def test_two_calls_at_once_with_a_slow_zerodha(tmp_path):
    """Both would see the whole cash if the second did not wait for the first."""
    class Slow(Theirs):
        async def margins(self):
            for _ in range(5):
                await asyncio.sleep(0)
            return await super().margins()

        async def place(self, **kw):
            for _ in range(40):
                await asyncio.sleep(0)
            return await super().place(**kw)
    w = place(tmp_path, Slow(cash=12800.0))

    async def go():
        for mid, text in ((1, CALL), (2, CALL2)):
            w.post(mid, text)
            await w.poll()
        await price(w, 98, TOKEN)
        await price(w, 98, TOKEN2)
        await settle(w)
        assert [(o["tradingsymbol"], o["quantity"]) for o in buys(w)] == [(SYM, 65)] and "not enough free money" in said(w)[-1]
    run(go())


@pytest.mark.parametrize("offers,px,there", [(65, 98, 1), (500, 101, 0), (64, 98, 0), (500, 80, 0)])
def test_the_price_and_the_offers_of_the_last_moment_decide(tmp_path, offers, px, there):
    """They change while the account is read for the second time. Nothing is sent, and the next price in the range buys."""
    w = place(tmp_path, Theirs())

    def look(theirs):
        if theirs.reads == 2:                                        # (and it stays like that)
            q = w.feed.latest[TOKEN]
            w.feed.latest[TOKEN] = dataclasses.replace(q, ltp=D(px), ask=D(px), asks=((offers, D(px)),))
    w.theirs.on_look = look

    async def go():
        await buy_ours(w)
        await settle(w)
        assert [o["quantity"] for o in buys(w)] == [65] * there and row(w)["state"] == ("BOUGHT" if there else "WATCHING")
        assert len(said(w)) == there
        await price(w, 98)                                           # at once: the price settles first
        await settle(w)
        assert len(buys(w)) == there
        await again(w)
        assert len(buys(w)) == 1 and row(w)["state"] == "BOUGHT"
    run(go())


def test_an_average_inside_the_limit_is_not_enough(tmp_path):
    """40 units at 98 and the rest at 101: 99.15 on average, but only 40 can be had at or below 100."""
    w = place(tmp_path, Theirs())

    async def go():
        async def hook(clock):
            q = w.feed.latest[TOKEN]
            w.feed.latest[TOKEN] = dataclasses.replace(q, asks=((40, D(98)), (500, D(101))))
        w.t.hook = hook
        await buy_ours(w)
        await settle(w)
        assert not w.theirs.placed and row(w)["state"] == "WATCHING" and not said(w)
    run(go())


@pytest.mark.parametrize("why", ["closed", "deleted", "exit", "late", "ran", "fell", "stale", "thin"])
def test_the_moment_has_passed(tmp_path, why):
    """Something happens while their account is read: nothing is sent. Over is over and the group reads why; a price that only
    left the range may come back."""
    w = place(tmp_path, Theirs())
    words = dict(closed="touched the teacher's stop", deleted="the teacher deleted", exit="said to get out", late="too late in the day").get(why)

    async def go():
        done = []

        async def hook(clock):
            if done or w.theirs.reads < 1:
                return
            done.append(1)
            q = w.feed.latest[TOKEN]
            if why == "closed":
                await price(w, 70)
            elif why == "deleted":
                delete(w, 1)
            elif why == "exit":
                w.trader.approvals["x"] = tr.Approval("x", f"{CH}:1", w.now + timedelta(seconds=30), 1, "", True)
            elif why == "late":
                w.now = w.now.replace(hour=15, minute=0)
                w.feed.latest[TOKEN] = dataclasses.replace(q, at=w.now)
            elif why == "stale":
                w.now += timedelta(seconds=31)
            else:
                px, n = dict(ran=(101, 500), fell=(80, 500), thin=(98, 64))[why]
                w.feed.latest[TOKEN] = dataclasses.replace(q, ltp=D(px), ask=D(px), asks=((n, D(px)),))
        w.t.hook = hook
        await buy_ours(w)
        await settle(w)
        assert done and not w.theirs.placed and row(w)["state"] == ("NOT_BOUGHT" if words else "WATCHING")
        assert words in said(w)[-1] if words else not said(w)
        await again(w)
        assert len(buys(w)) == (words is None)
    run(go())


def test_a_price_that_comes_back_is_taken(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        w.post(1, CALL)
        await w.poll()
        for px in (94, 104, 103):                                    # below the call, then more than halfway to T1
            await again(w, px)
        assert not w.theirs.placed and not w.theirs.reads
        await again(w, 95)
        assert len(buys(w)) == 1 and buys(w)[0]["price"] == 100 and len(sells(w)) == 1
    run(go())


# ============================================================================= their login
@pytest.mark.parametrize("how", ["none", "other", "refused", "renewed"])
def test_their_login(tmp_path, how):
    def load(now):
        if how == "none":
            raise NO("the partner has not logged in to Kite today", certainty="NOT_SENT")
        return login("t2" if how == "renewed" and w.logins else "t1")
    theirs = Theirs()
    if how == "other":
        theirs.user = "ZZ9999"
    if how in ("refused", "renewed"):
        theirs.fail = [NO("Incorrect api_key or access_token", status=403, error_type="TokenException")]
    w = place(tmp_path, theirs, load=load)

    async def go():
        await buy_ours(w)
        await settle(w)
        await again(w)                                               # (a refused login shows at the read, the next try logs in)
        assert len(buys(w)) == (how == "renewed") and w.live().trade.state == OPEN
        words = dict(none="has not logged in", other="another account's", refused="no longer accepts their", renewed="bought NIFTY")
        assert words[how] in said(w)[0]
    run(go())


def test_the_group_is_told_once_a_day(tmp_path):
    state = {"in": False}

    def load(now):
        if not state["in"]:
            raise NO("the partner has not logged in to Kite today", certainty="NOT_SENT")
        return login(until=now + timedelta(hours=12))
    w = place(tmp_path, Theirs(), load=load)

    async def go():
        async def at(hhmm, day=21):
            w.now = datetime(2026, 12, day, *map(int, hhmm.split(":")), tzinfo=IST)
            await w.trader.partner.keep(w.now)
        for t in ("08:50", "08:56", "09:09"):
            await at(t)
        assert not said(w)
        for t in ("09:10", "09:11", "09:30"):
            await at(t)
        assert len(said(w)) == 1 and "has not logged in" in said(w)[0]
        state["in"] = True
        for t in ("09:31", "09:32"):
            await at(t)
        assert len(said(w)) == 2 and "their Kite login is ready" in said(w)[1]
        desk(w, load=load)                                           # a restart the same day says nothing again
        await at("09:40")
        assert len(said(w)) == 2 and not w.theirs.closed
        await at("15:50")
        assert w.theirs.closed and w.trader.partner.rest is None
        await at("09:00", day=22)
        assert len(said(w)) == 3
        await at("09:00", day=25)                                    # a holiday: their login is not even looked for
        assert len(said(w)) == 3
    run(go())


def test_a_new_day_forgets_yesterdays_orders(tmp_path):
    """Zerodha's order list starts empty every day: yesterday's executions missing from it are no contradiction."""
    w = place(tmp_path, Theirs(), load=lambda now: login(until=now + timedelta(hours=12)))

    async def go():
        await buy_ours(w)
        await settle(w)
        assert len(buys(w)) == 1
        w.now = datetime(2026, 12, 22, 10, 0, tzinfo=IST)
        w.trader.partner.login = dataclasses.replace(w.trader.partner.login, until=w.now - timedelta(hours=4))
        w.theirs = Theirs()
        w.fake.orders_, w.fake.trades_, w.fake.pos, w.fake.position = {}, [], {}, 0
        w.trader.broker = _kb(w.fake)
        w.post(2, CALL.replace("22 DEC", "29 DEC"))
        await w.poll()
        await price(w, 98)
        await settle(w)
        assert len(buys(w)) == 1 and row(w, 2)["state"] == "BOUGHT"
    run(go())


# ============================================================================= the order itself
def test_a_refused_order_is_told_in_zerodhas_words(tmp_path):
    class Refuses(Theirs):
        async def place(self, **kw):
            raise NO("IP address is not allowed for this app", status=400)
    w = place(tmp_path, Refuses())

    async def go():
        await buy_ours(w)
        await settle(w)
        assert row(w)["state"] == "NOT_BOUGHT" and "IP address is not allowed" in said(w)[0] and not w.trader.partner.unclear
        assert w.live().trade.state == OPEN
    run(go())


@pytest.mark.parametrize("fill,filled", [("none", 0), ("partial", 32)])
def test_the_rest_of_an_order_is_cancelled(tmp_path, fill, filled):
    theirs = Theirs()
    theirs.buy_fill = fill
    w = place(tmp_path, theirs)

    async def go():
        await buy_ours(w)
        await settle(w)
        o = next(iter(theirs.orders_.values()))
        assert o["status"] == "CANCELLED" and o["filled_quantity"] == filled == row(w)["filled"] and len(buys(w)) == 1
        assert [x["quantity"] for x in sells(w)] == ([filled] if filled else [])
        assert (f"bought NIFTY 26000 CE 22 Dec · {filled} of 65" if filled else "not bought for them") in said(w)[0]
    run(go())


@pytest.mark.parametrize("arrived", [True, False])
@pytest.mark.parametrize("hidden", [0, 30])
def test_a_lost_reply_is_looked_up_and_never_sent_again(tmp_path, arrived, hidden):
    class Lossy(Theirs):
        async def place(self, **kw):
            if kw["side"] == "SELL":
                return await super().place(**kw)
            if arrived:
                await super().place(**kw)
                self.hide_orders = hidden
            else:
                self.placed.append(kw)
            raise NO("no answer from Kite (ReadTimeout)", certainty="AMBIGUOUS")
    w = place(tmp_path, Lossy())

    async def go():
        await buy_ours(w)
        await settle(w)
        assert len(buys(w)) == 1 and not w.trader.partner.unclear and len(sells(w)) == arrived
        if arrived:
            assert row(w)["state"] == "BOUGHT" and row(w)["filled"] == 65 and "bought NIFTY" in said(w)[-1]
        else:
            assert row(w)["state"] == "UNCLEAR" and "never showed" in said(w)[-1] and w.t.extra > 500
        assert (len(said(w)) == 2) == (not arrived or hidden > 0)    # "ended unclear" only when it was
    run(go())


def test_no_other_buy_while_one_is_unclear(tmp_path):
    class Lossy(Theirs):
        async def place(self, **kw):
            self.placed.append(kw)
            raise NO("no answer from Kite (ReadTimeout)", certainty="AMBIGUOUS")
    w = place(tmp_path, Lossy())

    async def go():
        await buy_ours(w)
        for _ in range(300):
            await asyncio.sleep(0)
            if w.trader.partner.unclear:
                break
        assert w.trader.partner.unclear
        await buy_ours(w, mid=2, text=CALL2, token=TOKEN2)
        await settle(w)
        assert len(w.theirs.placed) == 1 and row(w, 2)["state"] == "WATCHING"
        assert not w.trader.partner.unclear and "never showed in their order list" in said(w)[-1]
        await again(w, token=TOKEN2)
        assert len(w.theirs.placed) == 2                             # the first is known now
    run(go())


# ============================================================================= one order a call, also over a restart
def test_one_order_a_call_whatever_happens(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        w.theirs.stop()["status"] = "CANCELLED"
        await w.theirs.by_hand("SELL", 65)                           # they sold it: our trade is still open
        lv = w.live()
        for new_run in (False, False, True):
            if new_run:
                desk(w)
                await w.trader.partner.keep(w.now)
            w.trader._partner_call(lv.call_id, lv.contract, lv.levels, lv.received_at, fresh=True)
            await again(w)
        assert len(buys(w)) == len(sells(w)) == 1 and len([x for x in said(w) if x.startswith("bought")]) == 1
    run(go())


@pytest.mark.parametrize("stopped_at", ["before", "sent", "sent_lost", "yesterday"])
def test_a_restart_in_the_middle(tmp_path, stopped_at):
    class Dies(Theirs):
        dead = False

        async def place(self, **kw):
            oid = await super().place(**kw)
            if not self.dead:
                await asyncio.Event().wait()                         # the order arrived, its reply never does
            return oid
    w = place(tmp_path, Dies())

    async def go():
        await buy_ours(w)
        p = w.trader.partner
        for _ in range(4000):                                        # up to the moment the process dies
            await asyncio.sleep(0)
            if stopped_at == "before" and w.theirs.reads == 1 or w.theirs.placed:
                break
        w.theirs.dead = True
        for task in list(p.tasks):
            task.cancel()
        await asyncio.gather(*p.tasks, return_exceptions=True)
        if stopped_at != "before":
            assert row(w)["state"] == "SENT" and not sells(w)
        if stopped_at == "sent_lost":
            w.theirs.orders_, w.theirs.trades_ = {}, []
        if stopped_at == "yesterday":
            w.store.db.execute("UPDATE tt_partner SET day='2026-12-18'")
        n, before = len(w.theirs.placed), len(said(w))
        desk(w)
        await w.trader.partner.keep(w.now)
        await settle(w)
        assert len(buys(w)) == n == (0 if stopped_at == "before" else 1) and len(sells(w)) == (stopped_at == "sent")
        state, words = dict(before=("WATCHING", ""), sent=("BOUGHT", "bought NIFTY 26000 CE 22 Dec · 65"),
                            sent_lost=("UNCLEAR", "never showed"), yesterday=("UNCLEAR", "never showed"))[stopped_at]
        assert row(w)["state"] == state and (any(words in x for x in said(w)[before:]) or stopped_at == "before")
        assert not w.trader.partner.unclear and not w.trader.partner.left
        await w.trader.partner.keep(w.now)
        await watch(w, 3)
        assert len(buys(w)) == n and len(sells(w)) == (stopped_at == "sent")
        await again(w)
        assert len(buys(w)) == 1 and (stopped_at != "before" or row(w)["state"] == "BOUGHT")       # watched on, and once
    run(go())


def test_a_buy_of_ours_whose_reply_was_lost_does_not_hold_theirs_up(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        w.post(1, CALL)
        await w.poll()
        w.fake.ambiguous_next_place, w.fake.hide_orders = True, 30
        await price(w, 98)
        assert w.live().needs_recovery                               # ours is not known yet
        await settle(w)
        assert len(buys(w)) == 1 and row(w)["state"] == "BOUGHT"
        w.live().next_retry = 0
        w.fake.hide_orders = 0
        await w.clock(1)
        await settle(w)
        assert w.live().trade.state == OPEN and w.live().held == 130 and len(buys(w)) == 1
    run(go())


# ============================================================================= our own trades never notice
def _ours(w):
    return ([{k: v for k, v in o.items()} for o in w.fake.placed], w.live().trade.snapshot(), w.live().net,
            [x for x in w.texts() if "Partner" not in x])


@pytest.mark.parametrize("theirs", ["none", "good", "broken", "hangs", "no_table"])
def test_our_trade_is_the_same_with_and_without_them(tmp_path, theirs):
    async def go(name, partner):
        class Broken(Theirs):
            async def margins(self):
                raise RuntimeError("boom")

        class Hangs(Theirs):
            async def margins(self):
                await asyncio.Event().wait()
        w = place(tmp_path, dict(broken=Broken, hangs=Hangs).get(partner, Theirs)(), name=name)
        if partner == "none":
            w.trader.partner = None
        elif partner == "no_table":
            w.store.db.execute("DROP TABLE tt_partner")
        w.post(1, CALL)
        await w.poll()
        for px in (98, 99, 104, 112, 109, 108, 100, 90):
            await price(w, px)
            for _ in range(20):
                await asyncio.sleep(0)
        assert w.live().trade.state == CLOSED
        out = _ours(w)
        for task in list(w.trader.partner.tasks) if w.trader.partner else []:
            task.cancel()
        return out
    assert run(go("a", theirs)) == run(go("b", "none"))


def test_an_error_over_there_ends_there(tmp_path):
    class Broken(Theirs):
        async def margins(self):
            raise RuntimeError("boom")
    w = place(tmp_path, Broken())

    async def go():
        await buy_ours(w)
        await settle(w)
        assert row(w)["state"] == "NOT_BOUGHT" and "an error came up (RuntimeError)" in said(w)[0] and not w.theirs.placed
    run(go())


# ============================================================================= calls our own account passes over
CALL3, TOKEN3, SYM3 = CALL.replace("26000", "26200"), TOKEN + 200, "NIFTY25D2226200CE"


async def three(w, third=CALL3):
    """Our two slots are taken, then a third call comes."""
    for mid, text, tok in ((1, CALL, TOKEN), (2, CALL2, TOKEN2)):
        await buy_ours(w, mid=mid, text=text, token=tok)
        await settle(w)
    w.post(3, third)
    await w.poll()
    await settle(w)


def test_a_call_beyond_our_two_slots_is_bought_for_them(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await three(w)
        assert f"{CH}:3" not in w.trader.live and any("all 2 slots are in use" in x for x in w.texts())
        assert said(w, True)[-1].startswith("NIFTY 26200 CE 22 Dec is watched for them, one lot.") and TOKEN3 in w.feed.tokens
        assert len(buys(w)) == 2 and row(w, 3)["state"] == "WATCHING"
        await price(w, 104, TOKEN3)                                  # above the range: wait
        await settle(w)
        assert len(buys(w)) == 2 and w.trader.partner.alone[f"{CH}:3"].trade.state == WAITING
        ours = len(w.fake.placed)
        await price(w, 99, TOKEN3)
        await settle(w)
        o, s = buys(w)[-1], sells(w)[-1]
        assert (o["tradingsymbol"], o["quantity"], o["tag"]) == (SYM3, 65, tb.order_tag(f"partner:{CH}:3", "B", 1))
        assert (s["tradingsymbol"], s["trigger_price"], s["quantity"]) == (SYM3, D(80), 65) and "bought NIFTY 26200 CE" in said(w)[-1]
        assert len(w.fake.placed) == ours and f"{CH}:3" not in w.trader.live and row(w, 3)["alone"] == 1
        assert not w.store.db.execute("SELECT 1 FROM tt_trades WHERE call_id=?", (f"{CH}:3",)).fetchone()
        assert not w.trader.partner.alone and TOKEN3 not in w.feed.tokens and len(w.trader.partner.stops) == 3
        await price(w, 99, TOKEN3)
        await settle(w)
        assert len(buys(w)) == 3                                     # once
    run(go())


@pytest.mark.parametrize("why", ["stop", "wait", "wait_no_price", "late", "deleted", "deleted_while_read", "stop_while_read", "cancel", "exit_while_read",
                                 "corrected", "day_stopped"])
def test_a_call_for_them_alone_ends_by_the_same_rules(tmp_path, why):
    w = place(tmp_path, Theirs())
    words = dict(stop="touched the teacher's stop", wait="the price never came", wait_no_price="the price never came", late="too late in the day",
                 deleted="the teacher deleted the call", deleted_while_read="the teacher deleted the call", stop_while_read="touched the teacher's stop",
                 cancel="the teacher said", exit_while_read="the teacher said", corrected="the teacher now names NIFTY 26300 CE",
                 day_stopped="our day's loss limit is reached")[why]

    async def go():
        await three(w)
        n = len(w.theirs.placed)
        if why == "stop":
            await price(w, 80, TOKEN3)
        elif why.startswith("wait"):
            w.now += timedelta(minutes=61)
            await (price(w, 98, TOKEN3) if why == "wait" else watch(w))
        elif why == "late":
            w.now = w.now.replace(hour=15, minute=0)
            w.trader.partner.alone[f"{CH}:3"].trade.received_at = w.now
            await price(w, 98, TOKEN3)
        elif why == "deleted":
            delete(w, 3)
            await w.poll()
        elif why == "cancel":
            w.post(9, "cancel this", reply_to=3)
            await w.poll()
        elif why == "corrected":
            w.post(9, "sorry 26300 CE", reply_to=3)
            await w.poll()
        elif why.endswith("while_read"):
            done = []

            async def hook(clock):
                if done or not w.trader.partner.alone:
                    return
                done.append(1)
                if why == "deleted_while_read":
                    delete(w, 3)
                elif why == "stop_while_read":
                    await w.trader.on_tick(TOKEN3, tr.Quote(w.now, D(79), D(79), D(80)))
                    w.feed.latest[TOKEN3] = tr.Quote(w.now, D(98), D(97), D(98), 1, (), ((500, D(98)),))
                else:
                    w.post(9, "exit here", reply_to=3)
                await w.poll()
            w.t.hook = hook
            await price(w, 98, TOKEN3)
            await settle(w)
            assert done
        else:
            w.trader.book.halt()
            await price(w, 98, TOKEN3)
        await settle(w)
        assert len(w.theirs.placed) == n and row(w, 3)["state"] == "NOT_BOUGHT" and words in said(w)[-1] and "not bought for them" in said(w)[-1]
        assert not w.trader.partner.alone and TOKEN3 not in w.feed.tokens
        w.feed.latest.pop(TOKEN3, None)
        if why not in ("late", "wait", "wait_no_price"):
            await price(w, 98, TOKEN3)                               # over is over
            await settle(w)
        assert len(w.theirs.placed) == n
    run(go())


@pytest.mark.parametrize("why", ["money", "held", "day_limit", "no_oi", "gave_back", "result_unknown", "not_checked"])
def test_what_stops_our_buy_does_not_stop_theirs(tmp_path, monkeypatch, why):
    """Our money, our holding, our filters: the call is bought for them at the same price all the same."""
    w = place(tmp_path, Theirs())
    if why == "money":
        w.fake.cash = 500.0
    elif why == "held":
        w.fake.pos = {SYM: 65}
    elif why == "day_limit":
        monkeypatch.setattr(w.trader, "_limited", lambda live: True)
        monkeypatch.setattr(w.trader, "_lots_in_day_limit", lambda *a: 0)
    elif why == "no_oi":
        w.trader.index_history.entry = lambda *a: type("No", (), dict(skip=True, single=True, reason="x"))()
    elif why == "not_checked":
        w.trader.entry_segments = frozenset()

    async def go():
        w.post(1, CALL)
        await w.poll()
        if why == "gave_back":
            w.trader.book.gave_back, w.trader.oi_signal = True, lambda *_: 0
        elif why == "result_unknown":
            w.store.put("unpriced_real", w.now.date().isoformat())
        await price(w, 98)
        await settle(w)
        assert not w.fake.placed and (why == "not_checked" or w.live().trade.state == "CANCELLED")
        assert [o["quantity"] for o in buys(w)] == [65] and len(sells(w)) == 1 and "bought NIFTY 26000 CE" in said(w)[-1]
        await again(w)
        assert not w.fake.placed and len(buys(w)) == 1
    run(go())


def test_the_option_the_owner_chose_after_a_correction_is_bought_for_them(tmp_path):
    w = place(tmp_path, Theirs(), rules=RULES)
    w.trader.s = dataclasses.replace(w.trader.s, corrections=True)

    async def go():
        w.post(1, CALL)
        await w.poll()
        w.post(2, "sorry 26100 CE", reply_to=1)
        await w.poll()
        await settle(w)
        assert not w.trader.partner.alone and "the teacher now names NIFTY 26100 CE" in said(w)[-1]
        await w.trader.on_press(w.button("Use 26100 CE"), "Owner", OWNER_ID)
        await settle(w)
        assert list(w.trader.partner.alone) == [f"{CH}:1/c"]
        await price(w, 98, TOKEN2)
        await settle(w)
        assert [o["tradingsymbol"] for o in buys(w)] == [SYM2] and row(w, "1/c")["state"] == "BOUGHT"
    run(go())


@pytest.mark.parametrize("px,words", [(80, "touched the teacher's stop first"), (98, None)])
def test_a_price_in_the_very_moment_of_the_call(tmp_path, px, words):
    """It comes before the watch has said hello: decided once, told once."""
    w = place(tmp_path, Theirs())

    async def go():
        w.trader.ensure_day(w.now.date())
        lv = w.trader._call_for_partner(f"{CH}:1", contract(), teacher_trade.CallLevels(D(95), D(95), (D(110), D(130)), D(80)), w.now)
        w.trader.partner.called(lv)
        await price(w, px)
        await settle(w)
        assert len(buys(w)) == (words is None) and len(said(w)) == 1 and (words or "bought NIFTY") in said(w)[0]
    run(go())


def test_a_call_that_is_over_before_it_begins_is_not_watched(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        w.trader.ensure_day(w.now.date())
        w.trader.book.halt()
        w.post(1, CALL)
        await w.poll()
        await settle(w)
        assert said(w, True) == ["NIFTY 26000 CE 22 Dec not bought for them, our day's loss limit is reached."] and not w.trader.partner.alone
    run(go())


def test_a_corrected_call_is_theirs_too_but_never_a_second_lot(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        assert row(w)["state"] == "BOUGHT"
        lv = w.live()
        other = contract(strike=26300, tradingsymbol=SYM3, token=TOKEN3)
        w.trader._partner_call(f"{CH}:1/c", other, lv.levels, lv.received_at)            # the first form is in their account
        assert not w.trader.partner.alone and not w.store.db.execute("SELECT 1 FROM tt_partner WHERE call_id=?", (f"{CH}:1/c",)).fetchone()
        w.store.db.execute("UPDATE tt_partner SET state='NOT_BOUGHT'")
        w.trader._partner_call(f"{CH}:1/c", other, lv.levels, lv.received_at)            # it never was
        assert list(w.trader.partner.alone) == [f"{CH}:1/c"]
        await settle(w)
    run(go())


@pytest.mark.parametrize("theirs_sold", [True, False])
def test_the_same_option_called_again_while_we_hold_it(tmp_path, theirs_sold):
    w = place(tmp_path, Theirs(), rules=RULES)

    async def go():
        w.post(1, CALL)
        await w.poll()
        w.post(2, CALL)                                              # still waiting: one watch, one buy
        await w.poll()
        await settle(w)
        assert list(w.trader.partner.alone) == [f"{CH}:1"] and row(w, 2) is None and not said(w)
        await price(w, 98)
        await settle(w)
        if theirs_sold:
            w.theirs.stop()["status"] = "CANCELLED"
            await w.theirs.by_hand("SELL", 65)
        w.post(3, CALL)
        await w.poll()
        await settle(w)
        assert w.trader.live.keys() == {f"{CH}:1"}
        await price(w, 98)
        await settle(w)
        assert len(buys(w)) == 1 + theirs_sold and (theirs_sold or "they already hold this option" in said(w)[-1])
        assert w.live().trade.state == OPEN and TOKEN in w.feed.tokens
    run(go())


def test_a_fresh_call_takes_the_place_of_the_one_still_watched(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await three(w)
        w.post(4, CALL3.replace("SL 80", "SL 82"))                   # a plain repeat changes nothing
        await w.poll()
        await settle(w)
        assert list(w.trader.partner.alone) == [f"{CH}:3"]
        w.post(5, "FRESH " + CALL3.replace("SL 80", "SL 84"))
        await w.poll()
        await settle(w)
        assert list(w.trader.partner.alone) == [f"{CH}:5"] and row(w, 3)["state"] == "NOT_BOUGHT"
        await price(w, 98, TOKEN3)
        await settle(w)
        assert len(buys(w)) == 3 and sells(w)[-1]["trigger_price"] == D(84)
    run(go())


def test_a_restart_while_a_call_is_watched_for_them(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await three(w)
        desk(w)
        w.feed.tokens.clear()
        await w.trader.partner.keep(w.now)
        assert list(w.trader.partner.alone) == [f"{CH}:3"] and TOKEN3 in w.feed.tokens and len(w.trader.partner.stops) == 2
        await price(w, 98, TOKEN3)
        await settle(w)
        assert len(buys(w)) == 3 and row(w, 3)["state"] == "BOUGHT"
        w.store.db.execute("UPDATE tt_partner SET state='WATCHING', stop_state='', day='2026-12-18' WHERE call_id=?", (f"{CH}:3",))
        desk(w)
        await w.trader.partner.keep(w.now)
        assert not w.trader.partner.alone and row(w, 3)["state"] == "NOT_BOUGHT"      # yesterday's
    run(go())


def test_a_try_that_fails_is_tried_again_while_the_call_lives(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await three(w)
        w.theirs.fail = [NO("no answer from Kite (ReadTimeout)", certainty="AMBIGUOUS")]
        await price(w, 98, TOKEN3)
        await settle(w)
        reads = w.theirs.reads
        await price(w, 98, TOKEN3)                                   # at once: not yet
        await settle(w)
        assert len(buys(w)) == 2 and w.theirs.reads == reads
        w.t.extra += 3
        await price(w, 98, TOKEN3)
        await settle(w)
        assert len(buys(w)) == 3 and "bought" in said(w)[-1]
    run(go())


def test_the_teacher_speaks_about_a_call_only_they_are_in(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await three(w)
        await price(w, 98, TOKEN3)
        await settle(w)
        n = len(said(w))
        w.post(10, "exit here", reply_to=3)
        await w.poll()
        await settle(w)
        assert said(w)[n:] == ["The teacher says “exit here”. They hold NIFTY 26200 CE 22 Dec. Selling is up to them."]
        w.post(11, "trail sl to cost", reply_to=3)
        await w.poll()
        await settle(w)
        assert "Our stop order stays where it is" in said(w)[-1] and len(w.theirs.placed) == 6
        delete(w, 3)
        await w.poll()
        await settle(w)
        assert said(w)[-1].startswith("The teacher deleted the call. They hold NIFTY 26200")
        m = len(said(w))
        w.post(12, "exit here", reply_to=1)                          # our own trade: our own question, no second message
        await w.poll()
        await settle(w)
        assert len(said(w)) == m
    run(go())


# ============================================================================= the day's first call, the deadlines
LEFT_OUT = "not bought for them, the teacher's first call of the day is left out for them."


def test_the_first_call_of_the_day_is_ours_alone(tmp_path):
    w = place(tmp_path, Theirs(), first=True)

    async def go():
        await buy_ours(w)
        await settle(w)
        assert w.live().held == 130 and not w.theirs.placed and not w.theirs.reads
        assert said(w) == [f"NIFTY 26000 CE 22 Dec {LEFT_OUT}"] and row(w)["state"] == "NOT_BOUGHT"
        desk(w)                                                      # a restart changes nothing
        await w.trader.partner.keep(w.now)
        await again(w)
        await buy_ours(w, mid=2, text=CALL2, token=TOKEN2)
        await settle(w)
        assert [o["tradingsymbol"] for o in buys(w)] == [SYM2] and row(w)["state"] == "NOT_BOUGHT" and said(w)[-1].startswith("bought NIFTY 26100")
        # the next day begins again
        w.now = datetime(2026, 12, 22, 10, 0, tzinfo=IST)
        assert w.trader.partner._first_call(w.now.date()) is None
        w.post(3, CALL.replace("26000", "26300"))
        await w.poll()
        assert w.trader.partner._first_call(w.now.date()) == f"{CH}:3"
    run(go())


@pytest.mark.parametrize("before", ["unreadable", "sensex_on_paper", "deleted", "edited", "chatter", "yesterday"])
def test_what_counts_as_the_first_call(tmp_path, monkeypatch, before):
    """Any buy post of that day, whatever became of it. Talk and yesterday's calls do not count."""
    if before == "sensex_on_paper":
        monkeypatch.setattr(teacher_trade, "SENSEX_REAL_FROM", T0.date())
        monkeypatch.setattr(teacher_trade, "SENSEX_EXPIRY_ONLY_FROM", T0.date())
    w = place(tmp_path, Theirs(), first=True, rules=TradeRules.from_env({"TE_STRATEGY": START_II}.get))

    class Options:
        async def resolve(self, u, strike, kind, expiry, day):
            more = dict(token=TOKEN + strike - 26000) if u == "NIFTY" else dict(exchange="BFO", token=777, lot_size=20)
            return contract(underlying=u, strike=strike, option_type=kind, expiry=expiry, tradingsymbol=f"{u}{strike}", **more)
    w.trader.instruments = Options()

    async def go():
        if before == "yesterday":
            w.now -= timedelta(days=1)
        w.post(1, dict(unreadable="BUY NIFTY 26100 CE 22 DEC @95 TARGET 110/130", sensex_on_paper="BUY SENSEX 79000 PE 24 DEC @95 TARGET 110/130 SL 80",
                       chatter="Good morning, we buy only with a stop").get(before, CALL2))
        await w.poll()
        if before == "deleted":
            delete(w, 1)
            await w.poll()
        if before == "edited":
            w.obs.process(to.ChannelEvent(CH, 1, "edit", w.now, w.now, CALL2.replace("SL 80", "SL 81"), revision=2))
            await w.poll()
        w.now = T0 + timedelta(minutes=5)
        w.post(2, CALL)
        await w.poll()
        await price(w, 98)
        await settle(w)
        counts = before not in ("chatter", "yesterday")
        assert w.live(2).held > 0 and len(buys(w)) == counts and (f"NIFTY26000 {LEFT_OUT}" in said(w)[-1].replace(" CE 22 Dec", "").replace("NIFTY ", "NIFTY")) != counts
    run(go())


@pytest.mark.parametrize("held", [True, False])
def test_the_first_call_said_again_is_bought_for_them(tmp_path, held):
    """Our account is in it, or waits for it still: they get the second post on their own."""
    w = place(tmp_path, Theirs(), first=True)

    async def go():
        w.post(1, CALL)
        await w.poll()
        if held:
            await price(w, 98)
        w.post(2, CALL)
        await w.poll()
        await settle(w)
        assert list(w.trader.live) == [f"{CH}:1"] and list(w.trader.partner.alone) == [f"{CH}:2"]
        await price(w, 98)
        await settle(w)
        assert len(buys(w)) == 1 and row(w, 2)["state"] == "BOUGHT" and row(w, 1)["state"] == "NOT_BOUGHT" and len(sells(w)) == 1
        await price(w, 99)
        await settle(w)
        assert len(buys(w)) == 1
    run(go())


def test_a_first_call_we_pass_over_or_that_is_corrected_stays_the_first(tmp_path):
    w = place(tmp_path, Theirs(), first=True)
    w.fake.cash = 500.0

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 98)
        await settle(w)
        assert not w.fake.placed and not w.theirs.reads and not w.trader.partner.alone and said(w) == [f"NIFTY 26000 CE 22 Dec {LEFT_OUT}"]
        lv = w.live()
        for call_id, first in ((f"{CH}:1/c", True), (f"{CH}:1/c/c", True), (f"{CH}:11", False), (f"{CH}:2/c", False)):
            assert w.trader.partner._left_out(dataclasses.replace(lv, call_id=call_id)) == first
    run(go())


@pytest.mark.parametrize("alone", [True, False])
@pytest.mark.parametrize("expiry_day,at,there", [(False, "14:59:50", 1), (False, "15:00:00", 0), (False, "14:30:00", 1), (True, "14:29:50", 1),
                                                 (True, "14:30:00", 0)])
def test_the_deadlines_are_ours(tmp_path, alone, expiry_day, at, there):
    """15:00, on the option's expiry day 14:30, by the clock at the moment of their buy."""
    w = place(tmp_path, Theirs())
    if alone:
        w.fake.cash = 500.0                                          # we cannot buy it: they are watched for on their own
    start = datetime(2026, 12, 22 if expiry_day else 21, *map(int, at.split(":")), tzinfo=IST)

    async def go():
        w.now = start - timedelta(seconds=20)
        w.post(1, CALL)
        await w.poll()
        await price(w, 98)
        if alone:
            w.feed.latest.clear()
            await settle(w)
            assert w.trader.partner.alone and not w.fake.placed
            w.now = start
            w.t.extra += 3
            await price(w, 98)
        else:                                                        # ours is in; the clock moves on while they are read
            async def hook(clock):
                if w.now < start:
                    w.now = start
                    w.feed.latest[TOKEN] = dataclasses.replace(w.feed.latest[TOKEN], at=start)
            w.t.hook = hook
            assert w.live().held == 130
        await settle(w)
        assert len(buys(w)) == there and (there or "it is too late in the day" in said(w)[-1])
    run(go())


@pytest.mark.parametrize("expiry_day,at", [(True, "14:31"), (True, "14:59"), (False, "15:01")])
def test_a_call_after_the_deadline_is_for_nobody(tmp_path, expiry_day, at):
    for name, cash in (("rich", 100000.0), ("poor", 500.0)):
        w = place(tmp_path, Theirs(), name=name)
        w.fake.cash = cash

        async def go():
            w.now = datetime(2026, 12, 22 if expiry_day else 21, *map(int, at.split(":")), tzinfo=IST)
            w.post(1, CALL)
            await w.poll()
            await price(w, 98)
            await settle(w)
            assert not w.fake.placed and not w.theirs.placed and not w.trader.partner.alone
        run(go())


# ============================================================================= the stop order
@pytest.mark.parametrize("sl,limit", [(80, 76), (60, 57), (12, 11)])
def test_the_stop_is_the_teachers_whatever_ours_does(tmp_path, sl, limit):
    w = place(tmp_path, Theirs())
    text = CALL.replace("SL 80", f"SL {sl}")

    async def go():
        await buy_ours(w, text=text)
        await settle(w)
        for px in (104, 109, 112):
            await price(w, px)
        await watch(w, 2)
        s, = sells(w)
        assert (s["trigger_price"], s["price"]) == (D(sl), D(limit)) and w.live().trade.stop > D(90)      # ours has moved up
        assert w.theirs.stop()["trigger_price"] == D(sl)
    run(go())


def test_sensex_too_and_never_our_emergency_stop(tmp_path, monkeypatch):
    monkeypatch.setattr(teacher_trade, "SENSEX_REAL_FROM", T0.date())
    monkeypatch.setattr(teacher_trade, "SENSEX_EXPIRY_ONLY_FROM", T0.date())
    w = place(tmp_path, Theirs(), rules=TradeRules.from_env({"TE_STRATEGY": START_II, "TE_SENSEX_STEPS": "off"}.get))

    class Options:
        async def resolve(self, u, strike, kind, expiry, day):
            return contract(underlying=u, strike=strike, option_type=kind, expiry=day, exchange="BFO", tradingsymbol=f"{u}{strike}", token=777, lot_size=20)
    w.trader.instruments = Options()

    async def go():
        w.post(1, "BUY SENSEX 79000 PE 21 DEC @95 TARGET 110/130 SL 80")
        await w.poll()
        await price(w, 98, 777)
        await settle(w)
        assert w.live().held == 60 and w.live().trade.stop < D(80)   # three lots, the emergency stop
        b, s = w.theirs.placed
        assert (b["exchange"], b["quantity"], s["exchange"], s["quantity"], s["trigger_price"]) == ("BFO", 20, "BFO", 20, D(80))
    run(go())


def test_a_refused_stop_order_is_tried_again_and_said_aloud(tmp_path):
    w = place(tmp_path, Theirs())
    w.theirs.reject_stops = True

    async def go():
        real = w.theirs.place

        async def margin(**kw):                                      # refused for another reason than the price
            oid = await real(**kw)
            if kw["side"] == "SELL":
                w.theirs.orders_[oid]["status_message"] = "Insufficient funds"
            return oid
        w.theirs.place = margin
        await buy_ours(w)
        await settle(w)
        assert len(sells(w)) == 3 and all(o["order_type"] == "SL" for o in sells(w))
        assert "NO STOP ORDER yet at the teacher's SL ₹80.00: Insufficient funds" in said(w)[0] and row(w)["stop_state"] == "PLACE"
        await watch(w)
        assert len(sells(w)) == 6 and len(said(w)) == 1              # tried again, said once
        await watch(w)
        assert len(sells(w)) == 6                                    # not before ten seconds are over
        w.theirs.reject_stops = False
        await watch(w, 4)
        assert len(sells(w)) == 7 and said(w)[1:] == ["the stop order of NIFTY 26000 CE 22 Dec at ₹80.00 is now in place."]
        assert row(w)["stop_state"] == "WORKING" and w.theirs.stop()["status"] == "TRIGGER PENDING"
        assert len({o["tag"] for o in w.theirs.placed}) == 8         # no tag twice
    run(go())


def test_a_stop_order_zerodha_never_takes(tmp_path):
    class Refuses(Theirs):
        async def place(self, **kw):
            if kw["side"] == "SELL":
                self.placed.append(kw)
                raise NO("no stop orders today", status=400)
            return await super().place(**kw)
    w = place(tmp_path, Refuses())

    async def go():
        await buy_ours(w)
        await settle(w)
        await watch(w, 80)
        assert len(sells(w)) == 3 + 30 and len(said(w)) == 2 and "still has NO STOP ORDER: no stop orders today" in said(w)[1]
        assert "place one at ₹80.00" in said(w)[1] and not w.trader.partner.stops
    run(go())


@pytest.mark.parametrize("known", [True, False])
def test_the_price_is_through_the_stop_already(tmp_path, known):
    """No stop order can stand above the price: it goes out as the exchange would have released it, at the same limit."""
    w = place(tmp_path, Theirs())

    async def go():
        real = w.theirs.place

        async def falls(**kw):
            if kw["side"] == "BUY":
                oid = await real(**kw)
                if known:
                    w.feed.latest[TOKEN] = tr.Quote(w.now, D(79), D(79), D("79.5"))
                else:
                    w.now += timedelta(seconds=60)                   # no fresh price: Zerodha's word tells it
                return oid
            if kw["order_type"] == "SL":
                w.theirs.placed.append(kw)
                raise NO("Trigger price for stoploss orders need to be higher than the LTP for buys, and lower than the LTP for sells.", status=400)
            return await real(**kw)
        w.theirs.place = falls
        await buy_ours(w)
        await settle(w)
        last = sells(w)[-1]
        assert (last["order_type"], last["price"], last["quantity"], last.get("trigger_price")) == ("LIMIT", D(76), 65, None)
        assert len(sells(w)) == 2 - known and w.theirs.position == 0
        await watch(w)
        assert "sold NIFTY 26000 CE 22 Dec · 65 at ₹76.50, the teacher's SL was reached." == said(w)[-1] and not w.trader.partner.stops
    run(go())


@pytest.mark.parametrize("fresh", [True, False])
@pytest.mark.parametrize("words", ["Trigger price is not a multiple of tick size.", "Trigger price for stoploss orders need to be higher than the "
                                   "LTP for buys, and lower than the LTP for sells."])
def test_a_refusal_never_sells_while_the_price_stands_above_the_sl(tmp_path, words, fresh):
    """Only Zerodha's own "lower than the LTP" with no price to hold against it counts as reached."""
    class Refuses(Theirs):
        async def place(self, **kw):
            if kw["side"] == "SELL" and kw["order_type"] == "SL":
                self.placed.append(kw)
                raise NO(words, status=400)
            oid = await super().place(**kw)
            if kw["side"] == "BUY" and not fresh:
                w.now += timedelta(seconds=60)
            return oid
    w = place(tmp_path, Refuses())

    async def go():
        await buy_ours(w)
        await settle(w)
        reached = not fresh and "LTP" in words
        assert [o["order_type"] for o in sells(w)] == (["SL", "LIMIT"] if reached else ["SL"] * 3)
        assert w.theirs.position == (0 if reached else 65) and ("NO STOP ORDER yet" in said(w)[0]) != reached
    run(go())


@pytest.mark.parametrize("arrived", [True, False])
@pytest.mark.parametrize("hidden", [0, 9])
def test_the_reply_to_the_stop_order_is_lost(tmp_path, arrived, hidden):
    class Lossy(Theirs):
        lost = 0

        async def place(self, **kw):
            if kw["side"] == "BUY" or self.lost:
                return await super().place(**kw)
            self.lost += 1
            if arrived:
                await super().place(**kw)
            else:
                self.placed.append(kw)
            self.hide_orders = hidden
            raise NO("no answer from Kite (ReadTimeout)", certainty="AMBIGUOUS")
    w = place(tmp_path, Lossy())

    async def go():
        await buy_ours(w)
        await settle(w)
        if arrived and not hidden:
            assert "Stop order at the teacher's SL" in said(w)[0]
        else:
            assert "NO STOP ORDER yet" in said(w)[0] and "reply was lost" in said(w)[0]
        await watch(w, 8)
        assert len(sells(w)) == 1                                    # not sent again before it is sure
        await watch(w, 12)
        assert len(sells(w)) == (1 if arrived else 2) and row(w)["stop_state"] == "WORKING"
        working = [o for o in w.theirs.orders_.values() if o["transaction_type"] == "SELL" and o["status"] == "TRIGGER PENDING"]
        assert len(working) == 1 and working[0]["order_id"] == row(w)["stop_order"]
        assert len(said(w)) == (1 if arrived and not hidden else 2) and (len(said(w)) == 1 or "is now in place" in said(w)[1])
    run(go())


def test_they_move_the_stop_order_and_sell_by_it(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        o = w.theirs.stop()
        for px in (90, 100, 108):
            o["price"], o["trigger_price"] = float(px), float(px)
            await watch(w, 2)
        o["order_type"], o["status"], o["price"] = "LIMIT", "OPEN", 115.0                      # now a sale at their price
        await watch(w, 10)
        assert len(said(w)) == 1 and len(w.theirs.placed) == 2 and o["status"] == "OPEN"      # none of our business
        w.theirs._fill(o, 65, 115.0)
        await watch(w, 2)
        assert said(w)[1:] == ["sold NIFTY 26000 CE 22 Dec · 65 at ₹115.00, by their change of the stop order."]
    run(go())


def test_they_raise_only_the_trigger(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        o = w.theirs.stop()
        o["trigger_price"] = 100.0
        await watch(w, 3)
        w.theirs._fill(o, 65, 99.5)
        await watch(w)
        assert said(w)[1:] == ["sold NIFTY 26000 CE 22 Dec · 65 at ₹99.50, by their change of the stop order."]
    run(go())


@pytest.mark.parametrize("then", ["sold", "nothing", "own_order"])
def test_they_cancel_the_stop_order(tmp_path, then):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        w.theirs.stop()["status"] = "CANCELLED"
        await watch(w, 2)
        assert len(said(w)) == 1
        if then == "sold":
            await w.theirs.by_hand("SELL", 65)
        elif then == "own_order":
            await w.theirs.by_hand("SELL", 65, status="TRIGGER PENDING")
        await watch(w, 5)
        assert dict(sold=["they sold NIFTY 26000 CE 22 Dec themselves."], own_order=[],
                    nothing=["the stop order of NIFTY 26000 CE 22 Dec was cancelled in their account. It is not placed again: they hold it without a stop."]
                    )[then] == said(w)[1:]
        assert len(sells(w)) == 1 and not w.trader.partner.stops and row(w)["stop_state"] == ""
    run(go())


@pytest.mark.parametrize("book_knows,looks", [(True, 2), (False, 5)])
def test_a_stop_order_with_nothing_to_sell_is_cancelled(tmp_path, book_knows, looks):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        await watch(w, 2)
        if book_knows:
            await w.theirs.by_hand("SELL", 65)                       # (Zerodha takes a second sale only with much money in the account)
        else:
            w.theirs.trades_.clear()                                 # the position is gone without an order in the list
        w.theirs.over = 0
        await watch(w, looks - 1)
        assert w.theirs.stop()["status"] == "TRIGGER PENDING"
        await watch(w)
        assert w.theirs.stop()["status"] == "CANCELLED" and "no longer hold" in said(w)[-1] and "our stop order is cancelled" in said(w)[-1]
        await watch(w, 3)
        assert len(said(w)) == 2 and len(sells(w)) == 1 and not w.trader.partner.stops
    run(go())


def test_positions_that_lag_or_cannot_be_read_cancel_nothing(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        real, answers = w.theirs.positions, []

        async def positions():
            return answers.pop(0) if answers else await real()
        w.theirs.positions = positions
        await buy_ours(w)
        await settle(w)
        for bad in ([{"net": []}] * 4, [{"net": None}] * 9, [{}] * 9):
            answers[:] = bad
            await watch(w, len(bad))
            assert w.theirs.stop()["status"] == "TRIGGER PENDING" and len(said(w)) == 1
            await watch(w)
        w.theirs.hide_orders = 60                                    # an order list that leaves out what was seen before
        await watch(w, 30)
        assert w.theirs.stop()["status"] == "TRIGGER PENDING" and len(said(w)) == 1 and len(sells(w)) == 1
    run(go())


def test_an_account_that_moves_back_in_time_cancels_nothing(tmp_path):
    """Zerodha's answers of a moment before the buy: unfilled in the orders, nothing in the positions."""
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        await watch(w, 2)
        orders, positions = w.theirs.orders, w.theirs.positions

        async def before():
            return [{**o, "filled_quantity": 0, "status": "OPEN"} if o["transaction_type"] == "BUY" else o for o in await orders()]

        async def none():
            return {"net": []}
        w.theirs.orders, w.theirs.positions = before, none
        await watch(w, 10)
        assert w.theirs.stop()["status"] == "TRIGGER PENDING" and len(said(w)) == 1
        w.theirs.orders, w.theirs.positions = orders, positions
        await watch(w, 5)
        assert w.theirs.stop()["status"] == "TRIGGER PENDING" and len(w.trader.partner.stops) == 1
    run(go())


def test_a_missing_stop_waits_for_positions_that_lag(tmp_path):
    """No stop order yet and the positions do not show the buy: wait. Neither placed blindly nor given up."""
    class Lags(Theirs):
        hidden = False

        async def positions(self):
            return {"net": []} if self.hidden else await super().positions()

        async def place(self, **kw):
            if kw["side"] == "SELL" and len([o for o in self.placed if o["side"] == "SELL"]) < 3:
                self.placed.append(kw)
                raise NO("busy", status=400)
            return await super().place(**kw)
    w = place(tmp_path, Lags())

    async def go():
        await buy_ours(w)
        await settle(w)
        assert len(sells(w)) == 3 and "NO STOP ORDER yet" in said(w)[0]
        w.theirs.hidden = True
        await watch(w, 25)
        assert len(sells(w)) == 3 and len(said(w)) == 2 and "do not agree" in said(w)[1] and w.trader.partner.stops
        w.theirs.hidden = False
        await watch(w)
        assert len(sells(w)) == 4 and "is now in place" in said(w)[-1]
    run(go())


def test_their_prices_go_on_when_our_trade_on_that_option_ends(tmp_path):
    """The same option, ours held, theirs still watched: our sale must not cut the prices they wait for."""
    w = place(tmp_path, Theirs(), first=True)

    async def go():
        await buy_ours(w)
        await settle(w)
        w.post(2, CALL)
        await w.poll()
        await settle(w)
        w.feed.latest[TOKEN] = q = tr.Quote(w.now, D(104), D(103), D(104), 1, ((500, D(103)),), ((500, D(104)),))
        assert list(w.trader.partner.alone) == [f"{CH}:2"] and TOKEN in w.feed.tokens
        w.live().trade.state = CLOSED
        await w.trader.unsubscribe_if_unused(w.live())
        assert TOKEN in w.feed.tokens and w.feed.latest[TOKEN] is q
        w.trader.partner._end_watch(w.trader.partner.alone[f"{CH}:2"], "entry_wait_over")
        await settle(w)
        assert TOKEN not in w.feed.tokens                            # nobody needs it any more
    run(go())


def test_both_sold_is_said_aloud(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        await w.theirs.by_hand("SELL", 65)
        w.theirs.strict = True
        w.theirs.trigger_stop(79.0)
        w.theirs.over = 0
        await watch(w)
        assert "The account is now SHORT 65" in said(w)[-1] and "Buy it back" in said(w)[-1]
    run(go())


def test_a_stop_that_is_reached_and_not_sold(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        w.theirs.stop()["status"] = "OPEN"                           # released, its limit not reached by any buyer
        await watch(w, 2)
        assert len(said(w)) == 1
        await watch(w, 5)
        assert len(said(w)) == 2 and "NOT SOLD yet: the order waits at ₹76.00" in said(w)[1]
        w.theirs._fill(w.theirs.stop(), 65, 76.0)
        await watch(w)
        assert "sold NIFTY 26000 CE 22 Dec · 65 at ₹76.00, the teacher's SL was reached" in said(w)[-1]
    run(go())


def test_a_stop_refused_a_moment_later_is_placed_again(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        w.theirs.stop().update(status="REJECTED", status_message="late")
        await watch(w)
        assert len(sells(w)) == 2 and w.theirs.stop()["status"] == "TRIGGER PENDING" and row(w)["stop_order"] == w.theirs.stop()["order_id"]
    run(go())


@pytest.mark.parametrize("when", ["working", "placed_not_saved", "not_placed", "sold_meanwhile", "they_sold", "own_order", "yesterday"])
def test_a_restart_with_a_stop_order(tmp_path, when):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        if when in ("placed_not_saved", "not_placed", "they_sold", "own_order"):
            w.store.db.execute("UPDATE tt_partner SET stop_state='PLACE', stop_order=NULL")
        if when in ("not_placed", "they_sold", "own_order"):
            w.theirs.stop()["status"] = "CANCELLED"
        if when == "they_sold":
            await w.theirs.by_hand("SELL", 65)
        if when == "own_order":
            await w.theirs.by_hand("SELL", 65, status="TRIGGER PENDING")
        if when == "sold_meanwhile":
            w.theirs.trigger_stop(79.5)
        if when == "yesterday":
            w.store.db.execute("UPDATE tt_partner SET day='2026-12-18'")
            w.theirs.stop()["status"] = "CANCELLED"                  # the exchange ended it in the evening
        w.now += timedelta(seconds=40)
        desk(w)
        w.t.extra += 40
        await w.trader.partner.keep(w.now)
        await watch(w, 4)
        assert len(buys(w)) == 1 and len(sells(w)) == 1 + (when == "not_placed")
        assert len({o["tag"] for o in w.theirs.placed}) == len(w.theirs.placed)
        assert bool(w.trader.partner.stops) == (when in ("working", "placed_not_saved", "not_placed"))
        assert row(w)["stop_state"] == ("WORKING" if w.trader.partner.stops else "")
        if when == "sold_meanwhile":
            assert "sold NIFTY 26000 CE" in said(w)[-1]
        working = [o for o in w.theirs.orders_.values() if o["tag"] and o["status"] not in tk.DONE_STATUSES]
        assert len(working) == bool(w.trader.partner.stops)
    run(go())


def test_the_evening(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        w.now = w.now.replace(hour=15, minute=15)
        await watch(w, 5)
        assert len(said(w)) == 2 and "they still hold NIFTY 26000 CE 22 Dec. The stop order ends with today's market" in said(w)[1]
        w.now = w.now.replace(hour=15, minute=30)
        w.theirs.stop()["status"] = "CANCELLED"                      # the exchange ends the day's orders
        await watch(w, 5)
        assert len(said(w)) == 2 and not w.trader.partner.stops and row(w)["stop_note"] == "the day ended"
    run(go())


def test_no_look_at_their_account_without_a_reason(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        calls = []
        real = w.theirs.orders

        async def orders():
            calls.append(1)
            return await real()
        w.theirs.orders = orders
        await w.trader.partner.keep(w.now)
        await watch(w, 5)
        assert not calls and not w.theirs.reads
    run(go())


def test_their_login_ends_while_a_stop_order_works(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        w.theirs.denied = True
        await watch(w, 5)
        assert len(said(w)) == 2 and "cannot be watched now, Zerodha no longer accepts their Kite login" in said(w)[1]
        assert w.trader.partner.stops and len(sells(w)) == 1
    run(go())


# ============================================================================= random days
@pytest.mark.parametrize("seed", range(60))
def test_random_days(tmp_path, seed):
    """Four calls for two slots, prices, their own orders and changes of the stop order, errors, lost replies, refusals and
    restarts at random. Never a second buy on a call, never one on an option they held or had an order on, never beyond their
    cash, never sell orders beyond the holding (checked in FakeKite at every step), one lot, the stop at the teacher's SL, and in
    the end every option they hold has one working stop order or the group was told."""
    rnd = random.Random(seed)
    theirs = Theirs(cash=float(rnd.choice([5000, 7000, 14000, 30000, 100000])))
    theirs.buy_fill = rnd.choice(["complete", "complete", "complete", "partial", "none"])
    first = rnd.random() < .5                                        # call 1 is the day's first
    w = place(tmp_path, theirs, first=first)
    if rnd.random() < .2:
        w.fake.cash = 500.0                                          # we have no money ourselves
    real, bad = theirs.place, []
    calls = [(1, CALL, TOKEN, SYM), (2, CALL2, TOKEN2, SYM2), (3, CALL3, TOKEN3, SYM3), (4, "FRESH " + CALL3.replace("SL 80", "SL 82"), TOKEN3, SYM3)]
    net = lambda sym: sum(t["quantity"] * (1 if t["transaction_type"] == "BUY" else -1) for t in theirs.trades_ if t["tradingsymbol"] == sym)
    ours_working = lambda sym=None: [o for o in theirs.orders_.values() if o["tag"] and o["status"] not in tk.DONE_STATUSES
                                     and sym in (None, o["tradingsymbol"])]

    async def watched(**kw):
        sym = kw["tradingsymbol"]
        if kw["side"] == "BUY":
            if net(sym) or any(o["tradingsymbol"] == sym and o["status"] not in tk.DONE_STATUSES for o in theirs.orders_.values()):
                bad.append("on top")
            spent = sum(o["filled_quantity"] * o["average_price"] * (1 if o["transaction_type"] == "BUY" else -1) for o in theirs.orders_.values())
            if spent + kw["quantity"] * float(kw["price"]) > theirs.cash:
                bad.append("money")
        elif kw["quantity"] > net(sym) - sum(o["quantity"] - o["filled_quantity"] for o in theirs.orders_.values() if o["tradingsymbol"] == sym
                                             and o["transaction_type"] == "SELL" and o["status"] not in tk.DONE_STATUSES):
            bad.append("sells too much")
        if rnd.random() < .1:
            raise NO("refused", status=400)
        if rnd.random() < .15:
            theirs.ambiguous_next_place = True
        return await real(**kw)
    theirs.place = watched

    async def their_hand():
        r, stops = rnd.random(), ours_working()
        stops = [o for o in stops if o["transaction_type"] == "SELL"]
        if r < .25 and stops:                                        # they sell by the stop order
            o = rnd.choice(stops)
            o["price"], o["trigger_price"], o["order_type"] = 101.0, None, "LIMIT"
            theirs._fill(o, o["quantity"], 101.0)
        elif r < .4 and stops:                                       # ... or cancel it, and sell or do not
            o = rnd.choice(stops)
            o["status"] = "CANCELLED"
            if rnd.random() < .7 and net(o["tradingsymbol"]) > 0:
                await theirs.by_hand("SELL", net(o["tradingsymbol"]), o["tradingsymbol"])
        elif r < .5 and stops:
            o = rnd.choice(stops)
            o["price"], o["trigger_price"] = 99.0, 99.0
        elif r < .6:
            await theirs.by_hand(sym=rnd.choice([SYM, SYM2, SYM3]))

    async def go():
        async def hook(clock):
            r = rnd.random()
            if r < .06:
                await their_hand()
            elif r < .09:
                theirs.fail = [NO("no answer from Kite (ReadTimeout)", certainty="AMBIGUOUS")]
            elif r < .12:
                theirs.hide_orders = rnd.randint(1, 3)
            elif r < .3:
                for tok in (TOKEN, TOKEN2, TOKEN3):
                    q = w.feed.latest.get(tok)
                    if q is not None:
                        px = D(rnd.randint(94, 103))
                        w.feed.latest[tok] = dataclasses.replace(q, ltp=px, ask=px, asks=((rnd.choice([40, 70, 500]), px),))
        w.t.hook = hook

        async def restart():
            old = w.trader.partner
            for task in list(old.tasks):
                task.cancel()
            await asyncio.gather(*old.tasks, return_exceptions=True)
            w.now += timedelta(seconds=30)
            w.t.extra += 30
            desk(w)
            await w.trader.partner.keep(w.now)
        for mid, text, tok, _ in calls:
            w.post(mid, text)
            await w.poll()
            await price(w, 98, tok)
            for _ in range(rnd.randint(0, 60)):
                await asyncio.sleep(0)
            if rnd.random() < .3:                                    # the process dies and starts again
                await restart()
        for _ in range(25):
            await price(w, rnd.randint(94, 103), rnd.choice([TOKEN, TOKEN2, TOKEN3]))
            await watch(w)
            if rnd.random() < .1:
                await their_hand()
            if rnd.random() < .05:
                await restart()
        w.t.hook = None
        theirs.place, theirs.fail, theirs.hide_orders = real, [], 0
        await watch(w, 250)
        await settle(w)
    run(go())
    assert not bad
    tags = [o["tag"] for o in theirs.placed]
    assert len(tags) == len(set(tags)) and all(o["quantity"] <= 65 for o in theirs.placed)
    assert all((o["side"], o["order_type"]) == ("BUY", "LIMIT") or o["order_type"] == "SL" or o["price"] in (D(76), D("77.9")) for o in theirs.placed)
    texts = " ".join(said(w))
    assert not first or tb.order_tag(f"partner:{CH}:1", "B", 1) not in tags
    for r in map(dict, w.store.db.execute("SELECT * FROM tt_partner")):      # what is written down is what Zerodha did
        key, sym = f"partner:{r['call_id']}", json.loads(r["contract"])["tradingsymbol"]
        got = sum(o["filled_quantity"] for o in theirs.orders_.values() if o["tag"] == tb.order_tag(key, "B", 1))
        assert r["state"] in ("BOUGHT", "NOT_BOUGHT", "UNCLEAR", "WATCHING") and (r["filled"] == got or r["state"] == "UNCLEAR"), r
        stops = [o for o in theirs.orders_.values() if str(o["tag"]).startswith((tb.tag_prefix(key) + "S", tb.tag_prefix(key) + "X"))]
        assert {float(o["trigger_price"]) for o in stops if o["trigger_price"] is not None} <= {80.0, 82.0, 99.0}
        assert len([o for o in stops if o["status"] not in tk.DONE_STATUSES]) == (r["stop_state"] == "WORKING"), r
        if r["state"] == "BOUGHT" and net(sym) >= r["filled"] and not ours_working(sym):
            assert "without a stop" in texts or "NO STOP ORDER" in texts or r["stop_note"] in ("they have a sell order of their own", "sold", "they sold it"), r
        assert r["stop_state"] != "PLACE", r


def test_the_trial_sends_nothing(tmp_path):
    w = place(tmp_path, Theirs(), mode="trial")

    async def go():
        await buy_ours(w)
        await settle(w)
        assert not w.theirs.placed and row(w)["state"] == "TRIAL" and row(w)["qty"] == 65 and not w.trader.partner.stops
        assert "on paper, no order sent. NIFTY 26000 CE 22 Dec · 65 would have been bought at about ₹98.00, with a stop order at ₹80.00" in said(w)[0]
    run(go())


@pytest.mark.parametrize("mode", ["trial", "on"])
def test_all_on_paper_never_touches_their_account(tmp_path, mode):
    """TE_MODE=paper: the calls are bought for them on paper, without a login of theirs, and nothing reaches Zerodha."""
    from teacher_broker import PaperBroker
    w = World(tmp_path, mode="paper", broker=None, rules=RULES)
    w.trader.broker = PaperBroker(w.trader.wallet)
    w.trader.oi_signal = lambda *_: 1
    w.trader.index_history.entry = lambda *a: GO
    w.t, w.theirs = Clock(), Theirs()
    real = w.ledger.day_calls
    w.ledger.day_calls = lambda day: [dict(call_id=f"{CH}:0", message_id=0), *real(day)]

    def no_login(now):
        raise AssertionError("their login was asked for")
    p = desk(w, mode, no_login)
    w.store.db.execute("INSERT INTO tt_partner(call_id,day,what,contract,levels,received,alone,state,at,updated,stop_state,stop_order)"
                       " VALUES('x','2026-12-21','NIFTY','{}','{}','',1,'BOUGHT','','','WORKING','7')")
    p = desk(w, mode, no_login)                                      # a real order left on the books: not taken up

    async def go():
        await p.keep(w.now)
        w.post(1, CALL)
        await w.poll()
        await settle(w)
        assert not w.logins and f"{CH}:1" in p.alone
        await price(w, 200)                                          # far above his range: not bought
        await settle(w)
        assert row(w)["state"] == "WATCHING"
        await again(w, 98, times=2)
        await p.keep(w.now)
        await watch(w, 3)
        assert row(w)["state"] == "TRIAL" and row(w)["qty"] == 65 and not p.alone and not p.stops
        assert sum("on paper, no order sent. NIFTY 26000 CE 22 Dec" in x for x in said(w)) == 1
        assert not w.logins and not w.theirs.placed and not w.theirs.reads
        x = w.store.db.execute("SELECT state, stop_state, stop_order FROM tt_partner WHERE call_id='x'").fetchone()
        assert tuple(x) == ("BOUGHT", "WORKING", "7")
        assert w.live(1).held > 0                                    # our own paper trade goes on as before
    run(go())


# ============================================================================= the connection lets nothing else out
def rest(handler, cls=tp.PartnerRest):
    http = lambda: httpx.AsyncClient(base_url="https://kite.test", transport=httpx.MockTransport(handler))
    return cls(tk.KiteConfig("k", "tok"), read_http=http(), order_http=http())


def test_only_a_limit_buy_the_announced_sale_and_their_cancel_can_leave():
    seen, book = [], {"77": {"order_id": "77", "transaction_type": "SELL", "tag": None, "status": "OPEN"},
                      "78": {"order_id": "78", "transaction_type": "BUY", "tag": None, "status": "OPEN"},
                      "79": {"order_id": "79", "transaction_type": "BUY", "tag": tb.order_tag("x", "B", 1), "status": "OPEN"}}

    def handler(req):
        if req.method == "GET":
            oid = req.url.path.rsplit("/", 1)[1]
            return httpx.Response(200, json={"data": [book[oid]] if oid in book else {"user_id": "AB1234"}})
        seen.append((req.method, req.url.path, req.content.decode()))
        return httpx.Response(200, json={"data": {"order_id": "501"}})

    async def go():
        r = rest(handler)
        base = dict(exchange="NFO", tradingsymbol=SYM, quantity=65, price=D(100), product="NRML", tag=tb.order_tag("x", "B", 1))
        for kw in (dict(side="SELL", order_type="LIMIT"), dict(side="SELL", order_type="SL", trigger_price=D(99)),
                   dict(side="BUY", order_type="SL", trigger_price=D(99)), dict(side="BUY", order_type="LIMIT", tag="")):
            with pytest.raises(tk.KiteError) as e:
                await r.place(**{**base, **kw})
            assert e.value.certainty == "NOT_SENT"
        for coro in (r.modify("501", price=D(1)), r.cancel("77"), r.cancel("78"),
                     r._call(r.orders_http, "POST", "/orders/amo", data={"transaction_type": "BUY", "order_type": "LIMIT", "tag": base["tag"]}),
                     r._call(r.orders_http, "POST", "/gtt/triggers", data={}), r._call(r.orders_http, "PUT", "/portfolio/positions", data={}),
                     r._call(r.orders_http, "DELETE", "/session/token")):
            with pytest.raises(tk.KiteError) as e:
                await coro
            assert e.value.certainty == "NOT_SENT"
        assert seen == []
        assert await r.place(side="BUY", order_type="LIMIT", **base) == "501"
        await r.cancel("501")
        await r.cancel("79")                                         # a buy of ours from before a restart
        assert [(m, p) for m, p, _ in seen] == [("POST", "/orders/regular"), ("DELETE", "/orders/regular/501"), ("DELETE", "/orders/regular/79")]
        assert "transaction_type=BUY" in seen[0][2] and "order_type=LIMIT" in seen[0][2] and "product=NRML" in seen[0][2]
        # a sell order: only the very one announced, and only once
        del seen[:]
        c, sl = contract(), dict(base, side="SELL", order_type="SL", price=D(76), trigger_price=D(80), tag=tb.order_tag("x", "S", 1))
        r.allow(c, 65, "NRML", D(76), D(80))
        for other in (dict(quantity=130), dict(price=D(75)), dict(trigger_price=D(81)), dict(product="MIS"), dict(tradingsymbol=SYM2), dict(exchange="BFO"),
                      dict(order_type="LIMIT"), dict(tag=""), dict(tag="mine")):
            with pytest.raises(tk.KiteError) as e:
                await r.place(**{**sl, **other})
            assert e.value.certainty == "NOT_SENT"
        assert seen == [] and await r.place(**sl) == "501"
        assert "transaction_type=SELL" in seen[0][2] and "trigger_price=80.00" in seen[0][2] and "price=76.00" in seen[0][2] and "quantity=65" in seen[0][2]
        with pytest.raises(tk.KiteError):
            await r.place(**sl)                                      # used up
        r.allow(c, 65, "NRML", D(76), None)                          # the price is through already: a limit sale, nothing else
        with pytest.raises(tk.KiteError):
            await r.place(**sl)
        assert await r.place(**{**sl, "order_type": "LIMIT"}) == "501" and "order_type=LIMIT" in seen[1][2] and "trigger" not in seen[1][2]
        assert len(seen) == 2
        await r.close()
        no_route = tp.PartnerRest(tk.KiteConfig("k", "tok"), read_http=httpx.AsyncClient(transport=httpx.MockTransport(handler)), require_proxy=False)
        with pytest.raises(tk.KiteError) as e:                       # without an order route nothing leaves, whatever is asked
            await no_route.place(side="BUY", order_type="LIMIT", **base)
        assert e.value.certainty == "NOT_SENT"
        await no_route.close()
    run(go())


# ============================================================================= settings, login file, check
def test_the_settings():
    of = lambda **kw: tp.PartnerSettings.from_env(kw.get)
    assert of() == tp.PartnerSettings("on", "NRML") == of(TE_PARTNER_BUYS="on") and tp.PartnerSettings().mode == "off"
    assert of(TE_PARTNER_BUYS="off") == tp.PartnerSettings("off") and of(TE_PARTNER_BUYS="off").text() == ""
    assert of(TE_PARTNER_BUYS=" ON ") == tp.PartnerSettings("on") and "one lot of each NIFTY and SENSEX call" in of(TE_PARTNER_BUYS="on").text()
    assert "stop order at the teacher's SL" in of(TE_PARTNER_BUYS="on").text() and "no order is sent" in of(TE_PARTNER_BUYS="trial").text()
    assert of(TE_PARTNER_BUYS="trial").mode == "trial" and of(TE_PARTNER_BUYS="on", TE_PARTNER_PRODUCT="mis").product == "MIS"
    for bad in (dict(TE_PARTNER_BUYS="yes please"), dict(TE_PARTNER_BUYS="on", TE_PARTNER_PRODUCT="CNC")):
        assert of(**bad).mode == "off" and "bad setting" in of(**bad).text()                  # off, said, and our trader still starts


NOW = datetime(2026, 12, 30, 9, 5, tzinfo=IST)
KEPT = {"access_token": "SECRET", "account": "AB***34", "user": "ab1234", "login_at": "2026-12-30T08:10:00+05:30", "expires_at": "2026-12-31T06:00:00+05:30"}


def files(tmp_path, **kw):
    env = {"PARTNER_KITE_API_KEY": "pk", "PARTNER_KITE_USER_ID": "AB1234", "KITE_ORDER_PROXY_URL": "http://owner", **kw}
    (tmp_path / "python-engine").mkdir(exist_ok=True)
    (tmp_path / ".env").write_text("\n".join(f"{k}={v}" for k, v in env.items() if v), encoding="utf-8")
    return tmp_path


def docker(kept=KEPT, code=0, err=b""):
    return lambda *a, **kw: SimpleNamespace(returncode=code, stdout=json.dumps(kept).encode() if not isinstance(kept, bytes) else kept, stderr=err)


def test_the_login_the_engine_keeps(tmp_path):
    got = tp.load_login(NOW, files(tmp_path), docker())
    assert (got.cfg.api_key, got.cfg.access_token, got.cfg.order_proxy, got.user, got.own_route) == ("pk", "SECRET", "http://owner", "AB1234", False)
    assert got.cfg.read_base == tk.KITE_API and "SECRET" not in repr(got) + repr(got.cfg)
    own = tp.load_login(NOW, files(tmp_path, PARTNER_KITE_ORDER_PROXY_URL="http://theirs"), docker())
    assert own.cfg.order_proxy == "http://theirs" and own.own_route
    cases = [(docker(code=1, err=b"cat: /data/x: No such file or directory"), {}, "has not logged in"), (docker(code=1), {}, "is Docker running"),
             (docker(b"{"), {}, "unreadable"), (docker({k: v for k, v in KEPT.items() if k != "user"}), {}, "unreadable"),
             (docker({**KEPT, "user": "ZZ1"}), {}, "another account's"), (docker({**KEPT, "access_token": ""}), {}, "has not logged in"),
             (docker({**KEPT, "expires_at": "2026-12-30T06:00:00+05:30"}), {}, "has not logged in"),
             (docker({**KEPT, "expires_at": "2026-12-31T06:00:00"}), {}, "unreadable"),
             (docker(), {"PARTNER_KITE_API_KEY": ""}, "not set up"), (docker(), {"PARTNER_KITE_USER_ID": ""}, "not set up")]
    for runner, env, words in cases:
        with pytest.raises(tk.KiteError) as e:
            tp.load_login(NOW, files(tmp_path, **env), runner)
        assert words in str(e.value) and "SECRET" not in str(e.value)


def test_the_check_sends_nothing():
    async def go():
        assert await tp.check(tp.PartnerSettings(), NOW) == ["Partner buys (TE_PARTNER_BUYS): off"]
        on, good = tp.PartnerSettings("on"), Theirs()
        lines = await tp.check(on, NOW, load=lambda now: login(), connect=lambda cfg: good)
        assert lines[-1].startswith("Partner ready") and "the owner's address" in lines[1] and good.closed and not good.placed
        for no in ("SL", "LIMIT"):
            less = Theirs()

            async def profile(*, via_proxy=False, no=no):
                return {"user_id": "AB1234", "exchanges": ["NFO", "BFO"], "products": ["NRML"], "order_types": [x for x in ("LIMIT", "SL") if x != no]}
            less.profile = profile
            assert "limit and stop orders are not allowed" in (await tp.check(on, NOW, load=lambda now: login(), connect=lambda cfg: less))[-1]
        wrong = Theirs(rows=[{**HELD, "quantity": -65}])
        wrong.user = "ZZ9999"
        lines = await tp.check(on, NOW, load=lambda now: login(), connect=lambda cfg: wrong)
        assert [x for x in lines if "NOT READY" in x] == ["Partner NOT READY: the login is another account's",
                                                         "Partner NOT READY: their free money cannot be told for sure"]

        def none(now):
            raise NO("the partner has not logged in to Kite today")
        assert (await tp.check(on, NOW, load=none))[-1] == "Partner NOT READY: the partner has not logged in to Kite today"
    run(go())


def test_closing_waits_for_an_order_under_way(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        assert w.trader.partner.tasks
        await w.trader.partner.close()
        assert row(w)["state"] == "BOUGHT" and w.theirs.closed and not w.trader.partner.tasks
    run(go())
