"""Real orders take seconds. The price feed, the other trades and the day's rules must not notice
(22 Dec 2026): the feed never waits, one buy at a time, decided on the price and the day's result of
the moment it is sent, and only units offered inside the limit count."""
import asyncio
import random
import struct
import time

import httpx
import pytest

import teacher_broker as tb
import teacher_kite as tk
import teacher_trader as tr
from teacher_trade import CANCELLED, CLOSED, OPEN, WAITING, BUYING, Quote, TradeRules, offered
from tests.test_teacher_trader import (CALL, CALL2, D, SMARTER, STRETCH, SYM, T0, TOKEN, TOKEN2,  # noqa: F401
                                       FakeKite, World, _kb, _never_more_sell_orders_than_held, _outside_sell, _reset_timers,
                                       _working_stops,
                                       contract, depth_tick, run, stretch_call, timedelta)

GAP = 0.15                                    # the second between the two account reads, shortened


class SlowKite(FakeKite):
    """Every answer takes a moment, and positions are kept per option."""
    lag = 0.003

    def __init__(self, cash=100000.0):
        super().__init__(cash)
        self.reads, self.modified, self.ask = [], [], {}

    async def place(self, **kw):
        await asyncio.sleep(self.lag)
        return await super().place(**kw)

    async def modify(self, oid, price, trigger_price=None, order_type="SL", quantity=None):
        await asyncio.sleep(self.lag)
        self.modified.append(trigger_price)
        await super().modify(oid, price, trigger_price, order_type, quantity)

    async def orders(self):
        self.reads.append(time.monotonic())
        await asyncio.sleep(self.lag)
        return await super().orders()

    async def positions(self):
        await asyncio.sleep(self.lag)
        net = {}
        for t in self.trades_:
            row = net.setdefault(t["tradingsymbol"], {"tradingsymbol": t["tradingsymbol"], "exchange": "NFO",
                                                      "product": "MIS", "quantity": 0, "average_price": 96.0})
            row["quantity"] += t["quantity"] * (1 if t["transaction_type"] == "BUY" else -1)
        return {"net": list(net.values())}

    def buys(self):
        return [o for o in self.placed if o["side"] == "BUY"]


def slow(fake, **kw):
    return tb.KiteBroker(fake, tb.RealSettings(read_gap_sec=GAP, buy_wait_sec=.1, sell_wait_sec=.1, poll_sec=.01, **kw),
                         log=lambda m: None)


def world(tmp_path, fake, rules=TradeRules(), **kw):
    w = World(tmp_path, mode="real", broker=slow(fake), rules=rules, **kw)
    w.trader.oi_signal = lambda *_: 0
    return w


async def price(w, ltp, bid=None, ask=None, token=TOKEN, secs=0):
    """One price as the feed delivers it: nothing is waited for."""
    w.now = w.now + timedelta(seconds=secs)
    q = Quote(w.now, D(str(ltp)), D(str(bid if bid is not None else ltp)), D(str(ask if ask is not None else ltp)))
    w.feed.latest[token] = q
    await w.trader.on_tick(token, q)


async def quiet(w):
    while any(lv.worker for lv in w.trader.live.values()):
        await asyncio.sleep(.002)


# ============================================================================= the feed never waits
def test_the_feed_hands_out_prices_while_a_buy_is_checked(tmp_path):
    """The released code froze every other option for the whole buy and stamped the queue as new."""
    fake = SlowKite()
    w = world(tmp_path, fake)
    feed = w.trader.feed = tk.TickFeed("", lambda: "", w.trader.on_tick, clock=lambda: w.now)

    def packet(tok, px):
        b = bytearray(184)
        for i, v in ((0, tok), (4, px), (64, 650), (68, px), (124, 650), (128, px)):
            struct.pack_into(">I", b, i, v)
        return b"\x00\x01" + struct.pack(">H", len(b)) + b

    async def go():
        w.post(1, CALL)
        w.post(2, CALL2)
        await w.poll()
        await feed.handle(packet(TOKEN2, 9600))
        await quiet(w)
        two = w.live(2)
        assert two.trade.state == OPEN and two.stop_order
        began = time.monotonic()
        await feed.handle(packet(TOKEN, 9600))                      # the first call starts its buy ...
        await asyncio.sleep(.02)
        assert w.live(1).trade.state == BUYING
        w.now += timedelta(seconds=1)
        await feed.handle(packet(TOKEN2, 7900))                     # ... the other falls through its stop
        assert time.monotonic() - began < GAP and feed.latest[TOKEN2].ltp == 79
        while two.trade.state != CLOSED:
            await asyncio.sleep(.002)
        assert time.monotonic() - began < GAP and w.live(1).trade.state == BUYING
        await quiet(w)
    run(go())
    assert w.live(1).trade.state != BUYING


def test_prices_during_its_own_orders_count_once_it_holds(tmp_path):
    """Nothing from before the fill moves the stop; every later price does, and Zerodha's stop order
    goes straight to the last level."""
    fake = SlowKite()
    w = world(tmp_path, fake, rules=SMARTER)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 97, 96.5, 97)
        await asyncio.sleep(.02)
        await price(w, 109, 109, 109.1, secs=1)                     # while the account is checked
        live = w.live()
        w.now += timedelta(seconds=1)
        await price(w, 97, 96.5, 97)                                # back in the band before the order
        while live.trade.state != OPEN:
            await asyncio.sleep(.001)
        assert live.trade.peak == live.trade.entry == 98            # 109 was not ours
        for px in (108, 108.5, 109, 109.5, 109.2):                  # the stop order is still being placed
            await price(w, px, px, px + .1, secs=1)
        await quiet(w)
        assert live.trade.peak == D("109.5") and live.trade.stop == D("108.3")
        assert fake.modified == [D("108.3")] and _working_stops(fake)[0]["trigger_price"] == D("108.3")
        await price(w, 108.2, 108.2, 108.3, secs=1)
        await price(w, 112, 112, 112.1)                             # already back up: the stop was hit all the same
        await quiet(w)
        assert live.trade.state == CLOSED and live.trade.end_reason == "protected"
    run(go())
    assert fake.position == 0 and not _working_stops(fake)


@pytest.mark.parametrize("seed", range(12))
def test_a_burst_of_prices_ends_as_on_paper(tmp_path, seed):
    """The queue makes the decisions paper makes on the same prices, whatever the grouping."""
    rnd = random.Random(seed)
    rules = TradeRules(strategy="gsafe_smarter", t1_lock=bool(seed % 2))
    fake = SlowKite()
    (tmp_path / "p").mkdir(), (tmp_path / "r").mkdir()
    r = world(tmp_path / "r", fake, rules=rules)
    p = World(tmp_path / "p", rules=rules)
    p.trader.oi_signal = lambda *_: 0
    px, path = 98.0, []
    for _ in range(150):
        px = max(60.0, round(px + rnd.choice([-1.5, -.6, -.2, .2, .6, 1.6]), 2))
        path.append(px)

    async def go():
        for w in (r, p):
            w.post(1, CALL)
            await w.poll()
        await r.tick(98, bid=97.5, ask=98)                          # the fake fills at 98, paper at the ask
        await p.tick(98, bid=97.5, ask=98)
        assert r.live().trade.entry == p.live().trade.entry == 98
        i = 0
        while i < len(path):
            n = rnd.randint(1, 30)
            for x in path[i:i + n]:
                await price(r, x, x, x + .1, secs=1)
                await p.tick(x, bid=x, ask=x + .1)
            i += n
            if rnd.random() < .5:
                await asyncio.sleep(rnd.random() * .02)
        await quiet(r)
    run(go())
    a, b = r.live().trade, p.live().trade
    assert (a.state, a.end_reason, a.stop, a.peak, a.targets_hit) == (b.state, b.end_reason, b.stop, b.peak, b.targets_hit)
    assert fake.position == r.live().held


# ============================================================================= one buy at a time
@pytest.mark.parametrize("cash,bought", [(100000, 2), (7000, 1)])
def test_two_calls_at_once_never_spend_the_same_cash(tmp_path, cash, bought):
    fake = SlowKite(cash)
    w = world(tmp_path, fake)
    busy = []
    place = fake.place

    async def watched(**kw):
        busy.append(w.trader.buying)
        return await place(**kw)

    fake.place = watched

    async def go():
        w.post(1, CALL)
        w.post(2, CALL2)
        await w.poll()
        for _ in range(60):
            for tok in (TOKEN, TOKEN2):
                await price(w, 97, 96.5, 97, token=tok)
            await asyncio.sleep(.02)
        await quiet(w)
    run(go())
    assert len(fake.buys()) == bought and w.trader.buying is None
    assert sum(lv.trade.state == OPEN for lv in w.trader.live.values()) == bought
    if bought == 1:
        assert [lv.trade.end_reason for lv in w.trader.live.values()].count("not_enough_money") == 1


def test_the_day_lock_reached_during_the_checks_stops_the_buy(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake, rules=TradeRules(max_day_loss=D(500)))

    async def go():
        w.post(1, CALL)
        w.post(2, CALL2)
        await w.poll()
        await price(w, 96, token=TOKEN2)
        await quiet(w)
        await price(w, 96)
        await asyncio.sleep(.02)
        assert w.live(1).trade.state == BUYING
        await price(w, 79, token=TOKEN2, secs=1)                    # a loss of over 500 is booked meanwhile
        await quiet(w)
        await price(w, 96)
        await quiet(w)
    run(go())
    assert w.live(2).trade.state == CLOSED and w.trader.book.stopped_for_the_day
    assert w.live(1).trade.state == CANCELLED and w.live(1).trade.end_reason == "day_loss_limit"
    assert len(fake.buys()) == 1


def test_a_loss_booked_during_the_checks_is_seen_by_the_size_rule(tmp_path):
    """After a loss the next trade is one lot, also when the loss lands while the buy is checked."""
    fake = SlowKite()
    w = world(tmp_path, fake, rules=STRETCH)

    async def go():
        live = None

        async def lose(_):
            if not w.trader.book.last_loss:
                w.trader.book.last_loss = True
        fake.during_funds = lose
        live = await stretch_call(w, [(195, 98)])
        assert live.trade.state == WAITING and not fake.buys()
        await depth_tick(w, 98, bids=[(195, 97)], asks=[(195, 98)])
        assert live.held == 65 and live.buy_attempts == 1
    run(go())


def test_an_exit_asked_for_during_the_checks_means_no_buy(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 96)
        await asyncio.sleep(.02)
        await w.trader.exit_trade(w.live().call_id, "teacher_cancel")
        await quiet(w)
        await w.clock(1)
    run(go())
    assert w.live().trade.state == CANCELLED and w.live().trade.end_reason == "teacher_cancel" and not fake.placed


@pytest.mark.parametrize("ltp,ask,end", [(108.9, 109, WAITING), (90, 90.5, WAITING), (79, 79.5, CANCELLED)])
def test_the_price_of_the_moment_decides(tmp_path, ltp, ask, end):
    """The price left the band during the checks: no order and no attempt used. Back in it: bought."""
    fake = SlowKite()
    w = world(tmp_path, fake)
    w.trader.rules = w.rules

    async def go():
        w.post(1, CALL)
        await w.poll()
        live = w.live()
        live.trade.rules = SMARTER                                  # (waits above the band, as in production)
        await price(w, 96)
        await asyncio.sleep(.02)
        await price(w, ltp, ltp, ask, secs=1)
        await quiet(w)
        assert not fake.placed and live.buy_attempts == 0 and live.trade.state == end
        await price(w, 97, 96.5, 97, secs=1)
        await quiet(w)
        assert len(fake.buys()) == (end == WAITING)
    run(go())


def test_an_old_price_never_buys(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake)

    async def later(_):
        w.now += timedelta(seconds=31)
    fake.during_funds = later

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 96)
        await quiet(w)
        assert not fake.placed and w.live().trade.state == WAITING
    run(go())


# ============================================================================= the two account reads
def reads_of(early_age=None, early="free", now_held=False):
    """(taken, reads made, seconds slept) of holds_other with a routine read of this age."""
    async def go():
        fake, slept = FakeKite(), []

        async def nap(s):
            slept.append(s)
        kb = tb.KiteBroker(fake, sleep=nap, log=lambda m: None)
        clock = [100.0]
        kb.mono = lambda: clock[0]
        buy = {"order_id": "H1", "tag": None, "transaction_type": "BUY", "order_type": "LIMIT", "tradingsymbol": SYM,
               "exchange": "NFO", "product": "MIS", "quantity": 65, "price": 96.0, "status": "OPEN", "filled_quantity": 0,
               "average_price": 0, "pending_quantity": 65, "order_timestamp": "2026-12-21 09:15:01",
               "exchange_update_timestamp": "2026-12-21 09:15:01"}
        if early_age is not None:
            if early == "taken":
                fake.orders_["H1"] = buy
            snap = await kb.snapshot(check=True)
            kb.note_read((None, snap[1]) if early == "unreadable" else snap, clock[0])
            if early == "taken":
                buy["status"] = "CANCELLED"
            if early == "stale":
                kb._note({"order_id": "Z9", "status": "OPEN", "tradingsymbol": SYM, "transaction_type": "BUY"})
            clock[0] += early_age
        if now_held:
            fake.orders_["H1"] = buy
        n = [0]
        snap0 = kb.snapshot

        async def counted(check=False):
            n[0] += 1
            return await snap0(check)
        kb.snapshot = counted
        try:
            got = await kb.holds_other(contract())
        except tb.BrokerError:
            got = "refused"
        return got, n[0], [round(s, 3) for s in slept]
    return run(go())


def test_the_routine_read_is_the_first_of_the_two():
    assert reads_of() == (False, 2, [1.0])                          # none: as before
    assert reads_of(5) == (False, 1, [])                            # recent: no waiting
    assert reads_of(0.25) == (False, 1, [0.75])                     # still a whole second between them
    assert reads_of(10.5) == (False, 2, [1.0])                      # too old


def test_a_doubtful_routine_read_is_never_used():
    assert reads_of(5, "taken") == (False, 2, [1.0])                # it was taken then: two new reads decide
    assert reads_of(5, "unreadable") == (False, 2, [1.0])
    assert reads_of(5, "stale")[0] == "refused"                     # an order seen since is missing from the list


def test_the_last_read_always_decides():
    assert reads_of(5, now_held=True) == (True, 1, [])
    assert reads_of(now_held=True) == (True, 1, [])


def test_the_routine_read_runs_before_the_first_call(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake)

    async def go():
        t = w.trader
        for hour, minute, segments, want in ((9, 10, tr.OPTIONS, 0), (10, 0, frozenset(), 0), (10, 0, tr.OPTIONS, 1),
                                             (15, 1, tr.OPTIONS, 1)):
            w.now, t.entry_segments = T0.replace(hour=hour, minute=minute), segments
            t.last_stop_check = -100
            await t.clock_tick()
            assert len(fake.reads) == want
        t.entry_segments, w.now = tr.OPTIONS, T0
        w.post(1, CALL)
        await w.poll()
        await asyncio.sleep(GAP)                                    # the read is a gap old when the price comes
        began = time.monotonic()
        await price(w, 96)
        await quiet(w)
        assert w.live().held == 65 and time.monotonic() - began < GAP
    run(go())


# ============================================================================= units inside the limit
DEC9 = ((20, D("289.80")), (40, D("290.15")), (180, D("290.20")))


def test_only_units_inside_the_limit_count():
    q = Quote(T0, D("289.8"), D("289.5"), D("289.80"), asks=DEC9)
    assert [offered(q, D(x)) for x in ("289.75", "290", "290.15", "291")] == [0, 20, 60, 240]
    assert offered(Quote(T0, D(1), D(1), D(1)), D(5)) is None
    assert not tr.Trader._offers(q, 40, D(290)) and tr.Trader._offers(q, 20, D(290))   # their average is 289.975
    paper = tb.PaperBroker(lambda: D(25000))
    fill = run(paper.buy(contract(), 40, D(290), tr.sized(q, 40), "c", 1))
    assert (fill.qty, fill.price) == (20, D("289.80"))
    none = run(paper.buy(contract(), 40, D(289), tr.sized(q, 40), "c", 1))
    assert none.qty == 0


@pytest.mark.parametrize("mode", ["paper", "real"])
def test_two_lots_need_two_lots_inside_the_limit(tmp_path, mode):
    fake = FakeKite()
    w = World(tmp_path, mode=mode, rules=STRETCH, wallet=D(25000), broker=_kb(fake) if mode == "real" else None)
    live = run(stretch_call(w, [(65, 98), (130, 101)]))              # limit 100, the average of two is 99.50
    assert live.held == 65 and any("too little offered for 2 lots" in t for t in w.texts())


def test_the_size_follows_the_offers_of_the_moment(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake, rules=STRETCH)

    async def thinner(_):
        w.feed.latest[TOKEN] = Quote(w.now, D(98), D(97), D(98), bids=((195, D(97)),), asks=((130, D(98)),))
    fake.during_funds = thinner
    live = run(stretch_call(w, [(195, 98)]))
    assert live.held == 130 and fake.buys()[0]["quantity"] == 130


# ============================================================================= errors
def test_an_unexpected_error_after_the_order_is_recovered_without_a_second_buy(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake)
    cost = w.trader._cost

    def broken(*a):
        w.trader._cost = cost
        raise RuntimeError("bug")
    w.trader._cost = broken

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 96)
        await quiet(w)
        live = w.live()
        assert live.needs_recovery and not live.lock.locked() and w.trader.buying is None
        await price(w, 96)
        await quiet(w)
        live.next_retry = 0
        await w.clock(1)
        w.trader.last_stop_check = -100
        await w.clock(1)
        assert live.trade.state == OPEN and live.held == 65 and len(fake.buys()) == 1
        assert sum(o["quantity"] for o in _working_stops(fake)) == 65
        assert any("broke off" in t for t in w.texts())
    run(go())


def test_closing_the_session_waits_for_an_order_under_way(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 96)
        await asyncio.sleep(.02)
        await w.trader.settle_workers(5)
        assert w.live().held == 65 and _working_stops(fake) and w.live().worker is None
        await w.trader.settle_workers()
    run(go())


def test_a_cancelled_worker_leaves_a_recoverable_trade(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake)

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 96)
        await asyncio.sleep(.02)
        await w.trader.settle_workers(.01)
        live = w.live()
        assert live.needs_recovery and live.worker is None and w.trader.buying is None and not fake.placed
    run(go())


def test_too_many_requests_is_a_refusal_and_never_costs_the_stop():
    fail = tk.KiteRest._fail(httpx.Response(429, json={"error_type": "NetworkException", "message": "Too many requests"}))
    assert (fail.certainty, fail.status) == ("REJECTED", 429)
    lost = tk.KiteRest._fail(httpx.Response(503, json={"error_type": "NetworkException", "message": "x"}))
    assert lost.certainty == "AMBIGUOUS"

    async def go():
        fake = FakeKite()
        kb = _kb(fake)
        await kb.buy(contract(), 65, D(100), Quote(T0, D(96), None, D(96)), "c1", 1)
        oid = await kb.protect(contract(), 65, D(80), "c1", 1)

        async def busy(*a, **k):
            raise fail
        real, fake.modify = fake.modify, busy
        assert await kb.move_protect(contract(), 65, oid, D(90), "c1", 2) == oid
        assert [o["order_id"] for o in _working_stops(fake)] == [oid]
        fake.modify = real
        await kb.move_protect(contract(), 65, oid, D(90), "c1", 3)
        fake.reject_modify = True                                   # "nothing to change": it is there already
        assert await kb.move_protect(contract(), 65, oid, D(90), "c1", 4) == oid
        assert await kb.move_protect(contract(), 65, oid, D(91), "c1", 5) != oid
        assert [o["trigger_price"] for o in _working_stops(fake)] == [D(91)]
    run(go())


def test_the_owner_reads_why_zerodha_refused(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake)

    async def refuse(**kw):
        raise tk.KiteError("This strike is not allowed today", certainty="REJECTED")
    fake.place = refuse

    async def go():
        w.post(1, CALL)
        await w.poll()
        for _ in range(4):
            w.live().last_unfilled = -100
            await price(w, 96)
            await quiet(w)
    run(go())
    assert w.live().trade.end_reason == "buy_not_filled"
    assert any("This strike is not allowed today" in t for t in w.texts())


def test_the_runtime_gives_real_mode_the_feed_that_never_waits():
    import inspect
    src = inspect.getsource(tr.Runtime.ensure_session)
    assert 'self.trader.on_tick if self.s.mode == "real" else self.trader.on_quote' in src


def test_requests_stay_under_zerodhas_limit_and_a_refused_one_is_sent_again():
    hits, refuse = [], [2]

    def answer(request):
        hits.append((time.monotonic(), request.method))
        if request.method == "POST" and refuse[0]:
            refuse[0] -= 1
            return httpx.Response(429, json={"error_type": "NetworkException", "message": "Too many requests"})
        return httpx.Response(200, json={"data": {"order_id": "7"} if request.method == "POST" else []})

    async def go():
        http = httpx.AsyncClient(base_url="https://kite.invalid", transport=httpx.MockTransport(answer))
        rest = tk.KiteRest(tk.KiteConfig("k", "t"), read_http=http, order_http=http)
        buy = dict(exchange="NFO", tradingsymbol=SYM, side="BUY", quantity=65, order_type="LIMIT", price=D(100))
        got = await asyncio.gather(rest.place(**buy), *(rest.orders() for _ in range(20)))
        assert got[0] == "7" and sum(m == "POST" for _, m in hits) == 3
        reads = [t for t, m in hits if m == "GET"]
        assert len(reads) == 20 and all(b - a > 1 for a, b in zip(reads, reads[8:]))
        refuse[0] = 9
        with pytest.raises(tk.KiteError) as exc:                    # still refused: given up, surely no order
            await rest.place(**buy)
        assert exc.value.certainty == "REJECTED" and refuse[0] == 6
        await rest.close()
    run(go())


def test_a_second_kite_login_in_the_day_is_taken_over(tmp_path, monkeypatch):
    """The first login's token stops working: every buy and exit failed until a restart."""
    accepted, sent = ["old"], []

    def answer(request):
        sent.append(request.headers["Authorization"])
        if sent[-1] != f"token k:{accepted[0]}":
            return httpx.Response(403, json={"error_type": "TokenException", "message": "Incorrect access_token"})
        return httpx.Response(200, json={"data": []})

    async def go():
        monkeypatch.setattr(tr, "TRADER_DB", tmp_path / "t.db")
        monkeypatch.setattr(tr.Ledger, "max_event", lambda self: 0)
        r = tr.Runtime(tr.TraderSettings.from_env({"TE_MODE": "real"}.get), TradeRules())
        said, saved, looked = [], ["old"], []

        async def say(text, *a, **k):
            said.append(text)

        async def alert(key, text, **k):
            said.append(text)
        r.trader.say, r.trader.alert_once = say, alert

        def login(day):
            looked.append(day)
            return tk.KiteConfig("k", saved[0])
        monkeypatch.setattr(tr, "load_config", login)
        http = httpx.AsyncClient(base_url="https://kite.invalid", transport=httpx.MockTransport(answer))
        r.cfg = login(None)
        r.rest = tk.KiteRest(r.cfg, read_http=http, order_http=http)
        r.trader.feed = tk.TickFeed("k", lambda: r.cfg.access_token, r.trader.on_tick)
        r.trader.feed.connected = True
        r.session_day, looked[:] = T0.date(), []
        await r.rest.orders()
        await r.renew_login()
        assert not looked                                           # all well: Production is not asked
        accepted[0] = "new"
        with pytest.raises(tk.KiteError):
            await r.rest.orders()
        await r.renew_login()
        assert len(said) == 1 and "Log in to Kite again" in said[0]
        saved[0] = "new"
        await r.renew_login()
        assert len(looked) == 1                                     # not asked again within 15 s
        r.login_next = 0
        await r.renew_login()
        assert await r.rest.orders() == [] and not r.rest.denied and "access_token=new" in r.trader.feed._url()
        assert "newer Kite login" in said[-1]
        r.login_next, r.trader.feed.connected, saved[0] = 0, False, "newest"   # a feed that cannot connect
        await r.renew_login()
        assert r.cfg.access_token == "newest"
        await r.close_session()
    run(go())


def test_two_lots_become_one_when_the_offers_thin_out_during_the_checks(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake, rules=STRETCH)

    async def thinner(_):
        w.feed.latest[TOKEN] = Quote(w.now, D(98), D(97), D(98), bids=((195, D(97)),),
                                     asks=((65, D(98)), (130, D(101))))
    fake.during_funds = thinner
    live = run(stretch_call(w, [(130, 98), (65, 101)]))
    assert live.held == 65 and [o["quantity"] for o in fake.buys()] == [65]


def test_a_price_already_overtaken_does_not_start_a_buy(tmp_path):
    fake = SlowKite()
    w = world(tmp_path, fake, rules=SMARTER)
    asked = []
    funds = w.trader.broker.funds

    async def counted(c=None):
        asked.append(w.feed.latest[TOKEN].ltp)
        return await funds(c)
    w.trader.broker.funds = counted

    async def go():
        w.post(1, CALL)
        await w.poll()
        await price(w, 96)
        await price(w, 104)                                         # both before the worker's first look
        await quiet(w)
        assert not asked and w.live().trade.state == WAITING
        await price(w, 79)
        await price(w, 96)                                          # through the teacher's stop and back
        await quiet(w)
    run(go())
    assert w.live().trade.state == CANCELLED and not fake.placed and not asked


def test_a_given_up_buy_that_filled_and_was_sold_by_hand_counts_in_the_days_result(tmp_path):
    """Found by the random fault days: both showed up in one read, were counted, and never booked,
    so the loss was missing from the day's limit."""
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake), rules=TradeRules(max_day_loss=D(500)))

    async def go():
        w.post(1, CALL)
        await w.poll()
        fake.buy_fill, fake.ambiguous_next_place, fake.hide_orders = "none", True, 8
        await w.tick(96.8, bid=96.5, ask=97)
        live = w.live()
        assert live.needs_recovery
        fake.hide_orders = 10 ** 6
        for _ in range(4):
            _reset_timers(w)
            await w.clock(1)
        assert live.trade.state == CANCELLED and live.trade.end_reason == "buy_order_unclear"
        fake._fill(fake.orders_["O1"], 65, 98.0)                    # it fills after all ...
        await _outside_sell(fake, 65, 84.8)                         # ... and the owner sells it by hand
        fake.hide_orders = 0
        for _ in range(3):
            _reset_timers(w)
            await w.clock(1)
        assert live.trade.state == CLOSED and live.net is not None and live.net < -858
        assert w.trader.book.day_net == live.net and w.trader.book.stopped_for_the_day
        assert fake.position == 0 and not _working_stops(fake)
    run(go())
