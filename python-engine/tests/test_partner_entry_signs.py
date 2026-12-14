"""[EQ01 2026-12-14] Entry signs: the moment of a partner buy, said with the partner's own record."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timedelta
from types import SimpleNamespace

import pandas as pd
import pytest
import pytz

import partner_entry_signs as pes
import partner_watch as pw

IST = pytz.timezone("Asia/Kolkata")


def _at(h, m, s=0, day=14):
    return IST.localize(datetime(2026, 12, day, h, m, s))


def _minutes(closes, *, start=datetime(2026, 12, 14, 9, 15), volume=1000.0):
    """1-minute rows (start, open, high, low, close, volume) from 09:15 at the given closes, each 2 points high to low."""
    return [(start + timedelta(minutes=i), c, c + 1, c - 1, c, volume) for i, c in enumerate(closes)]


class _Trip:
    def __init__(self, key, symbol, first_at, closed_at=None, result=None, carried=False):
        self.key, self.tradingsymbol, self.first_at, self.closed_at = key, symbol, first_at, closed_at
        self._result, self.carried = result, carried

    def realised(self):
        return self._result


# --- the normal move ------------------------------------------------------------------------------------------------

def test_normal_move_is_the_last_full_sessions_mean_five_minute_change():
    rows = [(datetime(2026, 12, 11, 9, 15) + timedelta(minutes=5 * i), 0, 0, 0, 26000 + (14 if i % 2 else 0))
            for i in range(75)]
    rows += [(datetime(2026, 12, 14, 9, 15) + timedelta(minutes=5 * i), 0, 0, 0, 26000 + 100 * i) for i in range(5)]
    assert pes.normal_move(rows, datetime(2026, 12, 14).date()) == 14.0       # today's bars are not used


def test_normal_move_skips_a_short_session_and_reads_a_frame():
    full = [datetime(2026, 12, 10, 9, 15) + timedelta(minutes=5 * i) for i in range(75)]
    short = [datetime(2026, 12, 11, 9, 15) + timedelta(minutes=5 * i) for i in range(10)]
    frame = pd.DataFrame({"close": [26000.0 + (10 if i % 2 else 0) for i in range(75)] + [26000.0 + 50 * i
                                                                                          for i in range(10)]},
                         index=pd.DatetimeIndex(full + short))
    assert pes.normal_move(frame, datetime(2026, 12, 14).date()) == 10.0
    assert pes.normal_move(None, datetime(2026, 12, 14).date()) is None


# --- the index's signs ----------------------------------------------------------------------------------------------

def test_a_call_after_a_run_up_is_chasing():
    closes = [26000.0] * 55 + [26003, 26006, 26009, 26012, 26016]           # +16 in the last five minutes
    found = pes.index_signs(_minutes(closes), side=1, at=_at(10, 15, 20), normal=14.0)
    assert found["chasing"] and not found["against_day"]
    assert found["run"] == 16.0 and found["from_open"] == 16.0


def test_a_put_bought_when_the_index_is_well_over_its_open_is_against_the_day():
    closes = [26000.0] + [26000.0 + i for i in range(1, 60)]               # a slow climb, 59 points over the open
    found = pes.index_signs(_minutes(closes), side=-1, at=_at(10, 15, 20), normal=14.0)
    assert found["against_day"] and not found["chasing"]
    assert found["from_open"] == -59.0
    words = pes.signs_lines(pes.combine(found, {}), "NIFTY", -1)[0]
    assert words == "⚠️ Entry signs: against the day: NIFTY 59 pts over its open and over its day average (VWAP)."


def test_only_bars_closed_by_the_buy_count_and_a_fresh_price_replaces_the_last_close():
    closes = [26000.0] * 60 + [26100.0]                                     # the 10:15 bar ends after a 10:15:20 buy
    found = pes.index_signs(_minutes(closes), side=1, at=_at(10, 15, 20), normal=14.0)
    assert found["price"] == 26000.0 and not found["chasing"]
    found = pes.index_signs(_minutes(closes[:60]), side=1, at=_at(10, 15, 20), normal=14.0, price=26020.0)
    assert found["run"] == 20.0 and found["chasing"]


def test_no_index_signs_without_the_first_minute_or_the_normal_move():
    late = _minutes([26000.0] * 30, start=datetime(2026, 12, 14, 9, 40))
    assert pes.index_signs(late, side=1, at=_at(10, 15), normal=14.0) is None
    assert pes.index_signs(_minutes([26000.0] * 60), side=1, at=_at(10, 15), normal=None) is None
    assert pes.index_signs(_minutes([26000.0] * 3), side=1, at=_at(9, 18), normal=14.0) is None   # no 5-min run yet


# --- the book's signs -----------------------------------------------------------------------------------------------

def test_a_buy_within_three_minutes_of_a_losing_sale_is_after_a_loss():
    loss = _Trip("a", "NIFTY26D1525950CE", _at(10, 0), _at(10, 10), -1966.2)
    assert pes.trip_signs(_at(10, 12, 59), "NIFTY26D1525950CE", [loss])["after_loss"] == {
        "loss": 1966.2, "minutes": 2, "at": "10:10"}
    assert "after_loss" not in pes.trip_signs(_at(10, 13), "NIFTY26D1525950CE", [loss])
    win = _Trip("a", "NIFTY26D1525950CE", _at(10, 0), _at(10, 10), 500.0)
    assert pes.trip_signs(_at(10, 11), "NIFTY26D1525950CE", [win]) == {}


def test_the_other_side_within_five_minutes_is_a_switch():
    call = _Trip("a", "NIFTY26D1525950CE", _at(10, 0), _at(10, 10), 300.0)
    assert pes.trip_signs(_at(10, 14), "NIFTY26D1525950PE", [call]) == {"flip": {"minutes": 4, "from": "call"}}
    assert pes.trip_signs(_at(10, 15), "NIFTY26D1525950PE", [call]) == {}
    assert pes.trip_signs(_at(10, 14), "NIFTY26D1525950CE", [call]) == {}
    still_open = _Trip("a", "NIFTY26D1525950CE", _at(10, 0))
    assert pes.trip_signs(_at(10, 1), "NIFTY26D1525950PE", [still_open]) == {}


def test_the_buy_itself_and_carried_trades_do_not_count():
    carried = _Trip("c", "NIFTY26D1525950CE", _at(9, 15), _at(10, 10), -900.0, carried=True)
    me = _Trip("m", "NIFTY26D1525950PE", _at(10, 11), _at(10, 12), -100.0)
    assert pes.trip_signs(_at(10, 11), "NIFTY26D1525950PE", [carried, me], key="m") == {}


# --- the words ------------------------------------------------------------------------------------------------------

def test_signs_lines_name_each_sign_with_the_partners_record():
    book = {"after_loss": {"loss": 1966.2, "minutes": 2, "at": "10:10"}, "flip": {"minutes": 2, "from": "put"}}
    index = {"run": 16.0, "from_open": 16.0, "vwap_gap": 3.0, "chasing": True, "against_day": False}
    lines = pes.signs_lines(pes.combine(index, book), "NIFTY", 1)
    assert lines == ["⚠️ Entry signs: 2 min after a −₹1,966 loss · a call 2 min after your put · chasing: NIFTY ran "
                     "16 pts your way in the last 5 min.",
                     "📊 Your buys with any of these signs: −₹565 on average (606 trades); with none: +₹685 (176). "
                     "Oct 27–Dec 14."]
    skipped = pes.signs_lines(pes.combine(None, {"after_loss": book["after_loss"]}), "NIFTY", 1, skip=("AFTER_LOSS",))
    assert skipped == [lines[1]]                                            # said elsewhere: only the record


def test_no_sign_is_said_only_when_the_index_was_read():
    clean = {"run": 1.0, "from_open": 5.0, "vwap_gap": 1.0, "chasing": False, "against_day": False}
    assert pes.signs_lines(pes.combine(clean, {}), "SENSEX", -1) == [
        "✅ No entry sign now (chasing, against the day, after a loss, a switch of side). Your buys with none: "
        "+₹685 on average (176 trades, Oct 27–Dec 14)."]
    assert pes.signs_lines(pes.combine(None, {}), "NIFTY", 1) == []


def test_no_line_tells_the_partner_to_buy_or_not():
    book = {"after_loss": {"loss": 100.0, "minutes": 0, "at": "10:10"}}
    texts = pes.signs_lines(pes.combine(None, book), "NIFTY", 1) + [pes.pause_text("NIFTY 25950 CE", 100, _at(10, 10))]
    for text in texts:
        assert "don't buy" not in text.lower() and "buy now" not in text.lower()


def test_limit_line_sits_between_the_bid_and_the_ask():
    assert pes.limit_line(101.0, 102.0, 65) == ("💡 A limit buy at ₹101.5 (between bid ₹101 and ask ₹102) instead of "
                                                 "market: ₹32 less on 65 if it fills.")
    assert pes.limit_line(75.0, 75.1, 65).startswith("💡 A limit buy at ₹75.05 ")
    assert pes.limit_line(75.0, 75.05, 65) == ""                            # one tick: nothing between
    assert pes.limit_line(None, 75.1, 65) == "" and pes.limit_line(75.0, 75.1, 0) == ""


def test_pause_text_gives_the_loss_the_time_and_the_record():
    assert pes.pause_text("NIFTY 25950 CE", 1966.2, _at(10, 15, 40)) == (
        "⏸ −₹1,966 on NIFTY 25950 CE.\nWait 3 min, till 10:18, before the next buy: your buys within 3 min of a loss "
        "averaged −₹656 (468 trades); your other buys +₹271 (314).")


# --- the record -----------------------------------------------------------------------------------------------------

def test_tally_splits_closed_trades_by_their_kept_signs():
    trips = [{"position_key": "a", "realised": -500.0}, {"position_key": "b", "realised": 300.0},
             {"position_key": "c", "realised": -50.0}, {"position_key": "d", "realised": 20.0},
             {"position_key": "e", "realised": 99.0, "carried": 1}, {"position_key": "f", "realised": None}]
    kept = {"a": {"signs": ["CHASING"], "index": True}, "b": {"signs": [], "index": True},
            "c": {"signs": [], "index": False}}
    assert pes.tally(trips, kept) == {"SIGN": [-500.0], "CLEAN": [300.0], "UNKNOWN": [-50.0, 20.0]}


def test_tally_lines_today_and_since_the_first_day():
    today = {"SIGN": [-500.0, -300.0, 200.0], "CLEAN": [400.0], "UNKNOWN": [-10.0]}
    since = {"SIGN": [-500.0, -300.0, 200.0, -100.0], "CLEAN": [400.0, 0.0], "UNKNOWN": []}
    lines = pes.tally_lines(today, since, "2026-12-15", "2026-12-16")
    assert lines == ["📏 Entry signs today. With a sign: 3 trades, −₹600 (won 1). With none: 1 trade, +₹400 (won 1). "
                     "1 not judged.",
                     "Since 15 Dec: with a sign −₹175 a trade (4); with none +₹200 (2). Before: −₹565 and +₹685 "
                     "(Oct 27–Dec 14)."]
    assert pes.tally_lines(today, since, "2026-12-16", "2026-12-16") == lines[:1]     # the first day: no "since"
    assert pes.tally_lines({"SIGN": [], "CLEAN": [], "UNKNOWN": [5.0]}, since, "2026-12-15") == []


@pytest.mark.asyncio
async def test_signs_are_kept_once_and_read_back_by_day(tmp_path):
    db = str(tmp_path / "w.db")
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE partner_watch_state(key TEXT PRIMARY KEY, value TEXT, updated_at TEXT)")
        conn.execute("CREATE TABLE partner_watch_trips(session_date TEXT, position_key TEXT, realised REAL, "
                     "carried INTEGER)")
        conn.executemany("INSERT INTO partner_watch_trips VALUES(?,?,?,?)",
                         [("2026-12-15", "a", -400.0, 0), ("2026-12-15", "b", 250.0, 0),
                          ("2026-12-16", "a", -100.0, 0), ("2026-12-16", "c", 50.0, 0)])
    await pes.store(db, "2026-12-15", "a", pes.combine(None, {"after_loss": {"loss": 1, "minutes": 0}}), _at(10, 0))
    await pes.store(db, "2026-12-15", "a", pes.combine({"chasing": False, "against_day": False}, {}), _at(10, 1))
    await pes.store(db, "2026-12-15", "b", pes.combine({"chasing": False, "against_day": False}, {}), _at(11, 0))
    await pes.store(db, "2026-12-16", "a", pes.combine({"chasing": True, "against_day": False}, {}), _at(10, 0, 16))
    with sqlite3.connect(db) as conn:
        kept = json.loads(conn.execute("SELECT value FROM partner_watch_state WHERE key='entrysigns:2026-12-15:a'")
                          .fetchone()[0])
    assert kept["signs"] == ["AFTER_LOSS"] and kept["index"] is False          # the first write stays
    today, since, first = pes.read_record(db, "2026-12-16")
    assert first == "2026-12-15"
    assert today == {"SIGN": [-100.0], "CLEAN": [], "UNKNOWN": [50.0]}
    assert since == {"SIGN": [-400.0, -100.0], "CLEAN": [250.0], "UNKNOWN": [50.0]}


@pytest.mark.asyncio
async def test_evening_tally_goes_to_the_partner_and_the_owner(tmp_path, monkeypatch):
    import operator_alert
    import partner_orchestrator
    db = str(tmp_path / "w.db")
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE partner_watch_state(key TEXT PRIMARY KEY, value TEXT, updated_at TEXT)")
        conn.execute("CREATE TABLE partner_watch_trips(session_date TEXT, position_key TEXT, realised REAL, "
                     "carried INTEGER)")
        conn.execute("INSERT INTO partner_watch_trips VALUES('2026-12-15','a',-400.0,0)")
    await pes.store(db, "2026-12-15", "a", pes.combine({"chasing": True, "against_day": False}, {}), _at(10, 0, 15))
    sent, owner = [], []

    async def send_daily(db_path, kind, day, text, now):
        sent.append((kind, day, text))
        return {"status": "sent"}

    async def notify(text, event=None):
        owner.append((event, text))

    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_ENTRY_SIGNS_ENABLED", True)
    monkeypatch.setattr(partner_orchestrator, "send_daily", send_daily)
    monkeypatch.setattr(operator_alert, "notify_operator", notify)
    assert await pes.evening_tally(db, "2026-12-15", _at(15, 50, 0, day=15)) == "sent"
    assert sent == [("entry_signs", "2026-12-15", "📏 Entry signs today. With a sign: 1 trade, −₹400 (won 0). "
                                                  "With none: 0 trades, +₹0 (won 0).")]
    assert owner == [("partner_entry_signs", "Partner " + sent[0][2])]
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_ENTRY_SIGNS_ENABLED", False)
    assert await pes.evening_tally(db, "2026-12-15", _at(15, 50, 0, day=15)) == "disabled"


# --- the pause message ----------------------------------------------------------------------------------------------

def _view(*trips):
    return SimpleNamespace(trips=list(trips))


@pytest.mark.asyncio
async def test_pause_is_sent_inside_its_minutes_and_not_after_a_new_buy(monkeypatch):
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_PAUSE_AFTER_LOSS_ENABLED", True)
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_COACH_ENABLED", False)
    loss = _Trip("a", "NIFTY26D1525950CE", _at(10, 0), _at(10, 10), -1966.2)
    text, summary, keyboard = await pw._b_pause("", {"trip": "a"}, _view(loss), _at(10, 10, 5))
    assert text.startswith("⏸ −₹1,966 on NIFTY 25950 CE.\nWait 3 min, till 10:13") and keyboard is None
    assert await pw._b_pause("", {"trip": "a"}, _view(loss), _at(10, 13)) is None          # the minutes are over
    again = _Trip("b", "NIFTY26D1525950CE", _at(10, 11))
    assert await pw._b_pause("", {"trip": "a"}, _view(loss, again), _at(10, 11, 5)) is None
    win = _Trip("a", "NIFTY26D1525950CE", _at(10, 0), _at(10, 10), 50.0)
    assert await pw._b_pause("", {"trip": "a"}, _view(win), _at(10, 10, 5)) is None


@pytest.mark.asyncio
async def test_a_losing_run_message_carries_the_pause_instead(monkeypatch):
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_PAUSE_AFTER_LOSS_ENABLED", True)
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_COACH_ENABLED", True)
    first = _Trip("a", "NIFTY26D1525950CE", _at(10, 0), _at(10, 5), -500.0)
    second = _Trip("b", "NIFTY26D1525950CE", _at(10, 6), _at(10, 10), -700.0)
    assert await pw._b_pause("", {"trip": "b"}, _view(first, second), _at(10, 10, 5)) is None


def test_pause_items_only_for_fresh_losing_sales(monkeypatch):
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_PAUSE_AFTER_LOSS_ENABLED", True)
    fresh = _Trip("a", "X26D15100CE", _at(10, 0), _at(10, 10), -10.0)
    old = _Trip("b", "X26D15100CE", _at(9, 50), _at(10, 8), -10.0)
    won = _Trip("c", "X26D15100CE", _at(10, 0), _at(10, 10), 10.0)
    items = pw._pause_items("2026-12-14", [fresh, old, won, _Trip("d", "X26D15100CE", _at(10, 9))], _at(10, 10, 30))
    assert [(i[0], i[1], i[3], i[4]) for i in items] == [("pause:2026-12-14:a", "PAUSE", {"trip": "a"}, _at(10, 10))]
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_PAUSE_AFTER_LOSS_ENABLED", False)
    assert pw._pause_items("2026-12-14", [fresh], _at(10, 10, 30)) == []


# --- end to end in the watch ----------------------------------------------------------------------------------------

from tests.test_partner_broker_sync import kite, partner_app  # noqa: E402,F401
from tests.test_partner_watch import D, FUT, FakeBook, FakeMarket, _login, _market, _o, watch  # noqa: E402,F401


def _on(monkeypatch):
    for flag in ("PARTNER_WATCH_ENTRY_SIGNS_ENABLED", "PARTNER_WATCH_PAUSE_AFTER_LOSS_ENABLED",
                 "PARTNER_WATCH_LIMIT_HINT_ENABLED"):
        monkeypatch.setattr(pw.settings, flag, True)


class _MinuteMarket(FakeMarket):
    """The future's 1-minute bars from 09:15 (the option's otherwise)."""

    def __init__(self, base, minutes):
        super().__init__(option=base.option, futures=base.futures, quotes=base.quotes)
        self.minutes = minutes

    async def candles(self, contract, interval, start, end):
        if interval == "minute" and contract.tradingsymbol == FUT:
            self.calls.append((interval, contract.tradingsymbol))
            return self.minutes
        return await super().candles(contract, interval, start, end)


def _fut_minutes(closes):
    index = [datetime(2026, 10, 23, 9, 15) + timedelta(minutes=i) for i in range(len(closes))]
    return pd.DataFrame({"open": closes, "high": [c + 1 for c in closes], "low": [c - 1 for c in closes],
                         "close": closes, "volume": [1.0] * len(closes)}, index=pd.DatetimeIndex(index))


@pytest.mark.asyncio
async def test_watch_sends_a_pause_after_a_losing_sale_once(watch, kite, monkeypatch):
    _on(monkeypatch)
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_COACH_ENABLED", False)
    await _login()
    market = _market(D(10, 0))
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=80.0)]
    await pw.watch_tick(D(10, 0, 5), market=market)
    kite["orders"].append(_o("102", "SELL", D(10, 5), average_price=70.0))
    await pw.watch_tick(D(10, 5, 5), market=market)
    await pw.watch_tick(D(10, 5, 10), market=market)
    pauses = [m for m in watch if m["text"].startswith("⏸ −₹")]
    assert len(pauses) == 1
    assert pauses[0]["text"].startswith("⏸ −₹") and "NIFTY 22300 PE.\nWait 3 min, till 10:08" in pauses[0]["text"]


@pytest.mark.asyncio
async def test_a_buy_message_carries_its_signs_and_keeps_them(watch, kite, monkeypatch):
    """A put bought 1 min after a losing sale while the future fell 30 points in 5 minutes: after a loss (said by
    the plan's own warning) and chasing, with the partner's record; the signs are kept for the evening."""
    _on(monkeypatch)
    await _login()
    base = _market(D(10, 0))
    closes = [22560.0] * 47 + [22560 - 6 * i for i in range(1, 6)]         # 09:15-10:06, last five bars falling
    market = _MinuteMarket(base, _fut_minutes(closes))
    market.quotes[FUT] = {"bid": None, "ask": None, "ltp": 22560.0}         # flat at the first buy
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=80.0)]
    await pw.watch_tick(D(10, 0, 5), market=market)
    for task in list(pw._state.plan_tasks.values()):
        await task
    kite["orders"].append(_o("102", "SELL", D(10, 6), average_price=70.0))
    await pw.watch_tick(D(10, 6, 5), market=market)
    market.quotes[FUT] = {"bid": None, "ask": None, "ltp": closes[-1]}
    kite["orders"].append(_o("103", "BUY", D(10, 7), average_price=72.0))
    await pw.watch_tick(D(10, 7, 5), market=market)
    for task in list(pw._state.plan_tasks.values()):
        await task
    await pw.watch_tick(D(10, 7, 8), market=market)
    plans = [m["text"] for m in watch if "Entry signs" in m["text"]]
    assert len(plans) == 1
    text = plans[0]
    assert "⚠️ Entry signs: chasing: NIFTY ran 30 pts your way in the last 5 min." in text
    assert "📊 Your buys with any of these signs: −₹565 on average (606 trades)" in text
    assert "min after a −₹" not in text.split("⚠️ Entry signs")[1]          # the plan's own line says the loss
    with sqlite3.connect(pw.settings.DB_PATH) as conn:
        rows = conn.execute("SELECT key, value FROM partner_watch_state WHERE key LIKE 'entrysigns:%'").fetchall()
    kept = {key: json.loads(value) for key, value in rows}
    assert any(v["signs"] == ["AFTER_LOSS", "CHASING"] and v["index"] for v in kept.values())


@pytest.mark.asyncio
async def test_a_check_carries_the_signs_and_a_limit_price(watch, kite, monkeypatch):
    import fno_underlyings
    _on(monkeypatch)
    monkeypatch.setattr(fno_underlyings, "get_instruments_for", lambda name: FakeBook())
    await _login()
    base = _market(D(11, 0))
    market = _MinuteMarket(base, _fut_minutes([22500.0] * 105))            # flat: no index sign
    market.quotes[FUT] = {"bid": None, "ask": None, "ltp": 22500.0}
    kite["orders"] = [_o("101", "BUY", D(10, 40), average_price=80.0), _o("102", "SELL", D(10, 50), average_price=70.0)]
    await pw.watch_tick(D(11, 0, 0), market=market)
    assert await pw.answer_check(pw.settings.DB_PATH, "check 22300 pe", D(11, 0, 2), key="check:1",
                                 market=market) == "check"
    lines = watch[-1]["text"].splitlines()
    assert "✅ No entry sign now (chasing, against the day, after a loss, a switch of side). Your buys with none: " \
           "+₹685 on average (176 trades, Oct 27–Dec 14)." in lines
    assert ("💡 A limit buy at ₹75.05 (between bid ₹75 and ask ₹75.1) instead of market: ₹3 less on 65 if it fills."
            in lines)
    assert lines[-1] == pw.CHECK_NOTE


@pytest.mark.asyncio
async def test_signs_off_leaves_the_check_as_before(watch, kite, monkeypatch):
    import fno_underlyings
    monkeypatch.setattr(fno_underlyings, "get_instruments_for", lambda name: FakeBook())
    await _login()
    market = _market(D(11, 0))
    await pw.watch_tick(D(11, 0, 0), market=market)
    await pw.answer_check(pw.settings.DB_PATH, "check 22300 pe", D(11, 0, 2), key="check:1", market=market)
    text = watch[-1]["text"]
    assert "Entry sign" not in text and "💡" not in text


# --- [EQ02] the check's moment lines and a looser bare check --------------------------------------------------------

def test_index_signs_carry_the_raw_facts_for_the_moment_line():
    closes = [26000.0] * 45 + [26000.0 + 2 * i for i in range(1, 16)]       # +30 over the last 15 minutes
    found = pes.index_signs(_minutes(closes), side=1, at=_at(10, 15, 20), normal=14.0)
    assert (found["open"], found["high"], found["low"]) == (26000.0, 26031.0, 25999.0)
    assert (found["move5"], found["move15"]) == (10.0, 30.0)


def test_moment_line_says_where_the_index_is_without_a_lean():
    index = {"price": 25940.0, "vwap": 25912.0, "open": 25895.0, "high": 25960.0, "low": 25850.0,
             "move5": 6.0, "move15": 22.0, "normal": 13.1}
    assert pes.moment_line(index, "NIFTY", 1) == (
        "📍 NIFTY fut 25,940 · 28 over today's VWAP 25,912 (on your side) · 45 over the open · "
        "day 25,850–25,960 (upper part) · last 5 min +6, 15 min +22.")
    put = pes.moment_line(index | {"price": 25958.0, "move15": None}, "NIFTY", -1)
    assert "(against you)" in put and "(at the day's high)" in put and "15 min" not in put
    assert pes.moment_line(None, "NIFTY", 1) == "" and pes.moment_line({"open": None}, "NIFTY", 1) == ""
    for word in ("buy", "will", "likely", "expect"):
        assert word not in pes.moment_line(index, "NIFTY", 1).lower()


def test_time_value_line_out_of_and_in_the_money():
    from datetime import date
    today = date(2026, 12, 14)
    assert pes.time_value_line(125.6, 25950.0, "PE", 26063.0, date(2026, 12, 15), today, "NIFTY") == (
        "⏱ All ₹125.6 is time value: it goes to ₹0 by expiry (on 15 Dec) unless NIFTY ends under 25,950, "
        "about 113 pts away now.")
    assert pes.time_value_line(138.9, 25750.0, "CE", 25800.0, today, today, "NIFTY") == (
        "⏱ ₹138.9 is about ₹50 in the money and ₹88.9 time value; the time value goes to ₹0 by expiry "
        "(today at the close).")
    assert pes.time_value_line(52.0, 25750.0, "CE", 25800.0, today, today, "NIFTY") == ""   # almost all intrinsic
    assert pes.time_value_line(None, 25750.0, "CE", 25800.0, today, today, "NIFTY") == ""


@pytest.mark.parametrize("text, strike, kind, lots", [
    ("25750 ce 1lot", 25750.0, "CE", 1), ("26900 pe 1 lot", 26900.0, "PE", 1), ("25750 ce 1 lot.", 25750.0, "CE", 1),
    ("26900 pe, lot 2!", 26900.0, "PE", 2), ("25750CE", 25750.0, "CE", None), ("nifty 25750 call 2 lots", 25750.0,
                                                                                  "CE", 2)])
def test_a_bare_option_with_lots_is_a_check(text, strike, kind, lots):
    parsed = pw.parse_check(text)
    assert parsed is not None and not parsed["unclear"]
    assert (parsed["strike"], parsed["opt_type"], parsed["lots"]) == (strike, kind, lots)


@pytest.mark.parametrize("text", ["b 22300 pe 75", "ok", "75.5", "sold 25750 ce", "25750 ce bought at 120"])
def test_other_chat_and_trade_reports_are_not_checks(text):
    assert pw.parse_check(text) is None


@pytest.mark.asyncio
async def test_a_check_carries_the_moment_and_the_time_value(watch, kite, monkeypatch):
    import fno_underlyings
    _on(monkeypatch)
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_CHECK_MOMENT_ENABLED", True)
    monkeypatch.setattr(fno_underlyings, "get_instruments_for", lambda name: FakeBook())
    await _login()
    base = _market(D(11, 0))
    market = _MinuteMarket(base, _fut_minutes([22500.0] * 105))
    market.quotes[FUT] = {"bid": None, "ask": None, "ltp": 22500.0}
    await pw.watch_tick(D(11, 0, 0), market=market)
    await pw.answer_check(pw.settings.DB_PATH, "22300 pe 1 lot", D(11, 0, 2), key="check:1", market=market)
    lines = watch[-1]["text"].splitlines()
    moment = next(line for line in lines if line.startswith("📍 "))
    assert moment.startswith("📍 NIFTY fut 22,500 · at today's VWAP 22,500 · at the open · day 22,499–22,501")
    assert any(line.startswith("⏱ All ₹75.1 is time value: it goes to ₹0 by expiry (on 27 Oct) unless NIFTY ends "
                               "under 22,300") for line in lines)
    assert lines.index(moment) < len(lines) - 1 and lines[-1] == pw.CHECK_NOTE


@pytest.mark.asyncio
async def test_the_moment_lines_off_leave_the_check_without_them(watch, kite, monkeypatch):
    import fno_underlyings
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_CHECK_MOMENT_ENABLED", False)
    monkeypatch.setattr(fno_underlyings, "get_instruments_for", lambda name: FakeBook())
    await _login()
    market = _market(D(11, 0))
    await pw.watch_tick(D(11, 0, 0), market=market)
    await pw.answer_check(pw.settings.DB_PATH, "22300 pe", D(11, 0, 2), key="check:1", market=market)
    assert "📍" not in watch[-1]["text"] and "⏱" not in watch[-1]["text"]
