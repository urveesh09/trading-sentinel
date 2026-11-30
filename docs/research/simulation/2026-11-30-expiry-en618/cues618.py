"""Cue lists for EN618 (CROSS13) and EN619 (the rolling two-way lattice).

CROSS13 is `cross608.events` unchanged with no price limit. The lattice applies
the same bar tests to any listed strike in either direction through the same
13:00-15:00 window, each (strike, side) once a day. A decision at a bar's end
reads that bar and earlier bars only.
"""
import math

import numpy as np

import cross608
import study604 as S

L4 = S.M.data8.L7.L4
FIRST_MINUTE, END_MINUTE = 780, 900      # bar-end minutes 13:01 .. 14:59 decide
CASCADE_MINUTES = 30


def cross13(tape, settings):
    return cross608.events(tape, settings, L4.spec_of(tape), None)


def cross13_contracts(tape, step):
    """The six (strike, right as +1/-1) pairs CROSS13 watches, from the 13:00 anchor."""
    at = int(np.searchsorted(tape.minute, FIRST_MINUTE))
    if at >= tape.n or not np.isfinite(tape.close[at]):
        return set()
    anchor = round(tape.close[at] / step) * step
    return {(float(anchor + d * z * step), d) for d in (1, -1) for z in range(3)}


def lattice(tape, settings, *, only=None, available=L4._avail):
    """`only` limits the watched contracts (parity use). `available=None` drops that test (parity use)."""
    step = L4.spec_of(tape).step
    confirm = settings["premium_confirmation"]
    lookup = {(float(k), int(d)): j for j, (k, d) in enumerate(zip(tape.strikes, tape.kinds))}
    seen, out = set(), []
    for i in range(31, tape.n):
        minute = tape.minute[i]
        if minute <= FIRST_MINUTE or minute >= END_MINUTE:
            continue
        noise, before, close = tape.noise13[i], tape.close[i - 1], tape.close[i]
        basis = tape.f[i - 10:i, 3] - tape.close[i - 10:i]
        if not np.isfinite([noise, before, close, tape.f[i, 3], tape.f[i - 1, 3], *basis]).all() or noise <= 0:
            continue
        if close == before:
            continue
        side = 1 if close > before else -1
        band = settings["approach_noise"] * noise
        implied = tape.f[i, 3] - float(np.median(basis))
        choices = []
        for k in range(math.floor(min(before, close) / step) - 1, math.ceil(max(before, close) / step) + 2):
            level = float(k * step)
            if (level, side) in seen or only is not None and (level, side) not in only:
                continue
            if not (side * (level - before) > band and side * (level - close) <= band
                    and side * (level - implied) <= band):
                continue
            j = lookup.get((level, side))
            if j is None:
                continue
            bids = [L4.bid_of(float(v)) if np.isfinite(v) and v > 0 else math.nan
                    for v in tape.q[i - confirm:i + 1, j, 3]]
            if not np.isfinite(bids).all() or not all(b > a for a, b in zip(bids, bids[1:])):
                continue
            if available is not None and not available(tape, i, side):
                continue
            choices.append((abs(close - level), level, j))
        if choices:
            _, level, j = min(choices)
            seen.add((level, side))
            out.append(dict(clock=int(minute) * 60, side=side, spot=float(close), strike=level,
                            right="CE" if side == 1 else "PE", symbol=tape.symbols[j],
                            mark=float(tape.q[i, j, 3]), source_index=int(i)))
    return out


def key(event):
    return event["clock"], float(event["strike"]), event["right"]


def incremental(found, base):
    """Lattice cues of one date whose (clock, strike, right) is not a CROSS13 cue (C6)."""
    taken = {key(e) for e in base}
    return [e for e in found if key(e) not in taken]


# ---------------------------------------------------------------- report-only classes
def crossings(tape, step):
    """[(bar index, direction, strikes)] for every minute close that passed a strike, from 09:15."""
    out = []
    for i in range(1, tape.n):
        before, close = tape.close[i - 1], tape.close[i]
        if not (np.isfinite(before) and np.isfinite(close)) or close == before:
            continue
        side = 1 if close > before else -1
        levels = {float(k * step)
                  for k in range(math.floor(min(before, close) / step) - 1,
                                 math.ceil(max(before, close) / step) + 2)
                  if side * (k * step - before) > 0 and side * (k * step - close) <= 0}
        if levels:
            out.append((i, side, levels))
    return out


def classify(tape, history, event):
    """RECROSS, else CASCADE, else FIRST, from crossings in earlier minutes only (C6).

    RECROSS: this strike was crossed the other way earlier today. CASCADE: the
    latest earlier minute that crossed any strike went the same way, at most 30
    minutes ago.
    """
    at, side, strike = event["source_index"], event["side"], float(event["strike"])
    earlier = [row for row in history if row[0] < at]
    if any(direction == -side and strike in levels for _, direction, levels in earlier):
        return "RECROSS"
    if earlier and earlier[-1][1] == side and tape.minute[at] - tape.minute[earlier[-1][0]] <= CASCADE_MINUTES:
        return "CASCADE"
    return "FIRST"


def panels(index):
    """[(day, panel tape)] for the exposed roster, in date order."""
    return [(tape.day, tape) for tape, _, _ in S.M.panels(index)]
