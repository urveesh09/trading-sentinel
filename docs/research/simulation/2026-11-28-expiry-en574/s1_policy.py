"""EN574-583 S1 source as a shared-engine trade-bar policy (PROPOSAL-R2 sections 4.3, 4.4).

S1: at a counter-day first return, buy the day-direction strike-K leg if its
latest available bar ends at clock-1 with positive volume. Ceiling is that close
times 1.01 rounded down to the tick; the intent anchor is the break clock and
the buy deadline is min(break+120, 15:00). Only S1 is implemented in Batch I.

The "arithmetic" parameter chooses how U ties are read (see cpf.py). The default
IEEE form is the one that reproduces the frozen Day-0 witness.
"""
from collections import Counter
from pathlib import Path
import sys

HERE = str(Path(__file__).resolve().parent)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from cpf import EXACT, FIRST_CLOCK, IEEE, LAST_CLOCK, LOOKBACK, ProbeSource  # noqa: E402
from docs.research.simulation.expiry_replay.engine import Intent  # noqa: E402

ENTRY_END = 15 * 3600


def price(close, arithmetic):
    return round(close * 100) if arithmetic == EXACT else close


def observation(view, arithmetic=IEEE):
    """U(clock-1), only when that exact second exists."""
    bar = view.latest(view.spot)
    return price(bar.close, arithmetic) if bar is not None and bar.end == view.clock - 1 else None


def history(view, arithmetic=IEEE):
    return ((bar.end, price(bar.close, arithmetic)) for bar in view.recent(view.spot, LOOKBACK))


def fresh_leg(view, token):
    """The leg's latest available bar, if it ends at clock-1 and traded. Else None."""
    bar = view.latest(token)
    fresh = bar is not None and bar.end == view.clock - 1 and bar.volume is not None and bar.volume > 0
    return bar if fresh else None


def day_leg(view, probe):
    return view.parity["ce"] if probe["day_direction"] == 1 else view.parity["pe"]


def ceiling(close_rupees, tick_paise):
    return round(close_rupees * 100) * 101 // 100 // tick_paise * tick_paise


def s1_intent(view, probe):
    token = day_leg(view, probe)
    bar = fresh_leg(view, token)
    if bar is None:
        return None
    return Intent(token, ceiling(bar.close, view.tick), "S1", anchor=probe["break"],
                  entry_deadline=min(probe["break"] + 120, ENTRY_END), direction=probe["day_direction"])


class Policy:
    """Stateful per session and arm. It must be called at every one-second clock."""

    def __init__(self, arithmetic=IEEE):
        self.arithmetic = arithmetic
        self.source = None
        self.counts = Counter()
        self.last_clock = None

    def __call__(self, view):
        clock = view.clock
        if not FIRST_CLOCK <= clock <= LAST_CLOCK:
            return None
        if clock != (FIRST_CLOCK if self.last_clock is None else self.last_clock + 1):
            raise ValueError("The CPF source needs every second from 13:00:01 in order")
        self.last_clock = clock
        if self.source is None:
            opening = view.parity["open_paise" if self.arithmetic == EXACT else "open"]
            self.source = ProbeSource(opening, self.arithmetic)
        probe = self.source.step(clock, observation(view, self.arithmetic),
                                 lambda _: history(view, self.arithmetic))
        if probe is None or not probe["counter_day"]:
            return None
        intent = s1_intent(view, probe)
        self.counts["EMITTED" if intent is not None else "NO_FRESH_LEG"] += 1
        return intent


def make_bar_entry(parameters):
    if parameters.get("rule", "S1") != "S1" or set(parameters) - {"rule", "arithmetic"}:
        raise ValueError("Batch I implements S1 only")
    return Policy(parameters.get("arithmetic", IEEE))
