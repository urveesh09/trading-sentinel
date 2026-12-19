"""Teacher Execution: open interest around a called option (gsafe_smarter, 20 Dec 2026).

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
from typing import Dict, Optional

from teacher_trade import IST

INDEX_TOKEN = {"NIFTY": 256265, "SENSEX": 265}       # Kite's NIFTY 50 and SENSEX index tokens
STRIKE_STEP = {"NIFTY": 50, "SENSEX": 100}
WATCH_STRIKES = 12            # strikes each side of the money watched from the open, per index
GRID_SEC, LOOKBACK_SEC, FRESH_SEC, KEEP_SEC = 5, 180, 30, 900


def _sec(at: datetime) -> float:
    t = at.astimezone(IST)
    return t.hour * 3600 + t.minute * 60 + t.second + t.microsecond / 1e6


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

    def direction(self, legs: Optional[dict], side: str, at: datetime) -> int:
        """legs: {"CE": [5 tokens], "PE": [5 tokens]} around the called strike; side: CE or PE."""
        if not legs or len(legs.get("CE", ())) != 5 or len(legs.get("PE", ())) != 5:
            return 0
        if self.day != at.astimezone(IST).date():
            return 0
        g = int(_sec(at) // GRID_SEC) * GRID_SEC
        cur, old = self._sums(legs, g), self._sums(legs, g - LOOKBACK_SEC)
        if cur is None or old is None:
            return 0
        diff = cur[1] * old[0] - old[1] * cur[0]
        sign = (diff > 0) - (diff < 0)
        return sign if side == "CE" else -sign
