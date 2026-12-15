"""[PX01 2026-12-15] The profit lock: one SELL message once an option the partner holds has risen 8% from the buy and
given back 30% of the rise. Messages only."""
import aiosqlite
import pytest

import partner_profit_lock as ppl
import partner_watch as pw
from config import settings


# --- the rule ---------------------------------------------------------------------------------------------------------

def test_peak_follows_the_best_bid_and_ignores_missing_ones():
    lock = ppl.update(None, 75.0)
    for bid in (78.0, None, 0.0, 77.0, 85.0, 80.0):
        lock = ppl.update(lock, bid)
    assert lock.peak == 85.0 and not lock.told
    assert ppl.update(None, None) is None


def test_armed_only_after_an_8_percent_rise():
    lock = ppl.update(None, 80.9)
    assert not ppl.armed(lock, 75.0)                     # 75 x 1.08 = 81
    ppl.update(lock, 81.0)
    assert ppl.armed(lock, 75.0)


def test_sell_is_due_at_30_percent_of_the_rise_given_back_and_told_once():
    lock = ppl.update(ppl.update(None, 75.0), 85.0)      # rose 10 from 75
    assert ppl.sell_line(75.0, 85.0) == pytest.approx(82.0)
    assert not ppl.due(lock, 75.0, 82.05)
    assert ppl.due(lock, 75.0, 82.0)
    lock.told = True
    assert not ppl.due(lock, 75.0, 80.0)


def test_a_trade_that_never_rose_enough_gets_no_sell():
    lock = ppl.update(None, 75.0)
    for bid in (79.0, 80.5, 70.0, 60.0):
        ppl.update(lock, bid)
        assert not ppl.due(lock, 75.0, bid)


def test_text_leads_with_the_action_and_carries_the_numbers():
    text = ppl.text("NIFTY 25600 CE", 65, 276.5, 413.5, 372.0, 6000.4)
    first, second = text.split("\n")
    assert first.startswith("🔔 Sell now: NIFTY 25600 CE rose to ₹413.5 (+50% on your ₹276.5)")
    assert "given back 30% of the rise: bid ₹372 on 65" in first and "keeps about +₹6,000 with charges" in first
    assert "9 of 13 days" in second and "Your call." in second


# --- end to end in the watch ------------------------------------------------------------------------------------------

from tests.test_partner_broker_sync import kite, partner_app  # noqa: E402,F401
from tests.test_partner_watch import D, SYMBOL, _login, _market, _o, watch  # noqa: E402,F401


async def _tick(at, market):
    await pw.watch_tick(at, market=market)
    if pw._state.lock_task is not None:
        await pw._state.lock_task


def _locks(sent):
    return [m for m in sent if m["text"].startswith("🔔 Sell now")]


@pytest.mark.asyncio
async def test_watch_tells_sell_once_after_a_rise_and_a_giveback(watch, kite, monkeypatch):
    """A 22300 PE bought at ₹75: the bid climbs to ₹85 (armed past ₹81), falls to ₹83 (not yet), then ₹82 (the line):
    one SELL, with the result at the bid; a further fall tells nothing more."""
    monkeypatch.setattr(settings, "PARTNER_WATCH_PROFIT_LOCK_ENABLED", True)
    await _login()
    market = _market(D(10, 0))
    await _tick(D(9, 59, 55), market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=75.0)]
    for i, bid in enumerate((76.0, 80.0, 85.0, 83.0)):
        market.quotes[SYMBOL] = {"bid": bid, "ask": bid + 0.1, "ltp": bid}
        await _tick(D(10, 0, 5 + 5 * i), market)
    assert _locks(watch) == []
    market.quotes[SYMBOL] = {"bid": 82.0, "ask": 82.1, "ltp": 82.0}
    await _tick(D(10, 0, 30), market)
    await _tick(D(10, 0, 35), market)                    # the outbox sends it
    locks = _locks(watch)
    assert len(locks) == 1 and watch[-1]["kind"] == "watch_lock"
    assert "NIFTY 22300 PE rose to ₹85 (+13% on your ₹75)" in locks[0]["text"] and "bid ₹82 on 65" in locks[0]["text"]
    market.quotes[SYMBOL] = {"bid": 79.0, "ask": 79.1, "ltp": 79.0}
    await _tick(D(10, 0, 40), market)
    await _tick(D(10, 0, 45), market)
    assert len(_locks(watch)) == 1
    async with aiosqlite.connect(settings.DB_PATH) as db:
        row = await (await db.execute("SELECT kind, context FROM partner_watch_messages WHERE kind='LOCK'")).fetchone()
    assert row is not None and '"peak": 85.0' in row[1] and '"line": 82.0' in row[1]


@pytest.mark.asyncio
async def test_no_sell_when_the_rise_never_reached_8_percent_or_the_lock_is_off(watch, kite, monkeypatch):
    monkeypatch.setattr(settings, "PARTNER_WATCH_PROFIT_LOCK_ENABLED", True)
    await _login()
    market = _market(D(10, 0))
    await _tick(D(9, 59, 55), market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=75.0)]
    for i, bid in enumerate((78.0, 80.5, 74.0, 70.0)):
        market.quotes[SYMBOL] = {"bid": bid, "ask": bid + 0.1, "ltp": bid}
        await _tick(D(10, 0, 5 + 5 * i), market)
    assert _locks(watch) == []
    monkeypatch.setattr(settings, "PARTNER_WATCH_PROFIT_LOCK_ENABLED", False)
    for i, bid in enumerate((90.0, 80.0)):
        market.quotes[SYMBOL] = {"bid": bid, "ask": bid + 0.1, "ltp": bid}
        await _tick(D(10, 1, 5 + 5 * i), market)
    assert _locks(watch) == []


@pytest.mark.asyncio
async def test_after_a_restart_the_peak_comes_back_from_the_looks(watch, kite, monkeypatch):
    """The in-memory peak is lost on a restart; the looks kept it, so a giveback after the restart is still told."""
    monkeypatch.setattr(settings, "PARTNER_WATCH_PROFIT_LOCK_ENABLED", True)
    await _login()
    market = _market(D(10, 0))
    await _tick(D(9, 59, 55), market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=75.0)]
    market.quotes[SYMBOL] = {"bid": 76.0, "ask": 76.1, "ltp": 76.0}
    await _tick(D(10, 0, 5), market)
    async with aiosqlite.connect(settings.DB_PATH) as db:
        await db.execute("INSERT INTO partner_watch_looks(position_key,at,session_date,bid,ask,ltp) VALUES(?,?,?,?,?,?)",
                         ("101", D(10, 2).isoformat(), "2026-10-23", 90.0, 90.1, 90.0))
        await db.commit()
    pw._state.locks.clear()                              # what a restart loses
    market.quotes[SYMBOL] = {"bid": 85.0, "ask": 85.1, "ltp": 85.0}  # 90 - 0.3 x 15 = 85.5: due
    await _tick(D(10, 3, 0), market)
    await _tick(D(10, 3, 5), market)
    locks = _locks(watch)
    assert len(locks) == 1 and "rose to ₹90" in locks[0]["text"]
