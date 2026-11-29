"""EN617-EN621 direction rules on one date's index and futures minutes. Pure functions.

Slot i is the bar stamped 09:15 + i minutes; `minute[i]` is that bar's end minute
of day, so a decision at `minute[i]` has seen slots 0..i. METHOD617.md governs.
"""
from dataclasses import dataclass
from math import ceil, floor, sqrt

import numpy as np

import minute_inputs  # noqa: F401  (puts data13 on the path)
import data13

SLOTS = 375
FIRST_END = 556        # 09:16, the end of slot 0
ANCHOR_END, LAST_END = 780, 900   # 13:00 anchor; decisions end before 15:00
CLOSE_END = 870        # 14:30
HOLD, CLOSE_HOLD = 8, 42
STEP = 50


@dataclass(frozen=True)
class Day:
    day: str
    step: float
    minute: np.ndarray   # end minute of day per slot
    open: np.ndarray     # index open
    close: np.ndarray    # index close
    fut: np.ndarray      # futures O/H/L/C
    noise: np.ndarray    # trailing futures sigma that excludes the slot itself


def noise_of(fut_close):
    out = np.full(len(fut_close), np.nan)
    for i in range(31, len(fut_close)):
        out[i] = data13.sigma(fut_close[i - 31:i], 30)
    return out


def event(day, i, side, level):
    return dict(i=int(i), clock=int(day.minute[i]) * 60, side=int(side),
                level=None if level is None else float(level), spot=float(day.close[i]),
                noise=float(day.noise[i]))


def _finite(*values):
    return bool(np.isfinite(values).all())


def _basis(day, i):
    return day.fut[i - 10:i, 3] - day.close[i - 10:i]


def grid(day, shift=0.0):
    """L1 (shift 0) and L3a (shift .5): three levels each way from the 13:00 close."""
    minute, close, fut = day.minute, day.close, day.fut[:, 3]
    at = int(np.searchsorted(minute, ANCHOR_END))
    if at >= len(minute) or not np.isfinite(close[at]):
        return []
    anchor = round(close[at] / day.step) * day.step
    levels = [(float(anchor + side * (z + shift) * day.step), side) for side in (1, -1) for z in range(3)]
    seen, out = set(), []
    for i in range(max(at + 1, 31), len(minute)):
        if minute[i] >= LAST_END:
            break
        basis, noise = _basis(day, i), day.noise[i]
        if not (_finite(noise, close[i], close[i - 1], fut[i], fut[i - 1], *basis) and noise > 0):
            continue
        adjusted = fut[i] - float(np.median(basis))
        choices = [(abs(side * (level - close[i])), level, side) for level, side in levels
                   if (level, side) not in seen and side * (level - close[i - 1]) > 0
                   and side * (level - close[i]) <= 0 and side * (level - adjusted) <= 0]
        if choices:
            _, level, side = min(choices)
            seen.add((level, side))
            out.append(event(day, i, side, level))
    return out


def lattice(day, shift=0.0):
    """L2 (shift 0) and L3b (shift .5): any level the close crosses, either way."""
    close, fut, step = day.close, day.fut[:, 3], day.step
    offset = step * shift
    seen, out = set(), []
    for i in range(31, len(day.minute)):
        if not ANCHOR_END < day.minute[i] < LAST_END:
            continue
        before, now = close[i - 1], close[i]
        basis, noise = _basis(day, i), day.noise[i]
        if not (_finite(before, now, fut[i], noise, *basis) and noise > 0):
            continue
        side = 1 if now > before else -1 if now < before else 0
        if not side:
            continue
        adjusted = fut[i] - float(np.median(basis))
        choices = []
        for k in range(floor((min(before, now) - offset) / step), ceil((max(before, now) - offset) / step) + 1):
            level = float(k * step + offset)
            if (side * (level - before) > 0 and side * (level - now) <= 0
                    and side * (level - adjusted) <= 0 and (level, side) not in seen):
                choices.append((abs(level - now), level))
        if choices:
            _, level = min(choices)
            seen.add((level, side))
            out.append(event(day, i, side, level))
    return out


def lead(day):
    """L4: the basis-adjusted future reaches a level the index has not reached."""
    close, fut, step = day.close, day.fut[:, 3], day.step
    seen, out = set(), []
    for i in range(31, len(day.minute)):
        if not ANCHOR_END < day.minute[i] < LAST_END:
            continue
        noise = day.noise[i]
        if not (np.isfinite(close[i - 11:i + 1]).all() and np.isfinite(fut[i - 11:i + 1]).all()
                and np.isfinite(noise) and noise > 0):
            continue
        now = fut[i] - float(np.median(_basis(day, i)))
        before = fut[i - 1] - float(np.median(_basis(day, i - 1)))
        side = 1 if now > before else -1 if now < before else 0
        if not side:
            continue
        choices = []
        for k in range(floor(min(before, now) / step), ceil(max(before, now) / step) + 1):
            level = float(k * step)
            if (side * (level - before) > 0 and side * (level - now) <= 0 and side * (level - close[i]) > 0
                    and side * (level - close[i - 1]) > 0 and (level, side) not in seen):
                choices.append((abs(level - close[i]), level))
        if choices:
            _, level = min(choices)
            seen.add((level, side))
            out.append(event(day, i, side, level))
    return out


def day_direction(day):
    """L5: at 14:30, the sign of the move from the 09:15 open."""
    i = int(np.searchsorted(day.minute, CLOSE_END))
    if i >= len(day.minute) or day.minute[i] != CLOSE_END:
        raise ValueError("No slot ends at 14:30")
    opened, closed = day.open[0], day.close[i]
    if not _finite(opened, closed) or closed == opened:
        return []
    return [event(day, i, 1 if closed > opened else -1, None)]


RULES = {
    "L1": lambda d: grid(d, 0.0), "L2": lambda d: lattice(d, 0.0),
    "L3a": lambda d: grid(d, .5), "L3b": lambda d: lattice(d, .5),
    "L4": lead, "L5": day_direction,
}
HOLDS = {name: CLOSE_HOLD if name == "L5" else HOLD for name in RULES}


def outcome(day, found, hold, skip=0, source="future"):
    """Signed move from the open of the bar stamped at the decision (+skip) over `hold` minutes."""
    series = day.fut[:, 0] if source == "future" else day.open
    i = found["i"]
    start, stop = i + 1 + skip, i + 1 + hold + skip
    noise = day.noise[i]
    if stop >= len(series) or not (np.isfinite(noise) and noise > 0) or not _finite(series[start], series[stop]):
        return None
    points = found["side"] * (series[stop] - series[start])
    return dict(points=float(points), value=float(points / (noise * sqrt(hold))))


def spot_after_lead(day, found, window=5):
    """Hindsight only: when the index close first reaches the lead's level."""
    level, side, i = found["level"], found["side"], found["i"]
    for j in range(i + 1, len(day.close)):
        if np.isfinite(day.close[j]) and side * (level - day.close[j]) <= 0:
            return dict(minutes_to_spot=j - i, through_within_window=j - i <= window)
    return dict(minutes_to_spot=None, through_within_window=False)
