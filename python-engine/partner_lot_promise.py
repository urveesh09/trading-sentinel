"""[LP01 2026-12-25] The partner's lot promise: never more than 2 lots.

The owner's order (Dec 25): whenever the partner buys and then holds more than 2 lots, the partner gets a "BROKEN
PROMISE" message with a crying sticker and the owner is told; once they are back to 2 lots or less, only the owner is
told. Messages only: nothing here places, changes or blocks an order.

Rules:
  - What counts is every lot held at that moment, all open options together (2 NIFTY + 1 SENSEX = 3 lots), from
    Zerodha's fills and what was carried in from yesterday. A buy sold again between two reads still counts.
  - The count is taken at the end of each second: a sale and a buy in the same second are a switch, not both held.
  - Each buy order that leaves more than the limit is told once. Buys seen in one read are one message.
  - A buy the watch missed (it was off) is told late only if they still hold more than the limit; else only within
    FRESH of it. The way back is told only when that buy was told (or the lots were carried in from yesterday).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Callable, Optional

FRESH = timedelta(minutes=5)
CARRY = "carry"                         # the stretch over the limit that began before today
STICKER, STICKER_EMOJI = "partner-cry.webp", "😢"


@dataclass(frozen=True)
class Crossing:
    kind: str                           # OVER: a buy left more than the limit | BACK: at the limit or under it again
    at: datetime
    lots: float                         # held after it, all options
    held: tuple                         # ((tradingsymbol, lots), ...)
    stretch: str                        # the buy order that went over first (CARRY: from yesterday)
    orders: tuple = ()                  # OVER: the buy orders of that second


@dataclass
class Told:
    """One day's memory (saved): the buy orders told or passed over, the stretches told, the ones told as ended."""
    day: str
    orders: list = field(default_factory=list)
    said: list = field(default_factory=list)
    ended: list = field(default_factory=list)

    def to_json(self) -> dict:
        return {"day": self.day, "orders": self.orders, "said": self.said, "ended": self.ended}

    @classmethod
    def from_json(cls, data: dict) -> "Told":
        return cls(day=str(data["day"]), orders=[str(x) for x in data.get("orders") or []],
                   said=[str(x) for x in data.get("said") or []], ended=[str(x) for x in data.get("ended") or []])


def crossings(fills: list, carried: Optional[list], lot_of: Callable, limit: int) -> list:
    """Every OVER and BACK of the day, oldest first. ``fills``: partner_watch.Fill in time order; ``carried``:
    positions held from an earlier day; ``lot_of(exchange, tradingsymbol)``: the lot size, or None when unknown
    (that option is then not counted)."""
    units: dict = {}
    for item in carried or []:
        key = (item["exchange"], item["tradingsymbol"])
        units[key] = units.get(key, 0) + int(item.get("overnight_quantity") or 0)

    def held() -> tuple:
        out = []
        for (exchange, symbol), qty in units.items():
            lot = lot_of(exchange, symbol) if qty > 0 else None
            if lot:
                out.append((symbol, round(qty / lot, 2)))
        return tuple(out)

    def total(now_held: tuple) -> float:
        return round(sum(lots for _, lots in now_held), 2)

    out: list = []
    stretch = CARRY if total(held()) > limit else None
    fills = list(fills or [])
    for i, fill in enumerate(fills):
        key = (fill.exchange, fill.tradingsymbol)
        units[key] = units.get(key, 0) + (fill.qty if fill.side == "BUY" else -fill.qty)
        second = fill.at.replace(microsecond=0)
        if i + 1 < len(fills) and fills[i + 1].at.replace(microsecond=0) == second:
            continue
        now_held = held()
        lots = total(now_held)
        if lots > limit:
            bought = tuple(dict.fromkeys(f.order_id for f in fills[:i + 1]
                                         if f.side == "BUY" and f.at.replace(microsecond=0) == second))
            if stretch is None:         # only a buy can take them over
                stretch = bought[0] if bought else fill.order_id
            if bought:
                out.append(Crossing("OVER", fill.at, lots, now_held, stretch, bought))
        elif stretch is not None:
            out.append(Crossing("BACK", fill.at, lots, now_held, stretch))
            stretch = None
    return out


def step(told: Told, found: list, now: datetime) -> tuple[Optional[Crossing], Optional[Crossing]]:
    """What to tell now: (the latest buy over the limit, the way back). Changes ``told`` in place."""
    over = None
    last = found[-1] if found else None
    for item in found:
        if item.kind != "OVER" or all(order in told.orders for order in item.orders):
            continue
        told.orders.extend(order for order in item.orders if order not in told.orders)
        standing = last.kind == "OVER" and item.stretch == last.stretch
        if standing or now - item.at <= FRESH:
            over = item
            if item.stretch not in told.said:
                told.said.append(item.stretch)
    back = None
    for item in found:
        if item.kind != "BACK" or item.stretch in told.ended:
            continue
        told.ended.append(item.stretch)
        if item is last and (item.stretch == CARRY or item.stretch in told.said):
            back = item
    return over, back


def _count(lots: float) -> str:
    return f"{lots:g} lot{'' if lots == 1 else 's'}"


def _names(held: tuple, name: Callable) -> str:
    return ", ".join(f"{name(symbol)} x {lots:g}" for symbol, lots in held)


def partner_text(item: Crossing, limit: int) -> str:
    return (f"You have bought more than {_count(limit)} ({_count(item.lots)}). BROKEN PROMISE. {STICKER_EMOJI}\n"
            f"You promised to stay at {_count(limit)} or less.")


def owner_over_text(item: Crossing, limit: int, name: Callable = str) -> str:
    return (f"Partner has bought more than {_count(limit)}. BROKEN PROMISE.\n"
            f"{item.at:%H:%M}: {_count(item.lots)} held ({_names(item.held, name)}).")


def owner_back_text(item: Crossing, limit: int, name: Callable = str) -> str:
    now = f"{_count(item.lots)} held ({_names(item.held, name)})" if item.held else "nothing held"
    return f"Partner has reduced the lots and is back to {_count(limit)} or less.\n{item.at:%H:%M}: {now}."
