"""Teacher Execution: the two SENSEX strategies of 28 Dec 2026. BOTH ON PAPER ONLY.

From 30 Dec 2026 SENSEX trades real money on the option's expiry day only, by teacher_trade's TE_SENSEX_SECOND: MAIN
with a later profit lock. These two stay on paper on every day. On expiry days MAIN shows what the later lock changes, on
the others it is what the live trader would have done; SHADOW shows what the second chance does. The evening check (teacher_daycheck) replays the day's SENSEX calls with each of them:

  * MAIN, second chance: Start_I's first stop, but touching it does not sell. From then on the trade is sold at the
    first of: twice the teacher's distance below the buy (the emergency stop); back at the buy plus costs; 60 minutes
    after the touch.
  * SHADOW: Start_I as it is, so that only the exit is different.

Lots of every call: MAIN three, SHADOW two; fewer when the day's limit, the money or the offers do not cover them.
The limit counts open trades at their stops (MAIN: at their emergency stops), and no stop stands lower than the limit
allows (hard_day_loss). Everything else (the moment of the buy, the open interest exit, the guardian, the lock, 15:15) is
Start_I's, whatever NIFTY is traded with.

The live trader does not use this file and no order knows about it. MAIN is written here on its own, so the tests can
hold the live trader's rules against it. What was tested, and against what: plans
sx_second_three_hard and sx_start_two_hard, docs/teacher-execution/INHERITANCE.md.
"""
from __future__ import annotations

from dataclasses import fields
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional

from teacher_trade import CLOSED, IST, SENSEX_NAME, Quote, TeacherTrade, TradeRules, _price, sized

MAIN, SHADOW = "second_three", "start_i_two"
NAMES = {MAIN: f"{SENSEX_NAME} without its later lock", SHADOW: "SENSEX shadow (Start_I)"}

MAIN_LOTS = 3                                 # at most
EMERGENCY = Decimal(2)                        # times the teacher's distance
WAIT = timedelta(minutes=60)


class SensexRules(TradeRules):
    """Start_I with a fixed number of lots of every SENSEX call, whatever open interest says: two, and in
    SecondTrader three."""

    def always_two(self, underlying: str) -> bool:
        return underlying == "SENSEX" or super().always_two(underlying)


def rules_for(rules: TradeRules) -> TradeRules:
    """rules: Start_I's. The same for MAIN and SHADOW; on paper whatever the real trader does with SENSEX."""
    return SensexRules(**{**{f.name: getattr(rules, f.name) for f in fields(TradeRules)}, "hard_day_loss": True,
                          "sensex_second": False, "sensex_lots": 2, "sensex_paper": True, "sensex_real_from": None})


def emergency(entry: Decimal, teacher_stop: Decimal, tick: Decimal) -> Decimal:
    return max(tick, entry - EMERGENCY * (entry - teacher_stop))


def check(name: str) -> None:
    if name not in NAMES:
        raise ValueError(f"no such SENSEX strategy: {name!r}")


def trader_class(name: str, base: type) -> type:
    """The trader of a replay. MAIN: the day's limit sees the emergency stops, not the first ones."""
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

    return SecondTrader


def trade_class(name: str, base: type = TeacherTrade) -> type:
    """MAIN: a trade with the second chance on SENSEX options. SHADOW: Start_I's own."""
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

    return SecondTrade
