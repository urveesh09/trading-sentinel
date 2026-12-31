"""Teacher Execution trader: brokers, Kite access, the group bot and the trader end to end.

No network: Kite is a fake order book or an httpx MockTransport, Telegram a MockTransport,
and the reader's ledger is a real TeacherObserver database in a temp folder.
"""
from __future__ import annotations

import asyncio
import json
import struct
import sys
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import teacher_broker as tb  # noqa: E402
import teacher_kite as tk  # noqa: E402
import teacher_observer as to  # noqa: E402
import teacher_service as ts  # noqa: E402
import teacher_trader as tr  # noqa: E402
from teacher_bot import TeacherBot  # noqa: E402
from teacher_trade import (BUYING, CANCELLED, CLOSED, IST, OPEN, WAITING, CallLevels, Quote, TeacherBook,  # noqa: E402
                           TeacherTrade, TradeRules)

CH = -1002614416699
T0 = datetime(2026, 12, 21, 10, 0, tzinfo=IST)          # Monday
EXP = date(2026, 12, 22)
CALL = "BUY NIFTY 26000 CE 22 DEC @95 TARGET 110/130 SL 80"
SYM, TOKEN, LOT = "NIFTY25D2226000CE", 123, 65
SYM2, TOKEN2 = "NIFTY25D2226100CE", TOKEN + 100               # a second option (FakeInstruments)
CALL2 = CALL.replace("26000", "26100")
D = Decimal


def run(coro):
    return asyncio.run(coro)


def contract(**kw):
    base = dict(underlying="NIFTY", strike=26000, option_type="CE", expiry=EXP, exchange="NFO",
                tradingsymbol=SYM, token=TOKEN, lot_size=LOT, tick=D("0.05"))
    base.update(kw)
    return tk.Contract(**base)


# =============================================================================== engine restart support
def test_snapshot_restore_round_trip():
    rules = TradeRules()
    lv = CallLevels(D(95), D(95), (D(110), D(130)), D(80))
    t = TeacherTrade(lv, rules, T0, expiry=EXP)
    t.on_quote(Quote(T0, D(96), D(95.5), D(96)))
    t.bought(D(96), T0)
    t.on_quote(Quote(T0, D(111), None, None))
    snap = json.loads(json.dumps(t.snapshot()))
    u = TeacherTrade(lv, rules, T0, expiry=EXP)
    u.restore(snap)
    assert (u.state, u.entry, u.stop, u.peak, u.targets_hit, u.lock_armed, u.stop_reason) == \
           (OPEN, D(96), D(107), D(111), 1, True, "target_1")
    assert u.on_quote(Quote(T0, D(106.95), None, None))[0].kind == "SELL"
    with pytest.raises(ValueError):
        u.restore({"state": "LOST"})


def test_book_restore_counts_closed_results():
    book = TeacherBook(TradeRules(max_day_loss=D(1000)))
    lv = CallLevels(D(95), D(95), (D(110),), D(80))
    t = TeacherTrade(lv, book.rules, T0, expiry=EXP)
    book.restore("a", SYM, t, D(-1200))
    assert book.stopped_for_the_day and book.admit("b", "X", lv, T0, expiry=EXP) == (None, "day_loss_limit")
    with pytest.raises(ValueError):
        book.restore("a", SYM, t)


# =============================================================================== charges and tags
def _roundtrip(exchange, buy, sell):
    exch = {"NFO": D("0.0003553"), "BFO": D("0.000325")}[exchange]
    turnover = buy + sell
    brokerage = D(40)
    e, sebi, ipft = exch * turnover, D("0.000001") * turnover, D("0.000000001") * turnover
    return brokerage + D("0.0015") * sell + e + sebi + D("0.00003") * buy + ipft + D("0.18") * (brokerage + e + sebi + ipft)


@pytest.mark.parametrize("exchange", ["NFO", "BFO"])
def test_charges_match_sentinel_formula(exchange):
    buy, sell = D(97) * 65, D("106.5") * 65
    ours = tb.side_charges(exchange, "BUY", buy) + tb.side_charges(exchange, "SELL", sell)
    assert abs(ours - _roundtrip(exchange, buy, sell)) <= D("0.02")
    assert tb.side_charges(exchange, "SELL", sell, orders=3) - tb.side_charges(exchange, "SELL", sell) == D("47.20")
    assert tb.side_charges(exchange, "BUY", D(0)) == 0


def test_charges_match_sentinel_code_when_importable():
    fno_costs = pytest.importorskip("fno_costs")
    buy, sell = D(97) * 65, D("106.5") * 65
    ours = tb.side_charges("NFO", "BUY", buy) + tb.side_charges("NFO", "SELL", sell)
    theirs = fno_costs.calc_fno_costs(97.0, 106.5, 65, "NFO")
    assert abs(float(ours) - theirs) <= 0.02


def test_order_tags_are_kite_safe_and_distinct():
    tags = {tb.order_tag(f"{CH}:{m}", k, a) for m in (1, 2) for k in "BSX" for a in range(12)}
    assert len(tags) == 2 * 3 * 12
    assert all(len(t) <= 20 and t.isalnum() for t in tags)
    assert tb.order_tag("c", "X", 3).startswith(tb.tag_prefix("c"))


# =============================================================================== kite pieces
def _packet(token, ltp, bid=None, ask=None):
    p = bytearray(184)
    struct.pack_into(">II", p, 0, token, int(ltp * 100))
    if bid:
        struct.pack_into(">II", p, 64, 75, int(bid * 100))
    if ask:
        struct.pack_into(">II", p, 124, 50, int(ask * 100))
    return bytes(p)


def _frame(*packets):
    out = len(packets).to_bytes(2, "big")
    for p in packets:
        out += len(p).to_bytes(2, "big") + p
    return out


def test_tick_feed_decodes_full_packets_for_subscribed_tokens():
    seen = []

    async def on_quote(token, q):
        seen.append((token, q))

    async def go():
        feed = tk.TickFeed("k", lambda: "t", on_quote, clock=lambda: T0)
        feed.tokens.add(TOKEN)
        await feed.handle(_frame(_packet(TOKEN, 96.8, bid=96.5, ask=97.0), _packet(999, 10)))
        await feed.handle(b"\x00")                       # heartbeat
        await feed.handle('{"type":"order"}')            # text message
        return feed

    feed = run(go())
    assert len(seen) == 1 and seen[0][0] == TOKEN
    q = seen[0][1]
    assert (q.ltp, q.bid, q.ask, q.at) == (D("96.8"), D("96.5"), D("97"), T0)
    assert feed.latest[TOKEN] == q
    with pytest.raises(ValueError):
        tk.split_frame(b"\x00\x01\x00\xff")


def test_tick_feed_without_depth_has_no_bid_or_ask():
    token, q = tk.decode_quote(_packet(TOKEN, 50)[:44], T0)
    assert token == TOKEN and q.ltp == D(50) and q.bid is None and q.ask is None


CSV = ("instrument_token,exchange_token,tradingsymbol,name,last_price,expiry,strike,tick_size,lot_size,"
       "instrument_type,segment,exchange\n"
       f"{TOKEN},1,{SYM},NIFTY,0,2026-12-22,26000,0.05,65,CE,NFO-OPT,NFO\n"
       "124,2,NIFTY25D2926000CE,NIFTY,0,2026-12-29,26000,0.05,65,CE,NFO-OPT,NFO\n"
       "125,3,NIFTY25D2226000PE,NIFTY,0,2026-12-22,26000,0.05,65,PE,NFO-OPT,NFO\n"
       "126,4,NIFTY25D1526000CE,NIFTY,0,2026-12-15,26000,0.05,65,CE,NFO-OPT,NFO\n"
       "127,5,NIFTY25DECFUT,NIFTY,0,2026-12-29,0,0.05,65,FUT,NFO-FUT,NFO\n"
       + "x" * 900 + "\n")


class _CsvRest:
    def __init__(self):
        self.calls = 0

    async def instruments(self, exchange):
        self.calls += 1
        return CSV.rsplit("\n", 2)[0] + "\n" if exchange == "NFO" else ""


def test_instruments_resolve_nearest_explicit_and_missing(tmp_path):
    rest = _CsvRest()
    ins = tk.Instruments(lambda: rest, tmp_path)

    async def go():
        a = await ins.resolve("NIFTY", 26000, "CE", None, date(2026, 12, 21))
        b = await ins.resolve("NIFTY", 26000, "CE", date(2026, 12, 29), date(2026, 12, 21))
        with pytest.raises(LookupError, match="not listed"):
            await ins.resolve("NIFTY", 26000, "CE", date(2026, 12, 24), date(2026, 12, 21))
        with pytest.raises(LookupError):
            await ins.resolve("NIFTY", 25950, "CE", None, date(2026, 12, 21))
        with pytest.raises(LookupError, match="not supported"):
            await ins.resolve("BANKNIFTY", 50000, "CE", None, date(2026, 12, 21))
        with pytest.raises(tk.KiteError):
            await ins.resolve("SENSEX", 85000, "CE", None, date(2026, 12, 21))
        return a, b

    a, b = run(go())
    assert (a.tradingsymbol, a.token, a.lot_size, a.tick, a.expiry, a.exchange) == \
           (SYM, TOKEN, 65, D("0.05"), EXP, "NFO")
    assert b.expiry == date(2026, 12, 29) and b.token == 124
    assert rest.calls == 2                                   # NFO once (then cached), SENSEX's BFO once


def test_own_cash_and_broker_quantity():
    margins = {"equity": {"available": {"cash": 50000.0}, "utilised": {"m2m_realised": -1000.0}}}
    positions = {"net": [{"tradingsymbol": SYM, "exchange": "NFO", "product": "MIS", "quantity": 65,
                          "average_price": 100.0}]}
    orders = [{"status": "OPEN", "transaction_type": "BUY", "pending_quantity": 65, "price": 50.0},
              {"status": "COMPLETE", "transaction_type": "BUY", "quantity": 65, "price": 100.0}]
    assert tk.own_uncommitted_cash(margins, positions, orders) == D("39250")   # 50000-6500-3250-1000
    assert tk.own_uncommitted_cash({}, positions, orders) is None
    assert tk.broker_quantity(positions, "NFO", SYM) == 65
    assert tk.broker_quantity(positions, "BFO", SYM) == 0
    assert tk.broker_quantity({}, "NFO", SYM) is None


def test_load_config_reads_production_read_only(tmp_path):
    (tmp_path / "python-engine").mkdir()
    (tmp_path / ".env").write_text("ZERODHA_API_KEY=key1\nKITE_ORDER_PROXY_URL=http://u:p@1.2.3.4:3128\n")
    (tmp_path / "python-engine" / ".env").write_text("KITE_BASE_URL=http://relay:31527/\n")
    today = date(2026, 12, 21)

    def fake_run(saved):
        def _run(cmd, **kw):
            assert cmd[:3] == ["docker", "exec", "python-engine"] and cmd[-1] == "/data/kite_token.json"
            return SimpleNamespace(returncode=0, stdout=json.dumps(
                {"access_token": "tok", "saved_date_ist": saved}).encode())
        return _run

    cfg = tk.load_config(today, tmp_path, run=fake_run("2026-12-21"))
    assert (cfg.api_key, cfg.access_token, cfg.read_base, cfg.order_proxy) == \
           ("key1", "tok", "http://relay:31527", "http://u:p@1.2.3.4:3128")
    assert "tok" not in repr(cfg) and "p@" not in repr(cfg)
    with pytest.raises(tk.KiteError, match="no Kite login today"):
        tk.load_config(today, tmp_path, run=fake_run("2026-12-18"))
    (tmp_path / ".env").write_text("ZERODHA_API_KEY=k\nKITE_ORDER_PROXY_URL=x\nKITE_ORDER_BASE_URL=y\n")
    with pytest.raises(tk.KiteError, match="both"):
        tk.load_config(today, tmp_path, run=fake_run("2026-12-21"))


def _mock_rest(handler, proxy=True):
    transport = httpx.MockTransport(handler)
    read = httpx.AsyncClient(transport=transport, base_url="https://read.test")
    order = httpx.AsyncClient(transport=transport, base_url="https://order.test") if proxy else None
    cfg = tk.KiteConfig("key1", "tok1")
    return tk.KiteRest(cfg, read_http=read, order_http=order)


def test_kite_rest_order_goes_through_the_order_route_with_exact_fields():
    seen = []

    def handler(req):
        seen.append(req)
        return httpx.Response(200, json={"status": "success", "data": {"order_id": "O1"}})

    async def go():
        rest = _mock_rest(handler)
        oid = await rest.place(exchange="NFO", tradingsymbol=SYM, side="SELL", quantity=65, order_type="SL",
                               price=D("75.95"), trigger_price=D("80"), tag="TEABC")
        await rest.close()
        return oid

    assert run(go()) == "O1"
    req = seen[0]
    assert req.url.host == "order.test" and req.url.path == "/orders/regular" and req.method == "POST"
    form = dict(x.split("=", 1) for x in req.content.decode().split("&"))
    assert form == {"exchange": "NFO", "tradingsymbol": SYM, "transaction_type": "SELL", "quantity": "65",
                    "product": "MIS", "order_type": "SL", "validity": "DAY", "price": "75.95",
                    "trigger_price": "80.00", "tag": "TEABC"}
    assert req.headers["Authorization"] == "token key1:tok1" and req.headers["X-Kite-Version"] == "3"


def test_kite_rest_error_certainty_and_no_route():
    def handler(req):
        if req.url.path.endswith("/1"):
            return httpx.Response(400, json={"status": "error", "message": "Trigger price too high",
                                             "error_type": "InputException"})
        if req.url.path.endswith("/2"):
            return httpx.Response(503, json={"status": "error", "message": "busy", "error_type": "NetworkException"})
        raise httpx.ReadTimeout("slow")

    async def go():
        rest = _mock_rest(handler)
        out = []
        for oid in ("1", "2", "3"):
            try:
                await rest.cancel(oid)
            except tk.KiteError as exc:
                out.append((exc.certainty, str(exc)))
        no_route = _mock_rest(handler, proxy=False)
        try:
            await no_route.place(exchange="NFO", tradingsymbol=SYM, side="BUY", quantity=65,
                                 order_type="LIMIT", price=D(100))
        except tk.KiteError as exc:
            out.append((exc.certainty, "route"))
        return out

    out = run(go())
    assert out[0] == ("REJECTED", "Trigger price too high")
    assert out[1][0] == "AMBIGUOUS" and out[2][0] == "AMBIGUOUS" and "tok1" not in out[2][1]
    assert out[3] == ("NOT_SENT", "route")


# =============================================================================== real broker on a fake order book
class FakeKite:
    """A tiny Zerodha: orders, fills, a position and cash."""

    def __init__(self, cash=100000.0):
        self.orders_, self.position, self.cash, self.n = {}, 0, cash, 0
        self.buy_fill = "complete"          # complete | none | partial
        self.ambiguous_next_place = False
        self.sell_fill = True               # False: limit sells stay open (an illiquid option)
        self.placed = []
        self.hide_orders = 0                # the next n order-list reads come back empty (a lagging list)
        self.unreadable_sells = False       # reading a limit sell's state fails
        self.reject_stops = False           # Zerodha rejects stop orders as soon as they arrive
        self.strict = False                 # True: sells fill in full even past the position (a short)
        self.empty_positions = 0            # the next n position reads come back empty (a lagging list)
        self.low, self.high = 0, 0          # the lowest and highest position ever held
        self.hide_ids = set()               # these orders are left out of the order list (a lagging list)
        self.overnight = 0                  # carried in from an earlier day (the position's overnight_quantity)
        self.reject_modify = False          # Zerodha refuses to modify an order
        self.over = 0                       # the most that working sell orders ever exceeded the holding
        self.keeps_size = 0                 # the next n changes of an order's quantity are accepted and never happen
        self.size_lag = 0                   # >0: a new quantity shows only after this many reads of the order
        self.late_reject = 0                # >0: stop orders show "VALIDATION PENDING" for this many reads,
                                            # then Zerodha rejects them (as the exchange does a moment later)
        self.t = 0                          # Zerodha's clock: one second per event (fills are time-ordered)
        self.during_funds = None            # an async action run while the trader reads the margins
        self.trades_ = []                   # the trade book: one row per execution
        self.hide_trades = 0                # the next n trade-book reads leave out the latest execution
        self.stale_rows = {}                # order id -> an older copy the order list shows (by id: current)
        FakeKite.made.append(self)

    def ts(self):
        self.t += 1
        return (datetime(2026, 12, 21, 9, 15) + timedelta(seconds=self.t)).strftime("%Y-%m-%d %H:%M:%S")

    made: list = []                         # every FakeKite of the running test (checked after it)

    def _check(self):
        """The permanent rule, checked after every operation: sell orders still working never
        exceed what is held (if they all executed, the account would be short)."""
        working = sum(o["quantity"] - o["filled_quantity"] for o in self.orders_.values()
                      if o["transaction_type"] == "SELL" and o["status"] not in tk.DONE_STATUSES)
        self.over = max(self.over, working - max(0, self.position))

    async def place(self, **kw):
        self.n += 1
        oid = f"O{self.n}"
        o = {"order_id": oid, "tag": kw.get("tag"), "transaction_type": kw["side"], "order_type": kw["order_type"],
             "tradingsymbol": kw.get("tradingsymbol"), "exchange": kw.get("exchange"), "product": kw.get("product"),
             "quantity": kw["quantity"], "price": float(kw["price"]), "trigger_price": kw.get("trigger_price"),
             "status": "OPEN", "filled_quantity": 0, "average_price": 0, "pending_quantity": kw["quantity"],
             "order_timestamp": self.ts()}
        o["exchange_update_timestamp"] = o["order_timestamp"]
        self.placed.append(dict(kw))
        self.orders_[oid] = o
        if kw["side"] == "BUY":
            if self.buy_fill == "complete":
                self._fill(o, kw["quantity"], float(kw["price"]) - 2)
            elif self.buy_fill == "partial":
                self._fill(o, kw["quantity"] // 2, float(kw["price"]) - 2, done=False)
        elif kw["order_type"] == "SL":
            o["status"] = "TRIGGER PENDING"
            if self.late_reject:
                o["status"], o["_reads"] = "VALIDATION PENDING", self.late_reject
            if self.reject_stops:
                o["status"], o["status_message"] = "REJECTED", "Trigger price is above the last price"
        elif self.sell_fill:
            self._fill(o, kw["quantity"] if self.strict else min(kw["quantity"], self.position),
                       float(kw["price"]) + 0.5)
        self._check()
        if self.ambiguous_next_place:
            self.ambiguous_next_place = False
            raise tk.KiteError("timeout", certainty="AMBIGUOUS")
        return oid

    def _fill(self, o, qty, price, done=True):
        o["exchange_update_timestamp"] = self.ts()
        before, avg = o["filled_quantity"], o["average_price"]
        if qty > before:                     # the execution that brings it to qty (its price keeps the average)
            px = price if not before else (price * qty - avg * before) / (qty - before)
            self.trades_.append({"trade_id": f"T{len(self.trades_) + 1}", "order_id": o["order_id"],
                                 "exchange": o["exchange"], "tradingsymbol": o["tradingsymbol"],
                                 "product": o["product"], "transaction_type": o["transaction_type"],
                                 "quantity": qty - before, "average_price": px,
                                 "fill_timestamp": o["exchange_update_timestamp"]})
        o["filled_quantity"], o["average_price"] = qty, price
        o["pending_quantity"] = o["quantity"] - qty
        o["status"] = "COMPLETE" if done and qty == o["quantity"] else o["status"]
        self.position += (qty - before) if o["transaction_type"] == "BUY" else -(qty - before)
        self.low, self.high = min(self.low, self.position), max(self.high, self.position)
        self._check()

    def fill_more(self, o, qty, price):
        """One more execution of qty at its own price (Zerodha's order then shows the average)."""
        before, avg = o["filled_quantity"], o["average_price"]
        self._fill(o, before + qty, (avg * before + price * qty) / (before + qty))
        self.trades_[-1]["average_price"] = price

    async def trades(self):
        rows = [dict(t) for t in self.trades_]
        if self.hide_trades > 0:
            self.hide_trades -= 1
            rows = rows[:-1]
        return rows

    def trigger_stop(self, price):
        for o in self.orders_.values():
            if o["order_type"] == "SL" and o["status"] == "TRIGGER PENDING":
                self._fill(o, o["quantity"], price)

    async def modify(self, oid, price, trigger_price=None, order_type="SL", quantity=None):
        o = self.orders_[oid]
        if self.reject_modify:
            raise tk.KiteError("Maximum allowed order modifications exceeded", certainty="REJECTED")
        if o["status"] in tk.DONE_STATUSES:
            raise tk.KiteError("Order cannot be modified", certainty="REJECTED")
        o["price"], o["trigger_price"] = float(price), trigger_price
        if quantity is not None:
            assert quantity > o["filled_quantity"]
            if self.keeps_size:
                self.keeps_size -= 1
            elif self.size_lag:
                o["_size"] = [self.size_lag, quantity]
            else:
                o["quantity"], o["pending_quantity"] = quantity, quantity - o["filled_quantity"]
        self._check()

    async def cancel(self, oid):
        o = self.orders_[oid]
        if o["status"] in tk.DONE_STATUSES:
            raise tk.KiteError("Order cannot be cancelled", certainty="REJECTED")
        o["status"], o["exchange_update_timestamp"] = "CANCELLED", self.ts()
        self._check()

    def _read(self, o):
        if o.get("_size") and o["status"] not in tk.DONE_STATUSES:
            o["_size"][0] -= 1
            if o["_size"][0] <= 0:
                o["quantity"] = o.pop("_size")[1]
                o["pending_quantity"] = o["quantity"] - o["filled_quantity"]
        if o.get("_reads"):
            o["_reads"] -= 1
            if not o["_reads"]:
                o["status"], o["status_message"] = "REJECTED", "Trigger price is above the last price"
        return o

    async def order_state(self, oid):
        o = self._read(self.orders_[oid])
        if self.unreadable_sells and o["transaction_type"] == "SELL" and o["order_type"] == "LIMIT":
            raise tk.KiteError("no answer from Kite (ReadTimeout)", certainty="AMBIGUOUS")
        return dict(o)

    async def orders(self):
        if self.hide_orders > 0:
            self.hide_orders -= 1
            return []
        return [dict(self.stale_rows.get(o["order_id"]) or self._read(o)) for o in self.orders_.values()
                if o["order_id"] not in self.hide_ids]

    async def positions(self):
        if self.empty_positions > 0:
            self.empty_positions -= 1
            return {"net": []}
        return {"net": [{"tradingsymbol": SYM, "exchange": "NFO", "product": "MIS", "quantity": self.position,
                         "overnight_quantity": self.overnight, "average_price": 96.0}]}

    async def margins(self):
        if self.during_funds is not None:
            act, self.during_funds = self.during_funds, None
            await act(self)
        return {"equity": {"available": {"cash": self.cash}, "utilised": {"m2m_realised": 0.0}}}


@pytest.fixture(autouse=True)
def _never_more_sell_orders_than_held():
    """Every test: at no moment did a fake Zerodha have more working sell orders than holding."""
    FakeKite.made = []
    yield
    for fake in FakeKite.made:                  # strict fakes too (the random combined-fault days)
        assert fake.over <= 0, f"working sell orders exceeded the holding by {fake.over} at some point"


async def _nosleep(_):
    return None


def _kb(fake):
    return tb.KiteBroker(fake, tb.RealSettings(), sleep=_nosleep, log=lambda m: None)


def test_real_buy_fills_or_cancels_cleanly():
    async def go():
        fake = FakeKite()
        kb = _kb(fake)
        q = Quote(T0, D(96), D(95.5), D(96))
        full = await kb.buy(contract(), 65, D(100), q, "c1", 1)
        fake.buy_fill = "none"
        none = await kb.buy(contract(), 65, D(100), q, "c2", 1)
        fake.buy_fill = "partial"
        part = await kb.buy(contract(), 65, D(100), q, "c3", 1)
        return fake, full, none, part

    fake, full, none, part = run(go())
    assert (full.qty, full.price, full.orders) == (65, D(98), 1)
    assert fake.placed[0]["order_type"] == "LIMIT" and fake.placed[0]["price"] == D(100)
    assert none.qty == 0 and fake.orders_["O2"]["status"] == "CANCELLED"
    assert part.qty == 32 and fake.orders_["O3"]["status"] == "CANCELLED" and "32 of 65" in part.notes[0]


def test_real_unclear_buy_reply_is_found_by_tag():
    async def go():
        fake = FakeKite()
        fake.ambiguous_next_place = True
        fill = await _kb(fake).buy(contract(), 65, D(100), Quote(T0, D(96), None, D(96)), "c1", 1)
        return fake, fill

    fake, fill = run(go())
    assert fill.qty == 65 and fill.ids == ["O1"] and len(fake.placed) == 1


def test_real_stop_order_placed_moved_and_replaced():
    async def go():
        fake = FakeKite()
        kb = _kb(fake)                                              # held by the call (a stop order needs
        await kb.buy(contract(), 65, D(100), Quote(T0, D(96), D(95.5), D(96)), "c1", 1)   # its own holding)
        fake.placed.clear()
        oid = await kb.protect(contract(), 65, D(80), "c1", 1)
        same = await kb.move_protect(contract(), 65, oid, D("98"), "c1", 2)
        fake.orders_[oid]["status"] = "CANCELLED"                  # e.g. cancelled by the exchange
        new = await kb.move_protect(contract(), 65, oid, D("107"), "c1", 3)
        return fake, oid, same, new

    fake, oid, same, new = run(go())
    first = fake.placed[0]
    assert (first["side"], first["order_type"], first["trigger_price"], first["price"]) == \
           ("SELL", "SL", D(80), D(76))                            # limit 5% below, on the tick
    assert same == oid and fake.orders_[oid]["trigger_price"] == D(98)
    assert new != oid and fake.orders_[new]["trigger_price"] == D(107)


def test_real_sell_cancels_stop_order_and_never_oversells():
    async def go():
        fake = FakeKite()
        kb = _kb(fake)
        q = Quote(T0, D(96), D(95.5), D(96))
        buy = await kb.buy(contract(), 65, D(100), q, "c1", 1)
        stop = await kb.protect(contract(), 65, D(80), "c1", 1)
        counted = set(buy.ids)
        sell = await kb.sell(contract(), 65, lambda: Quote(T0, D(110), D(109.5), D(110)), "c1", counted)
        return fake, stop, sell

    fake, stop, sell = run(go())
    assert fake.orders_[stop]["status"] == "CANCELLED"
    x = fake.placed[-1]
    assert (x["side"], x["order_type"], x["price"]) == ("SELL", "LIMIT", D("107.30"))   # 2% below 109.5
    assert sell.qty == 65 and sell.left == 0 and fake.position == 0


def test_real_sell_after_the_stop_order_already_sold():
    async def go():
        fake = FakeKite()
        kb = _kb(fake)
        buy = await kb.buy(contract(), 65, D(100), Quote(T0, D(96), None, D(96)), "c1", 1)
        stop = await kb.protect(contract(), 65, D(80), "c1", 1)
        fake.trigger_stop(79.5)
        seen = await kb.stop_order_fill(stop, set(buy.ids))
        sell = await kb.sell(contract(), 65, lambda: None, "c1", set(buy.ids))
        again = await kb.sell(contract(), 65, lambda: None, "c1", set(buy.ids) | set(sell.ids))
        return fake, seen, sell, again

    fake, seen, sell, again = run(go())
    assert seen.qty == 65 and seen.price == D("79.5")
    assert sell.qty == 65 and sell.left == 0 and len(fake.placed) == 2          # no extra sell order
    assert again.qty == 0 and again.left == 0 and "0 held" in again.notes[0]    # counted once only
    assert fake.position == 0


# =============================================================================== the group bot
def test_bot_sends_and_only_takes_presses_from_its_group():
    sent, answered = [], []
    updates = [{"update_id": 5, "callback_query": {"id": "a", "data": "x:1", "from": {"first_name": "U"},
                                                    "message": {"chat": {"id": -99}}}},
               {"update_id": 6, "callback_query": {"id": "b", "data": "x:1", "from": {"first_name": "Owner", "id": 111},
                                                    "message": {"chat": {"id": -42}}}}]

    def handler(req):
        body = json.loads(req.content or b"{}")
        method = req.url.path.rsplit("/", 1)[-1]
        if method == "getUpdates":
            res, updates[:] = list(updates), []
            return httpx.Response(200, json={"ok": True, "result": res})
        if method == "answerCallbackQuery":
            answered.append(body)
        if method == "sendMessage":
            sent.append(body)
            return httpx.Response(200, json={"ok": True, "result": {"message_id": 7}})
        return httpx.Response(200, json={"ok": True, "result": True})

    async def go():
        stop = asyncio.Event()
        presses = []

        async def on_press(data, who, uid):
            presses.append((data, who, uid))
            stop.set()
            return "Exiting."

        bot = TeacherBot("TOKEN", -42, http=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
                         log=lambda m: None)
        mid = await bot.send("hi", [("Exit now", "x:1"), ("Keep", "k:1")])
        await bot.poll(on_press, stop)
        return mid, presses

    mid, presses = run(go())
    assert mid == 7 and sent[0]["chat_id"] == -42
    assert sent[0]["reply_markup"]["inline_keyboard"][0][1] == {"text": "Keep", "callback_data": "k:1"}
    assert presses == [("x:1", "Owner", 111)]
    assert [a["text"] for a in answered] == ["Not here.", "Exiting."]


# =============================================================================== trader end to end
OWNER_ID = 111                              # the owner's Telegram account in these tests


class FakeFeed:
    def __init__(self):
        self.latest, self.tokens = {}, set()

    async def subscribe(self, token):
        self.tokens.add(token)

    async def unsubscribe(self, token):
        self.tokens.discard(token)


class FakeBot:
    def __init__(self):
        self.sent, self.edits = [], []

    async def send(self, text, buttons=None):
        self.sent.append((text, buttons))
        return len(self.sent)

    async def edit(self, mid, text):
        self.edits.append((mid, text))


class FakeInstruments:
    async def resolve(self, underlying, strike, option_type, expiry, day):
        assert (underlying, option_type) == ("NIFTY", "CE")
        if strike == 26000:
            return contract(expiry=expiry or EXP)
        return contract(strike=strike, tradingsymbol=f"NIFTY25D22{strike}CE", token=TOKEN + strike - 26000,
                        expiry=expiry or EXP)


class World:
    def __init__(self, tmp_path, mode="paper", wallet=D(15000), rules=None, broker=None, **kw):
        self.tmp = tmp_path
        self.now = T0
        self.obs = to.TeacherObserver(str(tmp_path / "te.db"), to.TeacherPolicy(channel_id=CH, store_text=True))
        self.ledger = tr.Ledger(tmp_path / "te.db", CH)
        self.store = tr.Store(tmp_path / "tt.db")
        self.bot, self.feed = FakeBot(), FakeFeed()
        kw.setdefault("owner_ids", frozenset({OWNER_ID}))
        self.settings = tr.TraderSettings(mode=mode, paper_wallet=wallet, **kw)
        self.rules = rules or TradeRules()
        self.trader = self.make(broker)

    def make(self, broker=None):
        t = tr.Trader(self.settings, self.rules, self.store, self.ledger, bot=self.bot, feed=self.feed,
                      instruments=FakeInstruments(), clock=lambda: self.now, log=lambda m: None)
        t.broker = broker or tb.PaperBroker(t.wallet)
        return t

    def post(self, mid, text, reply_to=None, delay=1.0):
        src = self.now
        self.now = self.now + timedelta(seconds=delay)
        return self.obs.process(to.ChannelEvent(CH, mid, "new", src, self.now, text, reply_to=reply_to))

    async def poll(self):
        await self.trader.poll_ledger()

    async def tick(self, ltp, bid=None, ask=None, secs=1, token=TOKEN):
        self.now = self.now + timedelta(seconds=secs)
        q = Quote(self.now, D(str(ltp)), None if bid is None else D(str(bid)), None if ask is None else D(str(ask)))
        self.feed.latest[token] = q
        await self.trader.on_quote(token, q)

    async def clock(self, secs):
        self.now = self.now + timedelta(seconds=secs)
        await self.trader.clock_tick()

    def live(self, mid=1):
        return self.trader.live[f"{CH}:{mid}"]

    def texts(self):
        return [t for t, _ in self.bot.sent]

    def button(self, label, back=1):
        """The callback data of a button on the back-th latest message that has buttons."""
        msgs = [b for _, b in self.bot.sent if b]
        return dict(msgs[-back])[label]


def _paper_net(buy, sell, qty=65):
    bv, sv = D(str(buy)) * qty, D(str(sell)) * qty
    return sv - bv - tb.side_charges("NFO", "BUY", bv) - tb.side_charges("NFO", "SELL", sv)


def test_trader_ignores_calls_from_before_its_first_start(tmp_path):
    w = World.__new__(World)
    w.now, w.tmp = T0, tmp_path
    w.obs = to.TeacherObserver(str(tmp_path / "te.db"), to.TeacherPolicy(channel_id=CH, store_text=True))
    w.post(1, CALL)
    w.ledger, w.store = tr.Ledger(tmp_path / "te.db", CH), tr.Store(tmp_path / "tt.db")
    w.bot, w.feed, w.settings, w.rules = FakeBot(), FakeFeed(), tr.TraderSettings(), TradeRules()
    w.trader = w.make()
    run(w.poll())
    assert w.trader.live == {}


def test_paper_trade_full_cycle_with_wallet(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        assert w.live().trade.state == WAITING and TOKEN in w.feed.tokens
        await w.tick(96.8, bid=96.5, ask=97)                  # inside 95-100: buy at the ask
        await w.tick(100.1)                                   # +3: stop to entry + 1 = 98
        await w.tick(110)                                     # T1: stop to 107
        await w.tick(106.9, bid=106.5, ask=107)               # stop hit: sell at the bid

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.entry == D(97) and live.trade.exit == D("106.5")
    assert live.trade.end_reason == "target_1"
    net = _paper_net(97, 106.5)
    assert live.net == net.quantize(D("0.01")) and w.trader.book.day_net == live.net
    assert w.trader.wallet() == (D(15000) + net).quantize(D("0.01"))
    texts = w.texts()
    assert any("📥 Call NIFTY 26000 CE 22 Dec @95" in t and "between 95.00 and 100.00" in t for t in texts)
    assert any("✅ Bought" in t and "65 at 97.00" in t for t in texts)
    assert any("profit lock: stop 98" in t for t in texts) and any("target 1: stop 107" in t for t in texts)
    assert any("🟢 Sold" in t and "at 106.50" in t for t in texts)
    assert TOKEN not in w.feed.tokens
    assert all(t.startswith("🧪 PAPER") for t in texts)


def test_price_above_band_ignores_the_call(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(101, bid=100.5, ask=101)

    run(go())
    assert w.live().trade.end_reason == "price_above_band"
    assert w.trader.wallet() == D(15000) and any("price above band" in t for t in w.texts())


def test_not_enough_money_cancels(tmp_path):
    w = World(tmp_path, wallet=D(5000))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)

    run(go())
    assert w.live().trade.end_reason == "not_enough_money"
    assert any("💸 Skipped NIFTY 26000 CE" in t and "not enough money" in t for t in w.texts()) and w.trader.wallet() == D(5000)


def test_tagged_ignore_cancels_a_waiting_call_at_once(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(93, bid=92.5, ask=93)                    # below the band: waiting
        w.post(2, "Ignore", reply_to=1)
        await w.poll()

    run(go())
    assert w.live().trade.end_reason == "teacher_cancel" and w.trader.approvals == {}


def test_tagged_exit_on_a_held_trade_exits_after_30_s_without_an_answer(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await w.tick(101, bid=100.5, ask=101)
        w.post(2, "Exit", reply_to=1)
        await w.poll()
        assert len(w.trader.approvals) == 1
        ask = w.bot.sent[-1]
        assert "Exit NIFTY 26000 CE" in ask[0] and "No answer in 30 s: I exit." in ask[0]
        (l1, d1), (l2, d2) = ask[1]
        assert (l1, l2) == ("Exit now", "Keep") and d1[:2] == "x:" and d2 == "k:" + d1[2:] and len(d1) <= 64
        await w.clock(20)
        assert w.live().trade.state == OPEN
        await w.tick(101, bid=100.5, ask=101, secs=0)         # the feed keeps ticking meanwhile
        await w.clock(11)

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.end_reason == "teacher_exit_timeout"
    assert live.trade.exit == D("100.5")
    assert any("No answer in 30 s: exiting" in e for _, e in w.bot.edits)


def test_untagged_exit_asks_but_never_exits_on_timeout(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        w.post(2, "Exit ce")
        await w.poll()
        assert "will not exit without your answer" in w.bot.sent[-1][0]
        await w.clock(31)
        assert w.live().trade.state == OPEN and len(w.trader.approvals) == 1
        await w.clock(tr.UNTAGGED_ASK_SEC)

    run(go())
    assert w.live().trade.state == OPEN and w.trader.approvals == {}
    assert any("the trade is kept" in e for _, e in w.bot.edits)


def test_exit_button_sells_and_keep_button_keeps(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        w.post(2, "Exit ce")
        await w.poll()
        keep = w.button("Keep")
        assert await w.trader.on_press(keep, "Owner", OWNER_ID) == "Kept."
        assert await w.trader.on_press(keep, "Owner", OWNER_ID) == "This question is closed."
        w.post(3, "Book profit")
        await w.poll()
        await w.tick(99, bid=98.5, ask=99)
        assert await w.trader.on_press(w.button("Exit now"), "Owner", OWNER_ID) == "Exiting."

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.end_reason == "owner_exit" and live.trade.exit == D("98.5")


def test_square_off_by_the_clock_without_ticks(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        w.now = datetime(2026, 12, 21, 15, 14, 59, tzinfo=IST)
        w.feed.latest[TOKEN] = Quote(w.now, D(97), D("96.5"), D(97))   # a recent price, no tick event
        await w.trader.clock_tick()
        assert w.live().trade.state == OPEN
        await w.clock(1)

    run(go())
    assert w.live().trade.end_reason == "square_off" and w.live().trade.exit == D("96.5")


def test_restart_restores_an_open_trade(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)

    async def first():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await w.tick(100.1)

    run(first())
    wallet = w.trader.wallet()
    w.trader = w.make()                                       # a new process on the same stores

    async def second():
        await w.trader.clock_tick()
        live = w.live()
        assert (live.trade.state, live.trade.entry, live.trade.stop) == (OPEN, D(97), D(98))
        await w.tick(97.9, bid=97.5, ask=98)

    run(second())
    assert w.live().trade.state == CLOSED and w.live().trade.end_reason == "profit_lock"
    assert w.trader.wallet() == (wallet + D("97.5") * 65 - tb.side_charges("NFO", "SELL", D("97.5") * 65))


def test_day_loss_limit_stops_new_trades(tmp_path):
    w = World(tmp_path, rules=TradeRules(max_day_loss=D(500)))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await w.tick(79.9, bid=79.5, ask=80)                  # stop 80 hit: about -1,150
        w.post(2, CALL.replace("26000", "26000"))             # same option again
        await w.poll()

    run(go())
    assert w.live().net < -500 and w.trader.book.stopped_for_the_day
    assert any("Day loss limit" in t for t in w.texts())
    assert f"{CH}:2" not in w.trader.live and any("day loss limit" in t for t in w.texts())


def test_repeat_call_on_the_same_option_after_the_first_closed(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(101, bid=100.5, ask=101)                 # first call: above the band
        w.post(2, CALL)
        await w.poll()

    run(go())
    assert w.trader.live[f"{CH}:2"].trade.state == WAITING
    assert any("📥 Repeat call" in t for t in w.texts())


def test_repeat_calls_can_be_switched_off_and_late_calls_are_not_traded(tmp_path):
    w = World(tmp_path, repeat_calls=False)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(101, bid=100.5, ask=101)
        w.post(2, CALL)
        await w.poll()
        w.post(3, CALL.replace("26000", "26100"), delay=1)
        w.now += timedelta(seconds=90)
        await w.poll()

    run(go())
    assert f"{CH}:2" not in w.trader.live and f"{CH}:3" not in w.trader.live


def test_trading_off_takes_no_new_calls(tmp_path):
    w = World(tmp_path, trading=False)
    w.post(1, CALL)
    run(w.poll())
    assert w.trader.live == {} and any("TE_TRADING is off" in t for t in w.texts())


def test_real_mode_trade_uses_zerodha_stop_order(tmp_path):
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)                  # buy: limit 100, fake fills 98
        live = w.live()
        assert live.trade.entry == D(98) and live.stop_order is not None
        assert fake.orders_[live.stop_order]["trigger_price"] == D(80)
        await w.tick(101.5)                                    # lock: stop 99 moved at Zerodha
        assert fake.orders_[live.stop_order]["trigger_price"] == D(99)
        fake.trigger_stop(98.8)                                # Zerodha's stop sells between ticks
        w.trader.last_stop_check = 0
        await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.exit == D("98.8") and fake.position == 0
    assert len([p for p in fake.placed if p["side"] == "SELL"]) == 1           # only the stop order
    assert all(t.startswith("💰 REAL") for t in w.texts())


def test_real_mode_square_off_cancels_the_stop_and_sells(tmp_path):
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)
        await w.tick(103, bid=102.5, ask=103, secs=0)

    run(go())
    live = w.live()
    assert live.trade.end_reason == "square_off" and live.trade.state == CLOSED and fake.position == 0
    stop = [o for o in fake.orders_.values() if o["order_type"] == "SL"][0]
    assert stop["status"] == "CANCELLED"
    sell = fake.placed[-1]
    assert (sell["order_type"], sell["price"]) == ("LIMIT", D("100.45"))       # 2% below 102.5
    assert live.trade.exit == D("100.95") and live.sell_orders == 1


def test_real_mode_refuses_an_option_the_account_already_holds(tmp_path):
    fake = FakeKite()
    fake.position = 65
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)

    run(go())
    assert w.live().trade.end_reason == "account_already_holds_this_option" and fake.placed == []


def test_real_mode_unclear_buy_is_recovered_from_zerodha(tmp_path):
    class Boom(tb.KiteBroker):
        calls = 0

        async def buy(self, *a, **k):
            await super().buy(*a, **k)
            raise tb.BrokerError("lost the reply")

    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=Boom(fake, tb.RealSettings(), sleep=_nosleep, log=lambda m: None))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        assert w.live().needs_recovery
        await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == OPEN and live.bought_qty == 65 and live.trade.entry == D(98)
    assert live.stop_order is not None and len([p for p in fake.placed if p["side"] == "BUY"]) == 1


def test_settings_validation():
    assert tr.TraderSettings.from_env(lambda k: {"TE_MODE": "REAL", "TE_PAPER_WALLET": "20000",
                                                 "TE_TRADING": "off"}.get(k)) == \
           tr.TraderSettings(mode="real", paper_wallet=D(20000), trading=False, corrections=True, fresh_replace=True,
                             delete_cancels=True, delete_exits=True, read_all=True)
    with pytest.raises(ValueError):
        tr.TraderSettings(mode="live")
    with pytest.raises(ValueError):
        tr.TraderSettings(paper_wallet=D(0))


def test_classify_follow_ups():
    assert tr.classify("EXIT", "Exit ce") == "exit"
    assert tr.classify("CANCEL", "Ignore") == "cancel"
    assert tr.classify("UNCLEAR", "Wait for trigger don't buy now") == "cancel"
    assert tr.classify("UNCLEAR", "Wait for 230") is None
    assert tr.classify("UNCLEAR", "Don’t  buy") == "cancel"
    assert tr.classify("UPDATE", "95😞") is None


def test_service_runs_the_trader_with_its_own_log():
    cmd = ts.trader_command()
    assert cmd[-2].endswith("teacher_trader.py") and cmd[-1] == "run"
    assert ts.LOGS["trader"].name == "teacher_trader.log"
    with pytest.raises(SystemExit):
        ts.main(["--program", "reader"])                      # the reader needs --chat-id


def test_a_crashing_sell_is_retried_and_never_lost(tmp_path):
    class Flaky(tb.PaperBroker):
        fails = 1

        async def sell(self, *a, **k):
            if self.fails:
                self.fails -= 1
                raise RuntimeError("client closed")
            return await super().sell(*a, **k)

    w = World(tmp_path)
    w.trader.broker = Flaky(w.trader.wallet)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await w.tick(79.9, bid=79.5, ask=80)                  # stop: the first sell crashes
        assert w.live().trade.state == OPEN and w.live().retry_exit == "stop"
        w.live().next_retry = 0
        await w.clock(1)

    run(go())
    assert w.live().trade.state == CLOSED and w.live().trade.end_reason == "stop"
    assert any("Sell of" in t and "failed" in t for t in w.texts())


def test_no_broker_yet_leaves_trades_untouched(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)
    run(w.poll())
    w.trader.broker = None

    async def go():
        await w.tick(96.8, bid=96.5, ask=97)
        await w.clock(1)

    run(go())
    assert w.live().trade.state == WAITING


def test_product_setting():
    assert tr.TraderSettings.from_env(lambda k: {"TE_PRODUCT": "nrml"}.get(k)).product == "NRML"
    with pytest.raises(ValueError):
        tr.TraderSettings(product="CNC")


def test_tick_feed_reconnects_after_silence():
    class Sock:
        def __init__(self):
            self.sent = []

        async def send(self, m):
            self.sent.append(m)

        async def recv(self):
            await asyncio.sleep(3600)

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

    async def go():
        socks, logs, stop = [], [], asyncio.Event()

        def connect(url):
            socks.append(Sock())
            if len(socks) == 2:
                stop.set()
            return socks[-1]

        feed = tk.TickFeed("k", lambda: "t", None, connect=connect, log=logs.append)
        feed.tokens.add(TOKEN)
        real_wait_for = asyncio.wait_for

        async def fast_wait_for(aw, timeout):            # time out at once: simulates 30 s of silence
            if hasattr(aw, "close"):
                aw.close()
            raise asyncio.TimeoutError

        tk.asyncio.wait_for = fast_wait_for
        try:
            await feed.run(stop)
        finally:
            tk.asyncio.wait_for = real_wait_for
        return socks, logs

    socks, logs = run(go())
    assert len(socks) == 2 and any("ConnectionError" in l for l in logs)
    assert json.loads(socks[0].sent[0]) == {"a": "subscribe", "v": [TOKEN]}
    assert json.loads(socks[0].sent[1]) == {"a": "mode", "v": ["full", [TOKEN]]}


def test_untagged_exit_naming_one_option_asks_only_about_it(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)

    class TwoInstruments:
        async def resolve(self, underlying, strike, option_type, expiry, day):
            return contract(strike=strike, tradingsymbol=f"S{strike}", token=strike)

    w.trader.instruments = TwoInstruments()
    w.post(2, CALL.replace("26000", "26100"))

    async def go():
        await w.poll()
        assert len(w.trader.live) == 2
        w.post(3, "Exit 26100 ce")
        await w.poll()

    run(go())
    assert [a.call_id for a in w.trader.approvals.values()] == [f"{CH}:2"]


def test_a_call_edited_before_we_saw_it_is_not_traded(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)
    w.obs.process(to.ChannelEvent(CH, 1, "edit", w.now, w.now + timedelta(seconds=1),
                                  CALL.replace("@95", "@96"), revision=1766300000))
    w.now += timedelta(seconds=1)
    run(w.poll())
    assert w.trader.live == {} and any("edited it before we could buy" in t for t in w.texts())


# =============================================================================== audit fixes (19 Dec)
def test_real_sell_without_a_price_keeps_zerodha_stop_order():
    """Audit 1: a feed gap must never cancel the stop order and leave the position bare."""
    async def go():
        fake = FakeKite()
        kb = _kb(fake)
        buy = await kb.buy(contract(), 65, D(100), Quote(T0, D(96), None, D(96)), "c1", 1)
        stop = await kb.protect(contract(), 65, D(80), "c1", 1)
        sell = await kb.sell(contract(), 65, lambda: None, "c1", set(buy.ids), restop=D(80))
        return fake, stop, sell

    fake, stop, sell = run(go())
    assert fake.orders_[stop]["status"] == "TRIGGER PENDING" and fake.position == 65
    assert sell.qty == 0 and sell.left == 65 and not sell.stop_cancelled
    assert len(fake.placed) == 2 and "no live price" in sell.notes[0]


def test_real_sell_that_cannot_finish_places_the_stop_order_again():
    """Audit 1: once the stop was cancelled, whatever is still held gets a stop order again."""
    async def go():
        fake = FakeKite()
        fake.sell_fill = False
        kb = _kb(fake)
        buy = await kb.buy(contract(), 65, D(100), Quote(T0, D(96), None, D(96)), "c1", 1)
        await kb.protect(contract(), 65, D(80), "c1", 1)
        live = Quote(T0, D(110), D("109.5"), D(110))
        seq = iter([live, live, None])                          # the price stops during the ladder
        sell = await kb.sell(contract(), 65, lambda: next(seq, None), "c1", set(buy.ids), restop=D(80))
        return fake, sell

    fake, sell = run(go())
    assert sell.qty == 0 and sell.left == 65 and sell.stop_cancelled and sell.stop_order
    new = fake.orders_[sell.stop_order]
    assert (new["order_type"], new["status"], new["quantity"], new["trigger_price"]) == \
           ("SL", "TRIGGER PENDING", 65, D(80))
    working = [o for o in fake.orders_.values() if o["transaction_type"] == "SELL" and o["status"] not in
               tk.DONE_STATUSES]
    assert working == [new]                                     # exactly one protective order, no stray sell


def test_real_trade_through_a_feed_gap_keeps_the_stop_then_sells(tmp_path):
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        stop = w.live().stop_order
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)     # square-off, last price hours old
        await w.trader.clock_tick()
        live = w.live()
        assert live.trade.state == OPEN and live.retry_exit == "square_off" and live.stop_order == stop
        assert fake.orders_[stop]["status"] == "TRIGGER PENDING" and fake.position == 65
        assert any("no live price" in t and "stop order is in place" in t for t in w.texts())
        await w.tick(103, bid=102.5, ask=103, secs=1)          # the feed is back
        live.next_retry = 0
        await w.clock(1)
        return stop

    stop = run(go())
    assert w.live().trade.state == CLOSED and fake.position == 0
    assert fake.orders_[stop]["status"] == "CANCELLED" and w.live().trade.exit == D("100.95")


def test_paper_never_sells_at_a_stale_price(tmp_path):
    """Audit 4: bought at 10:00, no price since, square-off at 15:15: no fill at the morning price."""
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        wallet = w.trader.wallet()
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)
        await w.trader.clock_tick()
        assert w.live().trade.state == OPEN and w.trader.wallet() == wallet
        assert any("no live price" in t for t in w.texts())
        await w.tick(90.2, bid=90, ask=90.5)                    # a live price at last
        w.live().next_retry = 0
        await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.end_reason == "square_off" and live.trade.exit == D(90)


def test_day_loss_limit_stays_locked_when_a_later_trade_wins_back(tmp_path):
    """Audit 2: two trades at once; the loser hits the limit, the winner recovers some: still locked."""
    w = World(tmp_path, rules=TradeRules(max_day_loss=D(1000)))
    t2 = TOKEN + 100
    w.post(1, CALL)
    w.post(2, CALL.replace("26000", "26100"))

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await w.tick(96.8, bid=96.5, ask=97, token=t2)
        await w.tick(79.9, bid=79.5, ask=80)                    # trade 1: stop 80 hit, about -1,200
        assert w.trader.book.stopped_for_the_day
        await w.tick(100.1, token=t2)
        await w.tick(110, token=t2)
        await w.tick(106.9, bid=106.5, ask=107, token=t2)       # trade 2: about +557
        assert -1000 < w.trader.book.day_net < 0 and w.trader.book.stopped_for_the_day
        w.post(3, CALL.replace("26000", "26200"))
        await w.poll()

    run(go())
    assert w.live(2).trade.state == CLOSED and w.live(2).net > 0
    assert f"{CH}:3" not in w.trader.live and any("26200 CE 22 Dec not traded: day loss limit" in t for t in w.texts())
    assert sum("🛑 Day loss limit" in t for t in w.texts()) == 1

    w.trader = w.make()                                         # restart: still locked
    w.post(4, CALL.replace("26000", "26300"))
    run(w.poll())
    assert w.trader.book.stopped_for_the_day and f"{CH}:4" not in w.trader.live


def test_book_loss_lock_survives_restore_in_closing_order():
    from teacher_trade import Action, CANCEL as A_CANCEL  # noqa: F401
    rules = TradeRules(max_day_loss=D(1000))
    book = TeacherBook(rules)
    for k, sym in ((1, "A"), (2, "B")):
        book.admit(k, sym, CallLevels(D(80), D(80), (D(90),), D(60)), T0, expiry=EXP)
    for k in (1, 2):
        tr_ = book.trades[k][1]
        tr_.on_quote(Quote(T0, D(80), None, D(80)))
        tr_.bought(D(80), T0)
        tr_.teacher_exit("x")
        tr_.sold(D(80), T0)
    book.record_result(1, "-1200")
    book.record_result(2, "+600")
    assert book.stopped_for_the_day and book.day_net == D(-600)
    again = TeacherBook(rules)
    again.restore(1, "A", book.trades[1][1], "-1200")
    again.restore(2, "B", book.trades[2][1], "+600")
    assert again.stopped_for_the_day
    assert again.admit(3, "C", CallLevels(D(80), D(80), (D(90),), D(60)), T0, expiry=EXP) == (None, "day_loss_limit")


def test_trader_restart_keeps_the_saved_loss_lock(tmp_path):
    w = World(tmp_path)
    w.store.put("halted_paper", T0.date().isoformat())
    w.trader = w.make()
    w.post(1, CALL)
    run(w.poll())
    assert w.trader.book.stopped_for_the_day and w.trader.live == {}
    assert any("day loss limit" in t for t in w.texts())


def test_old_exit_button_after_a_restart_cannot_close_another_trade(tmp_path):
    """Audit 3: a question's button from before a restart matches no new question."""
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        w.post(2, "Exit ce")
        await w.poll()
        old = w.button("Exit now")
        w.trader = w.make()                                     # restart: the question is gone
        await w.trader.clock_tick()
        w.post(3, "Book profit")
        await w.poll()
        new = w.button("Exit now")
        assert old != new
        assert await w.trader.on_press(old, "Owner", OWNER_ID) == "This question is closed."
        assert w.live().trade.state == OPEN and len(w.trader.approvals) == 1
        assert await w.trader.on_press("x:" + "1", "Owner", OWNER_ID) == "This question is closed."
        assert await w.trader.on_press(new, "Owner", OWNER_ID) == "Exiting."

    run(go())
    assert w.live().trade.state == CLOSED and w.live().trade.end_reason == "owner_exit"


# =============================================================================== second audit
class Crash(Exception):
    """The process dies here (the test then starts a new trader on the same files)."""


class CrashBot(FakeBot):
    def __init__(self, on, exc=Crash):
        super().__init__()
        self.on, self.exc = on, exc

    async def send(self, text, buttons=None):
        if self.on and self.on in text:
            self.on = None
            raise self.exc(text)
        return await super().send(text, buttons)


def _working_stops(fake):
    return [o for o in fake.orders_.values() if o["order_type"] == "SL" and o["status"] not in tk.DONE_STATUSES]


def test_real_buy_whose_reply_is_lost_and_not_found_is_recovered(tmp_path):
    """Audit 2.1: Zerodha bought but its reply was lost and the tag lookup found nothing."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        fake.ambiguous_next_place, fake.hide_orders = True, 8   # 3 pre-buy reads + 5 lookups by tag see nothing
        await w.tick(96.8, bid=96.5, ask=97)
        assert w.live().needs_recovery and fake.position == 65
        await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == OPEN and live.bought_qty == 65 and live.trade.entry == D(98)
    assert len([p for p in fake.placed if p["side"] == "BUY"]) == 1
    assert [o["order_id"] for o in _working_stops(fake)] == [live.stop_order]


def test_real_buy_seen_only_in_the_position_waits_for_its_order_and_is_protected(tmp_path):
    """Audit 2.1 / 3.3 / 4.4: the order list lags, the position shows the buy. Nothing is taken
    without its order (it may still be working), and no stop order is placed on the word of the
    position alone (if the position were the stale one, it would sell short). Once both agree,
    it is protected."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        fake.ambiguous_next_place, fake.hide_orders = True, 10 ** 6
        await w.tick(96.8, bid=96.5, ask=97)
        await w.clock(1)
        live = w.live()
        assert live.trade.state == BUYING and live.needs_recovery and live.bought_qty == 0
        assert _working_stops(fake) == []                        # position 65, order list 0: not sure
        w.trader.last_stop_check = 0
        await w.clock(1)
        assert _working_stops(fake) == [] and len([p for p in fake.placed if p["side"] == "BUY"]) == 1
        fake.hide_orders = 0                                     # the order list catches up
        live.next_retry, w.trader.last_stop_check = 0, 0
        await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == OPEN and live.bought_qty == 65 and live.trade.entry == D(98)
    assert [o["order_id"] for o in _working_stops(fake)] == [live.stop_order]
    assert len([p for p in fake.placed if p["side"] == "BUY"]) == 1


def test_real_unclear_order_not_found_is_never_called_not_placed():
    async def go():
        fake = FakeKite()
        fake.ambiguous_next_place, fake.hide_orders = True, 5
        await _kb(fake).buy(contract(), 65, D(100), Quote(T0, D(96), None, D(96)), "c1", 1)

    with pytest.raises(tb.OrderUnclear):
        run(go())


def test_real_crash_while_announcing_the_buy_leaves_the_stop_order_in_place(tmp_path):
    """Audit 2.2: the stop order goes to Zerodha before any Telegram message."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.bot = CrashBot("Bought", Die)
    w.trader = w.make(_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)

    with pytest.raises(Die):
        run(go())
    assert fake.position == 65 and len(_working_stops(fake)) == 1
    w.trader = w.make(_kb(fake))                                # restart
    run(w.clock(1))
    live = w.live()
    assert live.trade.state == OPEN and live.stop_order == _working_stops(fake)[0]["order_id"]
    assert len(_working_stops(fake)) == 1


@pytest.mark.parametrize("lost", ["before_sending", "after_sending"])
def test_real_restart_with_a_held_trade_and_no_stop_on_record_protects_it(tmp_path, lost):
    """Audit 2.2: the trader died between the buy and saving the stop order: after the restart
    every held trade gets a stop order (one already at Zerodha is adopted, never doubled)."""
    class Dies(tb.KiteBroker):
        async def protect(self, c, qty, stop, call_id, attempt):
            if lost == "after_sending":
                await super().protect(c, qty, stop, call_id, attempt)
            return None                                         # the id never reached the database

    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=Dies(fake, tb.RealSettings(), sleep=_nosleep, log=lambda m: None))
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    assert w.live().trade.state == OPEN and w.live().stop_order is None
    w.trader = w.make(_kb(fake))                                # restart
    run(w.clock(1))
    live = w.live()
    stops = _working_stops(fake)
    assert len(stops) == 1 and live.stop_order == stops[0]["order_id"]
    assert (stops[0]["quantity"], stops[0]["trigger_price"]) == (65, live.trade.stop)
    assert any("stop order at Zerodha placed again" in t or "found its stop order at Zerodha" in t
               for t in w.texts())


def test_real_sell_whose_state_cannot_be_read_still_ends_protected(tmp_path):
    """Audit 2.3: the stop was cancelled, then the sell order's final state could not be read."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        old = w.live().stop_order
        fake.sell_fill, fake.unreadable_sells = False, True
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)
        await w.tick(103, bid=102.5, ask=103, secs=0)           # square-off with a live price
        return old

    old = run(go())
    live = w.live()
    assert live.trade.state == OPEN and live.retry_exit == "square_off" and fake.position == 65
    assert fake.orders_[old]["status"] == "CANCELLED"
    stops = _working_stops(fake)
    assert len(stops) == 1 and live.stop_order == stops[0]["order_id"] != old and stops[0]["quantity"] == 65
    assert any("still held" in t and "stop order is in place" in t for t in w.texts())


def test_day_loss_cancel_is_saved_before_any_message(tmp_path):
    """Audit 2.4: the trader dies while announcing the loss; the waiting call must stay cancelled."""
    w = World(tmp_path, rules=TradeRules(max_day_loss=D(1000)))
    w.bot = CrashBot("Sold")
    w.trader = w.make()
    t2 = TOKEN + 100
    w.post(1, CALL)
    w.post(2, CALL.replace("26000", "26100"))

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await w.tick(79.9, bid=79.5, ask=80)                    # stop hit, about -1,200: limit reached

    with pytest.raises(Crash):
        run(go())
    w.trader = w.make()                                         # restart
    run(w.clock(1))
    run(w.tick(96.8, bid=96.5, ask=97, token=t2))
    second = w.live(2)
    assert w.trader.book.stopped_for_the_day
    assert second.trade.state != OPEN and second.bought_qty == 0 and second.trade.end_reason == "day_loss_limit"


def test_restart_cancels_a_waiting_call_once_the_loss_lock_is_saved(tmp_path):
    """Audit 2.4: the lock was saved but the waiting call's cancel was not: cancelled at restart."""
    w = World(tmp_path)
    w.post(1, CALL)
    run(w.poll())
    assert w.live().trade.state == WAITING
    w.store.put("halted_paper", T0.date().isoformat())
    w.trader = w.make()                                         # restart
    run(w.clock(1))
    run(w.tick(96.8, bid=96.5, ask=97))
    live = w.live()
    assert live.bought_qty == 0 and live.trade.end_reason == "day_loss_limit"
    assert any("cancelled: day loss limit" in t for t in w.texts())
    assert w.store.trades("paper", T0.date())[0]["bought_qty"] == 0
    assert json.loads(w.store.trades("paper", T0.date())[0]["snap"])["state"] != WAITING


def test_buy_is_refused_once_the_day_is_stopped(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)
    run(w.poll())
    w.trader.book.halt()                                        # however the lock was reached
    run(w.tick(96.8, bid=96.5, ask=97))
    assert w.live().bought_qty == 0 and w.live().trade.end_reason == "day_loss_limit"


def test_rejected_stop_order_is_never_reported_as_in_place(tmp_path):
    """Audit 2.5: Zerodha rejected the stop order, then the price feed stopped."""
    fake = FakeKite()
    fake.reject_stops = True
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        assert w.live().stop_order is None and fake.orders_["O2"]["status"] == "REJECTED"
        assert any("🛡 Stop" in t and "NO stop order at Zerodha (Zerodha rejected" in t for t in w.texts())
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)     # square-off, the last price hours old
        await w.trader.clock_tick()
        texts = w.texts()
        assert not any("stop order is in place" in t for t in texts)
        assert any("No stop order at Zerodha now" in t for t in texts)
        assert w.live().stop_order is None
        fake.reject_stops = False                               # e.g. the price is back above the stop
        w.live().next_protect, w.trader.last_stop_check = 0, 0
        await w.clock(1)

    run(go())
    live = w.live()
    stops = _working_stops(fake)
    assert len(stops) == 1 and live.stop_order == stops[0]["order_id"]
    assert any("stop order at Zerodha placed again" in t for t in w.texts())


# =============================================================================== third audit
def test_real_sell_filled_with_its_reply_lost_never_gets_a_stop_on_nothing(tmp_path):
    """Audit 3.1: Zerodha sold everything but the sell's state could not be read. No stop order
    may be placed on the gone position (it would sell short); the sale is found and booked."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        fake.unreadable_sells = True                             # fills at once, state unreadable
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)
        await w.tick(103, bid=102.5, ask=103, secs=0)           # square-off
        assert fake.position == 0 and _working_stops(fake) == []
        assert w.live().trade.state == OPEN and w.live().stop_order is None
        w.trader.last_stop_check = 0
        await w.clock(1)                                         # the order list shows the sale

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.exit == D("100.95") and live.sold_qty == 65
    assert fake.position == 0 and _working_stops(fake) == []
    assert len([p for p in fake.placed if p["order_type"] == "SL"]) == 1


def test_real_stop_that_sold_while_the_trader_was_down_is_booked_not_replaced(tmp_path):
    """Audit 3.2: the stop order's id was never saved, then it sold while the trader was down."""
    class Dies(tb.KiteBroker):
        async def protect(self, c, qty, stop, call_id, attempt):
            await super().protect(c, qty, stop, call_id, attempt)
            return None

    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=Dies(fake, tb.RealSettings(), sleep=_nosleep, log=lambda m: None))
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    assert w.live().stop_order is None
    fake.trigger_stop(79.5)                                      # while the trader is down
    w.trader = w.make(_kb(fake))                                 # restart
    run(w.clock(1))
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.exit == D("79.5") and fake.position == 0
    assert _working_stops(fake) == [] and len([p for p in fake.placed if p["order_type"] == "SL"]) == 1


def test_real_buy_that_fills_after_recovery_gave_up_is_taken_and_protected(tmp_path):
    """Audit 3.3 / 4.2: the unclear buy was never seen in a minute: the call ends (never a second
    buy beside it). Later Zerodha shows it filled: it is taken, protected and sold."""
    fake = FakeKite()
    fake.buy_fill = "none"                                       # the order rests unfilled
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        fake.ambiguous_next_place, fake.hide_orders = True, 10 ** 6
        await w.tick(96.8, bid=96.5, ask=97)
        w.live().unclear_until = 0                               # a minute passed: never seen
        await w.clock(1)
        assert w.live().trade.state == CANCELLED and w.live().trade.end_reason == "buy_order_unclear"
        await w.tick(96.8, bid=96.5, ask=97)                     # in the band again: no second buy
        assert len([p for p in fake.placed if p["side"] == "BUY"]) == 1
        o = fake.orders_["O1"]
        fake._fill(o, 65, 98.0)                                  # it fills now
        fake.hide_orders = 0
        w.trader.last_stop_check = 0
        await w.clock(1)
        live = w.live()
        assert live.trade.state == OPEN and live.bought_qty == 65 and live.trade.entry == D(98)
        stops = _working_stops(fake)
        assert len(stops) == 1 and stops[0]["quantity"] == 65 and live.stop_order == stops[0]["order_id"]
        assert live.retry_exit == "late_fill"
        await w.tick(99, bid=98.5, ask=99)
        live.next_retry = 0
        await w.clock(1)                                         # the call had ended: sold

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and fake.position == 0 and _working_stops(fake) == []
    assert len([p for p in fake.placed if p["side"] == "BUY"]) == 1 and fake.high == 65
    assert any("filled an earlier buy" in t for t in w.texts())


def test_real_partial_buy_that_completes_later_is_fully_protected(tmp_path):
    """Audit 3.3: 32 of 65 filled while the order was unseen; the rest filled later."""
    fake = FakeKite()
    fake.buy_fill = "partial"
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        fake.ambiguous_next_place, fake.hide_orders = True, 10 ** 6
        await w.tick(96.8, bid=96.5, ask=97)
        await w.clock(1)
        assert w.live().trade.state == BUYING and _working_stops(fake) == []   # list and position disagree
        o = fake.orders_["O1"]                                   # the other 33 fill
        o.update(filled_quantity=65, pending_quantity=0, status="COMPLETE", average_price=98.0)
        fake.position += 33
        fake.hide_orders = 0
        w.live().next_retry, w.trader.last_stop_check = 0, 0
        await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == OPEN and live.bought_qty == 65 and fake.position == 65
    stops = _working_stops(fake)
    assert len(stops) == 1 and stops[0]["quantity"] == 65 and live.stop_order == stops[0]["order_id"]


def test_paper_trade_left_open_at_the_close_is_booked_at_the_last_price(tmp_path):
    """Audit 3.4: no live price from the morning to the close; booked at 15:35, wallet back."""
    w = World(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await w.tick(99, bid=98.5, ask=99)
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)
        await w.trader.clock_tick()                              # square-off: no live price
        assert w.live().trade.state == OPEN
        w.now = datetime(2026, 12, 21, 15, 35, tzinfo=IST)
        await w.trader.clock_tick()

    run(go())
    live = w.live()
    net = _paper_net(97, "98.5")
    assert live.trade.state == CLOSED and live.trade.end_reason == "close_estimate" and live.trade.exit == D("98.5")
    assert live.net == net.quantize(D("0.01")) and w.trader.wallet() == (D(15000) + net).quantize(D("0.01"))
    assert any("📊" in t and "1 trade," in t for t in w.texts())
    assert any("an estimate" in t for t in w.texts())


def test_paper_trade_left_open_overnight_is_booked_the_next_morning(tmp_path):
    """Audit 3.4: the trader was not running at the close; the next day it books yesterday's trade."""
    w = World(tmp_path)
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    run(w.tick(99, bid=98.5, ask=99, secs=15))                  # saved (every 10 s)
    w.trader = w.make()                                          # down over the close; next morning
    w.now = datetime(2026, 12, 22, 9, 0, tzinfo=IST)
    run(w.trader.clock_tick())
    row = w.store.trades("paper", date(2026, 12, 21))[0]
    snap = json.loads(row["snap"])
    net = _paper_net(97, "98.5").quantize(D("0.01"))
    assert snap["state"] == CLOSED and snap["exit"] == "98.5" and D(row["net"]) == net
    assert w.trader.wallet() == D(15000) + net
    assert any("📕 21 Dec" in t for t in w.texts())
    run(w.trader.clock_tick())                                   # only once
    assert sum("📕" in t for t in w.texts()) == 1


# =============================================================================== fourth audit
def _add_order(fake, call_id, kind, attempt, side, qty, price, status="COMPLETE"):
    """An order of this call that Zerodha shows (e.g. one whose reply was lost earlier)."""
    fake.n += 1
    oid = f"O{fake.n}"
    o = {"order_id": oid, "tag": tb.order_tag(call_id, kind, attempt), "transaction_type": side,
         "order_type": "LIMIT", "tradingsymbol": SYM, "exchange": "NFO", "product": "MIS", "quantity": qty,
         "price": price, "trigger_price": None, "status": "OPEN", "filled_quantity": 0, "average_price": 0,
         "pending_quantity": qty, "order_timestamp": fake.ts()}
    fake.orders_[oid] = o
    if status == "COMPLETE":
        fake._fill(o, qty, price)
    return oid


def test_real_stop_that_sells_while_being_resized_is_replaced_only_for_what_is_left(tmp_path):
    """Audit 4.1: 32 bought and protected; 33 more fill; while the 32 stop order is cancelled to
    be resized, it sells. The new stop order covers the 33 left (never 65: that would go short)."""
    class SellsOnCancel(FakeKite):
        armed = False

        async def cancel(self, oid):
            o = self.orders_[oid]
            if self.armed and o["order_type"] == "SL" and o["status"] == "TRIGGER PENDING":
                self.armed = False
                self._fill(o, o["quantity"], 85.0)              # it triggered just before the cancel
            return await super().cancel(oid)

    fake = SellsOnCancel()
    fake.buy_fill, fake.strict = "partial", True
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)                     # 32 of 65, the rest cancelled
        live = w.live()
        assert live.held == 32 and fake.orders_[live.stop_order]["quantity"] == 32
        _add_order(fake, live.call_id, "B", 9, "BUY", 33, 98.0)  # an earlier order fills 33 more
        fake.armed = True
        w.trader.last_stop_check = 0
        await w.clock(1)

    run(go())
    live = w.live()
    stops = _working_stops(fake)
    assert fake.position == 33 and live.held == 33 and live.trade.state == OPEN
    assert len(stops) == 1 and stops[0]["quantity"] == 33 and live.stop_order == stops[0]["order_id"]
    fake.trigger_stop(80.0)
    assert fake.position == 0 and fake.low == 0                  # never short


def test_real_unclear_buy_is_never_followed_by_a_second_buy(tmp_path):
    """Audit 4.2: the first buy stays unresolved past the recovery window. The call ends; however
    the price moves, no second buy goes out, and when the first fills Zerodha holds one lot."""
    fake = FakeKite()
    fake.buy_fill = "none"
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        fake.ambiguous_next_place, fake.hide_orders = True, 10 ** 6
        await w.tick(96.8, bid=96.5, ask=97)
        for _ in range(3):
            w.live().next_retry = 0
            await w.clock(1)                                     # inside the minute: still looking
        assert w.live().trade.state == BUYING
        w.live().unclear_until, w.live().next_retry = 0, 0
        await w.clock(1)
        for px in (96, 97, 98):
            await w.tick(px - 0.2, bid=px - 0.5, ask=px)
        fake.hide_orders = 0
        fake._fill(fake.orders_["O1"], 65, 98.0)
        w.trader.last_stop_check = 0
        await w.clock(1)

    run(go())
    assert len([p for p in fake.placed if p["side"] == "BUY"]) == 1 and fake.high == 65
    assert w.live().held == 65 and len(_working_stops(fake)) == 1


def test_real_working_buy_order_blocks_a_new_buy_and_is_cancelled(tmp_path):
    """Audit 4.2: a buy order of this option is still working at Zerodha: no new buy beside it,
    and a working buy order of a call that is not buying is cancelled by the 5 s check."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)
    run(w.poll())
    oid = _add_order(fake, w.live().call_id, "B", 7, "BUY", 65, 99.0, status="OPEN")
    run(w.tick(96.8, bid=96.5, ask=97))
    assert w.live().trade.end_reason == "account_already_holds_this_option"
    assert len([p for p in fake.placed if p["side"] == "BUY"]) == 0
    w.trader.last_stop_check = 0
    run(w.clock(1))
    assert fake.orders_[oid]["status"] == "CANCELLED" and fake.position == 0


def test_real_buy_that_fills_after_the_trade_closed_is_protected_and_sold(tmp_path):
    """Audit 4.3: the trade bought, sold and closed; then an earlier buy order of the call fills.
    It is reopened, protected at once and sold; the day's result counts both."""
    fake = FakeKite()
    fake.strict = True
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await w.tick(79.9, bid=79.5, ask=80)                     # stop: sold
        live = w.live()
        assert live.trade.state == CLOSED and fake.position == 0
        _add_order(fake, live.call_id, "B", 9, "BUY", 65, 97.0)  # the late fill
        w.trader.last_stop_check = 0
        await w.clock(1)
        assert live.trade.state == OPEN and live.held == 65 and live.retry_exit == "late_fill"
        assert len(_working_stops(fake)) == 1 and _working_stops(fake)[0]["quantity"] == 65
        await w.tick(90, bid=89.5, ask=90)                       # a live price: sold at once
        live.next_retry = 0
        await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and fake.position == 0 and _working_stops(fake) == []
    assert live.bought_qty == 130 and live.sold_qty == 130 and fake.low == 0
    assert w.trader.book.day_net == live.net and w.store.trades("real", T0.date())[0]["net"] == str(live.net)
    assert any("after the trade closed" in t for t in w.texts())


def test_real_sell_with_a_lagging_order_list_still_cancels_the_known_stop_order(tmp_path):
    """Audit 4.4: the order list leaves out the stop order while the trade sells: the stop order
    the trader knows is cancelled by its id, so it never stays working on a sold position."""
    fake = FakeKite()
    fake.strict = True
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        stop = w.live().stop_order
        fake.hide_ids = {stop}                                   # the list leaves out the stop order
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)
        await w.tick(103, bid=102.5, ask=103, secs=0)           # square-off
        return stop

    stop = run(go())
    assert w.live().trade.state == CLOSED and fake.position == 0
    assert fake.orders_[stop]["status"] == "CANCELLED" and _working_stops(fake) == []


def test_real_empty_position_read_never_cuts_a_valid_stop_order(tmp_path):
    """Audit 4.4: Zerodha's positions come back empty for a moment while it holds 65 (its order
    list says so): the stop order stays; a long disagreement is reported."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        stop = w.live().stop_order
        fake.empty_positions = 10 ** 6
        w.trader.last_stop_check = 0
        await w.clock(1)
        assert fake.orders_[stop]["status"] == "TRIGGER PENDING" and w.live().stop_order == stop
        w.trader.mismatch[SYM] -= tr.MISMATCH_ALERT_SEC          # a minute later, still so
        w.trader.last_stop_check = 0
        await w.clock(1)
        return stop

    stop = run(go())
    assert fake.orders_[stop]["status"] == "TRIGGER PENDING" and len(_working_stops(fake)) == 1
    assert any("order list adds up to 65" in t for t in w.texts())


def _next_morning(fake):
    """Zerodha the next day: an empty order list, what is still held carried in overnight."""
    fake.orders_.clear()
    fake.overnight = fake.position


@pytest.mark.parametrize("empty_read", [False, True])
def test_real_trade_still_held_the_next_day_stays_on_the_books(tmp_path, empty_read):
    """Audit 4.5 / 5.4: the next day Zerodha still holds the option: it is not booked as closed
    (the owner is told), also when one position read comes back empty; once Zerodha shows it
    gone on two reads a minute apart, it is booked."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    run(w.tick(99, bid=98.5, ask=99, secs=15))
    _next_morning(fake)
    w.trader = w.make(_kb(fake))                                 # restart the next morning
    w.now = datetime(2026, 12, 22, 9, 20, tzinfo=IST)
    if empty_read:
        fake.empty_positions = 1
    for _ in range(3):
        run(w.trader.clock_tick())
        w.trader.old_next = 0
    row = w.store.trades("real", date(2026, 12, 21))[0]
    assert json.loads(row["snap"])["state"] == OPEN and row["net"] is None
    assert any("still holds 65" in t for t in w.texts()) and not any("📕" in t for t in w.texts())
    _add_order(fake, "owner", "M", 1, "SELL", 65, 101.0)        # the owner sells it in Zerodha
    run(w.trader.clock_tick())
    assert w.store.trades("real", date(2026, 12, 21))[0]["net"] is None     # one read is not enough
    w.trader.old_next = 0
    run(w.trader.clock_tick())
    row = w.store.trades("real", date(2026, 12, 21))[0]
    assert fake.position == 0 and json.loads(row["snap"])["state"] == CLOSED and row["net"] is not None
    assert sum("📕 21 Dec" in t for t in w.texts()) == 1


def test_paper_wallet_is_never_paid_twice_after_a_crash_before_saving_the_sale(tmp_path):
    """Audit 4.6: the trader dies after the paper sale and before the trade is saved. After the
    restart the sale happens again, and the wallet counts it once."""
    class DiesOnSave(tr.Store):
        armed = True

        def save(self, mode, live):
            if self.armed and live.sold_qty > 0:
                self.armed = False
                raise Crash("died before saving the sale")
            return super().save(mode, live)

    w = World(tmp_path)
    w.store = DiesOnSave(tmp_path / "tt.db")
    w.trader = w.make()
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await w.tick(79.9, bid=79.5, ask=80)

    with pytest.raises(Crash):
        run(go())
    w.store = tr.Store(tmp_path / "tt.db")
    w.trader = w.make()                                          # restart
    run(w.clock(1))
    run(w.tick(79.9, bid=79.5, ask=80))
    live = w.live()
    net = _paper_net(97, "79.5").quantize(D("0.01"))
    assert live.trade.state == CLOSED and live.net == net
    assert w.trader.wallet() == D(15000) + net
    assert f"wallet {tr.money(D(15000) + net)}" in w.trader.report_text(T0.date())


def test_paper_wallet_moves_over_from_the_old_saved_value(tmp_path):
    """The wallet kept before (one saved number) becomes the start: nothing is lost or doubled."""
    store = tr.Store(tmp_path / "tt.db")
    store.put("paper_wallet", "14321.50")
    w = World(tmp_path)
    assert w.trader.wallet() == D("14321.50")
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    bv = D(97) * 65
    assert w.trader.wallet() == D("14321.50") - bv - tb.side_charges("NFO", "BUY", bv)


# ------------------------------------------------------------------ a crash at every point
class Die(BaseException):
    """The process dies here (not an Exception: nothing in the trader may catch it)."""


class Doomed:
    """Zerodha seen through a dying trader: the n-th call dies before (or just after) it acts."""
    CALLS = ("place", "cancel", "modify", "order_state", "orders", "positions", "margins", "trades")

    def __init__(self, fake, at, after):
        self.fake, self.at, self.after, self.count = fake, at, after, 0

    def __getattr__(self, name):
        real = getattr(self.fake, name)
        if name not in self.CALLS:
            return real

        async def call(*a, **k):
            self.count += 1
            if self.count == self.at and not self.after:
                raise Die(name)
            out = await real(*a, **k)
            if self.count == self.at:
                raise Die(name)
            return out
        return call


class DoomedStore(tr.Store):
    def __init__(self, path, at):
        super().__init__(path)
        self.at, self.count = at, 0

    def _tick(self):
        self.count += 1
        if self.count == self.at:
            raise Die("store")

    def save(self, mode, live):
        self._tick()
        return super().save(mode, live)

    def put(self, key, value):
        self._tick()
        return super().put(key, value)


class MarketKite(FakeKite):
    """Stop orders trigger when the price reaches them; sells fill in full (a short shows). A
    position per option (pos), with its lowest and highest (lows, highs)."""

    def __init__(self):
        self.pos, self.lows, self.highs = {SYM: 0}, {}, {}
        super().__init__()
        self.strict = True
        self.frozen, self.stale_reads = None, 0     # Zerodha's answers going back in time
        self.stale_list_only = False                # ... only the order list (the position is current)
        self.later = []                             # [reads to wait, action]: someone acts in the account
                                                    # just before Zerodha answers that read

    async def _between(self):
        for item in list(self.later):
            item[0] -= 1
            if item[0] <= 0:
                self.later.remove(item)
                await item[1]()

    async def order_state(self, oid):
        await self._between()
        return await super().order_state(oid)

    async def trades(self):
        await self._between()
        return await super().trades()

    async def margins(self):
        await self._between()
        return await super().margins()

    def _fill(self, o, qty, price, done=True):
        d = qty - o["filled_quantity"]
        sym = o["tradingsymbol"]
        self.pos[sym] = self.pos.get(sym, 0) + (d if o["transaction_type"] == "BUY" else -d)
        self.lows[sym] = min(self.lows.get(sym, 0), self.pos[sym])
        self.highs[sym] = max(self.highs.get(sym, 0), self.pos[sym])
        super()._fill(o, qty, price, done)

    def _check(self):
        """Per option: sell orders still working never exceed what is held of it."""
        for sym in {o["tradingsymbol"] for o in self.orders_.values()}:
            working = sum(o["quantity"] - o["filled_quantity"] for o in self.orders_.values()
                          if o["tradingsymbol"] == sym and o["transaction_type"] == "SELL"
                          and o["status"] not in tk.DONE_STATUSES)
            self.over = max(self.over, working - max(0, self.pos.get(sym, 0)))

    def _rows(self):
        return {"net": [{"tradingsymbol": s, "exchange": "NFO", "product": "MIS", "quantity": q,
                         "overnight_quantity": self.overnight if s == SYM else 0, "average_price": 96.0}
                        for s, q in self.pos.items()]}

    def freeze(self):
        """Remember Zerodha's order list and position of this moment (served back later)."""
        self.frozen = ([dict(o) for o in self.orders_.values() if o["order_id"] not in self.hide_ids],
                       self._rows())

    async def orders(self):
        await self._between()
        if self.stale_reads > 0 and self.frozen:
            self.stale_reads -= 1
            return [dict(o) for o in self.frozen[0]]
        return await super().orders()

    async def positions(self):
        await self._between()
        if self.stale_reads > 0 and self.frozen and not self.stale_list_only:
            return self.frozen[1]
        if self.empty_positions > 0:
            self.empty_positions -= 1
            return {"net": []}
        return self._rows()

    def market(self, ltp, sym=SYM):
        for o in list(self.orders_.values()):
            if o["order_type"] == "SL" and o["status"] == "TRIGGER PENDING" and o["tradingsymbol"] == sym \
                    and ltp <= float(o["trigger_price"]):
                self._fill(o, o["quantity"], ltp)


async def _day(w, fake, steps):
    for ltp, bid, ask in steps:
        if fake is not None:
            fake.market(ltp)
        await w.tick(ltp, bid=bid, ask=ask)


def _reset_timers(w):
    w.trader.last_stop_check = 0
    for lv in w.trader.live.values():
        lv.next_retry = lv.next_protect = lv.last_unfilled = lv.unclear_until = 0


async def _owner_answers(w, fake):
    """The owner answers the trader's "is this order at Zerodha?" questions truthfully."""
    for aid, tag in list(w.trader.unclear_asks.items()):
        there = fake is not None and any(o["tag"] == tag for o in fake.orders_.values())
        await w.trader.on_press(f"{'w' if there else 'u'}:{aid}", "Owner", OWNER_ID)


async def _finish(w, fake, px=98.9, px2=None):
    """Run on to the close: whatever was interrupted must settle (the owner answering questions).
    px2: the second option's price (when it is traded too)."""
    await w.poll()                                               # the runtime reads the ledger at once
    for at in (w.now, datetime(2026, 12, 21, 15, 15, tzinfo=IST),
               datetime(2026, 12, 21, 15, 17, tzinfo=IST)):      # (questions are asked after 90 s)
        w.now = max(w.now, at)
        for _ in range(8):
            _reset_timers(w)
            if fake is not None:
                fake.market(px)
            await w.tick(px, bid=px - 0.4, ask=px + 0.1)
            if px2 is not None:
                fake.market(px2, SYM2)
                await w.tick(px2, bid=px2 - 0.4, ask=px2 + 0.1, token=TOKEN2)
            await w.clock(1)
            await _owner_answers(w, fake)


# (steps through the day, the price from then to the close): Zerodha's stop order sells it, or
# the trader sells it at the square-off with its own limit orders
SCENARIOS = {"stop": ([(96.8, 96.5, 97), (101.5, 101, 101.5), (99.5, 99, 99.5), (98.9, 98.5, 99)], 98.9),
             "square_off": ([(96.8, 96.5, 97), (101.5, 101, 101.5), (103, 102.5, 103)], 103)}


def _real_run(tmp, kite=None, store=None, scenario="stop"):
    steps, px = SCENARIOS[scenario]
    tmp.mkdir()
    fake = MarketKite()
    w = World(tmp, mode="real", broker=_kb(fake))
    if store is not None:
        w.store = store(tmp / "tt.db")
    w.trader = w.make(_kb(kite(fake) if kite else fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await _day(w, fake, steps)
        await _finish(w, fake, px)
    try:
        run(go())
        died = False
    except Die:
        died = True
        w.store = tr.Store(tmp / "tt.db")
        w.trader = w.make(_kb(fake))                             # restart on the same files
        run(_finish(w, fake, px))
    return w, fake, died


def _real_invariants(w, fake, label):
    assert fake.low >= 0, f"{label}: went short ({fake.low})"
    if f"{CH}:1" not in w.trader.live:                           # died before the call was taken
        assert fake.placed == [], f"{label}: orders of a call the trader does not know"
        return
    live = w.live()
    assert fake.low >= 0, f"{label}: went short ({fake.low})"
    assert fake.high <= LOT, f"{label}: held more than one lot ({fake.high})"
    assert fake.position == 0, f"{label}: still holds {fake.position}"
    assert not [o for o in fake.orders_.values() if o["status"] not in tk.DONE_STATUSES], f"{label}: orders left"
    assert live.trade.state in (CLOSED, CANCELLED), f"{label}: {live.trade.state}"
    bought = sum(o["filled_quantity"] for o in fake.orders_.values() if o["transaction_type"] == "BUY")
    sold = sum(o["filled_quantity"] for o in fake.orders_.values() if o["transaction_type"] == "SELL")
    assert (live.bought_qty, live.sold_qty) == (bought, sold), f"{label}: books {live.bought_qty}/{live.sold_qty}"
    if live.trade.state == CLOSED:
        assert w.trader.book.day_net == live.net, f"{label}: day {w.trader.book.day_net} vs {live.net}"


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
def test_real_crash_at_every_zerodha_call_ends_flat_protected_and_booked_once(tmp_path, scenario):
    """Audit 4 (rules 1-3, 6, 7): the trader dies at each Zerodha call of a whole trade, before or
    just after Zerodha acts; restarted, it must never go short, never hold more than one lot,
    end flat with no order left, and book exactly what Zerodha filled."""
    counter = {}

    def counting(fake):
        d = Doomed(fake, 0, False)
        counter["d"] = d
        return d

    w, fake, _ = _real_run(tmp_path / "clean", kite=counting, scenario=scenario)
    _real_invariants(w, fake, "clean")
    assert w.live().trade.end_reason == ("profit_lock" if scenario == "stop" else "square_off")
    calls = counter["d"].count
    assert calls > 20
    for at in range(1, calls + 1):
        for after in (False, True):
            label = f"call {at} {'after' if after else 'before'}"
            w, fake, died = _real_run(tmp_path / f"k{at}{int(after)}", kite=lambda f: Doomed(f, at, after),
                                      scenario=scenario)
            assert died, label
            _real_invariants(w, fake, label)


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
def test_real_crash_at_every_save_ends_flat_and_booked_once(tmp_path, scenario):
    w, fake, _ = _real_run(tmp_path / "clean", store=lambda p: DoomedStore(p, 0), scenario=scenario)
    saves = w.store.count
    assert saves > 5
    for at in range(1, saves + 1):
        w, fake, died = _real_run(tmp_path / f"s{at}", store=lambda p: DoomedStore(p, at), scenario=scenario)
        assert died, f"save {at}"
        _real_invariants(w, fake, f"save {at}")


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
def test_paper_crash_at_every_save_pays_the_wallet_exactly_once(tmp_path, scenario):
    """Audit 4 (rule 5): the paper trader dies at each save of a whole trade; restarted, the
    wallet is the start plus the one booked result, never a fill twice."""
    steps, px = SCENARIOS[scenario]

    def go(tmp, at):
        tmp.mkdir()
        w = World(tmp)
        w.store = DoomedStore(tmp / "tt.db", at)
        w.trader = w.make()
        w.post(1, CALL)

        async def day():
            await w.poll()
            await _day(w, None, steps)
            await _finish(w, None, px)
        try:
            run(day())
            died = False
        except Die:
            died = True
            w.store = tr.Store(tmp / "tt.db")
            w.trader = w.make()
            run(_finish(w, None, px))
        return w, died

    w, _ = go(tmp_path / "clean", 0)
    saves = w.store.count
    for at in range(1, saves + 1):
        w, died = go(tmp_path / f"p{at}", at)
        assert died, f"save {at}"
        if f"{CH}:1" not in w.trader.live:
            assert w.trader.wallet() == D(15000), f"save {at}"
            continue
        live = w.live()
        assert live.trade.state in (CLOSED, CANCELLED), f"save {at}: {live.trade.state}"
        net = live.net if live.trade.state == CLOSED else D(0)
        assert w.trader.wallet() == D(15000) + net, f"save {at}: wallet {w.trader.wallet()} net {net}"
        assert w.trader.book.day_net == net, f"save {at}"


# =============================================================================== fifth audit
def test_real_stop_order_whose_reply_was_lost_is_never_doubled(tmp_path):
    """Audit 5.1: Zerodha took the stop order but its reply was lost (and the order list lags).
    The profit lock must not place a second stop order beside it: once it shows, it is adopted
    and moved to the trade's stop. Never more than 65 to sell."""
    class LosesStopReply(FakeKite):
        lose = True

        async def place(self, **kw):
            if kw["order_type"] == "SL" and self.lose:
                self.lose, self.ambiguous_next_place, self.hide_orders = False, True, 10 ** 6
            return await super().place(**kw)

    fake = LosesStopReply()
    fake.strict = True
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)                     # bought; the stop order's reply is lost
        assert w.live().trade.state == OPEN and w.live().stop_order is None
        await w.tick(101.5, bid=101, ask=101.5)                  # profit lock: stop 99
        w.trader.last_stop_check = 0
        await w.clock(1)                                         # the list still lags
        assert len([p for p in fake.placed if p["order_type"] == "SL"]) == 1
        fake.hide_orders = 0                                     # the list catches up
        w.trader.last_stop_check = 0
        await w.clock(1)

    run(go())
    live = w.live()
    stops = _working_stops(fake)
    assert len([p for p in fake.placed if p["order_type"] == "SL"]) == 1
    assert len(stops) == 1 and live.stop_order == stops[0]["order_id"] and stops[0]["trigger_price"] == D(99)
    fake.trigger_stop(98.5)
    assert fake.position == 0 and fake.low == 0


def test_real_empty_position_read_during_an_exit_never_books_a_false_close(tmp_path):
    """Audit 5.2: the position comes back empty while the trade sells. Nothing is touched (the
    stop order stays), the trade stays open and is sold once Zerodha's answers agree again."""
    fake = FakeKite()
    fake.strict = True
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        stop = w.live().stop_order
        fake.empty_positions = 10 ** 6
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)
        await w.tick(103, bid=102.5, ask=103, secs=0)           # square-off
        live = w.live()
        assert live.trade.state == OPEN and live.sold_qty == 0 and fake.position == 65
        assert fake.orders_[stop]["status"] == "TRIGGER PENDING"
        fake.empty_positions = 0
        live.next_retry = 0
        await w.tick(103, bid=102.5, ask=103)
        await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.end_reason == "square_off" and fake.position == 0
    assert live.trade.exit == D("100.95") and _working_stops(fake) == [] and fake.low == 0


def test_real_unclear_buy_reserves_the_option_against_a_new_call(tmp_path):
    """Audit 5.3: the first call's buy order stays unseen and the call ends; a new teacher call on
    the same option must not buy while that order may still fill."""
    fake = FakeKite()
    fake.buy_fill = "none"
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        fake.ambiguous_next_place, fake.hide_orders = True, 10 ** 6
        await w.tick(96.8, bid=96.5, ask=97)
        w.live().unclear_until, w.live().next_retry = 0, 0
        await w.clock(1)
        assert w.live().trade.end_reason == "buy_order_unclear"
        w.post(2, CALL)                                          # the teacher calls it again
        await w.poll()
        fake.buy_fill = "complete"
        await w.tick(96.8, bid=96.5, ask=97)
        second = w.trader.live[f"{CH}:2"]
        assert second.bought_qty == 0 and second.trade.end_reason == "an_earlier_order_of_this_option_is_unclear"
        fake._fill(fake.orders_["O1"], 65, 98.0)                 # the first order fills late
        fake.hide_orders = 0
        w.trader.last_stop_check = 0
        await w.clock(1)

    run(go())
    assert len([p for p in fake.placed if p["side"] == "BUY"]) == 1 and fake.high == 65
    assert w.live().held == 65 and len(_working_stops(fake)) == 1


def test_real_unclear_buy_that_shows_finished_frees_the_option(tmp_path):
    """The reservation ends once the unclear order shows in Zerodha's list as finished unfilled."""
    fake = FakeKite()
    fake.buy_fill = "none"
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        fake.ambiguous_next_place, fake.hide_orders = True, 10 ** 6
        await w.tick(96.8, bid=96.5, ask=97)
        w.live().unclear_until, w.live().next_retry = 0, 0
        await w.clock(1)
        fake.hide_orders = 0                                     # it shows, still working: cancelled
        w.trader.last_stop_check = 0
        await w.clock(1)
        assert fake.orders_["O1"]["status"] == "CANCELLED"
        w.trader.last_stop_check = 0
        await w.clock(1)
        assert w.trader.broker.unclear(SYM) == []
        w.post(2, CALL)
        await w.poll()
        fake.buy_fill = "complete"
        await w.tick(96.8, bid=96.5, ask=97)

    run(go())
    assert w.trader.live[f"{CH}:2"].held == 65 and fake.high == 65


def test_paper_crash_during_the_close_still_settles_and_reports_that_day(tmp_path):
    """Audit 5.5: the trader dies at the report time before the open paper trade is settled; the
    restart that afternoon settles it and sends the day's report."""
    class DiesAtClose(tr.Store):
        armed = False

        def save(self, mode, live):
            if self.armed and live.sold_qty:                     # the save that settles the trade
                self.armed = False
                raise Crash("died while settling")
            return super().save(mode, live)

    w = World(tmp_path)
    w.store = DiesAtClose(tmp_path / "tt.db")
    w.trader = w.make()
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    run(w.tick(99, bid=98.5, ask=99))
    w.now = datetime(2026, 12, 21, 15, 35, tzinfo=IST)
    w.store.armed = True
    with pytest.raises(Crash):
        run(w.trader.clock_tick())
    w.store = tr.Store(tmp_path / "tt.db")
    w.trader = w.make()                                          # restart at 15:36
    w.now = datetime(2026, 12, 21, 15, 36, tzinfo=IST)
    run(w.trader.clock_tick())
    live = w.live()
    net = _paper_net(97, "98.5").quantize(D("0.01"))
    assert live.trade.state == CLOSED and live.net == net and w.trader.wallet() == D(15000) + net
    assert any("📊 21 Dec: 1 trade," in t for t in w.texts())
    assert w.store.get("report_paper") == "2026-12-21"


# ------------------------------------------------------------------ failures in combination
def _chaos(tmp, seed, steps=70, aggressive=False):
    """A random day for one option: price moves, teacher calls and exits, restarts (also the
    trader dying in the middle of an order), and Zerodha misbehaving at the same time (lost
    replies, a lagging or partial order list, empty position reads, unfilled or partial buys,
    refused stop moves). The owner answers the trader's questions truthfully.
    Then the faults stop and the day runs to the close.
    aggressive: what others do in the account lands between two of the trader's own reads of
    Zerodha (inside a later read, 1 to 10 reads on), with no clean read after it, and sells by
    hand fill in parts at different prices (someone may buy between the parts). Zerodha's
    answers never go back in time here, and an order is left out of the list only once the
    trader has seen it (an order never seen, or an old answer agreeing with everything seen,
    cannot be told from the truth: the known limit). A second option is traded too (two trades
    at once), and the day's loss limit is 300 there, so it is reached often: no buy on either
    option may follow a loss past it (one option's stop order selling just before the other's
    buy)."""
    import random
    rng = random.Random(seed)
    fake = MarketKite()
    w = World(tmp, mode="real", broker=_kb(fake), rules=TradeRules(max_day_loss=D(300)) if aggressive else None)
    w.post(1, CALL)
    calls, px, px2, log = [1], 96.8, 96.8, []

    async def day():
        nonlocal px
        await w.poll()
        mid = 1
        for _ in range(steps):
            try:
                mid = await one(mid)
            except Die:
                log.append("died")
                w.trader = w.make(_kb(fake))                     # restart on the same files
                await w.clock(1)
                await w.poll()
        fake.hide_orders = fake.empty_positions = 0
        fake.hide_ids, fake.ambiguous_next_place, fake.buy_fill = set(), False, "complete"
        fake.reject_modify, fake.stale_reads, fake.during_funds = False, 0, None
        for _, act in list(fake.later):                          # what others were doing lands now
            fake.later = []
            await act()
        for o in list(fake.orders_.values()):                    # the owner's sell by hand executes
            if o["tag"] is None and o["transaction_type"] == "SELL" and o["status"] not in tk.DONE_STATUSES:
                log.append(f"the sell by hand {o['order_id']} executes")
                fake.fill_more(o, o["quantity"] - o["filled_quantity"], px)
        w.trader.broker = _kb(fake)
        await _finish(w, fake, px, px2 if aggressive else None)

    async def seen_once():
        """The trader reads Zerodha once with no fault (what it then knows, it must keep). After
        each outside action: an old answer that agrees with everything the trader ever saw cannot
        be told from the truth (the known limit), so the days do not test that."""
        saved = fake.hide_orders, fake.hide_ids, fake.stale_reads, fake.empty_positions
        fake.hide_orders, fake.hide_ids, fake.stale_reads, fake.empty_positions = 0, set(), 0, 0
        kb = _kb(fake)
        kb.pending = w.trader.broker.pending
        try:
            await kb.snapshot()
        finally:
            fake.hide_orders, fake.hide_ids, fake.stale_reads, fake.empty_positions = saved

    async def hand_in_parts():
        await _cancel_sells_by_hand(fake)
        q = fake.pos.get(SYM, 0)
        if q <= 0:
            log.append("  (lands) the owner cancels the sell orders by hand")
            return
        oid = await _outside_sell(fake, qty=q, price=px, fill=False)
        o, how = fake.orders_[oid], rng.choice(["now", "parts", "parts_buy", "working"])
        log.append(f"  (lands) the owner cancels the sell orders and sells {q} by hand: {how}")
        if how == "now":
            fake.fill_more(o, q, px)
        elif how.startswith("parts"):
            part = rng.randint(1, q - 1) if q > 1 else q
            fake.fill_more(o, part, px)
            if how == "parts_buy":
                await _outside_buy(fake, price=px + 0.1)
            if q - part:
                fake.fill_more(o, q - part, round(max(1.0, px + rng.choice([-6, -3, 3, 6])), 2))

    async def outside(kind):
        """Someone else acts in the same account."""
        if aggressive and kind != "funds":
            async def lands():
                if kind == "buy":
                    log.append("  (lands) someone else buys 65 of the option")
                    await _outside_buy(fake, price=px + 0.1)
                elif kind == "hand":
                    await hand_in_parts()
                else:
                    fake.n += 1
                    other = f"O{fake.n}"
                    fake.orders_[other] = {"order_id": other, "tag": None, "transaction_type": "BUY",
                                           "order_type": "LIMIT", "tradingsymbol": "SENSEX26D2485000CE",
                                           "exchange": "BFO", "product": "MIS", "quantity": 20, "price": 50.0,
                                           "trigger_price": None, "status": "COMPLETE", "filled_quantity": 20,
                                           "average_price": 50.0, "pending_quantity": 0, "order_timestamp": fake.ts()}
                    log.append(f"  (lands) another option's order {other}")
            at = rng.randint(1, 10)
            log.append(f"someone acts in the account ({kind}) {at} reads on")
            fake.later.append([at, lands])
            return
        if kind == "buy":
            log.append("someone else buys 65 of the option")
            await _outside_buy(fake, price=px + 0.1)
            await seen_once()
        elif kind == "funds":
            log.append("someone else buys 65 during the trader's next funds check")
            fake.during_funds = lambda f: _outside_buy(f, price=px + 0.1)
        elif kind == "hand":
            await _cancel_sells_by_hand(fake)
            if fake.pos.get(SYM, 0) <= 0:
                log.append("the owner cancels the sell orders by hand")
                return
            now = rng.random() < 0.5
            log.append(f"the owner cancels the sell orders and sells {fake.pos.get(SYM, 0)} by hand"
                       f"{'' if now else ' (working)'}")
            await _outside_sell(fake, qty=fake.pos.get(SYM, 0), price=px, fill=now)
            await seen_once()
        else:
            fake.n += 1
            other = f"O{fake.n}"
            fake.orders_[other] = {"order_id": other, "tag": None, "transaction_type": "BUY", "order_type": "LIMIT",
                                   "tradingsymbol": "SENSEX26D2485000CE", "exchange": "BFO", "product": "MIS",
                                   "quantity": 20, "price": 50.0, "trigger_price": None, "status": "COMPLETE",
                                   "filled_quantity": 20, "average_price": 50.0, "pending_quantity": 0,
                                   "order_timestamp": fake.ts()}
            await seen_once()
            fake.hide_ids = fake.hide_ids | {other}
            log.append(f"another option's order {other}, then left out of the list")

    async def one(mid):
        nonlocal px, px2
        r = rng.random()
        if r < 0.38:
            if aggressive and rng.random() < 0.5:            # the second option's price moves
                px2 = min(125.0, max(70.0, round(px2 + rng.choice([-4, -2, -1, 0, 1, 2, 4]) * 0.75, 2)))
                log.append(f"px2 {px2}")
                fake.market(px2, SYM2)
                await w.tick(px2, bid=round(px2 - 0.4, 2), ask=round(px2 + 0.1, 2), token=TOKEN2)
                return mid
            px = min(125.0, max(70.0, round(px + rng.choice([-4, -2, -1, 0, 1, 2, 4]) * 0.75, 2)))
            log.append(f"px {px}")
            fake.market(px)
            await w.tick(px, bid=round(px - 0.4, 2), ask=round(px + 0.1, 2))
        elif r < 0.60:
            if rng.random() < 0.7:
                _reset_timers(w)
            elif rng.random() < 0.5:
                w.trader.last_stop_check = 0
            if rng.random() < 0.4:
                fake.hide_ids = set()
            log.append("clock")
            await w.clock(1)
        elif r < 0.66:
            log.append("lose next reply")
            fake.ambiguous_next_place = True
        elif r < 0.71:
            fake.hide_orders = rng.randint(1, 12)
            log.append(f"list lags {fake.hide_orders}")
        elif r < 0.725:
            fake.hide_ids = {o["order_id"] for o in fake.orders_.values() if o["status"] not in tk.DONE_STATUSES}
            if aggressive:                                       # (only orders the trader has seen)
                seen = set(getattr(w.trader.broker, "pending", tb.MemoryPending()).workings())
                fake.hide_ids &= seen
            log.append(f"list leaves out {sorted(fake.hide_ids)}")
        elif r < 0.74 and aggressive:
            log.append("clock")
            await w.clock(1)
        elif r < 0.74:
            if fake.frozen is None or rng.random() < 0.5:
                fake.freeze()
                log.append("(Zerodha's answers of now are kept)")
            else:
                fake.stale_reads = rng.randint(1, 8)
                log.append(f"Zerodha answers from the past {fake.stale_reads}")
        elif r < 0.79:
            fake.empty_positions = rng.randint(1, 4)
            log.append(f"empty positions {fake.empty_positions}")
        elif r < 0.83:
            fake.buy_fill = rng.choice(["complete", "none", "partial"])
            log.append(f"buys {fake.buy_fill}")
        elif r < 0.85:
            log.append("restart")
            w.trader = w.make(_kb(fake))
            await w.clock(1)
            await w.poll()
        elif r < 0.87:
            at, after = rng.randint(1, 15), rng.random() < 0.5
            log.append(f"dies at Zerodha call {at} {'after' if after else 'before'}")
            w.trader.broker = _kb(Doomed(fake, at, after))
        elif r < 0.91:
            mid += 1
            calls.append(mid)
            second = aggressive and rng.random() < 0.5
            log.append(f"new call {mid}{' (second option)' if second else ''}")
            w.post(mid, CALL2 if second else CALL)
            await w.poll()
        elif r < 0.95:
            mid += 1
            log.append(f"teacher exit on {calls[-1]}")
            w.post(mid, "Exit", reply_to=calls[-1])
            await w.poll()
        elif r < 0.97:
            fake.reject_modify = not fake.reject_modify
            log.append(f"modifications {'refused' if fake.reject_modify else 'allowed'}")
        elif r < (0.955 if aggressive else 0.975) or sum(o["tag"] is None for o in fake.orders_.values()) >= 3:
            for o in fake.orders_.values():                      # the owner's sell by hand may execute
                if o["tag"] is None and o["transaction_type"] == "SELL" and o["status"] not in tk.DONE_STATUSES \
                        and rng.random() < 0.5:
                    log.append(f"the sell by hand {o['order_id']} executes")
                    fake.fill_more(o, o["quantity"] - o["filled_quantity"], px)
            log.append("31 s pass")
            await w.clock(31)
        else:                                                    # (a few times a day at most)
            await outside(rng.choice(["buy", "funds", "hand", "other"]))
        return mid

    run(day())
    return w, fake, log


def _model_books(fake):
    """An accounting of the fake Zerodha's own execution history, written apart from the
    trader's code (it uses nothing of teacher_broker but the charges table). Executions in
    the order they happened, every option; the trader's by their tag; on each option an
    outside sell first takes what outside buys hold, then the most recent call's holding.
    Per call: its option, quantities and values bought and sold, the Zerodha orders that
    executed (brokerage is per order, not per execution), what it still holds and, once flat,
    its net. Per option, what others hold. The day's realized net after every execution:
    [(time, net)]."""
    side = {oid: (o["tag"], o["transaction_type"], o["tradingsymbol"]) for oid, o in fake.orders_.items()}
    rows = sorted(fake.trades_, key=lambda t: (t["fill_timestamp"], int(t["trade_id"][1:])))
    calls, others, timeline = {}, {}, []

    def book(c):
        if c["held"] or not c["bq"]:
            return None
        return (c["sv"] - c["bv"] - tb.side_charges("NFO", "BUY", c["bv"], len(c["bo"]))
                - tb.side_charges("NFO", "SELL", c["sv"], len(c["so"])))

    for t in rows:
        tag, how, sym = side[t["order_id"]]
        q, px, oid = t["quantity"], D(str(t["average_price"])), t["order_id"]
        if tag and str(tag).startswith("TE"):
            c = calls.setdefault(str(tag)[:12], {"sym": sym, "held": 0, "bq": 0, "bv": D(0), "bo": set(),
                                                 "sq": 0, "sv": D(0), "so": set()})
            if how == "BUY":
                c["held"] += q
                c["bq"] += q
                c["bv"] += px * q
                c["bo"].add(oid)
            else:
                c["held"] -= q
                c["sq"] += q
                c["sv"] += px * q
                c["so"].add(oid)
        elif how == "BUY":
            others[sym] = others.get(sym, 0) + q
        else:
            take = min(max(others.get(sym, 0), 0), q)
            others[sym], rest = others.get(sym, 0) - take, q - take
            for c in reversed(list(calls.values())):
                if rest <= 0 or c["held"] <= 0 or c["sym"] != sym:
                    continue
                cut = min(rest, c["held"])
                c["held"] -= cut
                c["sq"] += cut
                c["sv"] += px * cut
                c["so"].add(oid)
                rest -= cut
            others[sym] -= rest
        timeline.append((t["fill_timestamp"], sum((n for n in map(book, calls.values()) if n is not None), D(0))))
    for c in calls.values():
        c["net"] = book(c)
    return calls, others, timeline


def _chaos_invariants(w, fake, label, timing=False):
    """Never short; never more than one lot of its own; flat on its own orders at the end (what is
    left is what others hold: neither sold nor booked by the trader); every trade booked exactly
    as an independent accounting of Zerodha's executions says (_model_books: quantities, values,
    brokerage per order, net); no result left unknown. Per option. timing: also, no buy was
    placed once the day's realized loss (every option, by the executions before that buy) had
    reached the limit."""
    lives = [lv for lv in w.trader.live.values() if lv.day == T0.date()]
    calls, others, timeline = _model_books(fake)
    for sym in {o["tradingsymbol"] for o in fake.orders_.values()} | {SYM}:
        mine = [o for o in fake.orders_.values() if o["tradingsymbol"] == sym]
        out_bought = sum(o["filled_quantity"] for o in mine if o["tag"] is None and o["transaction_type"] == "BUY")
        assert fake.lows.get(sym, 0) >= 0, f"{label}: went short in {sym} ({fake.lows.get(sym)})"
        assert fake.highs.get(sym, 0) <= LOT + out_bought, f"{label}: held more than one lot of its own in {sym}"
        assert fake.pos.get(sym, 0) == others.get(sym, 0), \
            f"{label}: holds {fake.pos.get(sym, 0)} of {sym}, others hold {others.get(sym, 0)}"
    left = [o for o in fake.orders_.values() if o["status"] not in tk.DONE_STATUSES]
    assert not left, f"{label}: orders left {left}"
    assert all(lv.trade.state in (CLOSED, CANCELLED) for lv in lives), f"{label}: still active"
    for lv in lives:
        c = calls.get(tb.tag_prefix(lv.call_id))
        if c is None:
            assert lv.bought_qty == 0 and lv.sold_qty == 0, f"{label}: {lv.call_id} booked with no execution"
            continue
        assert c["held"] == 0, f"{label}: {lv.call_id} still holds {c['held']} by its orders"
        got = (lv.bought_qty, lv.buy_value, lv.buy_orders, lv.sold_qty, lv.sell_value, lv.sell_orders)
        want = (c["bq"], c["bv"], len(c["bo"]), c["sq"], c["sv"], len(c["so"]))
        assert got == want, f"{label}: {lv.call_id} booked {got}, executions say {want}"
        assert lv.net == c["net"].quantize(D("0.01")), f"{label}: net {lv.net} vs {c['net']}"
    nets = sum((lv.net for lv in lives if lv.trade.state == CLOSED), D(0))
    assert w.trader.book.day_net == nets, f"{label}: day {w.trader.book.day_net} vs {nets}"
    assert not w.trader.entries_halted(), f"{label}: a result was left unknown"
    if timing:
        limit = -w.trader.rules.max_day_loss
        for o in fake.orders_.values():
            if str(o["tag"] or "").startswith("TE") and o["transaction_type"] == "BUY":
                before = [n for at, n in timeline if at < o["order_timestamp"]]
                assert not before or before[-1] > limit, \
                    f"{label}: buy {o['order_id']} placed after the day lost {before[-1]} (limit {limit})"


@pytest.mark.parametrize("block", range(4))
def test_real_failures_in_combination_never_short_never_over_one_lot_and_always_booked(tmp_path, block):
    """Audit 5 (recommendation): 4 x 50 random days of combined faults. Each must never go short,
    never hold more than one lot, end flat with no order left, and book exactly what filled."""
    for seed in range(block * 50, block * 50 + 50):
        tmp = tmp_path / f"s{seed}"
        tmp.mkdir()
        w, fake, log = _chaos(tmp, seed)
        _chaos_invariants(w, fake, f"seed {seed}: " + " | ".join(log))


@pytest.mark.parametrize("block", range(2))
def test_real_others_acting_between_the_traders_reads_never_short_never_theirs_and_always_booked(tmp_path, block):
    """Audit 11 (recommendation): 2 x 50 random days where what others do in the account (buys,
    sells by hand filled in parts at different prices, another option's orders) lands between
    two of the trader's own reads of Zerodha, with no clean read after it. Each day must never
    go short, never sell or protect what others hold, end flat on its own orders and book every
    trade exactly (each execution at its own price)."""
    for seed in range(block * 50, block * 50 + 50):
        tmp = tmp_path / f"a{seed}"
        tmp.mkdir()
        w, fake, log = _chaos(tmp, 7000 + seed, aggressive=True)
        _chaos_invariants(w, fake, f"aggressive seed {7000 + seed}: " + " | ".join(log), timing=True)


# =============================================================================== sixth audit
class LosesReply(FakeKite):
    """Zerodha takes the next sell order of this kind ("SL" or "LIMIT") but its reply is lost and
    the order list leaves out that one order until `catch_up()` (the rest of the list is whole)."""

    def __init__(self, kind):
        super().__init__()
        self.kind, self.strict = kind, True

    async def place(self, **kw):
        if self.kind and kw["order_type"] == self.kind and kw["side"] == "SELL":
            self.kind, self.ambiguous_next_place = None, True
            self.hide_ids = self.hide_ids | {f"O{self.n + 1}"}
        return await super().place(**kw)

    def catch_up(self):
        self.hide_ids = set()


def _sl_placed(fake):
    return len([p for p in fake.placed if p["order_type"] == "SL"])


def test_real_exit_with_a_stop_order_of_unknown_outcome_waits_and_never_goes_short(tmp_path):
    """Audit 6.1: the stop order's reply was lost; the trade exits. Nothing is sold while that
    stop may be working unseen (selling first would leave it to sell again: a short)."""
    fake = LosesReply("SL")
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)
        await w.tick(103, bid=102.5, ask=103, secs=0)           # square-off
        assert w.live().trade.state == OPEN and fake.position == 65 and len(fake.placed) == 2
        fake.catch_up()
        w.live().next_retry = 0
        await w.tick(103, bid=102.5, ask=103)
        await w.clock(1)

    run(go())
    assert w.live().trade.state == CLOSED and fake.position == 0 and _working_stops(fake) == []
    fake.trigger_stop(80)
    assert fake.low == 0 and _sl_placed(fake) == 1


def test_real_unclear_stop_order_survives_a_restart_and_never_times_out(tmp_path):
    """Audit 6.2: after a lost stop reply the trader restarts, and minutes pass: no second stop
    order is ever placed until the first shows (then it is adopted and moved)."""
    fake = LosesReply("SL")
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    w.trader = w.make(_kb(fake))                                 # restart: a new broker, same database

    async def go():
        await w.clock(1)
        for _ in range(4):
            w.now += timedelta(seconds=61)
            _reset_timers(w)
            await w.tick(101.5, bid=101, ask=101.5)              # the profit lock wants stop 99
            await w.clock(1)
        assert _sl_placed(fake) == 1 and len(w.trader.broker.unclear(SYM)) == 1
        assert any("Not at Zerodha" in str(b) for _, b in w.bot.sent)        # the owner was asked
        fake.catch_up()
        w.trader.last_stop_check = 0
        await w.clock(1)

    run(go())
    stops = _working_stops(fake)
    assert _sl_placed(fake) == 1 and len(stops) == 1 and stops[0]["trigger_price"] == D(99)
    assert w.live().stop_order == stops[0]["order_id"] and w.trader.broker.unclear(SYM) == []
    fake.trigger_stop(98)
    assert fake.low == 0


def test_real_unseen_stop_that_sells_before_the_profit_lock_gets_no_second_stop(tmp_path):
    """Audit 6.3: the unseen stop order sells everything; after a restart (or any time later) the
    profit lock must not place another stop order on nothing. The sale is booked once the order
    list shows it."""
    fake = LosesReply("SL")
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    fake.trigger_stop(85.0)                                      # the unseen stop sells at Zerodha
    w.trader = w.make(_kb(fake))                                 # restart

    async def go():
        await w.clock(1)
        w.now += timedelta(seconds=61)
        _reset_timers(w)
        await w.tick(101.5, bid=101, ask=101.5)                  # (a stale quote) profit lock
        w.trader.last_stop_check = 0
        await w.clock(1)
        assert _sl_placed(fake) == 1
        fake.catch_up()
        w.trader.last_stop_check = 0
        await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.sold_qty == 65 and live.trade.exit == D(85)
    assert fake.position == 0 and fake.low == 0 and _sl_placed(fake) == 1


def test_real_sell_whose_reply_is_lost_gets_no_replacement_stop(tmp_path):
    """Audit 6.4: the sell order fills but its reply is lost and the list lags: no stop order is
    placed again (it would sell short); the sale is booked once the list shows it."""
    fake = LosesReply("LIMIT")
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)
        await w.tick(103, bid=102.5, ask=103, secs=0)           # square-off: sold, reply lost
        assert fake.position == 0 and _working_stops(fake) == [] and _sl_placed(fake) == 1
        for _ in range(3):
            _reset_timers(w)
            await w.tick(103, bid=102.5, ask=103)
            await w.clock(1)
        assert _sl_placed(fake) == 1 and len([p for p in fake.placed if p["order_type"] == "LIMIT"
                                              and p["side"] == "SELL"]) == 1
        fake.catch_up()
        w.trader.last_stop_check = 0
        await w.clock(1)

    run(go())
    assert w.live().trade.state == CLOSED and w.live().sold_qty == 65 and fake.low == 0


def test_real_refused_stop_move_is_replaced_and_never_announced_wrongly(tmp_path):
    """Audit 6.5: Zerodha refuses to modify the stop order (e.g. its limit on modifications). The
    stop order is cancelled and placed again at the new level; and the 5 s check moves a stop
    order whose trigger is not the trade's stop."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        fake.reject_modify = True
        await w.tick(101.5, bid=101, ask=101.5)                  # profit lock: stop 99
        stops = _working_stops(fake)
        assert len(stops) == 1 and stops[0]["trigger_price"] == D(99) and w.live().stop_order == stops[0]["order_id"]
        fake.reject_modify = False
        stops[0]["trigger_price"] = 80.0                         # moved back behind the trader's back
        w.trader.last_stop_check = 0
        await w.clock(1)

    run(go())
    stops = _working_stops(fake)
    assert len(stops) == 1 and stops[0]["trigger_price"] == D(99)
    assert not any("still at" in t for t in w.texts())


def test_real_stop_move_that_cannot_happen_is_said_so(tmp_path):
    """Audit 6.5: the move is refused and the order cannot be replaced either: the group is told
    Zerodha's stop order is still at the old level (never "stop 99" alone)."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        fake.reject_modify = True
        real_cancel = fake.cancel

        async def no_cancel(oid):
            raise tk.KiteError("Order cannot be cancelled", certainty="REJECTED")
        fake.cancel = no_cancel
        await w.tick(101.5, bid=101, ask=101.5)
        fake.cancel = real_cancel

    run(go())
    assert any("profit lock: stop 99" in t and "still at 80" in t for t in w.texts())


def test_report_is_marked_sent_only_after_telegram_delivers_it(tmp_path):
    """Audit 6.6: Telegram is down at the report time: the report is tried again until delivered."""
    class DownBot(FakeBot):
        down = True

        async def send(self, text, buttons=None):
            if self.down and "📊" in text:
                return None
            return await super().send(text, buttons)

    w = World(tmp_path)
    w.bot = DownBot()
    w.trader = w.make()
    w.now = datetime(2026, 12, 21, 15, 35, tzinfo=IST)
    run(w.trader.clock_tick())
    assert w.store.get("report_paper") is None and not any("📊" in t for t in w.texts())
    w.bot.down = False
    run(w.trader.clock_tick())                                   # within the minute: not yet
    assert not any("📊" in t for t in w.texts())
    w.trader.report_next = 0
    run(w.trader.clock_tick())
    assert w.store.get("report_paper") == "2026-12-21" and sum("📊" in t for t in w.texts()) == 1


def test_owner_answer_clears_an_order_that_never_reached_zerodha(tmp_path):
    """An order recorded before sending that never reached Zerodha (the trader died in between)
    blocks the option until the owner, asked after 90 s, says it is not at Zerodha."""
    class DiesBeforeStop(FakeKite):
        async def place(self, **kw):
            if kw["order_type"] == "SL":
                raise Die("died sending the stop order")
            return await super().place(**kw)

    fake = DiesBeforeStop()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)
    run(w.poll())
    with pytest.raises(Die):
        run(w.tick(96.8, bid=96.5, ask=97))
    fake.__class__ = FakeKite                                    # Zerodha is fine again
    w.trader = w.make(_kb(fake))                                 # restart
    run(w.clock(1))
    assert w.trader.broker.unclear(SYM) and _working_stops(fake) == []
    w.now += timedelta(seconds=91)
    run(w.clock(1))
    asks = list(w.trader.unclear_asks)
    assert len(asks) == 1
    assert run(w.trader.on_press(f"u:{asks[0]}", "Owner", OWNER_ID)) == "Noted: not at Zerodha."
    _reset_timers(w)
    run(w.clock(1))
    stops = _working_stops(fake)
    assert w.trader.broker.unclear(SYM) == [] and len(stops) == 1 and stops[0]["quantity"] == 65


# =============================================================================== seventh audit
def _cover_excess(fake):
    """How far the sell orders still working exceed what is held (> 0: they would sell short)."""
    working = sum(o["quantity"] - o["filled_quantity"] for o in fake.orders_.values()
                  if o["transaction_type"] == "SELL" and o["status"] not in tk.DONE_STATUSES)
    return working - fake.position


def test_real_funds_check_that_sees_the_unseen_stop_does_not_lead_to_a_second_one(tmp_path):
    """Audit 7.1: a stop order's reply is lost; a routine funds check then reads an order list
    that shows it. The profit lock comes before the 5 s check: it must move that stop order,
    never place a second one next to it."""
    fake = LosesReply("SL")
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        assert _sl_placed(fake) == 1 and w.live().stop_order is None
        fake.catch_up()
        await w.trader.broker.funds()                            # e.g. another call's buy check
        await w.tick(101.5, bid=101, ask=101.5)                  # profit lock: stop 99
        await w.clock(1)

    run(go())
    stops = _working_stops(fake)
    assert fake.over <= 0, f"at some point sell orders exceeded the holding by {fake.over}"
    assert len(stops) == 1 and stops[0]["trigger_price"] == D(99) and w.live().stop_order == stops[0]["order_id"]
    fake.trigger_stop(98)
    assert fake.low == 0


def test_real_crash_right_after_a_stop_order_is_confirmed_never_doubles_it(tmp_path):
    """Audit 7.2: Zerodha confirms the stop order, the trader dies before saving its id, and after
    the restart the order list leaves that order out for a while: no second stop order."""
    class DiesAfterStop(tb.KiteBroker):
        async def protect(self, *a, **k):
            await super().protect(*a, **k)
            raise Die("died right after Zerodha confirmed the stop order")

    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.trader = w.make(DiesAfterStop(fake, tb.RealSettings(), sleep=_nosleep, log=lambda m: None))
    w.post(1, CALL)
    run(w.poll())
    with pytest.raises(Die):
        run(w.tick(96.8, bid=96.5, ask=97))
    first = _working_stops(fake)[0]["order_id"]
    fake.hide_ids = {first}                                      # the list lags after the restart
    w.trader = w.make(_kb(fake))

    async def go():
        for _ in range(4):
            _reset_timers(w)
            await w.tick(96.9, bid=96.6, ask=97)
            await w.clock(6)
            assert _cover_excess(fake) <= 0
        fake.hide_ids = set()
        _reset_timers(w)
        await w.clock(6)

    run(go())
    assert [o["order_id"] for o in _working_stops(fake)] == [first] and w.live().stop_order == first
    assert _cover_excess(fake) <= 0
    fake.trigger_stop(80)
    assert fake.low == 0


def test_old_recovery_question_cannot_override_a_newer_answer_and_only_the_owner_may_answer(tmp_path):
    """Audit 7.3: two questions about one unclear stop order. The newer one is answered "It is
    there"; an older "Not at Zerodha" must not clear it. And only the owner's Telegram account may
    give the "Not at Zerodha" answer."""
    fake = LosesReply("SL")
    w = World(tmp_path, mode="real", broker=_kb(fake), owner_ids=frozenset({111}))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        w.now += timedelta(seconds=91)
        await w.clock(1)
        old = w.button("Not at Zerodha")
        w.trader.asked_at = {t: -1e9 for t in w.trader.asked_at}  # ten minutes on: asked again
        w.now += timedelta(seconds=600)
        await w.clock(1)
        new_there = w.button("It is there")
        assert new_there.split(":")[1] != old.split(":")[1]
        assert "Not allowed" in await w.trader.on_press(new_there, "Partner", 222)
        await w.trader.on_press(new_there, "Owner", 111)
        toast = await w.trader.on_press(old, "Owner", 111)
        assert "Not at Zerodha" not in toast or "closed" in toast.lower() or "replaced" in toast.lower()
        assert w.trader.broker.unclear(SYM)                      # still blocked
        _reset_timers(w)
        await w.tick(101.5, bid=101, ask=101.5)                  # profit lock
        await w.clock(1)

    run(go())
    assert _sl_placed(fake) == 1 and _cover_excess(fake) <= 0
    fake.trigger_stop(98)
    assert fake.low == 0


def test_replacement_stop_refused_is_never_announced_as_the_profit_lock(tmp_path):
    """Audit 7.4: the move is refused, the old stop is cancelled and the replacement is rejected
    too: the group is told Zerodha has NO stop order (not "profit lock: stop 99" alone), and the
    5 s check keeps trying."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        fake.reject_modify, fake.reject_stops = True, True
        await w.tick(101.5, bid=101, ask=101.5)                  # profit lock: stop 99
        fake.reject_modify, fake.reject_stops = False, False
        w.now += timedelta(seconds=31)
        _reset_timers(w)
        await w.clock(1)

    run(go())
    lock = [t for t in w.texts() if "profit lock" in t]
    assert lock and all("NO stop order at Zerodha" in t for t in lock), lock
    stops = _working_stops(fake)
    assert len(stops) == 1 and stops[0]["trigger_price"] == D(99) and w.live().stop_order == stops[0]["order_id"]


def test_recovery_question_not_delivered_is_asked_again_within_a_minute(tmp_path):
    """Audit 7.5: Telegram is down when the 90 s question is due; it is sent again as soon as
    Telegram is back (within a minute), not ten minutes later."""
    class DownBot(FakeBot):
        down = True

        async def send(self, text, buttons=None):
            if self.down and buttons and "Not at Zerodha" in str(buttons):
                return None
            return await super().send(text, buttons)

    fake = LosesReply("SL")
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.bot = DownBot()
    w.trader = w.make(_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        w.now += timedelta(seconds=91)
        await w.clock(1)
        assert not any("Not at Zerodha" in str(b) for _, b in w.bot.sent)
        w.bot.down = False
        for _ in range(6):
            w.now += timedelta(seconds=10)
            w.trader.asked_at = {t: v - 10 for t, v in w.trader.asked_at.items()}   # (monotonic time)
            await w.clock(0)

    run(go())
    assert any("Not at Zerodha" in str(b) for _, b in w.bot.sent)


# =============================================================================== eighth audit
class StaleKite(LosesReply):
    """LosesReply whose order list and position can be served from an earlier moment (Zerodha's
    answers moving back in time) while `stale` is set."""

    def __init__(self):
        super().__init__("SL")
        self.frozen, self.stale = None, False

    async def freeze(self):
        self.frozen = (await super().orders(), await super().positions())

    async def orders(self):
        if self.stale:
            return [dict(o) for o in self.frozen[0]]
        return await super().orders()

    async def positions(self):
        if self.stale:
            return self.frozen[1]
        return await super().positions()


def test_real_execution_seen_once_is_never_undone_by_a_stale_answer(tmp_path):
    """Audit 8.1: the unseen stop order sells everything; a funds check sees that sale; then
    Zerodha's answers go back to before it (65 held, no sale). The profit lock must not place a
    stop order on the strength of that stale answer."""
    fake = StaleKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)                    # bought; the stop order's reply is lost
        await fake.freeze()                                      # Zerodha's view of this moment
        fake.trigger_stop(85.0)                                  # the unseen stop sells all 65
        fake.catch_up()
        await w.trader.broker.funds()                            # a routine read sees the sale
        fake.stale = True                                        # ... then answers from before it
        await w.tick(101.5, bid=101, ask=101.5)                  # profit lock wants stop 99
        w.trader.last_stop_check = 0
        await w.clock(1)
        assert _sl_placed(fake) == 1 and fake.over <= 0
        fake.stale = False
        _reset_timers(w)
        await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.sold_qty == 65 and fake.position == 0 and fake.low == 0


def test_real_order_tags_never_repeat_over_many_exit_rounds(tmp_path):
    """Audit 8.2: an option nobody buys: the square-off fails round after round. No tag may ever
    be used twice (an order whose reply is lost is looked up by its tag)."""
    fake = FakeKite()
    fake.sell_fill = False
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)
        for _ in range(55):
            _reset_timers(w)
            await w.tick(103, bid=102.5, ask=103)
            await w.clock(1)

    run(go())
    tags = [p["tag"] for p in fake.placed]
    assert len(tags) > 400 and len(tags) == len(set(tags))
    assert fake.position == 65 and len(_working_stops(fake)) == 1 and fake.over <= 0


@pytest.mark.parametrize("at", ["after_cancel", "sending_sell"])
def test_real_owner_exit_survives_a_crash_after_the_stop_was_cancelled(tmp_path, at):
    """Audit 8.3: the owner presses Exit now; the stop order is cancelled; the trader dies (right
    after the cancel, or while sending the sell order). Restarted, it must still exit: the
    decision was saved first. (A sell order cut off mid-send may have reached Zerodha: it waits
    for the order list or the owner's answer, asked after 90 s.)"""
    class Dies(FakeKite):
        async def cancel(self, oid):
            await super().cancel(oid)
            if at == "after_cancel":
                raise Die("died right after cancelling the stop order")

        async def place(self, **kw):
            if at == "sending_sell" and kw["order_type"] == "LIMIT" and kw["side"] == "SELL":
                raise Die("died sending the sell order")
            return await super().place(**kw)

    fake = Dies()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    w.post(2, "Exit ce")
    run(w.poll())
    with pytest.raises(Die):
        run(w.trader.on_press(w.button("Exit now"), "Owner", OWNER_ID))
    assert _working_stops(fake) == [] and fake.position == 65
    fake.__class__ = FakeKite
    w.store = tr.Store(tmp_path / "tt.db")
    w.trader = w.make(_kb(fake))                                 # restart

    async def go():
        for n in range(4):
            if n == 2:
                w.now += timedelta(seconds=91)
            _reset_timers(w)
            await w.tick(99, bid=98.5, ask=99)
            await w.clock(1)
            await _owner_answers(w, fake)

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.end_reason == "owner_exit" and fake.position == 0
    assert _working_stops(fake) == []


def test_stop_rejected_a_moment_after_it_arrives_is_never_reported_as_placed(tmp_path):
    """Audit 8.4: Zerodha first shows the stop order as being validated, then rejects it. The
    group must never be told it was placed (or placed again)."""
    fake = FakeKite()
    fake.late_reject = 2
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        for _ in range(3):
            w.now += timedelta(seconds=31)
            _reset_timers(w)
            await w.clock(1)

    run(go())
    texts = w.texts()
    assert not any("placed again" in t or "resized" in t for t in texts), texts
    assert any("🛡 Stop" in t and "NO stop order at Zerodha (Zerodha rejected" in t for t in texts)
    assert w.live().stop_order is None


def test_found_stop_whose_replacement_is_rejected_is_never_reported_as_kept(tmp_path):
    """Audit 8.5: after a restart the trader finds its stop order, cannot move it, cancels it and
    the replacement is rejected: "found ... keeping it" must not be said; NO stop order is."""
    class DiesAfterStop(tb.KiteBroker):
        async def protect(self, *a, **k):
            await super().protect(*a, **k)
            raise Die("died right after Zerodha confirmed the stop order")

    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.trader = w.make(DiesAfterStop(fake, tb.RealSettings(), sleep=_nosleep, log=lambda m: None))
    w.post(1, CALL)
    run(w.poll())
    with pytest.raises(Die):
        run(w.tick(96.8, bid=96.5, ask=97))
    _working_stops(fake)[0]["trigger_price"] = D(81)            # not where the trade's stop is
    fake.reject_modify, fake.reject_stops = True, True
    w.trader = w.make(_kb(fake))                                 # restart
    _reset_timers(w)
    run(w.clock(1))
    found = [t for t in w.texts() if "found its stop order" in t]
    assert found and all("NO stop order at Zerodha" in t for t in found), found
    assert w.live().stop_order is None and _working_stops(fake) == []


# =============================================================================== ninth audit
async def _outside_buy(fake, qty=65, price=100.0):
    """A buy of the same option made outside Teacher Execution (by hand, or another system): it
    fills in full whatever faults the fake is set to show the trader."""
    saved = fake.buy_fill, fake.ambiguous_next_place
    fake.buy_fill, fake.ambiguous_next_place = "complete", False
    try:
        return await FakeKite.place(fake, tag=None, exchange="NFO", tradingsymbol=SYM, product="MIS", side="BUY",
                                    quantity=qty, order_type="LIMIT", price=price)
    finally:
        fake.buy_fill, fake.ambiguous_next_place = saved


def test_real_no_buy_on_a_stale_answer_after_an_earlier_trade_on_the_option(tmp_path):
    """Audit 9.1: the first trade on the option is bought and sold; then Zerodha answers from
    before that sale. A new call on the option must not buy on that answer (it could then
    neither protect nor sell it); once Zerodha is whole again it buys and protects."""
    fake = MarketKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        fake.freeze()                                            # Zerodha's view while it was held
        fake.market(79)                                          # the stop order sells
        await w.tick(79, bid=78.6, ask=79.1)
        w.trader.last_stop_check = 0
        await w.clock(1)
        assert w.live().trade.state == CLOSED
        fake.stale_reads, fake.stale_list_only = 10 ** 6, True  # from now on: an order list from the past
        w.post(2, CALL)
        await w.poll()
        for _ in range(3):
            _reset_timers(w)
            await w.tick(96.8, bid=96.5, ask=97)
        assert len([p for p in fake.placed if p["side"] == "BUY"]) == 1 and fake.position == 0
        fake.stale_reads = 0                                     # whole again
        _reset_timers(w)
        await w.tick(96.8, bid=96.5, ask=97)

    run(go())
    second = w.live(2)
    assert second.trade.state == OPEN and fake.position == 65 and len(_working_stops(fake)) == 1
    assert second.stop_order == _working_stops(fake)[0]["order_id"]


def test_real_one_wrong_position_answer_never_buys_a_second_lot(tmp_path):
    """Audit 9.2: the account already holds the option (bought today, outside the trader);
    one position answer comes back empty while the order list shows that buy. No buy."""
    fake = FakeKite()
    run(_outside_buy(fake))
    fake.empty_positions = 1
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)

    run(go())
    assert w.live().trade.end_reason == "account_already_holds_this_option"
    assert fake.position == 65 and fake.high == 65 and len(fake.placed) == 1


@pytest.mark.parametrize("how", ["outside_buy", "outside_buy_and_big_stop"])
def test_real_trader_manages_and_books_only_what_its_own_orders_bought(tmp_path, how):
    """Audit 9.3: after the trader's buy, the same option is bought outside it. The trader's stop
    order covers only its own 65 and its result counts only its own 65. Even if its stop order
    were made larger at Zerodha and sold both lots, only its own 65 are booked."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)                    # its own 65 at 98, stop 80
        await _outside_buy(fake)                                 # another 65 at 98, not the trader's
        if how == "outside_buy_and_big_stop":
            fake.orders_[w.live().stop_order]["quantity"] = 130  # changed at Zerodha by hand
            fake.orders_[w.live().stop_order]["pending_quantity"] = 130
        else:
            for _ in range(3):
                _reset_timers(w)
                await w.clock(1)
            stops = _working_stops(fake)
            assert len(stops) == 1 and stops[0]["quantity"] == 65
            assert any("not the trader's" in t for t in w.texts())
        fake.trigger_stop(80.0)
        w.trader.last_stop_check = 0
        await w.clock(1)

    run(go())
    live = w.live()
    own = _paper_net(98, 80)
    assert live.trade.state == CLOSED and live.sold_qty == 65 and live.bought_qty == 65
    assert live.net == own and live.net < 0 and w.trader.book.day_net == own
    assert not any("🟢 Sold" in t for t in w.texts())


def test_real_trigger_fix_whose_replacement_is_rejected_says_no_stop(tmp_path):
    """Audit 9.4: Zerodha's stop order sits at 70, the trade's stop is 80; the move is refused,
    the order is cancelled and the replacement rejected. The group must hear NO stop order, never
    "is at 70"."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        fake.orders_[w.live().stop_order]["trigger_price"] = 70.0
        fake.reject_modify, fake.reject_stops = True, True
        _reset_timers(w)
        await w.clock(1)

    run(go())
    texts = w.texts()
    assert not any("is at 70" in t for t in texts), texts
    assert any("NO stop order at Zerodha" in t and "rejected" in t for t in texts)
    assert _working_stops(fake) == [] and w.live().stop_order is None


def test_real_buy_recovery_concludes_when_someone_else_bought_the_option_too(tmp_path):
    """Found by the random days with outside buys: the trader's buy reply is lost and, at the same
    time, the option is bought outside the trader. The recovery must conclude (Zerodha's holding
    is explained by its whole order list), and only the trader's own 65 are protected."""
    class AlsoBoughtElsewhere(FakeKite):
        async def place(self, **kw):
            oid = await super().place(**kw)
            if kw["side"] == "BUY" and kw.get("tag"):
                await _outside_buy(self)
                raise tk.KiteError("timeout", certainty="AMBIGUOUS")
            return oid

    fake = AlsoBoughtElsewhere()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        fake.hide_orders = 8                                     # 3 pre-buy reads + 5 lookups see nothing
        await w.tick(96.8, bid=96.5, ask=97)
        assert w.live().needs_recovery
        for _ in range(3):
            _reset_timers(w)
            await w.clock(1)

    run(go())
    live = w.live()
    stops = _working_stops(fake)
    assert live.trade.state == OPEN and live.bought_qty == 65 and fake.position == 130
    assert len(stops) == 1 and stops[0]["quantity"] == 65 and live.stop_order == stops[0]["order_id"]


# =============================================================================== tenth audit
async def _outside_sell(fake, qty=65, price=10.0, fill=True):
    """A sell of the option made outside Teacher Execution (the owner's emergency exit by hand,
    or another system). fill=False: it stays working (filled later with fake._fill)."""
    saved = fake.sell_fill, fake.ambiguous_next_place, fake.strict
    fake.sell_fill, fake.ambiguous_next_place, fake.strict = fill, False, False
    try:
        return await FakeKite.place(fake, tag=None, exchange="NFO", tradingsymbol=SYM, product="MIS", side="SELL",
                                    quantity=qty, order_type="LIMIT", price=price - 0.5)
    finally:
        fake.sell_fill, fake.ambiguous_next_place, fake.strict = saved


async def _cancel_sells_by_hand(fake):
    """The owner cancels every working sell order of the option in Zerodha (the trader's stop too)."""
    for o in list(fake.orders_.values()):
        if o["transaction_type"] == "SELL" and o["status"] not in tk.DONE_STATUSES:
            await FakeKite.cancel(fake, o["order_id"])


async def _owner_exit(w, mid=2):
    w.post(mid, "Exit ce")
    await w.poll()
    await w.trader.on_press(w.button("Exit now"), "Owner", OWNER_ID)


def test_real_working_sell_seen_once_is_never_forgotten_when_the_list_leaves_it_out(tmp_path):
    """Audit 10.1: the trader's stop is cancelled and a sell for the whole 65 is placed by hand;
    the trader sees it working. Zerodha's next answers leave that order out, and the owner presses
    Exit. The trader must not sell next to it (once the manual sell executes, the account would be
    short); it is read by its id. When it executes, its sale is booked at its own price."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)                    # 65 bought at 98
        await _cancel_sells_by_hand(fake)
        manual = await _outside_sell(fake, fill=False)           # working, for all 65
        for _ in range(2):
            _reset_timers(w)
            await w.clock(1)                                     # seen: no stop placed next to it
        assert _working_stops(fake) == []
        fake.hide_ids = {manual}                                 # the next answers leave it out
        await _owner_exit(w)
        for _ in range(2):
            _reset_timers(w)
            await w.tick(99, bid=98.5, ask=99)
            await w.clock(1)
        assert fake.position == 65 and fake.over <= 0            # nothing sold next to it
        fake._fill(fake.orders_[manual], 65, 10.0)               # the manual sell executes
        fake.hide_ids = set()
        for _ in range(2):
            _reset_timers(w)
            await w.clock(1)

    run(go())
    live = w.live()
    assert fake.low == 0 and fake.position == 0
    assert live.trade.state == CLOSED and live.sold_qty == 65 and live.net == _paper_net(98, 10)


@pytest.mark.parametrize("seen_by", ["the_5s_check", "the_exit"])
def test_real_sale_by_hand_is_booked_at_its_real_price_and_counts_for_the_loss_limit(tmp_path, seen_by):
    """Audit 10.2: the owner sells the trader's 65 by hand at 10 (bought at 98). The trade must
    be booked at 10 (found by the 5 s check, or when an exit finds nothing left), the day's loss
    limit must stop the day, and the next call must not be bought."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await _cancel_sells_by_hand(fake)
        await _outside_sell(fake, price=10.0)
        if seen_by == "the_exit":
            await _owner_exit(w)
        for _ in range(2):
            _reset_timers(w)
            await w.clock(1)
        w.post(3, CALL)
        await w.poll()
        for _ in range(2):
            _reset_timers(w)
            await w.tick(96.8, bid=96.5, ask=97)

    run(go())
    first = w.live(1)
    assert first.trade.state == CLOSED and first.sold_qty == 65 and first.net == _paper_net(98, 10)
    assert first.net < -5000
    assert w.trader.book.stopped_for_the_day and w.trader.book.day_net == first.net
    assert len([p for p in fake.placed if p["side"] == "BUY" and p.get("tag")]) == 1 and fake.position == 0
    third = w.trader.live.get(f"{CH}:3")                        # (not taken at all once the day is stopped)
    assert third is None or third.trade.end_reason == "day_loss_limit"


def test_real_holding_that_leaves_without_a_sale_stops_new_entries(tmp_path):
    """Audit 10.2: a holding that leaves Zerodha's intraday position with no sell order at all
    (e.g. converted by hand) has no known sale price: it is booked as an estimate and no new
    trade is taken for the rest of the day (the loss limit cannot be trusted)."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await _cancel_sells_by_hand(fake)
        fake.position, fake.overnight = 0, -65                   # gone from MIS, no sell order
        _reset_timers(w)
        await w.clock(1)
        await _owner_exit(w)
        w.post(3, CALL)
        await w.poll()
        for _ in range(2):
            _reset_timers(w)
            await w.tick(96.8, bid=96.5, ask=97)

    run(go())
    assert w.live(1).trade.state == CLOSED
    assert any("real sale price is not known" in t for t in w.texts())
    assert w.live(3).trade.end_reason == "day_result_unknown"
    assert len([p for p in fake.placed if p["side"] == "BUY"]) == 1


@pytest.mark.parametrize("how", ["seen", "unseen", "restart"])
def test_real_trade_sold_by_hand_never_takes_over_someone_elses_new_holding(tmp_path, how):
    """Audit 10.3: the trader's 65 are sold by hand; then someone buys 65 of the same option. The
    trader must never protect or sell that new holding: its own ended with the sale by hand (seen
    by its 5 s check in between, or not seen at all, or with a restart in between)."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await _cancel_sells_by_hand(fake)
        await _outside_sell(fake, price=10.0)
        if how == "seen":
            _reset_timers(w)
            await w.clock(1)
        await _outside_buy(fake, price=100.0)
        if how == "restart":
            w.trader = w.make(_kb(fake))
        for _ in range(3):
            _reset_timers(w)
            await w.clock(1)
        w.now = datetime(2026, 12, 21, 15, 15, tzinfo=IST)      # the square-off time
        for _ in range(3):
            _reset_timers(w)
            await w.tick(99, bid=98.5, ask=99)
            await w.clock(1)

    run(go())
    live = w.live()
    assert fake.position == 65 and _working_stops(fake) == []
    assert live.trade.state == CLOSED and live.sold_qty == 65 and live.net == _paper_net(98, 10)
    assert any("no open trade owns" in t for t in w.texts())


def test_real_outside_buy_during_the_funds_check_is_never_bought_next_to(tmp_path):
    """Audit 10.4: the two ownership reads show the option free; while the trader reads the
    funds, someone buys it. The funds read shows the holding: no buy."""
    fake = FakeKite()
    fake.during_funds = lambda f: _outside_buy(f)
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    assert w.live().trade.end_reason == "account_already_holds_this_option"
    assert fake.position == 65 and fake.high == 65 and not any(p.get("tag") for p in fake.placed)


def test_real_exit_is_not_held_up_by_another_option_missing_from_the_list(tmp_path):
    """Audit 10.5: a finished order of a different option drops out of Zerodha's order list for
    a while. The owner's Exit on this option must still go through (its own orders and position
    are whole); a new buy waits (that looks at the whole account)."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        fake.n += 1
        other = f"O{fake.n}"
        fake.orders_[other] = {"order_id": other, "tag": None, "transaction_type": "BUY", "order_type": "LIMIT",
                               "tradingsymbol": "SENSEX26D2485000CE", "exchange": "BFO", "product": "MIS",
                               "quantity": 20, "price": 50.0, "trigger_price": None, "status": "COMPLETE",
                               "filled_quantity": 20, "average_price": 50.0, "pending_quantity": 0,
                               "order_timestamp": fake.ts()}
        _reset_timers(w)
        await w.clock(1)                                         # seen once
        fake.hide_ids = {other}                                  # then left out
        await _owner_exit(w)

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.end_reason == "owner_exit" and fake.position == 0


# =============================================================================== eleventh audit
def test_real_sell_by_hand_made_larger_is_never_sold_next_to_while_the_list_shows_it_smaller(tmp_path):
    """Audit 11.1: 130 held (the trader's 65 and someone else's 65). The owner cancels the
    trader's stop and sells 65 by hand, then modifies that sell to 130. Zerodha's order list
    still shows it for 65; read by its id it shows 130. The trader must not place a stop or a
    sell next to it (once the 130 executes, the account would be short)."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)                    # 65 bought at 98
        await _outside_buy(fake, price=100.0)                    # someone else's 65
        await _cancel_sells_by_hand(fake)
        manual = await _outside_sell(fake, price=10.0, fill=False)
        o = fake.orders_[manual]
        fake.stale_rows[manual] = dict(o)                        # the list keeps showing it for 65
        o.update(quantity=130, pending_quantity=130)             # modified by hand to 130
        fake._check()
        for _ in range(3):
            _reset_timers(w)
            await w.clock(1)                                     # the 5 s check would place a stop again
        await _owner_exit(w)
        for _ in range(2):
            _reset_timers(w)
            await w.tick(99, bid=98.5, ask=99)
            await w.clock(1)
        assert not [p for p in fake.placed if p.get("tag") and p["side"] == "SELL" and fake.placed.index(p) > 1]
        fake.stale_rows = {}
        fake._fill(o, 130, 10.0)                                 # the sell by hand executes
        for _ in range(2):
            _reset_timers(w)
            await w.clock(1)

    run(go())
    live = w.live()
    assert fake.over <= 0 and fake.low == 0 and fake.position == 0
    assert live.trade.state == CLOSED and live.sold_qty == 65 and live.net == _paper_net(98, 10)


class _Racy(tb.KiteBroker):
    """Zerodha seen by a trader while someone acts in the account just before its last check
    before a sell order (the reads it made before that are already old)."""
    act = None

    async def room_to_sell(self, *a, **k):
        if self.act is not None:
            act, self.act = self.act, None
            await act()
        return await super().room_to_sell(*a, **k)


def test_real_sale_and_new_buy_just_before_the_last_sell_check_never_sell_the_new_holding(tmp_path):
    """Audit 11.2: the trader holds 65 (bought at 98); the owner presses Exit; the trader checks
    that it owns 65 and cancels its stop. Just then the 65 are sold by hand at 10 and someone buys
    65. The last check before the sell order reads that (fresh, not stale): the trader must not
    sell the new holding; its trade is booked at 10 and the day's loss limit stops the day."""
    fake = FakeKite()
    kb = _Racy(fake, tb.RealSettings(), sleep=_nosleep, log=lambda m: None)
    w = World(tmp_path, mode="real", broker=kb)
    w.post(1, CALL)

    async def race():
        await _outside_sell(fake, price=10.0)                    # (the stop was cancelled by the trader)
        await _outside_buy(fake, price=100.0)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        kb.act = race
        await _owner_exit(w)
        assert kb.act is None
        for _ in range(3):
            _reset_timers(w)
            await w.tick(99, bid=98.5, ask=99)
            await w.clock(1)
        w.post(3, CALL)
        await w.poll()
        for _ in range(2):
            _reset_timers(w)
            await w.tick(96.8, bid=96.5, ask=97)

    run(go())
    live = w.live()
    assert fake.position == 65 and _working_stops(fake) == []   # someone else's 65 untouched
    assert live.trade.state == CLOSED and live.sold_qty == 65 and live.net == _paper_net(98, 10)
    assert w.trader.book.stopped_for_the_day and w.trader.book.day_net == live.net
    assert len([p for p in fake.placed if p["side"] == "BUY" and p.get("tag")]) == 1


@pytest.mark.parametrize("seen", ["unseen", "seen_between", "trade_book_lags"])
def test_real_sell_by_hand_filled_in_parts_is_booked_at_the_part_that_took_the_trade(tmp_path, seen):
    """Audit 11.3: one sell by hand for 130 fills 65 at 20 (that ends the trader's 65, bought at
    98), then someone buys 65, then the other 65 fill at 30. Zerodha's order shows the average,
    25. The trade must be booked at 20 (each execution at its own price and time), the day's loss
    limit (net -5,122.57) must stop the day and no new call may be bought. While the trade book
    does not show every execution yet, nothing is booked on a guess and nothing is bought."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await _cancel_sells_by_hand(fake)
        manual = await _outside_sell(fake, qty=130, price=20.0, fill=False)
        o = fake.orders_[manual]
        fake.fill_more(o, 65, 20.0)
        if seen == "seen_between":
            before = fake.over                                   # (the order by hand oversells by itself)
            _reset_timers(w)
            await w.clock(1)
            assert fake.over == before
        await _outside_buy(fake, price=25.0)
        fake.fill_more(o, 65, 30.0)
        assert o["average_price"] == 25.0 and fake.position == 0
        fake.over = 0                                            # from here only the trader's orders count
        if seen == "trade_book_lags":
            fake.hide_trades = 10**6
            for _ in range(2):
                _reset_timers(w)
                await w.clock(1)
            w.post(3, CALL)
            await w.poll()
            for _ in range(2):
                _reset_timers(w)
                await w.tick(96.8, bid=96.5, ask=97)
            assert w.live(1).trade.state == OPEN                 # not booked on a guess
            assert len([p for p in fake.placed if p["side"] == "BUY" and p.get("tag")]) == 1   # not bought
            fake.hide_trades = 0
        for _ in range(2):
            _reset_timers(w)
            await w.clock(1)
        if seen != "trade_book_lags":
            w.post(3, CALL)
            await w.poll()
        for _ in range(2):
            _reset_timers(w)
            await w.tick(96.8, bid=96.5, ask=97)

    run(go())
    first = w.live(1)
    assert first.trade.state == CLOSED and first.sold_qty == 65 and first.net == _paper_net(98, 20)
    assert first.net == D("-5122.57") or first.net.quantize(D("0.01")) == D("-5122.57")
    assert w.trader.book.stopped_for_the_day
    assert len([p for p in fake.placed if p["side"] == "BUY" and p.get("tag")]) == 1 and fake.position == 0


# =============================================================================== twelfth audit


class TwoKite(FakeKite):
    """A fake Zerodha with a position per option (two options traded at once)."""

    def __init__(self):
        super().__init__()
        self.pos = {}

    def _fill(self, o, qty, price, done=True):
        d = qty - o["filled_quantity"]
        super()._fill(o, qty, price, done)
        sym = o["tradingsymbol"]
        self.pos[sym] = self.pos.get(sym, 0) + (d if o["transaction_type"] == "BUY" else -d)

    async def positions(self):
        return {"net": [{"tradingsymbol": s, "exchange": "NFO", "product": "MIS", "quantity": q,
                         "overnight_quantity": 0, "average_price": 96.0} for s, q in self.pos.items()]}


@pytest.mark.parametrize("how", ["stop_order", "sale_by_hand"])
def test_real_loss_booked_before_the_next_buy_on_another_option(tmp_path, how):
    """Audit 12.1: two options. The day has lost 4,100 already (or nothing, for the sale by
    hand). The first option's 65 are sold (its stop order at 80, or by hand at 10): the day is
    now past the 5,000 limit. Before the 5 s check books it, the second option reaches its entry.
    The last read before that buy shows the sale: it must be booked first, the day stopped, and
    the second option never bought."""
    fake = TwoKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)
    w.post(2, CALL2)

    async def go():
        await w.poll()
        if how == "stop_order":
            w.trader.book._add_result(D(-4100))                  # earlier today
        await w.tick(96.8, bid=96.5, ask=97)                     # option 1: 65 bought at 98
        assert fake.pos[SYM] == 65
        if how == "stop_order":
            fake.trigger_stop(80.0)                              # its stop order sells at 80
        else:
            await _cancel_sells_by_hand(fake)
            await _outside_sell(fake, price=10.0)
        assert fake.pos[SYM] == 0
        w.trader.last_stop_check = tr._time.monotonic()          # (the 5 s check is not due yet)
        await w.tick(96.8, bid=96.5, ask=97, token=TOKEN2)       # option 2 at its entry
        for _ in range(3):
            _reset_timers(w)
            await w.clock(1)
            await w.tick(96.8, bid=96.5, ask=97, token=TOKEN2)

    run(go())
    first = w.live(1)
    assert first.trade.state == CLOSED and w.trader.book.stopped_for_the_day
    assert not [p for p in fake.placed if p["side"] == "BUY" and p["tradingsymbol"] == SYM2]
    assert fake.pos.get(SYM2, 0) == 0 and w.live(2).trade.end_reason == "day_loss_limit"


def test_real_executions_the_order_list_leaves_out_block_the_sale(tmp_path):
    """Audit 12.2: the trader holds 65 (bought at 98). Someone buys and sells 65 of the option;
    then the trader's 65 are sold by hand at 10 and someone buys 65. Zerodha's order list leaves
    out those last two orders; its trade book shows them. The owner presses Exit: the trader
    must not sell (the 65 held are someone else's). Once the list shows them, the trade is
    booked at 10 and the day stops."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await _outside_buy(fake, price=97.0)                     # someone's round trip
        await _outside_sell(fake, price=97.0)
        _reset_timers(w)
        await w.clock(1)
        await _cancel_sells_by_hand(fake)
        sale = await _outside_sell(fake, price=10.0)
        buy = await _outside_buy(fake, price=100.0)
        fake.hide_ids = {sale, buy}                              # the list leaves both out
        await _owner_exit(w)
        for _ in range(3):
            _reset_timers(w)
            await w.tick(99, bid=98.5, ask=99)
            await w.clock(1)
        assert fake.position == 65 and _working_stops(fake) == []
        assert not [p for p in fake.placed if p.get("tag") and p["side"] == "SELL" and p["order_type"] == "LIMIT"]
        fake.hide_ids = set()                                    # the list catches up
        for _ in range(2):
            _reset_timers(w)
            await w.clock(1)

    run(go())
    live = w.live()
    assert fake.position == 65 and _working_stops(fake) == []
    assert live.trade.state == CLOSED and live.sold_qty == 65 and live.net == _paper_net(98, 10)
    assert w.trader.book.stopped_for_the_day


def test_real_one_order_filled_in_parts_pays_brokerage_once(tmp_path):
    """Audit 12.3: the trader's 65 are sold by hand in one order that fills 30, then (after the
    trader has booked those) 35, at 20. One order: one brokerage. Net as one sell order."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake))
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(96.8, bid=96.5, ask=97)
        await _cancel_sells_by_hand(fake)
        oid = await _outside_sell(fake, price=20.0, fill=False)
        fake.fill_more(fake.orders_[oid], 30, 20.0)
        for _ in range(2):
            _reset_timers(w)
            await w.clock(1)
        assert w.live().sold_qty == 30
        fake.fill_more(fake.orders_[oid], 35, 20.0)
        for _ in range(2):
            _reset_timers(w)
            await w.clock(1)

    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.sold_qty == 65 and live.sell_orders == 1
    assert live.net == _paper_net(98, 20)
    partial, = [t for t in w.texts() if "Partial sale" in t]
    assert "30 at 20.00" in partial and "35 still held" in partial
    assert "Gross P&L on this sale -₹2,340.00 before costs" in partial
    final, = [t for t in w.texts() if "🔴 Sold" in t]
    assert "65 at 20.00" in final and f"Net loss {tr.money(live.net)}" in final


# ---------------------------------------------------------------- gsafe_smarter in the trader (19 Dec 2026)
from teacher_oi import INDEX_TOKEN, OiBoard  # noqa: E402

SMARTER = TradeRules(strategy="gsafe_smarter")


async def depth_tick(w, ltp, bids=(), asks=(), secs=1, token=TOKEN, oi=None):
    w.now = w.now + timedelta(seconds=secs)
    b = tuple((n, D(str(p))) for n, p in bids)
    a = tuple((n, D(str(p))) for n, p in asks)
    q = Quote(w.now, D(str(ltp)), b[0][1] if b else None, a[0][1] if a else None, oi, b, a)
    w.feed.latest[token] = q
    await w.trader.on_quote(token, q)


def smart_world(tmp_path, oi=1, **kw):
    tmp_path.mkdir(parents=True, exist_ok=True)
    w = World(tmp_path, rules=SMARTER, **kw)
    w.trader.oi_signal = lambda live, at: oi
    return w


def test_smarter_two_lots_on_favourable_oi_filled_over_the_depth(tmp_path):
    w = smart_world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await depth_tick(w, 97, bids=[(65, 96.5)], asks=[(65, 97), (100, 98)])
        live = w.live()
        assert live.trade.state == OPEN and live.bought_qty == 130 and live.buy_value == D("12675.00")
        await depth_tick(w, 79.9, bids=[(65, 79.5), (65, 79)])     # the hard stop: sell both lots
    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.sold_qty == 130 and live.sell_value == D("10302.50")
    texts = w.texts()
    assert any("📥 Call" in t and "1 lot (65), 2 if OI favours it" in t for t in texts)
    assert any("✅ Bought" in t and "130 at 97.50" in t and "2 lots: OI favours it" in t for t in texts)
    net = live.sell_value - live.buy_value - tb.side_charges("NFO", "BUY", live.buy_value) \
        - tb.side_charges("NFO", "SELL", live.sell_value)
    assert live.net == net.quantize(D("0.01")) and w.trader.wallet() == (D(15000) + net).quantize(D("0.01"))


@pytest.mark.parametrize("setup,why", [
    (lambda w: setattr(w.trader.book, "last_loss", True), "1 lot: the last trade lost"),
    (lambda w: setattr(w.trader, "oi_signal", lambda live, at: 0), None),
    (lambda w: setattr(w.trader, "oi_signal", lambda live, at: -1), None),
])
def test_smarter_one_lot_without_favourable_oi_or_after_a_loss(tmp_path, setup, why):
    w = smart_world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        setup(w)
        await depth_tick(w, 97, bids=[(65, 96.5)], asks=[(65, 97), (100, 98)])
    run(go())
    assert w.live().bought_qty == 65
    bought = [t for t in w.texts() if "✅ Bought" in t][0]
    assert (why in bought) if why else ("lot" not in bought.split("wallet")[1])


def test_smarter_one_lot_when_depth_or_money_falls_short(tmp_path):
    w = smart_world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await depth_tick(w, 97, bids=[(65, 96.5)], asks=[(65, 97), (30, 99)])    # only 95 offered
    run(go())
    assert w.live().bought_qty == 65 and any("too little offered for 2 lots" in t for t in w.texts())
    w2 = smart_world(tmp_path / "b", wallet=D(10000))
    w2.post(1, CALL)

    async def go2():
        await w2.poll()
        await depth_tick(w2, 97, bids=[(65, 96.5)], asks=[(65, 97), (100, 98)])
    run(go2())
    assert w2.live().bought_qty == 65 and any("not enough money for 2" in t for t in w2.texts())


def test_smarter_after_the_give_back_point_buys_only_with_oi(tmp_path):
    w = smart_world(tmp_path, oi=0)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.trader.book.gave_back = True
        await depth_tick(w, 97, bids=[(65, 96.5)], asks=[(65, 97), (100, 98)])
    run(go())
    assert w.live().trade.state == CANCELLED and w.live().bought_qty == 0
    assert any("cancelled: today gave back half its best and OI does not favour this call" in t for t in w.texts())
    w2 = smart_world(tmp_path / "b", oi=1)
    w2.post(1, CALL)

    async def go2():
        await w2.poll()
        w2.trader.book.gave_back = True
        await depth_tick(w2, 97, bids=[(65, 96.5)], asks=[(65, 97), (100, 98)])
    run(go2())
    assert w2.live().trade.state == OPEN and w2.live().bought_qty == 130


def test_smarter_chases_and_exits_on_oi(tmp_path):
    w = smart_world(tmp_path, oi=0)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await depth_tick(w, 104, asks=[(65, 104)])                  # above the 102.50 cap: waits
        assert w.live().trade.state == WAITING
        await depth_tick(w, 102, bids=[(65, 101.5)], asks=[(65, 102)])
        live = w.live()
        assert live.trade.state == OPEN and live.trade.entry == D(102) and live.trade.chased
        assert live.trade.cost > 0                                   # the floor's costs were set
        w.trader.oi_signal = lambda live, at: -1
        await depth_tick(w, 95, bids=[(65, 94)], asks=[(65, 95)])    # D = 8: 94 is a full D down
    run(go())
    live = w.live()
    assert live.trade.state == CLOSED and live.trade.end_reason == "oi_exit" and live.trade.exit == D(94)
    assert any("above the called range" in t for t in w.texts())


class ChainInstruments(FakeInstruments):
    async def chain(self, underlying, day):
        out = {}
        if underlying != "NIFTY":
            raise LookupError("no SENSEX in this test")
        for k in range(25000, 27001, 50):
            for kind in ("CE", "PE"):
                tok = TOKEN if (k, kind) == (26000, "CE") else 10_000 + k + (1 if kind == "PE" else 0)
                out[(k, kind)] = contract(strike=k, option_type=kind, token=tok,
                                          tradingsymbol=f"NIFTY25D22{k}{kind}")
        return EXP, out


def test_smarter_watches_the_chain_and_reads_oi_end_to_end(tmp_path):
    w = World(tmp_path, rules=SMARTER)
    w.trader.instruments = ChainInstruments()
    w.post(1, CALL)

    async def go():
        await w.clock(0)
        assert INDEX_TOKEN["NIFTY"] in w.feed.tokens
        await w.tick(25990, token=INDEX_TOKEN["NIFTY"])
        w.trader.chain_next = 0
        await w.clock(0)
        assert all(10_000 + k in w.feed.tokens for k in range(25400, 26601, 50) if k != 26000)
        assert 10_000 + 25350 not in w.feed.tokens and TOKEN in w.feed.tokens
        await w.poll()
        live = w.live()
        legs = w.trader._legs(live)
        assert legs["CE"][2] == TOKEN and len(legs["PE"]) == 5
        for step, pe in ((0, 1000), (200, 1300)):                  # puts written: favours a CE
            w.now = w.now + timedelta(seconds=step)
            for t in legs["CE"]:
                await w.trader.on_quote(t, Quote(w.now, D(1), oi=1000))
            for t in legs["PE"]:
                await w.trader.on_quote(t, Quote(w.now, D(1), oi=pe))
            await w.clock(5)
        assert w.trader.oi_signal(live, w.now) == 1
        w.trader.unsubscribe_if_unused and await w.trader.unsubscribe_if_unused(live)
        assert TOKEN in w.feed.tokens                                # a watched option stays subscribed
    run(go())


def test_oi_board_direction_freshness_and_missing_legs():
    b = OiBoard()
    legs = {"CE": [1, 2, 3, 4, 5], "PE": [6, 7, 8, 9, 10]}
    t0 = datetime(2026, 12, 21, 10, 0, 0, tzinfo=IST)

    def feed(at, ce, pe, skip=()):
        b.sample(at)
        for t in legs["CE"]:
            if t not in skip:
                b.note(t, ce, at)
        for t in legs["PE"]:
            if t not in skip:
                b.note(t, pe, at)

    feed(t0, 100, 100)
    feed(t0 + timedelta(seconds=180), 100, 90)                      # puts unwound: against a CE
    b.sample(t0 + timedelta(seconds=186))
    at = t0 + timedelta(seconds=186)
    assert b.direction(legs, "CE", at) == -1 and b.direction(legs, "PE", at) == 1
    assert b.direction({"CE": [1], "PE": [6]}, "CE", at) == 0 and b.direction(None, "CE", at) == 0
    b2 = OiBoard()
    feed2 = lambda at, v: ([b2.sample(at)] + [b2.note(t, v, at) for t in range(1, 11)])
    feed2(t0, 100)
    b2.sample(t0 + timedelta(seconds=240))                          # 4 minutes without ticks: stale
    assert b2.direction(legs, "CE", t0 + timedelta(seconds=240)) == 0


def test_decode_quote_reads_open_interest_and_five_levels():
    p = bytearray(184)
    struct.pack_into(">I", p, 0, TOKEN << 8 | 2)                    # NFO segment
    struct.pack_into(">I", p, 4, 9700)
    struct.pack_into(">I", p, 48, 123456)
    for i in range(5):
        struct.pack_into(">IIH", p, 64 + 12 * i, 65 * (i + 1), 9650 - 5 * i, 3)
        struct.pack_into(">IIH", p, 124 + 12 * i, 75 * (i + 1), 9700 + 5 * i, 2)
    token, q = tk.decode_quote(bytes(p), T0)
    assert token == TOKEN << 8 | 2 and q.oi == 123456 and q.bid == D("96.5") and q.ask == D(97)
    assert q.bids[4] == (325, D("96.3")) and q.asks[1] == (150, D("97.05")) and len(q.asks) == 5

# Pinnacle-G uses identical entry decisions for the paper and Kite brokers.
from teacher_oi import IndexHistory  # noqa: E402

PINNACLE = TradeRules(strategy="pinnacle_g")


def test_pinnacle_settings():
    assert TradeRules.from_env({"TE_STRATEGY": "pinnacle_g"}.get) == PINNACLE
    assert PINNACLE.smarter and SMARTER.smarter and not TradeRules().smarter
    with pytest.raises(ValueError, match="TE_LOTS"):
        TradeRules.from_env({"TE_STRATEGY": "pinnacle_g", "TE_LOTS": "2"}.get)


@pytest.mark.parametrize("side,sign", [("CE", 1), ("PE", -1)])
def test_pinnacle_exact_minute_and_reversal(side, sign):
    h = IndexHistory()
    def note(age, delta):
        h.note(INDEX_TOKEN["NIFTY"], T0 - timedelta(seconds=age), D(25000 + sign * delta))
    def entry(oi=-1, early=False):
        return h.entry("NIFTY", side, T0, oi, early)
    note(1, 5)
    note(62, 0)
    assert not entry().skip  # no exact 60-second pair
    note(61, 0)
    note(0, -10)  # never use the unfinished second
    assert entry().skip
    assert not entry(0, True).skip and entry(0, True).single
    note(185, 10)
    assert entry().skip
    note(184, 10)
    assert not entry().skip and entry().single  # reversal, oldest permitted point
    note(181, 5)
    assert entry().skip  # flat is not adverse
    assert not h.entry("SENSEX", side, T0, -1, False).skip
    assert not h.entry("NIFTY", side, T0 + timedelta(days=1), -1, False).skip


@pytest.mark.parametrize("side,sign", [("CE", 1), ("PE", -1)])
def test_pinnacle_strict_quarter_and_missing_data(side, sign):
    h = IndexHistory()
    def note(step, delta):
        h.note(INDEX_TOKEN["SENSEX"], T0 - timedelta(seconds=181 - 15 * step), D(80000 + sign * delta))
    def capped():
        return h.entry("SENSEX", side, T0, 1, False).single
    for j in range(13):
        if j != 5:
            note(j, 0)
    assert not capped()
    note(5, 3)
    assert capped()  # travelled, ended flat
    note(12, 2)
    assert not capped()  # 2 / (3 + 3 + 2)
    note(12, 1)
    assert capped()
    note(12, -1)
    assert not capped()
    note(5, 0)
    note(12, 0)
    assert not capped()


def test_pinnacle_early_oi_requires_missing_history_and_all_legs():
    board = OiBoard()
    legs = {"CE": list(range(5)), "PE": list(range(5, 10))}
    for age, put in [(180, 200), (60, 100), (0, 200)]:
        stamp = T0 - timedelta(seconds=age)
        for token in range(10):
            board.note(token, 100 if token < 5 else put, stamp - timedelta(seconds=1))
        board.sample(stamp)
    assert board.direction(legs, "CE", T0) == 0
    assert not board.early_support(legs, "CE", T0)  # flat three-minute signal
    board.grid[0].pop(36000 - 180)
    assert board.early_support(legs, "CE", T0)
    assert not board.early_support(legs, "PE", T0)
    board.grid[0].pop(36000 - 60)
    assert not board.early_support(legs, "CE", T0)


@pytest.mark.parametrize("mode", ["paper", "real"])
@pytest.mark.parametrize("scenario,expected", [
    ("skip", 0), ("early", 65), ("giveback", 0), ("reversal", 65),
    ("choppy", 65), ("strong", 130), ("last_loss", 65),
])
def test_pinnacle_entry_through_both_brokers(tmp_path, mode, scenario, expected):
    fake = FakeKite()
    w = World(tmp_path, rules=PINNACLE, mode=mode, broker=_kb(fake) if mode == "real" else None)
    w.post(1, CALL)
    async def go():
        await w.poll()
        t = w.trader
        t.book.last_loss = scenario == "last_loss"
        t.book.gave_back = scenario == "giveback"
        t.oi_signal = lambda *_: (1 if scenario in ("strong", "choppy", "last_loss")
                                  else 0 if scenario in ("early", "giveback") else -1)
        t.oi.early_support = lambda *_: True
        for j in range(13):
            v = 25000 + j
            if scenario == "choppy" and j == 5:
                v += 100
            if scenario == "reversal" and j == 0:
                v += 30
            await t.on_quote(INDEX_TOKEN["NIFTY"], Quote(
                w.now - timedelta(seconds=180 - 15 * j), D(v), None, None))
        await depth_tick(w, 98, bids=[(130, 97)], asks=[(130, 98)])
        live = w.live()
        assert live.bought_qty == expected
        if not expected:
            assert live.trade.state == CANCELLED and not fake.placed
            assert not any("✅ Bought" in t or "Sold " in t for t in w.texts())
            return
        assert live.trade.stop == D(80)
        if mode == "real":
            assert fake.position == expected and fake.orders_[live.stop_order]["quantity"] == expected
        w.now = T0.replace(hour=15, minute=15)
        await depth_tick(w, 98, bids=[(130, 97)], asks=[(130, 98)], secs=0)
        assert live.trade.state == CLOSED and live.sold_qty == expected and fake.position == 0
        buy, = [t for t in w.texts() if "✅ Bought" in t]
        sale, = [t for t in w.texts() if "Sold " in t]
        for text in (buy, sale):
            assert text.startswith("🧪 PAPER" if mode == "paper" else "💰 REAL")
            assert f"NIFTY 26000 CE 22 Dec · {expected} at " in text and " IST" in text
        assert "T1 ₹110.00 · T2 ₹130.00" in buy and "strategy SL) ₹80.00" in buy
        assert f"Avg buy {tr.money(live.trade.entry)}" in sale and "costs" in sale
        assert f"Day net {tr.money(live.net)}" in sale and ("Wallet " in sale) == (mode == "paper")
        assert ("Net loss" if live.net < 0 else "Net profit") in sale
        assert not w.store.db.execute("SELECT 1 FROM tt_fill_notices").fetchone()
    run(go())


def test_group_receipts_survive_telegram_outage_and_restart_without_rebooking(tmp_path):
    class DownBot(FakeBot):
        async def send(self, text, buttons=None):
            return None

    w = World(tmp_path, rules=PINNACLE)
    w.bot = DownBot()
    w.trader = w.make()
    w.post(1, CALL.replace("SL 80", "SL 65"))
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    run(w.tick(112, bid=112, ask=113))
    run(w.tick(109, bid=109, ask=110))
    net = _paper_net(97, 109)
    assert w.live().net == net and net > 0
    run(w.trader.retry_fills())
    assert not w.texts()
    w.store.db.close()
    w.store = tr.Store(tmp_path / "tt.db")
    w.bot = FakeBot()
    w.trader = w.make()
    w.now += timedelta(minutes=10)
    run(w.trader.retry_fills())
    run(w.trader.retry_fills())
    buy, sale = w.texts()
    assert all(t.startswith("🧪 PAPER · Delayed log") and "Logged " in t for t in (buy, sale))
    assert "Bought" in buy and "Teacher SL ₹65.00" in buy and "strategy SL) ₹75.00" in buy
    assert "T1 ₹110.00" in buy and "T2 ₹130.00" in buy
    assert "Sold" in sale and f"Net profit {tr.money(net)}" in sale
    assert w.trader.wallet() == D(15000) + net
    assert not any(b for _, b in w.bot.sent)


def test_group_receipt_not_retried_during_send(tmp_path):
    w = World(tmp_path)

    class SlowBot(FakeBot):
        async def send(self, text, buttons=None):
            if "✅ Bought" in text and "Delayed" not in text:
                await w.trader.retry_fills()
            return await super().send(text, buttons)

    w.bot = SlowBot()
    w.trader = w.make()
    w.post(1, CALL)
    run(w.poll())
    run(w.tick(96.8, bid=96.5, ask=97))
    run(w.trader.retry_fills())
    assert sum("✅ Bought" in t for t in w.texts()) == 1


STRETCH = TradeRules(strategy="pinnacle_g_stretch3")


def test_stretch_profile():
    env = {"TE_STRATEGY": STRETCH.strategy, "TE_PAPER_WALLET": "15000", "TE_NIFTY_ROOM": "off"}
    assert tr.TraderSettings.from_env(env.get).paper_wallet == 25000
    same = __import__("dataclasses").replace
    usual = lambda e: same(TradeRules.from_env(e.get), sensex_lots=None, sensex_paper=False, loss_two=False)   # (24 Dec: own tests)
    assert usual({**env, "TE_T1_LOCK": "off"}) == STRETCH
    assert usual(env) == same(STRETCH, t1_lock=True)                              # 22 Dec
    assert (STRETCH.max_open, STRETCH.max_day_loss, STRETCH.giveback_arm) == (2, 5000, 1500)
    assert STRETCH.max_entry_lots == 3 and PINNACLE.max_entry_lots == 2
    with pytest.raises(ValueError, match="TE_LOTS"):
        TradeRules(strategy=STRETCH.strategy, lots=3)


async def stretch_call(w, asks, last_loss=False, oi=1):
    w.post(1, CALL)
    await w.poll()
    t = w.trader
    t.book.last_loss = last_loss
    t.oi_signal = lambda *_: oi
    for j in range(13):
        await t.on_quote(INDEX_TOKEN["NIFTY"], Quote(
            w.now - timedelta(seconds=180 - 15 * j), D(25000 + j), None, None))
    await depth_tick(w, 98, bids=[(195, 97)], asks=asks)
    return w.live()


@pytest.mark.parametrize("mode", ["paper", "real"])
@pytest.mark.parametrize("case,expected", [
    ("full", 195), ("thin", 130), ("dear", 130), ("two_cash", 130), ("one_cash", 65),
    ("no_cash", 0), ("loss", 65), ("neutral", 0), ("disabled", 65), ("original", 130),
])
def test_stretch_size_stop_and_exit(tmp_path, mode, case, expected):
    cash = {"two_cash": 15000, "one_cash": 9000, "no_cash": 5000}.get(case, 25000)
    fake = FakeKite(cash=cash)
    rules = PINNACLE if case == "original" else TradeRules(strategy=STRETCH.strategy, second_lot=case != "disabled")
    w = World(tmp_path, rules=rules, mode=mode, wallet=D(cash if mode == "paper" else 1000),
              broker=_kb(fake) if mode == "real" else None)

    async def go():
        asks = {"thin": [(194, 98)], "dear": [(130, 98), (65, 101)]}.get(case, [(130, 98), (65, 99)])
        live = await stretch_call(w, asks, case == "loss", 0 if case == "neutral" else 1)
        assert live.bought_qty == expected
        if not expected:
            assert not fake.placed
            return
        assert live.planned_qty == expected and live.buy_orders == 1
        if mode == "real":
            assert w.store.get("paper_base") is None
            assert fake.position == fake.orders_[live.stop_order]["quantity"] == expected
        else:
            assert w.make().wallet() == w.trader.wallet()
        w.now = T0.replace(hour=15, minute=15)
        await depth_tick(w, 97, bids=[(195, 97)], asks=[(195, 98)], secs=0)
        assert live.sold_qty == expected and live.trade.state == CLOSED and fake.position == 0
        for word in ("Bought", "Sold"):
            assert any(word in text and f"· {expected} at " in text for text in w.texts())
    run(go())


@pytest.mark.parametrize("expiry", [True, False])
def test_stretch_entry_cutoff_during_broker_checks(tmp_path, expiry):
    fake = FakeKite(cash=25000)
    w = World(tmp_path, mode="real", rules=STRETCH, broker=_kb(fake))
    cutoff = T0.replace(hour=14 if expiry else 15, minute=30 if expiry else 0) + timedelta(days=int(expiry))
    w.now = cutoff - timedelta(seconds=10)
    funds = w.trader.broker.funds

    async def slow_funds(c):
        value = await funds(c)
        w.now = cutoff
        return value

    w.trader.broker.funds = slow_funds
    live = run(stretch_call(w, [(195, 98)]))
    assert w.now == cutoff
    assert live.trade.state == CANCELLED
    assert live.trade.end_reason == ("expiry_day_stop" if expiry else "entry_cutoff")
    assert live.buy_attempts == 0 and not fake.placed and fake.position == 0


@pytest.mark.parametrize("mode", ["paper", "real"])
@pytest.mark.parametrize("expiry", [True, False])
def test_stretch_entry_cutoff_preserves_position_and_protection(tmp_path, mode, expiry):
    fake = FakeKite(cash=25000)
    w = World(tmp_path, mode=mode, rules=STRETCH, wallet=D(25000),
              broker=_kb(fake) if mode == "real" else None)
    cutoff = T0.replace(hour=14 if expiry else 15, minute=30 if expiry else 0) + timedelta(days=int(expiry))
    w.now = cutoff - timedelta(minutes=1)

    async def go():
        live = await stretch_call(w, [(195, 98)])
        assert live.held == 195
        stop = live.stop_order
        w.now = cutoff
        await w.clock(0)
        await depth_tick(w, 102, bids=[(195, 102)], asks=[(195, 103)], secs=0)
        assert live.held == 195 and live.trade.state == OPEN and live.stop_order == stop
        if mode == "real":
            assert fake.position == 195 and fake.orders_[stop]["quantity"] == 195
            assert len(fake.placed) == 2
        await depth_tick(w, 111, bids=[(195, 111)], asks=[(195, 112)])
        assert live.trade.stop_reason == "protected" and live.trade.stop > live.trade.entry
        if mode == "real":
            assert fake.orders_[live.stop_order]["trigger_price"] == live.trade.stop
        await depth_tick(w, 108, bids=[(195, 108)], asks=[(195, 109)])
        assert live.trade.end_reason == "protected" and live.held == fake.position == 0

    run(go())


@pytest.mark.parametrize("difference,expected", [("0", 195), ("-0.01", 130)])
def test_stretch_cash_boundary(tmp_path, difference, expected):
    total = D(100 * 195)
    cash = total + tb.side_charges("NFO", "BUY", total) + 50 + D(difference)
    w = World(tmp_path, rules=STRETCH, wallet=cash)
    assert run(stretch_call(w, [(195, 98)])).bought_qty == expected


@pytest.mark.parametrize("bid,miss_close", [(106, False), (106, True), (96, False)])
def test_stretch_unused_seed_then_surplus_and_loss_carry(tmp_path, bid, miss_close):
    w = World(tmp_path, rules=STRETCH, wallet=D(25000))
    w.store.put("paper_base", "15000.00")
    w.store.put("paper_wallet", "15000")
    w.trader = w.make()
    assert w.trader.wallet() == 25000

    async def go():
        live = await stretch_call(w, [(195, 98)])
        w.now = T0.replace(hour=15, minute=15)
        await depth_tick(w, bid, bids=[(195, bid)], asks=[(195, bid + 1)], secs=0)
        assert live.sold_qty == 195
        assert w.trader.wallet() == 25000 + live.net
        if not miss_close:
            await w.clock(20 * 60)
            assert w.trader.wallet() == 25000 + min(0, live.net)
        w.now += timedelta(days=1)
        for _ in range(2):
            w.trader = w.make()
            w.trader.ensure_day(w.now.date())
            assert w.trader.wallet() == 25000 + min(0, live.net)
            assert D(w.store.get("paper_aside") or 0) == max(0, live.net)
        w.store.put("paper_base", "15000")
        assert w.make().wallet() == 15000 + min(0, live.net)  # used ledger stays intact
    run(go())
