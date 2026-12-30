"""Teacher Execution: one lot of the teacher's calls for the partner, in the partner's own Zerodha account.

TE_PARTNER_BUYS: on (default since 30 Dec 2026, the owner's word), trial (everything except the orders: the group reads
what would have been bought) or off. Only the trader in real mode uses it.

One lot, always. Bought is
  * what the owner's account has really bought (never in paper mode), with a limit order at our own buy limit, within a
    minute of our order;
  * a call the owner's account passed over for a reason of its own (no free slot, an open trade in that option, no
    money, SENSEX on the days it is on paper for us: the owner's word of 30 Dec 2026): it is watched here for the partner
    alone, by the same entry rules (TeacherTrade, Trader.refuses_entry).
Nothing is bought when
  * it is the teacher's first buy call of the day (the owner's rule of 29 Dec 2026, for the partner only);
  * the partner holds that option already, in any product, or an order of theirs on it is still working. Two reads of
    their account, a second apart, must both show it free;
  * their free money does not cover the lot, or anything about their account cannot be read for sure;
  * the call is over: our own trade has ended, the teacher deleted it or said to get out, it is too late in the day
    (our own deadlines: 15:00, on the option's expiry day 14:30), the price left the call's range or touched the teacher's
    stop, or our day is stopped by its loss limit.

With the buy goes one stop order at exactly the teacher's SL. It is not moved from here: the partner sells, by changing
that order (Zerodha refuses a second sell order beside it). The order is watched, and cancelled once they no longer hold
what it would sell. PartnerRest, the only connection to that account, lets out a limit buy, the one sell order announced
to it just before, and the cancel of these, nothing else.

At most one buy for each call, ever. It is written down (table tt_partner) before it is sent. When its outcome is not
known, or the trader stopped meanwhile, it is looked up by its tag at Zerodha and never sent a second time.

All of it runs in tasks of its own: our stop order goes out first, our trades never wait for it, and no error here
reaches them. The partner logs in to Kite each morning on Sentinel's page; the engine keeps that login in its data volume
and it is only read here. Orders leave by PARTNER_KITE_ORDER_PROXY_URL, else by the owner's order route: Zerodha takes
them only from an address registered for the partner's app.
"""
from __future__ import annotations

import asyncio
import json
import re
import subprocess
import time
from dataclasses import dataclass
from datetime import datetime
from datetime import time as clock_time
from decimal import Decimal
from typing import Callable, Optional

import teacher_calendar as calendar
from teacher_broker import (TRADER_TAG, BrokerError, Fill, KiteBroker, MemoryPending, OrderUnclear, RealSettings,
                            held_by_orders, order_tag, side_charges, tag_prefix)
from teacher_kite import (DONE_STATUSES, PRODUCTION_DIR, TOKEN_CONTAINER, Contract, KiteConfig, KiteError, KiteRest,
                          broker_quantity, own_uncommitted_cash, read_env_file)
from teacher_parser import STOP_CHANGE
from teacher_trade import ACTIVE, BUY, BUYING, IST, OPEN, WAITING, Quote, offered, sized

SESSION_PATH = "/data/partner_kite_session.json"
OFF, TRIAL, ON = "off", "trial", "on"
WINDOW_SEC = 60                               # their buy leaves within this time of ours, or never
GAP_SEC = 1.0                                 # between the two reads of their account
SETTLE_SEC = 3                                # a call watched for them alone: the pause after a try that sent nothing
LOOK_UP_SEC = 600                             # an unclear buy is looked for this long
LOST_STOP_SEC = 30                            # a stop order whose reply was lost and that never showed: placed again
STOP_ROUNDS = 10                              # rounds of trying to place a stop order (three tries each)
FIRST_CALL = "the teacher's first call of the day is left out for them"
RESERVE = 50                                  # rupees left over, as for our own buys
REMIND_AT = clock_time(9, 10)                 # no login by then: the group is told, once a day
EVENING, CLOSE = clock_time(15, 15), clock_time(15, 30)
# Zerodha's refusal of a stop order at or above the price ("Trigger price for stoploss orders need to be ... lower than the
# LTP for sells"), as in the partner's own order list
ABOVE_THE_PRICE = re.compile(r"trigger price\b.*\blower than the (?:LTP|last traded price)", re.I | re.S)

# tt_partner.state. WATCHING: a call for them alone, nothing sent
WATCHING, CHECKING, SENT, BOUGHT = "WATCHING", "CHECKING", "SENT", "BOUGHT"
NOT_BOUGHT, TRIED, UNCLEAR = "NOT_BOUGHT", "TRIAL", "UNCLEAR"
# tt_partner.stop_state ("": no stop order wanted, or it is over)
PLACE, WORKING = "PLACE", "WORKING"
SCHEMA = """CREATE TABLE IF NOT EXISTS tt_partner(call_id TEXT PRIMARY KEY, day TEXT NOT NULL, what TEXT NOT NULL,
  contract TEXT NOT NULL, levels TEXT NOT NULL, received TEXT NOT NULL, alone INTEGER NOT NULL,
  state TEXT NOT NULL, qty INTEGER NOT NULL DEFAULT 0, limit_price TEXT, filled INTEGER NOT NULL DEFAULT 0,
  value TEXT NOT NULL DEFAULT '0', note TEXT NOT NULL DEFAULT '', stop_state TEXT NOT NULL DEFAULT '', stop_order TEXT,
  stop_note TEXT NOT NULL DEFAULT '', at TEXT NOT NULL, updated TEXT NOT NULL)"""


def rupees(x) -> str:
    return f"₹{Decimal(x):,.2f}"


# =============================================================================== settings
@dataclass(frozen=True)
class PartnerSettings:
    mode: str = OFF
    product: str = "NRML"                     # what the partner always trades with: their own sale must close it
    trouble: str = ""                         # a setting that cannot be used: off, and the group is told

    @classmethod
    def from_env(cls, get: Callable[[str], Optional[str]]) -> "PartnerSettings":
        """Never raises: a mistake here must not keep our own trader from starting."""
        mode, product = ((get(name) or "").strip() for name in ("TE_PARTNER_BUYS", "TE_PARTNER_PRODUCT"))
        mode, product = mode.lower() or ON, product.upper() or "NRML"
        if mode not in (OFF, TRIAL, ON):
            return cls(trouble="TE_PARTNER_BUYS must be off, trial or on")
        if product not in ("NRML", "MIS"):
            return cls(trouble="TE_PARTNER_PRODUCT must be NRML or MIS")
        return cls(mode, product)

    def text(self) -> str:
        """For the start message and the check."""
        if self.trouble:
            return f"Partner buys are OFF, bad setting: {self.trouble}."
        if self.mode == OFF:
            return ""
        return ("Partner: one lot of each NIFTY and SENSEX call is bought for them with real money" if self.mode == ON else
                "Partner on trial, no order is sent: one lot of each NIFTY and SENSEX call would be bought for them") + \
            " from the teacher's second call of the day on, also when SENSEX is on paper for us or our two slots or our money do not allow it, with a stop order at the teacher's SL. They sell themselves."


# =============================================================================== their login and connection
@dataclass(frozen=True)
class Login:
    cfg: KiteConfig
    user: str
    until: datetime
    own_route: bool                           # orders leave by an address of the partner's own

    def __repr__(self) -> str:                # never print secrets
        return f"Login(until={self.until:%d %b %H:%M}, own_route={self.own_route})"


def load_login(now: datetime, production_dir=PRODUCTION_DIR, run=subprocess.run) -> Login:
    """The partner's Kite login of today, as Sentinel's engine keeps it (read only)."""
    env = {**read_env_file(production_dir / ".env"), **read_env_file(production_dir / "python-engine" / ".env")}
    get = lambda name: env.get(name, "").strip()
    key, user = get("PARTNER_KITE_API_KEY"), get("PARTNER_KITE_USER_ID").upper()
    if not key or not user:
        raise KiteError("the partner's Kite app is not set up in Production's .env", certainty="NOT_SENT")
    try:
        res = run(["docker", "exec", TOKEN_CONTAINER, "cat", SESSION_PATH], capture_output=True, timeout=20)
    except (OSError, subprocess.SubprocessError) as exc:
        raise KiteError(f"their Kite login could not be read ({type(exc).__name__})", certainty="NOT_SENT") from None
    if res.returncode != 0:
        missing = b"No such file" in (res.stderr or b"")
        raise KiteError("the partner has not logged in to Kite today" if missing else
                        "their Kite login could not be read (is Docker running?)", certainty="NOT_SENT")
    try:
        kept = json.loads(res.stdout.decode("utf-8"))
        token, whose, until = str(kept["access_token"] or ""), str(kept["user"]).upper(), datetime.fromisoformat(kept["expires_at"])
        over = now >= until
    except (ValueError, KeyError, TypeError):
        raise KiteError("their Kite login is unreadable", certainty="NOT_SENT") from None
    if whose != user:
        raise KiteError("the Kite login kept for the partner is another account's", certainty="NOT_SENT")
    if not token or over:
        raise KiteError("the partner has not logged in to Kite today", certainty="NOT_SENT")
    own = get("PARTNER_KITE_ORDER_PROXY_URL")
    return Login(KiteConfig(key, token, order_proxy=own or get("KITE_ORDER_PROXY_URL")), user, until, bool(own))


class PartnerRest(KiteRest):
    """The partner's account. Reads, a limit buy, the one sell order allowed just before (see allow), and the cancel of an
    order that was sent from here. Every request passes _call, so nothing else can leave."""

    def __init__(self, cfg: KiteConfig, **kw):
        super().__init__(cfg, require_proxy=True, **{k: v for k, v in kw.items() if k != "require_proxy"})
        self.sent: set = set()                # ids of the orders sent from here
        self.permit: Optional[dict] = None    # the one sell order that may leave next, field by field

    def allow(self, c: Contract, qty: int, product: str, limit: Decimal, trigger: Optional[Decimal]) -> None:
        """The next sell order may be this one: a stop order, or without a trigger a limit order. It is used up when it
        leaves."""
        self.permit = {"exchange": c.exchange, "tradingsymbol": c.tradingsymbol, "quantity": str(int(qty)), "product": product,
                       "order_type": "LIMIT" if trigger is None else "SL", "price": f"{limit:.2f}",
                       "trigger_price": None if trigger is None else f"{trigger:.2f}"}

    async def _call(self, http, method: str, path: str, *, data=None, raw=False):
        order = method == "POST" and path == "/orders/regular" and data is not None and TRADER_TAG.match(str(data.get("tag") or ""))
        buy = order and data.get("transaction_type") == "BUY" and data.get("order_type") == "LIMIT"
        sell = (order and data.get("transaction_type") == "SELL" and self.permit is not None
                and {k: data.get(k) for k in self.permit} == self.permit)
        cancel = method == "DELETE" and path in {f"/orders/regular/{oid}" for oid in self.sent}
        if not (method == "GET" or buy or sell or cancel):
            raise KiteError("refused: not an order that may be sent for the partner", certainty="NOT_SENT")
        if sell:
            self.permit = None
        return await super()._call(http, method, path, data=data, raw=raw)

    async def place(self, **kw) -> str:
        oid = await super().place(**kw)
        self.sent.add(oid)
        return oid

    async def cancel(self, order_id: str) -> None:
        if order_id not in self.sent:         # (sent before a restart, or its reply was lost)
            o = await self.order_state(order_id)
            if str(o.get("order_id")) == str(order_id) and TRADER_TAG.match(str(o.get("tag") or "")):
                self.sent.add(order_id)
        await super().cancel(order_id)


# =============================================================================== reading their account
def taken(orders, positions, c: Contract) -> str:
    """Why this option is not free in the account, "" when it is. Every product counts. BrokerError when it cannot
    be told."""
    net = positions.get("net") if isinstance(positions, dict) else None
    if not isinstance(orders, list) or not isinstance(net, list):
        raise BrokerError("their positions or orders are unreadable")
    try:
        same = lambda r: (r.get("exchange"), r.get("tradingsymbol")) == (c.exchange, c.tradingsymbol)
        rows, book = [r for r in net if same(r)], [o for o in orders if same(o)]
        held = [int(r["quantity"]) for r in rows]
        by_orders = sum(int(r.get("overnight_quantity") or 0) for r in rows) + sum(
            int(o.get("filled_quantity") or 0) * (1 if o["transaction_type"] == "BUY" else -1) for o in book)
        working = any(str(o["status"]).upper() not in DONE_STATUSES for o in book)
    except (AttributeError, KeyError, TypeError, ValueError):
        raise BrokerError("their positions or orders are unreadable") from None
    if any(held) or by_orders:                # (the order list may already show what the positions do not)
        return "they already hold this option"
    return "an order of theirs on this option is still working" if working else ""


def bought_today(positions) -> dict:
    """The positions without what was carried in from earlier days: that was paid for then, so it does not come out
    of today's cash again. Short positions stay (own_uncommitted_cash then gives None: no buy)."""
    out = []
    for r in positions["net"]:
        q, carried = int(r["quantity"]), int(r.get("overnight_quantity") or 0)
        out.append({**r, "quantity": max(0, q - carried)} if q > 0 and carried > 0 else r)
    return {**positions, "net": out}


def free_money(margins, positions, orders) -> Optional[Decimal]:
    """Their own cash still free now, by the rule of our own buys, with the money they paid in today: Zerodha's `cash`
    is the balance of the morning, a payment of the day stands beside it (their account, 29 Dec 2026: opening balance +
    intraday_payin - debits = live balance). Never more than the live balance. None when it cannot be told."""
    try:
        available = margins["equity"]["available"]
        cash, opening, paid = (Decimal(str(available.get(k) or 0)) for k in ("cash", "opening_balance", "intraday_payin"))
        if paid:                              # (without a live balance to hold it against it is not counted)
            if paid < 0:                      # (not a number: raises, None below)
                return None
            if available.get("live_balance") is not None:
                available = {**available, "cash": float(max(cash, opening + paid))}
        margins = {**margins, "equity": {**margins["equity"], "available": available}}
        return own_uncommitted_cash(margins, bought_today(positions), orders)
    except (ArithmeticError, AttributeError, KeyError, TypeError, ValueError):
        return None


# =============================================================================== the buys and their stop orders
@dataclass
class Stop:
    """The stop order that goes with one buy of theirs, from the buy until nothing of it is left to do."""
    live: object
    qty: int
    limit: Decimal                            # the order's limit price as placed (theirs may be another by now)
    order: Optional[str] = None               # its id at Zerodha
    lost: Optional[tuple] = None              # (tag, when): its reply was lost
    since: float = 0.0
    rounds: int = 0
    next: float = 0.0                         # earliest next round of placing it
    alarmed: bool = False                     # the group was told that there is none
    short: int = 0                            # reads in a row that show less held than it sells
    gone: int = 0                             # ... that show it cancelled
    missing: int = 0                          # ... that do not show it
    reached: int = 0                          # ... that show it released and not sold
    reminded: bool = False


class PartnerBuys:
    def __init__(self, trader, settings: PartnerSettings, *, load=load_login, connect=PartnerRest,
                 broker=KiteBroker, sleep=asyncio.sleep, mono=time.monotonic):
        self.trader, self.s = trader, settings
        self.load, self.connect, self.make_broker, self.sleep, self.mono = load, connect, broker, sleep, mono
        self.db = trader.store.db
        self.db.execute(SCHEMA)
        self.lock = asyncio.Lock()            # one at a time: the money of one buy is settled before the next is decided
        self.tasks: set = set()
        self.login: Optional[Login] = None
        self.rest = self.broker = None
        self.day = None                       # the day self.pending is about
        self.pending = MemoryPending()        # what was seen in their order list (a restart goes by tt_partner)
        self.unclear: set = set()             # calls whose buy has no known outcome yet: no other buy meanwhile
        self.alone: dict = {}                 # call_id -> Live: watched for them only (not one of the trader's)
        self.stops: dict = {}                 # call_id -> Stop
        left = self.db.execute("SELECT * FROM tt_partner WHERE state IN (?,?,?) OR stop_state<>''",
                               (WATCHING, CHECKING, SENT)).fetchall()
        self.left = [dict(r) for r in left]   # what the run before this one did not finish
        for r in self.left:
            if r["state"] == CHECKING:        # no order was sent
                self._save(r["call_id"], NOT_BOUGHT, note="the trader was started again before the order")
            elif r["state"] == SENT:
                self.unclear.add(r["call_id"])

    # ------------------------------------------------------------------ what the trader calls (none of it waits)
    def bought(self, live) -> None:
        """The owner's account has just bought this call with real money."""
        if self.s.mode == OFF or self.trader.mode != "real" or live.sent_at is None:
            return                            # (sent_at None: an order from before a restart, found late)
        if self._left_out(live):
            return
        if self._new(live, CHECKING, alone=False):
            self._start(self._run(live, self._buy))

    def passed_over(self, live, fresh: bool = False) -> None:
        """The owner's account does not take this call for a reason of its own. live: a waiting trade on it, made for the
        partner only. fresh: an explicit fresh call, it takes the place of one still waiting on that option."""
        if self.s.mode == OFF or self.trader.mode != "real":
            return
        if self._left_out(live):
            return
        sym, first = live.contract.tradingsymbol, self._first_call(live.day)
        if any(lv.contract.tradingsymbol == sym and lv.trade.state in (WAITING, BUYING) and self._origin(lv.call_id) != first
               for lv in self.trader.live.values()):
            return                            # our own trade still waits for this option: they get it with ours
        old = next((lv for lv in self.alone.values() if lv.contract.tradingsymbol == sym), None)
        if old is not None:
            if not fresh or old.trade.state != WAITING:
                return
            self.alone.pop(old.call_id)
            self._save(old.call_id, NOT_BOUGHT, note="the teacher's fresh call on this option took its place")
        if not self._new(live, WATCHING, alone=True):
            return
        self.alone[live.call_id] = live
        self._start(self._begin(live))

    def tick(self, token: int, q: Quote) -> None:
        """A price, for the calls watched for them alone."""
        for live in list(self.alone.values()):
            if live.contract.token != token:
                continue
            if live.trade.state == BUYING:    # their account is being read: only a touch of the stop counts
                if q.ltp is not None and q.ltp <= live.levels.stop:
                    live.retry_exit = "stop_hit_before_entry"
            else:
                self._acts(live, live.trade.on_quote(sized(q, live.contract.lot_size)))

    def heard(self, ev, reasons: list, age: float, intent: Optional[str]) -> None:
        """A post of the teacher that is not a new call: what it means for a call only the partner is in."""
        reply = self.trader.ledger.link(ev["reply_to"]) if ev["reply_to"] is not None else None
        call_id, words = reply or ev["call_id"], (ev["text"] or ev["kind"] or "")[:120]
        waiting, stop = self.alone.get(call_id), self.stops.get(call_id)
        if stop is not None and call_id in self.trader.live and self.trader.live[call_id].trade.state in ACTIVE:
            stop = None                       # (the trader says it for its own trade)
        about = waiting or (stop.live if stop is not None else None)
        if about is None:
            return
        if ev["ekind"] == "delete":
            if reply is None:
                self._teacher(waiting, stop, "the teacher deleted the call", "The teacher deleted the call.")
            return
        if age > self.trader.s.max_followup_age_sec:
            return
        named = self.trader._named_option(ev, reasons, about)
        if named is not None:
            what = f"{named[0]} {named[1]} {named[2]}"
            self._teacher(waiting, stop, f"the teacher now names {what}", f"The teacher now names {what}: “{words}”.")
        elif reply is not None and intent is not None:
            self._teacher(waiting, stop, f"the teacher said “{words}”", f"The teacher says “{words}”.")
        elif reply is not None and ev["kind"] == STOP_CHANGE:
            self._teacher(None, stop, "", f"The teacher says “{words}”. Our stop order stays where it is.")

    def tokens(self) -> set:
        """Whose prices are needed here."""
        return {lv.contract.token for lv in self.alone.values()} | {
            s.live.contract.token for s in self.stops.values() if s.order is None}

    async def keep(self, now: datetime) -> None:
        """Every minute: their login is ready before the first call, and what an earlier run left is taken up."""
        s = self.trader.s
        if not (calendar.market_day(now.date()) and s.session_from <= now.time() <= s.session_until):
            if not self.tasks:
                self.stops.clear()
                await self._disconnect()
            return
        async with self.lock:
            rest, why = await self._session()
        left, self.left = self.left, []
        for r in left:
            await self._take_up(r, now, rest is not None)
        await self._tell(now, why)

    async def watch(self) -> None:
        """Every three seconds: the calls whose time is over, and the stop orders."""
        now = self.trader.clock()
        for live in list(self.alone.values()):
            if live.trade.state == WAITING:
                self._acts(live, live.trade.on_quote(Quote(now, None, None, None)))
        if not self.stops:
            return
        if now.time() >= CLOSE:               # (the exchange ends every order of the day)
            for s in list(self.stops.values()):
                await self._stop_over(s, "the day ended")
            return
        async with self.lock:
            rest, why = await self._session()
            if rest is None:
                await self.trader.alert_once("partner_stops", f"👥 Partner: their stop orders cannot be watched now, {why}.")
                return
            try:
                orders, positions = await self.broker._whole_list(), await rest.positions()
            except (KiteError, BrokerError) as exc:
                self.trader.log(f"partner: their account could not be read: {exc}")
                return
            for s in list(self.stops.values()):
                try:
                    await self._look_at(s, orders, positions)
                except Exception as exc:      # noqa: BLE001 - the others are looked at all the same; again in 3 s
                    self.trader.log(f"partner: stop order: {type(exc).__name__}: {exc}", s.live.call_id)
        for s in list(self.stops.values()):
            if now.time() >= EVENING and not s.reminded:
                s.reminded = True
                await self._say(f"they still hold {s.live.instrument()}. " + (
                    "It expires today." if s.live.contract.expiry == now.date() else
                    "The stop order ends with today's market, tomorrow there is none."), s.live.call_id, "⚠️")

    async def close(self) -> None:
        """The trader stops: an order under way ends first; what is cut off here is looked up at the next start."""
        if self.tasks:
            _, late = await asyncio.wait(self.tasks, timeout=30)
            for task in late:
                task.cancel()
            await asyncio.gather(*late, return_exceptions=True)
        await self._disconnect()

    # ------------------------------------------------------------------ the day's first call
    def _first_call(self, day) -> Optional[str]:
        """The call_id of the teacher's first buy post of that day, whatever became of it: any index, not readable, edited or
        deleted since. From the reader's own record, so a restart changes nothing."""
        calls = self.trader.ledger.day_calls(day)
        return min(calls, key=lambda r: r["message_id"])["call_id"] if calls else None

    @staticmethod
    def _origin(call_id: str) -> str:
        """The post a call comes from (a corrected call carries on the one it corrects: Trader._current)."""
        while call_id.endswith("/c"):
            call_id = call_id[:-2]
        return call_id

    def _left_out(self, live) -> bool:
        """The teacher's first buy call of the day is not bought for them; every later one is."""
        if self._origin(live.call_id) != self._first_call(live.day):
            return False
        if self._new(live, NOT_BOUGHT, alone=False):
            self._save(live.call_id, note=FIRST_CALL)
            self._start(self._say(f"{live.instrument()} not bought for them, {FIRST_CALL}.", live.call_id))
        return True

    # ------------------------------------------------------------------ helpers
    def _now(self) -> str:
        return self.trader.clock().isoformat(timespec="seconds")

    def _start(self, coro) -> None:
        task = asyncio.create_task(coro)
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)

    def _new(self, live, state: str, alone: bool) -> bool:
        """False: this call had its turn."""
        now, kept = self._now(), self.trader.kept_for_partner(live)
        return self.db.execute(
            "INSERT OR IGNORE INTO tt_partner(call_id,day,what,contract,levels,received,alone,state,at,updated)"
            " VALUES(?,?,?,?,?,?,?,?,?,?)", (live.call_id, live.day.isoformat(), live.instrument(), *kept, int(alone), state,
                                             now, now)).rowcount == 1

    def _save(self, call_id: str, state: Optional[str] = None, **kw) -> None:
        cols = {**({} if state is None else {"state": state}), "updated": self._now(), **kw}
        self.db.execute(f"UPDATE tt_partner SET {','.join(k + '=?' for k in cols)} WHERE call_id=?", (*cols.values(), call_id))

    def _row(self, call_id: str) -> dict:
        return dict(self.db.execute("SELECT * FROM tt_partner WHERE call_id=?", (call_id,)).fetchone())

    async def _say(self, text: str, call_id: Optional[str] = None, sign: str = "👥") -> None:
        await self.trader.say(f"{sign} Partner: {text}", call_id)

    async def _release(self, live) -> None:
        """No longer watched for them alone."""
        if self.alone.pop(live.call_id, None) is not None:
            await self.trader.unsubscribe_if_unused(live)

    async def _not(self, live, why: str) -> None:
        self._save(live.call_id, NOT_BOUGHT, note=why[:300])
        await self._release(live)
        await self._say(f"{live.instrument()} not bought for them, {why}.", live.call_id)

    async def _tell(self, now: datetime, why: str) -> None:
        """Once a day: ready, or no login (from REMIND_AT; ready is then still told)."""
        day, _, told = (self.trader.store.get("partner_told") or "").partition("|")
        told = told if day == now.date().isoformat() else ""
        if why and (told or now.time() < REMIND_AT) or told == "ready":
            return
        self.trader.store.put("partner_told", f"{now.date().isoformat()}|{'missing' if why else 'ready'}")
        await self._say(f"nothing can be bought for them now, {why}." if why else
                        "their Kite login is ready. " + ("From the teacher's second call of the day on, one lot of each "
                                                         "NIFTY and SENSEX call is bought for them with real money, "
                                                         "also when SENSEX is on paper for us, with a stop order at the "
                                                         "teacher's SL. They sell themselves."
                                                         if self.s.mode == ON else "On trial: no order is sent."))

    async def _take_up(self, r: dict, now: datetime, ready: bool) -> None:
        """One thing the run before this one left."""
        call_id, today = r["call_id"], r["day"] == now.date().isoformat()
        if r["state"] == CHECKING:
            await self._say(f"{r['what']} not bought: the trader was started again before the order.", call_id)
        elif r["state"] == WATCHING:
            if not today:
                self._save(call_id, NOT_BOUGHT, note="the day ended")
                return
            live = self.trader.live_for_partner(r)
            if live.trade.state == WAITING:
                self.alone[call_id] = live
                await self.trader.subscribe(live)
                await self.trader.watch_legs(live)
        elif r["state"] == SENT:
            if not today:
                await self._lost(call_id, r["what"])
            elif not ready:
                self.left.append(r)           # (looked up as soon as there is a login)
            else:
                self._start(self._look_up(self.trader.live_for_partner(r), r["qty"]))
        elif not today:
            self._save(call_id, stop_state="", stop_note="the day ended")
        else:                                 # bought: its stop order is watched again, or found or placed
            live = self.trader.live_for_partner(r)
            self.stops[call_id] = Stop(live, r["filled"], self._stop_limit(live), r["stop_order"], since=self.mono())
            await self.trader.subscribe(live)

    # ------------------------------------------------------------------ their session
    async def _session(self) -> tuple:
        """(connection, "") or (None, why not). The caller holds the lock."""
        now = self.trader.clock()
        if self.rest is not None and not self.rest.denied and now < self.login.until:
            return self.rest, ""
        try:
            login = await asyncio.to_thread(self.load, now)
        except KiteError as exc:
            return None, str(exc)
        if self.rest is not None and self.rest.denied and login.cfg.access_token == self.login.cfg.access_token:
            return None, "Zerodha no longer accepts their Kite login"
        await self._disconnect()
        rest = self.connect(login.cfg)
        try:
            who = str((await rest.profile() or {}).get("user_id") or "").upper()
        except KiteError as exc:
            await rest.close()
            return None, f"their Kite account could not be read ({exc})"
        if who != login.user:
            await rest.close()
            return None, "the Kite login kept for the partner is another account's"
        self.login, self.rest = login, rest
        if self.day != now.date():            # Zerodha's lists begin again every day
            self.day, self.pending = now.date(), MemoryPending()
            self.pending.seq = now.hour * 3600 + now.minute * 60 + now.second     # (tags of stop orders: none twice a day)
        self.broker = self.make_broker(rest, RealSettings(product=self.s.product), log=lambda m: self.trader.log(f"partner: {m}"))
        self.broker.pending = self.pending
        return rest, ""

    async def _disconnect(self) -> None:
        rest, self.rest, self.broker = self.rest, None, None
        if rest is not None:
            await rest.close()

    async def _look(self, c: Contract) -> tuple:
        """One read of their account: (why the option is not free or "", free money or None). Positions before orders:
        a buy of theirs that fills in between shows in one of the two."""
        margins, positions = await self.rest.margins(), await self.rest.positions()
        orders = await self.broker._whole_list()
        if self.broker.stale(orders):
            raise BrokerError("Zerodha's order list leaves out orders already seen")
        why = taken(orders, positions, c)
        return why, free_money(margins, positions, orders)

    # ------------------------------------------------------------------ a call for them alone
    async def _begin(self, live) -> None:
        try:
            if live.trade.state != WAITING:
                return await self._not(live, live.trade.end_reason.replace("_", " "))
            await self.trader.subscribe(live)
            await self.trader.watch_legs(live)
            await self._say(f"{live.instrument()} is watched for them all the same, one lot.", live.call_id)
        except Exception as exc:              # noqa: BLE001 - it ends here, never in our own trades
            self.trader.log(f"partner: the watch did not start well: {type(exc).__name__}: {exc}", live.call_id)

    def _acts(self, live, actions: list) -> None:
        """What the entry rules of a call watched for them alone said."""
        for a in actions:
            if a.kind != BUY:
                self._end_watch(live, a.reason)
            elif self.mono() < live.next_retry:
                live.trade.buy_unfilled()     # just tried: the price settles first
            else:
                self._start(self._run(live, self._buy_alone))

    def _end_watch(self, live, reason: str) -> None:
        self.alone.pop(live.call_id, None)    # (at once: no further price)
        self._save(live.call_id, NOT_BOUGHT, note=reason)
        self._start(self._ended(live, {
            "stop_hit_before_entry": "the price touched the teacher's stop first", "entry_wait_over": "the price never came",
            "entry_cutoff": "it is too late in the day", "expiry_day_stop": "it is too late in the day",
        }.get(reason, reason.replace("_", " "))))

    async def _ended(self, live, why: str) -> None:
        await self.trader.unsubscribe_if_unused(live)
        await self._say(f"{live.instrument()} not bought for them, {why}.", live.call_id)

    def _teacher(self, waiting, stop: Optional[Stop], why: str, words: str) -> None:
        """The teacher's word on a call only the partner is in: not bought yet, it ends; bought, the group is told."""
        if waiting is not None:
            if waiting.trade.state == BUYING:
                waiting.retry_exit = why      # (their account is being read: no order leaves any more)
            else:
                self._end_watch(waiting, why)
        elif stop is not None:
            self._start(self._say(f"{words} They hold {stop.live.instrument()}. Selling is up to them.", stop.live.call_id))

    async def _buy_alone(self, live) -> None:
        over = self._over(live)
        if not over:
            done, why = await self._attempt(live)
            if done:
                return
            over = self._over(live)
            if not over:                      # nothing was sent: the next price in the range decides again
                self.trader.log(f"partner: buy waits: {why}", live.call_id)
                live.trade.buy_unfilled()
                live.next_retry = self.mono() + SETTLE_SEC
                return
        await self._not(live, over)

    # ------------------------------------------------------------------ one buy
    def _over(self, live) -> str:
        """Why nothing may be bought on this call any more ("": it may)."""
        t, alone = live.trade, live.call_id in self.alone
        if alone and live.retry_exit:
            return "the price touched the teacher's stop first" if live.retry_exit == "stop_hit_before_entry" else live.retry_exit
        if not alone and (t.state != OPEN or live.held <= 0 or live.retry_exit):
            return "our own trade has ended already"
        if t.orphan or live.deleted or self.trader._post_deleted(live.call_id):
            return "the teacher deleted the call"
        if any(a.call_id == live.call_id for a in self.trader.approvals.values()):
            return "the teacher said to get out"
        if self.trader.rules.entry_cutoff_reason(self.trader.clock(), live.contract.expiry):
            return "it is too late in the day for a new buy"
        return self.trader.refuses_entry(live) if alone else ""

    def _price(self, live) -> tuple:
        """(the newest price, "") when a buy by the rules of the call is possible at it, else (None, why)."""
        q, t = self.trader.fresh_quote(live), live.trade
        if q is None:
            return None, "there was no fresh price"
        ask = sized(q, live.contract.lot_size).ask
        if q.ltp is not None and q.ltp <= live.levels.stop:
            return None, "the price was at the teacher's stop"
        if ask is None:
            return None, "too few units were on offer"
        if not t.band_low <= ask <= t.band_high:
            return None, f"the price was outside {t.band_low} to {t.band_high}"
        return q, ""

    async def _run(self, live, how) -> None:
        try:
            await how(live)
        except Exception as exc:              # noqa: BLE001 - it ends here, never in our own trades
            r = self._row(live.call_id)
            self.trader.log(f"partner buy broke off in {r['state']}: {type(exc).__name__}: {exc}", live.call_id)
            if r["state"] in (CHECKING, WATCHING):      # nothing was sent
                await self._not(live, f"an error came up ({type(exc).__name__})")
            elif r["state"] == SENT:          # it may have been bought
                self.unclear.add(live.call_id)
                await self._release(live)
                await self._say(f"the buy of {live.instrument()} ended unclear. Looking for it in their Zerodha account.",
                                live.call_id, "⚠️")
                self._start(self._look_up(live, r["qty"]))
            # (BOUGHT: its stop order is in self.stops, the watch goes on with it)

    async def _buy(self, live) -> None:
        """The owner's account has it: within a minute of our order, or not at all."""
        why = "there was no time left"
        while True:
            over = self._over(live)
            if over or self._late(live):
                return await self._not(live, over or why)
            done, why = await self._attempt(live)
            if done:
                return
            await self.sleep(.5)

    def _late(self, live) -> bool:
        return live.call_id not in self.alone and self.mono() >= live.sent_at + WINDOW_SEC

    async def _attempt(self, live) -> tuple:
        """(True, "") when this call has had its turn, bought or not; (False, why) when nothing was sent and a later
        moment may do."""
        c, limit = live.contract, live.trade.band_high
        lot = c.lot_size

        async def never(why: str) -> tuple:
            await self._not(live, why)
            return True, ""
        async with self.lock:
            if self.unclear:
                return False, "an earlier buy for them is still unclear"
            rest, trouble = await self._session()
            if rest is None:
                return await never(trouble)
            if self.broker.unsettled(c.tradingsymbol):
                return await never("an earlier order for them on this option is still unclear")
            cash = None
            for look in (1, 2):               # twice, a second apart
                q, why = self._price(live)
                if q is None:
                    return False, why
                try:
                    not_free, cash = await self._look(c)
                except (KiteError, BrokerError) as exc:
                    return False, f"their account could not be read ({exc})"
                if not_free:
                    return await never(not_free)
                if look == 1:
                    await self.sleep(GAP_SEC)
            if cash is None:
                return await never("their free money could not be told for sure")
            value = limit * lot
            need = value + side_charges(c.exchange, "BUY", value) + RESERVE
            if need > cash:
                return await never(f"not enough free money (one lot needs {rupees(need)})")
            q, why = self._price(live)        # the reads took time: decide on the price of now
            if q is None:
                return False, why
            room = offered(q, limit)
            if room is not None and room < lot:
                return False, "too few units were on offer"
            over = self._over(live)
            if over or self._late(live):
                return False, over or why or "there was no time left"
            await self._send(live, q, lot, limit)
            return True, ""

    async def _send(self, live, q: Quote, qty: int, limit: Decimal) -> None:
        """The one buy of this call. The caller holds the lock."""
        if self.s.mode != ON:
            self._save(live.call_id, TRIED, qty=qty, limit_price=str(limit), note=f"ask {q.ask}")
            await self._release(live)
            await self._say(f"on trial, no order sent. {live.instrument()} · {qty} would have been bought at about "
                            f"{rupees(q.ask)}, with a stop order at {rupees(live.levels.stop)}.", live.call_id)
            return
        self._save(live.call_id, SENT, qty=qty, limit_price=str(limit))      # before it leaves
        fill = await self.broker.buy(live.contract, qty, limit, q, self._key(live.call_id), 1)
        await self._settled(live, fill, qty)

    @staticmethod
    def _key(call_id: str) -> str:
        """What their orders are tagged by (never the tag of our own order on the call)."""
        return f"partner:{call_id}"

    async def _settled(self, live, fill: Fill, qty: int) -> None:
        """The buy is finished at Zerodha: its stop order goes out at once. The caller holds the lock."""
        note = "; ".join(fill.notes)
        if fill.qty <= 0:
            return await self._not(live, note or "the order was not filled")
        s = self.stops[live.call_id] = Stop(live, fill.qty, self._stop_limit(live), since=self.mono())
        self._save(live.call_id, BOUGHT, filled=fill.qty, value=str(fill.value), note=note[:300], stop_state=PLACE)
        why = await self._protect(s)
        await self._release(live)
        part = f" of {qty}" if fill.qty < qty else ""
        text = f"bought {live.instrument()} · {fill.qty}{part} at {rupees(fill.price)}.\n{live.target_text()}\n"
        stop = rupees(live.levels.stop)
        if why:
            s.alarmed = True
            await self._say(f"{text}NO STOP ORDER yet at the teacher's SL {stop}: {why}. Trying again.", live.call_id, "⚠️")
        else:
            await self._say(f"{text}Stop order at the teacher's SL {stop}. To sell: in Orders change that stop "
                            f"order to Market, or cancel it first and then sell. Zerodha refuses a direct sale beside it.", live.call_id)

    async def _look_up(self, live, qty: int) -> None:
        """A buy whose outcome is not known: found by its tag (a rest still working is cancelled), never sent again."""
        until, key = self.mono() + LOOK_UP_SEC, self._key(live.call_id)
        try:
            while self.mono() < until:
                try:
                    async with self.lock:
                        rest, why = await self._session()
                        if rest is None:
                            raise BrokerError(why)
                        fill = await self.broker.recover_buy(live.contract, key, (), expect=order_tag(key, "B", 1))
                        self.unclear.discard(live.call_id)
                        return await self._settled(live, fill, qty)
                except (KiteError, BrokerError) as exc:
                    self.trader.log(f"partner: looking for the buy: {exc}", live.call_id)
                    await self.sleep(3)
            await self._lost(live.call_id, live.instrument())
        except Exception as exc:              # noqa: BLE001 - the row says where the next start goes on
            self.trader.log(f"partner: the look-up broke off: {type(exc).__name__}: {exc}", live.call_id)
        finally:
            self.unclear.discard(live.call_id)

    async def _lost(self, call_id: str, what: str) -> None:
        self.unclear.discard(call_id)
        self._save(call_id, UNCLEAR, note="never seen in their order list")
        await self._say(f"the buy of {what} never showed in their order list. It is not sent again. "
                        f"Please look in the partner's Zerodha app.", call_id, "⚠️")

    # ------------------------------------------------------------------ the stop order
    @staticmethod
    def _stop_limit(live) -> Decimal:
        """The limit a stop order at the teacher's SL gets (as our own: KiteBroker)."""
        return KiteBroker(None, log=None)._stop_limit(live.contract, live.levels.stop)

    async def _protect(self, s: Stop) -> str:
        """Places the stop order of this buy, up to three tries. "" when it is at Zerodha, else why not. The caller holds
        the lock. (KiteBroker._place never lets a sale out beyond what this buy still holds.)"""
        c, stop, why = s.live.contract, s.live.levels.stop, ""
        for n in range(3):
            if n:
                await self.sleep(1)
            q = self.trader.fresh_quote(s.live)
            through = q.ltp <= stop if q is not None and q.ltp is not None else bool(ABOVE_THE_PRICE.search(why))
            # through: the price is there already (without a fresh price: Zerodha's refusal says so) and no stop order can
            # stand above it. The same order as the exchange would have released it: a limit sell at the stop order's own
            # limit. Never on Zerodha's words alone while a fresh price stands above the SL: that would sell for nothing.
            tag = self.broker.new_tag(self._key(s.live.call_id), "X" if through else "S")
            self.rest.allow(c, s.qty, self.s.product, s.limit, None if through else stop)
            try:
                oid = await self.broker._place(tag, exchange=c.exchange, tradingsymbol=c.tradingsymbol, side="SELL", quantity=s.qty,
                                               price=s.limit, **({"order_type": "LIMIT"} if through else
                                                                 {"order_type": "SL", "trigger_price": stop}))
                if oid is None:
                    why = self.broker.refusal
                    continue
                self._placed(s, oid)
                st = await self.broker.confirm_stop(oid, (), trigger=None if through else stop)
            except OrderUnclear:
                s.lost = (tag, self.mono())
                return "Zerodha's reply was lost, looking for it"
            except (BrokerError, KiteError) as exc:
                why = str(exc)
                continue
            if st.status not in ("REJECTED", "CANCELLED") or st.fill is not None:
                return ""
            why = st.why or st.status.lower()
            self._unplaced(s)
        return why

    def _placed(self, s: Stop, oid: str) -> None:
        s.order, s.lost, s.since, s.missing, s.gone, s.short, s.reached = oid, None, self.mono(), 0, 0, 0, 0
        self._save(s.live.call_id, stop_state=WORKING, stop_order=oid)
        self.pending.resolve_ids([oid], "taken over")

    def _unplaced(self, s: Stop) -> None:
        s.order = None
        self._save(s.live.call_id, stop_state=PLACE, stop_order=None)

    async def _stop_over(self, s: Stop, note: str, text: str = "", sign: str = "👥") -> None:
        """Nothing is left to do for this buy."""
        self.stops.pop(s.live.call_id, None)
        self._save(s.live.call_id, stop_state="", stop_note=note)
        await self.trader.unsubscribe_if_unused(s.live)
        if text:
            await self._say(text, s.live.call_id, sign)

    async def _look_at(self, s: Stop, orders: list, positions: dict) -> None:
        """One stop order against one read of their account. The caller holds the lock."""
        live, c, what = s.live, s.live.contract, s.live.instrument()
        mine = (c.exchange, c.tradingsymbol, self.s.product)
        held, book = broker_quantity(positions, *mine), held_by_orders(orders, positions, *mine)
        if held is None or book is None or self.broker.stale(orders, c.tradingsymbol):
            return
        done = lambda o: str(o.get("status") or "").upper() in DONE_STATUSES
        prefix = tag_prefix(self._key(live.call_id))
        others = sum(int(o.get("quantity") or 0) - int(o.get("filled_quantity") or 0) for o in orders
                     if (o.get("exchange"), o.get("tradingsymbol"), o.get("product")) == mine and not done(o)
                     and o.get("transaction_type") == "SELL" and not str(o.get("tag") or "").startswith(prefix))
        if s.order is None:                   # wanted and not placed, or its reply was lost, or a restart came between
            seen = [o for o in orders if str(o.get("tag") or "").startswith((prefix + "S", prefix + "X"))
                    and (not done(o) or int(o.get("filled_quantity") or 0) > 0)]
            if seen:
                self._placed(s, str(max(seen, key=lambda o: str(o.get("order_timestamp") or ""))["order_id"]))
                await self._now_there(s)
            else:
                return await self._place_again(s, held, book, others)
        o = next((o for o in orders if str(o.get("order_id")) == s.order), None)
        if o is None:
            s.missing += 1
            if s.missing == 20:
                await self._say(f"the stop order of {what} does not show in their order list. Please look in their Zerodha app.",
                                live.call_id, "⚠️")
            return
        s.missing, status, sold = 0, str(o.get("status") or "").upper(), int(o.get("filled_quantity") or 0)
        untouched = (o.get("order_type") != "MARKET" and Decimal(str(o.get("price") or 0)) == s.limit
                     and Decimal(str(o.get("trigger_price") or 0)) in (0, live.levels.stop))      # (0: sent as a limit sell)
        if status == "COMPLETE":
            text = (f"sold {what} · {sold} at {rupees(str(o.get('average_price') or 0))}, "
                    + ("the teacher's SL was reached." if untouched else "by their change of the stop order."))
            if held < 0:
                text += f"\nThe account is now SHORT {-held}: another sale went through as well. Buy it back in their app."
            return await self._stop_over(s, "sold", text, "⚠️" if held < 0 else "👥")
        if status == "REJECTED" and not sold:      # (Zerodha refused it a moment after it came)
            self._unplaced(s)
            s.next = 0.0
            return await self._place_again(s, held, book, others)
        if status in DONE_STATUSES:           # cancelled, not by us
            if held <= 0 and book <= 0:
                return await self._stop_over(s, "they sold it", f"they sold {what} themselves.")
            if others >= held > 0:
                return await self._stop_over(s, "they have a sell order of their own")
            s.gone += 1
            if s.gone >= 4:                   # (cancelled first and sold right after is their usual way too)
                await self._stop_over(s, "cancelled by them", f"the stop order of {what} was cancelled in their account. It is not "
                                      f"placed again: they hold it without a stop.", "⚠️")
            return
        s.gone, pending = 0, int(o.get("quantity") or 0) - sold
        s.short = s.short + 1 if held < pending and self.mono() - s.since >= 5 else 0
        if s.short >= (2 if book < pending else 5):       # it would sell what they do not have
            st = await self.broker._cancel_and_settle(s.order)
            if str(st.get("status") or "").upper() == "CANCELLED":
                await self._stop_over(s, "they sold it", f"they no longer hold {what}, so our stop order is cancelled.")
            return                            # (filled meanwhile: the next look says so)
        s.reached = s.reached + 1 if status == "OPEN" and untouched else 0
        if s.reached == 3:
            await self._say(f"the teacher's SL of {what} was reached and it is NOT SOLD yet: the order waits at {rupees(s.limit)}. "
                            f"Please look in their Zerodha app.", live.call_id, "⚠️")

    async def _now_there(self, s: Stop) -> None:
        if s.alarmed:
            s.alarmed = False
            await self._say(f"the stop order of {s.live.instrument()} at {rupees(s.live.levels.stop)} is now in place.", s.live.call_id)

    async def _place_again(self, s: Stop, held: int, book: int, others: int) -> None:
        what = s.live.instrument()
        if held <= 0 and book <= 0:
            return await self._stop_over(s, "they sold it", f"they no longer hold {what}, no stop order is needed.")
        if held < s.qty or book < s.qty:      # (one of the two lags behind, or a sale is under way)
            s.missing += 1
            if s.missing == 20:
                s.alarmed = True
                await self._say(f"{what} has NO STOP ORDER: their positions and orders do not agree on what they hold. Please "
                                f"look in their Zerodha app.", s.live.call_id, "⚠️")
            return
        s.missing = 0
        if held - others < s.qty:
            return await self._stop_over(s, "they have a sell order of their own",
                                         f"{what} has a sell order of their own, so none is placed by us.")
        if s.lost is not None:
            if self.mono() - s.lost[1] < LOST_STOP_SEC:
                return
            self.pending.resolve(s.lost[0], "never seen")
            s.lost = None
        if self.mono() < s.next:
            return
        s.rounds += 1
        why = await self._protect(s)
        s.next = self.mono() + 10
        if not why:
            return await self._now_there(s)
        if s.rounds >= STOP_ROUNDS:
            return await self._stop_over(s, "not placed", f"{what} still has NO STOP ORDER: {why}. No further try. Please place one "
                                         f"at {rupees(s.live.levels.stop)} in their Zerodha app.", "⚠️")
        if not s.alarmed:
            s.alarmed = True
            await self._say(f"{what} has NO STOP ORDER: {why}. Trying again.", s.live.call_id, "⚠️")


# =============================================================================== the read-only check
async def check(settings: PartnerSettings, now: datetime, *, load=load_login, connect=PartnerRest) -> list:
    """What `teacher_trader.py check` prints about the partner. Sends nothing."""
    lines = [settings.text() or "Partner buys (TE_PARTNER_BUYS): off"]
    if settings.mode == OFF:
        return lines
    try:
        login = load(now)
    except KiteError as exc:
        return [*lines, f"Partner NOT READY: {exc}"]
    route = "an address of their own" if login.own_route else "the owner's address" if login.cfg.order_proxy else "MISSING"
    lines.append(f"Partner's orders leave by {route}; Zerodha takes them only if it is registered for the partner's app")
    rest, bad = connect(login.cfg), []
    try:
        for via in (False, True):
            p = await rest.profile(via_proxy=via)
            if str(p.get("user_id") or "").upper() != login.user:
                bad.append("the login is another account's")
            if not {"NFO", "BFO"} <= set(p.get("exchanges") or ()):
                bad.append("NIFTY and SENSEX options are not both switched on in their account")
            if settings.product not in (p.get("products") or ()) or not {"LIMIT", "SL"} <= set(p.get("order_types") or ()):
                bad.append(f"{settings.product} limit and stop orders are not allowed in their account")
        if free_money(await rest.margins(), await rest.positions(), await rest.orders()) is None:
            bad.append("their free money cannot be told for sure")
    except (KiteError, AttributeError, KeyError, TypeError, ValueError) as exc:
        bad.append(str(exc) if isinstance(exc, KiteError) else f"their account is unreadable ({type(exc).__name__})")
    finally:
        await rest.close()
    return [*lines, *(f"Partner NOT READY: {b}" for b in dict.fromkeys(bad))] if bad else \
        [*lines, "Partner ready (read only; the first order shows whether Zerodha accepts the address)"]
