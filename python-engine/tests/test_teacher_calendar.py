"""The holiday calendar of the Teacher programs (owner, 25 Dec 2026): on a day NSE and BSE are closed nothing is asked
of Zerodha, one message says why, and a trading day is handled as before."""
import argparse
from datetime import date, datetime, timedelta

import pytest

import market_calendar
import teacher_calendar as cal
import teacher_daycheck as dc
import teacher_kite as tk
import teacher_trader as tr
import teacher_userclient as uc
from tests.test_teacher_close_cash_lots import runtime
from tests.test_teacher_trader import CALL, CH, IST, World, run

HOLIDAY = date(2027, 1, 26)                                                              # a Tuesday
XMAS = date(2026, 12, 25)                                                                # a Friday


def at(day, hour, minute=0):
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=IST)


# ============================================================================= the list
def test_every_holiday_is_a_weekday_and_both_years_are_complete():
    assert all(d.weekday() < 5 for d in cal.HOLIDAYS)
    assert [sum(d.year == y for d in cal.HOLIDAYS) for y in (2026, 2027)] == [16, 10]
    assert max(d.year for d in cal.HOLIDAYS) == cal.LAST_YEAR


def test_2027_is_the_exchanges_list():
    """Written down a second time from the circulars, with the weekday each of them names."""
    assert [f"{d:%a %d %b}" for d in sorted(cal.HOLIDAYS) if d.year == 2027] == [
        "Tue 26 Jan", "Wed 10 Mar", "Mon 22 Mar", "Fri 26 Mar", "Wed 14 Apr", "Thu 15 Apr", "Mon 19 Apr", "Mon 17 May",
        "Wed 16 Jun", "Fri 29 Oct"]


@pytest.mark.parametrize("year", [2026, 2027, 2028])
def test_it_is_the_engines_list(year):
    """Sentinel's own list, for each year both of them know."""
    engine = {d for d in market_calendar.NSE_HOLIDAYS_STATIC if d.year == year and d.weekday() < 5}
    if not engine:
        pytest.skip("the engine does not know that year")
    assert engine == {d for d in cal.HOLIDAYS if d.year == year}


def test_closed_and_the_next_trading_day():
    assert cal.closed(XMAS) == "Christmas" and cal.closed(date(2026, 12, 26)) == "weekend"
    assert cal.closed(date(2026, 12, 24)) is None and cal.market_day(date(2026, 12, 28))
    assert cal.next_market_day(date(2026, 12, 24)) == date(2026, 12, 28)                 # Christmas and the weekend
    assert cal.next_market_day(date(2027, 4, 13)) == date(2027, 4, 16)                   # two holidays in a row
    assert cal.next_market_day(date(2027, 1, 26)) == date(2027, 1, 27)
    assert [cal.list_ends(date(2027, 12, d)) for d in (19, 20)] == [False, True] and cal.list_ends(date(2028, 1, 3))


# ============================================================================= the trader's session
def no_kite(monkeypatch):
    def asked(*a, **k):
        raise AssertionError("Zerodha was asked on a closed day")
    monkeypatch.setattr(tr, "load_config", asked)
    monkeypatch.setattr(tr, "KiteRest", asked)
    monkeypatch.setattr(tr, "TickFeed", asked)


@pytest.mark.parametrize("day", [HOLIDAY, XMAS, date(2026, 12, 26), date(2026, 12, 27)])
def test_no_session_on_a_closed_day(tmp_path, monkeypatch, day):
    said = []
    r = runtime(tmp_path, monkeypatch, said)
    no_kite(monkeypatch)

    async def go():
        for hour, minute in ((8, 55), (9, 15), (12, 0), (15, 45)):
            await r.ensure_session(at(day, hour, minute))
            await r.renew_login()
        assert r.rest is None and r.session_day is None and r.feed_task is None and r.trader.broker is None
    run(go())
    assert said == []


def test_a_session_left_open_ends_on_the_holiday_and_opens_after_it(tmp_path, monkeypatch):
    said, asked = [], []
    r = runtime(tmp_path, monkeypatch, said)
    login = tr.load_config
    monkeypatch.setattr(tr, "load_config", lambda day: asked.append(day) or login(day))

    async def quiet(self, stop):
        await stop.wait()
    monkeypatch.setattr(tk.TickFeed, "run", quiet)

    async def go():
        await r.ensure_session(at(date(2027, 1, 25), 10))
        assert r.rest is not None
        await r.ensure_session(at(HOLIDAY, 9, 20))
        assert r.rest is None and r.trader.broker is None
        await r.ensure_session(at(date(2027, 1, 27), 8, 54))
        assert r.rest is None
        await r.ensure_session(at(date(2027, 1, 27), 8, 55))
        assert r.rest is not None and r.session_day == date(2027, 1, 27)
        await r.close_session()
    run(go())
    assert asked == [date(2027, 1, 25), date(2027, 1, 27)]


def note(tmp_path, monkeypatch, moments):
    said = []
    r = runtime(tmp_path, monkeypatch, [])

    async def say(text, *a, **k):
        said.append(text)
    r.trader.say = say

    async def go():
        for moment in moments:
            await r.calendar_note(moment)
    run(go())
    return said


def test_the_holiday_is_said_once(tmp_path, monkeypatch):
    said = note(tmp_path, monkeypatch, [at(XMAS, 5, 12), at(XMAS, 8, 54)])
    assert said == []                                                                     # not at night
    said = note(tmp_path, monkeypatch, [at(XMAS, 8, 55), at(XMAS, 8, 56), at(XMAS, 14)])
    assert len(said) == 1 and "Christmas" in said[0] and "Mon 28 Dec" in said[0]
    assert note(tmp_path, monkeypatch, [at(XMAS, 15)]) == []                              # nor after a new start
    assert len(note(tmp_path, monkeypatch, [at(HOLIDAY, 9)])) == 1
    assert note(tmp_path, monkeypatch, [at(date(2026, 12, d), 10) for d in (24, 26, 27, 28)]) == []


def test_the_next_list_is_asked_for_once_a_week(tmp_path, monkeypatch):
    days = [date(2027, 12, 17) + timedelta(days=n) for n in range(24)]                    # until 9 January
    said = note(tmp_path, monkeypatch, [at(d, h) for d in days for h in (9, 12)])
    assert len(said) == 3 and all("2027" in s and "2028" in s for s in said)


# ============================================================================= calls, report, price chain
def test_a_call_on_a_holiday_is_not_traded(tmp_path):
    w = World(tmp_path)
    w.now = at(HOLIDAY, 10)
    w.trader.instruments = None

    async def go():
        w.post(1, CALL)
        await w.poll()
        await w.trader.clock_tick()
    run(go())
    assert not w.trader.live and any("market is closed today (Republic Day)" in s for s in w.texts())
    assert "market closed (Republic Day)" in w.store.db.execute("SELECT outcome FROM tt_calls").fetchone()[0]


def test_the_same_call_is_taken_on_a_trading_day(tmp_path):
    w = World(tmp_path)

    async def go():
        w.post(1, CALL)
        await w.poll()
    run(go())
    assert f"{CH}:1" in w.trader.live


@pytest.mark.parametrize("day, sent", [(HOLIDAY, False), (date(2026, 12, 26), False), (date(2027, 1, 27), True)])
def test_no_report_of_a_closed_day(tmp_path, day, sent):
    w = World(tmp_path)
    w.now = at(day, 15, 36)
    run(w.trader.clock_tick())
    assert any("0 trades" in s for s in w.texts()) is sent


@pytest.mark.parametrize("day, asked", [(HOLIDAY, False), (date(2027, 1, 27), True)])
def test_the_option_lists_are_not_asked_for_on_a_closed_day(tmp_path, day, asked):
    """A trader left running over night still holds yesterday's lists and feed."""
    w = World(tmp_path, rules=tr.TradeRules(strategy="gsafe_smarter"))
    w.now = at(day, 10)
    got = []

    class Lists:
        async def chain(self, underlying, on):
            got.append(on)
            raise LookupError("none")
    w.trader.instruments = Lists()
    run(w.trader.clock_tick())
    assert bool(got) is asked


# ============================================================================= the reader and the evening check
def test_the_reader_does_not_hurry_on_a_holiday():
    assert not uc.in_session(at(HOLIDAY, 10)) and not uc.in_session(at(XMAS, 10)) and not uc.in_session(at(date(2026, 12, 26), 10))
    assert uc.in_session(at(date(2026, 12, 28), 10)) and not uc.in_session(at(date(2026, 12, 28), 15, 15))


def test_the_evening_check_skips_closed_days(tmp_path, monkeypatch):
    looked = []
    monkeypatch.setattr(dc, "OUT", tmp_path / "out")
    monkeypatch.setattr(dc, "load_day", lambda day: looked.append(day))
    monkeypatch.setattr(dc, "quiet_priority", lambda: None)
    args = argparse.Namespace(ticks=str(tmp_path), wait_until="17:00", day=None, notify=False)
    assert dc.run(args, now=lambda: at(XMAS, 17, 30), sleep=lambda s: None) == 0
    assert looked == [date(2026, 12, d) for d in (21, 22, 23, 24)]
    assert not dc.busy(at(XMAS, 10)) and dc.busy(at(date(2026, 12, 28), 10))
