"""Teacher Execution brokers: paper (a Rs 15,000 wallet, live prices) and real (the owner's Kite).

Both take the same calls from the trader:

  funds(contract)                 money free for a new buy (real: that read must show the option free too)
  holds_other(contract)           real: the account already holds this option, or a buy order for
                                  it is still working (never mix, never a second buy)
  buy(...)                        a limit buy; returns what filled (0 = nothing)
  protect / move_protect          the stop: real places a stop-loss order at Zerodha as a
                                  safety net (it also triggers if this PC stops); paper keeps none
  stop_order_fill(...)            real: has Zerodha's stop order sold the position?
  stop_check(...)                 real: is the stop order working, sold, or gone (cancelled / rejected)?
  ensure_protect(...)             real: adopt this call's working stop order, else place one
  snapshot() / call_view(...)     real: one read of Zerodha's orders and positions, and per call what
                                  finished uncounted, what is still working, the position held and
                                  what the order list says is held (the two are cross-checked: a
                                  stop order covers only what both agree on, and is never cut on
                                  the word of one alone)
  sell(...)                       sell what is held: with no live price nothing is touched (Zerodha's
                                  stop order keeps protecting); otherwise cancel this call's working
                                  stop / sell orders (and the stop order the trader knows, by its id,
                                  even if a lagging order list leaves it out), then marketable limit
                                  sells (never a market
                                  order), each re-priced lower if unfilled; if some is still held
                                  after that (or the sell broke off with an error after the stop was
                                  cancelled), a stop order is placed again for what Zerodha still
                                  holds (never more: no stop order on a position that is already gone)
  sell_part(...)                  sell only some of the units and keep the rest: Zerodha's stop order is first made
                                  smaller (it covers what stays the whole time), then the others are sold as in sell
  recover_buy(...)                after an unclear buy or a restart mid-buy: what this call's buys
                                  filled; not concluded while Zerodha holds more than the order list
                                  explains, or while an unclear order is not in the list yet

Real orders: product MIS (Zerodha squares MIS off itself if this PC is down at the close),
always LIMIT or SL, tagged per call (TE + call hash + B/S/X + attempt) so they can be found
again after an unclear reply or a restart. An order whose reply was lost and that cannot be
found by its tag raises OrderUnclear (never "not placed"). A sell never exceeds what Zerodha
shows as held.
Each order id is counted once: the trader keeps the ids already counted for a trade.

Other activity in the same account (orders without the trader's tag: by hand, another system)
is read from Zerodha's whole order list in fill order (ownership): a sell outside the trader
that took a trade's holding is booked at its own price, and a holding once sold that way is
never taken back from a later outside buy. Once an outside sell has filled on an option the
trader has orders on, that option is taken one execution at a time from Zerodha's trade book
(each fill at its own time and price: one order by hand can fill partly before and partly after
someone else's buy); while the trade book does not show every execution, who holds what is
unknown and nothing is sold or bought on it. Every order seen working is remembered until
Zerodha shows it finished; a list that leaves one out has it read by its id (_whole_list). The
last check before any sell order (_place) reads Zerodha once for both rules: what the account
holds less every sell working, and what the call's own orders still hold less its own sells
working; each working order is also read by its id and must agree in every quantity.
"""
from __future__ import annotations

import asyncio
import hashlib
import re
import time
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Callable, Dict, Optional

from teacher_kite import (DONE_STATUSES, Contract, KiteError, KiteRest, broker_quantity,
                          own_uncommitted_cash)
from teacher_trade import Quote, depth_price, offered, to_tick

# Zerodha options charges (Sentinel's config, schedule of 1 Apr 2026).
BROKERAGE_PER_ORDER = Decimal(20)
STT_SELL = Decimal("0.0015")
EXCHANGE_TXN = {"NFO": Decimal("0.0003553"), "BFO": Decimal("0.000325")}
SEBI = Decimal("0.000001")
STAMP_BUY = Decimal("0.00003")
IPFT = Decimal("0.000000001")
GST = Decimal("0.18")
PAISA = Decimal("0.01")


def side_charges(exchange: str, side: str, value: Decimal, orders: int = 1) -> Decimal:
    """Charges of one side of a trade: this premium value over this many executed orders
    (Rs 20 brokerage each), in rupees to the paisa."""
    if value <= 0:
        return Decimal(0)
    exch = EXCHANGE_TXN[exchange] * value
    sebi, ipft = SEBI * value, IPFT * value
    taxed = BROKERAGE_PER_ORDER * max(1, orders) + exch + sebi + ipft
    total = taxed + GST * taxed + (STT_SELL * value if side == "SELL" else STAMP_BUY * value)
    return total.quantize(PAISA, ROUND_HALF_UP)


def order_tag(call_id: str, kind: str, attempt: int = 0) -> str:
    """Kite tag (max 20, letters and digits): TE + 10-char call hash + kind + a number (up to 7
    digits). Buy orders use the call's buy attempt (saved before sending); stop and sell orders
    take a number from KiteBroker.new_tag, never handed out twice (an order whose reply was
    lost is found by its tag, so a tag must never match an older order)."""
    return f"{tag_prefix(call_id)}{kind}{attempt % 10_000_000}"


def tag_prefix(call_id: str) -> str:
    return "TE" + hashlib.sha1(call_id.encode("utf-8")).hexdigest()[:10].upper()


class BrokerError(Exception):
    pass


class OrderUnclear(BrokerError):
    """An order was sent, Zerodha's reply was lost, and it is not (yet) in the order list."""


class AlreadyHeld(BrokerError):
    """Before a buy: Zerodha shows this option already held, or an order on it still working."""


class OrderBlocked(BrokerError):
    """No new order on this option: an earlier one is not settled yet, or a sell order would
    take the sell orders working past what is held."""


class MemoryPending:
    """Orders not settled yet, by tag. Write-ahead: a row is added before an order is sent.
    It gets the order id from Zerodha's reply or its order list ("known"), and is cleared only
    when the order is settled: finished (Zerodha's state read as complete, cancelled or
    rejected), refused outright, adopted by its trade (the trade saved with this order id, in
    the same database write: teacher_trader.Store.save), or - for an order Zerodha never
    showed - by the owner's word that it is not there. Never by a timer, never by a reply
    alone. The trader keeps them in SQLite (teacher_trader.StorePending): they survive a
    restart."""

    def __init__(self):
        self.rows: dict = {}
        self.filled: dict = {}             # order id -> (option, side, the most it was ever seen filled)
        self.working: dict = {}            # order id -> (option, side): last seen working (any order, any tag)
        self.seq = 0

    def next_seq(self) -> int:
        """A number never handed out before (the trader's is kept in SQLite: never repeats)."""
        self.seq += 1
        return self.seq

    def note_fill(self, order_id: str, sym: str, side: str, filled: int) -> None:
        old = self.filled.get(str(order_id))
        if filled > 0 and (old is None or filled > old[2]):
            self.filled[str(order_id)] = (sym, side, int(filled))

    def fills(self) -> dict:
        """Today's executions seen so far: order id -> (option, side, filled)."""
        return dict(self.filled)

    def note_working(self, order_id: str, sym: str, side: str) -> None:
        self.working[str(order_id)] = (sym, side)

    def forget_working(self, order_id: str) -> None:
        self.working.pop(str(order_id), None)

    def workings(self) -> dict:
        """Today's orders last seen working (until Zerodha shows them finished): id -> (option, side)."""
        return dict(self.working)

    def add(self, tag: str, kind: str, qty: int, sym: str, order_id: Optional[str] = None) -> None:
        self.rows[tag] = {"tag": tag, "kind": kind, "qty": int(qty), "sym": sym, "order_id": order_id}

    def known(self, tag: str, order_id: str) -> None:
        if tag in self.rows:
            self.rows[tag]["order_id"] = str(order_id)

    def resolve(self, tag: str, how: str = "reply") -> None:
        self.rows.pop(tag, None)

    def resolve_ids(self, ids, how: str) -> None:
        ids = {str(i) for i in ids if i}
        for tag in [t for t, r in self.rows.items() if r["order_id"] in ids]:
            self.resolve(tag, how)

    def open(self, sym: Optional[str] = None) -> list:
        return [dict(r) for r in self.rows.values() if sym is None or r["sym"] == sym]


@dataclass
class Fill:
    qty: int = 0
    value: Decimal = Decimal(0)        # sum of qty x price
    left: int = 0                      # sell only: still held after all attempts
    orders: int = 0                    # executed orders (each pays brokerage)
    ids: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    stop_cancelled: bool = False       # sell only: the call's stop order was cancelled by this sell
    stop_order: Optional[str] = None   # ... and the one placed again for what is still held (or None)
    last_price: Optional[Decimal] = None   # sell only: the last live price the ladder used
    tags: set = field(default_factory=set)  # tags of this call's orders seen in Zerodha's list
    cap: Optional[int] = None          # sell only: Zerodha's holding on a consistent read before the cancel
    cap_from: int = 0                  # ... and what this fill had sold by then
    filled_ids: list = field(default_factory=list)   # the ids among `ids` that filled something
    steps: list = field(default_factory=list)        # sell only: [what, time.monotonic()] as it went

    @property
    def price(self) -> Optional[Decimal]:
        return None if self.qty <= 0 else (self.value / self.qty).quantize(Decimal("0.0001"))

    def add(self, qty: int, price, order_id: Optional[str] = None) -> None:
        """One fill. Its quantity and value always count; it counts as one more executed order
        (each pays brokerage) only if no earlier fill here came from the same Zerodha order (an
        order filled in parts is still one order: its executions are keyed "order id#trade id")."""
        if order_id is not None:
            self.ids.append(str(order_id))
        if qty > 0:
            new = order_id is None or order_ids([order_id]).isdisjoint(order_ids(self.filled_ids))
            if order_id is not None:
                self.filled_ids.append(str(order_id))
            self.qty += int(qty)
            self.value += Decimal(str(price)) * int(qty)
            self.orders += 1 if new else 0

    def join(self, more: "Fill") -> "Fill":
        """This fill and another as one (an order both share counts once)."""
        out = Fill(self.qty + more.qty, self.value + more.value, orders=self.orders + more.orders
                   - len(order_ids(self.filled_ids) & order_ids(more.filled_ids)),
                   ids=self.ids + more.ids, filled_ids=self.filled_ids + more.filled_ids)
        return out


@dataclass
class StopState:
    """Zerodha's view of a stop order. status: NONE (no order id), WORKING, COMPLETE, CANCELLED,
    REJECTED. fill: what it sold that is not yet counted (or None). pending: still to sell."""
    status: str
    fill: Optional[Fill] = None
    why: str = ""
    pending: int = 0
    trigger: Optional[Decimal] = None
    confirmed: bool = False            # WORKING and accepted by the exchange (trigger pending / open)
    raw: str = ""                      # Zerodha's own status word


CONFIRMED_WORKING = ("TRIGGER PENDING", "OPEN")
EARLY_READS = 10                   # one wait reads an order early at most this often (then every poll_sec)
TOLD_SEC = 5.0                     # an order message older than this confirms nothing


@dataclass
class CallView:
    """One call at Zerodha, from one read of its orders and positions."""
    held: Optional[int]                # Zerodha's position in this option (None: unreadable)
    bought: Fill                       # this call's finished buy orders not yet counted
    sold: Fill                         # ... finished stop / sell orders not yet counted
    book: Optional[int] = None         # what the order list says is held (all its orders, any tag)
    working_buy: int = 0               # quantity still pending on its working buy orders
    working_sell: int = 0              # ... on its working (limit) sell orders
    stops: list = field(default_factory=list)   # [(order_id, pending quantity)] working stop orders
    stop_why: str = ""                 # Zerodha's word on its latest cancelled / rejected stop order
    triggers: dict = field(default_factory=dict)   # working stop order id -> its trigger price
    done_tags: set = field(default_factory=set)   # tags of this call's finished orders
    outside: Fill = field(default_factory=Fill)    # sells outside the trader that took this call's holding
    own: Optional[int] = None          # what this call's own orders hold now (less those outside sells)


def held_by_orders(orders, positions, exchange: str, tradingsymbol: str, product: str) -> Optional[int]:
    """What Zerodha's order list says the account holds in this option: every order's filled
    quantity (bought less sold) plus what was carried in overnight. None if unreadable."""
    net = positions.get("net") if isinstance(positions, dict) else None
    if not isinstance(orders, list) or not isinstance(net, list):
        return None
    total = 0
    try:
        for row in net:
            if (row or {}).get("tradingsymbol") == tradingsymbol and row.get("exchange") == exchange \
                    and row.get("product") == product:
                total += int(row.get("overnight_quantity") or 0)
        for o in orders:
            if (o or {}).get("tradingsymbol") != tradingsymbol or o.get("exchange") != exchange \
                    or o.get("product") != product:
                continue
            got = int(o.get("filled_quantity") or 0)
            total += got if str(o.get("transaction_type") or "").upper() == "BUY" else -got
    except (TypeError, ValueError):
        return None
    return total


def _pending(o: dict) -> int:
    try:
        return max(0, int(o.get("quantity") or 0) - int(o.get("filled_quantity") or 0))
    except (TypeError, ValueError):
        return 0


TRADER_TAG = re.compile(r"^TE[0-9A-F]{10}[BSX][0-9]+$")


def _fill_order(o: dict) -> tuple:
    """Sort key: when the order last filled (Zerodha's exchange update time, else its order
    time), then its id (Zerodha's ids grow)."""
    t = str(o.get("exchange_update_timestamp") or o.get("exchange_timestamp") or o.get("order_timestamp") or "")
    oid = str(o.get("order_id") or "")
    return t, len(oid), oid


def _key(o: dict) -> tuple:
    return str(o.get("exchange") or ""), str(o.get("tradingsymbol") or ""), str(o.get("product") or "")


def needs_fills(orders) -> set:
    """Options (exchange, symbol, product) whose ownership needs Zerodha's individual executions:
    a sell made outside the trader filled on an option the trader has orders on. An order's
    average price and last update time cannot say which part of it filled when (one sell by
    hand may fill partly before and partly after someone else's buy, at different prices)."""
    if not isinstance(orders, list):
        return set()
    traded = {_key(o) for o in orders if isinstance(o, dict) and TRADER_TAG.match(str(o.get("tag") or ""))}
    out = set()
    for o in orders:
        if not isinstance(o, dict) or TRADER_TAG.match(str(o.get("tag") or "")) or _key(o) not in traded \
                or str(o.get("transaction_type") or "").upper() != "SELL":
            continue
        try:
            if int(o.get("filled_quantity") or 0) > 0:
                out.add(_key(o))
        except (TypeError, ValueError):
            out.add(_key(o))
    return out


def unexplained(orders, trades, keys) -> set:
    """Options among keys where Zerodha's trade book shows executions its order list does not
    explain: an execution of an order the list leaves out, or more executed than the list says
    the order filled (the list lags behind: what is held, and by whom, cannot be told from it)."""
    listed: dict = {}
    for o in orders:
        if isinstance(o, dict) and _key(o) in keys:
            try:
                listed[str(o.get("order_id"))] = (_key(o), int(o.get("filled_quantity") or 0))
            except (TypeError, ValueError):
                listed[str(o.get("order_id"))] = (_key(o), -1)
    done: dict = {}
    bad = set()
    for t in trades:
        k = _key(t)
        if k not in keys:
            continue
        oid = str(t.get("order_id"))
        try:
            done[oid] = done.get(oid, 0) + int(t.get("quantity") or 0)
        except (TypeError, ValueError):
            bad.add(k)
            continue
        if oid not in listed or listed[oid][0] != k or done[oid] > listed[oid][1]:
            bad.add(k)
    return bad


def attach_fills(orders, trades, keys, check=()) -> list:
    """Copies of the orders, each order of these options (keys) that filled anything carrying its
    own executions from Zerodha's trade book ("_fills": [(fill time, trade id, quantity, price)]),
    or None when the trade book could not be read (its ownership is then unknown). Checked both
    ways: an option (of keys or check) whose trade book shows executions the order list does not
    explain (see unexplained) has all its orders marked None. Options only in check keep their
    orders' own figures otherwise (their executions are only checked, not used)."""
    by_order: dict = {}
    bad = set(keys) | set(check)
    if isinstance(trades, list):
        try:
            for t in trades:
                by_order.setdefault(str((t or {})["order_id"]), []).append(
                    (str(t.get("fill_timestamp") or t.get("exchange_timestamp") or ""), str(t.get("trade_id") or ""),
                     int(t.get("quantity") or 0), Decimal(str(t.get("average_price") or 0))))
            bad = unexplained(orders, trades, set(keys) | set(check))
        except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError):
            trades = None                 # one row that cannot be read: none is trusted
            bad = set(keys) | set(check)
    out = []
    for o in orders:
        if isinstance(o, dict) and (_key(o) in keys or _key(o) in bad):
            o = dict(o)
            o["_fills"] = None if _key(o) in bad or not isinstance(trades, list) \
                else by_order.get(str(o.get("order_id")), [])
        out.append(o)
    return out


def unknown_owners(orders, positions) -> set:
    """Options whose ownership cannot be worked out from this read (see ownership)."""
    keys = {_key(o) for o in orders if isinstance(o, dict) and "_fills" in o}
    return {k for k in keys if ownership(orders, positions, *k) is None}


def traded(orders) -> set:
    """Options the trader has orders on (by its tag)."""
    return {_key(o) for o in orders if isinstance(o, dict) and TRADER_TAG.match(str(o.get("tag") or ""))}


def ownership(orders, positions, exchange: str, tradingsymbol: str, product: str) -> Optional[tuple]:
    """Who holds what of this option, from Zerodha's whole order list taken in the order things
    filled: (held, outside). held: call tag prefix -> what that call's own orders hold now;
    outside: call tag prefix -> [(key, quantity, price)]: sells made outside the trader (orders
    without its tag: by hand, or another system) that took that call's holding. An outside sell
    first takes what outside buys hold (and what came in overnight); only past that is it the
    trader's. Once a call's holding is gone it never comes back: a later outside buy is someone
    else's. Orders carrying their executions (attach_fills) are taken one execution at a time,
    each at its own time and price (key "order id#trade id"); others as one fill at their
    average price (key: the order id). None when the list cannot be read, or an order's
    executions are unknown or do not add up to what it filled (who holds what is then not
    known: nothing is sold or bought on it)."""
    net = positions.get("net") if isinstance(positions, dict) else None
    if not isinstance(orders, list) or not isinstance(net, list):
        return None
    held: dict = {}
    outside: dict = {}
    try:
        bal = sum(int((r or {}).get("overnight_quantity") or 0) for r in net
                  if (r or {}).get("tradingsymbol") == tradingsymbol and r.get("exchange") == exchange
                  and r.get("product") == product)
        events = []
        for o in orders:
            if (o or {}).get("tradingsymbol") != tradingsymbol or o.get("exchange") != exchange \
                    or o.get("product") != product:
                continue
            if "_fills" in o and o["_fills"] is None:
                return None               # the trade book and the order list disagree, or unreadable
            got = int(o.get("filled_quantity") or 0)
            if got <= 0:
                continue
            oid = str(o.get("order_id"))
            if "_fills" in o:
                fills = o["_fills"]
                if fills is None or sum(q for _, _, q, _ in fills) != got or any(q <= 0 for _, _, q, _ in fills):
                    return None           # its executions are not all known yet
                for ts, tid, q, px in fills:
                    events.append(((ts, len(tid), tid), o, f"{oid}#{tid}", q, px))
            else:
                events.append((_fill_order(o), o, oid, got, Decimal(str(o.get("average_price") or 0))))
        for _, o, key, got, px in sorted(events, key=lambda e: e[0]):
            buy = str(o.get("transaction_type") or "").upper() == "BUY"
            tag = str(o.get("tag") or "")
            if TRADER_TAG.match(tag):
                held[tag[:12]] = held.get(tag[:12], 0) + (got if buy else -got)
                continue
            if buy:
                bal += got
                continue
            take = min(max(bal, 0), got)
            bal, rest = bal - take, got - take
            for prefix in [p for p in reversed(list(held)) if held[p] > 0]:
                if rest <= 0:
                    break
                cut = min(rest, held[prefix])
                held[prefix] -= cut
                rest -= cut
                outside.setdefault(prefix, []).append((key, cut, px))
            bal -= rest
    except (TypeError, ValueError, AttributeError, ArithmeticError):
        return None
    return held, outside


def order_ids(keys) -> set:
    """The Zerodha order ids behind counted keys (an execution's key is "order id#trade id")."""
    return {str(k).split("#", 1)[0] for k in keys}


# ----------------------------------------------------------------------------- paper
class PaperBroker:
    """Fills at the live ask (buy) and bid (sell). The wallet is not touched here: the trader
    works it out from its saved trades, so a fill counts exactly when its trade is saved (a
    restart in between can never pay or charge twice)."""
    mode = "paper"

    def __init__(self, wallet_get: Callable[[], Decimal], wallet_add: Optional[Callable] = None):
        self.wallet_get = wallet_get

    async def funds(self, c: Optional[Contract] = None) -> Optional[Decimal]:
        return self.wallet_get()

    def stale(self, orders, sym: Optional[str] = None) -> set:
        return set()

    async def holds_other(self, c: Contract) -> bool:
        return False

    async def buy(self, c: Contract, qty: int, limit: Decimal, q: Quote, call_id: str, attempt: int) -> Fill:
        fill = Fill()
        room = None if q is None else offered(q, limit)
        if room is not None and room < qty:   # a limit order takes only what is offered inside its limit
            fill.notes.append(f"only {room} of {qty} offered at or below the limit")
            qty = room
            q = Quote(q.at, q.ltp, q.bid, depth_price(q.asks, qty), q.oi, q.bids, q.asks)
        if qty > 0 and q is not None and q.ask is not None and q.ask <= limit:
            fill.add(qty, q.ask)
        else:
            fill.notes.append("no ask at or below the limit")
        return fill

    async def protect(self, c, qty, stop, call_id, attempt) -> Optional[str]:
        return None

    async def move_protect(self, c, qty, order_id, stop, call_id, attempt) -> Optional[str]:
        return None

    async def stop_order_fill(self, order_id, counted) -> Optional[Fill]:
        return None

    async def stop_check(self, order_id, counted) -> StopState:
        return StopState("NONE")

    async def confirm_stop(self, order_id, counted, wait: float = 3.0, trigger=None) -> StopState:
        return StopState("NONE")

    async def ensure_protect(self, c, qty, stop, call_id, attempt) -> Optional[str]:
        return None

    async def recover_buy(self, c, call_id, counted, held_before: int = 0, expect: Optional[str] = None) -> Fill:
        return Fill()

    async def cancel_buys(self, call_id, counted) -> Fill:
        return Fill()

    def unclear(self, sym: str) -> list:
        return []

    def unsettled(self, sym: str) -> list:
        return []

    async def sell(self, c: Contract, qty: int, quote_fn: Callable[[], Optional[Quote]], call_id: str,
                   counted, round_no: int = 0, restop: Optional[Decimal] = None, stops=(), known=()) -> Fill:
        q = quote_fn()                     # the trader passes only a fresh quote (None when stale)
        price = None if q is None else (q.bid or q.ltp)
        if price is None:
            raise BrokerError("no live price to sell at")
        fill = Fill()
        fill.add(qty, price)
        return fill

    async def sell_part(self, c: Contract, qty: int, keep: int, quote_fn: Callable[[], Optional[Quote]], call_id: str,
                        counted, stop_order: Optional[str] = None, stop: Optional[Decimal] = None, round_no: int = 0,
                        known=()) -> Fill:
        return await self.sell(c, qty, quote_fn, call_id, counted, round_no)


# ----------------------------------------------------------------------------- real
@dataclass(frozen=True)
class RealSettings:
    product: str = "MIS"
    buy_wait_sec: float = 5.0          # a marketable buy limit not filled by then is cancelled
    sell_wait_sec: float = 3.0         # per sell attempt before re-pricing lower
    sell_attempts: int = 8
    sell_step: Decimal = Decimal("0.02")   # attempt n prices n x 2% below the bid (at most 10%)
    sell_step_max: Decimal = Decimal("0.10")
    stop_limit_gap: Decimal = Decimal("0.05")  # the stop order's limit: 5% below its trigger (min 1)
    poll_sec: float = 0.4
    settle_sec: float = 10.0           # time for a cancel to settle
    shrink_sec: float = 2.0            # time for a stop order to be shown smaller (then it is cancelled and placed again)
    read_gap_sec: float = 1.0          # before a buy: two reads this far apart must show the option free
    early_read_sec: float = 10.0       # ... the first may be the routine 5 s read, if it is at most this old


class KiteBroker:
    mode = "real"

    def __init__(self, rest: KiteRest, settings: RealSettings = RealSettings(), *, sleep=asyncio.sleep,
                 log=print, push: bool = False):
        self.rest, self.s, self.sleep, self.log = rest, settings, sleep, log
        self.push = push                   # Zerodha's order messages come in through order_update
        self.news: Dict[str, tuple] = {}   # order id -> (messages so far, the latest, when it came)
        self.bell = asyncio.Event()        # rung (and replaced) at every message
        self.stats = {"states": {}, "early": 0, "saved": 0.0, "told": 0}   # for push_summary
        self.sold_at: Dict[str, str] = {}  # finished order id -> Zerodha's own time of its last execution
        self.pending = MemoryPending()     # the trader swaps in its SQLite one
        self.last_read: Optional[tuple] = None   # holds_other's last read (orders, positions)
        self.mono = time.monotonic
        self.early: Optional[tuple] = None       # the routine read: (orders, positions, began, ended)
        self.refusal = ""                        # Zerodha's words on the last order it refused

    # ---------------------------------------------------------------- order messages
    def order_update(self, data: dict) -> None:
        """One of Zerodha's order messages (from the price feed's connection). It only says WHEN to read an
        order again: every fill, cancel and rejection still comes from that read. Alone it confirms
        one thing, a stop order working at the trigger asked for (see _told)."""
        oid = str(data.get("order_id") or "")
        if not oid:
            return
        count = self.news.pop(oid, (0,))[0] + 1
        self.news[oid] = (count, data, self.mono())
        while len(self.news) > 500:
            del self.news[next(iter(self.news))]
        status = str(data.get("status") or "?")[:30].upper()
        self.stats["states"][status] = self.stats["states"].get(status, 0) + 1
        bell, self.bell = self.bell, asyncio.Event()
        bell.set()

    def _heard(self, order_id) -> int:
        return self.news.get(str(order_id), (0,))[0]

    async def _nap(self, order_id, seen: int, early: int) -> float:
        """The wait between two reads of an order: poll_sec, or less once a message about it came in after
        the last read began (seen: how many there were then). early: early reads left; after them only
        plain waits, so an order filling in many parts can neither flood Zerodha nor hold up a deadline.
        Without messages this is the plain wait. Returns the seconds waited."""
        if not self.push or early <= 0:
            await self.sleep(self.s.poll_sec)
            return self.s.poll_sec
        began = self.mono()
        while self._heard(order_id) == seen:
            left = self.s.poll_sec - (self.mono() - began)
            if left <= 0:
                return self.s.poll_sec
            try:
                await asyncio.wait_for(self.bell.wait(), left)
            except asyncio.TimeoutError:
                return self.s.poll_sec
        waited = min(self.s.poll_sec, self.mono() - began)
        self.stats["early"] += 1
        self.stats["saved"] += self.s.poll_sec - waited
        return waited

    def push_summary(self) -> str:
        """One line for the log: did Zerodha's order messages come in, and what did they save?"""
        s = self.stats
        states = ", ".join(f"{k} {n}" for k, n in sorted(s["states"].items())) or "none"
        return (f"order messages: {states}; {s['early']} order reads made early ({s['saved']:.1f} s saved), "
                f"{s['told']} stop orders confirmed by message")

    def _told(self, order_id, trigger: Optional[Decimal]) -> Optional[StopState]:
        """Zerodha's latest message says this stop order waits at exactly this trigger: that is its
        confirmation. None on anything else (another state, another trigger, an old message)."""
        _, data, at = self.news.get(str(order_id), (0, None, 0.0))
        if trigger is None or data is None or self.mono() - at > TOLD_SEC:
            return None
        try:
            if str(data.get("status") or "").upper() != "TRIGGER PENDING" \
                    or Decimal(str(data.get("trigger_price"))) != trigger:
                return None
        except InvalidOperation:
            return None
        self.stats["told"] += 1
        return StopState("WORKING", pending=_pending(data), trigger=trigger, confirmed=True, raw="trigger pending")

    def unclear(self, sym: str) -> list:
        """Orders on this option that Zerodha has not shown yet (sent, reply lost, not in its
        order list): they may be working unseen, so nothing is sold or protected around them."""
        return [r for r in self.pending.open(sym) if not r["order_id"]]

    def unsettled(self, sym: str) -> list:
        """Every order on this option not settled yet (unclear ones, and ones Zerodha shows that
        no trade has taken over yet). No new order on the option while any is."""
        return self.pending.open(sym)

    def new_tag(self, call_id: str, kind: str) -> str:
        """A tag never used before, on any order, across restarts (its number comes from the
        trader's database before the order is sent)."""
        return order_tag(call_id, kind, self.pending.next_seq())

    def _note(self, o: dict) -> None:
        """Remember an execution seen (never forgotten: a later stale read cannot undo it), and
        every order seen working, until Zerodha shows it finished (a list that later leaves it
        out cannot make it disappear: it is read by its id, see _whole_list)."""
        try:
            filled = int((o or {}).get("filled_quantity") or 0)
        except (TypeError, ValueError):
            return
        if not o.get("order_id") or not o.get("status"):
            return
        oid, sym, side = str(o["order_id"]), str(o.get("tradingsymbol") or ""), str(o.get("transaction_type") or "").upper()
        if filled > 0:
            self.pending.note_fill(oid, sym, side, filled)
        if self._done(o):
            self.pending.forget_working(oid)
            if filled > 0:
                self.sold_at[oid] = _fill_order(o)[0]
        else:
            self.pending.note_working(oid, sym, side)

    def stale(self, orders, sym: Optional[str] = None) -> set:
        """Order ids this list contradicts: executions seen before that it leaves out or shows
        smaller (Zerodha's answers moving back in time), and orders last seen working that it
        leaves out (and that could not be read by their id). A list with any is not acted on.
        sym: only this option's orders count (what an unrelated option shows never holds up an
        exit or a stop); None: the whole account (before a buy)."""
        now = {str((o or {}).get("order_id")): o for o in orders} if isinstance(orders, list) else {}
        bad = set()
        for oid, (osym, _, filled) in self.pending.fills().items():
            if sym is not None and osym != sym:
                continue
            o = now.get(oid)
            try:
                if o is None or int(o.get("filled_quantity") or 0) < filled:
                    bad.add(oid)
            except (TypeError, ValueError):
                bad.add(oid)
        for oid, (osym, _) in self.pending.workings().items():
            if (sym is None or osym == sym) and oid not in now:
                bad.add(oid)
        return bad

    def _observe(self, orders) -> None:
        """Unsettled orders seen in Zerodha's order list: a finished one is settled; a working
        one becomes known by its id (still unsettled until its trade takes it over). Every
        execution seen is remembered."""
        if not isinstance(orders, list):
            return
        for o in orders:
            self._note(o)
        rows = {r["tag"]: r for r in self.pending.open()}
        if not rows:
            return
        for o in orders:
            tag = str((o or {}).get("tag") or "")
            if tag not in rows or not o.get("order_id"):
                continue
            if self._done(o):
                self.pending.resolve(tag, f"finished at Zerodha ({str(o.get('status')).lower()})")
            elif rows[tag]["order_id"] != str(o["order_id"]):
                self.pending.known(tag, str(o["order_id"]))

    async def _orders(self):
        """Zerodha's order list (unsettled orders seen in it are updated: see _observe)."""
        orders = await self.rest.orders()
        self._observe(orders)
        return orders

    async def _whole_list(self):
        """Zerodha's order list, with every order last seen working that it leaves out read by
        its id and put back (a working sell order of the option must never drop out of what is
        counted against the holding). One that cannot be read stays out: the list is then stale
        for its option (see stale)."""
        orders = await self._orders()
        if not isinstance(orders, list):
            return orders
        listed = {str((o or {}).get("order_id")) for o in orders}
        for oid in [i for i in self.pending.workings() if i not in listed][:8]:
            try:
                st = await self._state(oid)
            except Exception:             # noqa: BLE001 - stays out: stale for its option
                continue
            if isinstance(st, dict) and str(st.get("order_id") or "") == oid:
                orders = orders + [dict(st)]
                self._observe([st])
        return orders

    async def _state(self, order_id: str) -> dict:
        """One order's state from Zerodha; a finished order is settled."""
        st = await self.rest.order_state(order_id) or {}
        self._note(st)
        if self._done(st):
            self.pending.resolve_ids([order_id], f"finished at Zerodha ({str(st.get('status')).lower()})")
        return st

    @staticmethod
    def _differs(a: dict, b: dict) -> bool:
        """Two answers about one order disagree on what it may still sell or buy: its side, its
        quantity, what it filled, what is pending or cancelled (a field neither shows is 0)."""
        if str(a.get("transaction_type") or "").upper() != str(b.get("transaction_type") or "").upper():
            return True
        for k in ("quantity", "filled_quantity", "pending_quantity", "cancelled_quantity"):
            if int(Decimal(str(a.get(k) or 0))) != int(Decimal(str(b.get(k) or 0))):
                return True
        return False

    async def room_to_sell(self, exchange: str, tradingsymbol: str, prefix: Optional[str] = None) -> Optional[int]:
        """What more may be sold of this option: what Zerodha holds (its position and its order
        list must both show at least this) less every sell order still working on it (any tag,
        stop or limit). prefix: the call's tag prefix: also at most what that call's own orders
        still hold (see ownership: never what someone else bought) less its own sell orders
        working, from the same read. None when Zerodha cannot be read, or the list is stale: it
        leaves out what was seen before, or an order it shows working reads differently by its
        id (finished, filled further, or its quantity changed: a sell by hand modified), or the
        list read once more at the end shows anything on the option changed meanwhile."""
        try:
            orders, positions = await self.snapshot(check={(exchange, tradingsymbol, self.s.product)})
        except Exception:                 # noqa: BLE001
            return None
        if self.stale(orders, tradingsymbol):
            return None                   # it leaves out executions or working orders already seen
        if (exchange, tradingsymbol, self.s.product) in unknown_owners(orders, positions):
            return None                   # the trade book shows executions the list does not explain
        pos = broker_quantity(positions, exchange, tradingsymbol, self.s.product)
        book = held_by_orders(orders, positions, exchange, tradingsymbol, self.s.product)
        if pos is None or book is None:
            return None
        live = [o for o in orders if (o or {}).get("tradingsymbol") == tradingsymbol and o.get("exchange") == exchange
                and o.get("product") == self.s.product and not self._done(o)]
        for o in live:                    # each order the list shows working, read by its own id:
            try:                          # a list older than an order's own state is not used
                st = await self._state(str(o.get("order_id")))
                if self._done(st) or self._differs(st, o):
                    return None
            except Exception:             # noqa: BLE001
                return None
        sells = [o for o in live if str(o.get("transaction_type") or "").upper() == "SELL"]
        room = min(pos, book) - sum(_pending(o) for o in sells)
        if prefix is not None:
            who = ownership(orders, positions, exchange, tradingsymbol, self.s.product)
            if who is None:
                return None               # who holds what is not known: nothing sold on it
            mine = sum(_pending(o) for o in sells if str(o.get("tag") or "").startswith(prefix))
            room = min(room, who[0].get(prefix, 0) - mine)
        try:                              # the list once more, last: anything on the option that
            again = await self._whole_list()   # changed while it was read (an order placed, cancelled,
        except Exception:                 # noqa: BLE001 - filled or modified meanwhile) and the
            return None                   # answer is not used
        if not isinstance(again, list) or self._moved(orders, again, exchange, tradingsymbol):
            return None
        return room

    def _moved(self, first, then, exchange: str, tradingsymbol: str) -> bool:
        """Two reads of the order list disagree about this option's orders."""
        def rows(orders):
            return {str(o.get("order_id")): o for o in orders if isinstance(o, dict)
                    and o.get("tradingsymbol") == tradingsymbol and o.get("exchange") == exchange
                    and o.get("product") == self.s.product}
        a, b = rows(first), rows(then)
        if set(a) != set(b):
            return True
        try:
            return any(self._done(a[k]) != self._done(b[k]) or self._differs(a[k], b[k]) for k in a)
        except (TypeError, ValueError, ArithmeticError):
            return True

    async def funds(self, c: Optional[Contract] = None) -> Optional[Decimal]:
        """Own cash free. c: the option about to be bought: this read must show it free too
        (AlreadyHeld otherwise; BrokerError when it cannot tell): every read before a buy must."""
        margins, positions = await self.rest.margins(), await self.rest.positions()
        orders = await self._whole_list()
        orders = await self._with_fills(orders, traded(orders) if c is not None and isinstance(orders, list) else ())
        if c is not None and self._taken(orders, positions, c):
            raise AlreadyHeld(f"Zerodha shows {c.tradingsymbol} held or an order on it working")
        return own_uncommitted_cash(margins, positions, orders)

    def _taken(self, orders, positions, c: Contract) -> bool:
        """One read: does it show this option held, or any order on it still working? Raises
        BrokerError when it cannot tell (unreadable, or stale anywhere in the account: a buy is
        never made on an answer the trader could not then protect or sell by)."""
        if self.stale(orders):
            raise BrokerError("Zerodha's order list leaves out orders already seen: no buy on a stale answer")
        for ex, sym, product in unknown_owners(orders, positions):
            raise BrokerError(f"Zerodha's executions of {sym} and its order list do not agree yet: who sold what "
                              f"(and the day's result) is unsure, no buy until they do")
        pos = broker_quantity(positions, c.exchange, c.tradingsymbol, self.s.product)
        book = held_by_orders(orders, positions, c.exchange, c.tradingsymbol, self.s.product)
        if pos is None or book is None:
            raise BrokerError("Zerodha's position or order list cannot be read")
        return pos != 0 or book != 0 or any((o or {}).get("tradingsymbol") == c.tradingsymbol
                                            and o.get("exchange") == c.exchange and not self._done(o)
                                            for o in orders)

    def note_read(self, snap: tuple, began: float) -> None:
        """Keep a whole read, snapshot(check=True), as the first of the two before a buy."""
        self.early = (snap[0], snap[1], began, self.mono())

    def _early_free(self, c: Contract) -> bool:
        """The routine read is recent and shows this option free. Anything else (none, old, stale
        since, unreadable, or showing it taken) is False: two new reads are made, as without it."""
        if self.early is None or self.mono() - self.early[2] > self.s.early_read_sec:
            return False
        try:
            return not self._taken(self.early[0], self.early[1], c)
        except Exception:             # noqa: BLE001 - any doubt: read twice again
            return False

    async def holds_other(self, c: Contract) -> bool:
        """Before a buy (the last check before it is sent): is this option already taken in the
        account? True when Zerodha's position or its order list shows any of it held, or any
        order on it is still working (an earlier buy that may yet fill, any sell). Two reads at
        least a second apart must both show it free: the first may be the routine read already
        made (note_read), the second is always made here, last before the order. Raises BrokerError (no buy now, asked again later)
        when Zerodha cannot be read or its order list is stale. Both reads check every option the
        trader has orders on against Zerodha's trade book (unexplained executions: no buy)."""
        self.last_read = None
        for n in range(2):
            if n == 0 and self._early_free(c):
                rest = self.s.read_gap_sec - (self.mono() - self.early[3])
                if rest > 0:
                    await self.sleep(rest)
                continue
            orders, positions = await self.snapshot(check=True)
            if self._taken(orders, positions, c):
                return True
            if n == 0:
                await self.sleep(self.s.read_gap_sec)
        self.last_read = (orders, positions)  # the trader books from it before buying (day loss limit)
        return False

    # ---------------------------------------------------------------- helpers
    async def _find_by_tag(self, tag: str) -> Optional[str]:
        for _ in range(5):
            try:
                hits = [o for o in await self._orders()
                        if (o or {}).get("tag") == tag or tag in ((o or {}).get("tags") or [])]
                if hits:
                    return str(max(hits, key=lambda o: str(o.get("order_timestamp") or ""))["order_id"])
            except KiteError:
                pass
            await self.sleep(1.0)
        return None

    async def _place(self, tag: str, **kw) -> Optional[str]:
        """Place; on an unclear reply find the order by its tag. None = surely no order exists;
        OrderUnclear = it may exist (the reply was lost and the tag lookup found nothing).

        Two gates, both before anything is sent (OrderBlocked):
          1. no order while an earlier order on the option is unsettled (see MemoryPending);
          2. a sell order (stop or limit) only if it fits: its quantity plus every sell order
             still working on the option at most what Zerodha holds, and its quantity plus its
             call's own sell orders working at most what that call's own orders still hold
             (one fresh read for both; up to three reads a second apart). Whatever any other
             code decides, the sell orders working can never add up to more than is held, so
             they can never sell the account short, and a call never sells what someone else
             bought (also when that happened just before this read).
        Write-ahead: the order is recorded before it is sent; the reply only adds its id."""
        sym = kw["tradingsymbol"]
        if self.pending.open(sym):
            raise OrderBlocked(f"an earlier order on {sym} is not settled yet: no new order until it is")
        if str(kw.get("side")).upper() == "SELL":
            room = None
            for n in range(3):
                room = await self.room_to_sell(kw["exchange"], sym, tag[:len(tag_prefix("x"))])
                if room is not None and kw["quantity"] <= room:
                    break
                if n < 2:
                    await self.sleep(1.0)
            else:
                raise OrderBlocked(f"a sell order for {kw['quantity']} of {sym} would exceed what is held less "
                                   f"the sell orders working ({'unreadable' if room is None else room})")
        self.pending.add(tag, tag[len(tag_prefix("x"))], kw["quantity"], sym)
        try:
            oid = await self.rest.place(tag=tag, product=self.s.product, **kw)
        except KiteError as exc:
            if exc.certainty != "AMBIGUOUS":
                self.pending.resolve(tag, "refused")
                self.log(f"order refused: {exc}")
                self.refusal = str(exc)
                return None
            self.log(f"unclear order reply ({exc}); looking it up by its tag")
            oid = await self._find_by_tag(tag)          # (a list that shows it records its id)
            if oid is None:
                raise OrderUnclear(f"order {tag}: Zerodha's reply was lost and the order is not in its list")
            return oid
        self.pending.known(tag, str(oid))           # settled later: finished, or taken over by its trade
        return oid

    def _unknown_outcome(self, tag: str, oid: str, qty: int, c: Contract) -> None:
        """An order placed (its id known) whose final state could not be read: unclear until it
        shows in the order list."""
        self.pending.add(tag, tag[len(tag_prefix("x"))], qty, c.tradingsymbol, oid)

    async def _wait_done(self, order_id: str, seconds: float) -> dict:
        """Read the order until COMPLETE / CANCELLED / REJECTED or the time is up; the last state read."""
        waited, st, early = 0.0, {}, EARLY_READS
        while True:
            seen = self._heard(order_id)
            try:
                st = await self._state(order_id) or st
            except KiteError:
                pass
            if self._done(st) or waited >= seconds:
                return st
            nap = await self._nap(order_id, seen, early)
            early -= nap < self.s.poll_sec
            waited += nap

    @staticmethod
    def _done(st: dict) -> bool:
        return str((st or {}).get("status") or "").upper() in DONE_STATUSES

    async def _cancel_and_settle(self, order_id: str) -> dict:
        try:
            await self.rest.cancel(order_id)
        except KiteError as exc:
            self.log(f"cancel {order_id}: {exc}")        # often "already complete": read below
        st = await self._wait_done(order_id, self.s.settle_sec)
        if not self._done(st):
            raise BrokerError(f"order {order_id} is still {st.get('status')} after cancelling")
        return st

    @staticmethod
    def _filled(st: dict) -> tuple:
        qty = int((st or {}).get("filled_quantity") or 0)
        return qty, Decimal(str((st or {}).get("average_price") or 0))

    async def _settle_tagged(self, call_id: str, kinds: str, counted, cancel: bool = True,
                             into: Optional[Fill] = None) -> Fill:
        """Cancel this call's working orders of these kinds (B buy, S stop, X sell) and return
        what every not-yet-counted one of them filled. cancel=False: only the finished ones,
        working orders are left alone. into: add to this fill as it goes (so what was already
        cancelled is known even if a later step fails)."""
        prefix = tag_prefix(call_id)
        fill = into if into is not None else Fill()
        for o in await self._orders():
            tag, oid = str((o or {}).get("tag") or ""), str((o or {}).get("order_id"))
            if not (tag.startswith(prefix) and len(tag) > len(prefix) and tag[len(prefix)] in kinds):
                continue
            fill.tags.add(tag)
            if oid in counted:
                continue
            if self._done(o):
                st = o
            elif cancel:
                if tag[len(prefix)] == "S":
                    fill.stop_cancelled = True     # set before: a cancel that ends unclear counts as done
                st = await self._cancel_and_settle(oid)
            else:
                continue
            got, avg = self._filled(st)
            fill.add(got, avg, oid)
        return fill

    # ---------------------------------------------------------------- buy
    async def buy(self, c: Contract, qty: int, limit: Decimal, q: Quote, call_id: str, attempt: int) -> Fill:
        fill = Fill()
        oid = await self._place(order_tag(call_id, "B", attempt), exchange=c.exchange, tradingsymbol=c.tradingsymbol,
                                side="BUY", quantity=qty, order_type="LIMIT", price=limit)
        if oid is None:
            fill.notes.append(f"buy refused: {self.refusal}")
            return fill
        st = await self._wait_done(oid, self.s.buy_wait_sec)
        if not self._done(st):
            try:
                st = await self._cancel_and_settle(oid)
            except BrokerError:
                self._unknown_outcome(order_tag(call_id, "B", attempt), oid, qty, c)
                raise
        got, avg = self._filled(st)
        fill.add(got, avg, oid)
        if got < qty:
            fill.notes.append(f"buy {st.get('status')}: {got} of {qty} filled"
                              + (f" ({st.get('status_message')})" if st.get("status_message") else ""))
        return fill

    async def recover_buy(self, c: Contract, call_id: str, counted, held_before: int = 0,
                          expect: Optional[str] = None) -> Fill:
        """What this call's buy orders filled (working ones are cancelled and settled first).
        Raises, so the trader asks again, while it cannot be concluded: the position cannot be
        read, the position is more than the whole order list explains (any order, any tag: an
        order still unseen), the list is stale, or the order tagged `expect` (an unclear one) is
        not in the order list yet. Nothing is ever taken without its order: the order is what
        is counted. (held_before is no longer used.)"""
        fill = await self._settle_tagged(call_id, "B", counted)
        if expect is not None and expect not in fill.tags:
            raise BrokerError("the unclear buy order is not in Zerodha's order list yet")
        orders, positions = await self.snapshot()
        held = broker_quantity(positions, c.exchange, c.tradingsymbol, self.s.product)
        book = held_by_orders(orders, positions, c.exchange, c.tradingsymbol, self.s.product)
        if held is None or book is None:
            raise BrokerError("cannot read the Zerodha position to check the buy")
        if self.stale(orders, c.tradingsymbol):
            raise BrokerError("Zerodha's order list leaves out orders already seen: waiting for it")
        if held > book:                   # (any order, any tag: a holding bought elsewhere is explained)
            raise BrokerError(f"Zerodha holds {held} but its order list adds up to only {book}: waiting for "
                              f"the order list")
        return fill

    # ---------------------------------------------------------------- stop order
    def _stop_limit(self, c: Contract, stop: Decimal) -> Decimal:
        gap = max(Decimal(1), stop * self.s.stop_limit_gap)
        return max(c.tick, to_tick(stop - gap, c.tick))

    async def protect(self, c: Contract, qty: int, stop: Decimal, call_id: str, attempt: int) -> Optional[str]:
        """A stop order (never while an earlier order on the option is unclear: see _place)."""
        return await self._place(self.new_tag(call_id, "S"), exchange=c.exchange,
                                 tradingsymbol=c.tradingsymbol, side="SELL", quantity=qty, order_type="SL",
                                 price=self._stop_limit(c, stop), trigger_price=stop)

    async def _adoptable_stop(self, c: Contract, call_id: str) -> Optional[str]:
        """A stop order of this call already working at Zerodha that its trade has not taken
        over (its reply was lost, or the trader stopped before saving it): known by its id from
        the unsettled orders, else found in the order list."""
        prefix = tag_prefix(call_id) + "S"
        for row in self.pending.open(c.tradingsymbol):
            if row["order_id"] and row["tag"].startswith(prefix):
                try:
                    if not self._done(await self._state(row["order_id"])):
                        return row["order_id"]
                except KiteError:
                    raise OrderBlocked(f"stop order {row['order_id']} cannot be read: nothing placed")
        return await self._working_stop(call_id)

    async def move_protect(self, c: Contract, qty: int, order_id: Optional[str], stop: Decimal, call_id: str,
                           attempt: int) -> Optional[str]:
        """Zerodha's stop order at this level. With no stop order on record, one of this call's
        stop orders already working is taken over and moved (never a second one next to it)."""
        if order_id is None:
            order_id = await self._adoptable_stop(c, call_id)
            if order_id is None:
                return await self.protect(c, qty, stop, call_id, attempt)
        try:
            await self.rest.modify(order_id, price=self._stop_limit(c, stop), trigger_price=stop)
            return order_id
        except KiteError as exc:
            self.log(f"stop order move refused: {exc}")
            if exc.status == 429:          # too many requests: the order works on where it was, and the
                return order_id            # 5 s check moves it (never cancelled over a busy moment)
        try:
            st = await self._state(order_id)
        except KiteError:
            return order_id
        if self._at_trigger(st, stop):     # already there (moved by the 5 s check meanwhile)
            return order_id
        if str(st.get("status") or "").upper() in ("CANCELLED", "REJECTED") and not self._filled(st)[0]:
            return await self.protect(c, qty, stop, call_id, attempt)
        if self._done(st) or self.unclear(c.tradingsymbol):
            return order_id                # filled (seen by the trader), or no new order may go out now
        # still working at the old level (e.g. Zerodha's limit on modifications): cancel it and
        # place it again at the new level, once the cancel is confirmed with nothing sold
        try:
            st = await self._cancel_and_settle(order_id)
        except BrokerError as exc:
            self.log(f"stop order {order_id} not replaced: {exc}")
            return order_id
        if self._filled(st)[0]:
            return order_id                # it sold meanwhile: the trader books it
        return await self.protect(c, qty, stop, call_id, attempt)

    def _at_trigger(self, st: dict, stop: Decimal) -> bool:
        try:
            return not self._done(st) and Decimal(str(st.get("trigger_price"))) == stop
        except InvalidOperation:
            return False

    async def _working_stop(self, call_id: str) -> Optional[str]:
        """The newest of this call's stop orders still working at Zerodha (None if none)."""
        prefix = tag_prefix(call_id)
        hits = [o for o in await self._orders()
                if str((o or {}).get("tag") or "").startswith(prefix + "S") and not self._done(o)]
        if not hits:
            return None
        return str(max(hits, key=lambda o: str(o.get("order_timestamp") or ""))["order_id"])

    async def ensure_protect(self, c: Contract, qty: int, stop: Decimal, call_id: str,
                             attempt: int) -> Optional[str]:
        """A stop order for a held trade that has none on record: adopt one of this call's
        stop orders still working (e.g. placed just before a restart), else place one."""
        return await self._working_stop(call_id) or await self.protect(c, qty, stop, call_id, attempt)

    async def stop_check(self, order_id: Optional[str], counted) -> StopState:
        """Zerodha's view of the stop order. Raises when it cannot be read."""
        if not order_id:
            return StopState("NONE")
        st = await self._state(order_id)
        status = str(st.get("status") or "").upper()
        if not status:
            raise BrokerError(f"stop order {order_id}: no state from Zerodha")
        fill = None
        got, avg = self._filled(st)
        if self._done(st) and got > 0 and order_id not in counted:
            fill = Fill()
            fill.add(got, avg, order_id)
        if status in DONE_STATUSES:
            return StopState(status, fill, str(st.get("status_message") or "")[:120])
        trig = st.get("trigger_price")
        return StopState("WORKING", pending=_pending(st), trigger=None if trig is None else Decimal(str(trig)),
                         confirmed=status in CONFIRMED_WORKING, raw=status.lower())

    async def confirm_stop(self, order_id: Optional[str], counted, wait: float = 3.0,
                           trigger: Optional[Decimal] = None) -> StopState:
        """The stop order's state once Zerodha has settled it: accepted and working, or
        finished (e.g. rejected a moment after it arrived). Status UNKNOWN when it cannot be
        read; WORKING with confirmed=False when it is still being validated after `wait` s.
        trigger: where it was just put. Zerodha's own order message saying so is enough (_told)."""
        waited, last, early, why = 0.0, StopState("UNKNOWN"), EARLY_READS, None
        while True:
            told = self._told(order_id, trigger)
            if told is not None:
                return told
            seen = self._heard(order_id)
            try:
                last = await self.stop_check(order_id, counted)
            except Exception as exc:      # noqa: BLE001 - read again
                why = f"{type(exc).__name__}: {exc}"
            if last.status != "UNKNOWN" and (last.status != "WORKING" or last.confirmed) or waited >= wait:
                if last.status == "UNKNOWN":
                    self.log(f"stop order {order_id} could not be read for {wait:g} s ({why})")
                return last
            nap = await self._nap(order_id, seen, early)
            early -= nap < self.s.poll_sec
            waited += nap

    # ---------------------------------------------------------------- reconciliation
    async def snapshot(self, check=False) -> tuple:
        """One read of Zerodha's order list (made whole by order id: _whole_list) and positions.
        Raises when either cannot be read."""
        orders = await self._whole_list()
        orders = await self._with_fills(orders, (traded(orders) if check is True else set(check or ()))
                                        if isinstance(orders, list) else set())
        positions = await self.rest.positions()
        if not isinstance(orders, list) or broker_quantity(positions, "", "", self.s.product) is None:
            raise BrokerError("Zerodha's order list or positions are unreadable")
        return orders, positions

    async def _with_fills(self, orders, check=()):
        """The order list with each order's own executions attached where ownership needs them
        (see needs_fills), and these options (check) checked against the trade book both ways:
        read from Zerodha's trade book only then. If it cannot be read, those options' ownership
        is unknown (attach_fills)."""
        keys = needs_fills(orders)
        if not keys and not check:
            return orders
        try:
            trades = await self.rest.trades()
        except Exception as exc:          # noqa: BLE001 - ownership unknown: nothing done on it
            self.log(f"Zerodha's trade book unreadable: {exc}")
            trades = None
        return attach_fills(orders, trades, keys, check)

    def unsure(self, snap: tuple, c: Contract) -> bool:
        """Who holds what of this option cannot be worked out from this read (the trade book
        and the order list disagree, or the trade book is unreadable)."""
        return (c.exchange, c.tradingsymbol, self.s.product) in unknown_owners(*snap)

    def call_view(self, snap: tuple, c: Contract, call_id: str, counted) -> CallView:
        orders, positions = snap
        prefix = tag_prefix(call_id)
        view = CallView(broker_quantity(positions, c.exchange, c.tradingsymbol, self.s.product), Fill(), Fill(),
                        held_by_orders(orders, positions, c.exchange, c.tradingsymbol, self.s.product))
        latest_gone = None
        for o in sorted(orders, key=lambda o: str((o or {}).get("order_timestamp") or "")):
            tag, oid = str((o or {}).get("tag") or ""), str((o or {}).get("order_id"))
            if not (tag.startswith(prefix) and len(tag) > len(prefix)):
                continue
            kind = tag[len(prefix)]
            if kind not in "BSX":
                continue
            if not self._done(o):
                if kind == "B":
                    view.working_buy += _pending(o)
                elif kind == "X":
                    view.working_sell += _pending(o)
                else:
                    view.stops.append((oid, _pending(o)))
                    if o.get("trigger_price") is not None:
                        view.triggers[oid] = Decimal(str(o["trigger_price"]))
                continue
            view.done_tags.add(tag)
            if kind == "S" and str(o.get("status") or "").upper() in ("CANCELLED", "REJECTED"):
                latest_gone = o
            if oid in counted:
                continue
            got, avg = self._filled(o)
            (view.bought if kind == "B" else view.sold).add(got, avg, oid)
        if latest_gone is not None:
            view.stop_why = (str(latest_gone.get("status") or "").lower()
                             + (f": {latest_gone.get('status_message')}" if latest_gone.get("status_message") else ""))
        who = ownership(orders, positions, c.exchange, c.tradingsymbol, self.s.product)
        if who is not None:
            view.own = who[0].get(prefix, 0)
            for oid, qty, avg in who[1].get(prefix, []):
                if oid not in counted:
                    view.outside.add(qty, avg, oid)
        return view

    async def cancel_buys(self, call_id: str, counted) -> Fill:
        """Cancel this call's buy orders still working (a call no longer buying); what they filled."""
        return await self._settle_tagged(call_id, "B", counted)

    async def cancel_stops(self, order_ids) -> Fill:
        """Cancel these stop orders; what they sold meanwhile (a stop that triggered)."""
        fill = Fill()
        for oid in order_ids:
            st = await self._cancel_and_settle(oid)
            got, avg = self._filled(st)
            fill.add(got, avg, oid)
        return fill

    async def stop_order_fill(self, order_id: Optional[str], counted) -> Optional[Fill]:
        """A Fill once Zerodha's stop order has completely sold; None otherwise."""
        if not order_id or order_id in counted:
            return None
        st = await self._state(order_id)
        if str(st.get("status") or "").upper() != "COMPLETE":
            return None
        got, avg = self._filled(st)
        if got <= 0:
            return None
        fill = Fill()
        fill.add(got, avg, order_id)
        return fill

    # ---------------------------------------------------------------- sell
    async def sell(self, c: Contract, qty: int, quote_fn: Callable[[], Optional[Quote]], call_id: str,
                   counted, round_no: int = 0, restop: Optional[Decimal] = None, stops=(), known=()) -> Fill:
        """Sell qty (what the trade still holds). counted: order ids already counted for it;
        round_no: how many sells were tried before (keeps each order's tag distinct);
        restop: the trade's stop, to protect again whatever this sell could not sell;
        stops: the stop order ids the trader knows of, cancelled by id before selling even if
        Zerodha's order list leaves them out (a lagging list must never leave a stop working on
        a position that is sold).

        Zerodha's stop order is cancelled only when there is a live price to sell at, so a
        price-feed gap never leaves the position without it. If anything fails after the stop
        order was cancelled, the error does not escape: what is still held gets a stop order
        again and fill.left says how much. fill.left > 0 means still held."""
        fill = Fill(left=qty)
        try:
            await self._sell_into(fill, c, qty, quote_fn, call_id, counted, round_no, stops, known)
        except Exception as exc:              # noqa: BLE001
            if not fill.stop_cancelled:
                raise                         # nothing cancelled: Zerodha's stop order still protects
            fill.notes.append(f"the sell broke off ({type(exc).__name__}: {exc})")
            fill.left = max(0, fill.left)
        if fill.left > 0 and fill.stop_cancelled and restop is not None:
            await self._protect_again(fill, c, call_id, round_no, restop, set(known) | set(fill.filled_ids))
        return fill

    @staticmethod
    def missing(orders, known) -> set:
        """Order ids the trader has counted that Zerodha's order list leaves out (a lagging list)."""
        return order_ids(known) - {str((o or {}).get("order_id")) for o in orders}

    async def held_sure(self, c: Contract, known=(), call_id: Optional[str] = None) -> Optional[int]:
        """What Zerodha holds in this option when its position and its order list agree (one
        read of both) and the list has every order the trader counted (known); None otherwise
        (a lagging, partial or empty answer: two stale answers can agree on 0). call_id: at
        most what that call's own orders still hold (never what someone else bought: see
        ownership)."""
        read = await self._sure_read(c, known, call_id)
        return None if read is None else read[0]

    async def _sure_read(self, c: Contract, known=(), call_id: Optional[str] = None) -> Optional[tuple]:
        """held_sure, with the order list it was read from: (held, orders)."""
        try:
            orders, positions = await self.snapshot()
        except Exception:                 # noqa: BLE001
            return None
        if self.missing(orders, known) or self.stale(orders, c.tradingsymbol):
            return None
        pos = broker_quantity(positions, c.exchange, c.tradingsymbol, self.s.product)
        book = held_by_orders(orders, positions, c.exchange, c.tradingsymbol, self.s.product)
        if pos is None or pos != book:
            return None
        if call_id is not None:
            who = ownership(orders, positions, c.exchange, c.tradingsymbol, self.s.product)
            if who is None:
                return None
            pos = min(pos, max(0, who[0].get(tag_prefix(call_id), 0)))
        return pos, orders

    async def _sell_into(self, fill: Fill, c: Contract, qty: int, quote_fn, call_id: str, counted,
                         round_no: int, stops=(), known=()) -> None:
        await self._settle_tagged(call_id, "SX", counted, cancel=False, into=fill)    # already sold?
        if fill.qty:
            fill.notes.append(f"{fill.qty} already sold by an earlier order")
        fill.left = qty - fill.qty
        if fill.left <= 0:
            fill.left = 0
            return
        if self.unclear(c.tradingsymbol):
            fill.notes.append("an earlier order's reply was lost and it is not in Zerodha's order list yet: "
                              "nothing touched until it shows")
            return
        held = await self.held_sure(c, known, call_id)   # before touching the stop order: a consistent read
        if held is None:
            fill.notes.append("Zerodha's position and order list disagree (or cannot be read): nothing "
                              "touched, Zerodha's stop order left in place")
            return
        if held > 0 and self._price(quote_fn) is None:
            fill.notes.append("no live price: nothing sold, Zerodha's stop order left in place")
            return
        fill.steps.append(["checked", self.mono()])
        before = fill.qty
        await self._settle_tagged(call_id, "SX", set(counted) | set(fill.ids), into=fill)   # cancel working ones
        prefix = tag_prefix(call_id)
        known_ids = [r["order_id"] for r in self.pending.open(c.tradingsymbol)
                     if r["order_id"] and r["tag"].startswith(prefix) and r["kind"] in "SX"]
        for sid in list(stops) + known_ids:   # known by id: cancelled even when the order list leaves it out
            if sid and sid not in counted and sid not in fill.ids:
                fill.stop_cancelled = True
                st = await self._cancel_and_settle(sid)
                got, avg = self._filled(st)
                fill.add(got, avg, sid)
        if fill.qty > before:
            fill.notes.append(f"{fill.qty - before} sold while cancelling the working orders")
        fill.steps.append(["stop gone", self.mono()])
        fill.cap, fill.cap_from = held, before              # at most held, less what sells from here, is left
        fill.left = qty - fill.qty
        if fill.left <= 0:
            fill.left = 0
            return
        now = await self.held_sure(c, set(known) | set(fill.filled_ids), call_id)   # again after the cancels
        if now is None:
            fill.notes.append("Zerodha's position and order list disagree after the cancel: not selling blind")
            return
        if now < fill.left:
            fill.notes.append(f"Zerodha shows {now} held, expected {fill.left}")
            fill.left = max(0, now)
        await self._sell_ladder(fill, c, quote_fn, call_id)

    async def _sell_ladder(self, fill: Fill, c: Contract, quote_fn, call_id: str) -> None:
        """Limit sells for fill.left at the bid, each priced lower than the one before."""
        for attempt in range(1, self.s.sell_attempts + 1):
            if fill.left <= 0:
                break
            base = self._price(quote_fn)
            if base is None:
                fill.notes.append("the live price stopped during the sell")
                break
            fill.last_price = base
            step = min(self.s.sell_step * attempt, self.s.sell_step_max)
            price = max(c.tick, to_tick(base * (1 - step), c.tick))
            tag = self.new_tag(call_id, "X")
            oid = await self._place(tag, exchange=c.exchange,
                                    tradingsymbol=c.tradingsymbol, side="SELL", quantity=fill.left,
                                    order_type="LIMIT", price=price)
            fill.steps.append([f"order {attempt} sent" if oid else f"order {attempt} refused", self.mono()])
            if oid is None:
                await self.sleep(1.0)
                continue
            st = await self._wait_done(oid, self.s.sell_wait_sec)
            if not self._done(st):
                try:
                    st = await self._cancel_and_settle(oid)
                except BrokerError:
                    self._unknown_outcome(tag, oid, fill.left, c)
                    raise
            got, avg = self._filled(st)
            fill.add(got, avg, oid)
            fill.steps.append([f"order {attempt} done", self.mono()])
            fill.left -= got

    # ---------------------------------------------------------------- sell some, keep the rest
    async def sell_part(self, c: Contract, qty: int, keep: int, quote_fn: Callable[[], Optional[Quote]], call_id: str,
                        counted, stop_order: Optional[str] = None, stop: Optional[Decimal] = None, round_no: int = 0,
                        known=()) -> Fill:
        """Sell qty of the qty + keep units the trade holds. Zerodha's stop order is made smaller first, so it covers what
        stays the whole time and the units to sell are free to be sold (two sell orders for the same units would sell the
        account short). When Zerodha does not make it smaller, it is cancelled, and placed again after the sale for all that is
        still held (at `stop`). Whatever is unclear, nothing is touched and fill.left says so: the trader tries again.

        A stop order that has triggered meanwhile is left alone; what finished orders sold is in the fill (it can be more than
        qty). fill.left: units of qty still to sell. fill.stop_cancelled: fill.stop_order is the stop order now (or None)."""
        fill = Fill(left=qty)
        try:
            await self._sell_part_into(fill, c, qty, keep, quote_fn, call_id, counted, stop_order, stop, known)
        except Exception as exc:              # noqa: BLE001
            if not fill.stop_cancelled:
                raise                         # Zerodha's stop order still protects what stays
            fill.notes.append(f"the sell broke off ({type(exc).__name__}: {exc})")
        fill.left = max(0, fill.left)
        if fill.stop_cancelled:               # one again for all that is still held
            left, fill.left = fill.left, keep + fill.left
            await self._protect_again(fill, c, call_id, round_no, stop, set(known) | set(fill.filled_ids))
            fill.left = left
        return fill

    async def _sell_part_into(self, fill: Fill, c: Contract, qty: int, keep: int, quote_fn, call_id: str, counted,
                              stop_order: Optional[str], stop: Decimal, known=()) -> None:
        read = await self._sure_read(c, known, call_id)
        if self.unclear(c.tradingsymbol):
            fill.notes.append("an earlier order's reply was lost and it is not in Zerodha's order list yet: "
                              "nothing touched until it shows")
            return
        if read is None or read[0] != qty + keep:   # sold meanwhile? That is counted first, then what is left is worked out again
            await self._settle_tagged(call_id, "SX", counted, cancel=False, into=fill)
            fill.left = qty - fill.qty
            fill.notes.append(f"{fill.qty} already sold by an earlier order" if fill.qty else
                              "Zerodha's position and order list disagree (or cannot be read): nothing touched" if read is None
                              else f"Zerodha shows {read[0]} held, expected {qty + keep}: nothing touched")
            return
        if self._price(quote_fn) is None:
            fill.notes.append("no live price: nothing sold, Zerodha's stop order left in place")
            return
        fill.steps.append(["checked", self.mono()])
        prefix, stops, selling = tag_prefix(call_id), {}, False
        for o in read[1]:
            if str((o or {}).get("tag") or "").startswith(prefix) and not self._done(o):
                if str(o["tag"])[len(prefix):len(prefix) + 1] == "S":
                    stops[str(o["order_id"])] = o
                else:
                    selling = True
        if selling:                           # an earlier try still working: it ends first, then all is looked at again
            await self._settle_tagged(call_id, "X", set(counted) | set(fill.ids), into=fill)
            fill.left = qty - fill.qty
            fill.notes.append("an earlier sell order was still working: cancelled first")
            return
        if stop_order and stop_order not in stops and stop_order not in counted:
            st = await self._state(stop_order)     # (the list leaves it out)
            if self._done(st):
                fill.notes.append("Zerodha's stop order has just finished: looked at first")
                return
            stops[stop_order] = st
        if len(stops) > 1 or any(int(o.get("filled_quantity") or 0) or str(o.get("status") or "").upper() == "OPEN"
                                 for o in stops.values()):
            fill.notes.append("Zerodha's stop order is selling, or there are two of them: nothing touched")
            return
        for oid, o in stops.items():
            if _pending(o) > keep and not await self._shrink_stop(c, oid, keep, stop):
                fill.notes.append("Zerodha did not make the stop order smaller: cancelled, and placed again after the sale")
                fill.stop_cancelled = True    # set before: a cancel that ends unclear counts as done
                fill.cap, fill.cap_from = qty + keep, 0
                got, avg = self._filled(await self._cancel_and_settle(oid))
                fill.add(got, avg, oid)
                fill.left = qty - fill.qty
        fill.steps.append(["stop smaller", self.mono()])
        await self._sell_ladder(fill, c, quote_fn, call_id)

    async def _shrink_stop(self, c: Contract, order_id: str, keep: int, stop: Decimal) -> bool:
        """Zerodha's stop order for only `keep` units, at this stop. True once Zerodha's own state shows it waiting with no
        more than that. False: refused, not shown in time, or the order is no longer waiting."""
        refused = False
        try:
            await self.rest.modify(order_id, price=self._stop_limit(c, stop), trigger_price=stop, quantity=keep)
        except KiteError as exc:
            self.log(f"stop order {order_id} not made smaller: {exc}")
            refused = exc.certainty != "AMBIGUOUS"
        waited, early = 0.0, EARLY_READS
        while True:
            seen = self._heard(order_id)
            try:
                st = await self._state(order_id)
            except KiteError:
                st = {}
            if self._done(st):
                return False
            if str(st.get("status") or "").upper() == "TRIGGER PENDING" and _pending(st) <= keep:
                return True
            if refused or waited >= self.s.shrink_sec:
                return False
            nap = await self._nap(order_id, seen, early)
            early -= nap < self.s.poll_sec
            waited += nap

    async def _protect_again(self, fill: Fill, c: Contract, call_id: str, round_no: int, restop: Decimal,
                             known=()) -> None:
        """A stop order again for what Zerodha still holds, less this call's sell orders still
        working: never for more (a sell may have filled even though its reply was lost)."""
        trigger, last = restop, fill.last_price
        if last is not None and last <= restop:            # already below the stop: just under the market
            trigger = max(c.tick, to_tick(last - max(Decimal(1), last * self.s.stop_limit_gap), c.tick))
        try:
            snap = await self.snapshot()
            view = self.call_view(snap, c, call_id, set())
            sure = min(view.held or 0, view.book if view.book is not None else 0)   # both must agree
            if view.own is not None:
                sure = min(sure, max(0, view.own))   # never a stop on what someone else bought
            if self.missing(snap[0], known) or self.stale(snap[0], c.tradingsymbol):
                view.held = None          # a lagging list: not a consistent read
            if view.held != view.book and fill.cap is not None:   # a lagging read: the consistent one before
                sure = max(0, fill.cap - (fill.qty - fill.cap_from))  # the cancel, less all sold since
        except Exception as exc:              # noqa: BLE001 - the trader's 5 s check tries again
            if fill.cap is None:
                fill.notes.append(f"Zerodha unreadable ({exc}): no stop order placed blind")
                return
            view, sure = CallView(None, Fill(), Fill()), max(0, fill.cap - (fill.qty - fill.cap_from))
        if self.unclear(c.tradingsymbol):     # a sell or stop whose outcome is unknown may have sold it
            fill.notes.append("an order's outcome is unknown: no stop order placed until it shows")
            return
        qty = min(fill.left, sure - view.working_sell)
        if qty <= 0:
            fill.notes.append(f"Zerodha shows {view.held} held ({view.book} by its order list) and "
                              f"{view.working_sell} on working sell orders: nothing to protect")
            return
        try:
            fill.stop_order = await self.ensure_protect(c, qty, trigger, call_id, 50 + round_no % 50)
        except Exception as exc:              # noqa: BLE001 - reported below; the trader re-checks every 5 s
            fill.stop_order = None
            fill.notes.append(f"stop order not placed again: {type(exc).__name__}: {exc}")
        fill.notes.append(f"stop order in place again for {qty} at {trigger}" if fill.stop_order
                          else f"could not place a stop order again for {qty}")

    @staticmethod
    def _price(quote_fn) -> Optional[Decimal]:
        q = quote_fn()
        return None if q is None else (q.bid or q.ltp)

    @staticmethod
    def _merge(fill: Fill, more: Fill) -> None:
        fill.orders += more.orders - len(order_ids(fill.filled_ids) & order_ids(more.filled_ids))
        fill.qty += more.qty
        fill.value += more.value
        fill.ids.extend(more.ids)
        fill.filled_ids.extend(more.filled_ids)
        fill.stop_cancelled = fill.stop_cancelled or more.stop_cancelled
