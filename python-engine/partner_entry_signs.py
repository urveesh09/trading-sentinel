"""[EQ01 2026-12-14] Entry signs: what was true of the moment of each partner buy, with the partner's own record.

The owner, Dec 14: "the entry of the partner should improve ... the worst case should be they get very little
profit, but the losses that they have is not acceptable". Two studies the same evening (read-only, Production and
the Breeze history):

  * 7 years of NIFTY minutes (2019-03..2026-11, 239,104 entry points, calls and puts): no chart factor moves the
    next 5-30 minutes by more than about 1-2 points on average (direction 48-52%), under the ~3 points a partner
    trade costs. The chart cannot time an entry well enough to pay for it.
  * The partner's own 782 scored trades (Oct 27 - Dec 14): what separated their bad entries from their good ones
    was the moment's state, known at the buy. A buy within 3 minutes of closing a loss averaged -Rs 656 (468)
    against +Rs 271 for the rest (314); chasing (NIFTY already ran a normal 5-minute move their way in the last 5
    minutes) -Rs 658 (200) against -Rs 155; against the day (NIFTY more than 1.5 normal moves on the wrong side of
    its first-minute price) -Rs 773 (124) against -Rs 191; a switch of side within 5 minutes -Rs 552 (105) against
    -Rs 242. Any of the four: -Rs 565 (606); none: +Rs 685 (176). The split held in both halves of the period
    and on 15 of 22 days. In-sample and seen: the forward record (``record_lines``) is the check.

So the watch tells each sign with that record: in the check before a buy, in the message after a buy, and a pause
message after each losing sale. Messages only: nothing is blocked (the partner's broker account is read-only here).
A "normal move" is the mean absolute change between consecutive 5-minute closes of the index's front future over
its last full session, as in the study (about 14 NIFTY points in late 2026).
"""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from typing import Optional

import pytz

IST = pytz.timezone("Asia/Kolkata")

PAUSE_MIN = 3            # a buy this soon after a losing sale is "after a loss"
FLIP_MIN = 5             # a buy of the other side this soon after the last trade closed is "a switch"
CHASE_MOVES = 1.0        # normal moves the index ran the buy's way in the last 5 minutes
AGAINST_MOVES = 1.5      # normal moves the index stands on the wrong side of its first-minute price
RUN_MIN = 5
MIN_SESSION_BARS = 40    # five-minute bars a session needs to give the normal move
STATE_PREFIX = "entrysigns"
STUDY_SPAN = "Oct 27–Dec 14"
# (flagged trades, their average, the other trades, their average), rupees after charges; the study above.
STUDY = {
    "AFTER_LOSS": (468, -656, 314, 271),
    "CHASING": (200, -658, 582, -155),
    "AGAINST_DAY": (124, -773, 658, -191),
    "FLIP": (105, -552, 677, -242),
    "ANY": (606, -565, 176, 685),
}
ORDER = ("AFTER_LOSS", "FLIP", "CHASING", "AGAINST_DAY")
TICK = 0.05


def _rs(value: float) -> str:
    sign = "−" if value < 0 else "+"
    return f"{sign}₹{abs(value):,.0f}"


def _px(value: float) -> str:
    from partner_coach import _px as coach_px
    return coach_px(value)


def _naive(at: datetime) -> datetime:
    if at.tzinfo is None:
        return at
    return at.astimezone(IST).replace(tzinfo=None)


def side_of(symbol: str) -> int:
    """+1 for a call (bets the index up), -1 for a put; 0 when neither."""
    return 1 if symbol.endswith("CE") else -1 if symbol.endswith("PE") else 0


def _hhmm(at: Optional[datetime]) -> str:
    return _naive(at).strftime("%H:%M") if at is not None else "?"


# ---- the index: the normal move and the signs at a moment ------------------------------------------------------

def normal_move(five_bars, day: date) -> Optional[float]:
    """The mean absolute change between consecutive 5-minute closes over the last full session before ``day``.
    ``five_bars``: a frame indexed by naive IST bar start with a ``close`` column, or rows (start, ..., close)."""
    rows = _rows(five_bars)
    sessions: dict = {}
    for start, close in rows:
        if start.date() < day:
            sessions.setdefault(start.date(), []).append((start, close))
    for session in sorted(sessions, reverse=True):
        bars = sorted(sessions[session])
        if len(bars) >= MIN_SESSION_BARS:
            changes = [abs(b[1] - a[1]) for a, b in zip(bars, bars[1:])]
            value = sum(changes) / len(changes)
            return value if value > 0 else None
    return None


def _rows(frame) -> list:
    """(start, close) pairs from a frame (naive IST index, ``close``) or from (start, open, high, low, close, ...)."""
    if frame is None:
        return []
    if hasattr(frame, "iterrows"):
        return [(ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else ts, float(r["close"]))
                for ts, r in frame.iterrows()]
    return [(row[0], float(row[4])) for row in frame]


def _minute_rows(frame) -> list:
    """(start, high, low, close, volume) from a 1-minute frame or rows (start, open, high, low, close[, volume])."""
    if frame is None:
        return []
    if hasattr(frame, "iterrows"):
        return [(ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else ts, float(r["high"]), float(r["low"]),
                 float(r["close"]), float(r["volume"]) if "volume" in r and r["volume"] == r["volume"] else 0.0)
                for ts, r in frame.iterrows()]
    return [(row[0], float(row[2]), float(row[3]), float(row[4]), float(row[5]) if len(row) > 5 else 0.0)
            for row in frame]


def index_signs(minute_bars, *, side: int, at: datetime, normal: Optional[float],
                price: Optional[float] = None) -> Optional[dict]:
    """The index's part of the signs at ``at`` for a buy betting ``side`` (+1 up, -1 down), from today's 1-minute
    bars of its front future (closed by ``at``) and ``price`` (a current price; else the last closed bar's close).
    None when today's bars or the normal move are missing."""
    if not normal or normal <= 0 or side not in (1, -1):
        return None
    t = _naive(at)
    bars = sorted(b for b in _minute_rows(minute_bars)
                  if b[0].date() == t.date() and b[0] + timedelta(minutes=1) <= t)
    if not bars or (bars[0][0].hour, bars[0][0].minute) != (9, 15):
        return None
    now_px = float(price) if price else bars[-1][3]
    before = [b for b in bars if b[0] + timedelta(minutes=1) <= t - timedelta(minutes=RUN_MIN)]
    if not before:
        return None
    ref = before[-1][3]
    before15 = [b for b in bars if b[0] + timedelta(minutes=1) <= t - timedelta(minutes=15)]
    first = bars[0][3]                                   # the first minute's close, as the study's "open"
    run = (now_px - ref) * side
    from_open = (now_px - first) * side
    volume = sum(b[4] for b in bars)
    vwap = (sum((b[1] + b[2] + b[3]) / 3 * b[4] for b in bars) / volume) if volume > 0 else None
    return {"normal": round(normal, 2), "price": round(now_px, 2), "run": round(run, 1),
            "from_open": round(from_open, 1), "vwap_gap": round((now_px - vwap) * side, 1) if vwap else None,
            "chasing": run >= CHASE_MOVES * normal, "against_day": from_open <= -AGAINST_MOVES * normal,
            # [EQ02] The raw facts for the check's moment line (index points, not by side).
            "open": round(first, 2), "vwap": round(vwap, 2) if vwap else None,
            "high": round(max(max(b[1] for b in bars), now_px), 2), "low": round(min(min(b[2] for b in bars), now_px), 2),
            "move5": round(now_px - ref, 1), "move15": round(now_px - before15[-1][3], 1) if before15 else None}


# ---- the book: after a loss, a switch of side ------------------------------------------------------------------

def trip_signs(first_at: datetime, symbol: str, trips: list, *, key: Optional[str] = None) -> dict:
    """A buy's signs from the day's round trips (objects with first_at, closed_at, realised(), tradingsymbol,
    carried, key): within PAUSE_MIN of closing a loss; the other side within FLIP_MIN of the last trade's close."""
    others = [t for t in trips if getattr(t, "key", None) != key and not getattr(t, "carried", False)]
    closed = [t for t in others if t.closed_at is not None and t.closed_at <= first_at]
    out: dict = {}
    if closed:
        last = max(closed, key=lambda t: t.closed_at)
        result = last.realised()
        minutes = (first_at - last.closed_at).total_seconds() / 60
        if result is not None and result < 0 and minutes < PAUSE_MIN:
            out["after_loss"] = {"loss": round(-result, 2), "minutes": int(minutes), "at": _hhmm(last.closed_at)}
    earlier = [t for t in others if t.first_at < first_at]
    if earlier:
        prev = max(earlier, key=lambda t: t.first_at)
        mine, theirs = side_of(symbol), side_of(prev.tradingsymbol)
        if (prev.closed_at is not None and prev.closed_at <= first_at and mine and theirs and mine != theirs
                and (first_at - prev.closed_at).total_seconds() / 60 < FLIP_MIN):
            out["flip"] = {"minutes": int((first_at - prev.closed_at).total_seconds() // 60),
                           "from": "call" if theirs == 1 else "put"}
    return out


def combine(index: Optional[dict], book: dict) -> dict:
    """The signs of one buy: ``signs`` (in ORDER), ``index`` (its numbers, or None when not read), ``book``."""
    signs = []
    if book.get("after_loss"):
        signs.append("AFTER_LOSS")
    if book.get("flip"):
        signs.append("FLIP")
    if index and index.get("chasing"):
        signs.append("CHASING")
    if index and index.get("against_day"):
        signs.append("AGAINST_DAY")
    return {"signs": signs, "index": index, "book": book}


# ---- the words ---------------------------------------------------------------------------------------------------

def _sign_words(name: str, found: dict, underlying: str, side: int) -> str:
    book, index = found.get("book") or {}, found.get("index") or {}
    if name == "AFTER_LOSS":
        a = book["after_loss"]
        return f"{a['minutes']} min after a −₹{a['loss']:,.0f} loss"
    if name == "FLIP":
        f = book["flip"]
        now_side = "put" if f["from"] == "call" else "call"
        return f"a {now_side} {f['minutes']} min after your {f['from']}"
    if name == "CHASING":
        return f"chasing: {underlying} ran {abs(index['run']):,.0f} pts your way in the last 5 min"
    if name == "AGAINST_DAY":
        where = "under" if side == 1 else "over"
        text = f"against the day: {underlying} {abs(index['from_open']):,.0f} pts {where} its open"
        if index.get("vwap_gap") is not None and index["vwap_gap"] < 0:
            text += f" and {where} its day average (VWAP)"
        return text
    return name


def signs_lines(found: Optional[dict], underlying: str, side: int, *, skip: tuple = ()) -> list:
    """One or two lines: the signs with the partner's record, or that none was found (only when the index was
    read: without it the index's signs are not known). ``skip``: signs another line of the message already says
    (they still count for the record line). Never "buy" or "don't buy"."""
    if not found:
        return []
    signs = found.get("signs") or []
    if signs:
        named = [_sign_words(s, found, underlying, side) for s in signs if s not in skip]
        n, avg, n_clean, avg_clean = STUDY["ANY"]
        record = (f"📊 Your buys with any of these signs: {_rs(avg)} on average ({n} trades); with none: "
                  f"{_rs(avg_clean)} ({n_clean}). {STUDY_SPAN}.")
        return ([f"⚠️ Entry signs: {' · '.join(named)}."] if named else []) + [record]
    if found.get("index") is None:
        return []
    n, avg, n_clean, avg_clean = STUDY["ANY"]
    return [f"✅ No entry sign now (chasing, against the day, after a loss, a switch of side). Your buys with none: "
            f"{_rs(avg_clean)} on average ({n_clean} trades, {STUDY_SPAN})."]


def _pts(value: float) -> str:
    return f"{'+' if value > 0 else '−' if value < 0 else '±'}{abs(value):,.0f}"


def moment_line(index: Optional[dict], underlying: str, side: int) -> str:
    """[EQ02] Where the index stands at this moment, facts only: against today's VWAP (on the buy's side or
    against it), the open and the day's range, and the last 5 and 15 minutes (index points). The
    partner's Dec 14 record split by VWAP, the range or the clock adds nothing beyond the entry signs (their
    losses there are the signs' trades), so this line carries no record and no lean. "" without the index."""
    if not index or index.get("open") is None:
        return ""
    p = index["price"]
    parts = [f"{underlying} fut {p:,.0f}"]
    if index.get("vwap"):
        gap = p - index["vwap"]
        if abs(gap) < 1:
            parts.append(f"at today's VWAP {index['vwap']:,.0f}")
        else:
            where = "on your side" if gap * side > 0 else "against you"
            parts.append(f"{abs(gap):,.0f} {'over' if gap > 0 else 'under'} today's VWAP {index['vwap']:,.0f} "
                         f"({where})")
    gap = p - index["open"]
    parts.append("at the open" if abs(gap) < 1 else f"{abs(gap):,.0f} {'over' if gap > 0 else 'under'} the open")
    hi, lo = index["high"], index["low"]
    if hi > lo:
        pos = (p - lo) / (hi - lo)
        at = ("at the day's high" if pos >= 0.9 else "at the day's low" if pos <= 0.1
              else "upper part" if pos >= 0.6 else "lower part" if pos <= 0.4 else "middle")
        parts.append(f"day {lo:,.0f}–{hi:,.0f} ({at})")
    moves = f"last 5 min {_pts(index['move5'])}"
    if index.get("move15") is not None:
        moves += f", 15 min {_pts(index['move15'])}"
    parts.append(moves)
    return "📍 " + " · ".join(parts) + "."


def time_value_line(premium: Optional[float], strike: float, opt_type: str, fut: Optional[float], expiry,
                    today, underlying: str) -> str:
    """[EQ02] How much of the premium is time value, which is gone at expiry: all of it unless the index ends past
    the strike. From the front future (about the index; the option settles on the index). "" without a price."""
    if not premium or premium <= 0 or not fut or expiry is None:
        return ""
    inside = max(0.0, fut - strike) if opt_type == "CE" else max(0.0, strike - fut)
    value = premium - inside
    if value <= 0.05 * premium:
        return ""
    when = "today at the close" if expiry == today else f"on {expiry:%d %b}"
    if inside <= 0:
        way = "over" if opt_type == "CE" else "under"
        return (f"⏱ All {_px(premium)} is time value: it goes to ₹0 by expiry ({when}) unless {underlying} ends "
                f"{way} {strike:,.0f}, about {abs(fut - strike):,.0f} pts away now.")
    return (f"⏱ {_px(premium)} is about {_px(round(inside, 2))} in the money and {_px(round(value, 2))} time value; "
            f"the time value goes to ₹0 by expiry ({when}).")


def limit_line(bid: Optional[float], ask: Optional[float], qty: int) -> str:
    """A buy limit between the bid and the ask (rounded down to a tick), when the gap is at least two ticks."""
    if not bid or not ask or bid <= 0 or ask <= bid or ask - bid < 2 * TICK - 1e-9 or qty <= 0:
        return ""
    mid = int(round((bid + ask) / 2 / TICK + 1e-9)) * TICK
    limit = min(round(mid, 2), round(ask - TICK, 2))
    if limit <= bid:
        return ""
    return (f"💡 A limit buy at {_px(limit)} (between bid {_px(bid)} and ask {_px(ask)}) instead of market: "
            f"₹{(ask - limit) * qty:,.0f} less on {qty} if it fills.")


def pause_text(name: str, loss: float, closed_at: datetime) -> str:
    """After a losing sale: the loss and the partner's record on buying again within PAUSE_MIN."""
    return f"⏸ −₹{loss:,.0f} on {name}.\n" + pause_line(closed_at)


def pause_line(closed_at: datetime) -> str:
    n, avg, n_rest, avg_rest = STUDY["AFTER_LOSS"]
    until = _naive(closed_at) + timedelta(minutes=PAUSE_MIN)
    return (f"Wait {PAUSE_MIN} min, till {until:%H:%M}, before the next buy: your buys within {PAUSE_MIN} min of a "
            f"loss averaged {_rs(avg)} ({n} trades); your other buys {_rs(avg_rest)} ({n_rest}).")


# ---- the record: kept at each buy, counted each evening ---------------------------------------------------------

def state_key(day: str, position_key: str) -> str:
    return f"{STATE_PREFIX}:{day}:{position_key}"


async def store(db_path: str, day: str, position_key: str, found: dict, now: datetime) -> None:
    """The signs as known at the buy: written once (a later write never replaces them)."""
    import aiosqlite
    value = json.dumps({"signs": found.get("signs") or [], "index": found.get("index") is not None,
                        "at": now.isoformat()})
    async with aiosqlite.connect(db_path) as db:
        await db.execute("INSERT OR IGNORE INTO partner_watch_state(key,value,updated_at) VALUES(?,?,?)",
                         (state_key(day, position_key), value, now.isoformat()))
        await db.commit()


def tally(trips: list, kept: dict) -> dict:
    """Closed, not carried trips (dicts with position_key, realised) split by their kept signs: SIGN (any sign),
    CLEAN (none, the index read), UNKNOWN (nothing kept, or no sign without the index)."""
    out = {"SIGN": [], "CLEAN": [], "UNKNOWN": []}
    for trip in trips:
        if trip.get("carried") or trip.get("realised") is None:
            continue
        found = kept.get(trip["position_key"])
        if found is None:
            out["UNKNOWN"].append(trip["realised"])
        elif found.get("signs"):
            out["SIGN"].append(trip["realised"])
        elif found.get("index"):
            out["CLEAN"].append(trip["realised"])
        else:
            out["UNKNOWN"].append(trip["realised"])
    return out


def _group(label: str, values: list) -> str:
    won = sum(1 for v in values if v > 0)
    return f"{label}: {len(values)} trade{'s' if len(values) != 1 else ''}, {_rs(sum(values))} (won {won})"


def tally_lines(today: dict, since: dict, first_day: Optional[str], day: Optional[str] = None) -> list:
    """The evening's lines: today's split and the forward record since the first day kept (from its second day)."""
    if not today["SIGN"] and not today["CLEAN"]:
        return []
    lines = ["📏 Entry signs today. " + _group("With a sign", today["SIGN"]) + ". " + _group("With none",
                                                                                         today["CLEAN"]) + "."]
    if today["UNKNOWN"]:
        lines[0] += f" {len(today['UNKNOWN'])} not judged."
    if first_day and first_day != day and (since["SIGN"] or since["CLEAN"]):
        def avg(values):
            return _rs(sum(values) / len(values)) if values else "–"
        start = datetime.fromisoformat(first_day).strftime("%d %b")
        lines.append(f"Since {start}: with a sign {avg(since['SIGN'])} a trade ({len(since['SIGN'])}); with none "
                     f"{avg(since['CLEAN'])} ({len(since['CLEAN'])}). Before: {_rs(STUDY['ANY'][1])} and "
                     f"{_rs(STUDY['ANY'][3])} ({STUDY_SPAN}).")
    return lines


def read_record(db_path: str, day: str) -> tuple:
    """(today's split, the split since the first kept day, that day): read-only."""
    import sqlite3
    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as db:
        kept_rows = db.execute("SELECT key, value FROM partner_watch_state WHERE key LIKE ?",
                               (f"{STATE_PREFIX}:%",)).fetchall()
        kept: dict = {}
        days = set()
        for key, value in kept_rows:
            _prefix, kday, pkey = key.split(":", 2)
            try:
                kept[(kday, pkey)] = json.loads(value)
            except ValueError:
                continue
            days.add(kday)
        if not days:
            return {"SIGN": [], "CLEAN": [], "UNKNOWN": []}, {"SIGN": [], "CLEAN": [], "UNKNOWN": []}, None
        first = min(days)
        rows = db.execute("SELECT session_date, position_key, realised, carried FROM partner_watch_trips "
                          "WHERE session_date>=? AND session_date<=?", (first, day)).fetchall()
    trips = [{"day": d, "position_key": k, "realised": r, "carried": c} for d, k, r, c in rows]
    today = tally([t for t in trips if t["day"] == day], {k: v for (d, k), v in kept.items() if d == day})
    since = {"SIGN": [], "CLEAN": [], "UNKNOWN": []}
    for d in sorted({t["day"] for t in trips}):
        part = tally([t for t in trips if t["day"] == d], {k: v for (dd, k), v in kept.items() if dd == d})
        for name in since:
            since[name].extend(part[name])
    return today, since, first


async def evening_tally(db_path: str, day: str, now: datetime) -> str:
    """After the close (partner_orchestrator.partner_eod_wrap): the day's split and the forward record, to the
    partner (once a day) and the owner. The status, for the log."""
    from config import settings
    if not getattr(settings, "PARTNER_WATCH_ENTRY_SIGNS_ENABLED", False):
        return "disabled"
    import asyncio
    today, since, first = await asyncio.to_thread(read_record, db_path, day)
    lines = tally_lines(today, since, first, day)
    if not lines:
        return "nothing_kept"
    text = "\n".join(lines)
    from partner_orchestrator import send_daily
    sent = await send_daily(db_path, "entry_signs", day, text, now)
    try:
        from operator_alert import notify_operator
        await notify_operator("Partner " + text, event="partner_entry_signs")
    except Exception:                 # the partner's copy is the one that matters
        pass
    return str((sent or {}).get("status"))
