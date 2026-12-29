"""Teacher Execution: the same buy for the partner, in the partner's own Zerodha account. Buying only.

TE_PARTNER_BUYS: off (default), trial (everything except the order: the group reads what would have been bought) or on.

When the owner's account has really bought a call (never for a call on paper, never in paper mode), the same option is
bought for the partner with a limit order at our own buy limit: as many lots as ours (at most TE_PARTNER_LOTS), fewer
when their free money or the offers cover fewer. Nothing is bought when
  * the partner holds that option already, in any product, or an order of theirs on it is still working. Two reads of
    their account, a second apart, must both show it free;
  * their free money does not cover one lot, or anything about their account cannot be read for sure;
  * our own trade has ended, the teacher deleted the call or said to get out, it is too late in the day, the price left
    the call's range, or a minute has passed since our own order.

The partner sells: no stop order, no sale and no change of an order ever leaves from here. BuyOnlyRest, the only
connection to that account, lets a limit buy out and the cancel of such a buy, nothing else.

At most one order for each call, ever. It is written down (table tt_partner) before it is sent. When its outcome is not
known, or the trader stopped meanwhile, it is looked up by its tag at Zerodha and never sent a second time.

All of it runs in its own task: our stop order goes out first, our trades never wait for it, and no error here reaches
them. The partner logs in to Kite each morning on Sentinel's page; the engine keeps that login in its data volume and it
is only read here. Orders leave by PARTNER_KITE_ORDER_PROXY_URL, else by the owner's order route: Zerodha takes them only
from an address registered for the partner's app.
"""
from __future__ import annotations

import asyncio
import json
import subprocess
import time
from dataclasses import dataclass
from datetime import datetime
from datetime import time as clock_time
from decimal import Decimal
from typing import Callable, Optional

import teacher_calendar as calendar
from teacher_broker import (TRADER_TAG, BrokerError, Fill, KiteBroker, MemoryPending, RealSettings, order_tag,
                            side_charges)
from teacher_kite import (DONE_STATUSES, PRODUCTION_DIR, TOKEN_CONTAINER, Contract, KiteConfig, KiteError, KiteRest,
                          own_uncommitted_cash, read_env_file)
from teacher_trade import IST, OPEN, offered, sized

SESSION_PATH = "/data/partner_kite_session.json"
OFF, TRIAL, ON = "off", "trial", "on"
WINDOW_SEC = 60                               # their buy leaves within this time of ours, or never
GAP_SEC = 1.0                                 # between the two reads of their account
LOOK_UP_SEC = 600                             # an unclear order is looked for this long
RESERVE = 50                                  # rupees left over, as for our own buys
REMIND_AT = clock_time(9, 10)                 # no login by then: the group is told, once a day

# tt_partner.state
CHECKING, SENT, BOUGHT, NOT_BOUGHT, TRIED, UNCLEAR = "CHECKING", "SENT", "BOUGHT", "NOT_BOUGHT", "TRIAL", "UNCLEAR"
SCHEMA = """CREATE TABLE IF NOT EXISTS tt_partner(call_id TEXT PRIMARY KEY, day TEXT NOT NULL, what TEXT NOT NULL,
  state TEXT NOT NULL, qty INTEGER NOT NULL DEFAULT 0, limit_price TEXT, filled INTEGER NOT NULL DEFAULT 0,
  value TEXT NOT NULL DEFAULT '0', note TEXT NOT NULL DEFAULT '', at TEXT NOT NULL, updated TEXT NOT NULL)"""


def rupees(x) -> str:
    return f"₹{Decimal(x):,.2f}"


# =============================================================================== settings
@dataclass(frozen=True)
class PartnerSettings:
    mode: str = OFF
    most_lots: Optional[int] = None           # None: as many as ours
    product: str = "NRML"                     # what the partner always trades with: their own sale must close it
    trouble: str = ""                         # a setting that cannot be used: off, and the group is told

    @classmethod
    def from_env(cls, get: Callable[[str], Optional[str]]) -> "PartnerSettings":
        """Never raises: a mistake here must not keep our own trader from starting."""
        text = lambda name: (get(name) or "").strip()
        mode, lots, product = text("TE_PARTNER_BUYS").lower() or OFF, text("TE_PARTNER_LOTS"), text("TE_PARTNER_PRODUCT").upper()
        if mode not in (OFF, TRIAL, ON):
            return cls(trouble="TE_PARTNER_BUYS must be off, trial or on")
        if lots and lots not in ("1", "2", "3"):
            return cls(trouble="TE_PARTNER_LOTS must be 1, 2 or 3")
        if product not in ("", "NRML", "MIS"):
            return cls(trouble="TE_PARTNER_PRODUCT must be NRML or MIS")
        return cls(mode, int(lots) if lots else None, product or "NRML")

    def text(self) -> str:
        """For the start message and the check."""
        if self.trouble:
            return f"Partner buys are OFF, bad setting: {self.trouble}."
        if self.mode == OFF:
            return ""
        lots = "the same lots" if self.most_lots is None else f"at most {self.most_lots} lot{'s' if self.most_lots > 1 else ''}"
        return ("Partner: what we buy with real money is bought for them too, " if self.mode == ON else
                "Partner buys on trial, no order is sent: what we buy with real money would be bought for them, ") + \
            f"{lots}. They sell themselves."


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


class BuyOnlyRest(KiteRest):
    """The partner's account. Reads, a limit buy, and the cancel of a buy that was sent from here. Every request
    passes _call, so nothing else can leave."""

    def __init__(self, cfg: KiteConfig, **kw):
        super().__init__(cfg, require_proxy=True, **{k: v for k, v in kw.items() if k != "require_proxy"})
        self.sent: set = set()                # ids of the buys sent from here

    async def _call(self, http, method: str, path: str, *, data=None, raw=False):
        buy = (method == "POST" and path == "/orders/regular" and data is not None and data.get("transaction_type") == "BUY"
               and data.get("order_type") == "LIMIT" and TRADER_TAG.match(str(data.get("tag") or "")))
        cancel = method == "DELETE" and path in {f"/orders/regular/{oid}" for oid in self.sent}
        if not (method == "GET" or buy or cancel):
            raise KiteError("refused: for the partner only a limit buy may be sent", certainty="NOT_SENT")
        return await super()._call(http, method, path, data=data, raw=raw)

    async def place(self, **kw) -> str:
        oid = await super().place(**kw)
        self.sent.add(oid)
        return oid

    async def cancel(self, order_id: str) -> None:
        if order_id not in self.sent:         # (sent before a restart, or its reply was lost)
            o = await self.order_state(order_id)
            if str(o.get("order_id")) == str(order_id) and o.get("transaction_type") == "BUY" and TRADER_TAG.match(str(o.get("tag") or "")):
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


# =============================================================================== the buys
class PartnerBuys:
    def __init__(self, trader, settings: PartnerSettings, *, load=load_login, connect=BuyOnlyRest,
                 broker=KiteBroker, sleep=asyncio.sleep, mono=time.monotonic):
        self.trader, self.s = trader, settings
        self.load, self.connect, self.make_broker, self.sleep, self.mono = load, connect, broker, sleep, mono
        self.db = trader.store.db
        self.db.execute(SCHEMA)
        self.lock = asyncio.Lock()            # one buy at a time: the money of one is settled before the next is decided
        self.tasks: set = set()
        self.login: Optional[Login] = None
        self.rest = self.broker = None
        self.day = None                       # the day self.pending is about
        self.pending = MemoryPending()        # what was seen in their order list (a restart goes by tt_partner)
        self.unclear: set = set()             # calls whose order has no known outcome yet: no other buy meanwhile
        left = self.db.execute("SELECT * FROM tt_partner WHERE state IN (?,?)", (CHECKING, SENT)).fetchall()
        self.left = [dict(r) for r in left]   # what the run before this one did not finish
        for r in self.left:
            if r["state"] == CHECKING:        # no order was sent
                self._save(r["call_id"], NOT_BOUGHT, note="the trader was started again before the order")
            else:
                self.unclear.add(r["call_id"])

    # ------------------------------------------------------------------ what the trader calls
    def bought(self, live) -> None:
        """The owner's account has just bought this call with real money. Returns at once."""
        if self.s.mode == OFF or self.trader.mode != "real" or live.sent_at is None:
            return                            # (sent_at None: an order from before a restart, found late)
        now = self._now()
        new = self.db.execute("INSERT OR IGNORE INTO tt_partner(call_id,day,what,state,at,updated) VALUES(?,?,?,?,?,?)",
                              (live.call_id, live.day.isoformat(), live.instrument(), CHECKING, now, now))
        if new.rowcount == 1:                 # else: this call had its turn
            self._start(self._run(live))

    async def keep(self, now: datetime) -> None:
        """Every minute: their login is ready before the first call, and what an earlier run left is settled."""
        s = self.trader.s
        if not (calendar.market_day(now.date()) and s.session_from <= now.time() <= s.session_until):
            if not self.tasks:
                await self._disconnect()
            return
        async with self.lock:
            rest, why = await self._session()
        left, self.left = self.left, []
        for r in left:
            if r["state"] == CHECKING:
                await self._say(f"{r['what']} not bought: the trader was started again before the order.", r["call_id"])
            elif r["day"] != now.date().isoformat() or r["call_id"] not in self.trader.live:
                await self._lost(r["call_id"], r["what"])
            elif rest is None:
                self.left.append(r)           # (looked up as soon as there is a login)
            else:
                self._start(self._look_up(self.trader.live[r["call_id"]], r["qty"]))
        await self._tell(now, why)

    async def close(self) -> None:
        """The trader stops: an order under way ends first; what is cut off here is looked up at the next start."""
        if self.tasks:
            _, late = await asyncio.wait(self.tasks, timeout=30)
            for task in late:
                task.cancel()
            await asyncio.gather(*late, return_exceptions=True)
        await self._disconnect()

    # ------------------------------------------------------------------ helpers
    def _now(self) -> str:
        return self.trader.clock().isoformat(timespec="seconds")

    def _start(self, coro) -> None:
        task = asyncio.create_task(coro)
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)

    def _save(self, call_id: str, state: str, **kw) -> None:
        cols = {"state": state, "updated": self._now(), **kw}
        self.db.execute(f"UPDATE tt_partner SET {','.join(k + '=?' for k in cols)} WHERE call_id=?", (*cols.values(), call_id))

    def _state(self, call_id: str) -> str:
        return self.db.execute("SELECT state FROM tt_partner WHERE call_id=?", (call_id,)).fetchone()["state"]

    async def _say(self, text: str, call_id: Optional[str] = None, sign: str = "👥") -> None:
        await self.trader.say(f"{sign} Partner: {text}", call_id)

    async def _not(self, live, why: str) -> None:
        self._save(live.call_id, NOT_BOUGHT, note=why[:300])
        await self._say(f"{live.instrument()} not bought for them, {why}.", live.call_id)

    async def _tell(self, now: datetime, why: str) -> None:
        """Once a day: ready, or no login (from REMIND_AT; ready is then still told)."""
        day, _, told = (self.trader.store.get("partner_told") or "").partition("|")
        told = told if day == now.date().isoformat() else ""
        if why and (told or now.time() < REMIND_AT) or told == "ready":
            return
        self.trader.store.put("partner_told", f"{now.date().isoformat()}|{'missing' if why else 'ready'}")
        await self._say(f"nothing can be bought for them now, {why}." if why else
                        "their Kite login is ready. " + ("What we buy is bought for them too; they sell themselves."
                                                         if self.s.mode == ON else "On trial: no order is sent."))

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

    # ------------------------------------------------------------------ one buy
    def _over(self, live) -> str:
        """Why nothing may be bought on this call any more ("": it may)."""
        t = live.trade
        if t.state != OPEN or live.held <= 0 or live.retry_exit:
            return "our own trade has ended already"
        if t.orphan or live.deleted or self.trader._post_deleted(live.call_id):
            return "the teacher deleted the call"
        if any(a.call_id == live.call_id for a in self.trader.approvals.values()):
            return "the teacher said to get out"
        if self.trader.rules.entry_cutoff_reason(self.trader.clock(), live.contract.expiry):
            return "it is too late in the day for a new buy"
        return ""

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

    async def _run(self, live) -> None:
        try:
            async with self.lock:
                await self._buy(live)
        except Exception as exc:              # noqa: BLE001 - it ends here, never in our own trades
            state = self._state(live.call_id)
            self.trader.log(f"partner buy broke off in {state}: {type(exc).__name__}: {exc}", live.call_id)
            if state == CHECKING:             # nothing was sent
                await self._not(live, f"an error came up ({type(exc).__name__})")
            elif state == SENT:               # it may have been bought
                self.unclear.add(live.call_id)
                await self._say(f"the buy of {live.instrument()} ended unclear. Looking for it in their Zerodha account.",
                                live.call_id, "⚠️")
                qty = self.db.execute("SELECT qty FROM tt_partner WHERE call_id=?", (live.call_id,)).fetchone()["qty"]
                self._start(self._look_up(live, qty))

    async def _buy(self, live) -> None:
        c, until, seen_free, why = live.contract, live.sent_at + WINDOW_SEC, False, "there was no time left"
        lot, limit = c.lot_size, live.trade.band_high
        while True:
            over = self._over(live)
            if over or self.mono() >= until:
                return await self._not(live, over or why)
            if self.unclear:
                return await self._not(live, "an earlier buy for them is still unclear")
            rest, trouble = await self._session()
            if rest is None:
                return await self._not(live, trouble)
            if self.broker.unsettled(c.tradingsymbol):
                return await self._not(live, "an earlier buy of this option for them is still unclear")
            q, trouble = self._price(live)
            if q is None:
                why = trouble
                await self.sleep(.5)
                continue
            try:
                not_free, cash = await self._look(c)
            except (KiteError, BrokerError) as exc:
                why = f"their account could not be read ({exc})"
                await self.sleep(1)
                continue
            if not_free:
                return await self._not(live, not_free)
            if not seen_free:                 # once more, a second later
                seen_free = True
                await self.sleep(GAP_SEC)
                continue
            if cash is None:
                return await self._not(live, "their free money could not be told for sure")
            q, trouble = self._price(live)    # the reads took time: decide on the price of now
            if q is None or self._over(live) or self.mono() >= until:
                why = trouble or why
                continue
            ours = live.bought_qty // lot
            most = ours if self.s.most_lots is None else min(ours, self.s.most_lots)
            room = offered(q, limit)
            there = most if room is None else min(most, room // lot)
            if not there:
                why = "too few units were on offer"
                await self.sleep(.5)
                continue
            need = lambda n: limit * n * lot + side_charges(c.exchange, "BUY", limit * n * lot) + RESERVE
            lots = max((n for n in range(1, there + 1) if need(n) <= cash), default=0)
            if not lots:
                return await self._not(live, f"not enough free money (one lot needs {rupees(need(1))})")
            fewer = ("" if lots == ours else " (ours: {} lot{}; {})".format(
                ours, "s" if ours > 1 else "", "their money covers no more" if lots < there else
                "too few on offer for more" if there < most else f"at most {most} for them"))
            return await self._send(live, q, lots * lot, limit, fewer)

    async def _send(self, live, q, qty: int, limit: Decimal, fewer: str) -> None:
        """The one order of this call."""
        if self.s.mode != ON:
            self._save(live.call_id, TRIED, qty=qty, limit_price=str(limit), note=f"ask {q.ask}")
            await self._say(f"on trial, no order sent. {live.instrument()} · {qty} would have been bought at about "
                            f"{rupees(q.ask)}{fewer}.", live.call_id)
            return
        self._save(live.call_id, SENT, qty=qty, limit_price=str(limit))      # before it leaves
        fill = await self.broker.buy(live.contract, qty, limit, q, self._key(live.call_id), 1)
        await self._settled(live, fill, qty, fewer)

    @staticmethod
    def _key(call_id: str) -> str:
        """What their orders are tagged by (never the tag of our own order on the call)."""
        return f"partner:{call_id}"

    async def _settled(self, live, fill: Fill, qty: int, fewer: str = "") -> None:
        """The order is finished at Zerodha."""
        note = "; ".join(fill.notes)
        if fill.qty <= 0:
            return await self._not(live, note or "the order was not filled")
        self._save(live.call_id, BOUGHT, filled=fill.qty, value=str(fill.value), note=note[:300])
        part = f" of {qty}" if fill.qty < qty else ""
        await self._say(f"bought {live.instrument()} · {fill.qty}{part} at {rupees(fill.price)}{fewer}.\n"
                        f"{live.target_text()} · teacher's SL {rupees(live.levels.stop)}\n"
                        f"It has no stop order. Selling is up to the partner.", live.call_id)

    async def _look_up(self, live, qty: int) -> None:
        """An order whose outcome is not known: found by its tag (a rest still working is cancelled), never sent again."""
        until, key = self.mono() + LOOK_UP_SEC, self._key(live.call_id)
        try:
            while self.mono() < until:
                try:
                    async with self.lock:
                        rest, why = await self._session()
                        if rest is None:
                            raise BrokerError(why)
                        fill = await self.broker.recover_buy(live.contract, key, (), expect=order_tag(key, "B", 1))
                except (KiteError, BrokerError) as exc:
                    self.trader.log(f"partner: looking for the buy: {exc}", live.call_id)
                    await self.sleep(3)
                    continue
                return await self._settled(live, fill, qty)
            await self._lost(live.call_id, live.instrument())
        except Exception as exc:              # noqa: BLE001 - the row stays SENT: the next start looks again
            self.trader.log(f"partner: the look-up broke off: {type(exc).__name__}: {exc}", live.call_id)
        finally:
            self.unclear.discard(live.call_id)

    async def _lost(self, call_id: str, what: str) -> None:
        self.unclear.discard(call_id)
        self._save(call_id, UNCLEAR, note="never seen in their order list")
        await self._say(f"the buy of {what} never showed in their order list. It is not sent again. "
                        f"Please look in the partner's Zerodha app.", call_id, "⚠️")


# =============================================================================== the read-only check
async def check(settings: PartnerSettings, now: datetime, *, load=load_login, connect=BuyOnlyRest) -> list:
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
            if settings.product not in (p.get("products") or ()) or "LIMIT" not in (p.get("order_types") or ()):
                bad.append(f"{settings.product} limit orders are not allowed in their account")
        if free_money(await rest.margins(), await rest.positions(), await rest.orders()) is None:
            bad.append("their free money cannot be told for sure")
    except (KiteError, AttributeError, KeyError, TypeError, ValueError) as exc:
        bad.append(str(exc) if isinstance(exc, KiteError) else f"their account is unreadable ({type(exc).__name__})")
    finally:
        await rest.close()
    return [*lines, *(f"Partner NOT READY: {b}" for b in dict.fromkeys(bad))] if bad else \
        [*lines, "Partner ready (read only; the first order shows whether Zerodha accepts the address)"]
