"""Separate three-valued evaluation of every E03.2 predicate, with no short circuit.

Written from the rule's definition, not by calling it. PASS=1, FAIL=0,
NOT_EVALUABLE=-1. Parity with the isolated Production function is a test.
"""
import math

PASS, FAIL, NA = 1, 0, -1
MARKET = ("move", "efficiency", "extension", "pullback", "resume", "futures")
# Order of the Production refusals, used only to compare first refusals.
REFUSAL = {"move": "no_move", "efficiency": "low_efficiency", "extension": "stretched",
           "pullback": "no_pullback", "resume": "no_resume", "futures": "future_disagrees"}


def _good(row):
    if len(row) != 4 or not all(math.isfinite(v) and v > 0 for v in row):
        return False
    opened, high, low, close = row
    return low <= opened and low <= close and opened <= high and close <= high


def validity(minute, spot, future, i):
    """None when the twelve-bar history is usable, else the first validity refusal."""
    if i < 11:
        return "warmup"
    clocks = minute[i - 11:i + 1]
    if any(b - a != 1 for a, b in zip(clocks, clocks[1:])):                  # exact: no truncation
        return "bar_gap"
    for k in range(i - 11, i + 1):
        if not _good(spot[k]) or not _good(future[k]):
            return "invalid_bar"
    return None


def evaluate(minute, spot, future, i):
    """All market predicates at bar i. `spot`/`future` are rows of [open, high, low, close] floats."""
    broken = validity(minute, spot, future, i)
    states = dict.fromkeys(MARKET, NA)
    out = dict(valid=broken is None, invalid=broken, direction=0, er=None, atr=None, stretch=None, states=states)
    if broken is not None:
        return out
    close = [spot[k][3] for k in range(i - 11, i + 1)]          # c[0] .. c[11], c[11] is the cue bar
    travel = 0.0
    for k in range(2, 12):
        travel += abs(close[k] - close[k - 1])
    ranges = 0.0
    for k in range(1, 11):                                       # ten bars before the cue bar
        _, high, low, _ = spot[i - 11 + k]
        before = close[k - 1]
        ranges += max(high - low, abs(high - before), abs(low - before))
    atr = ranges / 10.0
    total = 0.0
    for k in range(1, 11):
        total += close[k]
    out["atr"] = atr
    gap = abs(close[11] - total / 10.0)
    out["stretch"] = gap / atr if atr > 0 else None
    # Extension needs no direction.
    states["extension"] = FAIL if atr <= 0 or gap > 4 * atr else PASS
    if travel <= 0:
        states["move"] = FAIL
        return out
    states["move"] = PASS
    er = (close[11] - close[1]) / travel
    out["er"] = er
    if er == 0:
        states["efficiency"] = FAIL                              # direction undefined
        return out
    side = 1 if er > 0 else -1
    out["direction"] = side
    states["efficiency"] = FAIL if side * er < .7 else PASS
    states["pullback"] = FAIL if side * (close[10] - close[8]) >= 0 else PASS
    states["resume"] = FAIL if side * (close[11] - close[10]) <= 0 else PASS
    states["futures"] = FAIL if side * (future[i][3] - future[i - 1][3]) <= 0 else PASS
    return out


def failed(result, order=MARKET):
    """The set of market predicates that did not PASS, reported in any order."""
    return frozenset(name for name in order if result["states"][name] != PASS)


def passes_without(result, removed=()):
    """True when the clock passes after the named SOFT predicates are removed. Validity is never removed."""
    if not result["valid"] or not result["direction"]:
        return False
    return failed(result) <= frozenset(removed)


def first_refusal(result):
    """What the written rule would report first, ignoring its window."""
    if not result["valid"]:
        return result["invalid"]
    for name in MARKET:
        if result["states"][name] != PASS:
            return REFUSAL[name]
    return "passed"
