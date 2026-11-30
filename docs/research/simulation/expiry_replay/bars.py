"""Breeze trade-bar evidence. No receipt time, bid, ask or depth is invented."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass
from datetime import date, datetime
from functools import lru_cache
from math import isfinite
from pathlib import Path
from types import MappingProxyType
import json
import sqlite3

from .evidence import Calendar, File, Settlement, Tariff
from .protection import allow_session

INTERVAL = {1: "1second", 10: "10second", 60: "1minute"}


@dataclass(frozen=True)
class BarSession:
    date: str
    underlying: str
    lot_units: int
    tick_paise: int
    lot_basis: str
    native_seconds: int
    availability_lag: float
    future_expiry: str | None
    calendar: Calendar
    tariff: Tariff
    database: File
    exposure: str = "EXPOSED"
    # Opt-in: the official settlement value, needed only by a cash-settling study.
    settlement: Settlement | None = None

    def __post_init__(self):
        if date.fromisoformat(self.date).isoformat() != self.date or self.underlying not in ("NIFTY", "SENSEX"):
            raise ValueError("Invalid Breeze date or underlying")
        if self.native_seconds not in INTERVAL or not isfinite(self.availability_lag) or self.availability_lag < 0:
            raise ValueError("Declare native interval and nonnegative assumed availability lag")
        if (self.tariff.lot != self.lot_units or type(self.tick_paise) is not int or self.tick_paise <= 0
                or not self.lot_basis.strip() or self.exposure not in ("EXPOSED", "PROSPECTIVE")):
            raise ValueError("Declare option units, their evidence, and outcome exposure")

    @classmethod
    def read(cls, path):
        path = Path(path)
        row = json.loads(path.read_text(encoding="utf-8"))
        if row.pop("format") != "breeze-sqlite-v1":
            raise ValueError("Expected a Breeze snapshot")
        file = row["database"]
        settlement = row.get("settlement")
        return cls(**(row | dict(database=File(path.parent / file["path"], file["sha256"]),
                                 calendar=Calendar(**row["calendar"]),
                                 tariff=Tariff(**row["tariff"]),
                                 settlement=Settlement(**settlement) if settlement else None)))

    def verify_files(self, *, allow_prospective=False):
        allow_session(self, allow_prospective)
        for suffix in ("-wal", "-journal"):
            if Path(str(self.database.path) + suffix).exists():
                raise ValueError("Use a sealed SQLite snapshot without an active journal")
        self.database.verify()


@dataclass(frozen=True, slots=True)
class Bar:
    start: int
    end: int
    open: float
    high: float
    low: float
    close: float
    volume: float | None
    # The number of original native intervals represented in this aggregate.
    leaves: int = 1
    last_source_end: int | None = None

    @property
    def observed_end(self):
        return self.end if self.last_source_end is None else self.last_source_end


def read_rows(conn, spec, *, spot_and_options=False):
    """Read one requested date and declared native interval from a sealed snapshot."""
    allow_session(spec, allow_prospective=True)
    fields = "kind, expiry, strike, opt, datetime, open, high, low, close, volume"
    order = " ORDER BY kind, expiry, strike, opt, datetime"
    limits = spec.underlying, spec.date, spec.date + " 23:59:59"
    clauses = "underlying=? AND datetime>=? AND datetime<=?"
    if spot_and_options:
        interval = INTERVAL[spec.native_seconds]
        index_where = "kind='index' AND expiry='' AND strike=0 AND opt='' AND interval=?"
        option_where = "kind='option' AND expiry=? AND interval=?"
        rows = conn.execute(f"SELECT {fields} FROM candles WHERE {clauses} AND {index_where}" + order,
                            (*limits, interval)).fetchall()
        rows.extend(conn.execute(f"SELECT {fields} FROM candles WHERE {clauses} AND {option_where}" + order,
                                 (*limits, spec.date, interval)))
    else:
        rows = conn.execute(f"SELECT {fields} FROM candles WHERE {clauses} AND interval=?"
                            " AND kind IN ('option', 'index', 'future')"
                            " AND (kind <> 'option' OR expiry=?)" + order,
                            (*limits, INTERVAL[spec.native_seconds], spec.date)).fetchall()
    if spec.native_seconds == 10 and not any(row[0] == "option" for row in rows):
        known = conn.execute("SELECT 1 FROM sqlite_master WHERE name='expiry_ten_second_v2'").fetchone()
        if known:
            rows.extend(conn.execute(
                "SELECT 'option', expiry, strike, opt, datetime, open, high, low, close, volume"
                f" FROM expiry_ten_second_v2 WHERE {clauses} AND expiry=?"
                " ORDER BY strike, opt, datetime", (*limits, spec.date)))
    return rows


class BarTape:
    fidelity = "TRADE_BAR_PROXY"

    def __init__(self, spec, *, allow_prospective=False):
        spec.verify_files(allow_prospective=allow_prospective)
        self.spec = spec
        streams = defaultdict(list)
        with closing(sqlite3.connect(spec.database.path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as conn:
            for kind, expiry, strike, side, stamp, op, high, low, close, volume in read_rows(conn, spec):
                if kind == "option" and side not in ("CE", "PE"):
                    raise ValueError("Unknown dated option side")
                point = datetime.fromisoformat(stamp)
                if point.date().isoformat() != spec.date or point.microsecond or point.utcoffset() is not None:
                    raise ValueError("Expected local Breeze interval-start timestamps")
                start = (point.hour * 60 + point.minute) * 60 + point.second
                if start % spec.native_seconds:
                    raise ValueError("Off-grid native bar")
                if not (all(x is not None and isfinite(x) and x > 0 for x in (op, high, low, close))
                        and low <= min(op, close) <= max(op, close) <= high):
                    # Keep a coverage gap rather than pricing an invalid candle.
                    continue
                key = kind, expiry, strike, side
                seq = streams[key]
                if seq and start <= seq[-1].start:
                    raise ValueError("Duplicate or regressing Breeze bar")
                seq.append(Bar(start, start + spec.native_seconds, op, high, low, close, volume))
        self.meta = {}
        self.raw = {}
        for t, (key, rows) in enumerate(sorted(streams.items()), start=1):
            kind, expiry, strike, side = key
            if kind == "future" and spec.future_expiry is not None and expiry != spec.future_expiry:
                continue
            self.meta[t] = dict(type=side if kind == "option" else kind, expiry=expiry, strike=strike)
            self.raw[t] = tuple(rows)
        spots = [t for t, m in self.meta.items() if m["type"] == "index"]
        futures = [t for t, m in self.meta.items() if m["type"] == "future"]
        self.options = {t: m for t, m in self.meta.items() if m["type"] in ("CE", "PE")}
        if len(spots) != 1 or not self.options or len(futures) > 1 or spec.future_expiry and not futures:
            raise ValueError("Need one index, same-expiry options and an unambiguous declared future, if used")
        self.spot, self.future = spots[0], futures[0] if futures else None
        self.starts = {t: tuple(x.start for x in rows) for t, rows in self.raw.items()}
        self.registration = {t: rows[0].end + spec.availability_lag for t, rows in self.raw.items()}
        self.aggregate = lru_cache(maxsize=256)(self.aggregate)

    def coverage(self):
        cal = self.spec.calendar
        def count(token):
            starts = self.starts.get(token, ())
            return bisect_left(starts, cal.entry_end) - bisect_left(starts, cal.entry_open)
        return dict(native_seconds=self.spec.native_seconds, index_rows=count(self.spot),
                    future_rows=count(self.future), option_series_with_entry_bars=sum(
                        bool(count(t)) for t in self.options),
                    option_series_with_tail=sum(any(cal.flat <= x <= cal.last_sale for x in self.starts[t])
                                                 for t in self.options))

    def interval(self, width):
        if type(width) is not int or not self.spec.native_seconds <= width <= 3600 or width % self.spec.native_seconds:
            raise ValueError("Cannot infer smaller or misaligned bars from this evidence")

    def aggregate(self, token, width, full):
        self.interval(width)
        seq = self.raw.get(token, ())
        if width == self.spec.native_seconds:
            return tuple(x.end for x in seq), seq
        bins = defaultdict(list)
        for bar in seq:
            bins[bar.start // width * width].append(bar)
        output = []
        for start, bars in bins.items():
            if full and len(bars) != width // self.spec.native_seconds:
                continue
            volume = sum(x.volume for x in bars) if all(x.volume is not None for x in bars) else None
            output.append(Bar(start, start + width, bars[0].open, max(x.high for x in bars),
                              min(x.low for x in bars), bars[-1].close, volume, len(bars), bars[-1].end))
        return tuple(x.end for x in output), tuple(output)

    def observed(self, token, at, width, *, full=True):
        ends, bars = self.aggregate(token, width, full)
        return bars[:bisect_right(ends, at - self.spec.availability_lag)]

    def openings(self, token, arrival, last):
        starts = self.starts[token]
        lo, hi = bisect_left(starts, arrival), bisect_right(starts, last)
        for i in range(lo, hi):
            bar = self.raw[token][i]
            if bar.volume is not None and isfinite(bar.volume) and bar.volume > 0:
                yield i, bar


@dataclass(frozen=True)
class BarView:
    """Completed and available OHLC only; a separate policy view from received depth."""

    _tape: BarTape
    clock: float
    width: int
    full: bool

    @property
    def spot(self):
        return self._tape.spot

    @property
    def future(self):
        return self._tape.future

    @property
    def tick(self):
        return self._tape.spec.tick_paise

    @property
    def parity(self):
        """Strike and opening reference of a parity-underlying tape, from 09:16. Else None."""
        reveal = getattr(self._tape, "reveal_parity", None)
        return None if reveal is None else reveal(self.clock)

    @property
    def minute_index(self):
        """The 60 s index token of a parity-underlying tape, else None."""
        return getattr(self._tape, "minute", None)

    @property
    def options(self):
        return MappingProxyType({t: MappingProxyType(m) for t, m in self._tape.options.items()
                                 if self._tape.registration[t] <= self.clock})

    def bars(self, token, width=None):
        return self._tape.observed(token, self.clock, self.width if width is None else width, full=self.full)

    def recent(self, token, lookback, width=None):
        """Available bars ending within the requested span, including its lower endpoint."""
        if not isfinite(lookback) or lookback <= 0:
            raise ValueError("Bar lookback must be positive and finite")
        ends, bars = self._tape.aggregate(token, self.width if width is None else width, self.full)
        available = self.clock - self._tape.spec.availability_lag
        return bars[bisect_left(ends, available - lookback):bisect_right(ends, available)]

    def latest(self, token, width=None):
        width = self.width if width is None else width
        ends, bars = self._tape.aggregate(token, width, self.full)
        at = bisect_right(ends, self.clock - self._tape.spec.availability_lag)
        return bars[at - 1] if at else None
