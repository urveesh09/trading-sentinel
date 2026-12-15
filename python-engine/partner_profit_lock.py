"""[PX01] The profit lock: one SELL message when an option the partner holds has risen and given part of it back.

Owner, Dec 15 2026: the partner's entries were often fine and the exits were not. A trade that rose and was held
until it fell to its stop bleeds, so Sentinel should say "sell" once the trade has had its run. Messages only.

The rule (frozen before its holdout): once the option's bid has been at least ``ARM`` (8%) above the partner's
average buy price, SELL is told when the bid falls back to the peak minus ``GIVE`` (30%) of the rise from the buy.
Told once per trade. The peak is the best bid seen since the buy (the watch looks every PARTNER_WATCH_POLL_SEC).

Evidence (scratchpad sx_bt.py, Dec 15): the partner's own 555 trades of Nov 16-Dec 15, each option's bid every
second from the tick recorder, the rule looking every 5 s and the partner selling 15 s after the message at the bid,
charges included; the partner's own exit kept when it came first.
- Frozen on Nov 16-Dec 3 (330 trades): +Rs 11,199 as traded. Holdout Dec 9-14 (149 trades): +Rs 18,608, better on
  3 of 4 days (looking every 20 s: 4 of 4). Dec 15: -Rs 19,583 would have been about -Rs 8,800.
- All 13 days: +Rs 40,618 as traded (+Rs 21,506 at one lot), better on 9 of 13 days. Its cost is a strong trend day
  (Nov 30: -Rs 50,356, a 12-lot winner cut early).
- One day's trades and four holdout days: a small sample; the forward record decides (``evidence`` in the outbox).
"""
from dataclasses import dataclass
from typing import Optional

ARM = 0.08          # the bid must first reach the buy price x 1.08
GIVE = 0.30         # then SELL once 30% of the rise from the buy is given back


@dataclass
class Lock:
    """One trade's lock: the best bid since the buy, and whether its SELL was told."""
    peak: float
    told: bool = False


def update(lock: Optional[Lock], bid: Optional[float]) -> Optional[Lock]:
    """The lock after one look at the bid (a missing or zero bid changes nothing)."""
    if bid is None or bid <= 0:
        return lock
    if lock is None:
        return Lock(peak=float(bid))
    if bid > lock.peak:
        lock.peak = float(bid)
    return lock


def armed(lock: Optional[Lock], entry: Optional[float]) -> bool:
    return bool(lock is not None and entry and entry > 0 and lock.peak >= entry * (1 + ARM))


def sell_line(entry: float, peak: float) -> float:
    """The bid at which the lock tells SELL."""
    return peak - GIVE * (peak - entry)


def due(lock: Optional[Lock], entry: Optional[float], bid: Optional[float]) -> bool:
    """SELL is due now: armed, not told yet, and the bid at or under the sell line."""
    if lock is None or lock.told or bid is None or bid <= 0 or not armed(lock, entry):
        return False
    return bid <= sell_line(entry, lock.peak)


def _rs(value: float) -> str:
    sign = "−" if value < 0 else "+"
    return f"{sign}₹{abs(value):,.0f}"


def _px(value: float) -> str:
    return f"₹{value:,.2f}".rstrip("0").rstrip(".")


def text(option: str, qty: int, entry: float, peak: float, bid: float, net: Optional[float]) -> str:
    """The message: the action first, then the numbers and the record behind it (two lines)."""
    rise = (peak - entry) / entry * 100
    keep = f" Selling now keeps about {_rs(net)} with charges." if net is not None else ""
    return (f"🔔 Sell now: {option} rose to {_px(peak)} (+{rise:.0f}% on your {_px(entry)}) and has given back "
            f"{GIVE:.0%} of the rise: bid {_px(bid)} on {qty}.{keep}\n"
            f"📊 Sentinel's profit lock: on your trades from 16 Nov to 15 Dec, selling at this point beat what "
            f"you did next on 9 of 13 days; on a strong trend day it can cut a winner. Your call.")
