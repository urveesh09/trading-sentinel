"""Teacher Execution: Kite access for the trader (owner's account).

Read-only towards Production: the API key, the static-IP order proxy and the read
relay come from Production's .env files, and today's access token from the
Production engine container's /data/kite_token.json. Nothing is ever written there.

  * KiteRest      - margins, positions, orders, order history, place / modify / cancel,
                    instrument lists. Orders leave through the static-IP proxy only.
  * Instruments   - the exact option (NFO for NIFTY, BFO for SENSEX): symbol, token,
                    lot size, tick size and real expiry.
  * TickFeed      - the trader's own Kite WebSocket (full mode: last price, best bid
                    and ask) for only the options being traded.

Secrets never reach a log or an exception text: errors carry Kite's message and
error type, never the request or headers.
"""
from __future__ import annotations

import asyncio
import csv
import io
import json
import math
import struct
import subprocess
from collections import deque
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Callable, Dict, Optional
from urllib.parse import urlencode

import httpx

from teacher_trade import IST, Quote

KITE_API = "https://api.kite.trade"
KITE_WS = "wss://ws.kite.trade"
PRODUCTION_DIR = Path(r"C:\Users\Urveesh\Desktop\Production_Trading-sentinel")
TOKEN_CONTAINER = "python-engine"
TOKEN_PATH = "/data/kite_token.json"

OPEN_STATUSES = frozenset({
    "OPEN", "TRIGGER PENDING", "AMO REQ RECEIVED", "OPEN PENDING", "VALIDATION PENDING",
    "PUT ORDER REQ RECEIVED", "MODIFY PENDING", "MODIFY VALIDATION PENDING", "CANCEL PENDING",
})
DONE_STATUSES = frozenset({"COMPLETE", "CANCELLED", "REJECTED"})
SEGMENT_OF = {"NIFTY": ("NFO", "NFO-OPT"), "SENSEX": ("BFO", "BFO-OPT")}


# ------------------------------------------------------------------------ errors
class KiteError(Exception):
    """A Kite call failed. certainty: NOT_SENT, REJECTED (no order made) or AMBIGUOUS."""

    def __init__(self, message: str, *, certainty: str = "REJECTED", status: Optional[int] = None,
                 error_type: str = ""):
        super().__init__(message)
        self.certainty, self.status, self.error_type = certainty, status, error_type


# ------------------------------------------------------------------------ config
def read_env_file(path: Path) -> Dict[str, str]:
    out: Dict[str, str] = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        out[k.strip()] = v
    return out


@dataclass(frozen=True)
class KiteConfig:
    api_key: str
    access_token: str
    read_base: str = KITE_API
    order_proxy: str = ""            # the static-IP proxy (HTTP CONNECT) for place / modify / cancel
    order_base: str = KITE_API

    def __repr__(self) -> str:       # never print secrets
        return f"KiteConfig(read_base={self.read_base!r}, order_proxy={'set' if self.order_proxy else 'none'})"


def load_token(today: date, run=subprocess.run) -> str:
    """Today's access token from the Production engine container (read only)."""
    try:
        res = run(["docker", "exec", TOKEN_CONTAINER, "cat", TOKEN_PATH], capture_output=True, timeout=20)
    except (OSError, subprocess.SubprocessError) as exc:
        raise KiteError(f"cannot read the Kite token from Production ({type(exc).__name__})", certainty="NOT_SENT")
    if res.returncode != 0:
        raise KiteError("cannot read the Kite token from Production (is Docker running?)", certainty="NOT_SENT")
    try:
        payload = json.loads(res.stdout.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise KiteError("the Production Kite token file is unreadable", certainty="NOT_SENT")
    token, saved = payload.get("access_token"), payload.get("saved_date_ist")
    if not token or saved != today.isoformat():
        raise KiteError(f"no Kite login today yet (token saved {saved})", certainty="NOT_SENT")
    return token


def load_config(today: date, production_dir: Path = PRODUCTION_DIR, run=subprocess.run) -> KiteConfig:
    root = read_env_file(production_dir / ".env")
    engine = read_env_file(production_dir / "python-engine" / ".env")
    merged = {**root, **engine}                    # docker-compose order: the engine file wins
    api_key = merged.get("ZERODHA_API_KEY", "").strip()
    if not api_key:
        raise KiteError("ZERODHA_API_KEY is not in Production's .env", certainty="NOT_SENT")
    proxy = merged.get("KITE_ORDER_PROXY_URL", "").strip()
    if proxy and merged.get("KITE_ORDER_BASE_URL", "").strip():
        raise KiteError("Production sets both KITE_ORDER_PROXY_URL and KITE_ORDER_BASE_URL", certainty="NOT_SENT")
    return KiteConfig(api_key=api_key, access_token=load_token(today, run),
                      read_base=(merged.get("KITE_BASE_URL", "").strip() or KITE_API).rstrip("/"),
                      order_proxy=proxy)


# ------------------------------------------------------------------------ REST
def latest_state(history: list) -> dict:
    """The current row of GET /orders/{id} (Kite lists oldest first)."""
    if not history:
        return {}
    try:
        return max(enumerate(history), key=lambda ih: (str(ih[1].get("order_timestamp") or ""), ih[0]))[1]
    except (TypeError, AttributeError):
        return history[-1]


class Pace:
    """Zerodha answers at most 10 reads and 10 orders a second and refuses the rest (HTTP 429). A buy
    with its stop order, next to the 5 s check, asks for more than that. So requests queue here, in
    order, a little under the limit (Sentinel uses the same login). A refused one was never
    processed and is sent again after a second, orders too."""

    def __init__(self, per_second: int = 8, tries: int = 3):
        self.n, self.tries, self.sent, self.lock = per_second, tries, deque(maxlen=per_second), asyncio.Lock()

    async def run(self, send):
        for left in range(self.tries - 1, -1, -1):
            async with self.lock:
                now = asyncio.get_running_loop().time
                if len(self.sent) == self.n and now() - self.sent[0] < 1.05:
                    await asyncio.sleep(1.05 - (now() - self.sent[0]))
                self.sent.append(now())
            try:
                return await send()
            except KiteError as exc:
                if exc.status != 429 or not left:
                    raise
            await asyncio.sleep(1.0)


class KiteRest:
    def __init__(self, cfg: KiteConfig, *, read_http: Optional[httpx.AsyncClient] = None,
                 order_http: Optional[httpx.AsyncClient] = None, require_proxy: bool = True):
        headers = {"X-Kite-Version": "3", "Authorization": f"token {cfg.api_key}:{cfg.access_token}"}
        self.read = read_http or httpx.AsyncClient(base_url=cfg.read_base, timeout=15.0)
        self.read.headers.update(headers)
        if order_http is not None:
            self.orders_http = order_http
        elif cfg.order_proxy:
            self.orders_http = httpx.AsyncClient(base_url=cfg.order_base, timeout=15.0, proxy=cfg.order_proxy)
        else:
            self.orders_http = None
        if self.orders_http is not None:
            self.orders_http.headers.update(headers)
        self.require_proxy = require_proxy
        self.read_pace, self.order_pace = Pace(), Pace()
        self.denied = False              # Zerodha no longer accepts this login (see renew)

    def renew(self, cfg: KiteConfig) -> None:
        """A newer login of the same day, taken over in place: nothing under way is interrupted."""
        for http in (self.read, self.orders_http):
            if http is not None:
                http.headers["Authorization"] = f"token {cfg.api_key}:{cfg.access_token}"
        self.denied = False

    async def close(self) -> None:
        await self.read.aclose()
        if self.orders_http is not None and self.orders_http is not self.read:
            await self.orders_http.aclose()

    @staticmethod
    def _fail(resp: httpx.Response) -> KiteError:
        try:
            body = resp.json()
        except ValueError:
            body = {}
        etype = str(body.get("error_type") or "")
        msg = str(body.get("message") or f"HTTP {resp.status_code}")[:300]
        ambiguous = resp.status_code >= 500 or (etype == "NetworkException" and resp.status_code != 429)
        return KiteError(msg, certainty="AMBIGUOUS" if ambiguous else "REJECTED",
                         status=resp.status_code, error_type=etype)

    async def _call(self, http: httpx.AsyncClient, method: str, path: str, *, data=None, raw=False):
        pace = self.read_pace if method == "GET" else self.order_pace
        return await pace.run(lambda: self._send(http, method, path, data=data, raw=raw))

    async def _send(self, http: httpx.AsyncClient, method: str, path: str, *, data=None, raw=False):
        try:
            resp = await http.request(method, path, data=data)
        except (httpx.ConnectError, httpx.ConnectTimeout, httpx.ProxyError) as exc:
            raise KiteError(f"could not reach Kite ({type(exc).__name__})", certainty="NOT_SENT") from None
        except httpx.HTTPError as exc:
            raise KiteError(f"no answer from Kite ({type(exc).__name__})", certainty="AMBIGUOUS") from None
        if resp.status_code != 200:
            exc = self._fail(resp)
            if exc.error_type == "TokenException":
                self.denied = True
            raise exc
        if raw:
            return resp.text
        try:
            return resp.json().get("data")
        except ValueError:
            raise KiteError("Kite sent a reply that is not JSON", certainty="AMBIGUOUS") from None

    def _order_client(self) -> httpx.AsyncClient:
        if self.orders_http is None:
            if self.require_proxy:
                raise KiteError("no static-IP order route (KITE_ORDER_PROXY_URL): real orders refused",
                                certainty="NOT_SENT")
            return self.read
        return self.orders_http

    # reads
    async def profile(self, *, via_proxy=False) -> dict:
        client = self.orders_http if via_proxy else self.read
        if client is None:
            raise KiteError("no proxy client", certainty="NOT_SENT")
        return await self._call(client, "GET", "/user/profile")

    async def margins(self) -> dict:
        return await self._call(self.read, "GET", "/user/margins")

    async def positions(self) -> dict:
        return await self._call(self.read, "GET", "/portfolio/positions")

    async def orders(self) -> list:
        return await self._call(self.read, "GET", "/orders") or []

    async def trades(self) -> list:
        """Today's executions (trade book): one row per fill, with its own time and price."""
        return await self._call(self.read, "GET", "/trades") or []

    async def order_state(self, order_id: str) -> dict:
        return latest_state(await self._call(self.read, "GET", f"/orders/{order_id}") or [])

    async def instruments(self, exchange: str) -> str:
        return await self._call(self.read, "GET", f"/instruments/{exchange}", raw=True)

    # writes (static IP)
    async def place(self, *, exchange: str, tradingsymbol: str, side: str, quantity: int, order_type: str,
                    price: Decimal, trigger_price: Optional[Decimal] = None, product: str = "MIS",
                    tag: str = "") -> str:
        if side not in ("BUY", "SELL") or order_type not in ("LIMIT", "SL") or quantity <= 0 or price <= 0:
            raise KiteError("refused: bad order fields", certainty="NOT_SENT")
        data = {"exchange": exchange, "tradingsymbol": tradingsymbol, "transaction_type": side,
                "quantity": str(int(quantity)), "product": product, "order_type": order_type,
                "validity": "DAY", "price": f"{price:.2f}"}
        if order_type == "SL":
            if trigger_price is None or trigger_price <= 0:
                raise KiteError("refused: a stop order needs a trigger", certainty="NOT_SENT")
            data["trigger_price"] = f"{trigger_price:.2f}"
        if tag:
            data["tag"] = tag
        out = await self._call(self._order_client(), "POST", "/orders/regular", data=data)
        oid = (out or {}).get("order_id")
        if not oid:
            raise KiteError("Kite accepted the order without an order id", certainty="AMBIGUOUS")
        return str(oid)

    async def modify(self, order_id: str, *, price: Decimal, trigger_price: Optional[Decimal] = None,
                     order_type: str = "SL", quantity: Optional[int] = None) -> None:
        """quantity: the order's new size; None leaves it as it is."""
        if quantity is not None and quantity <= 0:
            raise KiteError("refused: bad order fields", certainty="NOT_SENT")
        data = {"order_type": order_type, "price": f"{price:.2f}"}
        if quantity is not None:
            data["quantity"] = str(int(quantity))
        if trigger_price is not None:
            data["trigger_price"] = f"{trigger_price:.2f}"
        await self._call(self._order_client(), "PUT", f"/orders/regular/{order_id}", data=data)

    async def cancel(self, order_id: str) -> None:
        await self._call(self._order_client(), "DELETE", f"/orders/regular/{order_id}")


# ------------------------------------------------------------------------ cash
def _finite(value, *, non_negative=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    if not math.isfinite(number) or (non_negative and number < 0):
        return None
    return number


def own_uncommitted_cash(margins, positions, orders) -> Optional[Decimal]:
    """Own cash still free today (from Sentinel's kite_client, the owner's "no extra margin"
    rule): equity available cash, minus open long positions, pending buys and today's realised
    loss, and never more than Zerodha's live balance. For bought options Zerodha keeps
    m2m_realised at 0 and takes the day's loss from the live balance only (24 Dec 2026), so
    without it the cash of the morning was counted again after every loss. A profit of the day is
    not counted. Malformed evidence or a short position gives None (refuse the buy)."""
    equity = (margins or {}).get("equity") if isinstance(margins, dict) else None
    if not isinstance(equity, dict) or equity.get("enabled") is False:
        return None
    available = equity.get("available") or {}
    own_cash = _finite(available.get("cash"), non_negative=True)
    if own_cash is None:
        return None
    live_balance = own_cash                   # an answer without the field: the sum below alone
    if "live_balance" in available:
        live_balance = _finite(available.get("live_balance"))
        if live_balance is None:
            return None
    realised_loss = 0.0
    utilised = equity.get("utilised")
    if isinstance(utilised, dict) and "m2m_realised" in utilised:
        realised = _finite(utilised.get("m2m_realised"))
        if realised is None:
            return None
        realised_loss = max(0.0, -realised)
    net = positions.get("net") if isinstance(positions, dict) else None
    if not isinstance(net, list) or not isinstance(orders, list):
        return None
    committed = 0.0
    for row in net:
        qty = _finite((row or {}).get("quantity"))
        if qty is None or qty < 0:
            return None
        if qty == 0:
            continue
        avg = _finite(row.get("average_price"), non_negative=True)
        if not avg:
            return None
        committed += qty * avg
    pending = 0.0
    for order in orders:
        if str((order or {}).get("status") or "").upper() not in OPEN_STATUSES:
            continue
        if str(order.get("transaction_type") or "").upper() != "BUY":
            continue
        qty = _finite(order.get("pending_quantity", order.get("quantity")), non_negative=True)
        price = _finite(order.get("price"), non_negative=True)
        if qty is None or not price:
            return None
        pending += qty * price
    return Decimal(str(round(max(0.0, min(own_cash - committed - pending - realised_loss, live_balance)), 2)))


def broker_quantity(positions: dict, exchange: str, tradingsymbol: str, product: str = "MIS") -> Optional[int]:
    """Net quantity the broker shows for this option and product (None if unreadable)."""
    net = positions.get("net") if isinstance(positions, dict) else None
    if not isinstance(net, list):
        return None
    total = 0
    for row in net:
        if (row or {}).get("tradingsymbol") == tradingsymbol and row.get("exchange") == exchange \
                and row.get("product") == product:
            q = _finite(row.get("quantity"))
            if q is None:
                return None
            total += int(q)
    return total


# ------------------------------------------------------------------------ instruments
@dataclass(frozen=True)
class Contract:
    underlying: str
    strike: int
    option_type: str
    expiry: date
    exchange: str
    tradingsymbol: str
    token: int
    lot_size: int
    tick: Decimal

    def label(self) -> str:
        return f"{self.underlying} {self.strike} {self.option_type} {self.expiry:%d %b}"


NEAR_TAG = timedelta(days=6)              # a weekly tag is never further from the expiry it means


class Instruments:
    """Today's option lists, fetched once a day and kept in data/ (outside git)."""

    def __init__(self, rest_factory: Callable[[], KiteRest], cache_dir: Path):
        self.rest_factory, self.cache_dir = rest_factory, cache_dir
        self._rows: Dict[tuple, list] = {}
        self.near_tag = False                 # TE_READ_ALL, see resolve

    async def _load(self, exchange: str, day: date) -> list:
        key = (exchange, day)
        if key in self._rows:
            return self._rows[key]
        path = self.cache_dir / f"teacher_instruments_{exchange}_{day.isoformat()}.csv"
        if path.exists() and path.stat().st_size > 1000:
            text = path.read_text(encoding="utf-8")
        else:
            text = await self.rest_factory().instruments(exchange)
            if not text or "instrument_token" not in text[:200]:
                raise KiteError(f"empty instrument list for {exchange}", certainty="NOT_SENT")
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(text, encoding="utf-8")
            tmp.replace(path)
        rows = list(csv.DictReader(io.StringIO(text)))
        self._rows = {k: v for k, v in self._rows.items() if k[1] == day}    # drop older days
        self._rows[key] = rows
        return rows

    async def chain(self, underlying: str, day: date) -> tuple:
        """(nearest expiry on or after day, {(strike, "CE"/"PE"): Contract}) for the open-interest watch."""
        if underlying not in SEGMENT_OF:
            raise LookupError(f"{underlying} options are not supported")
        exchange, segment = SEGMENT_OF[underlying]
        rows = [r for r in await self._load(exchange, day)
                if r.get("segment") == segment and r.get("name") == underlying
                and r.get("instrument_type") in ("CE", "PE") and r.get("expiry")]
        expiries = sorted({date.fromisoformat(r["expiry"]) for r in rows})
        expiries = [e for e in expiries if e >= day]
        if not expiries:
            raise LookupError(f"no {underlying} option expiries listed")
        out = {}
        for r in rows:
            if r["expiry"] != expiries[0].isoformat():
                continue
            strike = Decimal(r.get("strike") or "0")
            lot, tick = int(r["lot_size"]), Decimal(r["tick_size"])
            if strike != strike.to_integral_value() or lot <= 0 or tick <= 0:
                continue
            out[(int(strike), r["instrument_type"])] = Contract(
                underlying, int(strike), r["instrument_type"], expiries[0], exchange, r["tradingsymbol"],
                int(r["instrument_token"]), lot, tick)
        return expiries[0], out

    async def resolve(self, underlying: str, strike: int, option_type: str, expiry: Optional[date],
                      day: date) -> Contract:
        """The exact listed option. expiry None = the nearest listed expiry on or after today. near_tag: a date
        that is no expiry of this index (the other index's tag, or a day moved by a holiday) means the nearest
        expiry when no other listed one is closer to that date; else the call is refused as before."""
        if underlying not in SEGMENT_OF:
            raise LookupError(f"{underlying} options are not supported")
        exchange, segment = SEGMENT_OF[underlying]
        rows = [r for r in await self._load(exchange, day)
                if r.get("segment") == segment and r.get("name") == underlying
                and r.get("instrument_type") == option_type]
        expiries = sorted({date.fromisoformat(r["expiry"]) for r in rows if r.get("expiry")})
        expiries = [e for e in expiries if e >= day]
        if not expiries:
            raise LookupError(f"no {underlying} option expiries listed")
        if expiry is None:
            expiry = expiries[0]
        elif expiry not in expiries:
            if not (self.near_tag and expiry >= day and min(expiries, key=lambda e: abs(e - expiry)) == expiries[0]
                    and abs(expiries[0] - expiry) <= NEAR_TAG):
                raise LookupError(f"expiry {expiry:%d %b} is not listed for {underlying}")
            expiry = expiries[0]
        match = [r for r in rows if r.get("expiry") == expiry.isoformat()
                 and Decimal(r.get("strike") or "0") == Decimal(strike)]
        if len(match) != 1:
            raise LookupError(f"{underlying} {strike} {option_type} {expiry:%d %b} is not listed"
                              if not match else "the option is listed twice")
        r = match[0]
        lot, tick = int(r["lot_size"]), Decimal(r["tick_size"])
        if lot <= 0 or tick <= 0:
            raise LookupError("bad lot or tick size in the instrument list")
        return Contract(underlying, int(strike), option_type, expiry, exchange, r["tradingsymbol"],
                        int(r["instrument_token"]), lot, tick)


# ------------------------------------------------------------------------ ticks
def split_frame(frame: bytes) -> list:
    """Packets of one binary frame (copied from Sentinel's tick_recorder)."""
    if len(frame) < 2:
        return []
    count = int.from_bytes(frame[0:2], "big")
    pos, out = 2, []
    for _ in range(count):
        if pos + 2 > len(frame):
            raise ValueError("truncated length")
        length = int.from_bytes(frame[pos:pos + 2], "big")
        pos += 2
        if length < 8 or pos + length > len(frame):
            raise ValueError("bad packet length")
        out.append(bytes(frame[pos:pos + length]))
        pos += length
    return out


def _u32(packet: bytes, at: int) -> int:
    return struct.unpack_from(">I", packet, at)[0]


def decode_quote(packet: bytes, at: datetime) -> tuple:
    """(token, Quote) from a Kite packet: LTP always; best bid / ask from a full-mode packet."""
    token = int.from_bytes(packet[0:4], "big")
    seg = token & 0xFF
    div = Decimal(10_000_000 if seg == 3 else 10_000 if seg == 6 else 100)
    ltp = Decimal(_u32(packet, 4)) / div
    bid = ask = oi = None
    bids = asks = ()
    if len(packet) >= 184:
        bq, bp = _u32(packet, 64), _u32(packet, 68)
        aq, ap = _u32(packet, 124), _u32(packet, 128)
        bid = Decimal(bp) / div if bq > 0 and bp > 0 else None
        ask = Decimal(ap) / div if aq > 0 and ap > 0 else None
        oi = _u32(packet, 48)                 # open interest (full mode, derivatives)
        bids = tuple((_u32(packet, 64 + 12 * i), Decimal(_u32(packet, 68 + 12 * i)) / div) for i in range(5))
        asks = tuple((_u32(packet, 124 + 12 * i), Decimal(_u32(packet, 128 + 12 * i)) / div) for i in range(5))
    return token, Quote(at=at, ltp=ltp if ltp > 0 else None, bid=bid, ask=ask, oi=oi, bids=bids, asks=asks)


class TickFeed:
    """One Kite WebSocket for the options being traded; reconnects on its own."""

    def __init__(self, api_key: str, token_fn: Callable[[], str], on_quote: Callable, *,
                 on_order: Optional[Callable[[dict], None]] = None,
                 connect=None, clock=lambda: datetime.now(IST), log=print):
        self.api_key, self.token_fn, self.on_quote, self.on_order = api_key, token_fn, on_quote, on_order
        self.connect, self.clock, self.log = connect, clock, log
        self.tokens: set = set()
        self.latest: Dict[int, Quote] = {}
        self._socket = None
        self.connected = False
        self.ended = False

    def end(self) -> None:
        """This connection is not used again: no price or message is passed on from now, and run() ends
        at the next one even if it missed its cancel (asyncio.wait_for in Python 3.11 loses a cancel
        that comes in the same moment as a price)."""
        self.ended = True

    def _url(self) -> str:
        return f"{KITE_WS}?{urlencode({'api_key': self.api_key, 'access_token': self.token_fn()})}"

    async def _send_subscribe(self, tokens) -> None:
        if self._socket is not None and tokens:
            await self._socket.send(json.dumps({"a": "subscribe", "v": list(tokens)}))
            await self._socket.send(json.dumps({"a": "mode", "v": ["full", list(tokens)]}))

    async def subscribe(self, token: int) -> None:
        if token not in self.tokens:
            self.tokens.add(token)
            try:
                await self._send_subscribe([token])
            except Exception:             # noqa: BLE001 - resubscribed on reconnect
                pass

    async def unsubscribe(self, token: int) -> None:
        if token in self.tokens:
            self.tokens.discard(token)
            self.latest.pop(token, None)
            if self._socket is not None:
                try:
                    await self._socket.send(json.dumps({"a": "unsubscribe", "v": [token]}))
                except Exception:         # noqa: BLE001
                    pass

    def _text(self, frame: str) -> None:
        """Zerodha writes every change of the account's orders as a text message on this connection.
        Passed on, never logged (it holds the account id). Whatever goes wrong with one, prices go on."""
        if self.on_order is None:
            return
        try:
            msg = json.loads(frame)
            if isinstance(msg, dict) and msg.get("type") == "order" and isinstance(msg.get("data"), dict):
                self.on_order(msg["data"])
        except Exception as exc:          # noqa: BLE001
            self.log(f"order message not used ({type(exc).__name__})")

    async def handle(self, frame) -> None:
        if self.ended:
            return
        if isinstance(frame, str):
            self._text(frame)
            return
        if len(frame) < 2:
            return                        # a heartbeat
        at = self.clock()
        try:
            packets = split_frame(frame)
        except ValueError:
            return
        for p in packets:
            token, q = decode_quote(p, at)
            if token in self.tokens:
                self.latest[token] = q
                await self.on_quote(token, q)

    async def run(self, stop: asyncio.Event) -> None:
        import websockets
        connect = self.connect or (lambda url: websockets.connect(url, open_timeout=15, ping_interval=None,
                                                                  close_timeout=2, max_size=2 ** 22))
        delay = 2
        while not (stop.is_set() or self.ended):
            try:
                async with connect(self._url()) as sock:
                    self._socket, self.connected, delay = sock, True, 2
                    self.log("price feed connected")
                    await self._send_subscribe(sorted(self.tokens))
                    silent = 0.0
                    while not (stop.is_set() or self.ended):
                        try:
                            frame = await asyncio.wait_for(sock.recv(), timeout=5)
                        except asyncio.TimeoutError:
                            silent += 5   # Kite sends a heartbeat every second: 30 s of silence is a dead link
                            if silent >= 30:
                                raise ConnectionError("no data for 30 s")
                            continue
                        silent = 0.0
                        await self.handle(frame)
            except asyncio.CancelledError:
                raise
            except Exception as exc:      # noqa: BLE001 - the class name only (the URL holds the token)
                self.log(f"price feed dropped ({type(exc).__name__}); reconnecting in {delay} s")
            finally:
                self._socket, self.connected = None, False
            if self.ended:
                return
            try:
                await asyncio.wait_for(stop.wait(), timeout=delay)
            except asyncio.TimeoutError:
                pass
            delay = min(30, delay * 2)
