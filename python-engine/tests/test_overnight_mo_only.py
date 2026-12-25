"""[ON-MO 2026-12-08] The ON_MO_ONLY shadow: the book without mean-reversion picks."""
import sqlite3
from types import SimpleNamespace

import pytest

from config import settings

@pytest.fixture(autouse=True)
def _older_shadows_on(monkeypatch):
    """Off in config since 2026-12-25 (penny_strategy); their code is still covered here."""
    from config import settings as live
    for name in ("EDGE_OVERNIGHT_SHADOWS_ENABLED", "EDGE_OVERNIGHT_V3_SHADOW_ENABLED",
                 "EDGE_OVERNIGHT_POSTCLOSE_PROBE_ENABLED"):
        monkeypatch.setattr(live, name, True)


@pytest.mark.asyncio
async def test_mo_only_skips_mean_reversion_and_gives_its_slot_to_the_next_pick(tmp_path, monkeypatch):
    import edge_overnight_paper as eop
    from tests.test_edge_overnight_paper import TODAY, _Kite, _at, _cache, _quote

    def pick(ticker, kind):
        return SimpleNamespace(ticker=ticker, signal_subtype=kind, adjusted_strength=1.0, shares=150)

    ranked = [pick("AAA", "MR_strong"), pick("BBB", "MO_strong"), pick("CCC", "MO_mid")]
    monkeypatch.setattr("penny_edge_live.scan_today", lambda **_k: {"positions": ranked, "candidates": ranked})
    monkeypatch.setattr(eop, "universe_from_cache", lambda _db: ["AAA", "BBB", "CCC"])
    monkeypatch.setattr(settings, "PENNY_EDGE_MAX_POSITIONS", 2)
    quotes = {t: _quote(20.0, 20.2, 19.8, 20.0, 900000.0) for t in ("AAA", "BBB", "CCC")}
    quotes["NIFTYBEES"] = _quote(20.0, 20.1, 19.9, 20.0, 100000.0)
    kite = _Kite(quotes)
    kite.instrument_cache["CCC"] = 4
    cache = _cache(tmp_path, tickers=("AAA", "BBB", "CCC"))
    summary = await eop.run_overnight_entry(kite, cache, now=_at(TODAY, 15, 20))
    assert [o["ticker"] for o in summary["opened"]] == ["AAA", "BBB"]          # the book is unchanged
    with sqlite3.connect(eop.overnight_db_path(cache)) as conn:
        mo = conn.execute("SELECT ticker, kind, shares FROM edge_overnight_shadow_trades WHERE variant='ON_MO_ONLY' "
                          "ORDER BY ticker").fetchall()
    assert mo == [("BBB", "MO_strong", 150), ("CCC", "MO_mid", 150)]
    assert summary["shadows"]["ON_MO_ONLY"]["skipped"] == 1


def test_mo_only_is_declared_with_the_books_sizing():
    import edge_overnight_paper as eop
    shadow = {s.name: s for s in eop.OVERNIGHT_SHADOWS}["ON_MO_ONLY"]
    assert (shadow.slots, shadow.fill_cash_share, shadow.max_entry_cost_pct, shadow.kinds) == (None, False, None, ("MO",))
    assert shadow.entry_basis == "fill" and shadow.night_min is None
