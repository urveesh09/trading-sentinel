"""Opt-in call-put parity underlying: option seconds plus a one-minute index.

For one strike K the underlying is U(e) = K + C*(e) - P*(e). Here e is a
bar-end second and C*(e) or P*(e) is the close of that leg's positive-volume 1 s
bar ending at e, else the one ending at e-1. U is close-only: it has no open,
high or low and cannot be aggregated. With the one-second availability lag,
U(e) is visible from e+1.

U's close is the double (K + C) - P of the stored source doubles, evaluated left
to right. round(close * 100) gives its exact value in paise. The two readings
differ only when comparing U with another price that ties it exactly.

The lane reads a mixed snapshot holding one expiry's 1 s option rows and that
day's one-minute index rows. Any other row is refused, so a native 1 s index
cannot reach a policy. The one-minute index keeps its own 60 s width and is
visible only after its end plus the lag.

K and O (the open of the 09:15 one-minute index bar) are usable from 09:16:00.
A strike is eligible when both its legs printed positive volume in a bar that
started before 09:16:00. K is the eligible strike nearest O, lower on a tie.
"""
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from math import isfinite
from pathlib import Path
from types import MappingProxyType
import json
import sqlite3

from .bars import Bar, BarSession, BarTape, allow_session
from .evidence import Calendar, File, Tariff

FORMAT = "breeze-parity-u-v1"
OPEN_BAR = 9 * 3600 + 15 * 60
USABLE_AT = OPEN_BAR + 60
UNDERLYING_TOKEN, MINUTE_TOKEN, FIRST_OPTION_TOKEN = 1, 2, 3


@dataclass(frozen=True)
class ParitySession(BarSession):
    """A dated mixed snapshot. Same identity fields as a native bar session."""

    def __post_init__(self):
        BarSession.__post_init__(self)
        if self.native_seconds != 1 or self.availability_lag != 1 or self.future_expiry is not None:
            raise ValueError("The parity lane needs 1 s options, a 1 s availability lag and no future")

    @classmethod
    def read(cls, path):
        path = Path(path)
        row = json.loads(path.read_text(encoding="utf-8"))
        if row.pop("format") != FORMAT:
            raise ValueError("Expected a parity-underlying snapshot")
        file = row["database"]
        return cls(**(row | dict(database=File(path.parent / file["path"], file["sha256"]),
                                 calendar=Calendar(**row["calendar"]),
                                 tariff=Tariff(**row["tariff"]))))


def paise(price):
    value = round(price * 100)
    if abs(price * 100 - value) > 1e-6:
        raise ValueError("Source price is finer than one paisa")
    return value


def traded(bar):
    return bar.volume is not None and isfinite(bar.volume) and bar.volume > 0


def _load(spec):
    """Read the mixed snapshot, refusing anything that is not one of its two streams."""
    streams = defaultdict(list)
    uri = spec.database.path.resolve().as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        rows = conn.execute("SELECT kind, underlying, expiry, strike, opt, interval, datetime,"
                            " open, high, low, close, volume FROM candles"
                            " ORDER BY kind, expiry, strike, opt, interval, datetime")
        for kind, underlying, expiry, strike, side, interval, stamp, op, high, low, close, volume in rows:
            if (kind == "option" and interval == "1second" and underlying == spec.underlying
                    and expiry == spec.date and side in ("CE", "PE")):
                width = 1
            elif (kind, interval, underlying, expiry, strike, side) == (
                    "index", "1minute", spec.underlying, "", 0, ""):
                width = 60
            else:
                raise ValueError(f"Mixed snapshot holds unexpected evidence: {kind} {interval}")
            point = datetime.fromisoformat(stamp)
            if point.date().isoformat() != spec.date or point.microsecond or point.utcoffset() is not None:
                raise ValueError("Expected local Breeze interval-start timestamps")
            start = (point.hour * 60 + point.minute) * 60 + point.second
            if start % width:
                raise ValueError("Off-grid native bar")
            if not (all(x is not None and isfinite(x) and x > 0 for x in (op, high, low, close))
                    and low <= min(op, close) <= max(op, close) <= high):
                continue  # keep a coverage gap rather than pricing an invalid candle
            sequence = streams[kind, strike, side]
            if sequence and start <= sequence[-1].start:
                raise ValueError("Duplicate or regressing Breeze bar")
            sequence.append(Bar(start, start + width, op, high, low, close, volume))
    return streams


def choose_strike(options, open_paise):
    """options maps (strike, side) to bars. Uses only bars that started before 09:16."""
    printed = defaultdict(set)
    for (strike, side), bars in options.items():
        if any(bar.start < USABLE_AT and traded(bar) for bar in bars):
            printed[strike].add(side)
    eligible = sorted(strike for strike, sides in printed.items() if sides == {"CE", "PE"})
    if not eligible:
        raise ValueError("DATA_BLOCKED: no strike printed both legs before 09:16")
    return min(eligible, key=lambda k: (abs(paise(k) - open_paise), k)), eligible


def parity_series(call, put, strike):
    """Ascending {bar-end second: (strike + C) - P} from closes aged zero or one second."""
    c = {bar.end: bar.close for bar in call if traded(bar)}
    p = {bar.end: bar.close for bar in put if traded(bar)}
    for price in (strike, *c.values(), *p.values()):
        paise(price)  # refuse a source price that is not on a paisa grid
    series = {}
    for end in sorted({e + age for e in (*c, *p) for age in (0, 1)}):
        calls = c.get(end, c.get(end - 1))
        puts = p.get(end, p.get(end - 1))
        if calls is not None and puts is not None:
            value = strike + calls - puts
            if value <= 0:
                raise ValueError("Parity underlying is not positive")
            series[end] = value
    return series


class ParityBarTape(BarTape):
    """Same trade-bar execution evidence; only the underlying stream is synthetic."""

    # Entry stress rules and the gap sensitivity need the decision close.
    record_decision_close = True

    def __init__(self, spec, *, allow_prospective=False):
        if not isinstance(spec, ParitySession):
            raise TypeError("The parity tape needs a parity session")
        allow_session(spec, allow_prospective)
        spec.verify_files()
        self.spec = spec
        streams = _load(spec)
        minutes = tuple(streams.pop(("index", 0, ""), ()))
        opening = next((bar for bar in minutes if bar.start == OPEN_BAR), None)
        if opening is None:
            raise ValueError("DATA_BLOCKED: no 09:15 one-minute index bar")
        open_paise = paise(opening.open)
        options = {(strike, side): tuple(bars) for (_, strike, side), bars in streams.items()}
        strike, eligible = choose_strike(options, open_paise)
        self.meta, self.raw, tokens = {}, {MINUTE_TOKEN: minutes}, {}
        for token, key in enumerate(sorted(options), start=FIRST_OPTION_TOKEN):
            tokens[key] = token
            self.meta[token] = dict(type=key[1], expiry=spec.date, strike=key[0])
            self.raw[token] = options[key]
        ce, pe = tokens[strike, "CE"], tokens[strike, "PE"]
        series = parity_series(self.raw[ce], self.raw[pe], strike)
        if not series:
            raise ValueError("DATA_BLOCKED: the chosen legs never printed together")
        self.raw[UNDERLYING_TOKEN] = tuple(
            Bar(end - 1, end, None, None, None, value, None) for end, value in series.items())
        self.meta[UNDERLYING_TOKEN] = dict(type="index", expiry="", strike=0,
                                           source="CALL_PUT_PARITY_CLOSE_ONLY")
        self.meta[MINUTE_TOKEN] = dict(type="index_minute", expiry="", strike=0,
                                       source="ONE_MINUTE_INDEX")
        self.options = {t: m for t, m in self.meta.items() if m["type"] in ("CE", "PE")}
        self.spot, self.future, self.minute = UNDERLYING_TOKEN, None, MINUTE_TOKEN
        self.starts = {t: tuple(bar.start for bar in rows) for t, rows in self.raw.items()}
        self.registration = {t: rows[0].end + spec.availability_lag for t, rows in self.raw.items()}
        self.parity = MappingProxyType(dict(strike=strike, open=opening.open, open_paise=open_paise,
                                            ce=ce, pe=pe, eligible_strikes=len(eligible)))
        self.aggregate = lru_cache(maxsize=256)(self.aggregate)

    def aggregate(self, token, width, full):
        if token == self.spot and width != 1:
            raise ValueError("The parity underlying is close-only and cannot be aggregated")
        if token == self.minute:
            if width != 60:
                raise ValueError("The one-minute index keeps its own 60 s width")
            rows = self.raw[token]
            return tuple(bar.end for bar in rows), rows
        return super().aggregate(token, width, full)

    def reveal_parity(self, clock):
        return self.parity if clock >= USABLE_AT else None

    def coverage(self):
        calendar = self.spec.calendar
        ends = {bar.end for bar in self.raw[self.spot]}
        seconds = range(calendar.entry_open, calendar.entry_end)
        return super().coverage() | dict(parity=dict(
            self.parity, underlying_seconds=sum(t - self.spec.availability_lag in ends for t in seconds),
            entry_seconds=len(seconds)))
