"""Teacher Execution: the SENSEX strategies of the evening check. ALL ON PAPER ONLY.

From 30 Dec 2026 SENSEX trades real money on the option's expiry day only, by teacher_trade's TE_SENSEX_SECOND: MAIN
with a later profit lock. MAIN and SHADOW (28 Dec 2026) stay on paper on every day. On expiry days MAIN shows what the later lock changes, on
the others it is what the live trader would have done; SHADOW shows what the second chance does. The evening check (teacher_daycheck) replays the day's SENSEX calls with each of them:

  * MAIN, second chance: Start_I's first stop, but touching it does not sell. From then on the trade is sold at the
    first of: twice the teacher's distance below the buy (the emergency stop); back at the buy plus costs; 60 minutes
    after the touch.
  * SHADOW: Start_I as it is, so that only the exit is different.

  * NON_EXPIRY, the owner's choice of 30 Dec 2026: only on days that are not a SENSEX expiry. MAIN with three changes,
    so that what differs from MAIN is theirs alone:
      1. no buy when the top of the teacher's buy range is above 250;
      2. no buy when his last SENSEX call that day, bought or not, was the other side (CE after PE, PE after CE);
      3. at the profit at which MAIN's lock would start (80% of the way to T1, at most 20 points) the stop goes to the
         buy plus costs, there is no other lock, and ten minutes later the trade is sold.
    Tested on days that were all seen before, not proven: 25 trades on new days decide, with these very numbers.
  * NON_EXPIRY_30, the owner's choice of 30 Dec 2026 too: NON_EXPIRY with a longer hold, for the few calls that run far.
    It buys the same calls; from the same moment it holds for thirty minutes, and the stop also keeps a quarter of the
    best gain. Not proven either (two trades made its recent profit): judged beside NON_EXPIRY, after 25 trades.

Lots of every call: MAIN, NON_EXPIRY and NON_EXPIRY_30 three, SHADOW two; fewer when the day's limit, the money or the offers do not cover them.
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
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional

from teacher_trade import (CLOSED, IST, MOVE_STOP, OPEN, SENSEX_NAME, Action, Quote, TeacherTrade, TradeRules, _d, _price,
                           sized, to_tick)

MAIN, SHADOW, NON_EXPIRY, NON_EXPIRY_30 = "second_three", "start_i_two", "non_expiry", "non_expiry_30"
NAMES = {MAIN: f"{SENSEX_NAME} without its later lock", SHADOW: "SENSEX shadow (Start_I)",
         NON_EXPIRY: "Start_I_Sensex_NonExpiry", NON_EXPIRY_30: "Start_I_Sensex_NonExpiry_30"}

MAIN_LOTS = 3                                 # at most
EMERGENCY = Decimal(2)                        # times the teacher's distance
WAIT = timedelta(minutes=60)
DEAR = Decimal(250)                           # both NON_EXPIRY runs: no option whose buy range ends above this
HOLD = {NON_EXPIRY: timedelta(minutes=10),    # sold this long after the lock would have started
        NON_EXPIRY_30: timedelta(minutes=30)}
KEEP = {NON_EXPIRY: Decimal(0),               # the share of the best gain the stop keeps meanwhile
        NON_EXPIRY_30: Decimal("0.25")}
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
                          "sensex_second": False, "sensex_lots": 2, "sensex_paper": True, "sensex_real_from": None})


def emergency(entry: Decimal, teacher_stop: Decimal, tick: Decimal) -> Decimal:
    return max(tick, entry - EMERGENCY * (entry - teacher_stop))


def left_out(row, calls: list) -> Optional[str]:
    """Both NON_EXPIRY runs: why this call is not bought, or None. row: the call as the reader has it. calls: every call the
    reader has of that day so far (Ledger.day_calls), whatever became of it."""
    if row["entry_high"] is not None and _d(row["entry_high"]) > DEAR:
        return TOO_DEAR
    sides = [m[1] for c in calls if c["message_id"] < row["origin_message_id"] and (m := SIDE.match(c["what"]))]
    return TURNED if sides and sides[-1] != row["option_type"] else None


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
                why = left_out(row, self.ledger.day_calls(self.day))
                if why:
                    self.store.note_call(self.mode, call_id, why)
                    return
            await super().new_call(call_id, received, age, repeat)

    return NonExpiryTrader


def trade_class(name: str, base: type = TeacherTrade) -> type:
    """MAIN: a trade with the second chance on SENSEX options. SHADOW: Start_I's own. The NON_EXPIRY
    runs: MAIN's, held above the buy for HOLD in place of the lock."""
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
