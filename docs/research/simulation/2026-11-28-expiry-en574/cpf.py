"""Close-only probe and first return (CPF), written from PROPOSAL-R2 section 4.3.

Written before the planner's derivation script was opened, so the Day-0 witness
is a second implementation and not a copy. Call ProbeSource.step once per
whole-second clock, in ascending order.

Two arithmetics give different answers only on exact price ties:

* IEEE: rupees as doubles, U = K + C - P. The frozen Day-0 witness was made
  this way, so this form passes the witness gate. At an exact tie, binary
  rounding of about 1e-11 rupee decides which side of the edge U falls.
* EXACT: integer paise. It applies "<= 0 returns" to every exact tie.
"""
from dataclasses import dataclass

FIRST_CLOCK = 13 * 3600 + 1       # 13:00:01
LAST_CLOCK = 15 * 3600 - 1        # 14:59:59
SEGMENTS, SEGMENT_SECONDS, SEGMENT_MIN = 11, 60, 48
LOOKBACK = SEGMENTS * SEGMENT_SECONDS + 1    # setups use U(e), e in (t-661, t-1]
LOCK_SECONDS = LIFE_SECONDS = 120
MAX_GAP = 5


IEEE, EXACT = "ieee_double", "exact_paise"


def day_direction(value, opening):
    return 1 if value > opening else -1


@dataclass(frozen=True)
class Setup:
    clock: int
    high: int
    low: int
    sum_tr: int          # sum of the ten true ranges; ATR is a tenth of it


def setup_at(clock, history):
    """history yields (bar-end second, U) in ascending order; later ends are ignored."""
    segments = [[] for _ in range(SEGMENTS)]
    floor_end = clock - LOOKBACK
    for end, value in history:
        if floor_end < end <= clock - 1:
            segments[(end - floor_end - 1) // SEGMENT_SECONDS].append(value)
    if any(len(segment) < SEGMENT_MIN for segment in segments):
        return None
    sum_tr = 0
    for previous, segment in zip(segments, segments[1:]):
        high, low, close = max(segment), min(segment), previous[-1]
        sum_tr += max(high - low, abs(high - close), abs(low - close))
    recent = [value for segment in segments[-5:] for value in segment]
    high, low = max(recent), min(recent)
    return Setup(clock, high, low, sum_tr) if high > low else None


def crosses(side, edge, previous, value, sum_tr, arithmetic):
    """s*(Uprev-edge) <= Kbuf < s*(U-edge), Kbuf = max(0.05 rupee, 0.25*ATR).

    In paise 0.25*ATR is sum_tr/40, so the exact form compares both sides times forty.
    """
    if arithmetic == EXACT:
        buffer40 = max(200, sum_tr)
        return 40 * side * (previous - edge) <= buffer40 < 40 * side * (value - edge)
    buffer = max(0.05, 0.25 * (sum_tr / (SEGMENTS - 1)))
    return side * (previous - edge) <= buffer < side * (value - edge)


class ProbeSource:
    """One date's state. It sees only the observations passed in so far."""

    def __init__(self, opening, arithmetic=IEEE):
        """opening and every observation are rupee doubles (IEEE) or integer paise (EXACT)."""
        if arithmetic not in (IEEE, EXACT):
            raise ValueError("Unknown price arithmetic")
        self.open, self.arithmetic = opening, arithmetic
        self.previous = None          # (clock processed, U)
        self.setup = None
        self.active = None
        self.lock = 0
        self.probes = []

    def step(self, clock, value, history):
        """value is U(clock-1) or None. history(clock) supplies setup observations.

        Returns the probe that makes its first return at this clock, else None.
        """
        if self.active is not None and clock > self.active["break"] + LIFE_SECONDS:
            self._drop("expired")
        if (clock - FIRST_CLOCK) % SEGMENT_SECONDS == 0 and self.active is None and clock >= self.lock:
            self.setup = setup_at(clock, history(clock))
        if value is None:
            return None
        previous, self.previous = self.previous, (clock, value)
        if self.active is not None:
            probe = self.active
            if clock - previous[0] > MAX_GAP:
                self._drop("gap")
            elif probe["side"] * (value - probe["edge"]) <= 0 and value != previous[1]:
                direction = day_direction(value, self.open)
                probe.update(returned=clock, day_direction=direction,
                             counter_day=probe["side"] != direction, end="return")
                self.active = None
                return probe
            return None
        setup = self.setup
        if (setup is None or previous is None or clock < self.lock or previous[0] < setup.clock
                or clock - previous[0] > MAX_GAP):
            return None
        for side, edge in ((1, setup.high), (-1, setup.low)):
            if crosses(side, edge, previous[1], value, setup.sum_tr, self.arithmetic):
                scale = 100 if self.arithmetic == EXACT else 1
                probe = {"break": clock, "side": side, "edge": edge, "setup": setup.clock,
                         "atr": setup.sum_tr / (SEGMENTS - 1) / scale, "returned": None,
                         "day_direction": None, "counter_day": None, "end": None}
                self.probes.append(probe)
                self.active, self.setup, self.lock = probe, None, clock + LOCK_SECONDS
                break
        return None

    def _drop(self, why):
        self.active["end"] = why
        self.active = None


def run_series(series, opening, arithmetic=IEEE):
    """Drive the source from a {bar-end second: U} map exactly as a 1 s poller would."""
    ends = sorted(series)
    source = ProbeSource(opening, arithmetic)

    def history(clock):
        from bisect import bisect_right
        low = bisect_right(ends, clock - LOOKBACK)
        high = bisect_right(ends, clock - 1)
        return ((end, series[end]) for end in ends[low:high])

    for clock in range(FIRST_CLOCK, LAST_CLOCK + 1):
        source.step(clock, series.get(clock - 1), history)
    return source.probes
