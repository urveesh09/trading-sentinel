"""Teacher Execution: the SENSEX strategies of the evening check. ALL ON PAPER ONLY.

From 30 Dec 2026 SENSEX trades real money on the option's expiry day only, by teacher_trade's TE_SENSEX_SECOND and
TE_SENSEX_STEPS. MAIN and SHADOW (28 Dec 2026) stay on paper on every day. On expiry days MAIN shows what that day's own rules change,
on the others it is what the live trader would have done; SHADOW shows what the second chance does. The evening check (teacher_daycheck) replays the day's SENSEX calls with each of them:

  * MAIN, second chance: Start_I's first stop, but touching it does not sell. From then on the trade is sold at the
    first of: twice the teacher's distance below the buy (the emergency stop); back at the buy plus costs; 60 minutes
    after the touch.
  * SHADOW: Start_I as it is, so that only the exit is different.

  * NON_EXPIRY, the owner's choice of 30 Dec 2026: only on days that are not a SENSEX expiry. MAIN with two changes,
    so that what differs from MAIN is theirs alone:
      1. no buy when his last SENSEX call that day, bought or not, was the other side (CE after PE, PE after CE);
      2. at the profit at which MAIN's lock would start (80% of the way to T1, at most 20 points) the stop goes to the
         buy plus costs, there is no other lock, and ten minutes later the trade is sold.
    It buys at any price: on 30 Dec 2026 it still left out options whose range ended above 250, a number that did not
    hold up. Tested on days that were all seen before, not proven: 25 trades on new days decide, with these very numbers.
  * NON_EXPIRY_30, the owner's choice of 30 Dec 2026 too: NON_EXPIRY with a longer hold, for the few calls that run far.
    It also leaves out options whose buy range ends above 250; from the same moment it holds for thirty minutes, and the
    stop also keeps a quarter of the best gain. Not proven either (two trades made its recent profit): judged beside NON_EXPIRY, after 25 trades.
  * NON_EXPIRY_BOTH, 30 Dec 2026: NON_EXPIRY_30, and the calls it leaves out are not lost but have to prove themselves first
    (PullbackTrade, with every number of it). His calls are then bought in two classes from one wallet: class 1 as in
    NON_EXPIRY_30; class 2 once the option rose 15 above the price of the call and came back 5 from there. Class 2 asks
    neither the index nor open interest, takes a slot only when it buys, and has one lot, two after the day's first.
    Found on days that were all seen, not proven: judged after 25 buys of class 2 on new days, with these very numbers.

Lots of every call: MAIN, NON_EXPIRY, NON_EXPIRY_30 and class 1 three, SHADOW two; fewer when the day's limit, the money or the offers do not cover them.
The limit counts open trades at their stops (MAIN: at their emergency stops), and no stop stands lower than the limit
allows (hard_day_loss). Everything else (the moment of the buy, the open interest exit, the guardian, the lock, 15:15) is
Start_I's, whatever NIFTY is traded with.

The live trader does not use this file and no order knows about it. MAIN is written here on its own, so the tests can
hold the live trader's rules against it. What was tested, and against what: plans
sx_second_three_hard and sx_start_two_hard, docs/teacher-execution/INHERITANCE.md. NON_EXPIRY and NON_EXPIRY_30:
docs/teacher-execution/SENSEX_NON_EXPIRY.md.
"""
from __future__ import annotations

import re
from dataclasses import fields
from datetime import datetime, time, timedelta
from decimal import Decimal
from typing import Optional

from teacher_trade import (ACTIVE, BUY, BUYING, CLOSED, IST, MOVE_STOP, OPEN, SENSEX_NAME, SET_STOP, WAITING, Action, Quote,
                           TeacherBook, TeacherTrade, TradeRules, _d, _price, sized, to_tick)

MAIN, SHADOW, NON_EXPIRY, NON_EXPIRY_30, NON_EXPIRY_BOTH = ("second_three", "start_i_two", "non_expiry", "non_expiry_30",
                                                             "non_expiry_both")
NAMES = {MAIN: f"{SENSEX_NAME} by its rules of other days", SHADOW: "SENSEX shadow (Start_I)",
         NON_EXPIRY: "Start_I_Sensex_NonExpiry", NON_EXPIRY_30: "Start_I_Sensex_NonExpiry_30",
         NON_EXPIRY_BOTH: "Start_I_Sensex_NonExpiry_Both"}

MAIN_LOTS = 3                                 # at most
EMERGENCY = Decimal(2)                        # times the teacher's distance
WAIT = timedelta(minutes=60)
DEAR = Decimal(250)                           # NON_EXPIRY_30 and _BOTH: an option whose buy range ends above this is class 2
TOP = {NON_EXPIRY: None, NON_EXPIRY_30: DEAR, NON_EXPIRY_BOTH: DEAR}      # (None: any price)
HOLD = {NON_EXPIRY: timedelta(minutes=10),    # sold this long after the lock would have started
        NON_EXPIRY_30: timedelta(minutes=30), NON_EXPIRY_BOTH: timedelta(minutes=30)}
KEEP = {NON_EXPIRY: Decimal(0),               # the share of the best gain the stop keeps meanwhile
        NON_EXPIRY_30: Decimal("0.25"), NON_EXPIRY_BOTH: Decimal("0.25")}
TOO_DEAR, TURNED = "over 250", "right after a call for the other side"
SIDE = re.compile(r"^SENSEX (?:\d+ )?(CE|PE)\b")


class SensexRules(TradeRules):
    """Start_I with a fixed number of lots of every SENSEX call, whatever open interest says: two, and in
    SecondTrader (all the others) three."""

    def always_two(self, underlying: str) -> bool:
        return underlying == "SENSEX" or super().always_two(underlying)


def rules_for(rules: TradeRules) -> TradeRules:
    """rules: Start_I's. The same for all of NAMES; on paper whatever the real trader does with SENSEX."""
    return SensexRules(**{**{f.name: getattr(rules, f.name) for f in fields(TradeRules)}, "hard_day_loss": True,
                          "sensex_second": False, "sensex_steps": False, "sensex_five": False,
                          "sensex_lots": 2, "sensex_paper": True, "sensex_real_from": None, "wallet_part": None})


def emergency(entry: Decimal, teacher_stop: Decimal, tick: Decimal) -> Decimal:
    return max(tick, entry - EMERGENCY * (entry - teacher_stop))


def left_out(name: str, row, calls: list) -> Optional[str]:
    """Why this NON_EXPIRY run does not buy the call (NON_EXPIRY_BOTH: why it is class 2), or None. row: the call as the reader
    has it. calls: every call the reader has of that day so far (Ledger.day_calls), whatever became of it."""
    top = TOP[name]
    if top is not None and row["entry_high"] is not None and _d(row["entry_high"]) > top:
        return TOO_DEAR
    sides = [m[1] for c in calls if c["message_id"] < row["origin_message_id"] and (m := SIDE.match(c["what"]))]
    return TURNED if sides and sides[-1] != row["option_type"] else None


class PullbackTrade(TeacherTrade):
    """A class 2 call. It is not bought when it comes. The price at which it would have been is only noted; from then on:

      * the bid has to rise RISE above it within PROOF;
      * one second later the option's price is the top, and the buy is a limit order: BACK below the top (SLACK above
        that at most), once the last price came that far and THROUGH further, within PULL;
      * a last price at the first stop of the call before that, and nothing is bought. Neither before START.

    Held: the stop is the call's first one, at least NEAR below the buy and at most FAR of it. From ARM of gain it keeps
    KEPT of the best gain. Sold at TARGET above the buy or after LONGEST. No open interest exit and no second chance."""
    START = time(9, 45)
    RISE, PROOF = Decimal(15), timedelta(minutes=15)
    BACK, THROUGH, SLACK, PULL = Decimal(5), Decimal("0.5"), Decimal("0.8"), timedelta(minutes=3)
    NEAR, FAR = Decimal(5), Decimal("0.15")
    ARM, KEPT, TARGET, LONGEST = Decimal(25), Decimal("0.3"), Decimal(60), timedelta(minutes=30)

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.called: Optional[Decimal] = None            # what the call would have cost ...
        self.called_at: Optional[datetime] = None        # ... and when
        self.call_stop: Optional[Decimal] = None         # its first stop then
        self.proved_at: Optional[datetime] = None
        self.top: Optional[Decimal] = None               # the price a second after the proof ...
        self.top_at: Optional[datetime] = None           # ... and when

    def _waiting(self, q: Quote) -> list:
        if self.called is None:
            return self._note_call(q)
        ltp, bid, ask = _price(q.ltp), _price(q.bid), _price(q.ask)
        if ltp is not None and ltp <= self.call_stop:
            return self._cancel("stop_hit_before_entry")
        reason = self.rules.entry_cutoff_reason(q.at, self.expiry)
        if reason:
            return self._cancel(reason)
        if self.top is None:
            if self.proved_at is None:
                if q.at - self.called_at > self.PROOF:
                    return self._cancel("no_rise_of_15")
                if bid is not None and bid >= self.called + self.RISE:
                    self.proved_at = q.at
            elif q.at - self.proved_at >= timedelta(seconds=1) and ltp is not None and bid is not None:
                self.top, self.top_at, self.chased = max(ltp, bid), q.at, False
                self.band_low = self.rules.tick
                self.band_high = to_tick(self.top - self.BACK + self.SLACK, self.rules.tick)
            return []
        if q.at - self.top_at > self.PULL:
            return self._cancel("did_not_come_back_5")
        if ltp is None or ltp > self.top - self.BACK - self.THROUGH or ask is None or ask > self.band_high:
            return []
        self.state = BUYING
        return self._emit(Action(BUY, self.band_high, f"came back from {self.top}"))

    def _note_call(self, q: Quote) -> list:
        """Start_I's own wait for a price inside the call's range, without the buy."""
        acts = super()._waiting(q)
        if self.state != BUYING:
            return acts
        self.history.pop()
        self.state, self.called, self.called_at = WAITING, _price(q.ask), q.at
        self.call_stop = to_tick(self.rules.initial_stop(self.called, self.levels.stop), self.rules.tick)
        return self._cancel("before_9_45") if q.at.astimezone(IST).time() < self.START else []

    def own_stop(self, price: Decimal) -> Decimal:
        """The first stop of a buy at this price, before the day's limit."""
        return to_tick(max(min(self.call_stop, price - self.NEAR), price * (1 - self.FAR)), self.rules.tick)

    def _first_stop(self, price: Decimal, least) -> list:
        self.stop, self.stop_reason = self.own_stop(price), "stop"
        if least is not None:
            least = min(to_tick(_d(least), self.rules.tick, up=True), to_tick(price - self.rules.tick, self.rules.tick))
            if least > self.stop:
                self.stop, self.stop_reason = least, "day_limit_stop"
        return self._emit(Action(SET_STOP, self.stop, self.stop_reason))

    def _open_smarter(self, q: Quote, oi: int) -> list:
        if q.at.astimezone(IST).time() >= self.rules.square_off:
            return self._sell("square_off")
        ltp, bid = _price(q.ltp), _price(q.bid)
        if ltp is None:
            return []
        if ltp <= self.stop:
            return self._sell(self.stop_reason)
        if bid is None:
            return []
        self.peak = max(self.peak, bid)
        while self.targets_hit < len(self.levels.targets) and self.peak >= self.levels.targets[self.targets_hit]:
            self.targets_hit += 1                        # for the reports only
        if bid >= self.entry + self.TARGET:
            return self._sell("rose_60")
        acts, gain = [], self.peak - self.entry
        if gain >= self.ARM:
            keep = to_tick(max(self.floor, self.entry + gain * self.KEPT), self.rules.tick, up=True)
            if min(ltp, bid) <= max(keep, self.stop):
                return self._sell("kept_30")
            if keep > self.stop:
                self.stop, self.stop_reason = keep, "kept_30"
                acts = self._emit(Action(MOVE_STOP, keep, "kept_30"))
        if q.at - self.entry_at >= self.LONGEST:
            return self._sell("thirty_minutes")
        return acts


class TwoClassBook(TeacherBook):
    """The day's book of NON_EXPIRY_BOTH. A call of class 2 waits outside it: it needs a slot only when it buys."""

    def __init__(self, rules: TradeRules):
        super().__init__(rules)
        self.second: set = set()                         # the class 2 calls of the day

    def admit(self, key, contract, levels, received_at, *, expiry, underlying=""):
        if key not in self.second:
            return super().admit(key, contract, levels, received_at, expiry=expiry, underlying=underlying)
        if not self.rules.takes(underlying, received_at.astimezone(IST).date() == expiry):
            return None, "paper_only"
        if self.stopped_for_the_day:
            return None, "day_loss_limit"
        return PullbackTrade(levels, self.rules, received_at, expiry=expiry, underlying=underlying), None

    def take_slot(self, key, contract, trade: PullbackTrade) -> Optional[str]:
        """Class 2 is about to buy: None, and it is in the book, or why it cannot."""
        live = [c for k, (c, t) in self.trades.items() if t.state in ACTIVE and k != key]
        if contract in live:
            return "already_in_this_option"
        if len(live) >= self.rules.max_open:
            return "max_open_trades"
        self.trades[key] = (contract, trade)
        return None


def check(name: str) -> None:
    if name not in NAMES:
        raise ValueError(f"no such SENSEX strategy: {name!r}")


def trader_class(name: str, base: type) -> type:
    """The trader of a replay. All but SHADOW: the day's limit sees the emergency stops, not the first ones."""
    check(name)
    if name == SHADOW:
        return base

    class SecondTrader(base):
        def _even_lots(self, live, q, limit) -> tuple:
            """The most lots of this call before money, offers and the day's limit are asked."""
            return (MAIN_LOTS, "") if live.contract.underlying == "SENSEX" else super()._even_lots(live, q, limit)

        def _worst_day(self, but=None) -> Decimal:
            total = super()._worst_day(but)
            for lv in self.live.values():
                t = lv.trade
                if (lv is not but and lv.day == self.day and lv.held > 0 and t.state != CLOSED
                        and getattr(t, "deepest", None) is not None and t.touched is None
                        and t.stop_reason in ("stop", "stop_raised") and t.deepest < t.stop):
                    total += min(Decimal(0), self._net_at(lv, t.deepest)) - min(Decimal(0), self._net_at(lv, t.stop))
            return total

        def _lots_in_day_limit(self, live, q, qty, limit) -> int:
            if live.contract.underlying != "SENSEX":
                return super()._lots_in_day_limit(live, q, qty, limit)
            lot = live.contract.lot_size
            for lots in range(qty // lot, 1, -1):
                price = (sized(q, lots * lot).ask if q is not None else None) or limit
                if self._least_stop(live, price, lots * lot) <= emergency(price, live.levels.stop, self.rules.tick):
                    return lots
            return super()._lots_in_day_limit(live, q, lot, limit)      # one lot: as the trader itself decides

    if name == MAIN:
        return SecondTrader

    class NonExpiryTrader(SecondTrader):
        async def new_call(self, call_id, received, age, repeat) -> None:
            row = self.ledger.call(call_id)
            if row is not None and row["underlying"] == "SENSEX":
                why = left_out(name, row, self.ledger.day_calls(self.day))
                if why:
                    self.store.note_call(self.mode, call_id, why)
                    return
            await super().new_call(call_id, received, age, repeat)

    if name != NON_EXPIRY_BOTH:
        return NonExpiryTrader

    def second(live) -> bool:
        return isinstance(live.trade, PullbackTrade)

    class BothTrader(SecondTrader):
        def ensure_day(self, today) -> None:
            new = self.day != today
            super().ensure_day(today)
            if new:
                book = TwoClassBook(self.rules)
                book.__dict__.update(vars(self.book))
                self.book = book

        async def new_call(self, call_id, received, age, repeat) -> None:
            row = self.ledger.call(call_id)
            if (row is not None and row["underlying"] == "SENSEX" and self.book is not None
                    and left_out(name, row, self.ledger.day_calls(self.day))):
                self.book.second.add(call_id)
            await super().new_call(call_id, received, age, repeat)

        async def _replace_with_fresh(self, call_id, contract, levels, received) -> bool:
            """Each class waits by itself: no call takes the place of one of the other class."""
            waiting = next((lv for lv in self.live.values() if lv.trade.state in ACTIVE
                            and lv.contract.tradingsymbol == contract.tradingsymbol), None)
            if call_id in self.book.second or waiting is not None and second(waiting):
                return False
            return await super()._replace_with_fresh(call_id, contract, levels, received)

        def oi_signal(self, live, at) -> int:
            """Class 2 is bought on its proof: neither open interest nor the index is asked (as if it favoured the call)."""
            return 1 if second(live) else super().oi_signal(live, at)

        async def _buy(self, live, a, q) -> None:
            if not second(live):
                return await super()._buy(live, a, q)
            why = self.book.take_slot(live.call_id, live.contract.tradingsymbol, live.trade)
            if why:
                return await self._give_up(live, why)
            await super()._buy(live, a, q)
            if not live.bought_qty:
                self.book.trades.pop(live.call_id, None)               # (nothing bought: the slot is free again)

        def _even_lots(self, live, q, limit) -> tuple:
            if not second(live):
                return super()._even_lots(live, q, limit)
            earlier = any(second(lv) and lv.bought_qty and lv.day == self.day for lv in self.live.values() if lv is not live)
            return (2, "") if earlier else (1, "1 lot: the first of class 2 today")

        def _lots_in_day_limit(self, live, q, qty, limit) -> int:
            if not second(live):
                return super()._lots_in_day_limit(live, q, qty, limit)
            lot = live.contract.lot_size
            for lots in range(qty // lot, 0, -1):
                price = (sized(q, lots * lot).ask if q is not None else None) or limit
                if self._least_stop(live, price, lots * lot) <= live.trade.own_stop(price):
                    return lots
            return 0

    return BothTrader


def trade_class(name: str, base: type = TeacherTrade) -> type:
    """MAIN: a trade with the second chance on SENSEX options. SHADOW: Start_I's own. The NON_EXPIRY
    runs: MAIN's, held above the buy for HOLD in place of the lock (NON_EXPIRY_BOTH: its class 1; class 2 is PullbackTrade)."""
    check(name)
    if name == SHADOW:
        return base

    class SecondTrade(base):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.touched: Optional[datetime] = None          # when the first stop was touched
            self.deepest: Optional[Decimal] = None           # the emergency stop

        def _first_stop(self, price: Decimal, least) -> list:
            if self.guardian:
                self.deepest = max(emergency(price, self.levels.stop, self.rules.tick), least or Decimal(0))
            return super()._first_stop(price, least)

        def _open_smarter(self, q: Quote, oi: int) -> list:
            ltp = _price(q.ltp)
            if not self.guardian or ltp is None or q.at.astimezone(IST).time() >= self.rules.square_off:
                return super()._open_smarter(q, oi)
            r, e, bid = self.rules, self.entry, _price(q.bid)
            if self.touched is None:
                if ltp <= self.stop and self.stop_reason in ("stop", "stop_raised"):
                    self.touched = q.at
                    self.stop, self.stop_reason = min(self.stop, self.deepest), "emergency"
                    return self._sell("emergency") if ltp <= self.stop else []
            elif bid is not None and bid >= e + max(r.floor_min, self.cost + r.tick):
                return self._sell("second_back")
            elif q.at - self.touched >= WAIT:
                return self._sell("second_late")
            return super()._open_smarter(q, oi)

    if name == MAIN:
        return SecondTrade

    class HeldTrade(SecondTrade):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.held_since: Optional[datetime] = None       # when the lock would have started
            if self.guardian:
                self.hold_at, self.hold_arm = self.lock_at, self.guard_arm
                self.lock_at = self.guard_arm = Decimal(10**6)         # (no lock of its own)

        def _open_smarter(self, q: Quote, oi: int) -> list:
            acts = super()._open_smarter(q, oi)              # the stops, the second chance, open interest, 15:15
            ltp, bid = _price(q.ltp), _price(q.bid)
            if acts or not self.guardian or self.state != OPEN or ltp is None or bid is None:
                return acts
            if self.held_since is None:
                gain = self.peak - self.entry
                if (gain < min((self.levels.targets[0] - self.entry) * self.hold_at, self.hold_arm)
                        or self.peak <= self.floor):
                    return []
                self.held_since = q.at
            elif q.at - self.held_since >= HOLD[name]:
                return self._sell("hold_over")
            return self._keep(ltp, bid)

        def _keep(self, ltp: Decimal, bid: Decimal) -> list:
            """The stop at the buy plus costs, or at this run's share of the best gain when that is more. It never falls."""
            level = max(self.floor, self.entry + (self.peak - self.entry) * KEEP[name])
            stop = to_tick(level, self.rules.tick, up=True)
            if stop <= self.stop:
                return []
            if min(ltp, bid) <= stop:
                return self._sell("crossed_on_raise")
            self.stop, self.stop_reason = stop, "hold_floor"
            return self._emit(Action(MOVE_STOP, stop, "hold_floor"))

    return HeldTrade
