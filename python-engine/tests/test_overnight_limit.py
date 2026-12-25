"""[ON-LIMIT 2026-12-08] The ON_LIMIT shadow: a resting paper buy limit at the 15:20 LTP."""
import sqlite3
from datetime import timedelta

import pytest

import edge_overnight_paper as eop
from penny_risk import calc_penny_costs
from tests.test_edge_overnight_paper import match_auction
from tests.test_edge_overnight_paper import NEXT, TODAY, _Kite, _at, _cache, _quote, entry_quotes  # noqa: F401

@pytest.fixture(autouse=True)
def _older_shadows_on(monkeypatch):
    """Off in config since 2026-12-25 (penny_strategy); their code is still covered here."""
    from config import settings as live
    for name in ("EDGE_OVERNIGHT_SHADOWS_ENABLED", "EDGE_OVERNIGHT_V3_SHADOW_ENABLED",
                 "EDGE_OVERNIGHT_POSTCLOSE_PROBE_ENABLED"):
        monkeypatch.setattr(live, name, True)


def _poll_quote(ltp, *, ask, ask_qty, volume, at, traded_at=None, day=TODAY):
    stamp = lambda t: f"{day.isoformat()} {t.strftime('%H:%M:%S')}"          # noqa: E731
    return {"ohlc": {"open": 20.0, "high": 20.2, "low": 18.0, "close": 20.0}, "last_price": ltp, "volume": volume,
            "last_trade_time": stamp(traded_at or at), "timestamp": stamp(at),
            "depth": {"buy": [{"price": round(ltp - 0.05, 2), "quantity": 5000, "orders": 2}],
                      "sell": [{"price": ask, "quantity": ask_qty, "orders": 2}]}}


class _SeqKite(_Kite):
    """Each get_quote call answers from the next quote set."""
    def __init__(self, seq):
        super().__init__(seq[0])
        self.seq = list(seq)

    async def get_quote(self, tokens):
        self.quotes = self.seq.pop(0) if len(self.seq) > 1 else self.seq[0]
        return await super().get_quote(tokens)


class _Clock:
    def __init__(self, start):
        self.now = start

    def __call__(self):
        return self.now

    async def sleep(self, seconds):
        self.now += timedelta(seconds=seconds)


def _orders(cache):
    with sqlite3.connect(eop.overnight_db_path(cache)) as conn:
        return conn.execute("SELECT ticker, limit_price, shares, status, fill_basis, walked_price "
                            "FROM edge_overnight_limit_orders").fetchall()


def _limit_trades(cache):
    with sqlite3.connect(eop.overnight_db_path(cache)) as conn:
        return conn.execute("SELECT ticker, entry_price, shares, status, entry_basis FROM edge_overnight_shadow_trades "
                            "WHERE variant='ON_LIMIT'").fetchall()


@pytest.mark.asyncio
async def test_entry_rests_a_limit_at_the_ltp_with_the_books_size(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    summary = await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    book = summary["opened"][0]
    [(ticker, limit, shares, status, basis, walked)] = _orders(cache)
    assert (ticker, limit, shares, status, basis) == ("AAA", 20.0, book["shares"], "PENDING", None)
    assert walked == pytest.approx(book["entry_price"])                  # what the book paid, for comparison
    assert _limit_trades(cache) == []                                    # nothing opens before a proven fill
    assert summary["shadows"]["ON_LIMIT"]["pending_limits"][0]["limit_price"] == 20.0


@pytest.mark.asyncio
async def test_limit_fills_when_the_asks_come_down_to_it(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    shares = _orders(cache)[0][2]
    clock = _Clock(_at(TODAY, 15, 20) + timedelta(seconds=30))
    above = {"AAA": _poll_quote(20.02, ask=20.03, ask_qty=10 ** 6, volume=300500, at=clock.now.time())}
    at_limit = {"AAA": _poll_quote(20.0, ask=20.0, ask_qty=shares, volume=301000,
                                   at=(clock.now + timedelta(seconds=20)).time())}
    summary = await eop.work_limit_orders(_SeqKite([above, at_limit]), cache, clock=clock, sleep=clock.sleep)
    assert _orders(cache)[0][3:5] == ("FILLED", "ask_at_limit")
    assert _limit_trades(cache) == [("AAA", 20.0, shares, "OPEN", "limit_ltp")]
    assert summary["phase"] == "LIMIT" and "1 of 1 buy limits" in eop.format_limit_telegram(summary)
    again = await eop.work_limit_orders(_SeqKite([at_limit]), cache, clock=clock, sleep=clock.sleep)
    assert again == {"repeat": True}


@pytest.mark.asyncio
async def test_a_print_below_the_limit_needs_volume_after_placement(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    shares = _orders(cache)[0][2]
    clock = _Clock(_at(TODAY, 15, 21))
    thin = {"AAA": _poll_quote(19.95, ask=19.98, ask_qty=1, volume=300000 + shares, at=clock.now.time())}
    heavy = {"AAA": _poll_quote(19.95, ask=19.98, ask_qty=1, volume=300000 + 3 * shares,
                                at=(clock.now + timedelta(seconds=20)).time())}
    await eop.work_limit_orders(_SeqKite([thin, heavy]), cache, clock=clock, sleep=clock.sleep)
    assert _orders(cache)[0][3:5] == ("FILLED", "traded_through")


@pytest.mark.asyncio
async def test_unfilled_limits_expire_unbooked_at_the_deadline(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    clock = _Clock(_at(TODAY, 15, 28))

    class _Fresh(_Kite):
        async def get_quote(self, tokens):
            self.quotes = {"AAA": _poll_quote(20.05, ask=20.06, ask_qty=10 ** 6, volume=900000,
                                              at=clock.now.time())}
            return await super().get_quote(tokens)

    summary = await eop.work_limit_orders(_Fresh({}), cache, clock=clock, sleep=clock.sleep)
    assert _orders(cache)[0][3] == "EXPIRED" and _limit_trades(cache) == []
    assert summary["orders"][0]["status"] == "EXPIRED" and clock.now.time() > eop.LIMIT_DEADLINE


def test_a_stale_snapshot_never_fills():
    order = {"limit_price": 20.0, "shares": 100, "placed_ts": _at(TODAY, 15, 20).isoformat(), "placed_volume": 1.0}
    old = _poll_quote(19.0, ask=19.0, ask_qty=10 ** 6, volume=10 ** 6, at=_at(TODAY, 15, 20).time())
    assert eop.limit_fill(order, old, _at(TODAY, 15, 25)) is None
    before = _poll_quote(19.0, ask=19.0, ask_qty=10 ** 6, volume=10 ** 6, at=_at(TODAY, 15, 19, ).time())
    assert eop.limit_fill(order, before, _at(TODAY, 15, 20)) is None   # a snapshot older than the order
    fresh = _poll_quote(19.0, ask=19.0, ask_qty=10 ** 6, volume=10 ** 6, at=_at(TODAY, 15, 25).time())
    assert eop.limit_fill(order, fresh, _at(TODAY, 15, 25)) == "ask_at_limit"
    early = _poll_quote(19.9, ask=20.5, ask_qty=1, volume=10 ** 6, at=_at(TODAY, 15, 25).time(),
                        traded_at=_at(TODAY, 15, 19).time())
    assert eop.limit_fill({**order, "prev_ltp": 19.9, "prev_volume": 1.0}, early, _at(TODAY, 15, 25)) is None


@pytest.mark.asyncio
async def test_a_filled_limit_is_sold_next_morning_from_the_limit_price(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    shares = _orders(cache)[0][2]
    clock = _Clock(_at(TODAY, 15, 21))
    at_limit = {"AAA": _poll_quote(20.0, ask=20.0, ask_qty=shares, volume=301000, at=clock.now.time())}
    await eop.work_limit_orders(_SeqKite([at_limit]), cache, clock=clock, sleep=clock.sleep)
    await match_auction(cache, {"AAA": 20.6})
    await eop.run_overnight_exit(_Kite({"AAA": _quote(20.6, 20.8, 20.1, 20.3, 50000.0, NEXT)}), cache,
                                 now=_at(NEXT, 9, 17))
    with sqlite3.connect(eop.overnight_db_path(cache)) as conn:
        net, basis = conn.execute("SELECT net_pnl, entry_basis FROM edge_overnight_shadow_trades "
                                  "WHERE variant='ON_LIMIT'").fetchone()
    exit_price = round(20.6 * 0.9995, 4)
    assert basis == "limit_ltp"
    assert net == pytest.approx((exit_price - 20.0) * shares - calc_penny_costs(20.0, exit_price, shares, False),
                                abs=1e-3)


def test_one_print_below_the_limit_with_volume_traded_above_it_does_not_fill():
    order = {"limit_price": 20.0, "shares": 100, "placed_ts": _at(TODAY, 15, 20).isoformat(),
             "placed_volume": 1000.0, "prev_ltp": 20.05, "prev_volume": 1000.0}
    dip = _poll_quote(19.95, ask=20.1, ask_qty=1, volume=10 ** 6, at=_at(TODAY, 15, 22).time())
    assert eop.limit_fill(order, dip, _at(TODAY, 15, 22)) is None      # the previous poll stood above the limit
    held = {**order, "prev_ltp": 19.95, "prev_volume": 10 ** 6 - 150}
    assert eop.limit_fill(held, dip, _at(TODAY, 15, 22)) is None       # only 150 traded below: < 2 x 100
    assert eop.limit_fill({**held, "prev_volume": 10 ** 6 - 200}, dip, _at(TODAY, 15, 22)) == "traded_through"


@pytest.mark.asyncio
async def test_a_late_resume_expires_the_orders_and_records_the_receipt(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    clock = _Clock(_at(TODAY, 15, 45))
    summary = await eop.work_limit_orders(_Kite({}), cache, clock=clock, sleep=clock.sleep)
    assert summary["phase"] == "LIMIT" and _orders(cache)[0][3] == "EXPIRED"
    nxt = _Clock(_at(NEXT, 15, 20))
    with sqlite3.connect(eop.overnight_db_path(cache)) as conn:
        conn.execute("UPDATE edge_overnight_limit_orders SET status='PENDING'")
    await eop.work_limit_orders(_Kite({}), cache, clock=nxt, sleep=nxt.sleep)
    assert _orders(cache)[0][3] == "EXPIRED"                          # an earlier day's order never fills
