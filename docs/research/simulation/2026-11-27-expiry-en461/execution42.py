"""Separate completed-bar decision clocks from the hard execution arrival boundary."""
from dataclasses import dataclass, replace

import numpy as np

from common42 import R
from action41 import C

ARRIVAL_CUTOFF = 15 * 60 + 14


@dataclass(frozen=True)
class Clock:
    reserve: int = 0
    last_sale_arrival: int = ARRIVAL_CUTOFF

    @property
    def liquidation(self):
        return self.last_sale_arrival - self.reserve

    @property
    def last_buy_arrival(self):
        return self.liquidation - 1

    @staticmethod
    def arrival(t, k):
        return int(t.minute[k]) - 1

    @staticmethod
    def available(t, k):
        return int(t.minute[k])


def action_for(action, reserve):
    clock = Clock(reserve)
    return replace(action, flat=clock.liquidation,
                   buy_through=min(action.buy_through, clock.last_buy_arrival))


def execution(t, k, j, side, arm, origin=None, lots=1, missing_all=False):
    if side == "SELL" and missing_all:
        return None
    if k < 1:
        return None
    share = C.ARMS[arm][4]
    volume = t.q[k - 1, j, 4]
    if not np.isfinite(volume) or int(volume * share) < R.L4.spec_of(t).lot * lots:
        return None
    return C.execution(t, k, j, side, arm, origin)


def economics(t, price, buying, lots=1):
    spec = R.L4.spec_of(t)
    gross = C.L.paise(spec.lot * lots * price)
    fee = C.L.paise(round(spec.order + spec.lot * lots * price * (spec.buy_rate if buying else spec.sell_rate), 2))
    return gross, fee


def evaluate(t, action, arm, *, lots=1, missing_all=False):
    clock = Clock(ARRIVAL_CUTOFF - action.flat)
    memo = C.cache(t, "round42_outcomes")
    key = (action, arm, lots, missing_all)
    if key not in memo:
        memo[key] = lifecycle(t, action, arm, clock, lots, missing_all)
    return memo[key]


def lifecycle(t, a, arm, clock, lots, missing_all):
    """Next bar open is the first eligible fill; close and extremes arrive one minute later."""
    _, buy_delay, sell_delay, _, _, missing_first, _ = C.ARMS[arm]
    last = min(a.bar + 1, t.n - 1)
    entry = None
    for k in range(a.bar + 1, t.n):
        arrival = clock.arrival(t, k)
        if arrival > min(a.buy_through, clock.last_buy_arrival):
            break
        last = k
        if arrival < a.buy_from + buy_delay or (a.frozen_entry is not None and k != a.frozen_entry):
            continue
        anchor = t.x[k, 0]
        if not np.isfinite(anchor):
            continue
        if a.stop is not None and a.side * (anchor - a.stop) <= 0:
            break
        buy = execution(t, k, a.j, "BUY", arm, lots=lots)
        if buy is not None and buy <= a.limit:
            entry = k
            break
    if entry is None:
        return C.Outcome("NONFILL", cancel_at=last)
    gross, fee = economics(t, buy, True, lots)
    paid = gross + fee

    for decision in range(entry, t.n):
        m = clock.available(t, decision)
        raw = t.q[decision, a.j, 3]
        bid = R.L4.bid_of(raw) if np.isfinite(raw) and raw > 0 else None
        mark = None
        if bid is not None:
            g, f = economics(t, bid, False, lots)
            mark = g - f - paid
        if m >= clock.liquidation:
            reason, mark = "FLAT", None
        elif a.side * (t.x[decision, 2 if a.side == 1 else 1] - a.stop) <= 0:
            reason, mark = "LOSS", None
        elif a.take_profit and mark is not None and mark >= a.multiple * a.cost:
            reason = "TARGET"
        elif m - clock.available(t, entry) + 1 >= a.horizon:
            reason = "TIME"
        else:
            continue
        earliest = m + sell_delay
        for sale in range(decision + 1, t.n):
            arrival = clock.arrival(t, sale)
            if arrival > clock.last_sale_arrival:
                break
            if arrival < earliest or (missing_first and arrival == earliest):
                continue
            price = execution(t, sale, a.j, "SELL", arm, decision, lots, missing_all)
            if price is not None:
                gross, fee = economics(t, price, False, lots)
                return C.Outcome(reason, decision, entry, sale, buy, price, gross-fee-paid, mark)
        return C.Outcome("UNRESOLVED", decision, entry, None, buy, None, -paid, mark)
    return C.Outcome("UNRESOLVED", None, entry, None, buy, None, -paid)
