"""TE_PARTNER_BUYS: what our real money buys on a call is bought in the partner's own account too. Buying only, at most one
order a call, never when they hold the option or lack the money, and our own trades never notice. No network."""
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
import teacher_partner as tp
import teacher_trade
import teacher_trader as tr
from teacher_trade import CLOSED, IST, OPEN, START_II, TradeRules
from tests.test_teacher_deleted_call import delete
from tests.test_teacher_sensex_paper import GO
from tests.test_teacher_trader import (CALL, CALL2, CH, LOT, SYM, SYM2, T0, TOKEN, TOKEN2, FakeKite, TwoKite, World, _kb,  # noqa: F401
                                       _never_more_sell_orders_than_held, contract, run)

RULES = TradeRules.from_env({"TE_STRATEGY": START_II}.get)
KEY = f"partner:{CH}:1"
NO = tk.KiteError


class Theirs(FakeKite):
    """The partner's Zerodha: positions in any product, their own orders, a profile."""

    def __init__(self, cash=100000.0, rows=()):
        super().__init__(cash)
        self.rows, self.user, self.denied, self.closed = [dict(r) for r in rows], "AB1234", False, False
        self.reads, self.fail, self.on_look = 0, [], None

    async def profile(self, *, via_proxy=False):
        return {"user_id": self.user, "exchanges": ["NFO", "BFO"], "products": ["NRML", "MIS"], "order_types": ["LIMIT", "SL"]}

    async def close(self):
        self.closed = True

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


def place(tmp_path, theirs, mode="on", rules=RULES, name="w", ours=None, load=None, **kw):
    """A real-mode trader with a partner."""
    (tmp_path / name).mkdir(exist_ok=True)
    w = World(tmp_path / name, mode="real", rules=rules, broker=_kb(ours or TwoKite()))
    w.fake, w.theirs = w.trader.broker.rest, theirs
    w.trader.oi_signal = lambda *_: 1
    w.trader.index_history.entry = lambda *a: GO
    w.t = Clock()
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


async def buy_ours(w, px=98, mid=1, text=CALL, token=TOKEN):
    w.post(mid, text)
    await w.poll()
    await price(w, px, token)
    assert w.live(mid).trade.state == OPEN and w.live(mid).held > 0


def row(w, mid=1):
    r = w.store.db.execute("SELECT * FROM tt_partner WHERE call_id=?", (f"{CH}:{mid}",)).fetchone()
    return None if r is None else dict(r)


def said(w):
    return [x.split("Partner: ", 1)[1] for x in w.texts() if "Partner: " in x]


# ============================================================================= it buys the same
def test_the_same_option_the_same_lots_after_ours_and_nothing_else(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        assert [o["side"] for o in w.fake.placed] == ["BUY", "SELL"] and not w.theirs.placed      # ours and its stop order first
        await settle(w)
        o, = w.theirs.placed
        ours = w.fake.placed[0]
        assert {k: o[k] for k in ("exchange", "tradingsymbol", "side", "quantity", "order_type", "price")} == \
               {k: ours[k] for k in ("exchange", "tradingsymbol", "side", "quantity", "order_type", "price")}
        assert o["quantity"] == 130 and o["product"] == "NRML" and o["tag"] == tb.order_tag(KEY, "B", 1) != ours["tag"]
        r = row(w)
        assert (r["state"], r["qty"], r["filled"], D(r["value"]), r["limit_price"]) == ("BOUGHT", 130, 130, 98 * 130, "100.00")
        text, = said(w)
        assert text.startswith("bought NIFTY 26000 CE 22 Dec · 130 at ₹98.00.\n") and "teacher's SL ₹80.00" in text
        assert "no stop order" in text and "Selling is up to the partner" in text
        assert w.theirs.reads == 2                                   # two looks at their account
        # our trade goes on, is sold and booked: nothing more happens over there
        await price(w, 70)
        assert w.live().trade.state == CLOSED and len(w.theirs.placed) == 1 and w.theirs.position == 130
    run(go())


@pytest.mark.parametrize("mode,partner,there", [("paper", "on", False), ("real", "off", False), ("real", "trial", True), ("real", "on", True)])
def test_only_what_real_money_bought(tmp_path, monkeypatch, mode, partner, there):
    monkeypatch.setattr(tr, "TRADER_DB", tmp_path / "t.db")
    monkeypatch.setattr(tr.Ledger, "max_event", lambda self: 0)
    r = tr.Runtime(tr.TraderSettings(mode=mode), RULES, tp.PartnerSettings(partner))
    assert (r.trader.partner is not None) == there
    assert ("Partner" in r.partner_says) == there and (partner != "trial" or "no order is sent" in r.partner_says)
    assert tr.Runtime(tr.TraderSettings(mode=mode), RULES).trader.partner is None            # off unless it is said


def test_a_call_on_paper_or_not_bought_by_us_is_not_bought_for_them(tmp_path, monkeypatch):
    monkeypatch.setattr(teacher_trade, "SENSEX_PAPER_FROM", T0.date() - timedelta(days=5))
    monkeypatch.setattr(teacher_trade, "SENSEX_REAL_FROM", T0.date())
    monkeypatch.setattr(teacher_trade, "SENSEX_EXPIRY_ONLY_FROM", T0.date())
    poor = TwoKite()
    poor.cash = 500.0
    w = place(tmp_path, Theirs(), rules=TradeRules.from_env({"TE_STRATEGY": START_II}.get), ours=poor)

    class Options:
        async def resolve(self, u, strike, kind, expiry, day):
            return contract(underlying=u, strike=strike, option_type=kind, expiry=expiry, tradingsymbol=f"{u}{strike}")
    w.trader.instruments = Options()

    async def go():
        w.post(1, "BUY SENSEX 79000 PE 24 DEC @95 TARGET 110/130 SL 80")                     # on paper that day
        await w.poll()
        w.post(2, CALL)
        await w.poll()
        await price(w, 98)                                                                    # we have no money ourselves
        await settle(w)
        assert not w.fake.placed and not w.theirs.placed and not w.theirs.reads and not said(w)
        assert row(w, 1) is None and row(w, 2) is None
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


@pytest.mark.parametrize("cash,qty,words", [(100000, 130, None), (13100, 130, None), (13070, 65, "their money covers no more"),
                                            (6600, 65, "their money covers no more"), (6576, 0, "not enough free money (one lot needs ₹6,576.53)"),
                                            (6577, 65, "their money covers no more"),
                                            (0, 0, "not enough free money")])
def test_their_money_decides_the_lots(tmp_path, cash, qty, words):
    w = place(tmp_path, Theirs(cash=float(cash)))

    async def go():
        await buy_ours(w)
        await settle(w)
        assert [o["quantity"] for o in w.theirs.placed] == ([qty] if qty else [])
        assert w.live().held == 130 and (words is None or words in said(w)[0])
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


@pytest.mark.parametrize("payin,live,qty", [(20000, 21000, 130), (6000, 7000, 65), (20000, 5000, 0), (0, 1000, 0)])
def test_money_paid_in_today_buys(tmp_path, payin, live, qty):
    class PaidIn(Theirs):
        async def margins(self):
            await super().margins()
            return account(cash=1000.0, opening_balance=1000.0, intraday_payin=float(payin), live_balance=float(live))
    w = place(tmp_path, PaidIn())

    async def go():
        await buy_ours(w)
        await settle(w)
        assert [o["quantity"] for o in w.theirs.placed] == ([qty] if qty else [])
        assert qty or "not enough free money" in said(w)[0]
    run(go())


@pytest.mark.parametrize("rows,cash,qty", [
    ([{**HELD, "tradingsymbol": SYM2, "average_price": 100.0}], 13100, 65),                  # 6,500 of today's cash is in it
    ([{**HELD, "tradingsymbol": SYM2, "overnight_quantity": 65}], 13100, 130),               # paid for on an earlier day
    ([{**HELD, "tradingsymbol": SYM2, "quantity": 195, "overnight_quantity": 130, "average_price": 100.0}], 13100, 65),
    ([{**HELD, "tradingsymbol": SYM2, "quantity": -65}], 100000, 0),                         # sold short: cannot be told
])
def test_what_other_positions_leave(tmp_path, rows, cash, qty):
    w = place(tmp_path, Theirs(cash=float(cash), rows=rows))

    async def go():
        await buy_ours(w)
        await settle(w)
        assert [o["quantity"] for o in w.theirs.placed] == ([qty] if qty else [])
    run(go())


def test_two_calls_at_once_never_spend_their_cash_twice(tmp_path):
    w = place(tmp_path, Theirs(cash=20000.0))

    async def go():
        for mid, text in ((1, CALL), (2, CALL2)):
            w.post(mid, text)
            await w.poll()
        await price(w, 98, TOKEN)
        await price(w, 98, TOKEN2)
        await settle(w)
        assert [(o["tradingsymbol"], o["quantity"]) for o in w.theirs.placed] == [(SYM, 130), (SYM2, 65)]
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
    w = place(tmp_path, Slow(cash=20000.0))

    async def go():
        for mid, text in ((1, CALL), (2, CALL2)):
            w.post(mid, text)
            await w.poll()
        await price(w, 98, TOKEN)
        await price(w, 98, TOKEN2)
        await settle(w)
        assert [(o["tradingsymbol"], o["quantity"]) for o in w.theirs.placed] == [(SYM, 130), (SYM2, 65)]
    run(go())


@pytest.mark.parametrize("offers,px,qty,words", [(129, 98, 65, "too few on offer for more"), (130, 98, 130, ""), (500, 101, 0, "outside 95.00 to 100.00"),
                                                 (64, 98, 0, "too few units"), (500, 80, 0, "teacher's stop")])
def test_the_price_and_the_offers_of_the_last_moment_decide(tmp_path, offers, px, qty, words):
    """They change while the account is read for the second time."""
    w = place(tmp_path, Theirs())

    def look(theirs):
        if theirs.reads == 2:
            q = w.feed.latest[TOKEN]
            w.feed.latest[TOKEN] = dataclasses.replace(q, ltp=D(px), ask=D(px), asks=((offers, D(px)),))
    w.theirs.on_look = look

    async def go():
        await buy_ours(w)
        await settle(w)
        assert [o["quantity"] for o in w.theirs.placed] == ([qty] if qty else []) and words in said(w)[0]
    run(go())


@pytest.mark.parametrize("cap,qty,words", [(1, 65, "(ours: 2 lots; at most 1 for them)"), (2, 130, ""), (3, 130, "")])
def test_the_cap(tmp_path, cap, qty, words):
    w = place(tmp_path, Theirs(), most_lots=cap)

    async def go():
        await buy_ours(w)
        await settle(w)
        assert w.theirs.placed[0]["quantity"] == qty and words in said(w)[0]
    run(go())


@pytest.mark.parametrize("why", ["closed", "deleted", "exit", "late", "ran", "fell", "stale", "thin"])
def test_the_moment_has_passed(tmp_path, why):
    """Something happens between our buy and theirs: nothing is sent, and the group reads why."""
    w = place(tmp_path, Theirs())
    words = dict(closed="our own trade has ended", deleted="the teacher deleted", exit="said to get out", late="too late in the day",
                 ran="outside 95.00 to 100.00", fell="teacher's stop", stale="no fresh price", thin="too few units")[why]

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
        assert done and not w.theirs.placed and row(w)["state"] == "NOT_BOUGHT" and words in said(w)[0]
        assert w.t.extra < 75                                        # it gives up a minute after our order
    run(go())


def test_a_price_that_comes_back_in_time_is_taken(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        async def hook(clock):
            q = w.feed.latest[TOKEN]
            px = D(103) if clock.extra < 20 else D(99)
            w.feed.latest[TOKEN] = dataclasses.replace(q, ltp=px, ask=px, asks=((500, px),))
        w.t.hook = hook
        await buy_ours(w)
        await settle(w)
        assert len(w.theirs.placed) == 1 and w.theirs.placed[0]["price"] == 100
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
        assert len(theirs.placed) == (how == "renewed") and w.live().trade.state == OPEN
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
        assert len(w.theirs.placed) == 1
        w.now = datetime(2026, 12, 22, 10, 0, tzinfo=IST)
        w.trader.partner.login = dataclasses.replace(w.trader.partner.login, until=w.now - timedelta(hours=4))
        w.theirs = Theirs()
        w.fake.orders_, w.fake.trades_, w.fake.pos, w.fake.position = {}, [], {}, 0
        w.trader.broker = _kb(w.fake)
        w.post(2, CALL.replace("22 DEC", "29 DEC"))
        await w.poll()
        await price(w, 98)
        await settle(w)
        assert len(w.theirs.placed) == 1 and row(w, 2)["state"] == "BOUGHT"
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


@pytest.mark.parametrize("fill,filled", [("none", 0), ("partial", 65)])
def test_the_rest_of_an_order_is_cancelled(tmp_path, fill, filled):
    theirs = Theirs()
    theirs.buy_fill = fill
    w = place(tmp_path, theirs)

    async def go():
        await buy_ours(w)
        await settle(w)
        o, = theirs.orders_.values()
        assert o["status"] == "CANCELLED" and o["filled_quantity"] == filled == row(w)["filled"] and len(theirs.placed) == 1
        assert (f"bought NIFTY 26000 CE 22 Dec · {filled} of 130" if filled else "not bought for them") in said(w)[0]
    run(go())


@pytest.mark.parametrize("arrived", [True, False])
@pytest.mark.parametrize("hidden", [0, 30])
def test_a_lost_reply_is_looked_up_and_never_sent_again(tmp_path, arrived, hidden):
    class Lossy(Theirs):
        async def place(self, **kw):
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
        assert len(w.theirs.placed) == 1 and not w.trader.partner.unclear
        if arrived:
            assert row(w)["state"] == "BOUGHT" and row(w)["filled"] == 130 and "bought NIFTY" in said(w)[-1]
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
        assert len(w.theirs.placed) == 1 and "an earlier buy for them is still unclear" in " ".join(said(w))
        assert row(w, 2)["state"] == "NOT_BOUGHT"
    run(go())


# ============================================================================= one order a call, also over a restart
def test_one_order_a_call_whatever_happens(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        await w.theirs.by_hand("SELL", 130)                          # they sold it: our trade is still open
        for _ in range(3):
            w.trader.partner.bought(w.live())
        desk(w)
        w.trader.partner.bought(w.live())
        await settle(w)
        assert len(w.theirs.placed) == 1 and len(said(w)) == 1
    run(go())


@pytest.mark.parametrize("stopped_at", ["before", "sent", "sent_lost", "yesterday"])
def test_a_restart_in_the_middle(tmp_path, stopped_at):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        p = w.trader.partner
        for _ in range(4000):                                        # up to the moment the process dies
            await asyncio.sleep(0)
            if stopped_at == "before" and w.theirs.reads == 1 or w.theirs.placed:
                break
        for task in list(p.tasks):
            task.cancel()
        await asyncio.gather(*p.tasks, return_exceptions=True)
        if stopped_at != "before":
            w.store.db.execute("UPDATE tt_partner SET state='SENT', qty=130, filled=0")
        if stopped_at == "sent_lost":
            w.theirs.orders_, w.theirs.trades_ = {}, []
        if stopped_at == "yesterday":
            w.store.db.execute("UPDATE tt_partner SET day='2026-12-18'")
        n, before = len(w.theirs.placed), len(said(w))
        desk(w)
        w.trader.partner.bought(w.live())                            # (the trade is known already: no new turn)
        await w.trader.partner.keep(w.now)
        await settle(w)
        assert len(w.theirs.placed) == n == (0 if stopped_at == "before" else 1)
        state, words = dict(before=("NOT_BOUGHT", "started again before the order"), sent=("BOUGHT", "bought NIFTY 26000 CE 22 Dec · 130"),
                            sent_lost=("UNCLEAR", "never showed"), yesterday=("UNCLEAR", "never showed"))[stopped_at]
        assert row(w)["state"] == state and any(words in x for x in said(w)[before:])
        assert not w.trader.partner.unclear and not w.trader.partner.left
        await w.trader.partner.keep(w.now)
        assert len(w.theirs.placed) == n
    run(go())


def test_an_old_buy_of_ours_found_after_a_restart_is_not_followed(tmp_path):
    w = place(tmp_path, Theirs())

    async def go():
        await buy_ours(w)
        await settle(w)
        w.store.db.execute("DELETE FROM tt_partner")
        w.live().sent_at = None                                      # as every trade after a restart
        w.trader.partner.bought(w.live())
        await settle(w)
        assert len(w.theirs.placed) == 1 and row(w) is None
    run(go())


@pytest.mark.parametrize("late,there", [(0, 1), (61, 0)])
def test_a_buy_of_ours_whose_reply_was_lost_counts_once_it_is_found(tmp_path, late, there):
    w = place(tmp_path, Theirs())

    async def go():
        w.post(1, CALL)
        await w.poll()
        w.fake.ambiguous_next_place, w.fake.hide_orders = True, 30
        await price(w, 98)
        assert w.live().needs_recovery and row(w) is None and not w.theirs.reads            # not known yet: nothing over there
        w.t.extra += late
        w.live().next_retry = 0
        w.fake.hide_orders = 0
        await w.clock(1)
        assert w.live().trade.state == OPEN and w.live().held == 130
        await settle(w)
        assert len(w.theirs.placed) == there and row(w)["state"] == ("BOUGHT" if there else "NOT_BOUGHT")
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


@pytest.mark.parametrize("seed", range(40))
def test_random_days_never_more_than_one_buy_and_never_on_top(tmp_path, seed):
    """Prices, their own orders, errors and restarts at random: never a second order on a call, never a buy on an option they
    held or had an order on, never more than their cash, never anything but a limit buy."""
    rnd = random.Random(seed)
    theirs = Theirs(cash=float(rnd.choice([5000, 7000, 14000, 30000, 100000])))
    theirs.buy_fill = rnd.choice(["complete", "complete", "partial", "none"])
    w = place(tmp_path, theirs)
    real, bad = theirs.place, []

    async def watched(**kw):
        sym = kw["tradingsymbol"]
        if sum(t["quantity"] * (1 if t["transaction_type"] == "BUY" else -1) for t in theirs.trades_ if t["tradingsymbol"] == sym) or any(
                o["tradingsymbol"] == sym and o["status"] not in tk.DONE_STATUSES for o in theirs.orders_.values()):
            bad.append("on top")
        spent = sum(o["filled_quantity"] * o["average_price"] for o in theirs.orders_.values() if o["transaction_type"] == "BUY")
        if spent + kw["quantity"] * float(kw["price"]) > theirs.cash:
            bad.append("money")
        if rnd.random() < .2:
            theirs.ambiguous_next_place = True
        return await real(**kw)
    theirs.place = watched

    async def go():
        async def hook(clock):
            r = rnd.random()
            if r < .05:
                await theirs.by_hand(sym=rnd.choice([SYM, SYM2]))
            elif r < .08:
                theirs.fail = [NO("no answer from Kite (ReadTimeout)", certainty="AMBIGUOUS")]
            elif r < .1:
                theirs.hide_orders = rnd.randint(1, 3)
            elif r < .3:
                for tok in (TOKEN, TOKEN2):
                    q = w.feed.latest.get(tok)
                    if q is not None:
                        px = D(rnd.randint(94, 103))
                        w.feed.latest[tok] = dataclasses.replace(q, ltp=px, ask=px, asks=((rnd.choice([40, 70, 500]), px),))
        w.t.hook = hook
        for mid, text, tok in ((1, CALL, TOKEN), (2, CALL2, TOKEN2)):
            w.post(mid, text)
            await w.poll()
            await price(w, 98, tok)
            for _ in range(rnd.randint(0, 60)):
                await asyncio.sleep(0)
            if rnd.random() < .3:                                    # the process dies and starts again
                old = w.trader.partner
                for task in list(old.tasks):
                    task.cancel()
                await asyncio.gather(*old.tasks, return_exceptions=True)
                desk(w)
                await w.trader.partner.keep(w.now)
        await settle(w)
    run(go())
    tags = [o["tag"] for o in theirs.placed]
    assert not bad and len(tags) == len(set(tags)) <= 2 and all((o["side"], o["order_type"]) == ("BUY", "LIMIT") for o in theirs.placed)
    for r in w.store.db.execute("SELECT * FROM tt_partner"):         # what is written down is what Zerodha did
        got = sum(o["filled_quantity"] for o in theirs.orders_.values() if o["tag"] == tb.order_tag(f"partner:{r['call_id']}", "B", 1))
        assert r["state"] in ("BOUGHT", "NOT_BOUGHT", "UNCLEAR") and (r["filled"] == got or r["state"] == "UNCLEAR")
    assert not [o for o in theirs.orders_.values() if o["tag"] and o["status"] not in tk.DONE_STATUSES]


def test_the_trial_sends_nothing(tmp_path):
    w = place(tmp_path, Theirs(), mode="trial")

    async def go():
        await buy_ours(w)
        await settle(w)
        assert not w.theirs.placed and row(w)["state"] == "TRIAL" and row(w)["qty"] == 130
        assert "on trial, no order sent. NIFTY 26000 CE 22 Dec · 130 would have been bought at about ₹98.00" in said(w)[0]
    run(go())


# ============================================================================= the connection lets nothing else out
def rest(handler, cls=tp.BuyOnlyRest):
    http = lambda: httpx.AsyncClient(base_url="https://kite.test", transport=httpx.MockTransport(handler))
    return cls(tk.KiteConfig("k", "tok"), read_http=http(), order_http=http())


def test_only_a_limit_buy_and_its_cancel_can_leave():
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
        await r.close()
        no_route = tp.BuyOnlyRest(tk.KiteConfig("k", "tok"), read_http=httpx.AsyncClient(transport=httpx.MockTransport(handler)), require_proxy=False)
        with pytest.raises(tk.KiteError) as e:                       # without an order route nothing leaves, whatever is asked
            await no_route.place(side="BUY", order_type="LIMIT", **base)
        assert e.value.certainty == "NOT_SENT"
        await no_route.close()
    run(go())


# ============================================================================= settings, login file, check
def test_the_settings():
    of = lambda **kw: tp.PartnerSettings.from_env(kw.get)
    assert of() == tp.PartnerSettings("off", None, "NRML") and of().text() == ""
    assert of(TE_PARTNER_BUYS=" ON ", TE_PARTNER_LOTS="2") == tp.PartnerSettings("on", 2) and "at most 2 lots" in of(TE_PARTNER_BUYS="on", TE_PARTNER_LOTS="2").text()
    assert of(TE_PARTNER_BUYS="trial").mode == "trial" and of(TE_PARTNER_BUYS="on", TE_PARTNER_PRODUCT="mis").product == "MIS"
    for bad in (dict(TE_PARTNER_BUYS="yes please"), dict(TE_PARTNER_BUYS="on", TE_PARTNER_LOTS="0"), dict(TE_PARTNER_BUYS="on", TE_PARTNER_LOTS="x"),
                dict(TE_PARTNER_BUYS="on", TE_PARTNER_PRODUCT="CNC")):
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
