"""[ON-LIQUID 2026-12-25] The one Penny shadow: the book's scan, only stocks that traded Rs 5 crore or more."""
import sqlite3
from types import SimpleNamespace

import pytest

import edge_overnight_paper as eop
from config import settings
from tests.test_edge_overnight_paper import NEXT, TODAY, _Kite, _at, _cache, _quote, match_auction

BUSY = 5e7 / 20.0                                  # shares that make exactly Rs 5 crore at Rs 20
NAMES = [f"N{i:02d}" for i in range(14)]


def _candidate(ticker, strength=1.0, kind="MO_strong"):
    from penny_edge_engine import SignalCandidate
    return SignalCandidate(ticker, TODAY.isoformat(), kind[:2], kind, strength, 20.0, 22.0, 19.0, 1, 0.02)


@pytest.fixture
def liquid(tmp_path, monkeypatch):
    """14 candidates. The book ranks ten deep; the busy stocks are N03, N11, N12 (weaker) and N13."""
    import penny_edge_engine as pee
    busy = {"N03": BUSY, "N11": 2 * BUSY, "N12": 2 * BUSY, "N13": 3 * BUSY}
    quotes = {t: _quote(20.0, 20.2, 19.8, 20.0, busy.get(t, BUSY - 1)) for t in NAMES}
    quotes["NIFTYBEES"] = _quote(20.0, 20.1, 19.9, 20.0, 100000.0)
    candidates = [_candidate(t, 0.6 if t == "N12" else 1.0) for t in NAMES]
    regime = pee.compute_regime(0.0, 0.5)

    def scan(**kw):
        return {"candidates": candidates, "regime": regime, "positions": pee.rank_and_pick(
            candidates, regime, kw["bankroll"], max_positions=kw["max_positions"], min_strength=kw["min_strength"])}

    monkeypatch.setattr("penny_edge_live.scan_today", scan)
    monkeypatch.setattr(eop, "universe_from_cache", lambda _db: NAMES)
    kite = _Kite(quotes)
    kite.instrument_cache = {t: i for i, t in enumerate([*NAMES, "NIFTYBEES"], 1)}
    return SimpleNamespace(cache=_cache(tmp_path), kite=kite, quotes=quotes, candidates=candidates)


def _shadow(cache):
    with sqlite3.connect(eop.overnight_db_path(cache)) as conn:
        return conn.execute("SELECT variant, ticker, shares, entry_price, status FROM edge_overnight_shadow_trades "
                            "ORDER BY rowid").fetchall()


@pytest.mark.asyncio
async def test_two_equal_halves_of_the_busy_stocks_in_the_scans_order(liquid):
    summary = await eop.run_overnight_entry(liquid.kite, liquid.cache, now=_at(TODAY, 15, 20))
    rows = _shadow(liquid.cache)
    assert [r[:2] for r in rows] == [("ON_LIQUID", "N03"), ("ON_LIQUID", "N11")]     # N11 is past the book's top ten
    for _v, _t, shares, price, _s in rows:
        assert settings.EDGE_OVERNIGHT_PAPER_BANKROLL / 2 - 100 < shares * price <= settings.EDGE_OVERNIGHT_PAPER_BANKROLL / 2
    shadow = summary["shadows"]["ON_LIQUID"]
    assert shadow["shortlist"] == ["N03", "N11", "N13", "N12"] and shadow["refused"] == []
    # One re-quote for both lists: the shadow puts no wait between the book's quotes and its decision.
    assert len(liquid.kite.calls) == 2 and liquid.kite.calls[1] == [*range(1, 11), 12, 13, 14]


@pytest.mark.asyncio
async def test_the_book_buys_the_same_with_and_without_the_shadow(liquid, tmp_path, monkeypatch):
    with_it = await eop.run_overnight_entry(liquid.kite, liquid.cache, now=_at(TODAY, 15, 20))
    monkeypatch.setattr(settings, "EDGE_OVERNIGHT_LIQUID_SHADOW_ENABLED", False)
    (tmp_path / "off").mkdir()
    off = _cache(tmp_path / "off")
    without = await eop.run_overnight_entry(liquid.kite, off, now=_at(TODAY, 15, 20))
    assert "shadows" not in without and _shadow(off) == []
    assert [o["ticker"] for o in with_it["opened"]] == NAMES[:3]
    assert {k: v for k, v in with_it.items() if k != "shadows"} == without


@pytest.mark.asyncio
async def test_a_failure_of_the_shadows_list_never_blocks_the_book(liquid, monkeypatch):
    def broken(*_a):
        raise ValueError("bad input")
    monkeypatch.setattr(eop, "liquid_picks", broken)
    summary = await eop.run_overnight_entry(liquid.kite, liquid.cache, now=_at(TODAY, 15, 20))
    assert [o["ticker"] for o in summary["opened"]] == NAMES[:3] and _shadow(liquid.cache) == []


@pytest.mark.asyncio
async def test_the_books_refusals_apply_and_the_next_busy_stock_takes_the_slot(liquid):
    liquid.quotes["N03"]["depth"]["sell"] = []                                      # locked: nobody sells
    liquid.quotes["N11"]["last_price"] = liquid.quotes["N11"]["ohlc"]["high"] = 20.6   # at the day's high after +3%
    summary = await eop.run_overnight_entry(liquid.kite, liquid.cache, now=_at(TODAY, 15, 20))
    assert [r[1] for r in _shadow(liquid.cache)] == ["N13", "N12"]
    assert summary["shadows"]["ON_LIQUID"]["refused"] == [{"ticker": "N03", "reason": "no_sellers"},
                                                          {"ticker": "N11", "reason": "at_day_high_after_rise"}]


@pytest.mark.asyncio
async def test_it_is_read_at_the_auction_sold_like_the_book_and_compared(liquid):
    await eop.run_overnight_entry(liquid.kite, liquid.cache, now=_at(TODAY, 15, 20))
    held = ("N00", "N01", "N02", "N03", "N11")
    receipt = await match_auction(liquid.cache, dict.fromkeys(held, 20.6))
    assert receipt["names"] == receipt["usable"] == 5                                # the shadow's names are read too
    liquid.kite.quotes = {t: _quote(20.6, 20.8, 20.1, 20.3, 50000.0, NEXT) for t in held}
    await eop.run_overnight_exit(liquid.kite, liquid.cache, now=_at(NEXT, 9, 17))
    with sqlite3.connect(eop.overnight_db_path(liquid.cache)) as conn:
        rows = conn.execute("SELECT status, exit_price, capacity_basis, net_pnl, open_exit_net, entry_basis "
                            "FROM edge_overnight_shadow_trades").fetchall()
    assert len(rows) == 2 and {r[:3] for r in rows} == {("CLOSED", round(20.6 * 0.9995, 4), "auction")}
    assert all(r[3] == r[4] and r[5] == "fill" for r in rows)
    report = eop.overnight_shadow_comparison(liquid.cache)
    mine = next(s for s in report["shadows"] if s["variant"] == eop.LIQUID_SHADOW)
    assert report["entering"] == [eop.LIQUID_SHADOW] and mine["closed"] == 2 and mine["config"]["min_value"] == 5e7
    assert mine["book_same_nights"]["closed"] == 3


@pytest.mark.asyncio
async def test_the_after_close_book_still_finishes_what_it_holds(tmp_path, monkeypatch):
    """Production runs its old arms until the next deploy, so it may hold legs when the switch goes off."""
    import penny_auction_forward as f
    cache = str(tmp_path / "cache.db")
    assert settings.PENNY_AUCTION_FORWARD_ENABLED is False
    assert await f.collect(_Kite({}), "MATCH", cache, now=_at(NEXT, 9, 12)) == {"status": "disabled"}
    with f.store(cache) as c:
        f.save(c, f.intent("OVERNIGHT_V2", "AAA", _at(TODAY, 15, 51), 20.0, 100, 2050.0)
               | {"status": "OPEN", "entry_price": 20.0, "modeled_quantity": 100})
    matched = {"ohlc": {"open": 20.6, "close": 20.0}, "last_price": 20.6, "volume": 50000,
               "last_trade_time": f"{NEXT} 09:09:00", "timestamp": f"{NEXT} 09:11:50"}
    for phase, minute in (("EXIT_INTENTS", 3), ("MATCH", 12)):
        assert (await f.collect(_Kite({"AAA": matched}), phase, cache, now=_at(NEXT, 9, minute)))["status"] == "observed"
    with f.store(cache) as c:
        assert [(r["status"], r["exit_price"]) for r in f.rows(c)] == [("CLOSED", pytest.approx(20.6 * 0.9995))]
    assert await f.collect(_Kite({}), "POST_BASE", cache, now=_at(NEXT, 15, 51)) == {"status": "disabled"}
