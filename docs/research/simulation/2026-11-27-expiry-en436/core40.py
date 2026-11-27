"""Causal minute actions for the isolated moderate-move research book."""
from collections import Counter
from dataclasses import dataclass, replace
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import math
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.with_name("2026-11-26-expiry-en421")
PROPOSAL = HERE.with_name(HERE.name + "-plan")
sys.path.insert(0, str(PRIOR))
import action39 as A
import labels39 as L
import plans23
from action39 import E, P, R

FLAT = 914
CAP = 1_000_000
CONTRACTS = ("ORIGINAL_OTM", "ATM", "ITM1", "ITM2")
FAMILIES = {row["id"]: row["cells"] for row in R.read(PROPOSAL / "grid40.json")["families"]}
ARMS = {
    "ordinary": ("ordinary", 0, 0, 0, .20, False, False),
    "adverse": ("adverse", 0, 0, 0, .20, False, False),
    "initial_delay": ("adverse", 1, 0, 0, .20, False, False),
    "add_delay": ("adverse", 0, 0, 0, .20, False, False),
    "all_buy_delay": ("adverse", 1, 0, 0, .20, False, False),
    "sale_delay": ("adverse", 0, 1, 0, .20, False, False),
    "extra_spread": ("adverse", 0, 0, 2, .20, False, False),
    "thin": ("adverse", 0, 0, 0, .05, False, False),
    "missing_exit": ("adverse", 0, 0, 0, .20, True, False),
    "writeoff": ("adverse", 0, 0, 0, .20, False, True),
}


@dataclass(frozen=True)
class Event:
    bar: int
    side: int
    origin: int
    confirmation: int | None = None
    theta: float | None = None
    dominance: str | None = None


@dataclass(frozen=True)
class Action:
    index: str
    date: str
    bar: int
    side: int
    episode: int
    j: int
    symbol: str
    contract: str
    lot: int
    limit: float
    reserve: int
    cost: int
    atr: float
    beta: float | None
    stop: float | None
    policy: str
    multiple: int
    horizon: int
    source: str
    decision_minute: int
    buy_from: int
    buy_through: int
    vintage: str = "DETERMINISTIC"
    tariff: str = "NORMALIZED_M"
    data_tier: str = "M"


@dataclass(frozen=True)
class Outcome:
    reason: str
    decision: int | None = None
    filled: int | None = None
    sold: int | None = None
    buy: float | None = None
    sell: float | None = None
    net: int = 0
    trigger_net: int | None = None
    cancel_at: int | None = None


@lru_cache(maxsize=1)
def books():
    return A.run37.books()


def cache(t, name):
    return vars(t).setdefault("cache40", {}).setdefault(name, {})


def source_events(t, source):
    memo = cache(t, "source")
    if source not in memo:
        if source == "ACTIVE":
            memo[source] = tuple(Event(int(i), int(d), int(i)) for i, d
                                 in plans23.trend_events(t, .60).items())
        elif source == "H3":
            memo[source] = tuple(Event(int(i), int(d), int(i)) for i, d
                                 in plans23.G.cusum(t, 3, .25).items())
        else:
            setting = P.F.settings(A.B)
            with P.scope(t, setting, A.B):
                plans = A.raw(t, "B", setting)
            memo["B_PLANS"] = plans
            memo[source] = tuple(Event(int(i), int(p["d"]), int(i)) for i, p in plans.items())
    return memo[source]


def choose(t, i, side, contract, source):
    if contract == "ORIGINAL_OTM":
        if source == "B_EVENTS":
            source_events(t, source)
            plan = cache(t, "source")["B_PLANS"].get(i)
        else:
            plan = plans23.plan(t, i, side, source, "LEASE")
        if plan is None:
            return None
        picked = plan if "j" in plan and plan["d"] == side else E.G.pick(t, i, plan, "ORIGINAL", 2500, 30000)
        return None if picked is None else int(picked["j"])
    candidates = np.flatnonzero(t.kinds == side)
    if contract in ("ITM1", "ITM2"):
        step = R.L4.spec_of(t).step * int(contract[-1])
        candidates = candidates[side * (t.close[i] - t.strikes[candidates]) >= step]
    return int(min(candidates, key=lambda j: (abs(t.strikes[j] - t.close[i]), int(j)))) if len(candidates) else None


def market(t, i, side, contract, source):
    memo = cache(t, "market")
    key = (i, side, contract, source if contract == "ORIGINAL_OTM" else "")
    if key not in memo:
        memo[key] = market_uncached(t, i, side, contract, source)
    return memo[key]


def market_uncached(t, i, side, contract, source):
    if not np.isfinite(t.close[i]):
        return "MISSING_INDEX", None
    j = choose(t, i, side, contract, source)
    if j is None:
        return "MISSING_STRIKE", None
    sp = R.L4.spec_of(t)
    row = t.q[i, j]
    if not np.isfinite(row).all() or row[3] <= 0:
        return "MISSING_OPTION", None
    if int(row[4] * .2) < sp.lot:
        return "CURRENT_CAPACITY", None
    ask, bid = R.L4.ask_of(row[3]), R.L4.bid_of(row[3])
    limit = R.L4.E.down(ask * 1.01)
    reserve = A.old_risk.reserve(sp, limit, 1)
    if not 0 < bid <= ask <= limit or reserve > CAP:
        return "TICKET_OR_SPREAD", None
    cost = L.gross(sp, ask) - L.gross(sp, bid) + L.fee(sp, ask, True) + L.fee(sp, bid, False)
    beta = A.sensitivity(t, i, j, side) if i >= 20 and t.minute[i] - t.minute[i - 20] == 20 else None
    return "KNOWN", (j, limit, reserve, cost, beta)


def bind(t, event, contract="ITM1", policy="INDEX_NOISE", multiple=6, source="ACTIVE",
         horizon=20, vintage="DETERMINISTIC"):
    i, side = event.bar, event.side
    minute = int(t.minute[i])
    if minute >= FLAT or i >= t.n - 1:
        return "AFTER_ENTRY_DEADLINE", None
    atr = A.atr20(t, i)
    if atr is None:
        return "MISSING_ATR", None
    reason, row = market(t, i, side, contract, source)
    if row is None:
        return reason, None
    j, limit, reserve, cost, beta = row
    stop = None
    if policy == "EPISODE_DAMAGE":
        column = 2 if side == 1 else 1
        path = side * t.x[i - 2:i + 1, column]
        if not np.isfinite(path).all():
            return "MISSING_DAMAGE", None
        stop = side * (float(min(path)) - .25 * atr)
        if side * (t.close[i] - stop) <= 0:
            return "PASSED_DAMAGE", None
    return "BOUND", Action(t.und, t.day, i, side, event.origin, j, t.symbols[j], contract,
                           R.L4.spec_of(t).lot, limit, reserve, cost, atr, beta, stop,
                           policy, multiple, horizon, source, minute, minute, minute + 1, vintage)


def episode_thresholds(t, i, k, use_cost):
    sigma = A.noise20(t, i)
    if sigma is None:
        return None
    noise = k * sigma * math.sqrt(3)
    out = {}
    for side in (1, -1):
        _, row = market(t, i, side, "ITM1", "EVENT")
        if row is None or row[-1] is None:
            if use_cost:
                return None
            out[side] = (noise, "NOISE")
            continue
        _, _, _, cost, beta = row
        economic = 3 * (cost / 100) / (beta * R.L4.spec_of(t).lot)
        out[side] = (max(noise, economic), "COST" if economic > noise else "NOISE") if use_cost else (noise, "NOISE")
    return out


def event_episodes(t, k, use_cost=True, stop_at=None):
    change, continuation, flags = [], [], Counter()
    confirm = direction = start = None
    state = {}
    extreme = 0.
    resumed = False
    closing = t.n if stop_at is None else stop_at
    for i in range(21, closing):
        minute = int(t.minute[i])
        if not 780 <= minute < 900:
            continue
        price = float(t.close[i])
        if not np.isfinite(price) or t.minute[i] - t.minute[i - 1] != 1:
            start = None
            flags["GAP"] += 1
            continue
        if start is None or minute - int(t.minute[start]) >= 20:
            if start is not None:
                flags["EXPIRED"] += 1
            start, direction, confirm, resumed = i, None, None, False
            state = episode_thresholds(t, i, k, use_cost)
            if state is None:
                flags["THRESHOLD_UNAVAILABLE"] += 1
                start = None
                continue
            high = low = price
            continue
        if direction is None:
            next_side = 1 if price - low >= state[1][0] else -1 if high - price >= state[-1][0] else None
            high, low = max(high, price), min(low, price)
        else:
            extreme = max(extreme, direction * price)
            next_side = -direction if extreme - direction * price >= state[-direction][0] else None
        if next_side is not None:
            theta, dominance = state[next_side]
            change.append(Event(i, next_side, start, i, theta, dominance))
            flags[f"CONFIRMED_{dominance}"] += 1
            direction, confirm, extreme, resumed = next_side, i, next_side * price, False
            start = i
            state = episode_thresholds(t, i, k, use_cost)
            if state is None:
                start = None
                flags["POST_CONFIRM_THRESHOLD_UNAVAILABLE"] += 1
            # Continuation uses the triggering threshold of this confirmation.
            confirm_theta = theta
        elif confirm is not None and not resumed and direction * (price - t.close[confirm]) >= confirm_theta:
            continuation.append(Event(i, direction, start, confirm, confirm_theta, change[-1].dominance))
            resumed = True
    return tuple(change), tuple(continuation), flags


def event_set(t, k=2, use_cost=True, kind="CONFIRMED_CHANGE"):
    memo = cache(t, "episodes")
    if (k, use_cost) not in memo:
        memo[k, use_cost] = event_episodes(t, k, use_cost)
    return memo[k, use_cost][kind == "OVERSHOOT_RESUMPTION"]


def random_side(t, event):
    payload = f"round40-side|{t.und}|{t.day}|{event.bar}".encode()
    return replace(event, side=1 if sha256(payload).digest()[0] < 128 else -1)


def execution(t, k, j, side, name, origin=None):
    sp = R.L4.spec_of(t)
    scenario, _, _, extra, share, missing, writeoff = ARMS[name]
    if side == "SELL" and (writeoff or (missing and k == origin + 1)):
        return None
    if not k or t.minute[k] - t.minute[k - 1] != 1:
        return None
    # Completed prior-bar volume is a fixed liquidity proxy for the arrival.
    raw, volume = t.q[k, j, 0], t.q[k - 1, j, 4]
    if not np.isfinite(raw) or raw <= 0 or not np.isfinite(volume) or int(volume * share) < sp.lot:
        return None
    half = R.L4.E.half(float(raw))
    slip = half * (1 if scenario == "ordinary" else 2 + extra)
    if scenario != "ordinary":
        slip += max(.05, raw * .01)
    result = R.L4.E.up(raw + slip) if side == "BUY" else R.L4.E.down(raw - slip)
    return result if result > 0 else None


def exit_signal(t, action, k, entry, price, debit, reserve):
    minute = int(t.minute[k])
    if minute >= FLAT:
        return "FLAT", None
    side, j = action.side, action.j
    adverse = t.x[k, 2 if side == 1 else 1]
    anchor = t.x[entry, 0]
    if action.policy == "NET_PREMIUM":
        low = t.q[k, j, 2]
        stop = np.isfinite(low) and R.L4.bid_of(low) <= .65 * price
    elif action.policy == "INDEX_BARRIER":
        stop = side * (t.close[k] - anchor) <= -action.atr
    else:
        boundary = action.stop if action.stop is not None else anchor - side * action.atr
        stop = side * (adverse - boundary) <= 0
    if stop:
        return "LOSS", None
    close = t.q[k, j, 3]
    sp = R.L4.spec_of(t)
    bid = R.L4.bid_of(close) if np.isfinite(close) and close > 0 else None
    net = L.gross(sp, bid) - L.fee(sp, bid, False) - debit if bid is not None else None
    if action.policy == "INDEX_BARRIER":
        target = side * (t.close[k] - anchor) >= 2 * action.atr
    else:
        threshold = reserve / 2 if action.policy == "NET_PREMIUM" else action.multiple * action.cost
        target = net is not None and net >= threshold
    if target:
        return "TARGET", net
    age = minute - int(t.minute[entry]) + 1
    return ("TIME", net) if age >= action.horizon else (None, net)


def evaluate(t, action, arm):
    _, delay, sale_delay, _, _, _, _ = ARMS[arm]
    sp = R.L4.spec_of(t)
    i, j = action.bar, action.j
    entry, price, final = None, None, min(i + 2, t.n - 1)
    for k in range(i + 1, t.n):
        arrival = int(t.minute[k]) - 1
        if arrival > action.buy_through or arrival >= FLAT:
            break
        final = k
        if arrival < action.buy_from + delay:
            continue
        anchor = t.x[k, 0]
        if not np.isfinite(anchor):
            continue
        if action.stop is not None and action.side * (anchor - action.stop) <= 0:
            break
        quote = execution(t, k, j, "BUY", arm)
        if quote is not None and quote <= action.limit:
            entry, price = k, quote
            break
    if entry is None:
        return Outcome("NONFILL", cancel_at=final)
    debit = L.gross(sp, price) + L.fee(sp, price, True)
    reserve = A.old_risk.reserve(sp, price, 1)
    for k in range(entry, t.n):
        reason, mark = exit_signal(t, action, k, entry, price, debit, reserve)
        if reason is None:
            continue
        for sell in range(k + 1, t.n):
            arrival = int(t.minute[sell]) - 1
            if arrival > FLAT:
                break
            if arrival < int(t.minute[k]) + sale_delay:
                continue
            quote = execution(t, sell, j, "SELL", arm, k)
            if quote is not None:
                net = L.gross(sp, quote) - L.fee(sp, quote, False) - debit
                return Outcome(reason, k, entry, sell, price, quote, net, mark)
        return Outcome("UNRESOLVED", k, entry, None, price, None, -debit, mark)
    return Outcome("UNRESOLVED", None, entry, None, price, None, -debit)
