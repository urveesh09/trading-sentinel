"""One-lot after-cost action labels and real two-leg execution on archived minute data."""
from dataclasses import dataclass
from functools import lru_cache
import math

import numpy as np

import action39 as A
from action39 import E, R


ARMS = ("ordinary", "adverse")
HARD_FLAT = 914
CREDIT = "INDEPENDENT_RESEARCH_NOT_BROKER_CASH"


@dataclass(frozen=True)
class Exit:
    event: str
    decision: int | None
    buy: int | None
    sell: int | None
    net: int
    reserve: int
    buy_price: float | None = None
    sell_price: float | None = None


def paise(price):
    return round(float(price) * 100)


def gross(sp, price):
    return paise(sp.lot * price)


def fee(sp, price, buy):
    return paise(round(sp.order + sp.lot * price * (sp.buy_rate if buy else sp.sell_rate), 2))


def fill(t, i, j, side, arm):
    units, price = E.I.execute(t, i, j, side, arm, 1, {})
    return price if units else None


def buy(t, i, j, limit, arm):
    for k in range(i + 1, min(i + 3, t.n)):
        if int(t.minute[k]) - 1 >= HARD_FLAT:
            break
        price = fill(t, k, j, "BUY", arm)
        if price is not None and price <= limit:
            return k, price
    return None, None


def sell(t, decision, j, arm):
    for i in range(decision + 1, t.n):
        if int(t.minute[i]) - 1 > HARD_FLAT:
            break
        price = fill(t, i, j, "SELL", arm)
        if price is not None:
            return i, price
    return None, None


def policy_exit(t, i0, j, action, arm, target_r=None, horizon=None):
    sp = R.L4.spec_of(t)
    i, price = buy(t, i0, j, action["order_limit"], arm)
    if i is None:
        return Exit("NONFILL", None, None, None, 0, action["one_lot_reserve_paise"])
    debit = gross(sp, price) + fee(sp, price, True)
    reserve = A.old_risk.reserve(sp, price, 1)
    anchor = t.x[i, 0]
    entry_minute = int(t.minute[i]) - 1
    horizon = horizon or action["horizon"]
    policy = action["exit_policy"]
    for k in range(i, t.n):
        minute = int(t.minute[k])
        reason = None
        cap = minute >= HARD_FLAT
        move = action["side"] * (t.close[k] - anchor)
        if not cap:
            if policy == "NET_PREMIUM":
                low = t.q[k, j, 2]
                if np.isfinite(low) and R.L4.bid_of(float(low)) <= .65 * price:
                    reason = "LOSS"
            elif move <= -action["atr"]:
                reason = "LOSS"
            if reason is None and policy == "INDEX_BARRIER" and move >= 2 * action["atr"]:
                reason = "TARGET"
            if reason is None and target_r is not None:
                mark = t.q[k, j, 3]
                if np.isfinite(mark) and mark > 0:
                    bid = R.L4.bid_of(float(mark))
                    if gross(sp, bid) - fee(sp, bid, False) - debit >= target_r * reserve:
                        reason = "TARGET"
        if reason is None and (cap or minute - entry_minute >= horizon):
            reason = "TIME"
        if reason is not None:
            when, quote = sell(t, k, j, arm)
            if when is not None:
                net = gross(sp, quote) - fee(sp, quote, False) - debit
                return Exit(reason, k, i, when, net, reserve, price, quote)
            return Exit("UNRESOLVED", k, i, None, -debit, reserve, price)
    return Exit("UNRESOLVED", None, i, None, -debit, reserve, price)


def features(t, i, j, action):
    a = t.close[i]
    f = t.f[:, 3]
    atr = action.get("atr")
    sigma = A.noise20(t, i)
    if atr is None or sigma is None or i < 30:
        return None
    paths = np.asarray([t.close[i - 30:i + 1], f[i - 30:i + 1]])
    if not np.isfinite(paths).all():
        return None
    sp = R.L4.spec_of(t)
    px = float(t.q[i, j, 3])
    spread = R.L4.ask_of(px) - R.L4.bid_of(px)
    costs = (spread * sp.lot * 100 + fee(sp, px, False) + fee(sp, px, True)) / 100
    s = action["side"]
    strike = float(t.strikes[j])
    diffs = np.diff(paths[0])
    beta = action.get("sensitivity")
    minute = int(t.minute[i])
    return (float((HARD_FLAT - minute) / 135), float(s * (a - strike) / sp.step),
            float(beta or 0), float(beta is None), float(costs / max(1, px * sp.lot)),
            float(s * (a - t.close[i - 3]) / sigma), float(s * (a - t.close[i - 15]) / sigma),
            float(s * (f[i] - f[i - 5]) / sigma), float(s * (a - paths[0].mean()) / atr),
            float(np.mean(diffs[-5:] ** 2)), float(np.mean(diffs[-15:] ** 2)),
            float(np.mean(diffs ** 2)), float(px / sp.step))


def pair_contract(t, i, form):
    sp = R.L4.spec_of(t)
    out = []
    for direction in (1, -1):
        choice = [j for j, side in enumerate(t.kinds) if side == direction and
                  (form != "OTM1_STRANGLE" or direction * (t.strikes[j] - t.close[i]) >= sp.step)]
        if not choice:
            return None
        j = min(choice, key=lambda j: (abs(t.strikes[j] - t.close[i]), j))
        p = t.q[i, j]
        if not np.isfinite(p).all() or p[3] <= 0 or .2 * p[4] < sp.lot:
            return None
        limit = R.L4.E.down(R.L4.ask_of(float(p[3])) * 1.01)
        if limit < R.L4.ask_of(float(p[3])):
            return None
        out.append((j, limit, A.old_risk.reserve(sp, limit, 1)))
    if form == "ATM_STRADDLE" and t.strikes[out[0][0]] != t.strikes[out[1][0]]:
        return None
    if sum(x[2] for x in out) > 1_000_000:
        return None
    return tuple(out)


def pair_exit(t, i, legs, arm):
    sp = R.L4.spec_of(t)
    funded = [(j, k, px) for j, limit, _ in legs for k, px in (buy(t, i, j, limit, arm),) if k is not None]
    reserve = sum(x[2] for x in legs)
    if not funded:
        return dict(event="NONFILL", net=0, reserve=reserve, orders=[], legging=False, unresolved=0)
    debits = sum(gross(sp, px) + fee(sp, px, True) for j, k, px in funded)
    net = -debits
    start = max(k for j, k, px in funded)
    closing = min(i + 2, t.n - 1)
    reason = "UNBALANCED"
    if len(funded) == 2:
        for k in range(start, t.n):
            closing = k
            close = [t.q[k, j, 3] for j, _, _ in funded]
            quotes = [R.L4.bid_of(float(px)) if np.isfinite(px) and px > 0 else None for px in close]
            estimated = None if None in quotes else net + sum(gross(sp, z) - fee(sp, z, False) for z in quotes)
            if t.minute[k] >= HARD_FLAT:
                reason = "TIME"
                break
            if estimated is not None and estimated <= -.25 * reserve:
                reason = "LOSS"
                break
            if estimated is not None and estimated >= .20 * reserve:
                reason = "TARGET"
                break
            if t.minute[k] - t.minute[start] + 1 >= 20:
                reason = "TIME"
                break
    orders = [("BUY", int(j), int(k), float(px)) for j, k, px in funded]
    unresolved = 0
    for j, _, _ in funded:
        when, quote = sell(t, closing, j, arm)
        if when is None:
            unresolved += 1
        else:
            net += gross(sp, quote) - fee(sp, quote, False)
            orders.append(("SELL", int(j), int(when), float(quote)))
    return dict(event=reason if not unresolved else "UNRESOLVED", net=net, reserve=reserve,
                orders=orders, legging=len(funded) != 2, unresolved=unresolved)


def shock_bins(t):
    state = vars(t).get("shock39")
    if state is not None:
        return state
    x, f = t.close, t.f[:, 3]
    flags = np.zeros(t.n, dtype=int)
    for i in range(21, t.n):
        sigma = A.noise20(t, i)
        if sigma is None or not np.isfinite([x[i], f[i], f[i - 1]]).all():
            continue
        delta, fd = x[i] - x[i - 1], f[i] - f[i - 1]
        if abs(delta) >= 2 * sigma and abs(fd) >= 2 * sigma and delta * fd > 0:
            flags[i] = 1 if delta > 0 else -1
    memories = {}
    for width in (1, 5, 20):
        memory = np.zeros((t.n, 2))
        decay = math.exp(-1 / width)
        for i in range(t.n):
            for k, side in enumerate((1, -1)):
                memory[i, k] = (memory[i - 1, k] * decay if i else 0) + (flags[i] == side)
        memories[width] = memory
    state = flags, memories
    t.shock39 = state
    return state
