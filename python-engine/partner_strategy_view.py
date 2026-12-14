"""[SV01 2026-12-14] The check's "Sentinel's rules now": the main F&O book's (N11) four entry rules, worked out for the
partner's side at the moment of the check, each condition marked met or not, with what would meet it; what the main book
and Gold hold; and how Gold would take a signal.

The owner, Dec 14: "whatever we check in the Gold and the main we should check at that moment itself of the check and quickly
reply to them. What all conditions are meeting ... and if not ... the data should be provided ... regardless of the time."

How it stays the engine's own decision, not a copy that drifts:
  * the market data is the engine's: every F&O scan keeps its 5-minute futures frame, regime and daily trend reading here
    (``remember``), so a check reads exactly what the scan read, never a second fetch;
  * each rule's conditions repeat the engine's own predicates (fno_engine_mom.evaluate_fno_mom, fno_shadow._variant_signal
    for OR20 and the trend pullback, fno_book.efficiency_break), and the engine's functions are run beside them: a rule is
    "firing" only when the engine's own function fires for that side (tests hold the two to the same answer on every bar);
  * EFF's retest state is read, never stepped (fno_book._RETEST belongs to the scan).
Messages only: it never says buy or don't buy, and nothing here can reach an order. Off: PARTNER_WATCH_STRATEGY_VIEW_ENABLED.
"""
from __future__ import annotations

import math
import sqlite3
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Optional

import pandas as pd
import structlog

from config import settings

logger = structlog.get_logger()

STALE_SEC = 600                    # the scan runs every minute in buying hours: 10 minutes without one is a stale view
SESSION_OPEN_MIN = 9 * 60 + 15
TPB_FROM_MIN = 11 * 60 + 30
EFF_RETEST_MIN = 15
TITLES = {"SHIPPED": "30-min break", "OR20": "20-min break", "EFF": "Efficiency break", "TPB": "Pullback"}

_LAST: dict = {}


# ---- the scan's data -------------------------------------------------------------------------------------------------

def remember(underlying: str, *, frame, regime: str, adx: Optional[float], adx_side: Optional[str], at: datetime,
             expiry_day: Optional[bool] = None) -> None:
    """Keep what the F&O scan just evaluated (a reference: nothing is copied). Called inside the scan, guarded there."""
    if frame is None or getattr(frame, "empty", True):
        return
    _LAST[str(underlying).upper()] = {"frame": frame, "regime": regime, "adx": adx, "adx_side": adx_side, "at": at,
                                      "expiry_day": expiry_day}


def latest(underlying: str, now: datetime) -> Optional[dict]:
    snap = _LAST.get(str(underlying).upper())
    if not snap or snap["at"].date() != now.date():
        return None
    return snap


def reset() -> None:
    _LAST.clear()


# ---- the rules -------------------------------------------------------------------------------------------------------

@dataclass
class Cond:
    label: str
    ok: bool


@dataclass
class Rule:
    key: str
    conds: list = field(default_factory=list)
    fired: bool = False                 # the engine's own function fires for this side on this bar
    other_side: bool = False            # ... fires for the other side
    stop: Optional[float] = None
    target: Optional[float] = None
    minutes: Optional[float] = None
    note: str = ""                      # instead of conditions: why the rule cannot be judged now

    @property
    def title(self) -> str:
        return TITLES[self.key]


def _minute(ts) -> int:
    return int(ts.hour) * 60 + int(ts.minute)


def _hhmm(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def _lvl(x: float) -> str:
    return f"{x:,.0f}"


def _frames(frame: pd.DataFrame, at: datetime) -> tuple:
    naive = pd.Timestamp(at.replace(tzinfo=None))
    closed = frame[frame.index + pd.Timedelta(minutes=5) <= naive]
    today = closed[[d == naive.date() for d in closed.index.date]]
    return closed, today


def _side_word(d: int, up: str, down: str) -> str:
    return up if d > 0 else down


def range_break(frame: pd.DataFrame, at: datetime, d: int, minutes: int, ema: bool) -> Rule:
    """The opening-range break: SHIPPED (30 minutes, EMA agreement) or OR20 (20 minutes, no EMA). The predicates of
    fno_engine_mom.evaluate_fno_mom / fno_shadow._variant_signal ("crossing")."""
    from fno_engine_mom import _rvol_time_adjusted, wilder_atr
    rule = Rule("SHIPPED" if ema else "OR20")
    closed, today = _frames(frame, at)
    if today.empty:
        rule.note = "no closed 5-min bar yet today"
        return rule
    end = SESSION_OPEN_MIN + minutes
    mins = [_minute(t) for t in today.index]
    opening = today[[SESSION_OPEN_MIN <= m < end for m in mins]]
    if len(opening) < minutes // 5 or mins[-1] < end:
        so_far = (f" (so far {_lvl(float(opening['low'].min()))}–{_lvl(float(opening['high'].max()))})"
                  if len(opening) else "")
        rule.note = f"its range forms till {_hhmm(end)}{so_far}"
        return rule
    atr = wilder_atr(closed, settings.FNO_ATR_LEN)
    if atr is None or len(closed) < settings.FNO_EMA_SLOW + 1:
        rule.note = "not enough bars to judge"
        return rule
    or_high, or_low = float(opening["high"].max()), float(opening["low"].min())
    buf = float(settings.FNO_OR_BUFFER_ATR) * atr
    level = or_high + buf if d > 0 else or_low - buf
    close = float(today["close"].iloc[-1])
    prev = float(today["close"].iloc[-2]) if len(today) >= 2 else close
    beyond = d * (close - level) > 0
    rule.conds.append(Cond(f"5-min close {_side_word(d, 'above', 'under')} {_lvl(level)}", beyond))
    if beyond:
        rule.conds.append(Cond("the first close past it", not d * (prev - level) > 0))
    if ema:
        fast = float(closed["close"].ewm(span=settings.FNO_EMA_FAST, adjust=False).mean().iloc[-1])
        slow = float(closed["close"].ewm(span=settings.FNO_EMA_SLOW, adjust=False).mean().iloc[-1])
        rule.conds.append(Cond(f"trend {_side_word(d, 'up', 'down')} (EMA 21/50)", d * (fast - slow) > 0))
    rvol = _rvol_time_adjusted(closed, today.index[-1])
    need = float(settings.FNO_MIN_RVOL)
    rule.conds.append(Cond(f"volume {rvol:.1f}× usual (needs {need:.1f}×)" if rvol is not None else "volume vs usual unknown",
                           rvol is not None and rvol >= need))
    return rule


def efficiency(frame: pd.DataFrame, at: datetime, d: int, underlying: str) -> Rule:
    """EFF: fno_book.efficiency_break's predicates; then N11 waits up to 15 minutes for a retest (read, never stepped)."""
    import fno_book
    rule = Rule("EFF")
    g = fno_book.EFF_GENOME
    n = g["lookback"]
    if not frame.index.is_monotonic_increasing or not frame.index.is_unique:
        rule.note = "not enough bars to judge"
        return rule
    naive = at.replace(tzinfo=None)
    end = int(frame.index.searchsorted(pd.Timestamp(naive - timedelta(minutes=5)), side="right"))
    if end < settings.FNO_ATR_LEN + 1:
        rule.note = "not enough bars to judge"
        return rule
    rows = fno_book._features(frame).iloc[:end]
    today = rows[rows.index.date == naive.date()]
    expected = pd.date_range(pd.Timestamp(naive.date()) + pd.Timedelta(minutes=555), periods=6, freq="5min")
    if len(today) < max(n + 2, 7) or today.index[-1] < expected[-1] + pd.Timedelta(minutes=5):
        rule.note = "it starts after the 09:45 bar"
        return rule
    minutes = today.index.hour * 60 + today.index.minute
    opening = today[(minutes >= 555) & (minutes < 585)]
    tail = today.iloc[-(n + 2):]
    if not opening.index.equals(expected) or not (tail.index.to_series().diff().dropna() == pd.Timedelta(minutes=5)).all():
        rule.note = "a gap in today's bars"
        return rule
    r, p = today.iloc[-1], today.iloc[-2]
    hi, lo, er = float(r[f"hi{n}"]), float(r[f"lo{n}"]), float(r[f"er{n}"])
    if not all(pd.notna(v) for v in (hi, lo, er, r.vwap)) or not float(r.atr) > 0:
        rule.note = "not enough bars to judge"
        return rule
    level = hi + g["buffer"] * r.atr if d > 0 else lo - g["buffer"] * r.atr
    prev_level = p[f"hi{n}"] + g["buffer"] * p.atr if d > 0 else p[f"lo{n}"] - g["buffer"] * p.atr
    beyond = d * (float(r.close) - float(level)) > 0
    rule.conds.append(Cond(f"5-min close {_side_word(d, 'above', 'under')} {_lvl(float(level))}", beyond))
    if beyond:
        rule.conds.append(Cond("the first close past it", not d * (float(p.close) - float(prev_level)) > 0))
    rvol = float(r.rvol) if pd.notna(r.rvol) else None
    rule.conds.append(Cond(f"volume {rvol:.1f}× (needs {g['rvol']:.1f}×)" if rvol is not None else "volume unknown",
                           rvol is not None and rvol >= g["rvol"]))
    body = abs(float(r.close) - float(r.open)) / max(float(r.high - r.low), 1e-9)
    rule.conds.append(Cond(f"solid bar ({body:.0%} body, needs {g['body']:.0%})", body >= g["body"]))
    rule.conds.append(Cond(f"steady move ({er:.2f}, needs {g['efficiency']:.2f})", er >= g["efficiency"]))
    state = getattr(fno_book, "_RETEST", {}).get(str(underlying).upper())
    pending = getattr(state, "pending", None) if state is not None else None
    if pending and pending.get("sign") == d and str(pending.get("bar", ""))[:10] == naive.date().isoformat():
        armed = datetime.fromisoformat(pending["bar"])
        until = armed + timedelta(minutes=5 + EFF_RETEST_MIN)
        rule.note = (f"broke at {armed:%H:%M}: buys only on a retest of {_lvl(float(pending['level']))} "
                     f"by {until:%H:%M}")
    return rule


def pullback(frame: pd.DataFrame, at: datetime, d: int) -> Rule:
    """TPB: fno_shadow._trend_pullback_signal's predicates for the FNO_TREND_PULLBACK variant."""
    from fno_shadow import VARIANTS
    v = VARIANTS["FNO_TREND_PULLBACK"]
    rule = Rule("TPB")
    frame = frame[~frame.index.duplicated(keep="last")].sort_index()
    closed, today = _frames(frame, at)
    if today.empty or not (closed.index.date < at.date()).any() or _minute(today.index[0]) != SESSION_OPEN_MIN:
        rule.note = "not enough bars to judge"
        return rule
    if _minute(today.index[-1]) + 5 < int(v.entry_from_min):
        rule.note = f"it starts at {_hhmm(int(v.entry_from_min))}"
        return rule
    previous = closed["close"].shift(1)
    tr = pd.concat([closed["high"] - closed["low"], (closed["high"] - previous).abs(),
                    (closed["low"] - previous).abs()], axis=1).max(axis=1)
    atr = float(tr.ewm(alpha=1 / settings.FNO_ATR_LEN, adjust=False).mean().iloc[-1])
    if not (math.isfinite(atr) and atr > 0):
        rule.note = "not enough bars to judge"
        return rule
    typical = (today["high"] + today["low"] + today["close"]) / 3
    volume = today["volume"].astype(float)
    group = today.index.date
    vwap_s = ((typical * volume).groupby(group).cumsum() / volume.groupby(group).cumsum().replace(0, float("nan")))
    vwap_s = vwap_s.fillna(typical.expanding().mean())
    vwap = float(vwap_s.iloc[-1])
    count = len(today)
    share = float(((today["close"] > vwap_s) if d > 0 else (today["close"] < vwap_s)).sum()) / count
    bar = today.iloc[-1]
    close, open_ = float(bar["close"]), float(bar["open"])
    day_open = float(today["open"].iloc[0])
    move = d * (close - day_open)
    rule.conds.append(Cond(f"{close - day_open:+.0f} from the open (needs {d * v.trend_atr * atr:+.0f})",
                           move >= v.trend_atr * atr))
    rule.conds.append(Cond(f"{share:.0%} of closes {_side_word(d, 'over', 'under')} VWAP (needs {v.trend_side:.0%})",
                           share >= v.trend_side))
    touch = v.pullback_touch_atr * atr
    touched = (float(today["low"].iloc[-3:].min()) <= vwap + touch if d > 0
               else float(today["high"].iloc[-3:].max()) >= vwap - touch)
    rule.conds.append(Cond(f"came back near VWAP {_lvl(vwap)}", touched))
    if count > 1:
        prior = float(today["high"].iloc[-2]) if d > 0 else float(today["low"].iloc[-2])
        turn = (close > open_ and close > prior and close > vwap) if d > 0 else (close < open_ and close < prior and close < vwap)
        edge = max(prior, vwap) if d > 0 else min(prior, vwap)
        rule.conds.append(Cond(f"a turn {_side_word(d, 'up', 'down')}: 5-min close {_side_word(d, 'above', 'under')} "
                               f"{_lvl(edge)}", turn))
    else:
        rule.conds.append(Cond("a turn bar", False))
    return rule


def _engine(key: str, frame: pd.DataFrame, regime: str, at: datetime):
    """The engine's own function for a rule (EFF: the break before its retest)."""
    import fno_book
    from fno_engine_mom import evaluate_fno_mom
    from fno_shadow import _variant_signal
    if key == "SHIPPED":
        return evaluate_fno_mom(frame, regime, at)
    if key == "OR20":
        return _variant_signal(frame, regime, at, fno_book._variants()[0])
    if key == "EFF":
        return fno_book.efficiency_break(frame, regime, at)
    return _variant_signal(frame, regime, at, fno_book._variants()[1])


def evaluate(snap: dict, side: str, now: datetime, underlying: str = "NIFTY") -> dict:
    """Every rule for the partner's side ("CE"/"PE") on the scan's last data, plus the day's conditions. Pure but for
    reading the engine's EFF retest state."""
    import fno_book
    d = 1 if side == "CE" else -1
    frame = snap["frame"]                  # as the scan read it: each rule cleans it exactly as its engine function does
    at = snap["at"]
    regime = snap.get("regime") or ""
    adx_side = snap.get("adx_side")
    minute = now.hour * 60 + now.minute
    keys = ("SHIPPED", "OR20", "EFF", "TPB") if adx_side == "HIGH" else ("TPB",) if adx_side == "LOW" else ()
    rules = []
    for key in keys:
        try:
            if key == "SHIPPED":
                rule = range_break(frame, at, d, int(settings.FNO_OR_MINUTES), ema=True)
            elif key == "OR20":
                rule = range_break(frame, at, d, 20, ema=False)
            elif key == "EFF":
                rule = efficiency(frame, at, d, underlying)
            else:
                rule = pullback(frame, at, d)
            sig = _engine(key, frame, regime, at)
        except Exception as exc:           # one rule's trouble never hides the others
            logger.warning("partner_strategy_view_rule_failed rule=%s err=%s", key, type(exc).__name__)
            continue
        if key == "TPB" and adx_side == "LOW" and d > 0:
            rule = Rule("TPB", note="on a quiet-trend day it buys puts only")
        if sig.direction is not None:
            fires_for = 1 if sig.direction.value == "LONG" else -1
            if fires_for == d and not (key == "TPB" and adx_side == "LOW" and d > 0):
                rule.fired = True
                rule.stop, rule.target = float(sig.stop_underlying), float(sig.target_underlying)
                strategy = f"N11_{key}"
                rule.minutes = float(fno_book.exit_overrides(strategy).get("FNO_TIME_STOP_MIN", settings.FNO_TIME_STOP_MIN))
                stretch = fno_book.entry_stretch(frame, at, sig.direction) if float(settings.FNO_BOOK_MAX_STRETCH) > 0 else None
                if stretch is not None and stretch >= float(settings.FNO_BOOK_MAX_STRETCH):
                    rule.note = "but the price is too far past VWAP: no entry on this bar"
                if key == "EFF":
                    rule.note = rule.note or f"then it waits up to {EFF_RETEST_MIN} min for a retest of the level"
            elif fires_for != d:
                rule.other_side = True
        rules.append(rule)
    day = []
    adx = snap.get("adx")
    if adx_side == "HIGH":
        day.append(Cond(f"trend day (ADX {adx:.0f})" if adx is not None else "trend day", True))
    elif adx_side == "LOW":
        day.append(Cond(f"quiet trend (ADX {adx:.0f}): pullback puts only, till {_hhmm(int(settings.FNO_N11_LOW_LAST_MIN))}"
                        if adx is not None else "quiet trend: pullback puts only", d < 0 and minute < int(settings.FNO_N11_LOW_LAST_MIN)))
    else:
        day.append(Cond("trend reading missing: no rule runs", False))
    if snap.get("expiry_day") and not settings.FNO_EXPIRY_DAY_ENTRIES:
        day.append(Cond(f"{underlying} expiry: it buys nothing today", False))
    start, end = int(settings.FNO_ENTRY_START_MIN), int(settings.FNO_ENTRY_END_MIN)
    day.append(Cond(f"buying hours {_hhmm(start)}–{_hhmm(end)}", start <= minute < end))
    if regime == "REGIME_3_CRISIS":
        day.append(Cond("crisis regime: no entries", False))
    stale = start <= minute < end and (now - at).total_seconds() > STALE_SEC
    return {"side": side, "rules": rules, "day": day, "at": at, "stale": stale, "adx_side": adx_side}


# ---- what the books hold ------------------------------------------------------------------------------------------------

def books(db_path: str, day: str) -> dict:
    """The main book's paper record today (open trades, count) and Gold's position, wallet and loss room. Read-only."""
    out = {"n11_open": [], "n11_count": 0, "gold_open": None, "gold": None}
    from pathlib import Path
    con = sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
    con.row_factory = sqlite3.Row
    try:
        names = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "fno_n11_paper" in names:
            rows = [dict(r) for r in con.execute(
                "SELECT strategy,direction,tradingsymbol,entry_time,entry_premium,stop_underlying,target_underlying,status "
                "FROM fno_n11_paper WHERE underlying='NIFTY' AND source=? AND entry_time >= ? AND entry_time < ? "
                "ORDER BY entry_time", ("N11_PAPER", day, day + "T99"))]
            out["n11_count"] = len(rows)
            out["n11_open"] = [r for r in rows if r["status"] == "OPEN"]
        if "sn_gold_positions" in names:
            g = con.execute("SELECT tradingsymbol,pieces,entry_time,stop_price FROM sn_gold_positions WHERE status='OPEN' "
                            "ORDER BY entry_time DESC LIMIT 1").fetchone()
            out["gold_open"] = dict(g) if g else None
            realized = float(con.execute("SELECT COALESCE(SUM(net),0) FROM sn_gold_positions WHERE session_date=? AND "
                                         "status='CLOSED'", (day,)).fetchone()[0])
            wallet_row = (con.execute("SELECT wallet FROM sn_gold_wallet WHERE id=1").fetchone()
                          if "sn_gold_wallet" in names else None)
            gate = (con.execute("SELECT vol_up FROM fno_n11_gate WHERE session_date=?", (day,)).fetchone()
                    if "fno_n11_gate" in names else None)
            if wallet_row:
                out["gold"] = {"wallet": float(wallet_row[0]), "realized": realized,
                               "vol_up": bool(gate[0]) if gate else False}
    finally:
        con.close()
    return out


# ---- the lines ------------------------------------------------------------------------------------------------------

def _mark(c: Cond) -> str:
    return f"{'✅' if c.ok else '❌'} {c.label}"


def _option_at(level: float, *, fut: Optional[float], entry: Optional[float], delta: Optional[float], d: int) -> str:
    if not (fut and entry and delta):
        return ""
    px = entry + d * abs(float(delta)) * (level - fut)
    return f" (option ≈ ₹{max(px, 0.05):,.0f})"


def view_lines(view: dict, held: Optional[dict], *, now: datetime, fut: Optional[float] = None,
               entry: Optional[float] = None, delta: Optional[float] = None, underlying: str = "NIFTY") -> list:
    """The block, short: the day's conditions, one line per rule (met ✅ / not ❌), what the books hold, Gold's terms."""
    side = view["side"]
    d = 1 if side == "CE" else -1
    kind = "call" if d > 0 else "put"
    when = view["at"].strftime("%H:%M")
    head = f"🤖 Sentinel's rules for a {kind} (its look at {when}"
    head += ", data not refreshed since)" if view["stale"] else ")"
    day = list(view["day"])
    if held is not None:                   # the paper record's own limits (fno_n11.record_paper_signal's entry state)
        most, count = int(settings.FNO_MAX_TRADES_PER_DAY), int(held.get("n11_count") or 0)
        day.append(Cond(f"{count} of {most} trades used", count < most))
        if len(held.get("n11_open") or []) >= int(settings.FNO_MAX_CONCURRENT):
            day.append(Cond(f"already {len(held['n11_open'])} open", False))
    lines = [head + ": " + " · ".join(_mark(c) for c in day)]
    if not view["rules"]:
        lines.append("• No entry rule runs today.")
    for rule in view["rules"]:
        if rule.fired:
            text = (f"✅ {rule.title} fires for {kind}s: its stop {underlying} {_lvl(rule.stop)}"
                    f"{_option_at(rule.stop, fut=fut, entry=entry, delta=delta, d=d)}, target {_lvl(rule.target)}"
                    f"{_option_at(rule.target, fut=fut, entry=entry, delta=delta, d=d)}, out after {rule.minutes:.0f} min")
            lines.append(text + (f"; {rule.note}." if rule.note else "."))
            continue
        body = " ".join(_mark(c) for c in rule.conds) if rule.conds else rule.note
        if rule.conds and rule.note:
            body += f" ({rule.note})"
        if rule.other_side:
            body += f" · it fires for {'puts' if d > 0 else 'calls'} now"
        lines.append(f"• {rule.title}: {body}")
    if held is not None:
        for r in held.get("n11_open") or []:
            mark = "same side" if (r["direction"] == "LONG") == (d > 0) else "other side"
            lines.append(f"🤖 Main holds {_symbol(r['tradingsymbol'])} since {str(r['entry_time'])[11:16]} ({mark}): stop "
                         f"{underlying} {_lvl(float(r['stop_underlying']))}, target {_lvl(float(r['target_underlying']))}.")
        lines.append(_gold_line(held, d))
    return [line for line in lines if line]


def _symbol(tradingsymbol: str) -> str:
    s = str(tradingsymbol)
    return f"{s[-7:-2]} {s[-2:]}" if s[-2:] in ("CE", "PE") and s[-7:-2].isdigit() else s


def _gold_line(held: dict, d: int) -> str:
    import sn_gold
    g = held.get("gold_open")
    if g:
        import json
        lots = sum(int(n) for _e, n in json.loads(g["pieces"] or "[]"))
        return (f"🥇 Gold holds {lots} lot{'s' if lots != 1 else ''} of {_symbol(g['tradingsymbol'])} since "
                f"{str(g['entry_time'])[11:16]}: out at ₹{float(g['stop_price']):,.2f}. It takes one trade at a time.")
    w = held.get("gold")
    if not w:
        return ""
    wallet = w["wallet"]
    loss = float(settings.SN_GOLD_DAY_LOSS_SHARE) * wallet
    room = loss + w["realized"]
    if room < 0.05 * loss:
        return f"🥇 Gold: today's loss limit (₹{loss:,.0f}) is used up: no more trades today."
    lots = sn_gold.lots_for(wallet, w["vol_up"])
    depth = sn_gold.itm_depth(wallet / max(1, lots))
    return (f"🥇 Gold copies the main's signal: {lots} lot{'s' if lots != 1 else ''}, {depth} strike{'s' if depth != 1 else ''} "
            f"deeper in the money, out when its loss reaches ₹{room:,.0f}.")


def early_line(now: datetime, expiry_day: bool = False, underlying: str = "NIFTY") -> str:
    """Before the scan's first look of the day (it starts at the entry window): when the rules begin."""
    start = int(settings.FNO_ENTRY_START_MIN)
    if expiry_day and not settings.FNO_EXPIRY_DAY_ENTRIES:
        return f"🤖 Sentinel's rules: ❌ {underlying} expiry: its main book and Gold buy nothing today."
    return (f"🤖 Sentinel's rules: they start at {_hhmm(start)}, after the first 30 minutes' range "
            f"(the 20-min break from 09:35; the pullback from {_hhmm(TPB_FROM_MIN)}).")


def summary(view: dict) -> dict:
    """What the block said, kept with the check (for a later on-side / off-side score)."""
    return {"side": view["side"], "at": view["at"].isoformat(), "stale": view["stale"], "adx_side": view["adx_side"],
            "day_ok": all(c.ok for c in view["day"]),
            "rules": {r.key: {"fired": r.fired, "other_side": r.other_side, "met": sum(c.ok for c in r.conds),
                              "of": len(r.conds)} for r in view["rules"]}}
