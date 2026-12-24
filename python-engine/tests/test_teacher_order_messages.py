"""Zerodha's order messages (TE_ORDER_PUSH): they shorten waits and never decide what was filled."""
import asyncio
import json
import time
from datetime import timedelta

import pytest

from tests.test_teacher_trader import (CALL, CLOSED, D, FakeKite, OPEN, SYM, TOKEN, World, contract, run, struct, tb,
                                       tk, tr)

POLL = .4                                 # the released wait between two reads of an order
STOP = D("80.00")


class Kite(FakeKite):
    """Zerodha that fills a moment after the order, tells it as a message and counts the reads."""

    def __init__(self, lag=.03, tell=True, **kw):
        super().__init__(**kw)
        self.lag, self.tell, self.kb, self.reads, self.down = lag, tell, None, [], False

    def send(self, o, **over):
        if self.tell and self.kb is not None:
            self.kb.order_update({"account_id": "XX0000", **{k: v for k, v in o.items() if k != "_reads"}, **over})

    async def place(self, **kw):
        fill, self.buy_fill = self.buy_fill, "none"
        sells, self.sell_fill = self.sell_fill, False
        try:
            oid = await super().place(**kw)
        finally:
            self.buy_fill, self.sell_fill = fill, sells
        o = self.orders_[oid]

        def later():
            if kw["side"] == "BUY" and fill == "complete" or kw["side"] == "SELL" and kw["order_type"] == "LIMIT" and sells:
                self._fill(o, o["quantity"], o["price"])
            self.send(o)
        asyncio.get_running_loop().call_later(self.lag, later)
        return oid

    async def order_state(self, oid):
        self.reads.append(oid)
        if self.down:
            raise tk.KiteError("no answer from Kite (ReadTimeout)", certainty="AMBIGUOUS")
        return await super().order_state(oid)


def broker(fake, push=True, log=None, **kw):
    fake.kb = tb.KiteBroker(fake, tb.RealSettings(poll_sec=POLL, **kw), log=log or (lambda m: None), push=push)
    return fake.kb


# ============================================================================= the connection
def test_the_feed_passes_on_order_messages_only_and_keeps_the_prices_coming():
    got, quotes, said = [], [], []

    async def quote(token, q):
        quotes.append(token)
    feed = tk.TickFeed("", lambda: "", quote, on_order=got.append, log=said.append)
    feed.tokens.add(TOKEN)
    b = bytearray(184)
    struct.pack_into(">II", b, 0, TOKEN, 9600)
    prices = b"\x00\x01" + struct.pack(">H", len(b)) + bytes(b)

    async def go():
        for text in (json.dumps({"type": "order", "data": {"order_id": "1", "account_id": "XX0000"}}),
                     json.dumps({"type": "error", "data": "bad"}), json.dumps({"type": "order", "data": "x"}),
                     json.dumps({"type": "message", "data": {"order_id": "9"}}),
                     json.dumps([1]), "{broken", "", "null"):
            await feed.handle(text)
        await feed.handle(prices)
        feed.on_order = lambda data: 1 / 0            # even a broken receiver never stops the prices
        await feed.handle(json.dumps({"type": "order", "data": {"order_id": "2", "account_id": "XX0000"}}))
        await feed.handle(prices)
        feed.on_order = None                          # switched off: as released
        await feed.handle(json.dumps({"type": "order", "data": {"order_id": "3"}}))
        await feed.handle(b"\x00")
    run(go())
    assert [d["order_id"] for d in got] == ["1"] and quotes == [TOKEN, TOKEN]
    assert said and not any("XX0000" in m for m in said)


# ============================================================================= waiting for an order
def test_a_message_brings_the_next_read_forward_and_the_read_decides():
    async def go(push):
        fake = Kite()
        kb = broker(fake, push)
        began = time.monotonic()
        fill = await kb.buy(contract(), 65, D(100), None, "c", 1)
        return time.monotonic() - began, fill, len(fake.reads)
    fast, fill, reads = run(go(True))
    slow, fill0, reads0 = run(go(False))
    assert (fill.qty, fill.price, fill.orders) == (fill0.qty, fill0.price, fill0.orders) == (65, 100, 1)
    assert reads == reads0 == 2 and fast < .2 and slow >= POLL * .95


def test_a_message_during_the_read_is_not_missed():
    """It can come while the read that no longer sees it is under way: read again at once."""
    async def go():
        fake = Kite(lag=10)
        kb = broker(fake)
        state = fake.order_state

        async def old_answer(oid):
            st = await state(oid)
            if len(fake.reads) == 1:
                fake._fill(fake.orders_[oid], 65, 98.0)
                fake.send(fake.orders_[oid])
            return st
        fake.order_state = old_answer
        began = time.monotonic()
        fill = await kb.buy(contract(), 65, D(100), None, "c", 1)
        assert fill.qty == 65 and len(fake.reads) == 2 and time.monotonic() - began < .2
    run(go())


def test_a_message_never_counts_as_a_fill():
    """A message says all 65 are bought; Zerodha's order says nothing is: nothing is bought."""
    async def go():
        fake = Kite(lag=.01)
        fake.buy_fill = "none"
        kb = broker(fake, buy_wait_sec=.5)
        real = fake.send
        fake.send = lambda o, **kw: real(o, status="COMPLETE", filled_quantity=65, average_price=99.0)
        fill = await kb.buy(contract(), 65, D(100), None, "c", 1)
        assert fill.qty == 0 and fill.orders == 0
        assert [o["status"] for o in fake.orders_.values()] == ["CANCELLED"]
    run(go())


def test_a_short_wait_counts_for_what_it_was():
    """Messages at 0.3 and 0.6 s: the 0.8 s deadline stays 0.8 s."""
    async def go():
        fake = Kite(lag=10)
        fake.buy_fill = "none"
        kb = broker(fake)
        oid = await fake.place(exchange="NFO", tradingsymbol=SYM, side="BUY", quantity=65, order_type="LIMIT",
                               price=D(100), product="MIS")
        for at in (.3, .6):
            asyncio.get_running_loop().call_later(at, kb.order_update, {"order_id": oid, "status": "UPDATE"})
        began = time.monotonic()
        await kb._wait_done(oid, .8)
        assert .7 <= time.monotonic() - began < 1.25 and kb.stats["early"] == 2
    run(go())


def test_messages_about_other_orders_change_nothing():
    async def go():
        fake = Kite(lag=10)
        fake.buy_fill = "none"
        kb = broker(fake, buy_wait_sec=.8)

        async def noise():
            for n in range(60):
                kb.order_update({"order_id": f"other{n % 7}", "status": "COMPLETE"})
                await asyncio.sleep(.01)
        task = asyncio.create_task(noise())
        oid = await fake.place(exchange="NFO", tradingsymbol=SYM, side="BUY", quantity=65, order_type="LIMIT",
                               price=D(100), product="MIS")
        began = time.monotonic()
        await kb._wait_done(oid, .8)
        await task
        assert .75 <= time.monotonic() - began < 1.2 and len(fake.reads) == 3    # 0, 0.4 and 0.8 s, as released
    run(go())


def test_a_storm_of_messages_can_neither_flood_zerodha_nor_hold_up_the_deadline():
    async def go():
        fake = Kite(lag=10)
        fake.buy_fill = "none"
        kb = broker(fake)
        oid = await fake.place(exchange="NFO", tradingsymbol=SYM, side="BUY", quantity=65, order_type="LIMIT",
                               price=D(100), product="MIS")
        stop = asyncio.Event()

        async def storm():
            while not stop.is_set():
                kb.order_update({"order_id": oid, "status": "UPDATE"})
                await asyncio.sleep(0)
        task = asyncio.create_task(storm())
        began = time.monotonic()
        await kb._wait_done(oid, .8)
        took = time.monotonic() - began
        stop.set()
        await task
        assert took < 1.4 and len(fake.reads) <= tb.EARLY_READS + 4
    run(go())


def test_without_messages_every_wait_is_the_released_one():
    """The connection is down or silent, or TE_ORDER_PUSH=off: the same reads at the same times."""
    async def go(push):
        fake = Kite(lag=10, tell=False)
        fake.buy_fill = "none"
        kb, naps = broker(fake, push, buy_wait_sec=.9), []
        if not push:
            async def nap(sec):
                naps.append(sec)
                await asyncio.sleep(sec)
            kb.sleep = nap
        began = time.monotonic()
        fill = await kb.buy(contract(), 65, D(100), None, "c", 1)
        return round(time.monotonic() - began, 1), fill.qty, len(fake.reads), naps
    assert run(go(True))[:3] == run(go(False))[:3] == (1.2, 0, 5) and run(go(False))[3] == [POLL] * 3


def test_the_order_messages_kept_are_bounded():
    kb = broker(Kite())
    for n in range(1, 2001):
        kb.order_update({"order_id": n, "status": "OPEN"})
    kb.order_update({})
    assert len(kb.news) == 500 and kb._heard(2000) == 1 and kb._heard(3) == 0
    assert "OPEN 2000" in kb.push_summary()


# ============================================================================= confirming a stop order
def stop_world(**kw):
    fake = Kite(lag=10, **kw)
    fake.position, said = 65, []
    kb = broker(fake, log=said.append)
    kb.mono = lambda: kb.now + time.monotonic()
    kb.now = 0

    async def place():
        return await fake.place(exchange="NFO", tradingsymbol=SYM, side="SELL", quantity=65, order_type="SL",
                                price=D(76), trigger_price=float(STOP), product="MIS")
    return fake, kb, place, said


def test_zerodhas_own_message_confirms_a_stop_when_reads_fail():
    """23 Dec 14:06: the stop order was working, every read failed for 3 s and the group was warned."""
    async def go():
        fake, kb, place, said = stop_world()
        oid = await place()
        fake.down = True
        fake.send(fake.orders_[oid])
        st = await kb.confirm_stop(oid, set(), trigger=STOP)
        assert (st.status, st.confirmed, st.trigger, st.pending) == ("WORKING", True, STOP, 65) and not fake.reads
        assert "1 stop orders confirmed" in kb.push_summary()
        kb.news.clear()
        began = time.monotonic()                      # it comes a moment later: no 3 s wait
        asyncio.get_running_loop().call_later(.05, fake.send, fake.orders_[oid])
        assert (await kb.confirm_stop(oid, set(), trigger=STOP)).confirmed and time.monotonic() - began < .2
        kb.news.clear()                               # no message at all: as released, and the log says why
        assert (await kb.confirm_stop(oid, set(), wait=.4, trigger=STOP)).status == "UNKNOWN"
        assert "ReadTimeout" in said[-1]
    run(go())


@pytest.mark.parametrize("over", [{"status": "UPDATE"}, {"status": "OPEN"}, {"status": "CANCELLED"},
                                  {"status": "VALIDATION PENDING"}, {"status": None}, {"trigger_price": 79.95},
                                  {"trigger_price": None}, {"trigger_price": "x"}, {"old": 6}])
def test_any_other_message_leaves_it_to_the_read(over):
    async def go():
        fake, kb, place, _ = stop_world()
        oid = await place()
        age = over.pop("old", 0)
        fake.send(fake.orders_[oid], **over)
        kb.now += age
        fake.orders_[oid].update(status="REJECTED", status_message="why")
        st = await kb.confirm_stop(oid, set(), trigger=STOP)
        assert st.status == "REJECTED" and st.why == "why" and fake.reads == [oid]
        assert (await kb.confirm_stop(oid, set())).status == "REJECTED"      # no trigger asked: always a read
    run(go())


# ============================================================================= a whole trade
@pytest.mark.parametrize("push", [True, False])
def test_a_whole_real_trade_books_the_same_with_and_without_messages(tmp_path, push):
    fake = Kite(lag=.01)
    w = World(tmp_path, mode="real", broker=broker(fake, push, read_gap_sec=.01))
    w.trader.log_fn = lambda m: lines.append(m)
    lines = []

    async def go():
        w.post(1, CALL)
        await w.poll()
        await w.tick(97, 96.5, 97)
        live = w.live()
        assert live.trade.state == OPEN and live.bought_qty == 65
        assert "Zerodha" not in w.texts()[-1]                                # nothing unconfirmed to warn of
        await w.tick(75, 74.9, 75)
        assert live.trade.state == CLOSED and live.held == 0 and fake.position == 0
        return live
    live = run(go())
    row = w.store.db.execute("SELECT * FROM tt_sales").fetchone()
    data = json.loads(row["data"])
    assert (row["mode"], row["day"]) == ("real", w.now.date().isoformat())
    assert data["by"] == "trader" and data["qty"] == 65 and data["bid"] == "74.9" and data["reason"] == "stop"
    assert D(data["price"]) * 65 == live.sell_value
    assert [s for s, _ in data["steps"]] == ["checked", "stop gone", "order 1 sent", "order 1 done"]
    assert [ms for _, ms in data["steps"]] == sorted(ms for _, ms in data["steps"]) and data["took_ms"] >= data["steps"][-1][1]
    assert list(data["zerodha"].values()) == [fake.orders_[max(fake.orders_)]["exchange_update_timestamp"]]
    assert any(m.startswith("sale msg=1 by=trader") for m in lines) and any("free=" in m for m in lines)
    assert not live.sale and not live.sell_ids


def test_a_sale_by_zerodhas_stop_order_is_recorded_too(tmp_path):
    fake = Kite(lag=.01)
    w = World(tmp_path, mode="real", broker=broker(fake, read_gap_sec=.01))

    async def go():
        w.post(1, CALL)
        await w.poll()
        await w.tick(97, 96.5, 97)
        fake.trigger_stop(69.5)
        w.trader.last_stop_check = -100
        await w.clock(6)
        assert w.live().trade.state == CLOSED
    run(go())
    data = json.loads(w.store.db.execute("SELECT data FROM tt_sales").fetchone()["data"])
    assert data["by"] == "zerodha_stop" and data["decided"] is None and data["price"] == "69.5000" and all(data["zerodha"].values())


def test_a_failure_to_record_a_sale_changes_nothing(tmp_path):
    fake = Kite(lag=.01)
    w = World(tmp_path, mode="real", broker=broker(fake, read_gap_sec=.01))

    async def go():
        w.post(1, CALL)
        await w.poll()
        await w.tick(97, 96.5, 97)
        w.store.db.execute("DROP TABLE tt_sales")
        await w.tick(75, 74.9, 75)
        assert w.live().trade.state == CLOSED and w.live().net is not None
        assert "Sold" in w.texts()[-1]
        w.now += timedelta(seconds=1)
    run(go())


def test_a_sale_that_is_tried_again_keeps_its_first_decision(tmp_path):
    fake = Kite(lag=.01)
    w = World(tmp_path, mode="real", broker=broker(fake, read_gap_sec=.01))
    sell, tries = w.trader.broker.sell, []

    async def fails_once(*a, **kw):
        tries.append(w.now)
        if len(tries) == 1:
            raise tk.KiteError("no answer")
        return await sell(*a, **kw)
    w.trader.broker.sell = fails_once

    async def go():
        w.post(1, CALL)
        await w.poll()
        await w.tick(97, 96.5, 97)
        await w.tick(75, 74.9, 75)
        live = w.live()
        assert live.held == 65
        live.next_retry = 0
        w.now += timedelta(seconds=6)
        await w.tick(74, 73.9, 74)
        await w.clock(1)
        assert live.trade.state == CLOSED
    run(go())
    data = json.loads(w.store.db.execute("SELECT data FROM tt_sales").fetchone()["data"])
    assert len(tries) >= 2 and data["decided"] == tries[0].isoformat() and data["bid"] == "74.9"


@pytest.mark.parametrize("push", [True, False])
def test_the_session_connects_the_messages_only_when_switched_on(tmp_path, monkeypatch, push):
    monkeypatch.setattr(tr, "TRADER_DB", tmp_path / "t.db")
    monkeypatch.setattr(tr.Ledger, "max_event", lambda self: 0)
    monkeypatch.setattr(tr, "load_config", lambda day: tk.KiteConfig("k", "t", order_proxy="http://127.0.0.1:9"))
    said = []

    async def go():
        r = tr.Runtime(tr.TraderSettings.from_env({"TE_MODE": "real", "TE_ORDER_PUSH": "on" if push else "off"}.get),
                       tr.TradeRules())

        async def nothing(*a, **k):
            return None
        monkeypatch.setattr(r, "ensure_bot", lambda: None)
        monkeypatch.setattr(r, "refresh_access", nothing)
        monkeypatch.setattr(tk.TickFeed, "run", nothing)
        r.trader.say = r.trader.alert_once = nothing
        r.trader.log = lambda m, *a: said.append(m)
        await r.ensure_session(tr.now_ist().replace(year=2026, month=12, day=21, hour=10, minute=0))
        kb, feed = r.trader.broker, r.trader.feed
        assert kb.push is push and (feed.on_order == kb.order_update if push else feed.on_order is None)
        await feed.handle(json.dumps({"type": "order", "data": {"order_id": "1", "status": "COMPLETE"}}))
        assert kb._heard("1") == int(push)
        await r.close_session()
    run(go())
    assert any("order messages: COMPLETE 1;" in m for m in said) is push


def test_the_switch(tmp_path):
    assert tr.TraderSettings.from_env({}.get).order_push
    assert not tr.TraderSettings.from_env({"TE_ORDER_PUSH": "off"}.get).order_push
    with pytest.raises(ValueError):
        tr.TraderSettings.from_env({"TE_ORDER_PUSH": "maybe"}.get)
