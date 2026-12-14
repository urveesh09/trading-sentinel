"""[SV01 2026-12-14] The check's "Sentinel's rules": the main book's four entry rules for the partner's side, at the
moment of the check, on the F&O scan's own data. The conditions must say "all met" exactly when the engine's own
function fires for that side."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import pytest
import pytz

import partner_strategy_view as psv
import partner_watch as pw
from config import settings

IST = pytz.timezone("Asia/Kolkata")


def _frame(days: int, seed: int, *, start=datetime(2026, 11, 2), base=25000.0, trend=None) -> pd.DataFrame:
    """Weekday sessions of 5-minute futures bars (09:15-15:25), each day with its own drift, random volume."""
    rng = np.random.default_rng(seed)
    rows, idx, price, day, made = [], [], base, start, 0
    while made < days:
        if day.weekday() < 5:
            drift = (trend[made] if trend is not None else rng.normal(0, 4))
            for i in range(75):
                o = price
                c = o + drift + rng.normal(0, 9)
                h, lo = max(o, c) + abs(rng.normal(0, 4)), min(o, c) - abs(rng.normal(0, 4))
                v = float(rng.lognormal(10, 0.5)) * (2.5 if i < 6 else 1.0)
                idx.append(day.replace(hour=9, minute=15) + timedelta(minutes=5 * i))
                rows.append((o, h, lo, c, v))
                price = c
            made += 1
        day += timedelta(days=1)
    return pd.DataFrame(rows, columns=["open", "high", "low", "close", "volume"], index=pd.DatetimeIndex(idx))


def _snap(frame, at, adx_side="HIGH", **kw):
    return {"frame": frame[frame.index <= pd.Timestamp(at.replace(tzinfo=None))], "regime": "REGIME_2_ELEVATED",
            "adx": 38.6, "adx_side": adx_side, "at": at, **kw}


# --- the conditions are the engine's -------------------------------------------------------------------------------

@pytest.mark.parametrize("seed, trend", [(1, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 6, -6]),
                                         (7, [0] * 11 + [-7, 7]), (11, None)])
def test_all_conditions_met_exactly_when_the_engine_fires(seed, trend):
    import fno_book
    fno_book._RETEST.clear()
    frame = _frame(13, seed, trend=trend)
    fired = agreed = 0
    for day in sorted({d for d in frame.index.date})[-2:]:
        for minute in range(9 * 60 + 40, 15 * 60 + 20, 5):
            at = IST.localize(datetime(day.year, day.month, day.day, minute // 60, minute % 60, 25))
            snap = _snap(frame, at)
            for side in ("CE", "PE"):
                for rule in psv.evaluate(snap, side, at)["rules"]:
                    met = bool(rule.conds) and all(c.ok for c in rule.conds)
                    assert met == rule.fired, (str(at), side, rule.key, rule.conds, rule.note)
                    fired += rule.fired
                    agreed += 1
    assert agreed > 1000 and fired > 0


def test_a_fired_pullback_gives_the_engines_own_stop_target_and_clock():
    from fno_shadow import _variant_signal
    import fno_book
    frame = _frame(13, 6, trend=[0] * 12 + [-3])                          # a falling last day: the pullback fires at 11:50
    for day in sorted({d for d in frame.index.date})[-1:]:
        for minute in range(11 * 60 + 30, 14 * 60 + 45, 5):
            at = IST.localize(datetime(day.year, day.month, day.day, minute // 60, minute % 60, 25))
            snap = _snap(frame, at)
            sig = _variant_signal(snap["frame"], "REGIME_2_ELEVATED", at, fno_book._variants()[1])
            if sig.direction is None:
                continue
            side = "CE" if sig.direction.value == "LONG" else "PE"
            rule = next(r for r in psv.evaluate(snap, side, at)["rules"] if r.key == "TPB")
            assert rule.fired and (rule.stop, rule.target) == (sig.stop_underlying, sig.target_underlying)
            assert rule.minutes == 120.0
            other = next(r for r in psv.evaluate(snap, "PE" if side == "CE" else "CE", at)["rules"] if r.key == "TPB")
            assert other.other_side and not other.fired
            return
    pytest.fail("no pullback fired in the frame")


def test_a_quiet_trend_day_runs_the_pullback_for_puts_only():
    frame = _frame(13, 1)
    at = IST.localize(datetime(2026, 11, 18, 12, 0, 25))
    calls = psv.evaluate(_snap(frame, at, "LOW"), "CE", at)
    assert [r.key for r in calls["rules"]] == ["TPB"] and calls["rules"][0].note == "on a quiet-trend day it buys puts only"
    assert calls["day"][0].ok is False
    puts = psv.evaluate(_snap(frame, at, "LOW"), "PE", at)
    assert puts["day"][0].ok is True and puts["rules"][0].conds
    late = IST.localize(datetime(2026, 11, 18, 14, 10, 25))
    assert psv.evaluate(_snap(frame, late, "LOW"), "PE", late)["day"][0].ok is False
    assert psv.evaluate(_snap(frame, at, None), "PE", at)["rules"] == []


def test_expiry_hours_and_staleness_are_day_conditions():
    frame = _frame(13, 1)
    at = IST.localize(datetime(2026, 11, 18, 12, 0, 25))
    view = psv.evaluate(_snap(frame, at, expiry_day=True), "PE", at)
    assert any(c.label == "NIFTY expiry: it buys nothing today" and not c.ok for c in view["day"])
    later = at + timedelta(minutes=11)
    assert psv.evaluate(_snap(frame, at), "PE", later)["stale"] is True
    after = IST.localize(datetime(2026, 11, 18, 15, 5, 0))
    view = psv.evaluate(_snap(frame, at), "PE", after)
    assert view["stale"] is False and any(c.label.startswith("buying hours") and not c.ok for c in view["day"])


def test_before_the_range_forms_the_rule_says_when():
    frame = _frame(13, 1)
    at = IST.localize(datetime(2026, 11, 18, 9, 40, 25))
    rules = {r.key: r for r in psv.evaluate(_snap(frame, at), "CE", at)["rules"]}
    assert rules["SHIPPED"].note.startswith("its range forms till 09:45 (so far ")
    assert rules["TPB"].note == "it starts at 11:30" and rules["EFF"].note == "it starts after the 09:45 bar"


# --- the lines -----------------------------------------------------------------------------------------------------

def _view(at, rules, day=None, side="PE", stale=False):
    return {"side": side, "rules": rules, "day": day or [psv.Cond("trend day (ADX 39)", True)], "at": at,
            "stale": stale, "adx_side": "HIGH"}


def test_lines_mark_each_condition_and_say_what_the_books_hold():
    at = IST.localize(datetime(2026, 12, 14, 12, 40, 20))
    rules = [psv.Rule("TPB", conds=[psv.Cond("-150 from the open (needs -44)", True),
                                    psv.Cond("a turn down: 5-min close under 25,905", False)]),
             psv.Rule("SHIPPED", note="its range forms till 09:45")]
    held = {"n11_open": [{"direction": "SHORT", "tradingsymbol": "NIFTY26D1526000PE", "entry_time": "2026-12-14T11:50:53",
                          "stop_underlying": 25998.47, "target_underlying": 25805.0}], "n11_count": 1,
            "gold_open": {"tradingsymbol": "NIFTY26D1526050PE", "pieces": "[[211.05, 2]]", "entry_time": "2026-12-14T11:50:53",
                          "stop_price": 165.8}, "gold": {"wallet": 30000.0, "realized": 0.0, "vol_up": True}}
    lines = psv.view_lines(_view(at, rules), held, now=at)
    assert lines[0] == "🤖 Sentinel's rules for a put (its look at 12:40): ✅ trend day (ADX 39) · ✅ 1 of 3 trades used"
    assert lines[1] == "• Pullback: ✅ -150 from the open (needs -44) ❌ a turn down: 5-min close under 25,905"
    assert lines[2] == "• 30-min break: its range forms till 09:45"
    assert lines[3] == "🤖 Main holds 26000 PE since 11:50 (same side): stop NIFTY 25,998, target 25,805."
    assert lines[4] == "🥇 Gold holds 2 lots of 26050 PE since 11:50: out at ₹165.80. It takes one trade at a time."
    for word in ("buy now", "don't buy", "will rise", "will fall"):
        assert word not in "\n".join(lines).lower()


def test_a_fired_rule_gives_its_exits_on_the_partners_option():
    at = IST.localize(datetime(2026, 12, 14, 11, 50, 20))
    rule = psv.Rule("TPB", conds=[psv.Cond("x", True)], fired=True, stop=25998.47, target=25805.0, minutes=120.0)
    lines = psv.view_lines(_view(at, [rule]), None, now=at, fut=25947.0, entry=173.3, delta=-0.55)
    assert lines[1] == ("✅ Pullback fires for puts: its stop NIFTY 25,998 (option ≈ ₹145), target 25,805 "
                        "(option ≈ ₹251), out after 120 min.")
    stale = psv.view_lines(_view(at, [rule], stale=True), None, now=at)
    assert stale[0].startswith("🤖 Sentinel's rules for a put (its look at 11:50, data not refreshed since): ")


def test_gold_terms_and_a_used_up_day():
    at = IST.localize(datetime(2026, 12, 14, 12, 40, 20))
    held = {"n11_open": [], "n11_count": 3, "gold_open": None, "gold": {"wallet": 30000.0, "realized": -1000.0, "vol_up": True}}
    lines = psv.view_lines(_view(at, []), held, now=at)
    assert "❌ 3 of 3 trades used" in lines[0]
    assert lines[-1] == "🥇 Gold copies the main's signal: 2 lots, 1 strike deeper in the money, out when its loss reaches ₹5,000."
    held["gold"]["realized"] = -5900.0
    assert psv.view_lines(_view(at, []), held, now=at)[-1] == "🥇 Gold: today's loss limit (₹6,000) is used up: no more trades today."


def test_early_line_before_the_rules_start():
    at = IST.localize(datetime(2026, 12, 15, 9, 20))
    assert psv.early_line(at).startswith("🤖 Sentinel's rules: they start at 09:45")
    assert psv.early_line(at, True) == "🤖 Sentinel's rules: ❌ NIFTY expiry: its main book and Gold buy nothing today."


def test_books_reads_the_record_and_gold(tmp_path):
    db = tmp_path / "c.db"
    with sqlite3.connect(db) as con:
        con.execute("CREATE TABLE fno_n11_paper (underlying TEXT, source TEXT, strategy TEXT, direction TEXT, tradingsymbol TEXT, "
                    "entry_time TEXT, entry_premium REAL, stop_underlying REAL, target_underlying REAL, status TEXT, stood_aside INT)")
        con.executemany("INSERT INTO fno_n11_paper VALUES ('NIFTY','N11_PAPER','N11_TPB','SHORT',?,?,170,25998,25805,?,0)",
                        [("NIFTY26D1526000PE", "2026-12-14T11:50:53+05:30", "OPEN"),
                         ("NIFTY26D1525950PE", "2026-12-14T12:01:27+05:30", "CLOSED"),
                         ("NIFTY26D1525950PE", "2026-12-11T12:01:27+05:30", "CLOSED")])
        con.execute("CREATE TABLE sn_gold_positions (session_date TEXT, tradingsymbol TEXT, pieces TEXT, entry_time TEXT, "
                    "stop_price REAL, status TEXT, net REAL)")
        con.execute("INSERT INTO sn_gold_positions VALUES ('2026-12-14','X','[[1,2]]','2026-12-14T10:00',1,'CLOSED',-700)")
        con.execute("CREATE TABLE sn_gold_wallet (id INT, wallet REAL)")
        con.execute("INSERT INTO sn_gold_wallet VALUES (1, 30000)")
    out = psv.books(str(db), "2026-12-14")
    assert out["n11_count"] == 2 and [r["tradingsymbol"] for r in out["n11_open"]] == ["NIFTY26D1526000PE"]
    assert out["gold_open"] is None and out["gold"] == {"wallet": 30000.0, "realized": -700.0, "vol_up": False}


def test_summary_is_kept_with_the_check():
    at = IST.localize(datetime(2026, 12, 14, 12, 40, 20))
    rule = psv.Rule("TPB", conds=[psv.Cond("a", True), psv.Cond("b", False)])
    got = psv.summary(_view(at, [rule]))
    assert got["rules"] == {"TPB": {"fired": False, "other_side": False, "met": 1, "of": 2}} and got["day_ok"] is True


# --- in the check ----------------------------------------------------------------------------------------------------

from tests.test_partner_broker_sync import kite, partner_app  # noqa: E402,F401
from tests.test_partner_watch import D, FakeBook, _login, _market, watch  # noqa: E402,F401


@pytest.mark.asyncio
async def test_the_check_carries_the_rules_block_after_its_first_line(watch, kite, monkeypatch):
    import fno_underlyings
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_STRATEGY_VIEW_ENABLED", True)
    monkeypatch.setattr(fno_underlyings, "get_instruments_for", lambda name: FakeBook())
    await _login()
    at = D(11, 0)
    frame = _frame(14, 1, start=datetime(2026, 10, 6), base=22500.0)
    psv.reset()
    psv.remember("NIFTY", frame=frame[frame.index <= pd.Timestamp(at.replace(tzinfo=None))], regime="REGIME_2_ELEVATED",
                 adx=38.6, adx_side="HIGH", at=at - timedelta(seconds=40))
    market = _market(at)
    await pw.watch_tick(at, market=market)
    await pw.answer_check(pw.settings.DB_PATH, "22300 pe", D(11, 0, 2), key="check:1", market=market)
    lines = watch[-1]["text"].splitlines()
    assert lines[0].startswith("🔎 Check: ")
    assert lines[1].startswith("🤖 Sentinel's rules for a put (its look at 10:59): ✅ trend day (ADX 39) · ✅ buying hours")
    assert any(line.startswith("• Pullback: ") for line in lines) and any(line.startswith("• 30-min break: ") for line in lines)
    assert not any(line.startswith("🤖 Sentinel now:") for line in lines)
    assert lines[-1] == pw.CHECK_NOTE
    psv.reset()


@pytest.mark.asyncio
async def test_the_rules_block_off_or_without_the_scan_leaves_the_check_as_before(watch, kite, monkeypatch):
    import fno_underlyings
    monkeypatch.setattr(fno_underlyings, "get_instruments_for", lambda name: FakeBook())
    await _login()
    psv.reset()
    market = _market(D(11, 0))
    await pw.watch_tick(D(11, 0, 0), market=market)
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_STRATEGY_VIEW_ENABLED", True)
    await pw.answer_check(pw.settings.DB_PATH, "22300 pe", D(11, 0, 2), key="check:1", market=market)
    assert "Sentinel's rules" not in watch[-1]["text"]              # no scan today: nothing said
    monkeypatch.setattr(pw.settings, "PARTNER_WATCH_STRATEGY_VIEW_ENABLED", False)
    psv.remember("NIFTY", frame=_frame(14, 1, start=datetime(2026, 10, 6), base=22500.0), regime="", adx=38.6,
                 adx_side="HIGH", at=D(10, 59))
    await pw.answer_check(pw.settings.DB_PATH, "22300 pe", D(11, 0, 4), key="check:2", market=market)
    assert "Sentinel's rules" not in watch[-1]["text"]
    psv.reset()
