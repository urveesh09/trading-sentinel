"""Teacher Execution: open interest around a called option (gsafe_smarter, 19 Dec 2026).

The research signal (docs/teacher-execution/RESEARCH.md, Rounds 5-6), unchanged:
  * every 5 s (IST clock grid) the open interest of each watched option is sampled from its latest
    tick, if that tick is at most 30 s old;
  * for a call on strike K, CE = the sum over K-2..K+2 strikes of the CE open interest, PE the same
    for puts (all ten must be sampled, both sums non-zero);
  * the put/call ratio PE/CE now against 180 s before: rising favours a CE (+1), falling favours a
    PE (+1); the opposite is -1; anything missing is 0 (unknown).

Pure: ticks and clock times in, a direction out. The trader feeds it from the Kite full-mode feed
(it watches the near-the-money chain of both indices from the open, so the 3-minute history exists
before a call arrives). A restart starts the history again: 0 for the first 3 minutes.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Dict, NamedTuple, Optional

from teacher_trade import IST

INDEX_TOKEN = {"NIFTY": 256265, "SENSEX": 265}       # Kite's NIFTY 50 and SENSEX index tokens
STRIKE_STEP = {"NIFTY": 50, "SENSEX": 100}
WATCH_STRIKES = 12            # strikes each side of the money watched from the open, per index
GRID_SEC, LOOKBACK_SEC, FRESH_SEC, KEEP_SEC = 5, 180, 30, 900


def _sec(at: datetime) -> float:
    t = at.astimezone(IST)
    return t.hour * 3600 + t.minute * 60 + t.second + t.microsecond / 1e6


class EntryDecision(NamedTuple):
    skip: bool
    single: bool
    reason: str


class IndexHistory:
    """Latest received index price per IST second. Never read the current second."""

    def __init__(self) -> None:
        self.day = None
        self.prices = {}
        self.pruned = -1

    def note(self, token: int, at: datetime, price: Optional[Decimal]) -> None:
        if price is None or price <= 0:
            return
        day = at.astimezone(IST).date()
        if self.day != day:
            self.day, self.prices, self.pruned = day, {}, -1
        sec = int(_sec(at))
        if sec >= self.pruned + 60:
            for series in self.prices.values():
                for old in [k for k in series if k < sec - 240]:
                    del series[old]
            self.pruned = sec
        self.prices.setdefault(token, {})[sec] = price

    def with_us(self, underlying: str, side: str, at: datetime) -> bool:
        """Did the index move the option's way over the last minute and over the last three? Exact
        seconds, as tested (24 Dec 2026): a missing one, or no move at all, is no."""
        if at.astimezone(IST).date() != self.day:
            return False
        series = self.prices.get(INDEX_TOKEN.get(underlying), {})
        end = int(_sec(at)) - 1
        sign = 1 if side == "CE" else -1
        return all(s in series for s in (end, end - 60, end - 180)) and all(
            sign * (series[end] - series[end - back]) > 0 for back in (60, 180))

    def entry(self, underlying: str, side: str, at: datetime, oi: int, warming: bool) -> EntryDecision:
        """Pinnacle-G. Price comparisons are signed in the option's direction."""
        series = self.prices.get(INDEX_TOKEN.get(underlying), {}) if at.astimezone(IST).date() == self.day else {}
        end = int(_sec(at)) - 1
        sign = 1 if side == "CE" else -1
        if oi <= 0:
            # Exact seconds for the initial filter, including on a cold start.
            if end not in series or end - 60 not in series:
                return EntryDecision(False, True, "missing index minute")
            if sign * (series[end] - series[end - 60]) <= 0:
                return EntryDecision(False, True, "no favorable index move")
            if warming:
                return EntryDecision(False, True, "early one-minute OI")

        def point(s):
            # Only the three-minute tests may use up to three seconds of older data.
            return next((series[k] for k in range(s, s - 4, -1) if k in series), None)

        first, last = point(end - 180), point(end)
        move = sign * (last - first) if first is not None and last is not None else None
        if oi <= 0:
            if move is not None and move < 0:
                return EntryDecision(False, True, "index reversal")
            return EntryDecision(True, True, "index ran without OI")
        if move is None or move < 0:
            return EntryDecision(False, False, "no directional cap")
        path = [point(s) for s in range(end - 180, end + 1, 15)]
        if None in path:
            return EntryDecision(False, False, "incomplete index path")
        distance = sum(abs(a - b) for a, b in zip(path, path[1:]))
        if 4 * move < distance:
            return EntryDecision(False, True, "weak index move")
        return EntryDecision(False, False, "no directional cap")


class OiBoard:
    def __init__(self) -> None:
        self.day: Optional[date] = None
        self.latest: Dict[int, tuple] = {}            # token -> (open interest, IST seconds of its tick)
        self.grid: Dict[int, Dict[int, int]] = {}     # token -> {grid second: open interest}
        self.next_g: Optional[int] = None

    def _day(self, at: datetime) -> None:
        d = at.astimezone(IST).date()
        if d != self.day:
            self.day, self.latest, self.grid, self.next_g = d, {}, {}, None

    def sample(self, at: datetime) -> None:
        """Record every grid point up to `at` from the ticks seen so far. Call it before noting a
        tick of time `at`, so a grid point never sees a tick from after it."""
        self._day(at)
        now = _sec(at)
        if self.next_g is None:
            self.next_g = int(now // GRID_SEC) * GRID_SEC
        while self.next_g <= now:
            g = self.next_g
            for token, (oi, ts) in self.latest.items():
                if 0 <= g - ts <= FRESH_SEC:
                    self.grid.setdefault(token, {})[g] = oi
            self.next_g += GRID_SEC
            if g % 60 == 0:
                for series in self.grid.values():
                    for old in [k for k in series if k < g - KEEP_SEC]:
                        del series[old]

    def note(self, token: int, oi: Optional[int], at: datetime) -> None:
        if oi is None:
            return
        self._day(at)
        self.latest[token] = (int(oi), _sec(at))

    def _sums(self, legs: dict, g: int) -> Optional[tuple]:
        ce = pe = 0
        for kind in ("CE", "PE"):
            for token in legs[kind]:
                v = self.grid.get(token, {}).get(g)
                if v is None:
                    return None
                if kind == "CE":
                    ce += v
                else:
                    pe += v
        return (ce, pe) if ce and pe else None

    def early_support(self, legs: Optional[dict], side: str, at: datetime) -> bool:
        """Only missing three-minute history permits this exception. Flat OI is known."""
        if not legs or self.day != at.astimezone(IST).date() or any(len(legs.get(k, ())) != 5 for k in ("CE", "PE")):
            return False
        g = int(_sec(at) // GRID_SEC) * GRID_SEC
        return self._sums(legs, g - LOOKBACK_SEC) is None and self.direction(legs, side, at, 60) > 0

    def direction(self, legs: Optional[dict], side: str, at: datetime, lookback: int = LOOKBACK_SEC) -> int:
        """legs: {"CE": [5 tokens], "PE": [5 tokens]} around the called strike; side: CE or PE."""
        if not legs or len(legs.get("CE", ())) != 5 or len(legs.get("PE", ())) != 5:
            return 0
        if self.day != at.astimezone(IST).date():
            return 0
        g = int(_sec(at) // GRID_SEC) * GRID_SEC
        cur, old = self._sums(legs, g), self._sums(legs, g - lookback)
        if cur is None or old is None:
            return 0
        diff = cur[1] * old[0] - old[1] * cur[0]
        sign = (diff > 0) - (diff < 0)
        return sign if side == "CE" else -sign
