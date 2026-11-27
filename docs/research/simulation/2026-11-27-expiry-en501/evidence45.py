"""Synthetic-only admission, conditional cash evidence and paired utility."""
import math
from pathlib import Path
import sys

import numpy as np

from common45 import CADENCE, HERE, PLAN, ROUND44, freeze, guard, read, write

PANELS = 10_000
HORIZONS = (100, 200, 600, 1200)
SEED = 450501
OLD_BETS = (.01, .03, .10, .30)
BETS = (.03, .10, .30, .60, .95)
ALPHA = .025
SESSION_BOUND = 10_000
SYNTHETIC_RESERVE = 2_500
UTILITY_SCALE = 1_000
GATE_COUNT = 10
GATE_AGE = 120
FIT_MINIMUM = 30
# Tuple fields: mean predeclared on the cue's correct side, world shape.
WORLDS = {
    "symmetric_null": (0, "symmetric"),
    "left_skew_null": (0, "left"),
    "right_skew_null": (0, "right"),
    "conditional_variance_null": (0, "dependent"),
    "moderate_100": (100, "symmetric"),
    "moderate_250": (250, "symmetric"),
    "tail_250": (250, "right"),
    "regime_loss_stress": (250, "regime"),
    "positive_regime_outside_null": (0, "drift"),
}
SETUP = dict(panels=PANELS, horizons=HORIZONS, seed=SEED, old_bets=OLD_BETS, bets=BETS,
             alpha_per_hypothesis=ALPHA, maximum_hypotheses=2, session_rupees=SESSION_BOUND,
             synthetic_inclusive_fixed_reservation=SYNTHETIC_RESERVE, utility_scale=UTILITY_SCALE,
             funded_events=GATE_COUNT, lookback_expiries=GATE_AGE, fit_dates=FIT_MINIMUM,
             worlds=WORLDS, friction_rupees=50, starts="Fixed at first expiry, no resets",
             repeated_masks="Exact first cycle, then repeat the mask only as a synthetic cadence assumption",
             qualification_horizon_expiries=200, required_power=.80)


def masks():
    out = {name: (np.asarray(row["funded"]) > 0)
           for name, row in read(CADENCE).items()}
    out["DENSE_CONTROL"] = np.ones(1, dtype=bool)
    return out


def gate_capacity(m, horizon):
    eligible = np.flatnonzero(np.resize(m, horizon))
    first_possible = next((int(day) for k, day in enumerate(eligible)
                           if k >= GATE_COUNT and day - eligible[k-GATE_COUNT] <= GATE_AGE
                           and day >= FIT_MINIMUM), None)
    mask = np.resize(m, horizon).astype(int)
    ten_day_max = int(max(sum(mask[max(0, i-10):i]) for i in range(horizon)))
    return dict(calendar_dates=horizon, eligible=len(eligible), max_prior_ten=ten_day_max,
                inherited_can_act=ten_day_max >= GATE_COUNT, earlier_events_first_eligible_offset=first_possible)


def maximum_path(max_return, bets, n):
    return math.fsum((1 + b * max_return)**n for b in bets) / len(bets)


def first_maximum_crossing(maximum, bets):
    return next(n for n in range(1, 10_001) if maximum_path(maximum, bets, n) >= 1 / ALPHA)


def bounds():
    return {str(rupees): dict(
        bound_ex_ante=bound, maximum_win=rupees,
        inherited_first=first_maximum_crossing(rupees/bound, OLD_BETS),
        fixed_larger_first=first_maximum_crossing(rupees/bound, BETS),
        adaptive_earliest_possible=math.ceil(math.log(1/ALPHA)/math.log1p(.95*rupees/bound)),
        inherited_max_at_200=maximum_path(rupees/bound, OLD_BETS, 200))
        for rupees, bound in ((650, SESSION_BOUND), (4000, SESSION_BOUND), (400, SYNTHETIC_RESERVE))}


def interval(k, n):
    """95% Wilson interval for the Monte Carlo crossing/incidence estimate."""
    p = k/n
    z = 1.959963984540054
    center = (p + z*z/(2*n))/(1+z*z/n)
    radius = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return [max(0.0, center-radius), min(1.0, center+radius)]


def rate(success):
    k = int(np.count_nonzero(success))
    return dict(count=k, panels=len(success), rate=k/len(success), interval95=interval(k, len(success)))


class Evidence:
    """Five fixed bets plus one strategy using only previously observed moments."""
    def __init__(self, n, fixed):
        self.fixed = np.asarray(fixed)
        self.adapt = tuple(fixed) == BETS
        self.log = np.zeros((n, len(fixed)+int(self.adapt)))
        self.total = np.zeros(n)
        self.squares = np.full(n, .25)
        self.first = np.zeros(n, dtype=np.int32)

    def update(self, x, day):
        if not np.isfinite(x).all() or np.any(x < -1):
            raise ValueError("Synthetic observation violates its declared loss bound")
        self.log[:, :len(self.fixed)] += np.log1p(x[:, None] * self.fixed)
        if self.adapt:
            bet = np.clip(self.total/self.squares, 0, .95)
            self.log[:, -1] += np.log1p(bet*x)
        self.total += x
        self.squares += x*x
        threshold = math.log(self.log.shape[1]/ALPHA)
        crossed = np.logaddexp.reduce(self.log, axis=1) >= threshold
        self.first[(self.first == 0) & crossed] = day


def outcome(rand, cue, mean, kind, day, previous):
    """Each side is generated before account selection. Return after friction."""
    scale = {"symmetric": 300, "left": 100, "right": 100,
             "dependent": 300, "regime": 300, "drift": 300}[kind]
    if kind in ("left", "right"):
        # Centered two-point shocks with known conditional mean zero.
        shocks = np.where(rand < .05, 19*scale, -scale)
        if kind == "left":
            shocks = -shocks
    else:
        if kind == "dependent":
            scale = np.where(previous[:, None] < 0, 650, 150)
        shocks = np.where(rand < .5, -scale, scale)
    if kind == "regime" and day > 400:
        mean = -mean
    if kind == "drift":
        # Marginal mean zero across regimes, intentionally violates conditional null.
        mean = np.where(previous[:, None] > 0, 180, -180)
        return shocks + mean
    # Signs are observed before trading. A useful cue pays after 50 rupees
    # friction. Specify net, then record consistent gross = net + friction.
    return shocks + mean*np.where(cue[:, None] == np.arange(2)[None, :], 1, -1)


def simulate(mask, world, seed, n=PANELS, horizons=HORIZONS):
    horizon = max(horizons)
    mask = np.resize(mask, horizon)
    mean, kind = WORLDS[world]
    rng = np.random.default_rng(seed)
    refs = dict(inherited=Evidence(n, OLD_BETS), cash_10000=Evidence(n, BETS),
                cash_2500=Evidence(n, BETS), utility_1000=Evidence(n, BETS))
    earlier = np.zeros((n, GATE_COUNT))
    signature = np.zeros(n)
    previous = np.zeros(n)
    if kind == "drift":
        previous = rng.choice([-1., 1.], size=n)
    funded = []
    fit_correct = np.zeros(n)
    fit_dates = selected = old_selected = 0
    admitted = np.zeros(n, dtype=np.int32)
    selected_net = np.zeros(n)
    reports = {}
    for idx, eligible in enumerate(mask):
        day = idx + 1
        cue = rng.integers(0, 2, size=n)
        column = np.arange(n)
        fit = idx >= FIT_MINIMUM
        scheduled_choice = np.where(signature >= 0, cue, 1-cue)
        if fit and eligible:
            fit_dates += 1
            fit_correct += scheduled_choice == cue
        gate_ready = bool(fit and eligible and len(funded) >= GATE_COUNT and idx-funded[-GATE_COUNT] <= GATE_AGE)
        old_ready = bool(fit and eligible and sum(mask[max(0, idx-10):idx]) >= GATE_COUNT)
        passes = earlier.mean(axis=1) > 0 if gate_ready else np.zeros(n, dtype=bool)
        old_passes = earlier.mean(axis=1) > 0 if old_ready else np.zeros(n, dtype=bool)
        values = outcome(rng.random((n,2)), cue, mean, kind, day, previous)
        y = values[column, scheduled_choice]
        if kind != "drift":
            previous = y
        if eligible:
            # These paired observations are independently feasible synthetic
            # shadow labels. They do not require the trading gate to have opened.
            recent = y if fit else values[column,cue]
            earlier[:, len(funded) % GATE_COUNT] = recent
            funded.append(idx)
        signature += values[column,cue] - values[column,1-cue]
        if gate_ready:
            selected += 1
            admitted += passes
            selected_net += np.where(passes,y,0)
        if old_ready:
            old_selected += 1
        # Sequential inference measures the full predeclared selection pipeline.
        # Gating does not see today's return. Skipped expiry outcomes are zero.
        paid = np.where(passes,y,0)
        other = np.where(passes,values[column,1-scheduled_choice],0)
        utility = (np.clip(paid/UTILITY_SCALE,-1,1)-np.clip(other/UTILITY_SCALE,-1,1))/2
        inherited = np.where(old_passes,y,0)
        refs["inherited"].update(inherited/SESSION_BOUND, day)
        refs["cash_10000"].update(paid/SESSION_BOUND, day)
        refs["cash_2500"].update(paid/SYNTHETIC_RESERVE, day)
        refs["utility_1000"].update(utility,day)
        if day in horizons:
            reports[str(day)] = dict(
                independent_fit_dates_at_last_clock=idx, fit_eligible_source_dates=fit_dates,
                positive_cue_choice_fraction=None if not fit_dates else float(fit_correct.mean()/fit_dates),
                inherited_gate_candidate_dates=old_selected, earlier_event_gate_candidate_dates=selected,
                any_economic_admission=rate(admitted > 0), mean_paid_campaigns=float(admitted.mean()),
                mean_paid_net=float(selected_net.mean()),
                methods={label: rate(e.first>0) | dict(
                    median_crossing_day=None if not np.any(e.first) else float(np.median(e.first[e.first>0])))
                    for label,e in refs.items()})
    return reports


def main(command):
    if command == "freeze":
        cap = {k: gate_capacity(m, len(m)) for k,m in masks().items() if k != "DENSE_CONTROL"}
        assert all(not c["inherited_can_act"] for c in cap.values())
        analytic = bounds()
        assert analytic["650"]["inherited_first"] == 261
        assert analytic["650"]["inherited_max_at_200"] < 40
        write(HERE/"gate-capacity.json", dict(exact_masks=cap, attainable_bounds=analytic))
        freeze("evidence", [Path(__file__), CADENCE, PLAN/"review45.json",
                            ROUND44/"learning44.py", ROUND44/"inference44.py",
                            HERE/"gate-capacity.json", HERE/"test45.py"], SETUP)
        return
    settings = guard("evidence")
    assert settings == __import__("json").loads(__import__("json").dumps(SETUP))
    rows = {}
    for k, (name, mask) in enumerate(masks().items()):
        for j, world in enumerate(WORLDS):
            rows.setdefault(name,{})[world] = simulate(mask,world,SEED+100*k+j)
        print(f"Completed 9 x {PANELS:,} {name} panels", flush=True)
    write(HERE/"null-and-power.json", dict(settings=settings, masks=rows))


if __name__ == "__main__":
    main(sys.argv[1])
