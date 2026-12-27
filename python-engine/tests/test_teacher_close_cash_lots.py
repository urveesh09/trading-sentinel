"""Three changes of 24 December 2026: the day's session always closes, the day's loss is taken from the free cash,
and two lots are allowed right after a loss when open interest and the index favour the call (TE_LOSS_TWO)."""
import asyncio
import dataclasses
import json
import sys
import time
from datetime import datetime, timedelta
from decimal import Decimal as D

import pytest

import teacher_kite as tk
import teacher_trader as tr
from teacher_oi import INDEX_TOKEN, IndexHistory
from teacher_trade import CLOSED, GUARDIANS, OPEN, SENSEX_GUARDIAN, STRATEGIES, Quote, TradeRules
from tests.test_teacher_trader import CALL, STRETCH, SYM, T0, TOKEN, FakeKite, World, _kb, _packet, _frame, depth_tick, run

RULES = TradeRules.from_env({"TE_STRATEGY": SENSEX_GUARDIAN}.get)


# ============================================================================= the free cash
def margins(cash, live=None, **used):
    available = {"cash": cash, "collateral": 1e9, "adhoc_margin": 1e9}
    if live is not None:
        available["live_balance"] = live
    return {"equity": {"available": available, "utilised": {"m2m_realised": 0, **used}}}


def held(qty, avg):
    return {"net": [{"quantity": qty, "average_price": avg}]}


BUY = [{"status": "OPEN", "transaction_type": "BUY", "pending_quantity": 65, "price": 50.0}]


@pytest.mark.parametrize("m,positions,orders,free", [
    (margins(30000.0, 24500.0, option_premium=5500.0), held(0, 0), [], "24500"),      # a loss booked on options
    (margins(30000.0, 30000.0), held(0, 0), [], "30000"),                             # nothing traded
    (margins(30000.0, 33000.0, option_premium=-3000.0), held(0, 0), [], "30000"),     # a profit is not counted
    (margins(30000.0, 23500.0), held(65, 100.0), [], "23500"),                        # one held: its cost once, not twice
    (margins(30000.0, 21500.0), held(65, 100.0), [], "21500"),                        # one held after a loss of 2,000
    (margins(30000.0, 20250.0), held(65, 100.0), BUY, "20250"),                       # held and a buy waiting
    (margins(30000.0, 26750.0), held(65, 100.0), BUY, "20250"),                       # ... the live balance lags
    (margins(30000.0, 29000.0, m2m_realised=-4000.0), held(0, 0), [], "26000"),       # a loss Zerodha does show there
    (margins(30000.0), held(65, 100.0), [], "23500"),                                 # an answer without the field
    (margins(30000.0, -120.5), held(0, 0), [], "0"),
])
def test_free_cash_is_never_more_than_the_live_balance(m, positions, orders, free):
    assert tk.own_uncommitted_cash(m, positions, orders) == D(free)


@pytest.mark.parametrize("live", ["24500", None, float("nan"), float("inf"), True, [1]])
def test_an_unreadable_live_balance_refuses_the_buy(live):
    m = margins(30000.0, 1.0)
    m["equity"]["available"]["live_balance"] = live
    assert tk.own_uncommitted_cash(m, held(0, 0), []) is None


class Account(FakeKite):
    """Zerodha's own figures for bought options: the cash of the morning stays, the live balance moves."""
    booked = 0.0

    async def margins(self):
        spent = sum((1 if t["transaction_type"] == "BUY" else -1) * t["quantity"] * t["average_price"] for t in self.trades_)
        return {"equity": {"available": {"cash": self.cash, "live_balance": self.cash + self.booked - spent},
                           "utilised": {"m2m_realised": 0, "option_premium": spent - self.booked}}}


@pytest.mark.parametrize("booked,lots", [(0, 3), (3000, 3), (-4900, 3), (-6500, 2), (-12500, 1), (-19000, 0)])
def test_the_days_loss_decides_the_lots(tmp_path, booked, lots):
    """25,000 in the morning; one lot costs about 6,500 at the limit of 100."""
    fake = Account(cash=25000.0)
    fake.booked = float(booked)
    w = World(tmp_path, mode="real", rules=RULES, broker=_kb(fake))

    async def go():
        await called(w)
        live = w.live()
        assert live.bought_qty == 65 * lots == fake.position
        if not lots:
            assert not fake.placed and any("not enough money" in t for t in w.texts())
    run(go())


# ============================================================================= two lots after a loss
def index(moves, day=T0, side=1):
    """An index history around `day`: {seconds before the last full second: points}."""
    h = IndexHistory()
    for back, points in sorted(moves.items(), reverse=True):
        h.note(INDEX_TOKEN["NIFTY"], day - timedelta(seconds=1 + back), D(25000) + side * D(str(points)))
    return h


@pytest.mark.parametrize("moves,yes", [
    ({180: 0, 60: 5, 0: 9}, True),
    ({180: 0, 60: 5, 0: 5}, False),            # flat over the last minute
    ({180: 0, 60: 5, 0: 4.95}, False),         # back over the last minute
    ({180: 9, 60: 5, 0: 9}, False),            # flat over three
    ({180: 10, 60: 5, 0: 9}, False),           # against us over three
    ({180: 0, 60: 5, 1: 9}, False),            # the newest second is missing
    ({180: 0, 61: 5, 59: 5, 0: 9}, False),     # ... or the one a minute before
    ({181: 0, 179: 0, 60: 5, 0: 9}, False),    # ... or three
    ({}, False),
])
def test_the_index_moves_our_way(moves, yes):
    for side, sign in (("CE", 1), ("PE", -1)):
        h = index(moves, side=sign)
        assert h.with_us("NIFTY", side, T0) is yes
        assert not h.with_us("NIFTY", "PE" if side == "CE" else "CE", T0) or not yes
        assert not h.with_us("SENSEX", side, T0) and not h.with_us("BANKNIFTY", side, T0)
        assert not h.with_us("NIFTY", side, T0 + timedelta(days=1))                  # yesterday's prices never count


def test_the_second_still_running_is_not_read():
    h = index({180: 0, 60: 5, 0: 4})
    h.note(INDEX_TOKEN["NIFTY"], T0, D(99999))
    assert not h.with_us("NIFTY", "CE", T0 + timedelta(milliseconds=400))


async def called(w, *, loss=False, oi=1, path=lambda back: 180 - back, n=400, minute=True):
    w.post(1, CALL)
    await w.poll()
    t = w.trader
    t.book.last_loss = loss
    t.oi_signal = lambda *_: oi
    for back in range(180, -1, -15):
        if back != 60 or minute:
            await t.on_quote(INDEX_TOKEN["NIFTY"], Quote(w.now - timedelta(seconds=back), D(25000) + D(str(path(back))) / 10, None, None))
    w.now += timedelta(seconds=1)
    await depth_tick(w, 98, bids=[(400, 97)], asks=[(n, 98)], secs=0)
    return w.live()


rise = lambda back: 180 - back
CASES = {                              # what changes: (arguments, rules, lots, words in the message)
    "win": (dict(loss=False), RULES, 3, "3 lots: OI favours it"),
    "loss": (dict(loss=True), RULES, 2, "2 lots: OI favours it, and after a loss the index moves our way"),
    "loss, switched off": (dict(loss=True), dataclasses.replace(RULES, loss_two=False), 1, "1 lot: the last trade lost"),
    "loss, older strategy": (dict(loss=True), STRETCH, 1, "1 lot: the last trade lost"),
    "loss, last minute flat": (dict(loss=True, path=lambda b: min(120, 180 - b)), RULES, 1, "index is not clearly moving our way"),
    "loss, index against us": (dict(loss=True, path=lambda b: b), RULES, 1, "index is not clearly moving our way"),
    "loss, a second missing": (dict(loss=True, minute=False), RULES, 1, "index is not clearly moving our way"),
    "loss, index weak": (dict(loss=True, path=lambda b: 180 - b + (900 if b == 105 else 0)), RULES, 1, "1 lot: weak index move"),
    "loss, OI neutral": (dict(loss=True, oi=0, path=lambda b: b), RULES, 1, "1 lot"),
    "loss, OI neutral and the index ran": (dict(loss=True, oi=0), RULES, 0, None),
    "loss, OI against": (dict(loss=True, oi=-1, path=lambda b: b), RULES, 1, "1 lot"),
    "loss, thin": (dict(loss=True, n=129), RULES, 1, "too little offered for 2 lots"),
    "loss, just enough offered": (dict(loss=True, n=130), RULES, 2, "2 lots"),
    "loss, second lot off": (dict(loss=True), dataclasses.replace(RULES, second_lot=False), 1, None),
}


@pytest.mark.parametrize("mode", ["paper", "real"])
@pytest.mark.parametrize("case", CASES)
def test_lots_after_a_loss(tmp_path, mode, case):
    args, rules, lots, words = CASES[case]
    fake = FakeKite(cash=60000.0)
    w = World(tmp_path, mode=mode, rules=rules, wallet=D(60000), broker=_kb(fake) if mode == "real" else None)

    async def go():
        live = await called(w, **args)
        assert live.bought_qty == 65 * lots
        if mode == "real":
            assert fake.position == 65 * lots and len([p for p in fake.placed if p["side"] == "BUY"]) == (lots > 0)
        if not lots:
            return
        assert live.trade.state == OPEN and live.planned_qty == 65 * lots
        if mode == "real":
            assert fake.orders_[live.stop_order]["quantity"] == 65 * lots              # the whole holding is protected
        bought, = [t for t in w.texts() if "✅ Bought" in t]
        assert words is None or words in bought
        w.now = T0.replace(hour=15, minute=15)
        await depth_tick(w, 97, bids=[(400, 97)], asks=[(400, 98)], secs=0)
        assert live.trade.state == CLOSED and live.sold_qty == 65 * lots and fake.position == 0
    run(go())


@pytest.mark.parametrize("cash,lots", [(30000, 2), (13500, 2), (12900, 1), (6000, 0)])
def test_after_a_loss_the_cash_still_decides(tmp_path, cash, lots):
    fake = FakeKite(cash=float(cash))
    w = World(tmp_path, mode="real", rules=RULES, broker=_kb(fake))

    async def go():
        assert (await called(w, loss=True)).bought_qty == 65 * lots == fake.position
    run(go())


def test_a_result_booked_during_the_account_checks_is_decided_again(tmp_path):
    """The win of a moment ago turns into a loss while the account is read: never three lots."""
    fake = FakeKite(cash=60000.0)
    w = World(tmp_path, mode="real", rules=RULES, broker=_kb(fake))

    async def lost(_):
        w.trader.book.last_loss = True
    fake.during_funds = lost

    async def go():
        live = await called(w)
        assert live.bought_qty == 0 and not fake.placed
        await depth_tick(w, 98, bids=[(400, 97)], asks=[(400, 98)], secs=0)
        assert live.bought_qty == 130
    run(go())


def test_the_setting():
    env = lambda **kw: TradeRules.from_env({"TE_STRATEGY": SENSEX_GUARDIAN, **kw}.get)
    assert env().loss_two and not env(TE_LOSS_TWO="off").loss_two
    assert dataclasses.replace(env(), loss_two=False) == env(TE_LOSS_TWO="off")
    for name in set(STRATEGIES) - set(GUARDIANS):
        assert not TradeRules.from_env({"TE_STRATEGY": name}.get).loss_two
    with pytest.raises(ValueError):
        env(TE_LOSS_TWO="maybe")
    assert (env().max_day_loss, env().hard_day_loss) == (5000, False)                 # the owner kept the day limit


# ============================================================================= the end of the session
class Line:
    """A price connection that hands over one price when push() is called. A push right before a cancel is the fault of
    24 December: the price is there before the cancel is delivered, and asyncio.wait_for (Python 3.11) loses the cancel."""
    def __init__(self):
        self.given, self.price = 0, None

    def push(self):
        self.price.set_result(None)

    async def send(self, m):
        pass

    async def recv(self):
        self.price = asyncio.get_running_loop().create_future()
        await self.price
        self.given += 1
        return _frame(_packet(TOKEN, 100))

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False


async def _nothing(*a, **k):
    return None


def runtime(tmp_path, monkeypatch, said):
    monkeypatch.setattr(tr, "TRADER_DB", tmp_path / "t.db")
    monkeypatch.setattr(tr.Ledger, "max_event", lambda self: 0)
    monkeypatch.setattr(tr, "load_config", lambda day: tk.KiteConfig("k", "t", order_proxy="http://127.0.0.1:9"))
    r = tr.Runtime(tr.TraderSettings.from_env({"TE_MODE": "real"}.get), RULES)
    monkeypatch.setattr(r, "ensure_bot", lambda: None)
    monkeypatch.setattr(r, "refresh_access", _nothing)
    r.trader.say = r.trader.alert_once = _nothing
    r.trader.log = lambda m, *a: said.append(m)
    return r


def day(d, hour, minute):
    return datetime(2026, 12, d, hour, minute, tzinfo=T0.tzinfo)


def test_the_fault_itself():
    """Without end() the same moment does lose the cancel, so the tests below test something."""
    async def go():
        line = Line()
        feed = tk.TickFeed("k", lambda: "t", _nothing, connect=lambda url: line, log=lambda *a: None)
        task = asyncio.create_task(feed.run(asyncio.Event()))
        await asyncio.sleep(0.02)
        line.push()
        task.cancel()
        await asyncio.sleep(0.1)
        lost = not task.done()
        task.cancel()
        await asyncio.wait({task}, timeout=2)
        assert task.done() and line.given == 1
        return lost
    assert run(go()) is (sys.version_info < (3, 12))


@pytest.mark.parametrize("same_moment", [False, True])
def test_the_session_closes_and_the_next_day_opens(tmp_path, monkeypatch, same_moment):
    """The bug of 24 December: a feed that lost its cancel held the close for ever; no session the next morning."""
    said, prices = [], []

    async def go():
        r = runtime(tmp_path, monkeypatch, said)
        lines = []
        real = tk.TickFeed.__init__

        def init(self, *a, **k):
            real(self, *a, **k)
            self.connect = lambda url: lines.append(Line()) or lines[-1]
        monkeypatch.setattr(tk.TickFeed, "__init__", init)

        async def price(token, q):
            prices.append(token)
        monkeypatch.setattr(r.trader, "on_tick", price)
        await r.ensure_session(day(21, 10, 0))
        feed, task = r.trader.feed, r.feed_task
        await feed.subscribe(TOKEN)
        await asyncio.sleep(0.05)
        lines[0].push()
        await asyncio.sleep(0.05)
        assert feed.connected and not task.done() and prices == [TOKEN]
        if same_moment:
            end = feed.end
            monkeypatch.setattr(feed, "end", lambda: (end(), lines[0].push()))
        began = time.monotonic()
        await asyncio.wait_for(r.ensure_session(day(21, 15, 46)), 20)
        assert time.monotonic() - began < 4                                             # not only when the line falls silent
        assert task.done() and r.feed_task is None and r.session_day is None and r.rest is None and r.trader.broker is None
        assert lines[0].given == 1 + same_moment and prices == [TOKEN] and not feed.connected
        assert any("order messages" in m for m in said) and not any("did not stop" in m for m in said)
        await r.ensure_session(day(21, 15, 47))                                         # again: nothing to do
        await r.ensure_session(day(22, 9, 0))
        await asyncio.sleep(0.05)
        assert r.session_day == day(22, 9, 0).date() and r.trader.feed is not feed and r.trader.feed.connected
        assert len(lines) == 2 and any("Kite session ready for 2026-12-22" in m for m in said)
        await r.close_session()
    run(go())


def test_an_ended_feed_neither_waits_nor_connects_again():
    async def go():
        lines = []

        class Stop(asyncio.Event):
            async def wait(self):
                raise AssertionError("it waited to connect again")
        feed = tk.TickFeed("k", lambda: "t", None, connect=lambda url: lines.append(Line()) or lines[-1], log=lambda *a: None)
        task = asyncio.create_task(feed.run(Stop()))
        await asyncio.sleep(0.02)
        assert feed.connected
        feed.end()
        lines[0].push()
        task.cancel()                                                       # lost (Python 3.11); the price is dropped
        await asyncio.wait({task}, timeout=5)
        assert task.done() and (task.cancelled() or task.exception() is None) and len(lines) == 1
        await asyncio.wait_for(feed.run(Stop()), 5)                         # and it never starts again
        assert len(lines) == 1
    run(go())


def test_a_feed_that_cannot_be_stopped_is_left_behind_and_silent(tmp_path, monkeypatch):
    said, got = [], []

    async def go():
        r = runtime(tmp_path, monkeypatch, said)
        never = asyncio.Event()

        async def price(token, q):
            got.append(token)
        feed = r.trader.feed = tk.TickFeed("k", lambda: "t", price, on_order=got.append)
        feed.tokens.add(TOKEN)

        async def stuck():
            while not never.is_set():
                try:
                    await never.wait()
                except asyncio.CancelledError:
                    pass
        r.feed_task = task = asyncio.create_task(stuck())
        await asyncio.sleep(0)
        await feed.handle(_frame(_packet(TOKEN, 100)))
        assert got == [TOKEN]
        a = time.monotonic()
        await r.end_feed(tries=3, seconds=0.05)
        assert time.monotonic() - a < 2 and not task.done() and r.feed_task is None
        assert any("did not stop" in m for m in said)
        await feed.handle(_frame(_packet(TOKEN, 101)))
        await feed.handle(json.dumps({"type": "order", "data": {"order_id": "1"}}))
        assert got == [TOKEN]
        never.set()
        await task
    run(go())


def test_a_feed_that_crashed_does_not_disturb_the_close(tmp_path, monkeypatch):
    said = []

    async def go():
        r = runtime(tmp_path, monkeypatch, said)
        r.trader.feed = tk.TickFeed("k", lambda: "t", None)

        async def crash():
            raise RuntimeError("secret in the text")
        r.feed_task = asyncio.create_task(crash())
        await asyncio.sleep(0)
        await r.close_session()
        assert r.session_day is None and any("ended with RuntimeError" in m for m in said)
        assert not any("secret" in m for m in said)
        await r.close_session()                                                          # without a feed at all
    run(go())


def test_against_a_real_connection_with_prices_nonstop(tmp_path, monkeypatch):
    websockets = pytest.importorskip("websockets")
    said = []

    async def go():
        async def serve(ws):
            async def read():
                async for _ in ws:
                    pass
            reader = asyncio.create_task(read())
            try:
                while True:
                    await ws.send(b"\x00")
                    await asyncio.sleep(0)
            except Exception:             # noqa: BLE001 - the other side left
                pass
            finally:
                reader.cancel()
        r = runtime(tmp_path, monkeypatch, said)
        async with websockets.serve(serve, "127.0.0.1", 0) as server:
            port = server.sockets[0].getsockname()[1]
            for i in range(12):
                feed = r.trader.feed = tk.TickFeed("k", lambda: "t", _nothing, log=lambda *a: None, connect=lambda u:
                    websockets.connect(f"ws://127.0.0.1:{port}", ping_interval=None, close_timeout=0.2))
                r.feed_task = task = asyncio.create_task(feed.run(r.stop))
                for _ in range(200):
                    if feed.connected:
                        break
                    await asyncio.sleep(0.005)
                await asyncio.sleep(0.01 + 0.0013 * i)
                assert feed.connected
                await asyncio.wait_for(r.end_feed(), 10)
                assert task.done() and not feed.connected
        assert not any("did not stop" in m for m in said)
    run(go())
