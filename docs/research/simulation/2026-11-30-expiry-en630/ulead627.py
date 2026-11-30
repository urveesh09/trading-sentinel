"""EN627: the option-implied SENSEX price U crosses a strike before the index.

U = K0 + CE close - PE close at the listed strike nearest the index close. A
decision at a bar's end reads that bar and earlier bars only. METHOD627.md.
"""
import math

import numpy as np

FIRST_DECISION, END_MINUTE = 781, 900      # bar-end minutes 13:01 .. 14:59
OFFSET_BARS = 10


def chain(tape):
    """{strike: (CE column, PE column)} for strikes with both legs listed."""
    columns = {}
    for j, (strike, kind) in enumerate(zip(tape.strikes, tape.kinds)):
        columns.setdefault(float(strike), {})[int(kind)] = j
    return {k: (v[1], v[-1]) for k, v in sorted(columns.items()) if 1 in v and -1 in v}


def nearest(strikes, price):
    """Nearest listed strike; a tie takes the lower one."""
    return min(strikes, key=lambda k: (abs(k - price), k))


def u_bar(tape, listed, i):
    """(K0, U) from bar i alone; U is nan unless both legs traded in that bar."""
    close = tape.close[i]
    if not np.isfinite(close):
        return None, math.nan
    strike = nearest(listed, close)
    legs = [tape.q[i, j] for j in listed[strike]]
    if not all(np.isfinite(leg[3]) and np.isfinite(leg[4]) and leg[4] > 0 for leg in legs):
        return strike, math.nan
    return strike, float(strike + legs[0][3] - legs[1][3])


def u_series(tape):
    listed = chain(tape)
    values = [u_bar(tape, listed, i) for i in range(tape.n)]
    return listed, [k for k, _ in values], np.array([u for _, u in values])


def offsets(tape, u):
    """Trailing median of U - index over the previous ten bars, all present."""
    out = np.full(tape.n, math.nan)
    for i in range(OFFSET_BARS, tape.n):
        window = u[i - OFFSET_BARS:i] - tape.close[i - OFFSET_BARS:i]
        if np.isfinite(window).all():
            out[i] = float(np.median(window))
    return out


def leads(tape, listed, k0, u, *, series=None, peek=0):
    """Cues in time order. `series` replaces U (offset-removed count only).

    `peek` is only for the planted look-ahead control: 1 reads U one bar late.
    """
    seen, out = set(), []
    for i in range(1, tape.n):
        minute = tape.minute[i]
        if not FIRST_DECISION <= minute < END_MINUTE or tape.minute[i] - tape.minute[i - 1] != 1:
            continue
        if series is None:
            now = u[min(i + peek, tape.n - 1)]
            before = u[min(i + peek, tape.n - 1) - 1]
        else:
            now, before = series[i], series[i - 1]
        close, previous = tape.close[i], tape.close[i - 1]
        if not np.isfinite([now, before, close, previous]).all():
            continue
        choices = []
        for side in (1, -1):
            for strike in listed:
                if ((strike, side) not in seen and side * (strike - before) > 0 and side * (strike - now) <= 0
                        and side * (strike - close) > 0 and side * (strike - previous) > 0):
                    choices.append((abs(strike - close), strike, side))
        if not choices:
            continue
        _, strike, side = min(choices)
        seen.add((strike, side))
        column = listed[strike][0 if side == 1 else 1]
        out.append(dict(clock=int(minute) * 60, side=side, spot=float(close), strike=strike,
                        right="CE" if side == 1 else "PE", symbol=tape.symbols[column],
                        source_index=int(i), u=float(now), u_before=float(before),
                        k0=k0[i], k0_before=k0[i - 1], k0_changed=bool(k0[i] != k0[i - 1])))
    return out


def cues(tape, peek=0):
    listed, k0, u = u_series(tape)
    return leads(tape, listed, k0, u, peek=peek)


def offset_removed_count(tape):
    """How many cues the rule would give on U minus its trailing offset (reported only)."""
    listed, k0, u = u_series(tape)
    adjusted = u - offsets(tape, u)
    return len(leads(tape, listed, k0, u, series=adjusted))


def freshness(tape):
    """(decision minutes, those where U exists at both bars)."""
    _, _, u = u_series(tape)
    minutes = [i for i in range(1, tape.n) if FIRST_DECISION <= tape.minute[i] < END_MINUTE]
    return len(minutes), int(sum(np.isfinite(u[i]) and np.isfinite(u[i - 1]) for i in minutes))


def added_only(found, base):
    """Cues with no CROSS13 cue of the same strike and side on that date (C10)."""
    taken = {(float(e["strike"]), e["side"]) for e in base}
    return [e for e in found if (float(e["strike"]), e["side"]) not in taken]
