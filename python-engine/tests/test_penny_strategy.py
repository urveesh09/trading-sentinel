"""[PENNY-ONE 2026-12-25] One Penny strategy and one shadow; everything else only finishes what it holds."""
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

import penny_strategy as ps
from config import Settings, settings
from tests.test_oct21_audit_fixes import overnight  # noqa: F401  (fixture)


def test_only_the_overnight_strategy_and_its_shadow_take_entries():
    on = {name: field.default for name, field in Settings.model_fields.items()}
    assert on["EDGE_OVERNIGHT_PAPER_ENABLED"] and on["EDGE_OVERNIGHT_LIQUID_SHADOW_ENABLED"]
    assert not any(on[n] for n in (
        "PENNY_AUCTION_FORWARD_ENABLED",
        "PENNY_LIVE_TRADING", "PENNY_CLASSIC_MIS_ENTRIES_ENABLED", "PENNY_CLASSIC_CNC_ENTRIES_ENABLED",
        "PENNY_SHADOW_ENABLED", "PENNY_SMART_SHADOW_ENABLED", "PENNY_SMART_V3_ENTRIES_ENABLED",
        "PENNY_SMART_AUCTION_ENTRIES_ENABLED", "EDGE_OVERNIGHT_SHADOWS_ENABLED", "EDGE_OVERNIGHT_V3_SHADOW_ENABLED"))
    assert on["PENNY_EDGE_DISABLE_PAPER"] and on["PENNY_EDGE_DISABLE_LIVE"]
    assert ps.scan_needed() is False and ps.zero_accept_legs() == [] and ps.edge_daytime_enabled() is False


@pytest.mark.parametrize("switch", ["PENNY_SHADOW_ENABLED", "PENNY_SMART_SHADOW_ENABLED",
                                    "PENNY_CLASSIC_MIS_ENTRIES_ENABLED"])
def test_each_book_of_the_daytime_scan_brings_it_back(monkeypatch, switch):
    monkeypatch.setattr(settings, switch, True)
    assert ps.scan_needed() is True


def _night_history(monkeypatch, means):
    import edge_overnight_paper as eop
    monkeypatch.setattr(eop, "night_means", lambda _db, names, _day, _opens: {n: means.get(n) for n in names})


@pytest.mark.asyncio
async def test_the_after_close_book_can_be_switched_back_on(overnight, monkeypatch):  # noqa: F811
    import penny_auction_forward as f
    monkeypatch.setattr(settings, "EDGE_OVERNIGHT_SHADOWS_ENABLED", False)
    monkeypatch.setattr(settings, "EDGE_OVERNIGHT_LIQUID_SHADOW_ENABLED", False)
    monkeypatch.setattr(settings, "PENNY_AUCTION_FORWARD_ENABLED", True)
    _night_history(monkeypatch, {"AAA": .002, "BBB": .0001})
    summary = await overnight.eop.run_overnight_entry(overnight.kite, overnight.cache,
                                                      now=overnight.at(overnight.today, 15, 20))
    assert {o["ticker"] for o in summary["opened"]} == {"AAA", "BBB"} and "shadows" not in summary
    with sqlite3.connect(f.store_path(overnight.cache)) as conn:
        source = json.loads(conn.execute("SELECT payload FROM sources WHERE family='OVERNIGHT'").fetchone()[0])
    assert source["OVERNIGHT_V2"] == ["AAA"]                    # BBB's nights are below the screen


@pytest.mark.asyncio
async def test_a_failed_night_history_never_blocks_the_strategy(overnight, monkeypatch):  # noqa: F811
    monkeypatch.setattr(overnight.eop, "night_means", MagicMock(side_effect=sqlite3.OperationalError("locked")))
    monkeypatch.setattr(settings, "EDGE_OVERNIGHT_SHADOWS_ENABLED", False)
    summary = await overnight.eop.run_overnight_entry(overnight.kite, overnight.cache,
                                                      now=overnight.at(overnight.today, 15, 20))
    assert {o["ticker"] for o in summary["opened"]} == {"AAA", "BBB"}


@pytest.mark.asyncio
async def test_legs_of_the_older_shadows_still_close_after_the_switch(overnight, monkeypatch):  # noqa: F811
    """Production holds 11 such legs from Dec 24. With the switch off they used to stay open for good."""
    from tests.test_edge_overnight_paper import NEXT
    eop, cache = overnight.eop, overnight.cache
    _night_history(monkeypatch, {"AAA": .002, "BBB": .002})
    await eop.run_overnight_entry(overnight.kite, cache, now=overnight.at(overnight.today, 15, 20))
    monkeypatch.setattr(settings, "EDGE_OVERNIGHT_SHADOWS_ENABLED", False)
    overnight.kite.quotes = {t: overnight.quote(21.0, 21.2, 20.9, 21.0, 900000.0, day=NEXT) for t in ("AAA", "BBB")}

    def states():
        with sqlite3.connect(eop.overnight_db_path(cache)) as conn:
            return [r[0] for r in conn.execute("SELECT status FROM edge_overnight_shadow_trades")]
    assert len(states()) >= 4 and set(states()) == {"OPEN"}
    await eop.run_overnight_exit(overnight.kite, cache, now=overnight.at(NEXT, 9, 17))
    assert set(states()) == {"CLOSED"}


@pytest.mark.asyncio
async def test_the_retired_scan_asks_no_quotes_but_still_guards_open_positions(monkeypatch):
    import main
    scanner, guard = MagicMock(scan_once=AsyncMock()), AsyncMock()
    monkeypatch.setattr(main.kite, "access_token", "token")
    monkeypatch.setattr(main, "_within_penny_market_hours", lambda now: True)
    monkeypatch.setattr(main, "is_trading_day", AsyncMock(return_value=True))
    monkeypatch.setattr(main, "_get_penny_scanner", lambda: scanner)
    monkeypatch.setattr(main, "run_penny_paper_stop_monitor", guard)
    monkeypatch.setattr(main, "_last_penny_scan_outcome", "NEVER")
    await main.run_penny_scanner_once()
    guard.assert_awaited_once()
    scanner.scan_once.assert_not_awaited()
    assert main._last_penny_scan_outcome == "RETIRED"


def _receipt(db, phase, moment):
    import edge_overnight_paper as eop
    with eop._store(eop.overnight_db_path(db)) as conn:
        eop._record_run(conn, moment.date().isoformat(), phase, {}, moment)


@pytest.mark.asyncio
async def test_health_follows_the_overnight_runs(monkeypatch, db_path):
    import main
    from penny_health import build_health_snapshot
    now = datetime.now(timezone.utc)
    monkeypatch.setattr(main, "_penny_regime_engine", None)
    monkeypatch.setattr(main, "_last_penny_scan_at", now)             # a scan from before the switch
    assert ps.last_run_at(db_path) is None
    snap = (await build_health_snapshot(db_path))["penny"]
    assert snap["is_stale"] is True and snap["last_scan_outcome"] == "RETIRED"
    _receipt(db_path, "EXIT", now - timedelta(hours=30))
    _receipt(db_path, "AUCTION", now)                                 # not a run of the strategy
    assert (await build_health_snapshot(db_path))["penny"]["is_stale"] is True
    _receipt(db_path, "ENTRY", now - timedelta(hours=2))
    snap = (await build_health_snapshot(db_path))["penny"]
    assert snap["is_stale"] is False and snap["last_scan_age"] == "2.0 hours ago"


def _jobs(monkeypatch):
    import main
    from apscheduler.schedulers.asyncio import AsyncIOScheduler
    from edge_overnight_paper import IST
    monkeypatch.setattr(main, "is_trading_day", AsyncMock(return_value=True))
    monkeypatch.setattr(main.kite, "access_token", "test")

    def close_startup(coro):
        coro.close()
        return MagicMock(done=lambda: True)
    monkeypatch.setattr("scheduler_setup.asyncio.get_running_loop",
                        lambda: SimpleNamespace(create_task=close_startup))
    scheduler = AsyncIOScheduler(timezone=IST)
    main.register_penny_scheduler_jobs(scheduler)
    return {j.id: j for j in scheduler.get_jobs()}


@pytest.mark.asyncio
async def test_retired_parts_raise_no_alarm_and_send_nothing(monkeypatch, db_path):
    monkeypatch.setattr(settings, "DB_PATH", db_path)
    jobs = _jobs(monkeypatch)
    never = AsyncMock(side_effect=AssertionError("a retired part ran"))
    monkeypatch.setattr("penny_accept_watchdog.zero_accept_scan", never)
    monkeypatch.setattr("penny_edge_orchestrator.run_penny_edge_scan", never)
    monkeypatch.setattr("penny_premarket_report.run_premarket_report", never)
    for name in ("penny_accept_watchdog", "penny_edge_scan", "penny_premarket_report"):
        await jobs[name].func()
    never.assert_not_awaited()
    collect = AsyncMock()                       # switched off, but asked: it may still hold something to sell
    monkeypatch.setattr("penny_auction_forward.collect", collect)
    await jobs["penny_auction_match"].func(phase="MATCH")
    collect.assert_awaited_once()


@pytest.mark.asyncio
async def test_the_alarm_still_watches_a_leg_that_may_enter(monkeypatch, db_path):
    monkeypatch.setattr(settings, "DB_PATH", db_path)
    monkeypatch.setattr(settings, "PENNY_CLASSIC_MIS_ENTRIES_ENABLED", True)
    seen = AsyncMock(return_value=None)
    monkeypatch.setattr("penny_accept_watchdog.zero_accept_scan", seen)
    await _jobs(monkeypatch)["penny_accept_watchdog"].func()
    assert [c.kwargs["leg"] for c in seen.await_args_list] == ["MIS"]


# ---- the messages --------------------------------------------------------------------------------

DAY, BEFORE = "2026-12-24", "2026-12-23"


def _at(clock, day=DAY):
    from edge_overnight_paper import IST
    return datetime.fromisoformat(f"{day}T{clock}").replace(tzinfo=IST)


def _strategy_rows(db, rows, entry=None):
    import edge_overnight_paper as eop
    with eop._store(eop.overnight_db_path(db)) as conn:
        for bought, ticker, status, sold, net in rows:
            conn.execute("INSERT INTO edge_overnight_paper_trades (trade_date,ticker,kind,strength,entry_ltp,"
                         "entry_price,shares,entry_ts,status,exit_date,net_pnl) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                         (bought, ticker, "MO", 1.0, 20.0, 20.0, 100, "t", status, sold, net))
        if entry is not None:
            eop._record_run(conn, DAY, "ENTRY", entry, _at("15:21"))


def _shadow_rows(db, *rows):
    import edge_overnight_paper as eop
    with eop._store(eop.overnight_db_path(db)) as conn:
        for variant, ticker, status, net in [*((eop.LIQUID_SHADOW, *r) for r in rows),
                                             ("ON_V2", "OLD", "CLOSED", -999.)]:                # not the shadow
            conn.execute("INSERT INTO edge_overnight_shadow_trades (variant,trade_date,ticker,kind,entry_ltp,"
                         "entry_price,shares,entry_ts,status,exit_date,net_pnl) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                         (variant, BEFORE, ticker, "MO", 20.0, 20.0, 100, "t", status,
                          DAY if status == "CLOSED" else None, net))


def test_the_message_says_what_both_books_did(db_path):
    _strategy_rows(db_path, [(BEFORE, "AAA", "CLOSED", DAY, 340.4), (BEFORE, "BBB", "CLOSED", DAY, -100.),
                             ("2026-12-22", "CCC", "CLOSED", BEFORE, -1000.), ("2026-12-22", "STUCK", "OPEN", None, None)])
    _shadow_rows(db_path, ("AAA", "CLOSED", 80.))
    assert ps.message(db_path, _at("10:00")).split("\n") == [
        "Penny 10:00 (paper)",
        "EDGE overnight: sold 2 today, Rs +240; still holds STUCK from before. Total Rs -760 over 3 trades.",
        "Shadow (only busy stocks): sold 1 today, Rs +80; holds nothing. Total Rs +80 over 1 trade.",
        "Next buy 15:20."]


@pytest.mark.parametrize("entry, last", [
    ({"opened": []}, "Shadow (only busy stocks): holds nothing. No trade finished yet."),
    (None, "WARNING: today's 15:20 buying run is missing."),
    ({"status": "DATA_UNAVAILABLE"}, "WARNING: today's 15:20 buying run is missing."),
])
def test_a_missed_buying_run_is_said_at_1530(db_path, entry, last):
    _strategy_rows(db_path, [(DAY, "NEW", "OPEN", None, None)], entry)
    lines = ps.status_lines(db_path, _at("15:30"))
    assert lines[0] == "EDGE overnight: bought NEW today. No trade finished yet." and lines[-1] == last


def test_a_book_that_cannot_be_read_is_not_shown_as_zero(db_path):
    from pathlib import Path
    import edge_overnight_paper as eop
    Path(eop.overnight_db_path(db_path)).write_bytes(b"not a database, longer than a header" * 10)
    assert ps.status_lines(db_path, _at("15:30")) == ["EDGE overnight: cannot be read right now.",
                                                      "Shadow (only busy stocks): cannot be read right now."]


@pytest.fixture
def telegram(monkeypatch, db_path):
    import main
    sent = AsyncMock()
    monkeypatch.setattr("penny_hourly_report.PennyHourlyReport.send", sent)
    monkeypatch.setattr("penny_hourly_report.is_in_report_window", lambda now: True)
    monkeypatch.setattr(settings, "DB_PATH", db_path)
    monkeypatch.setattr(main, "is_trading_day", AsyncMock(return_value=True))
    monkeypatch.setattr("position_tracker.get_open_positions", AsyncMock(return_value=[]))
    monkeypatch.setattr(main.kite, "access_token", None)
    return sent


def _body(sent):
    sent.assert_awaited_once()
    return sent.await_args.kwargs["body"]


@pytest.mark.asyncio
async def test_the_hourly_message_is_the_running_books(telegram):
    import main
    await main.run_penny_hourly_report()
    assert "EDGE overnight:" in _body(telegram) and "No action in Penny" not in _body(telegram)


@pytest.mark.asyncio
async def test_with_classic_on_its_hourly_report_carries_the_books_too(telegram, monkeypatch):
    import main
    monkeypatch.setattr(settings, "PENNY_CLASSIC_MIS_ENTRIES_ENABLED", True)
    await main.run_penny_hourly_report()
    assert "No action in Penny this hour" in _body(telegram) and "EDGE overnight:" in _body(telegram)


@pytest.mark.asyncio
@pytest.mark.parametrize("classic", [False, True])
async def test_the_1530_message_is_the_running_books(telegram, monkeypatch, classic):
    import main
    monkeypatch.setattr(settings, "PENNY_CLASSIC_MIS_ENTRIES_ENABLED", classic)
    await main._run_penny_daily_attribution()
    assert "EDGE overnight:" in _body(telegram)
    assert ("Penny daily attribution" in _body(telegram)) is classic


def test_the_digest_drops_the_retired_books_and_shows_the_shadow(db_path):
    from datetime import date
    from day_books import all_books_day, format_all_books
    _strategy_rows(db_path, [(BEFORE, "AAA", "CLOSED", DAY, 340.)])
    _shadow_rows(db_path, ("AAA", "CLOSED", 80.))
    with sqlite3.connect(db_path) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS bankroll_ledger (timestamp TEXT, event_type TEXT, pnl REAL)")
    lines = format_all_books(all_books_day(db_path, date(2026, 12, 24)))
    assert lines[1:] == ["  Main ledger: Rs +0.00 (0 closes)", "  Overnight: Rs +340.00 (1 close); holding none",
                         "  Closed subtotal: Rs +340.00 (main + overnight)",
                         "  EDGE shadow (experiment, not added): Rs +80.00 (1 close)"]


@pytest.mark.asyncio
async def test_status_shows_the_running_books(db_path):
    from operator_status import build_status_snapshot, format_status
    text = format_status(await build_status_snapshot(db_path))
    assert "Penny EDGE overnight: holds nothing." in text and "(est)" not in text and len(text) < 1500
