"""The EN625-only loader for the 42 older SENSEX expiries (EN625-plan C1, EN630-plan C14).

Two doors, checked before any query:

* REHEARSAL: exposed SENSEX roster dates only (`study604.admitted`).
* OPENING: exactly the 42 dates of exposure625.json (SHA256 checked), and only
  while the create-only opening marker naming this freeze exists.

For each date it reads SENSEX one-minute rows from 12:00:00 to 15:29:59 only:
the index, the front future (nearest expiry on or after the date) and that day's
expiring options. No NIFTY row, no one-second row, no other date. It builds the
panel tape that finds signals (the panel's own `D4.build`) and a sealed
pricing snapshot that `BarTape` reads. The shared engine's `allow_session` is
not changed, and no exposure label or coverage file is edited.
"""
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
import sqlite3

import numpy as np

import cross608
import study604 as S          # puts the panel modules on the path
import data13
from common630 import HERE, HISTORY, PLAN625
from docs.research.simulation.expiry_replay.bars import BarTape
from docs.research.simulation.expiry_replay.evidence import Calendar, File, Tariff
from docs.research.simulation.expiry_replay.workflow import digest, read

EXPOSURE = PLAN625 / "evidence" / "exposure625.json"
EXPOSURE_SHA256 = "6730c66d04a3f528213717c5e7bd25fb9571dc8bef02c6efd8aa885939561b5b"
MARKER = HERE / "opening625.json"
SNAPSHOTS = HERE / "_local" / "snapshots625"
WINDOW = ("12:00:00", "15:29:59")
LOT, TICK = 20, 5
# EN615's SENSEX fee function: Rs 23.60 an order plus the dated-proxy rates. The sale
# rate rose on 2026-04-01 (higher securities transaction tax). All 42 older dates are
# in the earlier regime; only the rehearsal's later exposed dates use the new rate.
BUY_RATE, SELL_RATE = 0.0004146799999999739, 0.0013846800000000296
SELL_RATE_FROM_APRIL_2026, STT_CHANGE = 0.0018846800000000296, "2026-04-01"


def sell_rate(day):
    return SELL_RATE if day < STT_CHANGE else SELL_RATE_FROM_APRIL_2026
CALENDAR = Calendar(556, 914, 780 * 60, 900 * 60, 912 * 60, 914 * 60)
SETTINGS = dict(approach_noise=0, premium_confirmation=2)
FIELDS = ("kind", "underlying", "expiry", "strike", "opt", "interval", "datetime",
          "open", "high", "low", "close", "volume")


def older_dates():
    if digest(EXPOSURE) != EXPOSURE_SHA256:
        raise ValueError("exposure625.json differs from the authorised list")
    dates = tuple(read(EXPOSURE)["panel_dates"])
    if len(dates) != 42 or len(set(dates)) != 42:
        raise ValueError("Expected 42 distinct dates")
    return dates


@dataclass(frozen=True)
class LoaderSession:
    """What BarTape needs from a session, with this loader's own door check."""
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
    exposure: str
    permitted: frozenset

    def verify_files(self, *, allow_prospective=False):
        if self.underlying != "SENSEX" or self.date not in self.permitted:
            raise PermissionError(f"Not a permitted loader date: {self.underlying} {self.date}")
        for suffix in ("-wal", "-journal"):
            if Path(str(self.database.path) + suffix).exists():
                raise ValueError("Use a sealed SQLite snapshot without an active journal")
        self.database.verify()


class Loader:
    def __init__(self, mode, *, freeze_sha256=None, snapshots=SNAPSHOTS, source=HISTORY, marker=MARKER):
        if mode not in ("REHEARSAL", "OPENING"):
            raise ValueError(mode)
        self.mode, self.source, self.snapshots = mode, Path(source), Path(snapshots) / mode.lower()
        self.permitted = frozenset()
        if mode == "OPENING":
            if not Path(marker).exists() or read(marker)["freeze_sha256"] != freeze_sha256 or not freeze_sha256:
                raise PermissionError("No opening marker for this freeze")
            self.permitted = frozenset(older_dates())
        self._rows = {}

    def check(self, day):
        """Raise before any query unless this door permits the date."""
        if self.mode == "OPENING":
            if day not in self.permitted:
                raise PermissionError(f"Not one of the 42 authorised dates: {day}")
        else:
            if day in older_dates():
                raise PermissionError(f"An older date is only read by the opening: {day}")
            S.admitted("SENSEX", day)

    def rows(self, day):
        """{index, future, option: rows in FIELDS order} and the front future expiry."""
        self.check(day)
        if day not in self._rows:
            window = (day + " " + WINDOW[0], day + " " + WINDOW[1])
            select = f"SELECT {', '.join(FIELDS)} FROM candles WHERE "
            base = "underlying='SENSEX' AND interval='1minute' AND datetime BETWEEN ? AND ?"
            with closing(sqlite3.connect(self.source.resolve().as_uri() + "?mode=ro", uri=True,
                                         timeout=5)) as conn:
                index = conn.execute(select + "kind='index' AND expiry='' AND strike=0 AND opt='' AND " + base
                                     + " ORDER BY datetime", window).fetchall()
                front = conn.execute("SELECT MIN(expiry) FROM candles WHERE kind='future' AND expiry>=? AND "
                                     + base, (day, *window)).fetchone()[0]
                future = conn.execute(select + "kind='future' AND expiry=? AND " + base + " ORDER BY datetime",
                                      (front, *window)).fetchall() if front else []
                option = conn.execute(select + "kind='option' AND expiry=? AND " + base
                                      + " ORDER BY strike, opt, datetime", (day, *window)).fetchall()
            if not index or not option:
                raise ValueError(f"No index or option rows for {day}")
            self._rows[day] = dict(index=index, future=future, option=option, front=front)
        return self._rows[day]

    def panel(self, day):
        """The signal tape, built by the panel's own builder, with its trailing sigma."""
        rows = self.rows(day)
        with closing(sqlite3.connect(":memory:")) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute(f"CREATE TABLE candles({', '.join(FIELDS)})")
            conn.executemany(f"INSERT INTO candles VALUES ({', '.join('?' * len(FIELDS))})",
                             rows["index"] + rows["future"] + rows["option"])
            tape = S.M.D4.build(conn, "SENSEX", day, S.M.D4._D())
        tape.noise13 = np.full(tape.n, np.nan)
        for i in range(31, tape.n):
            tape.noise13[i] = data13.sigma(tape.f[i - 31:i, 3], 30)
        return tape

    def snapshot(self, day):
        """A sealed index-and-options snapshot, written once; returns (path, sha256)."""
        rows = self.rows(day)
        self.snapshots.mkdir(parents=True, exist_ok=True)
        path = self.snapshots / f"SENSEX-{day}.sqlite"
        if path.exists():
            raise FileExistsError(path)
        with closing(sqlite3.connect(path)) as conn, conn:
            conn.execute("""CREATE TABLE candles (kind TEXT, underlying TEXT, expiry TEXT, strike REAL, opt TEXT,
                interval TEXT, datetime TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL,
                PRIMARY KEY(kind, underlying, expiry, strike, opt, interval, datetime))""")
            conn.executemany(f"INSERT INTO candles VALUES ({', '.join('?' * len(FIELDS))})",
                             rows["index"] + rows["option"])
        return path, digest(path)

    def money(self, day):
        """The pricing tape: BarTape over the sealed snapshot, NORMALIZED_LOT_20."""
        path, sha = self.snapshot(day)
        spec = LoaderSession(
            date=day, underlying="SENSEX", lot_units=LOT, tick_paise=TICK,
            lot_basis="NORMALIZED_LOT_20, the lot and fee function EN615 used", native_seconds=60,
            availability_lag=0, future_expiry=None, calendar=CALENDAR,
            tariff=Tariff(2360, BUY_RATE, sell_rate(day), LOT, "EN476_RATE_PROXY_ROUNDED_SEPARATELY"),
            database=File(path, sha), exposure=self.mode,
            permitted=frozenset(older_dates()) if self.mode == "OPENING" else frozenset([day]))
        return BarTape(spec)


def spec_of(tape):
    return S.M.data8.L7.L4.spec_of(tape)


def cross_events(tape):
    """The unmodified SENSEX CROSS rule with no price limit."""
    return cross608.events(tape, SETTINGS, spec_of(tape), None)


def blocked(tape):
    """Index crossings of a watched strike that a missing bar stopped from being judged.

    Walks `cross608.events` bar by bar. Returns (counts, minutes, events it would take),
    so the caller can check it still takes exactly the rule's cues.
    """
    L4 = S.M.data8.L7.L4
    step = spec_of(tape).step
    counts, taken = {}, []
    note = lambda why: counts.__setitem__(why, counts.get(why, 0) + 1)
    at = int(np.searchsorted(tape.minute, 780))
    if at >= tape.n or not np.isfinite(tape.close[at]):
        note("ANCHOR_INDEX_BAR_MISSING")
        return counts, taken
    anchor = round(tape.close[at] / step) * step
    lookup = {(float(k), int(d)): j for j, (k, d) in enumerate(zip(tape.strikes, tape.kinds))}
    watched = [(float(anchor + d * z * step), d) for d in (1, -1) for z in range(3)]
    seen = set()
    for i in range(max(at + 1, 31), tape.n):
        if tape.minute[i] >= 900:
            break
        if not np.isfinite([tape.close[i], tape.close[i - 1]]).all():
            note("DECISION_MINUTES_WITHOUT_INDEX")
            continue
        choices = []
        for strike, d in watched:
            if (strike, d) in seen:
                continue
            prev, cur = d * (strike - tape.close[i - 1]), d * (strike - tape.close[i])
            if not (prev > 0 and cur <= 0):
                continue
            noise = tape.noise13[i]
            basis = tape.f[i - 10:i, 3] - tape.close[i - 10:i]
            if not np.isfinite([noise, tape.f[i, 3], tape.f[i - 1, 3], *basis]).all():
                note("CROSSING_BLOCKED_MISSING_FUTURES_BAR")
                continue
            if noise <= 0:
                note("CROSSING_BLOCKED_ZERO_FUTURES_SIGMA")
                continue
            j = lookup.get((strike, d))
            if j is None:
                note("CROSSING_BLOCKED_CONTRACT_NOT_LISTED")
                continue
            if d * (strike - (tape.f[i, 3] - float(np.median(basis)))) > 0:
                continue                                   # the futures disagree: the rule says no
            closes = tape.q[i - 2:i + 1, j, 3]
            if not (np.isfinite(closes).all() and (closes > 0).all()):
                note("CROSSING_BLOCKED_MISSING_OPTION_BAR")
                continue
            bids = [L4.bid_of(float(v)) for v in closes]
            if not bids[0] < bids[1] < bids[2]:
                continue                                   # the premium test: the rule says no
            if not L4._avail(tape, i, d):
                note("CROSSING_BLOCKED_MISSING_STRIKE_AVAILABILITY")
                continue
            choices.append((abs(cur), strike, j, d))
        if choices:
            _, strike, _, d = min(choices)
            seen.add((strike, d))
            taken.append((int(tape.minute[i]) * 60, d, strike))
    return counts, taken


def zero_volume_future(tape, day_rows, event):
    """True when the front future's bar ending at the decision had no volume."""
    start = event["clock"] - 60
    stamp = f"{tape.day} {start // 3600:02d}:{start % 3600 // 60:02d}:00"
    found = [r for r in day_rows["future"] if r[6] == stamp]
    if len(found) != 1:
        raise AssertionError("A cue without its futures bar " + stamp)
    volume = found[0][11]
    return volume is None or volume <= 0
