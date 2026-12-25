"""Teacher Execution: the extra lot of the strategy the owner calls Start_I. ON PAPER ONLY (owner, 25 Dec 2026).

One more NIFTY lot on top of the 1, 2 or 3 the trader buys. The evening's replay (teacher_daycheck) keeps it beside
its own trades: what it would have paid, sold at and earned after charges. The live trader does not use this file,
no order knows about it, and nothing here changes the replay's trades, money or comparison.

  * Added when the option is fast for how close its first target is: the root mean square of its last price's
    one-second moves over the last 60 s is above SPEED (0.1034) of T1 minus the buy price.
  * Left out when NIFTY moved more than RUN (50) points the option's way over the last 600 whole seconds. Without
    600 seconds since 09:15 there is no such check. This limits the extra lot only, never the normal lots.
  * Left out when the money or the offers inside the buy limit do not cover the normal lots and this one. A profit
    of the day is not counted as money, as at Zerodha.
  * It pays what the units after the normal lots were offered at, and costs what it adds to the trade's charges.
  * It is sold with the trade, except: once the bid was GUARD_FROM (4) over the buy, a price at GUARD_KEEP (2) over
    it sells this lot alone (one more order's charges).
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Dict, Optional

from teacher_broker import side_charges
from teacher_oi import INDEX_TOKEN
from teacher_trade import CLOSED, IST, Quote

SPEED, SPEED_SEC = 0.1034, 60
RUN, RUN_SEC = Decimal(50), 600
GUARD_FROM, GUARD_KEEP = Decimal(4), Decimal(2)
RESERVE = Decimal(50)                         # kept free at a buy, as the trader does
OPENS = 9 * 3600 + 15 * 60
PAISA = Decimal("0.01")


def second(at: datetime) -> int:
    t = at.astimezone(IST)
    return t.hour * 3600 + t.minute * 60 + t.second


def beyond(levels, skip: int, take: int) -> Optional[Decimal]:
    """The average price of `take` units after the first `skip` of these (quantity, price) levels; None when they
    hold less."""
    left, value = take, Decimal(0)
    for size, price in levels:
        if not size or not price or size <= 0 or price <= 0:
            continue
        passed = min(int(size), skip)
        skip -= passed
        used = min(int(size) - passed, left)
        value += used * price
        left -= used
        if not left:
            return value / take
    return None


class Prices:
    """The last price of every whole second since 09:15, as far back as the two checks look."""

    def __init__(self) -> None:
        self.seen: Dict[int, deque] = {}      # token -> (second, last price in it)

    def note(self, token: int, at: datetime, price: Optional[Decimal]) -> None:
        if price is None or price <= 0:
            return
        sec = second(at)
        if sec < OPENS:
            return
        rows = self.seen.setdefault(token, deque())
        if rows and rows[-1][0] >= sec:
            rows[-1] = (rows[-1][0], price)
        else:
            rows.append((sec, price))
        while len(rows) > 1 and rows[1][0] <= sec - RUN_SEC - 5:      # (one older stays: the price at that time)
            rows.popleft()

    def _at(self, token: int, sec: int) -> Optional[Decimal]:
        return next((p for s, p in reversed(self.seen.get(token, ())) if s <= sec), None)

    def speed(self, token: int, at: datetime) -> float:
        """The usual one-second move over the last minute (seconds without a trade count as no move)."""
        end, total, last = second(at), 0.0, self._at(token, second(at) - SPEED_SEC)
        for sec, price in self.seen.get(token, ()):
            if end - SPEED_SEC < sec <= end:
                if last is not None:
                    total += float(price - last) ** 2
                last = price
        return (total / SPEED_SEC) ** 0.5

    def run(self, token: int, side: str, at: datetime) -> Optional[Decimal]:
        """How far the index moved the option's way over the last 600 whole seconds; None before there are 600."""
        end = second(at) - 1                  # (never the second that is still going on)
        if end - RUN_SEC < OPENS:
            return None
        now, then = self._at(token, end), self._at(token, end - RUN_SEC)
        return None if now is None or then is None else (now - then) * (1 if side == "CE" else -1)


@dataclass
class ExtraLot:
    """One trade's extra lot: added or left out, and what became of it."""
    call: str
    what: str
    exchange: str
    units: int                                # one lot
    normal: int                               # units the trader bought
    base: Decimal                             # ... and what they cost
    added: bool
    why: str                                  # added: "", else the reason
    bought_at: str
    speed: float
    distance: str
    run: Optional[str]
    after_loss: bool
    price: Optional[Decimal] = None
    entry: Optional[Decimal] = None           # the average price of all lots: what +4 and +2 are counted from
    guard: bool = False
    sold: Optional[Decimal] = None
    sold_at: Optional[str] = None
    sold_why: Optional[str] = None
    net: Optional[Decimal] = None
    last: Optional[Quote] = field(default=None, repr=False)

    @property
    def open(self) -> bool:
        return self.added and self.sold is None

    @property
    def cost(self) -> Decimal:
        return self.price * self.units

    def sell(self, price: Decimal, at: datetime, why: str, rest: Optional[Decimal]) -> None:
        """rest: the money the trade's own units were sold for in the same order; None: sold alone."""
        value = price * self.units
        buy = side_charges(self.exchange, "BUY", self.base + self.cost) - side_charges(self.exchange, "BUY", self.base)
        sale = side_charges(self.exchange, "SELL", value) if rest is None else \
            side_charges(self.exchange, "SELL", rest + value) - side_charges(self.exchange, "SELL", rest)
        self.sold, self.sold_at, self.sold_why = price, at.astimezone(IST).isoformat(), why
        self.net = (value - self.cost - buy - sale).quantize(PAISA)

    def kept(self) -> dict:
        """As it is written into the day's file."""
        text = lambda v: None if v is None else str(v.quantize(PAISA))
        return {"call": self.call, "what": self.what, "normal_lots": self.normal // self.units, "added": self.added,
                "why": self.why, "bought_at": self.bought_at, "speed": round(self.speed, 4), "distance": self.distance,
                "run": self.run, "after_loss": self.after_loss, "buy": text(self.price), "sell": text(self.sold),
                "sold_at": self.sold_at, "sold_why": self.sold_why, "net": text(self.net)}


class ExtraLots:
    """Follows a replay's NIFTY trades. An error here is kept as text and ends the following, never the replay."""

    def __init__(self) -> None:
        self.prices, self.lots, self.failed = Prices(), {}, None

    def note(self, token: int, at: datetime, price: Optional[Decimal]) -> None:
        if not self.failed:
            self.prices.note(token, at, price)

    def after(self, trader, token: Optional[int], q: Optional[Quote]) -> None:
        """After the trader handled this price (q None: after a second or a message without one)."""
        if self.failed:
            return
        try:
            for key, live in trader.live.items():
                c = live.contract
                if c.underlying != "NIFTY" or not live.bought_qty or (q is not None and c.token != token):
                    continue
                lot = self.lots.get(key)
                if lot is None:
                    if q is not None:         # (a paper buy fills on the price it was decided on)
                        self.lots[key] = lot = self._decide(trader, key, live, q)
                        lot.last = q
                elif lot.open:
                    self._follow(lot, live, q, trader.clock())
        except Exception as exc:              # noqa: BLE001 - the day's real comparison comes first
            self.failed = f"{type(exc).__name__}: {exc}"

    def _decide(self, trader, key: str, live, q: Quote) -> ExtraLot:
        c, unit, limit = live.contract, live.contract.lot_size, live.trade.band_high
        entry = live.buy_value / live.bought_qty
        distance, speed = live.levels.targets[0] - entry, self.prices.speed(c.token, q.at)
        run = self.prices.run(INDEX_TOKEN["NIFTY"], c.option_type, q.at)
        price = beyond([(n, p) for n, p in q.asks if p and p <= limit], live.bought_qty, unit)
        why = ""
        if distance <= 0 or not speed / float(distance) > SPEED:
            why = "slow"
        elif run is not None and run > RUN:
            why = "ran"
        elif price is None:
            why = "offers"
        else:
            both = limit * (live.bought_qty + unit)
            tied = sum((x.cost if x.open else max(Decimal(0), -x.net) for x in self.lots.values() if x.added), Decimal(0))
            had = (trader.wallet() + live.buy_value + side_charges(c.exchange, "BUY", live.buy_value) - tied
                   - max(Decimal(0), trader.book.day_net))     # (Zerodha does not lend the day's profit)
            if had < both + side_charges(c.exchange, "BUY", both) + RESERVE:
                why = "money"
        lot = ExtraLot(key, live.instrument(), c.exchange, unit, live.bought_qty, live.buy_value, not why, why,
                       q.at.astimezone(IST).isoformat(), speed, str(distance.quantize(PAISA)),
                       None if run is None else str(run.quantize(PAISA)),
                       trader.book.last_loss)
        if lot.added:
            lot.price, lot.entry = price, (live.buy_value + price * unit) / (live.bought_qty + unit)
        return lot

    @staticmethod
    def _follow(lot: ExtraLot, live, q: Optional[Quote], now: datetime) -> None:
        if live.trade.state == CLOSED:        # sold with the trade, on the price that sold it
            seen = q or lot.last
            own = live.sell_value / live.sold_qty
            price = beyond(seen.bids, live.sold_qty, lot.units) if seen.bids else None
            if price is None:                 # more than the shown bids hold: their lowest
                price = min([p for n, p in seen.bids if n and p] + [own])
            lot.sell(min(price, own), now, live.trade.end_reason or "closed", live.sell_value)
            return
        if q is None:
            return
        lot.last = q
        if lot.guard and q.ltp is not None and q.ltp <= lot.entry + GUARD_KEEP:
            price = beyond(q.bids, 0, lot.units) if q.bids else q.bid
            if price is not None:
                lot.sell(price, now, "guard", None)
                return
        if q.bid is not None and q.bid >= lot.entry + GUARD_FROM:
            lot.guard = True

    def result(self) -> dict:
        rows = [x.kept() for x in sorted(self.lots.values(), key=lambda x: x.bought_at)]
        return {"failed": self.failed, "trades": rows} if self.failed else {"trades": rows}
