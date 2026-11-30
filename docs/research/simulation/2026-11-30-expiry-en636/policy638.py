"""EN638 entry rule (buy below settlement value) and EN639 exit rule, as trade-bar policies.

Plan: ../2026-11-30-expiry-en636-plan/PROPOSAL.md; amendments AMENDMENT.md A2.

Decision clocks 15:15:00 ... 15:28:00. At each clock every expiring option within eight strike steps of the
last completed index close, whose decision-minute bar (the bar that ended at the clock) traded and closed at
or above Rs 0.50, gets

    reference = decision-bar close + the standard entry mark (6 ticks), rounded outwards to the tick
    fair value FV per unit from est636 (Bachelier on the settlement estimate)
    edge = (FV - reference) * lot - buy fees - expected exercise cost,
    expected exercise cost = exercise rate * FV * lot + exercise brokerage * P(in the money).

The candidate with the largest edge is bought when edge >= the threshold (Rs 150 a lot; Rs 75 and Rs 300 are
other arms); ties go to the nearer strike, then the lower strike, then the call. The buy ceiling is the highest
tick price whose premium and fees fit the Rs 10,000 allowance (a market-style order, AMENDMENT A2.1). The 2x and
4x marks change the fills only (the engine's slippage ticks), never the decision, so the trades are the same.

EN639 (run 2 scores it): after the buy, at each later decision clock up to 15:28, sell at the next bar open less
the exit mark when (bar close - exit mark) * lot - sell fees >= FV * lot - expected exercise cost + Rs 100,
with FV and the cost recomputed at that clock; otherwise settle.
"""
from math import isfinite
from pathlib import Path
import sys

for _p in (str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[4])):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import est636 as E  # noqa: E402
from docs.research.simulation.expiry_replay.bar_replay import price_proxy  # noqa: E402
from docs.research.simulation.expiry_replay.engine import Intent, reserve  # noqa: E402

OPEN_S = 15 * 3600
STEP = 50
ALLOWANCE = 1_000_000


def ceiling(spec, allowance=ALLOWANCE):
    """Highest tick price (paise) whose reserve for one lot plus the exit reserve fits the allowance."""
    tariff, tick = spec.tariff, spec.tick_paise
    lo, hi = 1, 10_000_000 // tick
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if reserve(1, mid * tick, tariff) + tariff.fixed <= allowance:
            lo = mid
        else:
            hi = mid - 1
    return lo * tick


def index_state(view, t):
    bars = view.bars(view.spot)
    rows = [(b.start // 60, b.high, b.low, b.close) for b in bars if b.start >= (E.PRE - 1) * 60]
    return E.state_from_bars(rows, t)


def decision_clock(view):
    """Minutes after 15:00 for a whole-minute clock inside 15:00-15:29, else None."""
    off = view.clock - OPEN_S
    return off // 60 if off % 60 == 0 and 0 <= off < 1800 else None


def fresh(view, token):
    """The option's bar that ended at the decision clock, if it traded; else None."""
    bar = view.latest(token)
    return bar if bar is not None and bar.end == view.clock and bar.volume and bar.volume > 0 else None


def members(view, model, params):
    """Every eligible candidate at this clock with its decision-time numbers (no sizing, no choice)."""
    t = decision_clock(view)
    if t is None or not 15 <= t <= 28:
        return []
    st = index_state(view, t)
    if st is None:
        return []
    m, sd = model.mean_sd(st)
    spec = view._tape.spec
    tariff, lot, tick = spec.tariff, spec.lot_units, spec.tick_paise
    out = []
    for token, meta in view.options.items():
        strike, right = meta["strike"], meta["type"]
        if abs(strike - st["I"]) > params["reach_steps"] * STEP:
            continue
        bar = fresh(view, token)
        if bar is None or bar.close < params["min_price"]:
            continue
        ref = price_proxy(bar.close, tick, params["mark_ticks"], True)
        fv, p_itm = E.fair_value(right, strike, m, sd)
        fv_paise = fv * 100
        exercise = tariff.exercise_rate * fv_paise * lot + tariff.exercise_fixed * p_itm
        fees = tariff.all(ref * lot, True)
        edge = (fv_paise - ref) * lot - fees - exercise
        affordable = reserve(1, ref, tariff) + tariff.fixed <= params.get("allowance", ALLOWANCE)
        out.append(dict(token=token, strike=strike, right=right, close=bar.close, ref=ref, fv=fv, p_itm=p_itm,
                        edge=edge, affordable=affordable, m=m, sd=sd, index=st["I"], t=t))
    return out


def best(cands, threshold_paise):
    ok = [c for c in cands if c["affordable"] and isfinite(c["edge"]) and c["edge"] >= threshold_paise]
    if not ok:
        return None
    return min(ok, key=lambda c: (-c["edge"], abs(c["strike"] - c["index"]), c["strike"], c["right"] != "CE"))


def make_bar_entry(params):
    model = E.Model(**params["model"])
    threshold = params["threshold_rupees"] * 100
    cache = {}

    def enter(view):
        t = decision_clock(view)
        if t is None or not 15 <= t <= 28:
            return None
        pick = best(members(view, model, params), threshold)
        if pick is None:
            return None
        spec = view._tape.spec
        key = spec.date
        if key not in cache:
            cache[key] = ceiling(spec)
        label = (f"EN638 t={t} K={pick['strike']:g} {pick['right']} edge={pick['edge']:.0f} "
                 f"fv={pick['fv']:.4f} ref={pick['ref']} m={pick['m']:.3f} sd={pick['sd']:.3f}")
        return Intent(pick["token"], cache[key], label)
    return enter


def make_filled_exit(params):
    """EN639: a `filled_exit_policy` factory (entry view, filled position) -> check(view, sale value)."""
    model = E.Model(**params["model"])
    margin = params["exit_margin_rupees"] * 100

    def factory(entry_view, position):
        token = position.intent.token

        def check(view, sale_value):
            t = decision_clock(view)
            if t is None or not 1 <= t <= 28 or sale_value is None or fresh(view, token) is None:
                return None
            st = index_state(view, t)
            if st is None:
                return None
            spec = view._tape.spec
            meta = view.options[token]
            m, sd = model.mean_sd(st)
            fv, p_itm = E.fair_value(meta["type"], meta["strike"], m, sd)
            tariff = spec.tariff
            expected = fv * 100 * spec.lot_units - (tariff.exercise_rate * fv * 100 * spec.lot_units
                                                    + tariff.exercise_fixed * p_itm)
            return "FV_EXIT" if sale_value >= expected + margin else None
        return check
    return factory
