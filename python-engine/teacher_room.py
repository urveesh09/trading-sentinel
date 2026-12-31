"""The roomier NIFTY lock beside the current one (TE_NIFTY_ROOM, 23 Dec 2026).

Moves  how much the option's best bid normally moves in 5 seconds, from the prices since the call.
Twin   the same trade under the lock that is not in use: same buy, same prices, no orders. It is fed
       from the price stream and never touches the real trade. When the real trade was sold by its lock
       the twin watches on until it would have sold too, at the latest at the square-off time.
"""
from __future__ import annotations

from collections import deque
from dataclasses import replace
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Callable, Optional

from teacher_trade import (CLOSED, OPEN, SELL, CallLevels, Quote, TeacherTrade, TradeRules, _d, _price)

STEP, SPAN = timedelta(seconds=5), timedelta(seconds=300)
LOCK_REASONS = ("protected", "crossed_on_raise")          # the real trade was sold by its lock
ROOM, T1, WIDE = "room", "t1", "wide"                     # which lock the twin follows (WIDE: the roomier one as it was
#                                                           before 30 Dec 2026, beside a trade that one of the two rules
#                                                           of that day changes: TE_CLOSE_T1_LOCK, TE_OTHER_DAYS_LOCK).
#                                                           T1 and WIDE start at 80% of the way, as they did then


class Moves:
    """The root mean square 5-second change of the best bid over the last 5 minutes (at most back to
    the call). None with fewer than 6 readings, or when the bid never moved."""

    def __init__(self, since: datetime):
        self.since, self._bids = since, deque()

    def note(self, at: datetime, bid: Optional[Decimal]) -> None:
        if bid is None or (self._bids and at < self._bids[-1][0]):
            return
        self._bids.append((at, bid))
        old = at - SPAN - timedelta(seconds=60)            # prices still queued may be a little behind
        while len(self._bids) > 1 and self._bids[1][0] <= old:
            self._bids.popleft()

    def value(self, at: datetime) -> Optional[Decimal]:
        point, seen, last, i, bids = max(at - SPAN, self.since), [], None, 0, list(self._bids)
        while point <= at:
            while i < len(bids) and bids[i][0] <= point:
                last = bids[i][1]
                i += 1
            if last is not None:
                seen.append(last)
            point += STEP
        if len(seen) <= 5:
            return None
        steps = [(b - a) ** 2 for a, b in zip(seen, seen[1:])]
        move = (sum(steps) / len(steps)).sqrt().quantize(Decimal("0.0001"))
        return move if move > 0 else None


class Twin:
    def __init__(self, kind: str, levels: CallLevels, rules: TradeRules, received_at: datetime, *, expiry,
                 movement: Callable):
        self.kind = kind
        rules = replace(rules, nifty_room="off" if kind == T1 else "on")
        if kind != ROOM:
            rules = replace(rules, nifty_protect_at=rules.protect_at)
        if kind == WIDE:
            rules = replace(rules, close_t1=None, keep_t1=None)
        self.trade = TeacherTrade(levels, rules, received_at, expiry=expiry, underlying="NIFTY")
        self.trade.movement = movement
        self.last_bid: Optional[Decimal] = None
        self.leave_at: Optional[datetime] = None           # the teacher's exit came after the real sale
        self.restarted = False                             # prices were missed while the trader was down
        self.saved: Optional[tuple] = None                 # what is in the database, and since when

    def start(self, price: Decimal, at: datetime, cost: Decimal) -> None:
        self.trade.late_fill(price, at, cost=cost)
        self.last_bid = None

    @property
    def entry_at(self) -> Optional[datetime]:
        return self.trade.entry_at

    @property
    def running(self) -> bool:
        return self.trade.state == OPEN

    @property
    def exit(self) -> Optional[Decimal]:
        return self.trade.exit

    @property
    def locked(self) -> bool:
        return self.trade.stop_reason == "protected" or self.trade.end_reason in LOCK_REASONS

    def on_quote(self, q: Quote, oi: int = 0) -> None:
        if not self.running:
            return
        bid = _price(q.bid)
        self.last_bid = bid or self.last_bid
        if self.leave_at is not None and q.at >= self.leave_at:
            actions = self.trade.teacher_exit()
        else:
            actions = self.trade.on_quote(q, oi)
        if any(a.kind == SELL for a in actions):
            price = bid or _price(q.ltp) or self.last_bid or self.trade.entry
            self.trade.sold(price, q.at)

    def follow(self, real: TeacherTrade, at: datetime) -> None:
        """The real trade ended for a reason both locks share: the twin ends with it."""
        if self.running and real.state == CLOSED and real.end_reason not in LOCK_REASONS:
            self.trade.teacher_exit(real.end_reason or "closed")
            self.trade.sold(real.exit, at)

    def snapshot(self) -> dict:
        return {"trade": self.trade.snapshot(), "last_bid": None if self.last_bid is None else str(self.last_bid),
                "leave_at": None if self.leave_at is None else self.leave_at.isoformat(),
                "restarted": self.restarted}

    def restore(self, snap: dict) -> None:
        self.trade.restore(snap["trade"])
        self.last_bid = None if snap.get("last_bid") is None else _d(snap["last_bid"])
        self.leave_at = None if snap.get("leave_at") is None else datetime.fromisoformat(snap["leave_at"])
        self.restarted = bool(snap.get("restarted")) or self.running
