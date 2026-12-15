"""[CQ01 2026-12-15] The short check: target, stop, the 30-minute range, a measured confidence and why.

Owner, Dec 15: "I don't want the check to give me full information ... how much confident the system is, what
should be the target, the stop loss, the range; if it is not confident then why". The full check stays one word
away ("more").

The confidence is a measured frequency, not a forecast of direction. A read-only study of NIFTY's front future,
1-minute candles Mar 2019 - Nov 2026 (Breeze history), with the watch's own definitions (5-minute bars, Wilder ATR
14 over the contract's own bars), decision points at every 5-minute close 09:45-15:00, 120,227 points, calls and
puts mirrored: for a stop ``s`` ATR away and a target ``t`` ATR away, how often the future reached the target
first, the stop first (ties in one minute go to the stop) or neither, within the next 60 minutes or to 15:30.

- At the plan's own levels (stop 1 ATR, target 1.8 x that) the target came first 34 times in 100 of those reached.
- The table fitted on 2019-22 matched held-out 2023-26 to 1.6 in 100 on average (95% of cells within 3.4, max
  4.0); the plan's cell is within 1-3 in 100 in every year 2019-2026.
- Conditions add little: the 5-minute EMA trend with the trade moved it +1.5 in 100 and flipped sign in 2022 and
  2026; time of day and expiry day changed only how often neither level came. So the confidence comes from the
  geometry (how far the stop and target are in normal moves), the time left and the costs, and the check says
  nothing about direction (HL01: 49-52% under every condition).
- SENSEX's future (2024-26 only) gave 3-7 in 100 more and drifted by 4-5 in 100 over three years: not measured,
  as for the range line.

The label compares the measured share with the break-even share for this option at these levels, charges
included: loss / (loss + gain). GOOD 3 in 100 or more above it, LOW 3 or more below, FAIR between (the table's
own error is about 2). Scored forward: each check keeps its numbers (``record``), and the owner's evening scorecard
counts what came first (``partner_market_lines.score_confidence``).

Messages only; nothing here places or changes an order. Never "buy" or "don't buy".
"""
from __future__ import annotations

import math
from datetime import datetime
from typing import Optional

CALIBRATED = ("NIFTY",)
MARGIN = 0.03                       # the label's band around break-even (the table's error ~0.02)
WINDOW_MIN = 60
CLOSE_MIN = 15 * 60 + 30            # the study's windows end at 15:30
NEAR_STOP_ATR = 0.75
COST_SHARE = 0.15
LOW_DELTA = 0.25
CASH_SHARE = 0.10
AFTER_LOSS_MIN = 10
MORE_HINT = "Send more for the full check. A check, not a tip: whether to buy is your call."

# --- frozen table (scratchpad cq_study.py / cq_table.py, docs/research/partner/2026-12-15-check-confidence) -------
STOPS = (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0)
TARGETS = (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0)
WINDOWS = (20, 30, 40, 50)
ODDS = (
    (  # window 20+ min
        ((0.477, 0.523), (0.33, 0.669), (0.24, 0.748), (0.186, 0.779), (0.137, 0.794), (0.101, 0.801), (0.075, 0.803), (0.056, 0.805), (0.026, 0.807), (0.013, 0.807), (0.007, 0.807), (0.003, 0.807), (0.001, 0.807), (0.0, 0.807)),  # stop 0.25
        ((0.661, 0.339), (0.493, 0.493), (0.376, 0.572), (0.282, 0.605), (0.205, 0.619), (0.15, 0.626), (0.111, 0.627), (0.081, 0.629), (0.038, 0.631), (0.021, 0.631), (0.01, 0.631), (0.005, 0.631), (0.001, 0.631), (0.0, 0.631)),  # stop 0.5
        ((0.747, 0.241), (0.572, 0.376), (0.44, 0.44), (0.327, 0.465), (0.234, 0.476), (0.169, 0.481), (0.123, 0.481), (0.09, 0.482), (0.043, 0.483), (0.023, 0.483), (0.013, 0.483), (0.005, 0.483), (0.002, 0.484), (0.001, 0.484)),  # stop 0.75
        ((0.779, 0.187), (0.605, 0.282), (0.465, 0.327), (0.346, 0.346), (0.245, 0.353), (0.176, 0.356), (0.128, 0.356), (0.092, 0.357), (0.044, 0.358), (0.024, 0.358), (0.013, 0.358), (0.005, 0.358), (0.002, 0.358), (0.001, 0.358)),  # stop 1.0
        ((0.794, 0.137), (0.619, 0.205), (0.476, 0.234), (0.353, 0.245), (0.25, 0.25), (0.179, 0.252), (0.13, 0.252), (0.093, 0.253), (0.045, 0.254), (0.024, 0.254), (0.013, 0.254), (0.005, 0.254), (0.002, 0.254), (0.001, 0.254)),  # stop 1.25
        ((0.801, 0.101), (0.626, 0.15), (0.481, 0.169), (0.356, 0.176), (0.252, 0.179), (0.181, 0.181), (0.131, 0.181), (0.094, 0.182), (0.045, 0.182), (0.024, 0.182), (0.013, 0.182), (0.005, 0.182), (0.002, 0.182), (0.001, 0.182)),  # stop 1.5
        ((0.803, 0.075), (0.627, 0.111), (0.481, 0.123), (0.356, 0.128), (0.252, 0.13), (0.181, 0.131), (0.131, 0.131), (0.094, 0.131), (0.045, 0.132), (0.024, 0.132), (0.013, 0.132), (0.005, 0.132), (0.002, 0.132), (0.001, 0.132)),  # stop 1.75
        ((0.805, 0.056), (0.629, 0.081), (0.482, 0.09), (0.357, 0.092), (0.253, 0.093), (0.182, 0.094), (0.131, 0.094), (0.094, 0.094), (0.045, 0.095), (0.024, 0.095), (0.013, 0.095), (0.005, 0.095), (0.002, 0.095), (0.001, 0.095)),  # stop 2.0
        ((0.807, 0.026), (0.63, 0.038), (0.483, 0.043), (0.358, 0.044), (0.254, 0.045), (0.182, 0.045), (0.132, 0.045), (0.095, 0.045), (0.046, 0.046), (0.024, 0.046), (0.013, 0.046), (0.005, 0.046), (0.002, 0.046), (0.001, 0.046)),  # stop 2.5
        ((0.807, 0.013), (0.631, 0.021), (0.483, 0.023), (0.358, 0.024), (0.254, 0.024), (0.182, 0.024), (0.132, 0.024), (0.095, 0.024), (0.046, 0.024), (0.024, 0.024), (0.013, 0.024), (0.005, 0.024), (0.002, 0.024), (0.001, 0.024)),  # stop 3.0
    ),
    (  # window 30+ min
        ((0.438, 0.562), (0.337, 0.663), (0.262, 0.737), (0.216, 0.78), (0.179, 0.809), (0.15, 0.825), (0.124, 0.834), (0.101, 0.84), (0.065, 0.844), (0.041, 0.845), (0.028, 0.846), (0.02, 0.846), (0.007, 0.846), (0.003, 0.846)),  # stop 0.25
        ((0.615, 0.385), (0.489, 0.51), (0.395, 0.598), (0.33, 0.65), (0.273, 0.682), (0.228, 0.698), (0.187, 0.708), (0.151, 0.716), (0.095, 0.721), (0.059, 0.723), (0.038, 0.723), (0.026, 0.723), (0.009, 0.724), (0.004, 0.724)),  # stop 0.5
        ((0.715, 0.284), (0.589, 0.405), (0.485, 0.489), (0.405, 0.538), (0.336, 0.567), (0.279, 0.581), (0.227, 0.589), (0.181, 0.594), (0.112, 0.599), (0.069, 0.6), (0.044, 0.601), (0.031, 0.601), (0.011, 0.601), (0.005, 0.601)),  # stop 0.75
        ((0.769, 0.227), (0.645, 0.335), (0.537, 0.407), (0.449, 0.45), (0.369, 0.473), (0.305, 0.486), (0.246, 0.49), (0.197, 0.494), (0.122, 0.497), (0.075, 0.498), (0.047, 0.498), (0.034, 0.498), (0.012, 0.498), (0.005, 0.498)),  # stop 1.0
        ((0.804, 0.183), (0.679, 0.276), (0.566, 0.337), (0.472, 0.369), (0.386, 0.387), (0.319, 0.397), (0.257, 0.4), (0.206, 0.403), (0.126, 0.405), (0.077, 0.406), (0.048, 0.406), (0.035, 0.406), (0.012, 0.406), (0.005, 0.406)),  # stop 1.25
        ((0.822, 0.152), (0.697, 0.229), (0.581, 0.28), (0.486, 0.305), (0.397, 0.319), (0.327, 0.327), (0.263, 0.33), (0.21, 0.332), (0.128, 0.333), (0.078, 0.334), (0.049, 0.334), (0.035, 0.334), (0.013, 0.334), (0.005, 0.334)),  # stop 1.5
        ((0.833, 0.125), (0.708, 0.188), (0.589, 0.227), (0.49, 0.246), (0.4, 0.257), (0.33, 0.263), (0.265, 0.265), (0.211, 0.266), (0.129, 0.267), (0.079, 0.267), (0.05, 0.267), (0.036, 0.267), (0.013, 0.267), (0.006, 0.267)),  # stop 1.75
        ((0.839, 0.102), (0.716, 0.151), (0.594, 0.181), (0.494, 0.197), (0.403, 0.206), (0.332, 0.21), (0.266, 0.211), (0.212, 0.212), (0.129, 0.213), (0.079, 0.213), (0.05, 0.213), (0.036, 0.213), (0.013, 0.213), (0.006, 0.213)),  # stop 2.0
        ((0.844, 0.066), (0.721, 0.095), (0.599, 0.112), (0.497, 0.122), (0.405, 0.126), (0.333, 0.128), (0.267, 0.129), (0.213, 0.129), (0.13, 0.13), (0.079, 0.13), (0.05, 0.13), (0.036, 0.13), (0.013, 0.13), (0.006, 0.13)),  # stop 2.5
        ((0.845, 0.041), (0.723, 0.059), (0.6, 0.069), (0.498, 0.075), (0.406, 0.077), (0.334, 0.078), (0.267, 0.079), (0.213, 0.079), (0.13, 0.079), (0.079, 0.079), (0.05, 0.079), (0.036, 0.079), (0.013, 0.079), (0.006, 0.079)),  # stop 3.0
    ),
    (  # window 40+ min
        ((0.469, 0.531), (0.324, 0.676), (0.235, 0.765), (0.183, 0.816), (0.147, 0.849), (0.124, 0.869), (0.106, 0.881), (0.088, 0.887), (0.064, 0.894), (0.045, 0.897), (0.031, 0.898), (0.023, 0.899), (0.01, 0.899), (0.005, 0.899)),  # stop 0.25
        ((0.664, 0.336), (0.499, 0.501), (0.386, 0.612), (0.313, 0.68), (0.257, 0.723), (0.217, 0.748), (0.185, 0.763), (0.155, 0.77), (0.11, 0.778), (0.075, 0.782), (0.052, 0.783), (0.036, 0.783), (0.015, 0.784), (0.007, 0.784)),  # stop 0.5
        ((0.763, 0.237), (0.611, 0.387), (0.496, 0.497), (0.414, 0.562), (0.342, 0.606), (0.288, 0.63), (0.245, 0.643), (0.204, 0.65), (0.141, 0.658), (0.094, 0.661), (0.064, 0.662), (0.044, 0.663), (0.019, 0.663), (0.009, 0.663)),  # stop 0.75
        ((0.815, 0.184), (0.679, 0.314), (0.562, 0.414), (0.472, 0.472), (0.392, 0.511), (0.328, 0.531), (0.278, 0.543), (0.23, 0.548), (0.156, 0.556), (0.104, 0.558), (0.071, 0.558), (0.048, 0.559), (0.021, 0.559), (0.01, 0.559)),  # stop 1.0
        ((0.847, 0.149), (0.722, 0.258), (0.606, 0.342), (0.511, 0.392), (0.425, 0.425), (0.353, 0.441), (0.298, 0.451), (0.246, 0.455), (0.166, 0.46), (0.11, 0.462), (0.076, 0.462), (0.052, 0.463), (0.022, 0.463), (0.01, 0.463)),  # stop 1.25
        ((0.868, 0.124), (0.748, 0.217), (0.63, 0.288), (0.531, 0.328), (0.441, 0.353), (0.367, 0.367), (0.309, 0.375), (0.253, 0.379), (0.171, 0.383), (0.113, 0.384), (0.077, 0.384), (0.052, 0.385), (0.022, 0.385), (0.011, 0.385)),  # stop 1.5
        ((0.881, 0.106), (0.763, 0.186), (0.643, 0.245), (0.543, 0.278), (0.451, 0.298), (0.375, 0.309), (0.315, 0.315), (0.259, 0.318), (0.174, 0.321), (0.115, 0.322), (0.079, 0.322), (0.054, 0.323), (0.023, 0.323), (0.011, 0.323)),  # stop 1.75
        ((0.887, 0.089), (0.769, 0.156), (0.649, 0.204), (0.548, 0.23), (0.455, 0.246), (0.379, 0.253), (0.318, 0.259), (0.261, 0.261), (0.175, 0.263), (0.116, 0.264), (0.079, 0.264), (0.054, 0.265), (0.023, 0.265), (0.011, 0.265)),  # stop 2.0
        ((0.894, 0.064), (0.778, 0.11), (0.658, 0.141), (0.556, 0.156), (0.46, 0.166), (0.383, 0.171), (0.321, 0.174), (0.263, 0.175), (0.177, 0.177), (0.117, 0.177), (0.08, 0.178), (0.055, 0.178), (0.023, 0.178), (0.011, 0.178)),  # stop 2.5
        ((0.897, 0.045), (0.782, 0.075), (0.661, 0.094), (0.558, 0.104), (0.462, 0.11), (0.384, 0.113), (0.322, 0.115), (0.264, 0.116), (0.177, 0.117), (0.117, 0.117), (0.08, 0.118), (0.055, 0.118), (0.023, 0.118), (0.011, 0.118)),  # stop 3.0
    ),
    (  # window 50+ min
        ((0.481, 0.519), (0.327, 0.673), (0.243, 0.756), (0.195, 0.805), (0.162, 0.836), (0.137, 0.857), (0.117, 0.871), (0.1, 0.88), (0.072, 0.89), (0.053, 0.895), (0.038, 0.897), (0.027, 0.898), (0.014, 0.898), (0.008, 0.898)),  # stop 0.25
        ((0.667, 0.333), (0.499, 0.5), (0.396, 0.603), (0.328, 0.668), (0.277, 0.711), (0.237, 0.739), (0.202, 0.758), (0.172, 0.77), (0.123, 0.784), (0.088, 0.789), (0.063, 0.792), (0.045, 0.793), (0.023, 0.794), (0.013, 0.794)),  # stop 0.5
        ((0.755, 0.245), (0.603, 0.396), (0.497, 0.497), (0.421, 0.564), (0.359, 0.609), (0.306, 0.639), (0.261, 0.658), (0.22, 0.671), (0.156, 0.684), (0.111, 0.689), (0.079, 0.692), (0.056, 0.693), (0.029, 0.694), (0.016, 0.694)),  # stop 0.75
        ((0.804, 0.195), (0.667, 0.328), (0.564, 0.421), (0.483, 0.483), (0.413, 0.525), (0.353, 0.552), (0.299, 0.569), (0.252, 0.581), (0.178, 0.592), (0.126, 0.597), (0.089, 0.599), (0.063, 0.6), (0.033, 0.601), (0.018, 0.601)),  # stop 1.0
        ((0.836, 0.162), (0.71, 0.277), (0.609, 0.359), (0.525, 0.413), (0.449, 0.449), (0.383, 0.473), (0.324, 0.488), (0.273, 0.498), (0.192, 0.508), (0.135, 0.512), (0.095, 0.514), (0.067, 0.515), (0.035, 0.515), (0.019, 0.516)),  # stop 1.25
        ((0.857, 0.137), (0.739, 0.237), (0.639, 0.307), (0.552, 0.353), (0.473, 0.383), (0.402, 0.403), (0.34, 0.415), (0.286, 0.423), (0.2, 0.431), (0.141, 0.434), (0.099, 0.436), (0.07, 0.437), (0.036, 0.438), (0.019, 0.438)),  # stop 1.5
        ((0.871, 0.118), (0.758, 0.202), (0.658, 0.261), (0.569, 0.299), (0.488, 0.324), (0.415, 0.34), (0.35, 0.35), (0.294, 0.357), (0.206, 0.363), (0.144, 0.366), (0.101, 0.368), (0.071, 0.368), (0.037, 0.369), (0.02, 0.369)),  # stop 1.75
        ((0.88, 0.1), (0.77, 0.172), (0.671, 0.221), (0.581, 0.252), (0.498, 0.273), (0.423, 0.286), (0.357, 0.294), (0.299, 0.299), (0.209, 0.305), (0.147, 0.307), (0.103, 0.308), (0.072, 0.309), (0.037, 0.309), (0.02, 0.31)),  # stop 2.0
        ((0.89, 0.072), (0.784, 0.123), (0.684, 0.156), (0.592, 0.178), (0.508, 0.192), (0.431, 0.2), (0.363, 0.206), (0.305, 0.209), (0.213, 0.213), (0.149, 0.214), (0.105, 0.215), (0.073, 0.216), (0.038, 0.216), (0.021, 0.216)),  # stop 2.5
        ((0.894, 0.053), (0.789, 0.088), (0.689, 0.111), (0.597, 0.126), (0.512, 0.135), (0.434, 0.141), (0.366, 0.144), (0.307, 0.147), (0.214, 0.149), (0.15, 0.15), (0.105, 0.151), (0.074, 0.151), (0.038, 0.151), (0.021, 0.151)),  # stop 3.0
    ),
)


def _bucket(window: float) -> int:
    out = 0
    for i, edge in enumerate(WINDOWS):
        if window >= edge:
            out = i
    return out


def _place(axis: tuple, x: float) -> tuple:
    """(index, fraction) of ``x`` on ``axis`` for linear interpolation, held at the ends."""
    x = min(max(x, axis[0]), axis[-1])
    for i in range(len(axis) - 1):
        if x <= axis[i + 1]:
            return i, (x - axis[i]) / (axis[i + 1] - axis[i])
    return len(axis) - 2, 1.0


def odds(stop_atr: float, target_atr: float, window_min: float) -> Optional[tuple]:
    """(target first, stop first) for levels this many ATR away within ``window_min`` minutes; None without
    finite positive distances. Between the table's points the shares are interpolated; past its ends held."""
    if not all(isinstance(v, (int, float)) and math.isfinite(v) and v > 0 for v in (stop_atr, target_atr)):
        return None
    table = ODDS[_bucket(window_min)]
    i, fi = _place(STOPS, stop_atr)
    j, fj = _place(TARGETS, target_atr)
    out = []
    for k in (0, 1):
        out.append((1 - fi) * (1 - fj) * table[i][j][k] + fi * (1 - fj) * table[i + 1][j][k]
                   + (1 - fi) * fj * table[i][j + 1][k] + fi * fj * table[i + 1][j + 1][k])
    return out[0], out[1]


def window_minutes(now: datetime) -> int:
    """The minutes the odds are for: the next hour, or to 15:30 (IST clock of ``now``)."""
    local = now.astimezone(_ist()) if now.tzinfo else now
    return max(0, min(WINDOW_MIN, CLOSE_MIN - (local.hour * 60 + local.minute)))


def _ist():
    import pytz
    return pytz.timezone("Asia/Kolkata")


def target_distance(plan) -> Optional[float]:
    """How far the plan's target is, in ATR: from the future's target level, else the option's target moved back
    to the index by delta."""
    if not plan.fut or not plan.atr or plan.atr <= 0:
        return None
    if plan.target_index:
        return abs(plan.target_index - plan.fut) / plan.atr
    if plan.target is not None and plan.delta and abs(plan.delta) > 0.02 and plan.target > plan.entry:
        return (plan.target - plan.entry) / abs(plan.delta) / plan.atr
    return None


def confidence(underlying: str, plan, *, qty: int, exchange: str, now: datetime, opt_type: str) -> dict:
    """The measured confidence for this plan: ``{"label": None, "missing": why}`` when it cannot be given."""
    import partner_market_lines as pml
    from partner_coach import round_trip_costs
    if underlying not in CALIBRATED:
        return {"label": None, "missing": f"not measured for {underlying} (its futures history is short and drifts)"}
    if plan.stop is None or plan.target is None:
        return {"label": None, "missing": "no plan stop and target to measure"}
    stop_atr = pml.stop_distance(fut=plan.fut, atr=plan.atr, stop_index=plan.stop_index, basis=plan.stop_basis,
                                 entry=plan.entry, stop=plan.stop, delta=plan.delta)
    target_atr = target_distance(plan)
    window = window_minutes(now)
    if stop_atr is None or target_atr is None:
        return {"label": None, "missing": "the NIFTY future's levels could not be read now"}
    if window < 5:
        return {"label": None, "missing": "too close to the close to measure"}
    pt, ps = odds(stop_atr, target_atr, window)
    q = pt / (pt + ps) if pt + ps > 0 else 0.0
    gain = (plan.target - plan.entry) * qty - round_trip_costs(plan.entry, plan.target, qty, exchange)
    loss = plan.loss if plan.loss is not None else (plan.entry - plan.stop) * qty
    be = loss / (loss + gain) if gain > 0 and loss > 0 else None
    if be is None:
        label = "LOW"
    elif q >= be + MARGIN:
        label = "GOOD"
    elif q <= be - MARGIN:
        label = "LOW"
    else:
        label = "FAIR"
    call = opt_type == "CE"
    stop_level = plan.stop_index if plan.stop_basis == "INDEX" and plan.stop_index else (
        plan.fut - stop_atr * plan.atr if call else plan.fut + stop_atr * plan.atr)
    target_level = plan.target_index or (plan.fut + target_atr * plan.atr if call else plan.fut - target_atr * plan.atr)
    return {"label": label, "q": round(q, 3), "pt": round(pt, 3), "ps": round(ps, 3), "pn": round(1 - pt - ps, 3),
            "be": round(be, 3) if be is not None else None, "gain": round(gain, 2), "loss": round(loss, 2),
            "stop_atr": round(stop_atr, 2), "target_atr": round(target_atr, 2), "window": window,
            "side": opt_type, "underlying": underlying, "fut": plan.fut, "atr": round(plan.atr, 2),
            "stop_level": round(stop_level, 1), "target_level": round(target_level, 1), "at": now.isoformat()}


def _n(share: float) -> int:
    return int(round(100 * share))


def confidence_line(conf: dict) -> str:
    if not conf or conf.get("label") is None:
        return f"📊 Confidence: {(conf or {}).get('missing') or 'not measured'}."
    q, be, label = _n(conf["q"]), conf["be"], conf["label"]
    src = "(NIFTY 2019–26, levels this far)"
    if be is None:
        text = f"📊 Confidence LOW: the target is not above the price, so reaching it pays nothing {src}."
    elif label == "GOOD":
        text = f"📊 Confidence GOOD: the target came first {q} in 100 {src}; it needs {_n(be)} to pay with costs."
    elif label == "FAIR":
        text = (f"📊 Confidence FAIR: the target came first {q} in 100 {src}, about the {_n(be)} it needs to pay "
                f"with costs: no edge either way.")
    else:
        text = f"📊 Confidence LOW: the target came first {q} in 100 {src}; it needs {_n(be)} to pay with costs."
    if conf["pn"] >= 0.25:
        text += f" Neither came within {conf['window']} min {_n(conf['pn'])} in 100."
    return text


def reasons(plan, conf: Optional[dict], *, qty: int, exchange: str, quote: Optional[dict], strike: float,
            opt_type: str, expires_today: bool, after_loss: Optional[dict], usual: Optional[float],
            limit: int = 3) -> list:
    """The measurable reasons that weigh on this buy, most important first (at most ``limit``)."""
    import partner_market_lines as pml
    from partner_coach import round_trip_costs
    out = []
    if after_loss and after_loss.get("minutes") is not None and after_loss["minutes"] <= AFTER_LOSS_MIN:
        out.append(f"{after_loss['minutes']} min after a −₹{after_loss['loss']:,.0f} loss")
    paid = plan.entry * qty
    if usual and plan.cash and paid / plan.cash > 1.5 * usual:
        out.append(f"{paid / plan.cash:.0%} of your cash in it (your usual {usual:.0%})")
    elif plan.loss_pct is not None and plan.loss_pct >= CASH_SHARE:
        out.append(f"the stop loses {plan.loss_pct:.0%} of your cash")
    if conf and conf.get("stop_atr") is not None and conf["stop_atr"] < NEAR_STOP_ATR:
        out.append(f"stop only {conf['stop_atr']:.1f} normal moves away: noise alone reaches that within an hour "
                   f"{pml._in_ten(pml.touch_odds(conf['stop_atr']))}")
    if expires_today and plan.fut:
        intrinsic = max(0.0, plan.fut - strike) if opt_type == "CE" else max(0.0, strike - plan.fut)
        tv = plan.entry - intrinsic
        if tv >= 1:
            out.append(f"expires today: its ₹{tv:,.0f} time value goes to ₹0 by the close")
    if plan.target is not None and plan.target > plan.entry:
        spread = ((quote or {}).get("ask") or 0) - ((quote or {}).get("bid") or 0)
        cost = round_trip_costs(plan.entry, plan.target, qty, exchange) + max(0.0, spread) * qty
        gross = (plan.target - plan.entry) * qty
        if cost >= COST_SHARE * gross:
            out.append(f"costs ₹{cost:,.0f} take {cost / gross:.0%} of the target's gain")
    if plan.delta is not None and abs(plan.delta) < LOW_DELTA and plan.atr:
        out.append(f"far from the money: ₹{abs(plan.delta) * plan.atr:,.1f} per normal NIFTY move")
    if conf and conf.get("window") is not None and conf["window"] < 50 and conf.get("pn") is not None:
        out.append(f"{conf['window']} min left today")
    return out[:limit]


def why_line(conf: Optional[dict], found: list) -> str:
    if found:
        return "❓ Why: " + " · ".join(found) + "."
    if conf and conf.get("label") in ("FAIR", "LOW"):
        return ("❓ Why: at these levels the target comes first about 1 in 3 of the times either is reached; "
                "NIFTY's direction itself is a coin flip (49–52% over 7 years).")
    return ""


def range_text(underlying: str, plan) -> str:
    import partner_market_lines as pml
    if underlying not in pml.CALIBRATED or not plan.fut or not plan.atr:
        return ""
    b = pml.band(plan.fut, plan.atr)
    if plan.delta:
        ends = sorted(max(0.05, plan.entry + plan.delta * (level - plan.fut)) for level in (b["lo68"], b["hi68"]))
        return (f"📐 Next 30 min: this option ≈{pml._rs(ends[0])}–{pml._rs(ends[1])} ({underlying} fut "
                f"{pml._pts(b['lo68'])}–{pml._pts(b['hi68'])}, 2 in 3 times).")
    return f"📐 Next 30 min: {underlying} fut {pml._pts(b['lo68'])}–{pml._pts(b['hi68'])} (2 in 3 times)."


def rules_line(lines: Optional[list], summary: Optional[dict], opt_type: str) -> str:
    """One line from the SV01 block: a rule that fires for this side, else none (with the closest)."""
    if not lines:
        return ""
    if len(lines) == 1:
        return lines[0]
    kind = "call" if opt_type == "CE" else "put"
    for line in lines[1:]:
        if line.startswith("✅") and " fires for" in line:
            return f"🤖 Sentinel's rules: ✅ {line[1:].split(' fires for', 1)[0].strip()} fires for {kind}s now."
    best = None
    for rule in ((summary or {}).get("rules") or {}).values():
        if rule.get("of"):
            pair = (rule.get("met", 0), rule["of"])
            if best is None or pair[0] / pair[1] > best[0] / best[1]:
                best = pair
    return (f"🤖 Sentinel's rules: none fire for a {kind} now"
            + (f" (closest: {best[0]} of {best[1]} met)" if best else "") + ".")


def short_text(first_line: str, plan, conf: Optional[dict], *, why: str, range_: str, rules: str,
               warn: str = "") -> str:
    """The short check: the option and price, target and stop, the range, the confidence and why, Sentinel's rules."""
    from partner_watch import _amt, _px, _share
    lines = [first_line]
    if warn:
        lines.append(warn)
    stop = (f"🛑 Stop {_px(plan.stop)} (−{_amt(plan.loss)} with charges{_share(plan.loss, plan.cash)})"
            if plan.stop is not None else
            f"🛑 No plan stop now: all {_amt(plan.entry * plan.qty)} you would pay is at risk")
    lines.append((f"🎯 Target {_px(plan.target)} · " if plan.target is not None else "") + stop + ".")
    for line in (range_, confidence_line(conf), why, rules):
        if line:
            lines.append(line)
    lines.append(MORE_HINT)
    return "\n".join(lines)


def record(conf: Optional[dict]) -> Optional[dict]:
    """What the check said, kept with it for the evening score (None when no confidence was given)."""
    if not conf or conf.get("label") is None:
        return None
    return {k: conf[k] for k in ("label", "q", "be", "pt", "ps", "window", "side", "underlying", "fut", "atr",
                                 "stop_level", "target_level", "at")}
