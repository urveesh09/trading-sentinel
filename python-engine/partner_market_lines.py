"""[HL01 2026-12-11] Market lines for the partner: what the index's own numbers can honestly say.

Owner, Dec 11: can a check say "this should go up, up to such a range", and can the sell messages stop telling the
partner to sell on a pullback that then went on up? A read-only study of NIFTY's front future, 1-minute candles
Mar 2019 - Nov 2026 (Breeze history), with the watch's own definitions (5-minute bars, Wilder ATR 14 over the
contract's own bars, ``partner_watch.build_plan``), decision points every 5 minutes 09:45-14:30:

- The RANGE is forecastable. The 30-minute move stays within ±1.36 ATR 68% of the time and ±2.49 ATR 90% (fitted
  2019-22, 108,961 points; held out 2023-26: 68.3-72.0% and 90.4-92.1% every year).
- How often a level d ATR away is touched within 60 minutes is stable (``TOUCH_60``, 2023-26).
- The DIRECTION is not: +1 ATR before -1 ATR came 49-52% of the time under every trend, momentum and
  opening-range condition tried; 2:1 trend trades hit under the 33% break-even before costs.
- SENSEX's front future (thin; 2024-26 only) does not hold the NIFTY band (52-61% inside the 68% band) and its own
  band drifts by year (68% width 2.14, 2.00, 1.58 ATR): the range and stop-odds lines are NIFTY only.

The exit line is Sentinel's own exit rule on the partner's trade (``fno_exit_rules.evaluate_single_leg_exit``, N11
trail 2 x ATR): the plan stop on the future until the plan's target is reached, then 2 ATR (at the buy) under the
best future level since the buy, never lowered. A 5-minute close past it is where Sentinel sells on a pullback (its
60-minute time stop for a trade that has not moved is not modelled here). It is a rule, not a forecast: such a close comes in about 45% of hours (NIFTY 2023-26), and Sentinel's main book has lost with it since
July (-Rs 25,338) while the N11 shadow made +Rs 39,489 from Nov 2. Dec 11 replay: at the 12:50 and 13:49 warnings the
partner's trades were 50-60 points above their lines (NIFTY then rose +68 and +83); at 14:11-14:21 the lines held
too and broke at about 14:30, as Sentinel's own exit.

Messages only; nothing here places or changes an order. ``scorecard`` scores what was said against what followed.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta
from typing import Iterable, Optional

# --- frozen calibration (NIFTY front future, 5-min Wilder ATR 14) -------------------------------------------------
CALIBRATED = ("NIFTY",)
BAND_30 = (1.36, 2.49)              # ±ATR for 68% / 90% of 30-minute moves (fit 2019-22)
TOUCH_60 = ((0.5, 0.79), (1.0, 0.59), (1.5, 0.42), (2.0, 0.29), (2.5, 0.20), (3.0, 0.14), (4.0, 0.07))
HOLD_ATR = 2.0                      # Sentinel's N11 trail (fno_book N11_EFF FNO_TRAIL_ATR_MULT)
RANGE_MIN = 30
LINE_WINDOW_MIN = 60
STATE_PREFIX = "futbars"            # partner_watch_state key: futbars:<day>:<index>

NO_LEAN = ("↕️ Up or down: no reliable lean. Trend, momentum and the opening range called NIFTY's next move right "
           "only 49–52% of the time over 7 years.")


def _pts(value: float) -> str:
    return f"{value:,.0f}"


def _rs(value: float) -> str:
    return f"₹{value:,.0f}" if value >= 10 else f"₹{value:.2f}"


def band(fut: float, atr: float) -> dict:
    """The 30-minute band around ``fut``: lo/hi for 68% and 90%."""
    k68, k90 = BAND_30
    return {"lo68": fut - k68 * atr, "hi68": fut + k68 * atr, "lo90": fut - k90 * atr, "hi90": fut + k90 * atr}


def touch_odds(distance_atr: float) -> float:
    """The share of hours in which NIFTY reached a level ``distance_atr`` ATR away (linear between the table's
    points, held at its ends)."""
    table = TOUCH_60
    if distance_atr <= table[0][0]:
        return table[0][1]
    for (d0, p0), (d1, p1) in zip(table, table[1:]):
        if distance_atr <= d1:
            return p0 + (p1 - p0) * (distance_atr - d0) / (d1 - d0)
    return table[-1][1]


def _in_ten(share: float) -> str:
    n = round(share * 10)
    if n >= 8:
        return "about 8 in 10 times or more"
    if n <= 0:
        return "under 1 in 10 times"
    return f"about {n} in 10 times"


def range_line(underlying: str, fut: Optional[float], atr: Optional[float], *, price: Optional[float] = None,
               delta: Optional[float] = None) -> str:
    """The check's range line ("" when not calibrated for this index or the numbers are missing). The option's
    range is its price moved by delta over the 2-in-3 band (approximate: delta changes as the index moves)."""
    if underlying not in CALIBRATED or not fut or not atr or atr <= 0:
        return ""
    b = band(fut, atr)
    line = (f"📐 A normal 5-min move: {underlying} fut {atr:,.0f} pts. Next 30 min it usually stays "
            f"{_pts(b['lo68'])}–{_pts(b['hi68'])} (2 in 3 times; 9 in 10: {_pts(b['lo90'])}–{_pts(b['hi90'])}).")
    if price and delta:
        ends = sorted(max(0.05, price + delta * (level - fut)) for level in (b["lo68"], b["hi68"]))
        line += f" This option then ≈{_rs(ends[0])}–{_rs(ends[1])}."
    return line


def stop_distance(*, fut: Optional[float], atr: Optional[float], stop_index: Optional[float], basis: str,
                  entry: Optional[float] = None, stop: Optional[float] = None,
                  delta: Optional[float] = None) -> Optional[float]:
    """How far the plan stop is, in ATR: from the future's stop level (INDEX), else the option's stop moved back to
    the index by delta (SWING, CARD). None when it cannot be worked out."""
    if not fut or not atr or atr <= 0:
        return None
    if basis == "INDEX" and stop_index:
        return abs(fut - stop_index) / atr
    if stop is not None and entry and delta and abs(delta) > 0.02 and entry > stop:
        return (entry - stop) / abs(delta) / atr
    return None


def stop_odds_line(underlying: str, distance_atr: Optional[float], *, card: bool = False) -> str:
    if underlying not in CALIBRATED or distance_atr is None or not math.isfinite(distance_atr):
        return ""
    what = "The card's stop" if card else "Your plan stop"
    return (f"🎲 {what} is {distance_atr:.1f} normal moves away: {underlying} reaches a level that far within an hour "
            f"{_in_ten(touch_odds(distance_atr))}.")


# --- the exit line (Sentinel's rule on the partner's trade) --------------------------------------------------------

def exit_line(*, side: str, fut0: float, atr: float, stop_index: Optional[float], target_index: Optional[float],
              bars: Iterable, mult: float = HOLD_ATR) -> Optional[dict]:
    """The line after ``bars`` ((start, high, low, close), oldest first, all after the buy): the plan stop until the
    best level since the buy reaches the target, then ``mult`` x ATR from that best, never moved back. None
    without a stop level."""
    if stop_index is None or not atr or atr <= 0 or not fut0:
        return None
    call = side == "CE"
    best, armed, trail = fut0, False, None
    for _start, high, low, _close in bars:
        best = max(best, high) if call else min(best, low)
        if not armed and target_index is not None and (best >= target_index if call else best <= target_index):
            armed = True
        if armed:
            level = best - mult * atr if call else best + mult * atr
            trail = level if trail is None else (max(trail, level) if call else min(trail, level))
    level = stop_index
    if armed and trail is not None:
        level = max(stop_index, trail) if call else min(stop_index, trail)
    return {"level": round(level, 1), "armed": armed, "best": round(best, 1), "side": side}


def first_cross(*, side: str, fut0: float, atr: float, stop_index: Optional[float], target_index: Optional[float],
                bars: list, armed_only: bool = True) -> Optional[dict]:
    """The first closed bar whose close is past the line as it stood with that bar included (Sentinel's trail
    moves with the bar's best before the close is judged). ``armed_only``: only once the target armed the trail."""
    call = side == "CE"
    for i in range(len(bars)):
        line = exit_line(side=side, fut0=fut0, atr=atr, stop_index=stop_index, target_index=target_index,
                         bars=bars[:i + 1])
        if line is None:
            return None
        if armed_only and not line["armed"]:
            continue
        close = bars[i][3]
        if (close < line["level"]) if call else (close > line["level"]):
            return {**line, "close": close, "start": bars[i][0], "end": bars[i][0] + timedelta(minutes=5)}
    return None


def line_text(name: str, label: str, line: dict, fut_now: Optional[float], target_index: Optional[float]) -> str:
    """One holding's exit line in a warning: where the future is against it."""
    call = line["side"] == "CE"
    level = line["level"]
    how = (f"2 normal moves {'under' if call else 'over'} the {'best' if call else 'low'}, {_pts(line['best'])}"
           if line["armed"] else
           ("the plan's index stop" + (f"; it trails once {_pts(target_index)} is reached" if target_index else "")))
    if fut_now is None:
        return f"📏 {name}: exit line {label} {_pts(level)} ({how})."
    gap = (fut_now - level) if call else (level - fut_now)
    if gap >= 0:
        return (f"📏 {name}: {label} {_pts(fut_now)}, {gap:,.0f} pts {'above' if call else 'under'} its exit line "
                f"{_pts(level)} ({how}): Sentinel's own trades don't sell on a pullback before such a line.")
    return (f"📏 {name}: {label} {_pts(fut_now)}, past its exit line {_pts(level)} ({how}). Sentinel sells its own "
            f"trades on a 5-min close past it.")


def cross_text(name: str, label: str, cross: dict) -> str:
    call = cross["side"] == "CE"
    return (f"📏 {name}: the 5-min bar to {cross['end']:%H:%M} closed at {label} {_pts(cross['close'])}, "
            f"{'under' if call else 'over'} its exit line {_pts(cross['level'])} (2 normal moves "
            f"{'under' if call else 'over'} its {'best' if call else 'low'} since your buy, {_pts(cross['best'])}). "
            f"Sentinel sells its own trades here. Your call.")


# --- the scorecard --------------------------------------------------------------------------------------------------

def bars_after(bars: list, at: datetime) -> list:
    """Closed 5-minute bars starting at or after the end of the bar holding ``at`` (naive IST starts)."""
    local = at.replace(tzinfo=None) if at.tzinfo is None else at.astimezone(_ist()).replace(tzinfo=None)
    start = local.replace(minute=local.minute // 5 * 5, second=0, microsecond=0) + timedelta(minutes=5)
    return [b for b in bars if b[0] >= start]


def _ist():
    import pytz
    return pytz.timezone("Asia/Kolkata")


def _naive(value) -> Optional[datetime]:
    if value is None:
        return None
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value)
        except ValueError:
            return None
    return value.astimezone(_ist()).replace(tzinfo=None) if value.tzinfo else value


def _fut_at(bars: list, at: datetime) -> Optional[float]:
    """The close of the 5-minute bar holding ``at`` (the last bar's close after the session)."""
    local = _naive(at)
    if local is None or not bars:
        return None
    for start, _h, _l, close in bars:
        if start <= local < start + timedelta(minutes=5):
            return close
    return bars[-1][3] if local >= bars[-1][0] else None


def score_range(rec: dict, bars: list) -> Optional[dict]:
    """A check's range against the future's close 30 minutes later (the bar holding that minute)."""
    at = _naive(rec.get("at"))
    if at is None or not bars:
        return None
    then = at + timedelta(minutes=RANGE_MIN)
    if then > bars[-1][0] + timedelta(minutes=5):
        return None
    price = _fut_at(bars, then)
    if price is None:
        return None
    b = band(rec["fut"], rec["atr"])
    return {"in68": b["lo68"] <= price <= b["hi68"], "in90": b["lo90"] <= price <= b["hi90"], "then": price}


def score_position(plan: dict, trip: dict, bars: list) -> Optional[dict]:
    """One trade: where Sentinel's exit line (armed or the plan stop) would have closed it, against the partner's
    own exit, both as the future's level; ``gain`` > 0 when the line's exit was the better one for the trade's
    side. None without what the line needs or before the partner's exit is known."""
    side = str(trip.get("tradingsymbol") or "")[-2:]
    first_at, closed_at = _naive(trip.get("first_at")), _naive(trip.get("closed_at"))
    if side not in ("CE", "PE") or first_at is None or closed_at is None:
        return None
    fut0, atr = plan.get("fut"), plan.get("atr")
    if not fut0 or not atr or plan.get("stop_index") is None:
        return None
    after = bars_after(bars, first_at)
    cross = first_cross(side=side, fut0=fut0, atr=atr, stop_index=plan["stop_index"],
                        target_index=plan.get("target_index"), bars=after, armed_only=False)
    yours = _fut_at(bars, closed_at)
    if yours is None:
        return None
    line_at = cross["end"] if cross else (after[-1][0] + timedelta(minutes=5) if after else None)
    line_fut = cross["close"] if cross else (after[-1][3] if after else None)
    if line_fut is None:
        return None
    sign = 1 if side == "CE" else -1
    return {"line_fut": line_fut, "line_at": line_at.isoformat(), "your_fut": yours,
            "armed": bool(cross and cross["armed"]), "crossed": cross is not None,
            "gain": round(sign * (line_fut - yours), 1), "atr": atr}


def score_confidence(rec: dict, bars: list) -> Optional[dict]:
    """[CQ01] A check's confidence against what came first on the future's 5-minute bars after it, within its
    window: TARGET, STOP (both in one bar: the stop, as in the study) or NEITHER. None before its window is over."""
    at = _naive(rec.get("at"))
    if at is None or not bars or rec.get("side") not in ("CE", "PE"):
        return None
    end = at + timedelta(minutes=int(rec.get("window") or LINE_WINDOW_MIN))
    if end > bars[-1][0] + timedelta(minutes=5):
        return None
    call = rec["side"] == "CE"
    hit = "NEITHER"
    for start, high, low, _close in bars_after(bars, at):
        if start >= end:
            break
        stop = low <= rec["stop_level"] if call else high >= rec["stop_level"]
        target = high >= rec["target_level"] if call else low <= rec["target_level"]
        if stop or target:
            hit = "STOP" if stop else "TARGET"
            break
    return {"q": rec.get("q"), "be": rec.get("be"), "label": rec.get("label"), "hit": hit}


SELL_LEVELS = ("DOWN50", "DOWN25", "DOWN10", "START", "LOSS25", "LOSS50")   # partner_pnl_levels' sell-type


def score_warning(at_value, side: str, bars: list) -> Optional[dict]:
    """A sell-type warning (a P&L level, the day's give-back or floor, a range break) while trades of one side
    were open, against the future in the next LINE_WINDOW_MIN: ``favour`` is the move at the window's end in the
    open trades' favour (up for calls), ``best`` the most it went their way."""
    at = _naive(at_value)
    if at is None or not bars or side not in ("CE", "PE"):
        return None
    now_px = _fut_at(bars, at)
    window = [b for b in bars if at <= b[0] < at + timedelta(minutes=LINE_WINDOW_MIN)]
    if now_px is None or not window:
        return None
    sign = 1 if side == "CE" else -1
    best = max(b[1] for b in window) - now_px if side == "CE" else now_px - min(b[2] for b in window)
    return {"fut": now_px, "favour": round(sign * (window[-1][3] - now_px), 1), "best": round(best, 1)}


def render_scorecard(days: dict) -> list:
    """Owner lines from ``days``: {day: {"ranges": [...], "positions": [...], "warnings": [...]}}."""
    ranges = [r for d in days.values() for r in d.get("ranges", []) if r]
    positions = [p for d in days.values() for p in d.get("positions", []) if p]
    warnings = [w for d in days.values() for w in d.get("warnings", []) if w]
    first, last = (min(days), max(days)) if days else ("", "")
    span = first if first == last else f"{first} to {last}"
    lines = [f"📏 Market lines, {span}:"]
    if ranges:
        in68 = sum(1 for r in ranges if r["in68"])
        in90 = sum(1 for r in ranges if r["in90"])
        lines.append(f"• Check ranges: {in68}/{len(ranges)} inside the 2-in-3 band (expect ~68%), "
                     f"{in90}/{len(ranges)} inside the 9-in-10 band (expect ~90%).")
    else:
        lines.append("• Check ranges: none scored yet.")
    if positions:
        better = sum(1 for p in positions if p["gain"] > 0)
        total = sum(p["gain"] for p in positions)
        lines.append(f"• Exit line vs the partner's exits: {len(positions)} trades, the line's exit better on "
                     f"{better}; net {total:+,.0f} index pts for the line (held to the close when never crossed; "
                     f"no option prices or costs; one day decides nothing).")
    else:
        lines.append("• Exit line vs the partner's exits: none scored yet.")
    confs = [c for d in days.values() for c in d.get("confidence", []) if c]
    if confs:
        reached = [c for c in confs if c["hit"] != "NEITHER"]
        said = sum(c["q"] or 0 for c in reached) / len(reached) if reached else 0.0
        first = sum(1 for c in reached if c["hit"] == "TARGET")
        lines.append(f"• Check confidence: {len(confs)} checks, a level reached within the hour on {len(reached)}; "
                     f"they said the target first {said:.0%} on average, it came first on {first} of {len(reached)}"
                     + (f" ({first / len(reached):.0%})" if reached else "") + " (judge it over 30+ checks).")
    if warnings:
        went_on = sum(1 for w in warnings if w["favour"] > 0)
        lines.append(f"• Sell warnings while trades were open: {len(warnings)}; an hour later the index had moved "
                     f"further their way on {went_on}.")
    return lines


def store_key(day: str, underlying: str) -> str:
    return f"{STATE_PREFIX}:{day}:{underlying}"


def bars_json(frame) -> str:
    """A candle frame (naive IST start index; open, high, low, close) as stored text."""
    return json.dumps([[ts.strftime("%Y-%m-%d %H:%M:%S"), round(float(r["high"]), 2), round(float(r["low"]), 2),
                        round(float(r["close"]), 2)] for ts, r in frame.iterrows()])


def bars_from_json(text: Optional[str]) -> list:
    try:
        raw = json.loads(text or "[]")
    except ValueError:
        return []
    out = []
    for row in raw:
        try:
            out.append((datetime.fromisoformat(str(row[0])), float(row[1]), float(row[2]), float(row[3])))
        except (TypeError, ValueError, IndexError):
            continue
    return sorted(out, key=lambda b: b[0])


# --- the scorecard's reads (read-only) -----------------------------------------------------------------------------

WARNING_KINDS = ("LEVEL", "DAY", "BREAK")


def _underlying(symbol: str) -> Optional[str]:
    import re
    m = re.match(r"([A-Z]+?)\d", str(symbol or ""))
    return m.group(1) if m else None


def score_days(db_path: str, first_day: str, last_day: str) -> dict:
    """{day: {"ranges", "positions", "warnings"}} from the stored future bars (``store_key``), the checks' market
    numbers, the trades with their first plans, and the sent sell-type warnings. Days without stored bars are left
    out. Read-only."""
    import sqlite3
    out: dict = {}
    db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        stored = db.execute("SELECT key, value FROM partner_watch_state WHERE key >= ? AND key < ?",
                            (f"{STATE_PREFIX}:{first_day}", f"{STATE_PREFIX}:{last_day}~")).fetchall()
        bars: dict = {}
        for key, value in stored:
            _p, day, underlying = key.split(":", 2)
            bars[(day, underlying)] = bars_from_json(value)
        for day in sorted({d for d, _u in bars}):
            got = {"ranges": [], "positions": [], "warnings": [], "confidence": []}
            for kind, context, sent_at, created_at in db.execute(
                    "SELECT kind, context, sent_at, created_at FROM partner_watch_messages WHERE session_date=? "
                    "AND sent=1 AND kind IN ('CHECK','LEVEL','DAY','BREAK') ORDER BY created_at", (day,)):
                try:
                    ctx = json.loads(context or "null") or {}
                except ValueError:
                    ctx = {}
                if kind == "CHECK":
                    rec = ctx.get("market") if isinstance(ctx, dict) else None
                    if isinstance(rec, dict) and rec.get("fut") and rec.get("atr"):
                        got["ranges"].append(score_range(rec, bars.get((day, rec.get("underlying")), [])))
                    conf = ctx.get("confidence") if isinstance(ctx, dict) else None
                    if isinstance(conf, dict) and conf.get("stop_level") and conf.get("target_level"):
                        got["confidence"].append(score_confidence(conf, bars.get((day, conf.get("underlying")), [])))
                    continue
                if kind == "LEVEL" and ctx.get("level") not in SELL_LEVELS:
                    continue
                at = sent_at or created_at
                sides = {}
                for symbol, first_at, closed_at in db.execute(
                        "SELECT tradingsymbol, first_at, closed_at FROM partner_watch_trips WHERE session_date=? "
                        "AND first_at<=? AND (closed_at IS NULL OR closed_at>?)", (day, at, at)):
                    sides.setdefault(str(symbol)[-2:], set()).add(_underlying(symbol))
                if len(sides) != 1:
                    continue                      # nothing open, or calls and puts together
                side, names = next(iter(sides.items()))
                if len(names) == 1:
                    got["warnings"].append(score_warning(at, side, bars.get((day, next(iter(names))), [])))
            plans = {pk: pj for pk, pj in db.execute(
                "SELECT position_key, plan_json FROM partner_watch_plan_versions WHERE session_date=? AND version=1",
                (day,))}
            for pk, symbol, first_at, closed_at in db.execute(
                    "SELECT position_key, tradingsymbol, first_at, closed_at FROM partner_watch_trips "
                    "WHERE session_date=? AND carried=0 AND closed_at IS NOT NULL", (day,)):
                try:
                    plan = json.loads(plans.get(pk) or "null")
                except ValueError:
                    plan = None
                if isinstance(plan, dict):
                    got["positions"].append(score_position(
                        plan, {"tradingsymbol": symbol, "first_at": first_at, "closed_at": closed_at},
                        bars.get((day, _underlying(symbol)), [])))
            out[day] = got
    finally:
        db.close()
    return out


async def store_day_bars(db_path: str, day: str, now: datetime) -> int:
    """After the close: the day's 5-minute bars of each index's front future, kept for the scorecard
    (partner_watch_state ``futbars:<day>:<index>``). How many were stored; never raises."""
    import aiosqlite
    try:
        import main as _main
        from fno_underlyings import SPECS, get_instruments_for
    except Exception:
        return 0
    stored = 0
    for name in sorted(SPECS):
        try:
            book = get_instruments_for(name)
            fut = book.front_future(now.date()) if book.ready(now.date()) else None
            if fut is None:
                continue
            frame = await _main.kite.get_intraday_by_token(fut.token, f"{day} 09:15:00",
                                                           now.strftime("%Y-%m-%d %H:%M:%S"), interval="5minute")
            if frame is None or frame.empty:
                continue
            frame = frame.copy()
            import pandas as pd
            index = pd.DatetimeIndex(frame.index)
            if index.tz is not None:
                index = index.tz_convert("Asia/Kolkata").tz_localize(None)
            frame.index = index
            async with aiosqlite.connect(db_path) as db:
                await db.execute("INSERT OR REPLACE INTO partner_watch_state(key, value, updated_at) VALUES(?,?,?)",
                                 (store_key(day, name), bars_json(frame), now.isoformat()))
                await db.commit()
            stored += 1
        except Exception:                 # the scorecard goes without that index's day
            continue
    return stored


def scorecard_lines(db_path: str, day: str, days_back: int = 30) -> list:
    """The owner's lines: the day, then the last ``days_back`` calendar days together. [] when nothing is stored."""
    from datetime import date
    first = (date.fromisoformat(day) - timedelta(days=days_back)).isoformat()
    try:
        days = score_days(db_path, first, day)
    except Exception:
        return []
    if not days:
        return []
    lines = render_scorecard({d: v for d, v in days.items() if d == day}) if day in days else []
    if len(days) > 1:
        lines += render_scorecard(days)
    return lines


async def evening_scorecard(db_path: str, day: str, now: datetime) -> str:
    """[HL01] After the close (partner_orchestrator.partner_eod_wrap): keep the day's future bars, then send the owner
    the day's and the last 30 days' scorecard when anything was scored today. The status, for the log."""
    from config import settings
    if not (getattr(settings, "PARTNER_WATCH_MARKET_LINES_ENABLED", False)
            and getattr(settings, "PARTNER_WATCH_MARKET_LINES_SCORECARD_ENABLED", False)):
        return "disabled"
    stored = await store_day_bars(db_path, day, now)
    if not stored:
        return "no_bars"
    import asyncio
    days = await asyncio.to_thread(score_days, db_path, day, day)
    today = days.get(day) or {}
    if not any(x for key in ("ranges", "positions", "warnings", "confidence") for x in today.get(key, [])):
        return "nothing_scored"
    lines = await asyncio.to_thread(scorecard_lines, db_path, day)
    if not lines:
        return "nothing_scored"
    from operator_alert import notify_operator
    sent = await notify_operator("\n".join(lines), event="partner_market_lines")
    return "sent" if sent else "not_sent"
