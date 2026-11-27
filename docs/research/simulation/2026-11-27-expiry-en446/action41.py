"""Causal option binding and lifecycle extensions for the minute research lane."""
from dataclasses import dataclass, replace

import numpy as np

from common41 import A, F
from core40 import L, R

C = F.C


@dataclass(frozen=True)
class Action(C.Action):
    flat: int = C.FLAT
    take_profit: bool = True
    exit_mode: str = "FIXED"
    frozen_entry: int | None = None


def extended(action, **changes):
    return Action(**(vars(action) | changes))


def bind(t, event, *, source, contract="ITM1", horizon=20, flat=C.FLAT, take_profit=True,
         policy="EPISODE_DAMAGE", wait=None, exit_mode="FIXED"):
    reason, action = C.bind(t, event, contract, policy, 6, source, horizon)
    if action is None:
        return reason, None
    return reason, extended(action, flat=flat, take_profit=take_profit, exit_mode=exit_mode,
                            buy_through=action.buy_through if wait is None else action.decision_minute + wait - 1)


def outcomes(t, action, arm):
    memo = C.cache(t, "outcomes41")
    key = (action.bar, action.j, action.limit, action.stop, action.policy, action.horizon,
           action.flat, action.take_profit, action.buy_from, action.buy_through,
           action.exit_mode, action.frozen_entry, arm)
    if key not in memo:
        memo[key] = evaluate(t, action, arm)
    return memo[key]


def evaluate(t, action, arm):
    available = t.minute
    j = action.j
    _, delay, sale_delay, _, _, _, _ = C.ARMS[arm]
    sp = R.L4.spec_of(t)
    final = min(action.bar + 1, t.n - 1)
    entry = buy = None
    for k in range(action.bar + 1, t.n):
        arrival = int(available[k]) - 1
        if arrival > action.buy_through or arrival >= action.flat:
            break
        final = k
        if arrival < action.buy_from + delay or (action.frozen_entry is not None and k != action.frozen_entry):
            continue
        anchor = t.x[k, 0]
        if not np.isfinite(anchor):
            continue
        if action.stop is not None and action.side * (anchor - action.stop) <= 0:
            break
        price = C.execution(t, k, j, "BUY", arm)
        if price is not None and price <= action.limit:
            entry, buy = k, price
            break
    if entry is None:
        return C.Outcome("NONFILL", cancel_at=final)
    debit = L.gross(sp, buy) + L.fee(sp, buy, True)
    reserve = A.old_risk.reserve(sp, buy, 1)

    def mark(k):
        raw = t.q[k, j, 3]
        if np.isfinite(raw) and raw > 0:
            bid = R.L4.bid_of(raw)
            return L.gross(sp, bid) - L.fee(sp, bid, False) - debit if bid > 0 else None
        return None

    def sale(decision, reason, trigger):
        deadline = int(available[decision]) + sale_delay
        for k in range(decision + 1, t.n):
            arrival = int(available[k]) - 1
            if arrival > action.flat:
                break
            if arrival < deadline:
                continue
            bid = C.execution(t, k, j, "SELL", arm, decision)
            if bid is not None:
                net = L.gross(sp, bid) - L.fee(sp, bid, False) - debit
                return C.Outcome(reason, decision, entry, k, buy, bid, net, trigger)
        return C.Outcome("UNRESOLVED", decision, entry, None, buy, None, -debit, trigger)

    choices = []
    for k in range(entry, t.n):
        minute = int(available[k])
        if minute >= action.flat:
            reason, trigger = "FLAT", None
        else:
            # The old fixture supports alternative source policies. New policies
            # bind an explicit option-independent safety barrier.
            proxy = replace(action, multiple=10**9) if not action.take_profit else action
            reason, trigger = C.exit_signal(t, proxy, k, entry, buy, debit, reserve)
            if reason == "FLAT" and action.flat > C.FLAT:
                boundary = action.stop
                extreme = t.x[k, 2 if action.side == 1 else 1]
                trigger = mark(k)
                if action.side * (extreme - boundary) <= 0:
                    reason = "LOSS"
                elif action.take_profit and trigger is not None and trigger >= action.multiple * action.cost:
                    reason = "TARGET"
                else:
                    reason = "TIME" if minute - int(available[entry]) + 1 >= action.horizon else None
        if reason is not None:
            terminal = sale(k, reason, trigger)
            choices.append(terminal)
            return max(choices, key=lambda x: (x.net, x.sold is not None, -(x.sold or t.n)))
        if action.exit_mode == "LEGAL_EXIT":
            alternative = sale(k, "ORACLE_EARLY_EXIT", trigger)
            if alternative.sold is not None:
                choices.append(alternative)
    terminal = C.Outcome("UNRESOLVED", None, entry, None, buy, None, -debit)
    choices.append(terminal)
    return max(choices, key=lambda x: x.net)


def sources(t, source):
    if source == "EN437_CENTRAL":
        return tuple(e for e in C.event_set(t) if t.minute[e.bar] <= 885)
    if source == "B":
        return C.source_events(t, "B_EVENTS")
    if source == "ACTIVE":
        return tuple(e for e in C.source_events(t, "ACTIVE") if t.minute[e.bar] <= 885)
    raise ValueError(source)


def futures_atr(t, i):
    if i < 21 or t.minute[i] - t.minute[i-21] != 21:
        return None
    high, low, previous = t.f[i-20:i, 1], t.f[i-20:i, 2], t.f[i-21:i-1, 3]
    tr = np.maximum(high-low, np.maximum(abs(high-previous), abs(low-previous)))
    return float(tr.mean()) if np.isfinite(tr).all() and tr.mean() > 0 else None


def value_episodes(t, lifetime, volume, prefix=None):
    """One excursion population. First qualifying transition per type, same frozen boundary."""
    result = []
    episode = None
    numerator = denominator = 0.
    for i in range(t.n if prefix is None else prefix):
        minute = int(t.minute[i])
        typical = t.f[i, 1:4].mean()
        price, quantity = t.f[i, 3], volume[i]
        if not np.isfinite([typical, quantity]).all() or quantity <= 0:
            episode = None
            continue
        numerator += typical * quantity
        denominator += quantity
        if minute < 780 or minute > 885:
            continue
        if t.minute[i]-t.minute[i-1] != 1:
            episode = None
            continue
        if episode and minute - int(t.minute[episode["origin"]]) > lifetime:
            episode = None
        if episode is None:
            vwap, atr = numerator / denominator, futures_atr(t, i)
            if atr and abs(price-vwap) > atr:
                side = 1 if price > vwap else -1
                episode = dict(origin=i, side=side, anchor=vwap, atr=atr,
                               boundary=vwap+side*atr, count=0, ACCEPTANCE=None, REJECTION=None)
                result.append(episode)
            continue
        side = episode["side"]
        if side * (price-episode["boundary"]) > 0:
            episode["count"] += 1
            if episode["count"] == 2 and episode["ACCEPTANCE"] is None:
                episode["ACCEPTANCE"] = i
        else:
            episode["count"] = 0
            if episode["REJECTION"] is None and side * (price-t.f[i-1, 3]) < 0:
                episode["REJECTION"] = i
    return tuple(result)
