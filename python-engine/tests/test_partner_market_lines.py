"""[HL01 2026-12-11] Market lines: the check's calibrated NIFTY range, the stop's odds of being reached by normal
moves, no claimed direction; each open trade's exit line (Sentinel's trail rule on the future) in sell-type warnings,
one message when a 5-min close crosses an armed trail; the owner's evening scorecard. Messages only."""
import json
import sqlite3
from datetime import datetime, timedelta

import pytest

import partner_market_lines as pml
import partner_watch as pw
from partner_watch import Plan

T0 = datetime(2026, 12, 11, 12, 0)


def _bars(closes, start=T0, spread=2.0):
    """5-min bars (start, high, low, close) from closes, each bar's high/low ``spread`` around its close."""
    return [(start + timedelta(minutes=5 * i), c + spread, c - spread, c) for i, c in enumerate(closes)]


# --- the frozen calibration -------------------------------------------------------------------------------------------

def test_band_is_the_frozen_68_and_90_percent_widths():
    b = pml.band(25_000.0, 20.0)
    assert (b["lo68"], b["hi68"]) == pytest.approx((25_000 - 27.2, 25_000 + 27.2))
    assert (b["lo90"], b["hi90"]) == pytest.approx((25_000 - 49.8, 25_000 + 49.8))


def test_touch_odds_interpolate_and_hold_at_the_ends():
    assert pml.touch_odds(0.1) == pytest.approx(0.79)
    assert pml.touch_odds(1.0) == pytest.approx(0.59)
    assert pml.touch_odds(1.25) == pytest.approx((0.59 + 0.42) / 2)
    assert pml.touch_odds(9.0) == pytest.approx(0.07)
    odds = [pml.touch_odds(d / 4) for d in range(0, 20)]
    assert odds == sorted(odds, reverse=True)                     # farther is never likelier


# --- the check's lines ------------------------------------------------------------------------------------------------

def test_range_line_for_nifty_with_the_option_moved_by_delta():
    line = pml.range_line("NIFTY", 25_780.4, 29.64, price=125.75, delta=0.48)
    assert line.startswith("📐 A normal 5-min move: NIFTY fut 30 pts.")
    assert "25,740–25,821 (2 in 3 times; 9 in 10: 25,707–25,854)" in line
    assert "This option then ≈₹106–₹145." in line


def test_range_line_for_a_put_orders_the_option_range():
    line = pml.range_line("NIFTY", 25_000.0, 20.0, price=100.0, delta=-0.5)
    assert "≈₹86–₹114" in line                                  # 100 ± 0.5 x 27.2


@pytest.mark.parametrize("underlying, fut, atr", [("SENSEX", 80_000.0, 50.0), ("NIFTY", None, 20.0),
                                                  ("NIFTY", 25_000.0, None), ("NIFTY", 25_000.0, 0.0)])
def test_no_range_line_without_a_calibrated_index_and_its_numbers(underlying, fut, atr):
    assert pml.range_line(underlying, fut, atr, price=100.0, delta=0.5) == ""


def test_stop_distance_from_the_index_stop_or_the_option_stop_by_delta():
    assert pml.stop_distance(fut=25_780.0, atr=30.0, stop_index=25_740.0, basis="INDEX") == pytest.approx(40 / 30)
    # a SWING stop ₹12 under a ₹100 buy with delta 0.4: 30 index points
    assert pml.stop_distance(fut=25_780.0, atr=30.0, stop_index=None, basis="SWING", entry=100.0, stop=88.0,
                             delta=0.4) == pytest.approx(1.0)
    assert pml.stop_distance(fut=25_780.0, atr=30.0, stop_index=None, basis="PREMIUM") is None


def test_stop_odds_line_says_how_often_normal_moves_get_there():
    assert pml.stop_odds_line("NIFTY", 1.0) == ("🎲 Your plan stop is 1.0 normal moves away: NIFTY reaches a level "
                                                "that far within an hour about 6 in 10 times.")
    assert "The card's stop" in pml.stop_odds_line("NIFTY", 2.0, card=True)
    assert "about 8 in 10 times or more" in pml.stop_odds_line("NIFTY", 0.2)
    assert pml.stop_odds_line("SENSEX", 1.0) == "" and pml.stop_odds_line("NIFTY", None) == ""


def test_no_line_claims_a_direction():
    texts = [pml.NO_LEAN, pml.range_line("NIFTY", 25_000.0, 20.0, price=100.0, delta=0.5),
             pml.stop_odds_line("NIFTY", 1.0)]
    assert "no reliable lean" in pml.NO_LEAN
    for text in texts:
        assert not any(word in text.lower() for word in ("should go up", "will go", "buy now", "likely up"))


# --- the exit line --------------------------------------------------------------------------------------------------

def test_exit_line_is_the_index_stop_until_the_target_is_reached():
    line = pml.exit_line(side="CE", fut0=25_000.0, atr=20.0, stop_index=24_970.0, target_index=25_054.0,
                         bars=_bars([25_010, 25_040, 25_020]))              # best 25,042: under the target
    assert line == {"level": 24_970.0, "armed": False, "best": 25_042.0, "side": "CE"}


def test_exit_line_trails_two_atr_under_the_best_once_armed_and_never_falls():
    bars = _bars([25_030, 25_060, 25_100, 25_070])                         # best 25,102, armed at 25,062
    line = pml.exit_line(side="CE", fut0=25_000.0, atr=20.0, stop_index=24_970.0, target_index=25_054.0, bars=bars)
    assert line["armed"] and line["best"] == 25_102.0 and line["level"] == pytest.approx(25_062.0)


def test_exit_line_mirrors_for_a_put():
    bars = _bars([24_970, 24_940, 24_900, 24_930])                         # low 24,898
    line = pml.exit_line(side="PE", fut0=25_000.0, atr=20.0, stop_index=25_030.0, target_index=24_946.0, bars=bars)
    assert line["armed"] and line["best"] == 24_898.0 and line["level"] == pytest.approx(24_938.0)


def test_the_trail_never_goes_under_the_stop():
    bars = _bars([25_060], spread=0.0)                                       # just armed: 25,060 - 40 < the stop
    line = pml.exit_line(side="CE", fut0=25_000.0, atr=20.0, stop_index=25_030.0, target_index=25_054.0, bars=bars)
    assert line["armed"] and line["level"] == 25_030.0


def test_first_cross_is_the_first_close_past_the_armed_trail():
    bars = _bars([25_060, 25_100, 25_080, 25_050, 25_040])                  # trail 25,062 from the 25,102 best
    cross = pml.first_cross(side="CE", fut0=25_000.0, atr=20.0, stop_index=24_970.0, target_index=25_054.0, bars=bars)
    assert cross["close"] == 25_050 and cross["level"] == pytest.approx(25_062.0)
    assert cross["end"] == T0 + timedelta(minutes=20)


def test_no_armed_cross_before_the_target_unless_asked():
    bars = _bars([25_010, 24_960])                                          # under the stop, never armed
    kw = dict(side="CE", fut0=25_000.0, atr=20.0, stop_index=24_970.0, target_index=25_054.0, bars=bars)
    assert pml.first_cross(**kw) is None
    assert pml.first_cross(**kw, armed_only=False)["level"] == 24_970.0


def test_line_text_on_each_side_of_the_line():
    armed = {"level": 25_062.0, "armed": True, "best": 25_102.0, "side": "CE"}
    above = pml.line_text("NIFTY 25000 CE", "NIFTY fut", armed, 25_080.0, 25_054.0)
    assert above == ("📏 NIFTY 25000 CE: NIFTY fut 25,080, 18 pts above its exit line 25,062 (2 normal moves under "
                     "the best, 25,102): Sentinel's own trades don't sell on a pullback before such a line.")
    past = pml.line_text("NIFTY 25000 CE", "NIFTY fut", armed, 25_050.0, 25_054.0)
    assert "past its exit line 25,062" in past and "on a 5-min close past it" in past
    stop = {"level": 24_970.0, "armed": False, "best": 25_010.0, "side": "PE"}
    assert "the plan's index stop; it trails once 24,946 is reached" in pml.line_text("p", "NIFTY fut", stop,
                                                                                      24_960.0, 24_946.0)


def test_cross_text_names_the_bar_the_level_and_leaves_the_call_to_the_partner():
    text = pml.cross_text("NIFTY 25750 CE", "NIFTY fut", {"side": "CE", "level": 25_992.7, "best": 26_052.0,
                                                          "close": 25_984.3, "end": datetime(2026, 12, 11, 14, 30)})
    assert text == ("📏 NIFTY 25750 CE: the 5-min bar to 14:30 closed at NIFTY fut 25,984, under its exit line "
                    "25,993 (2 normal moves under its best since your buy, 26,052). Sentinel sells its own trades "
                    "here. Your call.")


# --- the scorecard ----------------------------------------------------------------------------------------------------

def test_score_range_against_the_close_30_minutes_later():
    bars = _bars([25_000 + i for i in range(12)])
    rec = {"fut": 25_000.0, "atr": 20.0, "at": T0.isoformat()}
    scored = pml.score_range(rec, bars)
    assert scored == {"in68": True, "in90": True, "then": 25_006}
    assert pml.score_range({**rec, "at": (T0 + timedelta(minutes=50)).isoformat()}, bars) is None   # not over yet


def test_score_position_compares_the_line_exit_with_the_partners():
    bars = _bars([25_030, 25_060, 25_100, 25_080, 25_050, 25_040], start=T0 + timedelta(minutes=5))
    plan = {"fut": 25_000.0, "atr": 20.0, "stop_index": 24_970.0, "target_index": 25_054.0}
    trip = {"tradingsymbol": "NIFTY26D1525000CE", "first_at": T0.isoformat(),
            "closed_at": (T0 + timedelta(minutes=7)).isoformat()}                   # sold in the 25,030 bar
    scored = pml.score_position(plan, trip, bars)
    assert scored["crossed"] and scored["armed"] and scored["line_fut"] == 25_050
    assert scored["your_fut"] == 25_030 and scored["gain"] == 20.0


def test_score_warning_in_the_open_trades_favour():
    bars = _bars([25_000 + 5 * i for i in range(14)])
    up = pml.score_warning(T0.isoformat(), "CE", bars)
    down = pml.score_warning(T0.isoformat(), "PE", bars)
    assert up["favour"] == 55.0 and down["favour"] == -55.0


def test_render_scorecard_lines():
    days = {"2026-12-11": {"ranges": [{"in68": True, "in90": True}, {"in68": False, "in90": True}],
                           "positions": [{"gain": 20.0}, {"gain": -5.0}],
                           "warnings": [{"favour": 10.0}, {"favour": -3.0}]}}
    assert pml.render_scorecard(days) == [
        "📏 Market lines, 2026-12-11:",
        "• Check ranges: 1/2 inside the 2-in-3 band (expect ~68%), 2/2 inside the 9-in-10 band (expect ~90%).",
        "• Exit line vs the partner's exits: 2 trades, the line's exit better on 1; net +15 index pts for the line "
        "(held to the close when never crossed; no option prices or costs; one day decides nothing).",
        "• Sell warnings while trades were open: 2; an hour later the index had moved further their way on 1."]


def _db(tmp_path):
    path = str(tmp_path / "lines.db")
    db = sqlite3.connect(path)
    db.executescript(pw._DDL)
    for table, cols in pw._ADDED_COLS.items():
        for name, kind in cols:
            try:
                db.execute(f"ALTER TABLE {table} ADD COLUMN {name} {kind}")
            except sqlite3.OperationalError:
                pass
    return path, db


def test_score_days_reads_the_stored_day(tmp_path):
    path, db = _db(tmp_path)
    day = "2026-12-11"
    frame_rows = [[(T0 + timedelta(minutes=5 * i)).strftime("%Y-%m-%d %H:%M:%S"), 25_002 + 10 * i, 24_998 + 10 * i,
                   25_000 + 10 * i] for i in range(16)]
    db.execute("INSERT INTO partner_watch_state VALUES(?,?,?)", (pml.store_key(day, "NIFTY"), json.dumps(frame_rows),
                                                                  "x"))
    at = "2026-12-11T12:00:00+05:30"
    db.execute("INSERT INTO partner_watch_messages(message_key,session_date,kind,created_at,sent,text,context,sent_at)"
               " VALUES('c1',?, 'CHECK', ?, 1, 't', ?, ?)",
               (day, at, json.dumps({"market": {"underlying": "NIFTY", "fut": 25_000.0, "atr": 20.0, "at": at}}), at))
    db.execute("INSERT INTO partner_watch_messages(message_key,session_date,kind,created_at,sent,text,context,sent_at)"
               " VALUES('l1',?, 'LEVEL', ?, 1, 't', ?, ?)", (day, "2026-12-11T12:10:00+05:30",
                                                            json.dumps({"level": "DOWN10"}), "2026-12-11T12:10:00+05:30"))
    db.execute("INSERT INTO partner_watch_messages(message_key,session_date,kind,created_at,sent,text,context,sent_at)"
               " VALUES('u1',?, 'LEVEL', ?, 1, 't', ?, ?)", (day, "2026-12-11T12:11:00+05:30",
                                                            json.dumps({"level": "UP25"}), "2026-12-11T12:11:00+05:30"))
    db.execute("INSERT INTO partner_watch_trips(session_date,position_key,exchange,tradingsymbol,product,first_at,"
               "closed_at,bought,sold,orders,exact,carried,updated_at) VALUES(?,?,?,?,?,?,?,65,65,2,1,0,'x')",
               (day, "p1", "NFO", "NIFTY26D1525000CE", "MIS", "2026-12-11T12:01:00+05:30",
                "2026-12-11T12:31:00+05:30"))
    db.execute("INSERT INTO partner_watch_plan_versions VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
               ("p1", 1, day, "NFO", "NIFTY26D1525000CE", "x", "BUY", 65, 100.0, 65, 0, "[]",
                json.dumps({"fut": 25_000.0, "atr": 20.0, "stop_index": 24_970.0, "target_index": 25_054.0})))
    db.commit()
    days = pml.score_days(path, day, day)
    got = days[day]
    assert got["ranges"] == [{"in68": False, "in90": False, "then": 25_060}]     # a 3-ATR move in 30 minutes
    assert len(got["warnings"]) == 1 and got["warnings"][0]["favour"] > 0       # DOWN10 only, not UP25
    assert got["positions"][0]["gain"] > 0                                       # the line held it longer
    lines = pml.scorecard_lines(path, day)
    assert lines[0] == "📏 Market lines, 2026-12-11:"


# --- in the watch ----------------------------------------------------------------------------------------------------

def _plan(**kw):
    base = dict(entry=125.75, qty=65, stop=110.0, stop_basis="INDEX", stop_index=25_740.0, loss=1_000.0, cash=20_000.0,
                target=160.0, target_index=25_874.4, fut=25_780.4, atr=29.64, delta=0.48, swing=8.0)
    base.update(kw)
    return Plan(**base)


def test_check_text_carries_the_market_lines_after_the_facts(monkeypatch):
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_MARKET_LINES_ENABLED", True)
    lines, market = pw._check_market_lines("NIFTY", _plan(), card_stop=False, now=pw.IST.localize(T0))
    assert [line.split(" ", 1)[0] for line in lines] == ["📐", "🎲", "↕️"]
    assert market["fut"] == 25_780.4 and market["atr"] == 29.64 and market["stop_atr"] == pytest.approx(1.36, abs=0.01)
    text = pw.check_text("NIFTY 25750 CE", None, _plan(), None, lots=1, qty=65, given=125.75, future="NIFTY future",
                         opt_type="CE", market_lines=lines)
    body = text.split("\n")
    assert body.index(lines[0]) < body.index(lines[2]) < body.index(pw.CHECK_NOTE)


def test_sensex_check_gets_only_the_no_lean_line(monkeypatch):
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_MARKET_LINES_ENABLED", True)
    lines, market = pw._check_market_lines("SENSEX", _plan(fut=80_000.0, atr=50.0), card_stop=False,
                                           now=pw.IST.localize(T0))
    assert lines == [pml.NO_LEAN] and market is None


def test_market_lines_off_leaves_the_check_as_before(monkeypatch):
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_MARKET_LINES_ENABLED", False)
    assert pw._check_market_lines("NIFTY", _plan(), card_stop=False, now=pw.IST.localize(T0)) == ([], None)


@pytest.mark.asyncio
async def test_hold_message_only_while_the_trade_is_open():
    view = pw.View(day="2026-12-11", at=pw.IST.localize(T0), rows=[], trips=[], holdings=[])
    assert await pw._b_hold("db", {"episode": "2026-12-11:k", "text": "x"}, view, pw.IST.localize(T0)) is None


@pytest.mark.asyncio
async def test_lines_note_is_empty_when_off_or_nothing_is_open(monkeypatch):
    view = pw.View(day="2026-12-11", at=pw.IST.localize(T0), rows=[], trips=[], holdings=[])
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_MARKET_LINES_ENABLED", True)
    assert await pw._lines_note("db", view, pw.IST.localize(T0)) == ""
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_MARKET_LINES_ENABLED", False)
    assert await pw._lines_note("db", None, pw.IST.localize(T0)) == ""


# --- end to end in the watch ------------------------------------------------------------------------------------------

from tests.test_partner_broker_sync import kite, partner_app  # noqa: E402,F401
from tests.test_partner_watch import D, FUT, _futures, _login, _market, _o, watch  # noqa: E402,F401


def _after_buy(plan, *, start, closes):
    """5-minute future bars from ``start`` (naive IST) at the given closes, each 4 points high to low."""
    import pandas as pd
    index = [start + timedelta(minutes=5 * i) for i in range(len(closes))]
    return pd.DataFrame({"open": closes, "high": [c + 2 for c in closes], "low": [c - 2 for c in closes],
                         "close": closes, "volume": [1.0] * len(closes)}, index=pd.DatetimeIndex(index))


@pytest.mark.asyncio
async def test_watch_tells_a_crossed_armed_trail_once_while_the_trade_is_open(watch, kite, monkeypatch):
    """A 22300 PE bought at 10:00: the future falls past the plan's target (arming the trail), then a 5-min close
    2 ATR over its low is told once, with the level, the low and the bar."""
    import pandas as pd
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_MARKET_LINES_ENABLED", True)
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_EXIT_LINE_ALERT_ENABLED", True)
    await _login()
    market = _market(D(10, 0))
    await pw.watch_tick(D(9, 59, 55), market=market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=75.0)]
    await pw.watch_tick(D(10, 0, 5), market=market)
    for task in list(pw._state.plan_tasks.values()):
        await task
    plan = next(iter(pw._state.planned.values()))["plan"]
    assert plan.stop_index > plan.fut > plan.target_index                   # a put's levels
    low = plan.target_index - 10
    trail = low + 2 * plan.atr
    history = market.futures[market.futures.index < pd.Timestamp(2026, 10, 23, 10, 5)]
    market.futures = pd.concat([history, _after_buy(plan, start=datetime(2026, 10, 23, 10, 5),
                                                    closes=[low + 2, trail + 5])])
    market.quotes[FUT] = {"bid": None, "ask": None, "ltp": trail + 5}
    await pw.watch_tick(D(10, 15, 6), market=market)
    await pw._state.line_task
    await pw.watch_tick(D(10, 15, 8), market=market)
    holds = [m for m in watch if "exit line" in m["text"]]
    assert len(holds) == 1
    text = holds[0]["text"]
    assert text.startswith("📏 NIFTY 22300 PE: the 5-min bar to 10:15 closed at NIFTY fut")
    assert f"over its exit line {trail:,.0f}" in text and f"its low since your buy, {low:,.0f}" in text
    await pw.watch_tick(D(10, 20, 6), market=market)                       # the next bar: not told again
    if pw._state.line_task is not None:
        await pw._state.line_task
    await pw.watch_tick(D(10, 20, 8), market=market)
    assert len([m for m in watch if "exit line" in m["text"]]) == 1


@pytest.mark.asyncio
async def test_a_warning_carries_the_open_trades_exit_line(watch, kite, monkeypatch):
    """Before the target: the line is the plan's index stop, and the note says how far the future is from it."""
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_MARKET_LINES_ENABLED", True)
    await _login()
    market = _market(D(10, 0))
    await pw.watch_tick(D(9, 59, 55), market=market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=75.0)]
    await pw.watch_tick(D(10, 0, 5), market=market)
    for task in list(pw._state.plan_tasks.values()):
        await task
    plan = next(iter(pw._state.planned.values()))["plan"]
    note = await pw._lines_note(settings_db(), pw._state.view, D(10, 0, 30))
    last = float(market.futures["close"].iloc[-1])                         # no current quote: the latest bar
    assert note == (f"📏 NIFTY 22300 PE: NIFTY fut {last:,.0f}, {plan.stop_index - last:,.0f} pts under its exit line "
                    f"{plan.stop_index:,.0f} (the plan's index stop; it trails once {plan.target_index:,.0f} is "
                    f"reached): Sentinel's own trades don't sell on a pullback before such a line.")
    text, _summary, _kb = await pw._b_day(settings_db(), {"step": 0}, pw._state.view, D(10, 0, 30)) or (None,) * 3
    assert text is None or text.endswith(note)


def settings_db():
    return pw.settings.DB_PATH
