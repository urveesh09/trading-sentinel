"""[ON-AUCTION 2026-12-08] The opening auction of held names and the exit at auction capacity."""
import sqlite3

import pytest

import edge_overnight_paper as eop
from penny_risk import calc_penny_costs
from tests.test_edge_overnight_paper import NEXT, TODAY, _Kite, _at, _cache, _quote, entry_quotes  # noqa: F401

@pytest.fixture(autouse=True)
def _older_shadows_on(monkeypatch):
    """Off in config since 2026-12-25 (penny_strategy); their code is still covered here."""
    from config import settings as live
    for name in ("EDGE_OVERNIGHT_SHADOWS_ENABLED", "EDGE_OVERNIGHT_V3_SHADOW_ENABLED",
                 "EDGE_OVERNIGHT_POSTCLOSE_PROBE_ENABLED"):
        monkeypatch.setattr(live, name, True)


def _auction_quote(open_price, volume, *, day=NEXT, trade="09:09:00", stamp="09:12:40"):
    return {"ohlc": {"open": open_price, "high": open_price, "low": open_price, "close": 20.0},
            "last_price": open_price, "volume": volume, "last_trade_time": f"{day.isoformat()} {trade}",
            "timestamp": f"{day.isoformat()} {stamp}", "depth": {"buy": [], "sell": []}}


def _exit_quote(bids):
    q = _quote(20.6, 20.8, 20.1, 20.3, 50000.0, NEXT)
    q["depth"]["buy"] = [{"price": p, "quantity": n, "orders": 1} for p, n in bids]
    return q


def test_capacity_exit_credits_the_open_only_inside_the_auction_share():
    ev = {"open_price": 20.6, "auction_volume": 10000.0, "reason": None}
    inside = eop.capacity_exit(ev, _exit_quote([(20.4, 10 ** 6)]), 1000)
    assert inside == (round(20.6 * 0.9995, 4), "auction")
    price, basis = eop.capacity_exit(ev, _exit_quote([(20.4, 500), (20.2, 10 ** 6)]), 2000)
    assert basis == "auction+bids"
    assert price == pytest.approx((1000 * 20.6 * 0.9995 + 500 * 20.4 + 500 * 20.2) / 2000, abs=1e-4)
    assert eop.capacity_exit(ev, _exit_quote([(20.4, 10)]), 2000) == (None, "bid_depth_short")
    assert eop.capacity_exit(None, _exit_quote([]), 10) == (None, "no_auction_evidence")
    assert eop.capacity_exit({**ev, "reason": "no_quote"}, None, 10) == (None, "auction_evidence_no_quote")
    assert eop.capacity_exit({**ev, "auction_volume": 5.0}, _exit_quote([(20.4, 100)]), 50)[1] == "bids"


@pytest.mark.asyncio
async def test_auction_evidence_is_read_once_inside_the_buffer(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    assert (await eop.record_auction_evidence(_Kite({}), cache, now=_at(NEXT, 9, 16))) == {"skipped": "outside_window"}
    kite = _Kite({"AAA": _auction_quote(20.6, 40000.0)})
    summary = await eop.record_auction_evidence(kite, cache, now=_at(NEXT, 9, 13))
    assert (summary["names"], summary["usable"]) == (1, 1)
    again = await eop.record_auction_evidence(kite, cache, now=_at(NEXT, 9, 14))
    assert again["repeat"] is True and len(kite.calls) == 1
    with sqlite3.connect(eop.overnight_db_path(cache)) as conn:
        assert conn.execute("SELECT ticker, open_price, auction_volume, reason FROM "
                            "edge_overnight_auction_evidence").fetchall() == [("AAA", 20.6, 40000.0, None)]


@pytest.mark.asyncio
async def test_a_packet_without_a_match_trade_is_kept_with_its_reason(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    stale = _auction_quote(20.6, 40000.0, trade="09:05:00")             # before order entry closed
    summary = await eop.record_auction_evidence(_Kite({"AAA": stale}), cache, now=_at(NEXT, 9, 13))
    assert summary["usable"] == 0
    with sqlite3.connect(eop.overnight_db_path(cache)) as conn:
        assert conn.execute("SELECT reason FROM edge_overnight_auction_evidence").fetchone()[0] \
            == "no_supported_session_trade"


@pytest.mark.asyncio
async def test_the_sale_is_booked_at_what_the_auction_and_the_bids_took(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    entry = await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    shares, entry_price = entry["opened"][0]["shares"], entry["opened"][0]["entry_price"]
    volume = 10.0 * shares / 2                                            # capacity = half the position
    await eop.record_auction_evidence(_Kite({"AAA": _auction_quote(20.6, volume)}), cache, now=_at(NEXT, 9, 13))
    exit_quote = _exit_quote([(20.3, 10 ** 6)])
    summary = await eop.run_overnight_exit(_Kite({"AAA": exit_quote}), cache, now=_at(NEXT, 9, 17))
    trade = summary["closed"][0]
    half = int(eop.AUCTION_EXIT_SHARE * volume)
    cap_price = round((half * 20.6 * 0.9995 + (shares - half) * 20.3) / shares, 4)
    assert (trade["capacity_basis"], trade["capacity_exit_price"]) == ("auction+bids", cap_price)
    want = (cap_price - entry_price) * shares - calc_penny_costs(entry_price, cap_price, shares, False)
    at_open = round(20.6 * 0.9995, 4)
    old = (at_open - entry_price) * shares - calc_penny_costs(entry_price, at_open, shares, False)
    assert trade["exit_price"] == cap_price and trade["net_pnl"] == pytest.approx(want, abs=1e-3)
    with sqlite3.connect(eop.overnight_db_path(cache)) as conn:
        row = conn.execute("SELECT auction_volume, capacity_basis, net_pnl, capacity_exit_net, open_exit_net FROM "
                           "edge_overnight_paper_trades").fetchone()
        shadow = conn.execute("SELECT COUNT(*) FROM edge_overnight_shadow_trades WHERE status='CLOSED' "
                              "AND open_exit_net > net_pnl").fetchone()[0]
    assert row[:2] == (volume, "auction+bids") and row[2:] == pytest.approx((want, want, old), abs=1e-3)
    assert shadow >= 1                                                   # shadows are booked the same way
    assert "0 of 1 fully sold in the opening auction, the rest to the buyers after it" \
        in eop.format_exit_telegram(summary)
    assert summary["book"]["realized_pnl"] == pytest.approx(want, abs=1e-3)


@pytest.mark.asyncio
async def test_too_few_buyers_leaves_it_held_until_they_come(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    entry = await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    shares = entry["opened"][0]["shares"]
    volume = 10.0 * shares / 2                                            # capacity = half the position
    await eop.record_auction_evidence(_Kite({"AAA": _auction_quote(20.6, volume)}), cache, now=_at(NEXT, 9, 13))
    first = await eop.run_overnight_exit(_Kite({"AAA": _exit_quote([(20.3, 5)])}), cache, now=_at(NEXT, 9, 17))
    assert first["closed"] == [] and first["waiting"][0]["reason"] == "bid_depth_short"
    assert "AAA (too few buyers)" in eop.format_exit_telegram(first)
    late = await eop.retry_waiting_exits(_Kite({"AAA": _exit_quote([(20.1, 10 ** 6)])}), cache, now=_at(NEXT, 11, 0))
    half = int(eop.AUCTION_EXIT_SHARE * volume)                           # sold at the open; the rest at 11:00
    assert late["closed"][0]["exit_price"] == round((half * 20.6 * 0.9995 + (shares - half) * 20.1) / shares, 4)
    assert (late["closed"][0]["reason"], late["closed"][0]["capacity_basis"]) == ("OPEN_RETRY", "auction+bids")
    with sqlite3.connect(eop.overnight_db_path(cache)) as conn:          # the shadows waited and sold too
        assert {r[0] for r in conn.execute("SELECT status FROM edge_overnight_shadow_trades")} == {"CLOSED"}


@pytest.mark.asyncio
async def test_without_evidence_the_exit_says_so(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    summary = await eop.run_overnight_exit(_Kite({"AAA": _exit_quote([(20.3, 10 ** 6)])}), cache,
                                           now=_at(NEXT, 9, 17))
    assert summary["closed"][0]["capacity_basis"] == "bids:no_auction_evidence"
    assert summary["closed"][0]["exit_price"] == 20.3                    # the buyers on display, not the open
    assert "the 09:13 auction reading is missing" in eop.format_exit_telegram(summary)


@pytest.mark.asyncio
async def test_a_refused_packet_is_not_counted_as_measured(tmp_path, entry_quotes):
    cache = _cache(tmp_path)
    await eop.run_overnight_entry(_Kite(entry_quotes), cache, now=_at(TODAY, 15, 20))
    await eop.record_auction_evidence(_Kite({"AAA": _auction_quote(20.6, 40000.0, trade="09:05:00")}), cache,
                                      now=_at(NEXT, 9, 13))
    summary = await eop.run_overnight_exit(_Kite({"AAA": _exit_quote([(20.3, 10 ** 6)])}), cache,
                                           now=_at(NEXT, 9, 17))
    trade = summary["closed"][0]
    assert "auction_volume" not in trade
    assert trade["capacity_basis"] == "bids:auction_evidence_no_supported_session_trade"
    assert trade["exit_price"] == 20.3 and "auction reading is missing" in eop.format_exit_telegram(summary)


def test_no_auction_reading_and_too_few_buyers_is_no_sale():
    assert eop.paper_sale(None, _exit_quote([(20.3, 10)]), 50) == (None, "bid_depth_short")
    assert eop.paper_sale(None, _exit_quote([(20.3, 10), (20.1, 40)]), 50) == (20.14, "bids:no_auction_evidence")
