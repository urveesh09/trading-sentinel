"""[PS01 2026-12-08] /ps: the partner's status for the owner, built from the watch's own records. Read-only."""
import hashlib
import json
from datetime import timedelta
from pathlib import Path

import aiosqlite
import httpx
import pytest

from config import settings
import partner_broker_sync as zerodha
import partner_status as ps
import partner_watch as pw
from tests.test_partner_broker_sync import kite, partner_app  # noqa: F401
from tests.test_partner_watch import D, _login, _market, _o, watch  # noqa: F401

DAY = "2026-10-23"


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    ps._last.clear()

    async def open_day(db_path, now):
        return True

    monkeypatch.setattr(ps, "_trading_day", open_day)


async def _tables(db_path):
    await zerodha.init_partner_broker_db(db_path)
    await pw.init_partner_watch_db(db_path)


async def _run(db_path, sql, *args):
    async with aiosqlite.connect(db_path) as db:
        await db.execute(sql, args)
        await db.commit()


async def _trip(db_path, key, symbol="NIFTY26O2722300PE", bought=65, sold=65, realised=1000.0, closed=True,
                carried=0, exact=1):
    await _run(db_path, "INSERT INTO partner_watch_trips(session_date,position_key,exchange,tradingsymbol,product,"
               "first_at,closed_at,bought,sold,realised,orders,exact,carried,updated_at) "
               "VALUES(?,?,'NFO',?,'NRML',?,?,?,?,?,2,?,?,?)",
               DAY, key, symbol, D(10, 0).isoformat(), D(10, 5).isoformat() if closed else None, bought, sold,
               realised, exact, carried, D(10, 5).isoformat())


async def _tick_row(db_path, at, counts, part="a"):
    await _run(db_path, "INSERT OR REPLACE INTO partner_watch_state(key,value,updated_at) VALUES(?,?,?)",
               f"ticks:{DAY}:{part}", json.dumps({"counts": counts}), at.isoformat())


def _lines(text):
    return text.split("\n")


CONNECTED = {"configured": True, "connected": True, "login_at": D(9, 0).isoformat()}
OFF = {"configured": True, "connected": False, "login_at": None}


# --- from the watch's own records ----------------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_status_from_a_real_watch_session(watch, kite, monkeypatch):
    # The tick record is kept per process and saved at most once a minute: an earlier test's save would hold it.
    monkeypatch.setattr(pw, "_ticks", pw._TickStats())
    await _login()
    market = _market(D(10, 0))
    await pw.watch_tick(D(9, 59, 55), market=market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=80.0), _o("102", "SELL", D(10, 5), average_price=112.0),
                      _o("103", "BUY", D(10, 6), average_price=80.0)]
    await pw.watch_tick(D(10, 6, 5), market=market)
    async with aiosqlite.connect(settings.DB_PATH) as db:
        net = (await (await db.execute("SELECT SUM(realised) FROM partner_watch_trips WHERE session_date=? AND "
                                       "closed_at IS NOT NULL", (DAY,))).fetchone())[0]
    text = await ps.status_reply(settings.DB_PATH, D(10, 7))
    lines = _lines(text)
    assert lines[0] == "🤝 Partner status · Fri 23 Oct, 10:07 IST"
    assert lines[1] == (f"• Closed trades: {pw._signed(net)} after estimated charges (1 closed: 1 won, 0 lost). "
                        "1 not matched to the trade book yet (approximate).")          # the fake has no trade book
    assert lines[2].startswith("• Open (P&L and part-sales not in the figure above): NIFTY 22300 PE: 65 left, ")
    assert any(line.startswith("• Zerodha connected since 09:00. Last watch check recorded ") for line in lines)
    assert "Not fresh" not in text and "Could not read" not in text and "could not be" not in text


@pytest.mark.asyncio
async def test_status_changes_nothing(watch, kite):
    await _login()
    await pw.watch_tick(D(9, 59, 55), market=_market(D(10, 0)))
    before = hashlib.sha256(Path(settings.DB_PATH).read_bytes()).hexdigest()
    state = (pw._state.day, pw._state.trading_day)
    sent = len(watch)
    await ps.status_reply(settings.DB_PATH, D(10, 7))
    assert hashlib.sha256(Path(settings.DB_PATH).read_bytes()).hexdigest() == before
    assert (pw._state.day, pw._state.trading_day) == state and len(watch) == sent   # the partner is told nothing


# --- the reading rules ----------------------------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_no_data_and_no_login_is_unknown_not_zero(tmp_path):
    db = str(tmp_path / "c.db")
    await _tables(db)
    text = ps.render(ps.read_day(db, DAY), OFF, D(10, 0))
    assert "• No trade data today and no Zerodha login: result unknown (not a zero day)." in text
    assert "₹" not in text and "Zerodha not connected now. No watch checks recorded today." in text
    assert "Provisional" not in text and "Could not read" not in text


@pytest.mark.asyncio
async def test_a_day_the_watch_never_had_a_login_is_unknown(tmp_path):
    """Production, Dec 7: 4,682 checks, every one skipped as not connected."""
    db = str(tmp_path / "c.db")
    await _tables(db)
    await _tick_row(db, D(15, 45), {"SKIPPED:not_connected": 4682})
    text = ps.render(ps.read_day(db, DAY), OFF, D(18, 0))
    assert "result unknown (not a zero day)" in text and "No closed trades" not in text
    assert "Zerodha not connected now. The watch has had no login to read today (last ran 15:45)." in text
    # An earlier engine start did read the book: then an empty day is an observation.
    await _tick_row(db, D(11, 0), {"COMPLETED": 300}, part="b")
    text = ps.render(ps.read_day(db, DAY), OFF, D(18, 0))
    assert "• No closed trades recorded today." in text and "Last watch check recorded 15:45" in text


def test_a_missing_database_gives_no_figures_and_is_not_created(tmp_path):
    db = tmp_path / "absent.db"
    data = ps.read_day(str(db), DAY)
    assert data["errors"] == ["database"] and not db.exists()
    text = ps.render(data, OFF, D(10, 0))
    assert "could not be read: no figures" in text and "No open trades" not in text


@pytest.mark.asyncio
async def test_a_missing_table_is_named_and_not_reported_as_empty(tmp_path):
    db = str(tmp_path / "c.db")
    await pw.init_partner_watch_db(db)                                    # no broker tables
    text = ps.render(ps.read_day(db, DAY), CONNECTED, D(10, 0))
    assert "• Could not read: broker_day, positions." in text and "Reconciled" not in text


@pytest.mark.asyncio
async def test_closed_counts_carried_approximate_flat_and_part_sales(tmp_path):
    db = str(tmp_path / "c.db")
    await _tables(db)
    await _trip(db, "a", realised=1500.0)
    await _trip(db, "b", realised=-400.0, carried=1)
    await _trip(db, "c", realised=0.0, exact=0)
    await _trip(db, "d", bought=1300, sold=520, realised=None, closed=False)
    text = ps.render(ps.read_day(db, DAY), CONNECTED, D(10, 30))
    assert (f"• Closed trades: {pw._signed(1100.0)} after estimated charges (3 closed: 1 won, 1 lost, 1 flat). "
            "Includes 1 bought on an earlier day. 1 not matched to the trade book yet (approximate).") in text
    assert "NIFTY 22300 PE: 780 left (1300 bought, 520 sold), last change 10:05." in text
    assert "• Provisional: not yet reconciled with Zerodha." in text


@pytest.mark.asyncio
async def test_the_day_is_final_only_with_a_complete_reconciliation(tmp_path):
    db = str(tmp_path / "c.db")
    await _tables(db)
    await _trip(db, "a")
    await _run(db, "INSERT INTO partner_broker_days(session_date,synced_at,complete,option_orders,other_orders,"
               "positions_read_at) VALUES(?,?,0,2,0,?)", DAY, D(15, 0).isoformat(), D(15, 0).isoformat())
    assert "reconciliation of the day is not complete" in ps.render(ps.read_day(db, DAY), OFF, D(15, 50))
    await _run(db, "UPDATE partner_broker_days SET complete=1, positions_read_at=?", D(15, 45).isoformat())
    assert "• Reconciled with Zerodha (positions read 15:45): nothing open." in ps.render(
        ps.read_day(db, DAY), OFF, D(15, 50))
    await _run(db, "INSERT INTO partner_broker_positions(session_date,exchange,tradingsymbol,product,quantity,"
               "overnight_quantity,read_at) VALUES(?,'NFO','NIFTY26O2722300PE','NRML',65,0,?)", DAY,
               D(15, 45).isoformat())
    assert "still open NIFTY 22300 PE 65." in ps.render(ps.read_day(db, DAY), OFF, D(15, 50))


@pytest.mark.asyncio
async def test_not_fresh_only_while_the_watch_is_due(tmp_path):
    db = str(tmp_path / "c.db")
    await _tables(db)
    await _tick_row(db, D(11, 0), {"COMPLETED": 40, "FAILED:timeout": 2, "woken": 9})
    data = ps.read_day(db, DAY)
    late = ps.render(data, CONNECTED, D(11, 10))
    assert "Last watch check recorded 11:00 (10 min ago). ⚠️ Not fresh. 2 failed checks against 40 good ones." in late
    assert "Not fresh" not in ps.render(data, CONNECTED, D(11, 2))        # within three minutes
    assert "Not fresh" not in ps.render(data, CONNECTED, D(18, 0))        # after the close
    assert "Not fresh" not in ps.render(data, CONNECTED, D(11, 10), trading_day=False)
    assert "Not fresh" not in ps.render(data, OFF, D(11, 10))             # no login: said as that


@pytest.mark.asyncio
async def test_the_latest_warning_that_was_sent_with_its_time(tmp_path):
    db = str(tmp_path / "c.db")
    await _tables(db)
    for key, kind, at, sent, text in (
            ("a", "DAY", D(10, 0), 1, "📉 Today so far: -₹2,000 after charges.\nMore."),
            ("b", "PLAN", D(10, 20), 1, "a plan is not a warning"),
            ("c", "NO_STOP", D(10, 30), 0, "never delivered")):
        await _run(db, "INSERT INTO partner_watch_messages(message_key,session_date,kind,created_at,sent,sent_at,text) "
                   "VALUES(?,?,?,?,?,?,?)", key, DAY, kind, at.isoformat(), sent,
                   (at + timedelta(seconds=2)).isoformat() if sent else None, text)
    text = ps.render(ps.read_day(db, DAY), CONNECTED, D(10, 40))
    assert "• Latest warning sent 10:00: 📉 Today so far: -₹2,000 after charges." in text
    assert "a plan" not in text and "never delivered" not in text and "More." not in text


@pytest.mark.asyncio
async def test_the_change_since_the_last_ps(tmp_path):
    db = str(tmp_path / "c.db")
    await _tables(db)
    await _trip(db, "a", realised=1000.0)
    assert "Since" not in await ps.status_reply(db, D(11, 0))
    assert "Unchanged since 11:00." in await ps.status_reply(db, D(11, 5))
    await _trip(db, "b", realised=-250.0)
    assert f"Since 11:05: {pw._signed(-250.0)}." in await ps.status_reply(db, D(11, 10))


@pytest.mark.asyncio
async def test_a_failure_is_said_not_raised(monkeypatch, tmp_path):
    def broken(*args):
        raise RuntimeError("x")

    monkeypatch.setattr(ps, "read_day", broken)
    assert await ps.status_reply(str(tmp_path / "c.db"), D(11, 0)) == (
        "Partner status could not be built (RuntimeError). Check the engine log.")


# --- the route ------------------------------------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_the_route_needs_the_internal_secret(monkeypatch):
    import main

    async def reply(db_path, now=None):
        return "the status"

    monkeypatch.setattr(ps, "status_reply", reply)
    monkeypatch.setattr(settings, "INTERNAL_API_SECRET", "s3cret")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app), base_url="http://engine") as client:
        assert (await client.get("/command/ps")).status_code == 403
        assert (await client.get("/command/ps", headers={"X-Internal-Secret": "wrong"})).status_code == 403
        for path in ("/command/ps", "/command/PS"):
            ok = await client.get(path, headers={"X-Internal-Secret": "s3cret"})
            assert ok.status_code == 200 and ok.json() == {"reply": "the status"}
        assert (await client.get("/command/halt")).status_code == 200       # other commands as before
