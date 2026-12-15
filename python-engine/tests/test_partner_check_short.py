"""[CQ01 2026-12-15] The short check: target, stop, the 30-minute range, a measured confidence (NIFTY 2019-26
target-first shares at these distances, against break-even with costs) and why; "more" gives the full check."""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest
import pytz

import partner_check_short as pcs
import partner_market_lines as pml
import partner_watch as pw

IST = pytz.timezone("Asia/Kolkata")
AT = IST.localize(datetime(2026, 12, 15, 11, 0))


def _plan(**kw) -> pw.Plan:
    base = dict(entry=100.0, qty=65, stop=90.0, stop_basis="INDEX", stop_index=25980.0, target=118.0,
                target_index=26036.0, fut=26000.0, atr=20.0, delta=0.5, loss=700.0, cash=50000.0, loss_pct=0.014)
    base.update(kw)
    return pw.Plan(**base)


# --- the table ------------------------------------------------------------------------------------------------------

def test_odds_are_the_studys_shares_at_its_points_and_interpolate_between():
    i, j = pcs.STOPS.index(1.0), pcs.TARGETS.index(1.75)
    assert pcs.odds(1.0, 1.75, 60) == pytest.approx(pcs.ODDS[-1][i][j])
    assert pcs.odds(1.0, 1.75, 60) == pytest.approx((0.299, 0.569))          # the plan's own cell, all years
    lo, hi = pcs.odds(1.0, 1.5, 60), pcs.odds(1.0, 2.0, 60)
    mid = pcs.odds(1.0, 1.75, 60)
    assert hi[0] < mid[0] < lo[0]                                            # a farther target comes first less
    assert pcs.odds(0.05, 9.0, 60) == pytest.approx(pcs.ODDS[-1][0][-1])     # held at the table's ends
    assert pcs.odds(0, 1.0, 60) is None and pcs.odds(1.0, float("nan"), 60) is None


def test_every_cell_is_a_share_and_target_plus_stop_never_exceed_one():
    for window in pcs.ODDS:
        for row in window:
            for pt, ps in row:
                assert 0 <= pt <= 1 and 0 <= ps <= 1 and pt + ps <= 1.0001


def test_window_is_the_next_hour_or_to_15_30():
    assert pcs.window_minutes(AT) == 60
    assert pcs.window_minutes(AT.replace(hour=15, minute=0)) == 30
    assert pcs.window_minutes(AT.replace(hour=15, minute=40)) == 0


# --- the confidence -------------------------------------------------------------------------------------------------

def test_confidence_against_break_even_with_costs():
    low = pcs.confidence("NIFTY", _plan(), qty=65, exchange="NFO", now=AT, opt_type="CE")
    assert low["stop_atr"] == 1.0 and low["target_atr"] == 1.8 and low["window"] == 60
    assert low["q"] == pytest.approx(low["pt"] / (low["pt"] + low["ps"]), abs=0.002)
    assert low["be"] == pytest.approx(700 / (700 + low["gain"]), abs=0.001)
    assert low["label"] == "LOW" and low["q"] <= low["be"] - pcs.MARGIN
    good = pcs.confidence("NIFTY", _plan(loss=300.0), qty=65, exchange="NFO", now=AT, opt_type="CE")
    assert good["label"] == "GOOD" and good["q"] >= good["be"] + pcs.MARGIN
    fair_loss = good["q"] / (1 - good["q"]) * good["gain"]                   # break-even right at the share
    fair = pcs.confidence("NIFTY", _plan(loss=fair_loss), qty=65, exchange="NFO", now=AT, opt_type="CE")
    assert fair["label"] == "FAIR"
    assert (fair["stop_level"], fair["target_level"]) == (25980.0, 26036.0)


def test_confidence_for_a_put_and_a_swing_stop_moves_the_option_back_to_the_index():
    put = _plan(stop_basis="SWING", stop_index=None, target_index=None, delta=-0.5, stop=90.0, target=118.0)
    conf = pcs.confidence("NIFTY", put, qty=65, exchange="NFO", now=AT, opt_type="PE")
    assert conf["stop_atr"] == 1.0 and conf["target_atr"] == 1.8                 # 10/0.5/20 and 18/0.5/20
    assert (conf["stop_level"], conf["target_level"]) == (26020.0, 25964.0)


def test_no_confidence_without_what_it_needs():
    assert "SENSEX" in pcs.confidence("SENSEX", _plan(), qty=20, exchange="BFO", now=AT, opt_type="CE")["missing"]
    assert pcs.confidence("NIFTY", _plan(stop=None), qty=65, exchange="NFO", now=AT, opt_type="CE")["label"] is None
    assert pcs.confidence("NIFTY", _plan(fut=None), qty=65, exchange="NFO", now=AT, opt_type="CE")["label"] is None
    late = pcs.confidence("NIFTY", _plan(), qty=65, exchange="NFO", now=AT.replace(hour=15, minute=28), opt_type="CE")
    assert late["label"] is None and "close" in late["missing"]
    assert pcs.confidence_line(late).startswith("📊 Confidence: too close to the close")
    under = pcs.confidence("NIFTY", _plan(target=99.0, target_index=None, delta=0.5), qty=65, exchange="NFO",
                           now=AT, opt_type="CE")
    assert under["label"] is None                    # a target under the price cannot be measured as a target


def test_confidence_lines():
    low = pcs.confidence("NIFTY", _plan(), qty=65, exchange="NFO", now=AT, opt_type="CE")
    line = pcs.confidence_line(low)
    assert line.startswith(f"📊 Confidence LOW: the target came first {round(low['q'] * 100)} in 100 (NIFTY 2019–26")
    assert f"it needs {round(low['be'] * 100)} to pay with costs" in line
    late = pcs.confidence("NIFTY", _plan(), qty=65, exchange="NFO", now=AT.replace(hour=15, minute=5), opt_type="CE")
    assert "Neither came within 25 min" in pcs.confidence_line(late)


# --- why ------------------------------------------------------------------------------------------------------------

def test_reasons_most_important_first_and_at_most_three():
    plan = _plan(stop_index=25990.0, loss_pct=0.2, delta=0.2)
    conf = pcs.confidence("NIFTY", plan, qty=65, exchange="NFO", now=AT, opt_type="CE")
    found = pcs.reasons(plan, conf, qty=65, exchange="NFO", quote={"bid": 99.0, "ask": 100.0}, strike=26000.0,
                        opt_type="CE", expires_today=True, after_loss={"minutes": 2, "loss": 1500.0}, usual=None)
    assert found == ["2 min after a −₹1,500 loss", "the stop loses 20% of your cash",
                     "stop only 0.5 normal moves away: noise alone reaches that within an hour about 8 in 10 times "
                     "or more"]
    rest = pcs.reasons(plan, conf, qty=65, exchange="NFO", quote={"bid": 99.0, "ask": 100.0}, strike=26000.0,
                       opt_type="CE", expires_today=True, after_loss=None, usual=None, limit=9)
    assert "expires today: its ₹100 time value goes to ₹0 by the close" in rest
    assert any(r.startswith("far from the money: ₹4.0 per normal NIFTY move") for r in rest)
    assert pcs.reasons(_plan(), None, qty=65, exchange="NFO", quote=None, strike=25900.0, opt_type="CE",
                       expires_today=False, after_loss=None, usual=None) == []


def test_why_line_says_the_coin_flip_when_nothing_else_stands_out():
    low = pcs.confidence("NIFTY", _plan(), qty=65, exchange="NFO", now=AT, opt_type="CE")
    assert pcs.why_line(low, []).startswith("❓ Why: at these levels the target comes first about 1 in 3")
    assert pcs.why_line(low, ["a", "b"]) == "❓ Why: a · b."
    assert pcs.why_line({"label": "GOOD"}, []) == ""


def test_rules_line_from_the_sv01_block():
    assert pcs.rules_line(["🤖 Sentinel's rules: they start at 09:45."], None, "CE") == \
        "🤖 Sentinel's rules: they start at 09:45."
    fired = ["🤖 Sentinel's rules for a put (its look at 11:50): ✅ a",
             "✅ Pullback fires for puts: its stop NIFTY 25,998, target 25,805, out after 120 min."]
    assert pcs.rules_line(fired, None, "PE") == "🤖 Sentinel's rules: ✅ Pullback fires for puts now."
    none = ["🤖 Sentinel's rules for a call (its look at 11:50): ✅ a", "• Pullback: ❌ b"]
    summary = {"rules": {"TPB": {"met": 2, "of": 4}, "ORB": {"met": 3, "of": 4}}}
    assert pcs.rules_line(none, summary, "CE") == "🤖 Sentinel's rules: none fire for a call now (closest: 3 of 4 met)."
    assert pcs.rules_line([], summary, "CE") == ""


def test_short_text_is_short_and_ends_with_more():
    plan = _plan()
    conf = pcs.confidence("NIFTY", plan, qty=65, exchange="NFO", now=AT, opt_type="CE")
    text = pcs.short_text("🔎 Check: NIFTY 26000 CE (15 Dec) · 1 lot (65) at ₹100.", plan, conf,
                          why=pcs.why_line(conf, []), range_=pcs.range_text("NIFTY", plan),
                          rules="🤖 Sentinel's rules: none fire for a call now.")
    lines = text.splitlines()
    assert lines[1] == "🎯 Target ₹118 · 🛑 Stop ₹90 (−₹700 with charges, 1% of your cash)."
    assert lines[2] == "📐 Next 30 min: this option ≈₹86–₹114 (NIFTY fut 25,973–26,027, 2 in 3 times)."
    assert lines[3].startswith("📊 Confidence LOW") and lines[4].startswith("❓ Why:")
    assert lines[-1] == pcs.MORE_HINT and len(lines) == 7
    assert "buy" not in " ".join(lines[1:-1]).lower()


# --- the evening score ----------------------------------------------------------------------------------------------

def _bars(rows):
    start = datetime(2026, 12, 15, 11, 0)
    return [(start + timedelta(minutes=5 * i), h, l, c) for i, (h, l, c) in enumerate(rows)]


def test_score_confidence_what_came_first():
    rec = {"q": 0.34, "be": 0.38, "label": "LOW", "side": "CE", "window": 60, "stop_level": 25980.0,
           "target_level": 26036.0, "at": AT.isoformat()}
    flat = [(26010, 25990, 26000)] * 14
    assert pml.score_confidence(rec, _bars([(26010, 25990, 26000), (26040, 25995, 26030)] + flat))["hit"] == "TARGET"
    assert pml.score_confidence(rec, _bars([(26010, 25990, 26000), (26010, 25975, 25990)] + flat))["hit"] == "STOP"
    assert pml.score_confidence(rec, _bars([(26010, 25990, 26000), (26040, 25975, 26000)] + flat))["hit"] == "STOP"
    assert pml.score_confidence(rec, _bars(flat))["hit"] == "NEITHER"
    assert pml.score_confidence(rec, _bars(flat[:5])) is None                  # its hour is not over yet
    put = {**rec, "side": "PE", "stop_level": 26020.0, "target_level": 25964.0}
    assert pml.score_confidence(put, _bars([(26010, 25990, 26000), (26000, 25960, 25970)] + flat))["hit"] == "TARGET"


def test_scorecard_line_for_the_confidence():
    days = {"2026-12-15": {"confidence": [{"q": 0.34, "hit": "TARGET"}, {"q": 0.30, "hit": "STOP"},
                                          {"q": 0.36, "hit": "NEITHER"}]}}
    lines = pml.render_scorecard(days)
    assert ("• Check confidence: 3 checks, a level reached within the hour on 2; they said the target first 32% on "
            "average, it came first on 1 of 2 (50%) (judge it over 30+ checks).") in lines


# --- in the check ---------------------------------------------------------------------------------------------------

from tests.test_partner_broker_sync import kite, partner_app  # noqa: E402,F401
from tests.test_partner_watch import D, FakeBook, _login, _market, watch  # noqa: E402,F401


@pytest.mark.asyncio
async def test_the_check_replies_short_and_more_gives_the_full_one(watch, kite, monkeypatch):
    import fno_underlyings
    monkeypatch.setattr(fno_underlyings, "get_instruments_for", lambda name: FakeBook())
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_COACH_ENABLED", False)
    await _login()
    market = _market(D(11, 0))
    await pw.watch_tick(D(11, 0, 0), market=market)
    await pw.answer_check(pw.settings.DB_PATH, "22300 pe", D(11, 0, 2), key="check:1", market=market)
    full = watch[-1]["text"]
    assert full.splitlines()[-1] == pw.CHECK_NOTE                            # off: the full check as before
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_CHECK_SHORT_ENABLED", True)
    await pw.answer_check(pw.settings.DB_PATH, "22300 pe", D(11, 0, 4), key="check:2", market=market)
    short = watch[-1]["text"].splitlines()
    assert short[0] == full.splitlines()[0]
    assert short[1].startswith("🎯 Target ") or short[1].startswith("🛑 ")
    assert any(line.startswith("📊 Confidence") for line in short)
    assert short[-1] == pcs.MORE_HINT and len(short) <= 8
    import aiosqlite
    import json
    async with aiosqlite.connect(pw.settings.DB_PATH) as db:
        ctx = json.loads((await (await db.execute(
            "SELECT context FROM partner_watch_messages WHERE message_key LIKE '%check:2%'")).fetchone())[0])
    assert ctx["full"].splitlines()[-1] == pw.CHECK_NOTE
    await pw.answer_check(pw.settings.DB_PATH, "more", D(11, 0, 20), key="more:1", market=market)
    more = watch[-1]["text"]
    assert more.startswith("🔎 The full check of NIFTY 22300 PE, as worked out at 11:00:04:\n🔎 Check: ")
    assert more.splitlines()[-1] == pw.CHECK_NOTE
