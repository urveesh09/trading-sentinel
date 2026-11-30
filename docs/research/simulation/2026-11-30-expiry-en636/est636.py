"""EN637 settlement estimator and fair value (pure functions, no engine, no prices read here).

Plan: ../2026-11-30-expiry-en636-plan/PROPOSAL.md, EN637; AMENDMENT.md A2 item 5.

Clock t (1..28) is the decision at 15:t:00. It sees the completed one-minute index bars that
started 15:00 ... 15:(t-1); the bar that ended at the decision is the latest of them.

  p_j   = (high + low + close) / 3 of the bar starting 15:j          (j = 0 .. t-1)
  I_t   = close of the bar starting 15:(t-1)
  A_t   = mean of p_j, j < t                                          (the "TIME" known part)
  n     = 30 - t minutes still to come, w = t / 30
  sigma = sd of one-minute close changes from 14:00 to the last completed bar,
          floored at the fit dates' 10th percentile for the same clock
  Var R = sigma^2 (n + 1)(2 n + 1) / (6 n)      (average of a random walk over n steps)
  m_t   = w (A_t + beta) + (1 - w) I_t
  sd_t  = k sqrt((1 - w)^2 Var R + (w b)^2)

Three numbers beta, b, k come from the fit dates only; the floors are part of the fit.
Fair value of an expiring option per unit, S ~ Normal(m_t, sd_t) (Bachelier):
  call (m - K) Phi(d) + sd phi(d),  put (K - m) Phi(-d) + sd phi(d),  d = (m - K) / sd.
"""
from math import erf, exp, pi, sqrt
import statistics

import numpy as np

OPEN = 15 * 60          # 15:00 as a minute of the day
PRE = 14 * 60           # sigma window starts at 14:00
CLOCKS_FIT = tuple(range(15, 29))                  # 15:15 .. 15:28, pooled for k
CLOCKS_GATE = (15, 20, 25, 28)
GATE = dict(mean_abs=0.25, sd_low=0.75, sd_high=1.33, cover_low=0.82, cover_high=0.96, z90=1.645)


def phi(x):
    return exp(-x * x / 2) / sqrt(2 * pi)


def Phi(x):
    return 0.5 * (1 + erf(x / sqrt(2)))


class Day:
    """One date's index minute bars as {minute of day: (high, low, close)} plus the official value."""

    def __init__(self, date, bars, official):
        self.date, self.bars, self.official = date, dict(bars), float(official)
        for m in range(PRE - 1, OPEN + 30):
            if m not in self.bars:
                raise ValueError(f"{date}: missing index bar at minute {m}")

    def p(self, m):
        high, low, close = self.bars[m]
        return (high + low + close) / 3

    def close(self, m):
        return self.bars[m][2]

    def a_full(self):
        """Mean typical price over all thirty minutes, 15:00 .. 15:29."""
        return statistics.fmean(self.p(OPEN + j) for j in range(30))

    def state(self, t):
        """Everything a decision at 15:t:00 may use. Touches only bars that started before 15:t."""
        if not 1 <= t <= 29:
            raise ValueError("clock out of range")
        last = OPEN + t - 1
        known = [self.p(OPEN + j) for j in range(t)]
        steps = [self.close(m) - self.close(m - 1) for m in range(PRE, last + 1)]
        return dict(t=t, A=statistics.fmean(known), I=self.close(last), sigma=statistics.stdev(steps))


def state_from_bars(rows, t):
    """The same state from live bars: rows = [(start minute of day, high, low, close)], completed only."""
    bars = {m: (h, l, c) for m, h, l, c in rows if m <= OPEN + t - 1}
    last = OPEN + t - 1
    if any(m not in bars for m in range(PRE - 1, last + 1)):
        return None                                   # a gap: no estimate, no trade
    known = [sum(bars[OPEN + j]) / 3 for j in range(t)]
    steps = [bars[m][2] - bars[m - 1][2] for m in range(PRE, last + 1)]
    return dict(t=t, A=statistics.fmean(known), I=bars[last][2], sigma=statistics.stdev(steps))


class Model:
    def __init__(self, beta, b, k, floors):
        self.beta, self.b, self.k = float(beta), float(b), float(k)
        self.floors = {int(t): float(v) for t, v in floors.items()}

    def mean_sd(self, st, k=None):
        t = st["t"]
        w, n = t / 30, 30 - t
        sigma = max(st["sigma"], self.floors[t])
        var_r = sigma ** 2 * (n + 1) * (2 * n + 1) / (6 * n)
        m = w * (st["A"] + self.beta) + (1 - w) * st["I"]
        return m, (self.k if k is None else k) * sqrt((1 - w) ** 2 * var_r + (w * self.b) ** 2)

    def as_dict(self):
        return dict(beta=self.beta, b=self.b, k=self.k, floors={str(t): v for t, v in sorted(self.floors.items())})


def fair_value(right, strike, m, sd):
    """(value per unit in index points, probability of finishing in the money)."""
    d = (m - strike) / sd
    if right == "CE":
        return (m - strike) * Phi(d) + sd * phi(d), Phi(d)
    return (strike - m) * Phi(-d) + sd * phi(d), Phi(-d)


def fit(days):
    """beta, b, floors, k from the fit dates only. Returns (Model, detail)."""
    e = np.array([d.official - d.a_full() for d in days])
    beta, b = float(e.mean()), float(np.sqrt((e ** 2).mean()))
    floors = {t: float(np.percentile([d.state(t)["sigma"] for d in days], 10)) for t in range(1, 29)}
    unit = Model(beta, b, 1.0, floors)
    z = []
    for d in days:
        for t in CLOCKS_FIT:
            m, sd = unit.mean_sd(d.state(t))
            z.append((d.official - m) / sd)
    k = float(np.std(z, ddof=1))
    return Model(beta, b, k, floors), dict(dates=[d.date for d in days], n_z=len(z), z_mean_at_k1=float(np.mean(z)),
                                             e_mean=beta, e_rms=b, e_sd=float(e.std(ddof=1)))


def z_scores(model, days, t):
    out = []
    for d in days:
        m, sd = model.mean_sd(d.state(t))
        out.append((d.official - m) / sd)
    return np.array(out)


def gate(model, days):
    """The frozen gate on the evaluation dates, clock by clock."""
    rows, ok = {}, True
    for t in CLOCKS_GATE:
        z = z_scores(model, days, t)
        row = dict(clock=f"15:{t:02d}", n=len(z), mean_z=float(z.mean()), sd_z=float(z.std(ddof=1)),
                   cover90=float((abs(z) <= GATE["z90"]).mean()))
        row["mean_ok"] = abs(row["mean_z"]) <= GATE["mean_abs"]
        row["sd_ok"] = GATE["sd_low"] <= row["sd_z"] <= GATE["sd_high"]
        row["cover_ok"] = GATE["cover_low"] <= row["cover90"] <= GATE["cover_high"]
        ok &= row["mean_ok"] and row["sd_ok"] and row["cover_ok"]
        rows[row["clock"]] = row
    return dict(pass_=bool(ok), clocks=rows)
