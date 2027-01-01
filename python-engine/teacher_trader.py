"""Teacher Execution trader: trades the teacher's admitted calls by the owner's rules.

  TE_MODE=paper   (default) live Kite prices, fills simulated at the ask / bid, a wallet that
                  starts at TE_PAPER_WALLET (Rs 15,000) and carries over day to day. The wallet
                  is worked out from the saved trades (start + every trade's money in and out),
                  so a restart at any point can never pay or charge a fill twice.
  TE_MODE=real    real orders on the owner's Zerodha account (product MIS, limit orders only,
                  a stop-loss order at Zerodha as a safety net). The money for a buy is the own
                  free cash Zerodha shows that day (Sentinel's "no extra margin" rule).

It reads the calls the watch-only reader admitted (data/teacher_execution.db, read only),
runs one teacher_trade.TeacherTrade per call under one TeacherBook per day, gets prices from
its own Kite WebSocket, and posts every step to the Teacher group (TEACHER_BOT_TOKEN /
TEACHER_CHAT_ID), with Exit / Keep buttons for the teacher's exit messages:

  * tagged (a Telegram reply) to a call we hold: ask; no answer in TE_APPROVAL_SEC (30 s): exit
  * tagged to a call still waiting to buy: cancel it at once (no money in it)
  * not tagged: ask; never exit on a timeout

Real mode: every 5 s Zerodha's order list and position are the truth. Finished orders not yet
counted are counted (late buys, also after the trade closed, stops that sold while the trader was
down, sells whose reply was lost), a buy order still working for a call that is not buying is
cancelled, and each option's stop orders are made to cover what Zerodha holds less what working
sells will sell. The position and the order list are cross-checked: the stop order covers only
what both agree on, is never cut on the word of one alone, and after any cancel both are read
again before a new stop order is placed. A buy whose order never shows in Zerodha's list ends
the call (never a second buy while the first may still fill). A trade still held at the report
time (no live price to sell it) is booked at the last price seen, as an estimate; an earlier
day's unbooked trade is booked at start (real: only once Zerodha shows nothing held).

Reading the teacher's instructions (each on unless set to off, 22 Dec 2026; reader and trader
read the same .env):
  TE_REPAIR_TARGETS      the reader splits one merged later target when only one reading fits
  TE_READ_ALL            the reader also reads calls written untidily (typing slips, unknown words, "Above ..
                         wait for level", no index named), and an expiry tag of the other index means the
                         nearest expiry. Off: such calls are held, as before 31 Dec 2026.
  TE_CORRECTIONS         a reply to a call (or an edit of it) naming another option pauses the call
                         while it is still waiting to buy, and an owner chooses: the named option,
                         the old one, or neither. No answer: no buy. A bought call never switches.
  TE_FRESH_REPLACE       an explicit FRESH call with new levels takes the place of a call on the
                         same option still waiting to buy with no order ever sent.
The day's report accounts for every call the teacher posted, traded or not.

Other settings: TE_TRADING=off (no new trades; open ones are still managed), TE_CHANNEL_ID,
and the TE_* trade rules of teacher_trade.TradeRules.

  python teacher_trader.py run            # normally started by teacher_service.py --program trader
  python teacher_trader.py status         # today's trades and the paper wallet
  python teacher_trader.py check          # read-only: Kite login, order route, free cash, option list
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import secrets
import sqlite3
import sys
import time as _time
from collections import deque
from dataclasses import dataclass, field, replace
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Callable, Dict, Optional

import teacher_calendar as calendar
import teacher_telegram as tt
from teacher_broker import (PAISA, AlreadyHeld, BrokerError, Fill, KiteBroker, PaperBroker, RealSettings,
                            order_ids, order_tag, side_charges, tag_prefix)
from teacher_kite import Contract, Instruments, KiteError, KiteRest, TickFeed, load_config
from teacher_observer import CALL_SOURCE_DELETED, CORRECTION
from teacher_parser import CANCEL, ENTRY_KINDS, EXIT, STOP_CHANGE, UNCLEAR, normalize
from teacher_partner import PartnerBuys, PartnerSettings
from teacher_partner import check as partner_check
from teacher_trade import (ACTIVE, BUY, BUYING, CANCEL as A_CANCEL, CANCELLED, CLOSED, IST, MOVE_STOP, OPEN, SELL,
                           SELLING, SET_STOP, WAITING, CallLevels, Quote, TeacherBook, TeacherTrade,
                           EXPIRY_SECOND, EXPIRY_STEPS, FELL, MORE_LOTS, SELL_PART, STRETCH3, GUARDIANS, SENSEX_NAME, SENSEX_PAPER_FROM,
                           SPECIAL_DAYS, TOUCHED, USUAL_SECOND, TradeRules, _d, _price,
                           depth_price, offered, sized, to_tick)
from teacher_room import ROOM, T1, WIDE, Moves, Twin
from teacher_oi import INDEX_TOKEN, STRIKE_STEP, WATCH_STRIKES, IndexHistory, OiBoard

ENGINE_DIR = Path(__file__).resolve().parent
DATA = ENGINE_DIR / "data"
LEDGER_DB = DATA / "teacher_execution.db"
TRADER_DB = DATA / "teacher_trader.db"
ZERO_HERO = -1002614416699

CANCEL_WORDS = re.compile(r"\b(ignore|avoid|cancel|skip|don'?t buy|dont buy|do not buy|no entry)\b")
EXIT_WORDS = re.compile(r"\b(exit|book|square off|sl hit)\b")
SECOND_REASONS = {"second_back": "back at the buy after the first stop was touched",      # TE_SENSEX_SECOND
                  "second_late": "not back at the buy in time after the first stop was touched",
                  "back_from_fall": f"back at the buy price after a fall of {EXPIRY_STEPS.fell} points"}      # TE_SENSEX_STEPS
NOTIFY_STOP_REASONS = ("stop", "stop_raised", "profit_lock")      # target_N is also announced
ORDER_COSTS = Decimal("47.2")               # the fixed fees of one buy and one sale order, with GST
DAY_LIMIT_RESERVE = Decimal(100)   # hard day limit: kept free for a sale a little below its stop
UNTAGGED_ASK_SEC = 900                    # an untagged question stays open 15 min, then "kept"
FRESH_QUOTE_SEC = 30                      # an older price is never used to sell (paper or real)
UNCLEAR_BUY_SEC = 60                      # an unclear buy order is looked for this long, then the call ends
UNCLEAR_ASK_SEC = 90                      # an order unclear this long: ask the owner to look in Zerodha
MISMATCH_ALERT_SEC = 15                   # position and order list disagreeing this long: tell the owner
OLD_ZERO_READS = 2                        # real: consistent "nothing held" reads (a minute apart) to book an old day
CLOSER = "closer when T1 is under"         # in the start message: the close-T1 lock is on (the evening check reads it)
KEEPER = "Not on expiry day:"              # ... and so is TE_OTHER_DAYS_LOCK
READS_ALL = "Untidy calls are read too."   # ... and so is TE_READ_ALL
LOCK_FROM = "The NIFTY profit lock starts at"           # ... TE_NIFTY_LOCK_AT, when it is not the usual start
WALLET_PART = "of the wallet at most in one trade."    # ... and TE_WALLET_PART


def now_ist() -> datetime:
    return datetime.now(IST)


def _print_line(msg: str) -> None:
    try:
        print(f"{now_ist():%H:%M:%S} {msg}", flush=True)
    except (OSError, ValueError):               # a log line must never stop the trader
        pass


# =============================================================================== settings
@dataclass(frozen=True)
class TraderSettings:
    mode: str = "paper"
    paper_wallet: Decimal = Decimal(15000)
    trading: bool = True
    approval_sec: int = 30
    channel_id: int = ZERO_HERO
    max_call_age_sec: int = 60            # a call first seen later than this is not traded
    max_followup_age_sec: int = 300
    buy_attempts: int = 3                 # marketable limit buys per call before giving up
    repeat_calls: bool = True             # a new call on an option already called today (none live)
    corrections: bool = False             # the teacher names another option for a call: ask an owner
    read_all: bool = False                # an expiry tag of the other index means the nearest expiry (TE_READ_ALL)
    fresh_replace: bool = False           # a FRESH call replaces an untouched waiting one on its option
    delete_cancels: bool = False          # a call the teacher deletes before we bought it ends, freeing its slot
    delete_exits: bool = False            # ... one we hold is sold, or in profit gets a stop at the buy plus costs
    order_push: bool = True               # real: Zerodha's order messages cut the waits between order reads short
    product: str = "MIS"                  # real orders: MIS (Zerodha squares off at the close) or NRML
    session_from: time = time(8, 55)
    session_until: time = time(15, 45)
    report_at: time = time(15, 35)
    owner_ids: frozenset = frozenset()    # Telegram user ids allowed to press the group's buttons

    def __post_init__(self):
        if self.mode not in ("paper", "real"):
            raise ValueError(f"TE_MODE must be paper or real, got {self.mode!r}")
        if self.product not in ("MIS", "NRML"):
            raise ValueError(f"TE_PRODUCT must be MIS or NRML, got {self.product!r}")
        if self.paper_wallet <= 0 or self.approval_sec < 5:
            raise ValueError("TE_PAPER_WALLET must be positive and TE_APPROVAL_SEC at least 5")

    @classmethod
    def from_env(cls, get: Callable[[str], Optional[str]] = tt.read_setting) -> "TraderSettings":
        kw = {}
        if get("TE_MODE"):
            kw["mode"] = get("TE_MODE").strip().lower()
        if (get("TE_STRATEGY") or "").strip().lower() in STRETCH3:
            kw["paper_wallet"] = Decimal(25000)  # profile seed, never a deposit into an active ledger
        elif get("TE_PAPER_WALLET"):
            kw["paper_wallet"] = _d(get("TE_PAPER_WALLET"))
        if get("TE_TRADING"):
            kw["trading"] = get("TE_TRADING").strip().lower() not in ("off", "0", "false", "no")
        if get("TE_APPROVAL_SEC"):
            kw["approval_sec"] = int(get("TE_APPROVAL_SEC"))
        if get("TE_CHANNEL_ID"):
            kw["channel_id"] = int(get("TE_CHANNEL_ID"))
        if get("TE_PRODUCT"):
            kw["product"] = get("TE_PRODUCT").strip().upper()
        if get("TE_REPEAT_CALLS"):
            kw["repeat_calls"] = get("TE_REPEAT_CALLS").strip().lower() not in ("off", "0", "false", "no")
        kw["corrections"] = tt.onoff(get("TE_CORRECTIONS") or "on")
        kw["read_all"] = tt.onoff(get("TE_READ_ALL") or "on")
        kw["fresh_replace"] = tt.onoff(get("TE_FRESH_REPLACE") or "on")
        kw["delete_cancels"] = tt.onoff(get("TE_DELETE_CANCELS") or "on")
        kw["delete_exits"] = tt.onoff(get("TE_DELETE_EXITS") or "on")
        kw["order_push"] = tt.onoff(get("TE_ORDER_PUSH") or "on")
        if get("TEACHER_OWNER_IDS"):
            kw["owner_ids"] = frozenset(int(x) for x in get("TEACHER_OWNER_IDS").replace(" ", "").split(",") if x)
        return cls(**kw)


# =============================================================================== stores
TRADER_SCHEMA = """
CREATE TABLE IF NOT EXISTS tt_trades(
  call_id TEXT NOT NULL, mode TEXT NOT NULL, day TEXT NOT NULL,
  contract TEXT NOT NULL, levels TEXT NOT NULL, received_at TEXT NOT NULL, planned_qty INTEGER NOT NULL,
  snap TEXT NOT NULL, stop_order TEXT, counted TEXT NOT NULL,
  buy_attempts INTEGER NOT NULL, sell_rounds INTEGER NOT NULL, stop_moves INTEGER NOT NULL,
  bought_qty INTEGER NOT NULL, buy_value TEXT NOT NULL, buy_orders INTEGER NOT NULL,
  sold_qty INTEGER NOT NULL, sell_value TEXT NOT NULL, sell_orders INTEGER NOT NULL,
  net TEXT, retry_exit TEXT, needs_recovery INTEGER NOT NULL, updated TEXT NOT NULL,
  PRIMARY KEY(call_id, mode));
CREATE TABLE IF NOT EXISTS tt_kv(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS tt_journal(id INTEGER PRIMARY KEY, at TEXT NOT NULL, mode TEXT NOT NULL,
  call_id TEXT, text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS tt_fill_notices(id INTEGER PRIMARY KEY, mode TEXT NOT NULL, text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS tt_pending(tag TEXT PRIMARY KEY, mode TEXT NOT NULL, kind TEXT NOT NULL,
  qty INTEGER NOT NULL, sym TEXT NOT NULL, order_id TEXT, since TEXT NOT NULL, resolved TEXT, how TEXT);
CREATE TABLE IF NOT EXISTS tt_seen(order_id TEXT NOT NULL, mode TEXT NOT NULL, day TEXT NOT NULL,
  sym TEXT NOT NULL, side TEXT NOT NULL, filled INTEGER NOT NULL, PRIMARY KEY(order_id, mode));
CREATE TABLE IF NOT EXISTS tt_working(order_id TEXT NOT NULL, mode TEXT NOT NULL, day TEXT NOT NULL,
  sym TEXT NOT NULL, side TEXT NOT NULL, PRIMARY KEY(order_id, mode));
CREATE TABLE IF NOT EXISTS tt_calls(call_id TEXT NOT NULL, mode TEXT NOT NULL, at TEXT NOT NULL,
  outcome TEXT NOT NULL, PRIMARY KEY(call_id, mode));
CREATE TABLE IF NOT EXISTS tt_room(call_id TEXT NOT NULL, mode TEXT NOT NULL, day TEXT NOT NULL,
  kind TEXT NOT NULL, snap TEXT NOT NULL, locked INTEGER NOT NULL, exit TEXT, updated TEXT NOT NULL,
  PRIMARY KEY(call_id, mode));
CREATE TABLE IF NOT EXISTS tt_sales(call_id TEXT NOT NULL, mode TEXT NOT NULL, day TEXT NOT NULL,
  data TEXT NOT NULL, PRIMARY KEY(call_id, mode));
"""


def contract_to_json(c: Contract) -> str:
    return json.dumps({"underlying": c.underlying, "strike": c.strike, "option_type": c.option_type,
                       "expiry": c.expiry.isoformat(), "exchange": c.exchange, "tradingsymbol": c.tradingsymbol,
                       "token": c.token, "lot_size": c.lot_size, "tick": str(c.tick)})


def contract_from_json(text: str) -> Contract:
    d = json.loads(text)
    return Contract(d["underlying"], int(d["strike"]), d["option_type"], date.fromisoformat(d["expiry"]),
                    d["exchange"], d["tradingsymbol"], int(d["token"]), int(d["lot_size"]), Decimal(d["tick"]))


def levels_to_json(lv: CallLevels) -> str:
    return json.dumps({"entry_low": str(lv.entry_low), "entry_high": str(lv.entry_high),
                       "targets": [str(t) for t in lv.targets], "stop": str(lv.stop)})


def levels_from_json(text: str) -> CallLevels:
    d = json.loads(text)
    return CallLevels(_d(d["entry_low"]), _d(d["entry_high"]), tuple(_d(t) for t in d["targets"]), _d(d["stop"]))


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(str(path), isolation_level=None)
        self.db.row_factory = sqlite3.Row
        if str(path) != ":memory:":
            self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(TRADER_SCHEMA)

    def get(self, key: str) -> Optional[str]:
        row = self.db.execute("SELECT value FROM tt_kv WHERE key=?", (key,)).fetchone()
        return row["value"] if row else None

    def put(self, key: str, value) -> None:
        self.db.execute("INSERT OR REPLACE INTO tt_kv(key,value) VALUES(?,?)", (key, str(value)))

    def journal(self, mode: str, call_id: Optional[str], text: str) -> None:
        self.db.execute("INSERT INTO tt_journal(at,mode,call_id,text) VALUES(?,?,?,?)",
                        (now_ist().isoformat(timespec="seconds"), mode, call_id, text))

    def note_call(self, mode: str, call_id: str, outcome: str) -> None:
        """Why a call never became a trade (or gave its place away), for the day's report."""
        self.db.execute("INSERT OR REPLACE INTO tt_calls(call_id,mode,at,outcome) VALUES(?,?,?,?)",
                        (call_id, mode, now_ist().isoformat(timespec="seconds"), outcome))

    def call_notes(self, mode: str) -> dict:
        return {r["call_id"]: r["outcome"] for r in
                self.db.execute("SELECT call_id, outcome FROM tt_calls WHERE mode=?", (mode,))}

    def save(self, mode: str, *lives: "Live") -> None:
        """Save the trade (several: all or none); in the same database write, its orders still
        unsettled (see teacher_broker.MemoryPending) that it now holds - its stop order, or orders
        it has counted - are settled: a crash can never leave an order both settled and unowned."""
        self.db.execute("BEGIN IMMEDIATE")
        try:
            for live in lives:
                self._write(mode, live)
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise

    def _write(self, mode: str, live: "Live") -> None:
        t = live.trade
        ids = sorted({str(i) for i in live.counted} | ({str(live.stop_order)} if live.stop_order else set()))
        self.db.execute(
            "INSERT OR REPLACE INTO tt_trades VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (live.call_id, mode, live.day.isoformat(), contract_to_json(live.contract),
             levels_to_json(live.levels), live.received_at.isoformat(), live.planned_qty,
             json.dumps(t.snapshot()), live.stop_order, json.dumps(sorted(live.counted)), live.buy_attempts,
             live.sell_rounds, live.stop_moves, live.bought_qty, str(live.buy_value), live.buy_orders,
             live.sold_qty, str(live.sell_value), live.sell_orders, None if live.net is None else str(live.net),
             live.retry_exit, int(live.needs_recovery), now_ist().isoformat(timespec="seconds")))
        if ids:
            self.db.execute(f"UPDATE tt_pending SET resolved=?, how=? WHERE mode=? AND resolved IS NULL AND "
                            f"order_id IN ({','.join('?' * len(ids))})",
                            (now_ist().isoformat(timespec="seconds"), f"taken over by {live.call_id}", mode,
                             *ids))

    def trades(self, mode: str, day: date) -> list:
        return self.db.execute("SELECT * FROM tt_trades WHERE mode=? AND day=? ORDER BY received_at",
                               (mode, day.isoformat())).fetchall()

    def save_sale(self, mode: str, live: "Live", data: dict) -> None:
        """How and when a real trade was sold (Trader._note_sale): a record only, never read back here."""
        self.db.execute("INSERT OR REPLACE INTO tt_sales VALUES(?,?,?,?)",
                        (live.call_id, mode, live.day.isoformat(), json.dumps(data)))

    def save_room(self, mode: str, live: "Live") -> None:
        """The other NIFTY lock followed beside this trade (teacher_room.Twin): for the report only."""
        w = live.room
        self.db.execute("INSERT OR REPLACE INTO tt_room VALUES(?,?,?,?,?,?,?,?)",
                        (live.call_id, mode, live.day.isoformat(), w.kind, json.dumps(w.snapshot()), int(w.locked),
                         None if w.exit is None else str(w.exit), now_ist().isoformat(timespec="seconds")))

    def room(self, mode: str, call_id: str):
        return self.db.execute("SELECT * FROM tt_room WHERE mode=? AND call_id=?", (mode, call_id)).fetchone()

    def room_results(self, mode: str, kind: str, until: date) -> list:
        """(day, rupees of the other lock less ours) of every booked trade whose lock started."""
        rows = self.db.execute("SELECT r.day, r.exit, t.sold_qty, t.sell_value FROM tt_room r JOIN tt_trades t USING(call_id, mode)"
                               " WHERE r.mode=? AND r.kind=? AND r.day<=? AND r.locked=1 AND r.exit IS NOT NULL"
                               " AND t.net IS NOT NULL AND t.sold_qty>0 ORDER BY r.day",
                               (mode, kind, until.isoformat())).fetchall()
        return [(r["day"], _d(r["exit"]) * r["sold_qty"] - _d(r["sell_value"])) for r in rows]

    def money_flow(self, mode: str) -> Decimal:
        """Money in and out of every saved trade of this mode: sells less buys, after costs.
        The paper wallet is its start plus this, so it changes exactly when a trade is saved."""
        total = Decimal(0)
        for r in self.db.execute("SELECT contract, buy_value, buy_orders, sell_value, sell_orders FROM tt_trades"
                                 " WHERE mode=?", (mode,)):
            ex = json.loads(r["contract"])["exchange"]
            bv, sv = _d(r["buy_value"]), _d(r["sell_value"])
            total += (sv - side_charges(ex, "SELL", sv, r["sell_orders"])
                      - bv - side_charges(ex, "BUY", bv, r["buy_orders"]))
        return total

    def unfinished_before(self, mode: str, day: date) -> list:
        """Earlier days' trades never booked (no net) and not ended: held, or still waiting."""
        rows = self.db.execute("SELECT * FROM tt_trades WHERE mode=? AND day<? AND net IS NULL ORDER BY received_at",
                               (mode, day.isoformat())).fetchall()
        return [r for r in rows if json.loads(r["snap"]).get("state") in (WAITING, BUYING, OPEN, SELLING)]


class StorePending:
    """Real orders not settled yet, kept in SQLite (they survive a restart). The rules are
    teacher_broker.MemoryPending's; an order taken over by its trade is settled in Store.save."""

    def __init__(self, store: "Store", mode: str, clock: Callable[[], datetime]):
        self.db, self.mode, self.clock = store.db, mode, clock
        self._wc: Optional[tuple] = None          # (day, tt_working rows of that day)

    def next_seq(self) -> int:
        """The next order number, saved before it is used (never handed out twice)."""
        key = f"order_seq_{self.mode}"
        self.db.execute("BEGIN IMMEDIATE")
        try:
            row = self.db.execute("SELECT value FROM tt_kv WHERE key=?", (key,)).fetchone()
            n = (int(row["value"]) if row else 0) + 1
            self.db.execute("INSERT OR REPLACE INTO tt_kv(key,value) VALUES(?,?)", (key, str(n)))
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
        return n

    def note_fill(self, order_id: str, sym: str, side: str, filled: int) -> None:
        self.db.execute("INSERT INTO tt_seen(order_id,mode,day,sym,side,filled) VALUES(?,?,?,?,?,?) "
                        "ON CONFLICT(order_id,mode) DO UPDATE SET filled=MAX(filled, excluded.filled)",
                        (str(order_id), self.mode, self.clock().date().isoformat(), sym, side, int(filled)))

    def fills(self) -> dict:
        rows = self.db.execute("SELECT * FROM tt_seen WHERE mode=? AND day=?",
                               (self.mode, self.clock().date().isoformat())).fetchall()
        return {r["order_id"]: (r["sym"], r["side"], int(r["filled"])) for r in rows}

    def note_working(self, order_id: str, sym: str, side: str) -> None:
        if self._working().get(str(order_id)) != (sym, side):     # (written only when it changes)
            self.db.execute("INSERT OR REPLACE INTO tt_working(order_id,mode,day,sym,side) VALUES(?,?,?,?,?)",
                            (str(order_id), self.mode, self.clock().date().isoformat(), sym, side))
            self._wc[1][str(order_id)] = (sym, side)

    def forget_working(self, order_id: str) -> None:
        if str(order_id) in self._working():
            self.db.execute("DELETE FROM tt_working WHERE order_id=? AND mode=?", (str(order_id), self.mode))
            self._wc[1].pop(str(order_id), None)

    def workings(self) -> dict:
        return dict(self._working())

    def _working(self) -> dict:
        """Today's rows of tt_working (read once a day, then kept in step with every write)."""
        day = self.clock().date().isoformat()
        if self._wc is None or self._wc[0] != day:
            rows = self.db.execute("SELECT * FROM tt_working WHERE mode=? AND day=?", (self.mode, day)).fetchall()
            self._wc = (day, {r["order_id"]: (r["sym"], r["side"]) for r in rows})
        return self._wc[1]

    def add(self, tag: str, kind: str, qty: int, sym: str, order_id: Optional[str] = None) -> None:
        self.db.execute("INSERT OR REPLACE INTO tt_pending(tag,mode,kind,qty,sym,order_id,since,resolved,how)"
                        " VALUES(?,?,?,?,?,?,?,NULL,NULL)",
                        (tag, self.mode, kind, int(qty), sym, order_id, self.clock().isoformat(timespec="seconds")))

    def known(self, tag: str, order_id: str) -> None:
        self.db.execute("UPDATE tt_pending SET order_id=? WHERE tag=? AND resolved IS NULL", (str(order_id), tag))

    def resolve(self, tag: str, how: str = "reply") -> None:
        self.db.execute("UPDATE tt_pending SET resolved=?, how=? WHERE tag=? AND resolved IS NULL",
                        (self.clock().isoformat(timespec="seconds"), how, tag))

    def resolve_ids(self, ids, how: str) -> None:
        for row in self.open():
            if row["order_id"] and row["order_id"] in {str(i) for i in ids if i}:
                self.resolve(row["tag"], how)

    def open(self, sym: Optional[str] = None) -> list:
        rows = self.db.execute("SELECT * FROM tt_pending WHERE mode=? AND resolved IS NULL ORDER BY since",
                               (self.mode,)).fetchall()
        return [dict(r) for r in rows if sym is None or r["sym"] == sym]


class Ledger:
    """The reader's ledger, opened read only."""

    def __init__(self, path, channel_id: int):
        self.path, self.channel_id = Path(path), channel_id

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(f"file:{self.path.as_posix()}?mode=ro", uri=True, timeout=5)
        conn.row_factory = sqlite3.Row
        return conn

    def max_event(self) -> int:
        with self._conn() as c:
            return int(c.execute("SELECT COALESCE(MAX(event_id),0) FROM te_events").fetchone()[0])

    def events_after(self, event_id: int, limit: int = 200) -> list:
        with self._conn() as c:
            return c.execute(
                "SELECT e.event_id, e.message_id, e.kind AS ekind, e.reply_to, e.receipt_time, e.text,"
                " i.kind, i.decision, i.reasons, i.call_id, i.fields,"
                " EXISTS(SELECT 1 FROM te_actions a WHERE a.event_id=e.event_id AND a.action='OBSERVE_ENTRY')"
                " AS admitted"
                " FROM te_events e JOIN te_interpretations i ON i.event_id=e.event_id"
                " WHERE e.event_id>? AND e.channel_id=? ORDER BY e.event_id LIMIT ?",
                (event_id, self.channel_id, limit)).fetchall()

    def call(self, call_id: str):
        with self._conn() as c:
            return c.execute("SELECT * FROM te_calls WHERE call_id=?", (call_id,)).fetchone()

    def day_calls(self, day: date) -> list:
        """Every call posted that day, oldest first: {call_id, message_id, at, what, reasons, edited,
        deleted}. Chatter with a buy word but no option or levels is not a call (owner rule)."""
        with self._conn() as c:
            rows = c.execute(
                "SELECT e.message_id, e.kind AS ekind, e.source_time, e.receipt_time, i.kind, i.decision,"
                " i.reasons, i.call_id, i.fields FROM te_events e JOIN te_interpretations i ON i.event_id=e.event_id"
                " WHERE e.channel_id=? AND substr(e.receipt_time,1,10) IN (?,?) ORDER BY e.event_id",
                (self.channel_id, day.isoformat(), (day - timedelta(days=1)).isoformat())).fetchall()
        calls: Dict[int, dict] = {}
        for r in rows:
            mid, reasons = r["message_id"], json.loads(r["reasons"] or "[]")
            if mid in calls:
                calls[mid]["deleted"] |= r["ekind"] == "delete"
                calls[mid]["edited"] |= "edited_after_receipt" in reasons
                continue
            if (r["ekind"] == "delete" or r["kind"] not in ENTRY_KINDS or r["decision"] == "NO_ACTION"
                    or datetime.fromisoformat(r["source_time"]).astimezone(IST).date() != day):
                continue
            f = json.loads(r["fields"] or "{}")
            low, high = f.get("entry_low"), f.get("entry_high")
            what = " ".join(str(x) for x in (f.get("underlying"), f.get("strike"), f.get("option_type")) if x)
            if low:
                what += f" @{low}" if low == high else f" @{low}-{high}"
            calls[mid] = {"call_id": r["call_id"] or f"{self.channel_id}:{mid}", "message_id": mid,
                          "at": datetime.fromisoformat(r["receipt_time"]).astimezone(IST),
                          "what": what or "unreadable call", "reasons": reasons, "edited": False, "deleted": False}
        return list(calls.values())

    def link(self, message_id: Optional[int]) -> Optional[str]:
        if message_id is None:
            return None
        with self._conn() as c:
            row = c.execute("SELECT call_id FROM te_message_links WHERE channel_id=? AND message_id=?",
                            (self.channel_id, message_id)).fetchone()
        return row["call_id"] if row else None


# =============================================================================== live trade
@dataclass
class Live:
    call_id: str
    day: date
    contract: Contract
    levels: CallLevels
    trade: TeacherTrade
    received_at: datetime
    planned_qty: int
    stop_order: Optional[str] = None
    counted: set = field(default_factory=set)
    buy_attempts: int = 0
    sell_rounds: int = 0
    stop_moves: int = 0
    bought_qty: int = 0
    buy_value: Decimal = Decimal(0)
    buy_orders: int = 0
    sold_qty: int = 0
    sell_value: Decimal = Decimal(0)
    sell_orders: int = 0
    net: Optional[Decimal] = None
    retry_exit: Optional[str] = None
    needs_recovery: bool = False
    last_unfilled: float = 0.0
    next_retry: float = 0.0
    next_protect: float = 0.0                 # real: earliest time to place a missing stop order again
    unclear_until: float = 0.0                # real: an unclear buy is looked for in Zerodha's list until then
    unclear_tag: Optional[str] = None         # ... the tag of that order
    version: int = 0                          # +1 at every order action: a Zerodha read from before is stale
    fix: Optional[dict] = None                # the teacher named another option: see Trader.propose
    deleted: bool = False                     # TE_DELETE_CANCELS: the teacher deleted the post of this call
    before: Optional[int] = None              # TE_SENSEX_STEPS: SENSEX calls posted before it that day (Trader._late)
    last_px: Optional[Decimal] = None         # the last sell-side price seen (bid, else last traded)
    last_px_at: Optional[datetime] = None
    px_saved_at: Optional[datetime] = None
    why_unfilled: str = ""                    # real: Zerodha's words on the last buy that filled nothing
    ticks: deque = field(default_factory=lambda: deque(maxlen=5000))   # real: prices not looked at yet
    moves: Optional[Moves] = None             # TE_NIFTY_ROOM: the option's normal movement since the call
    room: Optional[Twin] = None               # ... the lock not in use, followed beside this trade
    room_broken: bool = False                 # ... it failed once: not followed any more
    room_freed: bool = False                  # ... ended after the trade: its price is not needed any more
    sent_at: Optional[float] = None           # when the last buy order left (monotonic; None after a restart)
    sale: dict = field(default_factory=dict)  # real: how its sale is going (Trader._note_sale); not saved
    sell_ids: list = field(default_factory=list)   # ... the orders that sold it (counted ones)
    worker: Optional[asyncio.Task] = None     # real: looks at them, one at a time (Trader._work)
    next_part: float = 0.0                    # TE_SENSEX_FIVE: earliest time to try the sale of the lots above three again
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    def __post_init__(self):
        self._sync_part()

    @property
    def held(self) -> int:
        return self.bought_qty - self.sold_qty

    @property
    def usual_qty(self) -> int:
        """TE_SENSEX_FIVE: the units of the usual three lots."""
        return EXPIRY_STEPS.near_lots * self.contract.lot_size

    @property
    def part(self) -> int:
        """TE_SENSEX_FIVE: units held above the usual three lots. They have a stop of their own (TeacherTrade.part_stop)."""
        return max(0, self.held - self.usual_qty) if self.trade.expiry_steps is not None else 0

    def _sync_part(self) -> None:
        self.trade.part = self.part > 0
        self.trade.part_due = self.trade.part_due and self.trade.part

    @property
    def paused(self) -> bool:
        """Waiting to buy, but which option the teacher means is an open question: no buy."""
        return self.fix is not None and self.fix["status"] == "open" and self.trade.state == WAITING

    @property
    def withdrawn(self) -> bool:
        """Deleted by the teacher and not bought: no buy; the call ends as soon as no order is out."""
        return self.deleted and self.trade.state == WAITING

    @property
    def untouched(self) -> bool:
        """Waiting to buy with no order ever sent and none pending."""
        return (self.trade.state == WAITING and not self.buy_attempts and not self.bought_qty
                and not self.needs_recovery and not self.retry_exit)

    def _new_orders(self, fill: Fill) -> int:
        """Executed orders in this fill not already counted for the trade (an order filled in
        parts, its parts counted at different times, pays brokerage once)."""
        return max(0, fill.orders - len(order_ids(fill.filled_ids) & order_ids(self.counted)))

    def absorb_buy(self, fill: Fill) -> None:
        self.buy_orders += self._new_orders(fill)
        self.counted.update(fill.ids)
        self.bought_qty += fill.qty
        self.buy_value += fill.value
        self._sync_part()

    def absorb_sell(self, fill: Fill) -> None:
        self.sell_orders += self._new_orders(fill)
        self.counted.update(fill.ids)
        self.sell_ids += fill.filled_ids
        self.sold_qty += fill.qty
        self.sell_value += fill.value
        self._sync_part()

    def instrument(self) -> str:
        c = self.contract
        return f"{c.underlying} {c.strike} {c.option_type} {c.expiry:%d %b}"

    def target_text(self) -> str:
        return "Targets " + " · ".join(f"T{i} {money(px)}" for i, px in enumerate(self.levels.targets, 1))

    def partial_sale(self, fill: Fill) -> str:
        entry = self.buy_value / self.bought_qty
        return (f"➖ Partial sale of {self.instrument()} · {fill.qty} at {fill.price:.2f}\n"
                f"Gross P&L on this sale {money(fill.value - entry * fill.qty)} before costs. "
                f"{self.held} still held.")

    def blocking_text(self) -> str:
        lv = self.levels
        return (f"{self.received_at.astimezone(IST):%H:%M} {self.contract.strike} {self.contract.option_type} "
                f"@{lv.entry_low}, {'waiting' if self.trade.state == WAITING else 'bought'}")

    def entry_status(self) -> str:
        # An attempt counter is persisted before submission. It cannot prove rejection.
        if self.needs_recovery or self.trade.end_reason == "buy_order_unclear":
            return "Buy status uncertain. Check Zerodha orders."
        if self.buy_attempts:
            why = f" Zerodha: {self.why_unfilled}." if self.why_unfilled else ""
            return f"Buy attempts recorded: {self.buy_attempts}. No fill confirmed.{why}"
        return "No buy attempted for this call."

    def watch_ended(self, reason: str) -> str:
        rules = self.trade.rules
        detail = {
            "index_ran_without_oi": "the index moved in our direction but open interest did not confirm it",
            "entry_cutoff": f"new entries close at {rules.entry_cutoff:%H:%M} IST",
            "expiry_day_stop": f"entries for this expiring option close at {rules.early_stop:%H:%M} IST",
            "entry_wait_over": "the entry window expired",
            "stop_hit_before_entry": f"price reached the teacher stop of {money(self.levels.stop)} before entry",
            "teacher_cancel": "the teacher cancelled this call",
            "teacher_deleted": "the teacher deleted this call",
            "buy_not_filled": "the buy attempt limit was reached",
            "replaced_by_fresh_call": "the teacher's fresh call on this option took its place",
            "contract_corrected": "the teacher corrected the option",
            "paper_only": f"{self.contract.underlying} is on paper only, no real order",
            "sensex_loss_limit": f"today's SENSEX loss limit of {money(EXPIRY_STEPS.day_limit)} is reached",
            "dropped_by_owner": "dropped by the owner after the teacher's correction",
        }.get(reason, reason.replace("_", " "))
        return f"⏭ {self.label()} · Entry watch cancelled: {detail}. {self.entry_status()}"

    def sale_text(self, exit_price: Decimal, charges: Decimal, estimated: bool) -> str:
        result = "profit" if self.net > 0 else "loss" if self.net < 0 else "break-even"
        reason = self.trade.end_reason.replace("_", " ")
        if self.trade.end_reason == "protected" and self.trade.stop is not None:
            reason = f"trailing stop triggered (SL {money(self.trade.stop)})"
        elif self.trade.end_reason == "guardian" and self.trade.stop is not None:
            reason = f"SENSEX guardian stop triggered (SL {money(self.trade.stop)})"
        elif self.trade.end_reason == "profit_step" and self.trade.stop is not None:
            reason = f"profit step triggered (SL {money(self.trade.stop)})"
        elif self.trade.end_reason == "sensex_loss_limit":
            reason = "today's SENSEX loss limit reached with open trades counted"
        elif self.trade.end_reason == "early_lock" and self.trade.stop is not None:
            reason = f"early profit lock triggered (SL {money(self.trade.stop)})"
        elif self.trade.end_reason == "day_limit_stop" and self.trade.stop is not None:
            reason = f"stop set by today's loss limit triggered (SL {money(self.trade.stop)})"
        elif self.trade.end_reason == "crossed_on_raise":
            reason = "price already at or below the new trailing stop"
        elif self.trade.end_reason == "oi_exit":
            reason = "price fell and open interest turned against us"
        elif self.trade.end_reason == "expiry_day_stop":
            reason = "expiry day exit at or above entry on the last traded price"
        elif self.trade.end_reason == "teacher_deleted":
            reason = "the teacher deleted the call"
        elif self.trade.end_reason == "emergency" and self.trade.stop is not None:
            reason = f"SENSEX emergency stop triggered (SL {money(self.trade.stop)})"
        elif self.trade.end_reason in SECOND_REASONS:
            reason = SECOND_REASONS[self.trade.end_reason]
        elif self.trade.end_reason == "break_even" and self.trade.stop is not None:
            reason = f"teacher had deleted the call, stop at the buy plus costs triggered (SL {money(self.trade.stop)})"
        part, rest = self.trade.part_qty, self.sold_qty - self.trade.part_qty
        two = (f" on average: {part} earlier at {self.trade.part_exit:.2f}, {rest} now at "
               f"{(self.sell_value - self.trade.part_exit * part) / rest:.2f}" if part and rest > 0 else "")
        return (f"{'🟢' if self.net >= 0 else '🔴'} Sold {self.instrument()} · {self.sold_qty} at {exit_price:.2f}{two}"
                f"{' (estimate)' if estimated else ''}\n"
                f"Avg buy {money(self.buy_value / self.bought_qty)} · Exit {reason}\n"
                f"Net {result} {money(self.net)} after {money(charges)} costs.")

    def label(self) -> str:
        lv = self.levels
        entry = f"{lv.entry_low}" if lv.entry_low == lv.entry_high else f"{lv.entry_low}-{lv.entry_high}"
        return f"{self.instrument()} @{entry}"


@dataclass
class Approval:
    aid: str                                  # random per question: old buttons never match a new one
    call_id: str
    deadline: datetime
    auto: bool
    text: str
    message_id: Optional[int] = None


def classify(kind: Optional[str], text: Optional[str]) -> Optional[str]:
    """A teacher follow-up as "exit", "cancel" or None (nothing to do)."""
    if kind == EXIT:
        return "exit"
    if kind == CANCEL:
        return "cancel"
    if kind == UNCLEAR and text:
        norm = " ".join(normalize(text).lower().split())      # "Don't buy" -> "dont buy"
        if EXIT_WORDS.search(norm):
            return "exit"
        if CANCEL_WORDS.search(norm):
            return "cancel"
    return None


def money(x) -> str:
    x = Decimal(x).quantize(PAISA)
    sign = "-" if x < 0 else ""
    return f"{sign}₹{abs(x):,.2f}"


# =============================================================================== trader
class Trader:
    def __init__(self, settings: TraderSettings, rules: TradeRules, store: Store, ledger: Ledger, *,
                 bot=None, broker=None, instruments=None, feed=None, clock=now_ist, log=None):
        self.s, self.rules, self.store, self.ledger = settings, rules, store, ledger
        self.usual = rules                        # (self.rules: the same, with that one day's own terms if any)
        self.bot, self.broker, self.instruments, self.feed = bot, broker, instruments, feed
        if instruments is not None:
            instruments.near_tag = settings.read_all
        self.clock = clock
        self.log_fn = log or _print_line
        self.mode = settings.mode
        self.live: Dict[str, Live] = {}
        self.approvals: Dict[str, Approval] = {}
        self.day: Optional[date] = None
        self.book: Optional[TeacherBook] = None
        self.last_stop_check = 0.0
        self.alerts_sent: Dict[str, float] = {}
        self.notices: list = []                   # (text, call_id) to post at the next clock tick
        self.old_checked: Optional[date] = None   # the day earlier days' unbooked trades were settled
        self.old_next = 0.0                       # real: when to look at Zerodha for them again
        self.mismatch: Dict[str, float] = {}      # option -> since when position and order list disagree
        self.old_zero: Dict[str, int] = {}        # real: old-day call -> consistent "nothing held" reads so far
        self.unclear_asks: Dict[str, str] = {}    # open question id -> tag of the unclear order (the newest only)
        self.asked_at: Dict[str, float] = {}      # tag -> when the owner was last asked (delivered)
        self.fix_asks: Dict[str, tuple] = {}      # open correction question id -> (call_id, message id)
        self.fix_next: Dict[str, float] = {}      # call_id -> earliest time to ask (again)
        self.report_next = 0.0                    # the day's report: earliest next try (if not delivered)
        self.sending_fills: set[int] = set()
        self.delivery = None  # Runtime owns the worker. Inline delivery in standalone replays.
        self.entry_segments = None  # Runtime starts real mode with no verified segments.
        self.partner = None                       # teacher_partner.PartnerBuys, the same buy for the partner (here on paper: a trial)
        self.buying: Optional[str] = None         # real: the call whose buy is under way (one at a time)
        self.index_history = IndexHistory()
        self.oi = OiBoard()                       # gsafe_smarter: open interest of the watched chain
        self.chains: Dict[str, tuple] = {}        # underlying -> (day, expiry, {(strike, CE/PE): Contract})
        self.watched: set = set()                 # tokens watched for open interest (never unsubscribed)
        self.chain_next = 0.0
        self._chain_feed = None
        if self.mode == "paper" and self.store.get("paper_base") is None:
            old = self.store.get("paper_wallet")        # the wallet as kept before 19 Dec (one-off move)
            start = _d(old) if old is not None else settings.paper_wallet
            self.store.put("paper_base", (start - self.store.money_flow("paper")).quantize(PAISA))
        if (self.mode == "paper" and rules.stretch3
                and _d(self.store.get("paper_base")) == 15000 and settings.paper_wallet == 25000
                and not self.store.db.execute("SELECT 1 FROM tt_trades WHERE mode='paper' LIMIT 1").fetchone()):
            self.store.put("paper_base", settings.paper_wallet)  # unused legacy seed only
        if self.store.get("last_event") is None:
            self.store.put("last_event", ledger.max_event())      # never trade calls from before the first start

    @property
    def broker(self):
        return self._broker

    @broker.setter
    def broker(self, broker) -> None:
        """A real broker keeps its unclear orders in this trader's database (they survive a restart)."""
        self._broker = broker
        if broker is not None and hasattr(broker, "pending"):
            broker.pending = StorePending(self.store, self.s.mode, lambda: self.clock())

    # ------------------------------------------------------------------ helpers
    def log(self, msg: str, call_id: Optional[str] = None) -> None:
        self.log_fn(msg)
        self.store.journal(self.mode, call_id, msg)

    def mode_tag(self) -> str:
        return "🧪 PAPER" if self.mode == "paper" else "💰 REAL"

    async def say(self, text: str, call_id: Optional[str] = None, buttons=None, *,
                  confirmed: bool = False) -> Optional[int]:
        self.log(text, call_id)
        if self.bot is None:
            return None
        if self.delivery is not None and not buttons and not confirmed:
            self.delivery.enqueue(text)
            return None
        return await self.bot.send(f"{self.mode_tag()} · {text}", buttons)

    async def fill_notice(self, live: Live, text: str) -> None:
        """Keep the original booking time and message until Telegram confirms delivery."""
        text = f"{text}\nLogged {self.clock():%d %b %H:%M:%S} IST"
        ident = self.store.db.execute("INSERT INTO tt_fill_notices(mode,text) VALUES(?,?)",
                                      (self.mode, text)).lastrowid
        self.log(text, live.call_id)
        if self.delivery is None:
            await self._send_fill(ident, text)
        else:
            self.delivery.enqueue(None, ident)

    async def _send_fill(self, ident: int, text: str) -> bool:
        if self.bot is None or ident in self.sending_fills:
            return False
        self.sending_fills.add(ident)
        try:
            if await self.bot.send(f"{self.mode_tag()} · {text}") is None:
                return False
            self.store.db.execute("DELETE FROM tt_fill_notices WHERE id=?", (ident,))
            return True
        finally:
            self.sending_fills.discard(ident)

    async def retry_fills(self) -> None:
        """Only replay Telegram text, never a trading action or a button."""
        if self.sending_fills:
            return
        pending = self.store.db.execute("SELECT id,text FROM tt_fill_notices WHERE mode=? ORDER BY id",
                                        (self.mode,)).fetchall()
        for row in pending:
            if not await self._send_fill(row["id"], "Delayed log · " + row["text"]):
                break

    async def alert_once(self, key: str, text: str, every_sec: float = 600) -> None:
        last = self.alerts_sent.get(key)
        if last is not None and _time.monotonic() - last < every_sec:
            self.log(text)
            return
        self.alerts_sent[key] = _time.monotonic()
        await self.say(f"⚠️ {text}")

    def wallet(self) -> Decimal:
        """Paper: the start plus every saved trade's money in and out (never kept separately)."""
        base = self.store.get("paper_base")
        return (_d(base if base is not None else self.s.paper_wallet)
                + self.store.money_flow("paper") - _d(self.store.get("paper_aside") or 0)).quantize(PAISA)

    def _set_aside(self, through: date) -> None:
        """Paper only. Rebuild the cumulative surplus from settled daily closes.
        Each new high in cumulative net sets aside only the increase. Never refill a loss.
        Replaying a close after a crash or a missed report gives the same balance."""
        if self.mode != "paper" or not self.rules.stretch3:
            return
        daily = {}
        for r in self.store.db.execute(
                "SELECT day,net FROM tt_trades WHERE mode='paper' AND day<=? AND bought_qty>0 ORDER BY day",
                (through.isoformat(),)):
            if r["net"] is None:
                return  # wait for close_leftovers or old-day settlement
            daily[r["day"]] = daily.get(r["day"], Decimal(0)) + _d(r["net"])
        peak = _d(self.store.get("paper_aside") or 0)
        total = _d(self.store.get("paper_base")) - self.s.paper_wallet
        for net in daily.values():
            total += net
            peak = max(peak, total)
        if peak > _d(self.store.get("paper_aside") or 0):
            self.store.put("paper_aside", peak.quantize(PAISA))

    def quote_of(self, live: Live) -> Optional[Quote]:
        return None if self.feed is None else self.feed.latest.get(live.contract.token)

    def fresh_quote(self, live: Live) -> Optional[Quote]:
        """The latest quote if it is at most FRESH_QUOTE_SEC old; None otherwise."""
        q = self.quote_of(live)
        if q is None or (self.clock() - q.at).total_seconds() > FRESH_QUOTE_SEC:
            return None
        return q

    def _remember_price(self, live: Live, q: Quote) -> None:
        """Keep the last sell-side price (saved every 10 s): what a trade left open at the close
        is booked at, also after a restart."""
        px = q.bid or q.ltp
        if px is None or q.at is None:
            return
        live.last_px, live.last_px_at = px, q.at
        if live.px_saved_at is None or (q.at - live.px_saved_at).total_seconds() >= 10:
            live.px_saved_at = q.at
            self.store.put(f"px_{self.mode}_{live.call_id}", f"{px}|{q.at.isoformat()}")

    def ensure_day(self, today: date) -> None:
        if self.day == today:
            return
        self._set_aside(today - timedelta(days=1))
        self.day, self.rules = today, self.usual.for_day(today)
        self.book = TeacherBook(self.rules)
        self.chains = {}                      # today's option lists and open interest start again
        self.live = {k: v for k, v in self.live.items() if v.trade.state in ACTIVE and v.day == today}
        rows = sorted(self.store.trades(self.mode, today),        # closed ones in the order they closed
                      key=lambda r: (r["net"] is None, json.loads(r["snap"]).get("exit_at") or ""))
        for row in rows:
            if row["call_id"] in self.live:
                continue
            self._restore(row)
        day, _, limit = (self.store.get(f"halted_{self.mode}") or "").partition("|")
        if day == today.isoformat():          # the loss limit was reached earlier today ...
            reached = _d(limit) if limit else self.usual.max_day_loss
            if self.rules.max_day_loss <= reached:
                self.book.halt()
            else:                             # ... but the owner has set a larger one for today since
                self.log(f"the day's limit was reached at {money(reached)}; today's is {money(self.rules.max_day_loss)}")
        for key, _ in self.book.cancel_waiting():   # e.g. a restart before their cancel was saved
            live = self.live.get(key)
            if live is not None:
                self.store.save(self.mode, live)
                self.notices.append((live.watch_ended(live.trade.end_reason) + " Checked after restart.",
                                     key))

    def _save_halt(self) -> None:
        """The day is over for new trades, also after a restart (with the limit reached when it is not the usual one)."""
        limit = self.rules.max_day_loss
        self.store.put(f"halted_{self.mode}",
                       self.day.isoformat() + ("" if limit == self.usual.max_day_loss else f"|{limit}"))

    def _restore(self, row) -> None:
        live = self._live_from_row(row)
        if self.s.delete_cancels and live.trade.state in (WAITING, BUYING):
            live.deleted = self._post_deleted(live.call_id)     # (the next clock tick ends it)
            live.trade.orphan = live.deleted and self.s.delete_exits      # (a buy that filled after all)
        self.book.restore(live.call_id, live.contract.tradingsymbol, live.trade,
                          live.net if live.trade.state == CLOSED else None)
        self.live[live.call_id] = live
        self.log(f"restored {live.label()} ({live.trade.state})", live.call_id)

    def _post_deleted(self, call_id: str) -> bool:
        """Has the teacher deleted the post of this call (or the post it was corrected from)?"""
        try:
            row = self.ledger.call(call_id.split("/", 1)[0])
        except sqlite3.Error as exc:
            self.log(f"the reader's ledger could not be read: {exc}", call_id)
            return False
        return row is not None and row["status"] == CALL_SOURCE_DELETED

    def _live_from_row(self, row) -> Live:
        """A saved trade rebuilt as it was (an order that was out is asked about again)."""
        contract, levels = contract_from_json(row["contract"]), levels_from_json(row["levels"])
        trade = TeacherTrade(levels, self.rules, datetime.fromisoformat(row["received_at"]), expiry=contract.expiry,
                             underlying=contract.underlying)
        trade.restore(json.loads(row["snap"]))
        net = None if row["net"] is None else _d(row["net"])
        live = Live(row["call_id"], date.fromisoformat(row["day"]), contract, levels, trade,
                    datetime.fromisoformat(row["received_at"]), int(row["planned_qty"]),
                    stop_order=row["stop_order"], counted=set(json.loads(row["counted"])),
                    buy_attempts=row["buy_attempts"], sell_rounds=row["sell_rounds"], stop_moves=row["stop_moves"],
                    bought_qty=row["bought_qty"], buy_value=_d(row["buy_value"]), buy_orders=row["buy_orders"],
                    sold_qty=row["sold_qty"], sell_value=_d(row["sell_value"]), sell_orders=row["sell_orders"],
                    net=net, retry_exit=row["retry_exit"], needs_recovery=bool(row["needs_recovery"]))
        if trade.state == BUYING:
            live.needs_recovery = True        # an order may be out: ask the broker before anything else
            live.unclear_tag = order_tag(live.call_id, "B", live.buy_attempts)
            live.unclear_until = _time.monotonic() + UNCLEAR_BUY_SEC
        elif trade.state == SELLING:
            trade.sell_failed()
            live.retry_exit = live.retry_exit or trade.end_reason or "restart"
        fix = self.store.get(f"fix_{self.mode}_{live.call_id}")
        if fix:                               # an unanswered correction still blocks the buy
            live.fix = json.loads(fix)
        saved = self.store.get(f"px_{self.mode}_{live.call_id}")
        if saved:
            px, _, at = saved.partition("|")
            live.last_px, live.last_px_at = _d(px), datetime.fromisoformat(at)
        self._restore_room(live)
        return live

    async def subscribe(self, live: Live) -> None:
        if self.feed is not None:
            await self.feed.subscribe(live.contract.token)

    async def unsubscribe_if_unused(self, live: Live) -> None:
        if self.feed is None or live.contract.token in self.watched:
            return
        if self.partner is not None and live.contract.token in self.partner.tokens():
            return
        if not any(o.contract.token == live.contract.token
                   and (o.trade.state in ACTIVE or (o.room is not None and o.room.running))
                   for o in self.live.values()):
            await self.feed.unsubscribe(live.contract.token)

    # ------------------------------------------------------------------ the other NIFTY lock (TE_NIFTY_ROOM)
    def _twin(self, live: Live, kind: str) -> Twin:
        return Twin(kind, live.levels, self.rules, live.received_at, expiry=live.contract.expiry,
                    movement=live.moves.value)

    def _follows_room(self, live: Live) -> bool:
        return (self.rules.smarter and self.rules.nifty_room != "off" and live.contract.underlying == "NIFTY"
                and not live.room_broken)

    def _room_failed(self, live: Live, exc: Exception) -> None:
        live.room, live.room_broken, live.trade.movement = None, True, None
        self.log(f"the other NIFTY lock is not followed any more: {type(exc).__name__}: {exc}", live.call_id)

    def _restore_room(self, live: Live) -> None:
        if not self._follows_room(live):
            return
        try:
            live.moves = Moves(live.received_at)
            live.trade.movement = live.moves.value
            row = self.store.room(self.mode, live.call_id)
            if row is not None:
                twin = self._twin(live, row["kind"])
                twin.restore(json.loads(row["snap"]))
                live.room = twin
        except Exception as exc:              # noqa: BLE001 - a record only: the trade itself comes back
            self._room_failed(live, exc)

    def _save_room(self, live: Live, at: datetime) -> None:
        """At once when it starts or ends, else at most every 5 s."""
        t = live.room.trade
        now = (t.entry_at, t.state, t.stop, live.room.leave_at, t.orphan)
        was = live.room.saved
        if was is None or was[0][:2] != now[:2] or (was[0] != now and (at - was[1]).total_seconds() >= 5):
            self.store.save_room(self.mode, live)
            live.room.saved = (now, at)

    def _note_room(self, token: int, q: Quote) -> None:
        """Every price, before the trade itself looks at it: the option's movement, and the lock that is
        not in use. Places no order and changes nothing of the trade."""
        for live in list(self.live.values()):
            if live.contract.token != token or not self._follows_room(live):
                continue
            t = live.trade
            try:
                if live.moves is None:
                    live.moves = Moves(live.received_at)
                live.moves.note(q.at, _price(q.bid))
                t.movement = live.moves.value
                if t.state == CANCELLED or t.entry_at is None or q.at < t.entry_at:
                    continue
                if live.room is None or live.room.entry_at != t.entry_at:      # (a late fill starts again)
                    if t.state == CLOSED:
                        continue
                    live.room = self._twin(live, WIDE if t.close_t1 or t.kept else T1 if self.rules.nifty_room == "on" else ROOM)
                    live.room.start(t.entry, t.entry_at, t.cost)
                    live.room.trade.orphan = t.orphan
                    live.room_freed = False
                if live.room.running:
                    live.room.follow(t, q.at)
                    live.room.on_quote(sized(q, max(1, live.bought_qty)), self.oi_signal(live, q.at))
                    self._save_room(live, q.at)
            except Exception as exc:          # noqa: BLE001 - must never reach the trade
                self._room_failed(live, exc)

    async def _room_clock(self, now: datetime) -> None:
        """Once a second: ends that no price brings (the trade's own end, the teacher's exit, 15:15)."""
        for live in list(self.live.values()):
            if live.room is not None and live.room.running:
                try:
                    live.room.follow(live.trade, now)
                    live.room.on_quote(Quote(now, None, None, None))
                    self._save_room(live, now)
                except Exception as exc:      # noqa: BLE001
                    self._room_failed(live, exc)
            if (live.room is not None or live.room_broken) and not live.room_freed \
                    and live.trade.state not in ACTIVE and (live.room is None or not live.room.running):
                live.room_freed = True
                await self.unsubscribe_if_unused(live)

    # ------------------------------------------------------------------ open interest (gsafe_smarter)
    async def _chain(self, underlying: str) -> Optional[tuple]:
        got = self.chains.get(underlying)
        if got is not None and got[0] == self.day:
            return got
        if self.instruments is None or not hasattr(self.instruments, "chain") or self.day is None:
            return None
        expiry, options = await self.instruments.chain(underlying, self.day)
        self.chains[underlying] = got = (self.day, expiry, options)
        return got

    async def _watch(self, token: int) -> None:
        if token not in self.watched and self.feed is not None:
            self.watched.add(token)
            await self.feed.subscribe(token)

    async def watch_chain(self) -> None:
        """Every 30 s: the two index prices and the options within WATCH_STRIKES strikes of the money
        (nearest expiry) stay subscribed in full mode, so their open interest builds up all day."""
        if not self.rules.smarter or self.feed is None or _time.monotonic() < self.chain_next:
            return
        if not calendar.market_day(self.clock().date()):
            return
        self.chain_next = _time.monotonic() + 30
        if self.feed is not self._chain_feed:     # a new session's feed starts empty
            self._chain_feed, self.watched = self.feed, set()
        for underlying, index_token in INDEX_TOKEN.items():
            await self._watch(index_token)
            try:
                got = await self._chain(underlying)
            except (LookupError, KiteError, ValueError) as exc:
                self.log(f"option chain of {underlying} unavailable: {exc}")
                continue
            q = self.feed.latest.get(index_token)
            if got is None or q is None or q.ltp is None:
                continue
            step = STRIKE_STEP[underlying]
            atm = int((q.ltp / step).to_integral_value()) * step
            for k in range(atm - WATCH_STRIKES * step, atm + WATCH_STRIKES * step + 1, step):
                for kind in ("CE", "PE"):
                    c = got[2].get((k, kind))
                    if c is not None:
                        await self._watch(c.token)
        for live in list(self.live.values()):
            if live.trade.state in ACTIVE:
                await self.watch_legs(live)

    def _legs(self, live: Live) -> Optional[dict]:
        c = live.contract
        got = self.chains.get(c.underlying)
        if got is None or got[0] != self.day or got[1] != c.expiry or c.underlying not in STRIKE_STEP:
            return None
        step, out = STRIKE_STEP[c.underlying], {"CE": [], "PE": []}
        for j in range(-2, 3):
            for kind in ("CE", "PE"):
                leg = got[2].get((c.strike + j * step, kind))
                if leg is None:
                    return None
                out[kind].append(leg.token)
        return out

    async def watch_legs(self, live: Live) -> None:
        """The ten options around a call are watched as soon as it arrives (their history starts then
        if the chain watch did not already cover them)."""
        if not self.rules.smarter:
            return
        try:
            await self._chain(live.contract.underlying)
        except (LookupError, KiteError, ValueError):
            return
        for kind in ("CE", "PE"):
            for token in (self._legs(live) or {}).get(kind, ()):
                await self._watch(token)

    def oi_signal(self, live: Live, at: datetime) -> int:
        return self.oi.direction(self._legs(live), live.contract.option_type, at) if self.rules.smarter else 0

    def _cost(self, live: Live, price: Decimal) -> Decimal:
        """Round-trip costs per unit (buy at price, sell 5 higher), up to the tick: gsafe_smarter's floor."""
        qty = max(1, live.bought_qty)
        ex = live.contract.exchange
        total = side_charges(ex, "BUY", price * qty) + side_charges(ex, "SELL", (price + 5) * qty)
        return to_tick(total / qty, live.contract.tick, up=True)

    def _sell_quote(self, live: Live, qty: Optional[int] = None) -> Optional[Quote]:
        """Paper, gsafe_smarter: a sale of more than the top bid holds is priced over the bid levels
        it takes (the lowest shown level for any rest). qty: only so many are sold, not all that is held."""
        q = self.fresh_quote(live)
        if q is None or self.mode != "paper" or not self.rules.smarter or not q.bids:
            return q
        px = depth_price(q.bids, qty or live.held)
        if px is None:
            shown = [p for n, p in q.bids if n and p and n > 0 and p > 0]
            px = min(shown) if shown else None
        return Quote(q.at, q.ltp, px, q.ask, q.oi, q.bids, q.asks)

    # ------------------------------------------------------------------ ledger
    async def poll_ledger(self) -> None:
        last = int(self.store.get("last_event") or 0)
        for ev in self.ledger.events_after(last):
            try:
                await self.on_event(ev)
            except Exception as exc:          # noqa: BLE001 - one bad event must not stop the trader
                self.log(f"event {ev['event_id']} failed: {type(exc).__name__}: {exc}")
            self.store.put("last_event", ev["event_id"])

    async def on_event(self, ev) -> None:
        now = self.clock()
        self.ensure_day(now.date())
        received = datetime.fromisoformat(ev["receipt_time"])
        age = (now - received).total_seconds()
        reasons = json.loads(ev["reasons"] or "[]")
        if ev["ekind"] == "new" and ev["kind"] in ENTRY_KINDS:
            self.log(f"entry msg={ev['message_id']} pickup_ms={age*1000:.0f}", ev["call_id"])
            repeat = (self.s.repeat_calls and ev["decision"] == "HOLD"
                      and reasons == ["duplicate_contract_open"])
            if (ev["decision"] == "ENTRY_CANDIDATE" and ev["admitted"]) or repeat:
                await self.new_call(ev["call_id"], received, age, repeat)
            return
        self._for_partner("heard", ev, reasons, age, classify(ev["kind"], ev["text"]))
        call_id = self._current(ev["call_id"])
        live = self.live.get(call_id) if call_id else None
        if self.s.corrections and live is not None and age <= self.s.max_followup_age_sec:
            named = self._named_option(ev, reasons, live)
            if named is not None:
                await self.propose(live, *named, (ev["text"] or "")[:120])
                return
        if ev["ekind"] == "edit":
            if live is not None and live.trade.state in ACTIVE and "edited_after_receipt" in reasons:
                await self.say(f"✏️ The teacher edited the call {live.label()}. Our levels stay as first "
                               f"posted.", call_id)
            return
        if ev["ekind"] == "delete":
            if live is not None and live.room is not None and live.room.running and self.s.delete_exits:
                live.room.trade.orphan = True          # the lock not in use would have done the same
            if live is not None and live.trade.state in ACTIVE:
                await self.post_deleted(live)
            return
        if age > self.s.max_followup_age_sec:
            return
        intent = classify(ev["kind"], ev["text"])
        text = (ev["text"] or ev["kind"] or "")[:120]
        tagged_to = self._current(self.ledger.link(ev["reply_to"])) if ev["reply_to"] is not None else None
        if await self._about_paper(tagged_to or call_id):
            return                            # never a question about our real trades
        if tagged_to is not None and tagged_to in self.live:
            target = self.live[tagged_to]
            if target.trade.state not in ACTIVE:
                if intent is not None and target.room is not None and target.room.leave_at is None:
                    target.room.leave_at = now + timedelta(seconds=self.s.approval_sec)   # as a held trade would
                return
            if intent is None:
                if ev["kind"] == STOP_CHANGE:
                    await self.say(f"ℹ️ Teacher on {target.label()}: “{text}”. Our own stop keeps working.",
                                   target.call_id)
                return
            await self.teacher_instruction(target, intent, text, tagged=True)
            return
        if intent is None:
            return
        named = self.live.get(call_id) if call_id else None      # the post names one of our options
        targets = [named] if named is not None else list(self.live.values())
        for target in [lv for lv in targets if lv.trade.state in ACTIVE]:
            await self.teacher_instruction(target, intent, text, tagged=False)

    async def post_deleted(self, live: Live) -> None:
        """The teacher deleted the post of a call. Bought (TE_DELETE_EXITS): sold, or its stop goes to the
        buy plus costs; off: it carries on by the rules. Not bought (TE_DELETE_CANCELS): it ends. Either
        way the slot is free before the next message is read."""
        if self.s.delete_exits and (self.s.delete_cancels or live.trade.state != WAITING):
            live.trade.orphan = True          # (a buy that is out: at its first price after the fill)
        if self.s.delete_cancels and live.trade.state in (WAITING, BUYING):
            live.deleted = True               # at once: a buy still in its checks sends no order
            async with live.lock:             # (an order already out ends first)
                if live.withdrawn and not live.needs_recovery:
                    await self.execute(live, live.trade.teacher_exit("teacher_deleted"), None)
                    return
            if live.trade.state in (WAITING, BUYING):
                then = ("it is sold unless it earns" if self.s.delete_exits else "the trade carries on by the rules")
                await self.say(f"🗑 The teacher deleted the call {live.label()}. A buy order was already out: if it "
                               f"filled, {then}, otherwise the call ends.", live.call_id)
                return
        if live.trade.orphan and live.trade.state in (BUYING, OPEN, SELLING):
            await self._deleted_held(live)
        elif live.trade.state in ACTIVE:
            await self.say(f"🗑 The teacher deleted the call {live.label()}. The trade carries on by the rules.",
                           live.call_id)

    async def _deleted_held(self, live: Live) -> None:
        """TE_DELETE_EXITS, bought: decided at once on the price of now; without a fresh one at the next."""
        async with live.lock:                 # (a sale or a stop move under way ends first)
            t = live.trade
            if t.state != OPEN or live.retry_exit or live.needs_recovery:
                self.store.save(self.mode, live)
                self.log("the teacher deleted the call; an order is under way already", live.call_id)
                return
            q, old = self._sell_quote(live), t.stop
            actions = t.on_deleted(q) if q is not None else []
            await self.execute(live, actions, q)
            self.store.save(self.mode, live)
            sold = any(a.kind == SELL for a in actions)
        if sold:
            what = "It was not in profit: selling at once."
        elif t.orphan:
            what = "No fresh price to decide on: done at the next one."
        elif t.stop > old:
            what = f"It is in profit: the stop is now {money(t.stop)}, the buy plus costs."
        else:
            what = f"It is in profit and the stop {money(t.stop)} already holds some of it: it carries on."
        await self.say(f"🗑 The teacher deleted the call {live.label()}. {what}", live.call_id)

    async def _about_paper(self, call_id: Optional[str]) -> bool:
        """Is this a call we do not hold, one that is on paper only?"""
        if call_id is None or call_id in self.live or not (self.rules.paper_only or self.rules.expiry_only):
            return False
        row = self.ledger.call(call_id.split("/", 1)[0])
        return row is not None and not self.rules.takes(row["underlying"], await self._expires_today(row))

    async def _expires_today(self, row) -> bool:
        """Is today the expiry day of the option this call names? Not known (no Kite login, not listed): no."""
        if row["underlying"] not in self.rules.expiry_only:
            return False                      # (nobody asks)
        tag = date.fromisoformat(row["expiry"]) if row["expiry"] else None
        if tag and not self.s.read_all:
            return tag == self.day
        try:
            c = await self.instruments.resolve(row["underlying"], int(row["strike"]), row["option_type"], tag, self.day)
        except Exception as exc:              # noqa: BLE001
            self.log(f"expiry of {row['underlying']} {row['strike']} {row['option_type']} unknown: {type(exc).__name__}")
            return False
        return c.expiry == self.day

    async def _on_paper(self, call_id: str, what: str, underlying: str, why: str = "") -> None:
        """This call gets no real order (in the evening's paper run: it is not part of it)."""
        self.store.note_call(self.mode, call_id, "not part of the paper run" if self.rules.paper_side else
                             f"{underlying} is on paper only{why}")
        await self.say(f"🧪 Call {what}: {underlying} is on paper only{why}, no real order. "
                       f"Its paper result comes with this evening's check.", call_id)

    async def new_call(self, call_id: str, received: datetime, age: float, repeat: bool) -> None:
        row = self.ledger.call(call_id)
        if row is None or call_id in self.live:   # (seen again after a restart: already ours)
            return
        what = f"{row['underlying']} {row['strike']} {row['option_type']}"
        if int(row["revision"]) != 1:
            self.store.note_call(self.mode, call_id, "edited before we could buy")
            await self.say(f"⏭ Call {what} not traded: the teacher edited it before we could buy.", call_id)
            return
        if self.s.delete_cancels and row["status"] == CALL_SOURCE_DELETED:
            self.store.note_call(self.mode, call_id, "deleted before we could buy")
            await self.say(f"⏭ Call {what} not traded: the teacher deleted it before we could buy.", call_id)
            return
        if age > self.s.max_call_age_sec:
            self.store.note_call(self.mode, call_id, f"seen {age:.0f}s after it arrived "
                                                     f"(limit {self.s.max_call_age_sec}s)")
            if received.astimezone(IST).date() == self.day:
                await self.say(f"⏭ Skipped {what}. Trader picked up the signal {age:.1f}s after receipt "
                               f"(limit {self.s.max_call_age_sec}s). No buy attempted for this call.", call_id)
            else:
                self.log(f"call {what} seen {int(age)} s late: not traded", call_id)
            return
        why = calendar.closed(self.day)
        if why:
            self.store.note_call(self.mode, call_id, f"market closed ({why})")
            await self.say(f"⏭ Call {what} not traded: the market is closed today ({why}).", call_id)
            return
        if not (self.rules.takes(row["underlying"]) or self.rules.takes(row["underlying"], True)):
            await self._on_paper(call_id, what, row["underlying"])    # whatever its expiry
            return
        if not self.s.trading:
            self.store.note_call(self.mode, call_id, "trading is switched off")
            await self.say(f"⏸ New call {what}: not traded (TE_TRADING is off).", call_id)
            return
        try:
            levels = CallLevels(_d(row["entry_low"]), _d(row["entry_high"]),
                                tuple(_d(t) for t in json.loads(row["targets"])), _d(row["stop"]))
            if self.instruments is None:
                raise LookupError("no Kite login yet")
            contract = await self.instruments.resolve(
                row["underlying"], int(row["strike"]), row["option_type"],
                date.fromisoformat(row["expiry"]) if row["expiry"] else None, self.day)
        except (LookupError, ValueError, KiteError, TypeError) as exc:
            self.store.note_call(self.mode, call_id, str(exc)[:150])
            await self.say(f"⏭ Call {what} not traded: {exc}", call_id)
            return
        self._partner_call(call_id, contract, levels, received, row["qualifier"] == "FRESH")     # whatever we do with it
        if not self.rules.takes(contract.underlying, contract.expiry == self.day):
            await self._on_paper(call_id, contract.label(), contract.underlying,
                                 f" except on its expiry day ({SENSEX_NAME})")
            return
        if self.entry_segments is not None and contract.exchange not in self.entry_segments:
            self.store.note_call(self.mode, call_id, f"live entry checks not passed for {contract.exchange}")
            await self.say(f"⏭ Call {contract.label()} skipped. Live entry checks have not passed "
                           f"for {contract.exchange}.", call_id)
            return
        if self.s.fresh_replace and row["qualifier"] == "FRESH":
            if await self._replace_with_fresh(call_id, contract, levels, received):
                return
        trade, why = self.book.admit(call_id, contract.tradingsymbol, levels, received, expiry=contract.expiry,
                                     underlying=contract.underlying)
        if trade is None:
            active = [lv for lv in self.live.values() if lv.trade.state in ACTIVE]
            if why == "already_in_this_option":
                active = [lv for lv in active if lv.contract.tradingsymbol == contract.tradingsymbol]
            by = ", ".join(lv.blocking_text() for lv in active)
            detail = {
                "already_in_this_option": f"an earlier entry or position on this option is still active ({by})",
                "max_open_trades": f"all {self.rules.max_open} slots are in use, including waiting entries ({by})",
                "sensex_loss_limit": f"today's SENSEX loss limit of {money(EXPIRY_STEPS.day_limit)} is reached",
            }.get(why, why.replace("_", " "))
            self.store.note_call(self.mode, call_id, detail)
            await self.say(f"⏭ Call {contract.label()} not traded: {detail}.", call_id)
            return
        live = Live(call_id, self.day, contract, levels, trade, received, self.rules.lots * contract.lot_size)
        self.live[call_id] = live
        if trade.state != WAITING:            # no room to buy at all
            self.store.save(self.mode, live)
            await self.say(f"⏭ Call {live.label()} not traded: {trade.end_reason.replace('_', ' ')}.", call_id)
            return
        self.store.save(self.mode, live)
        await self._announce_watch(live, "Repeat call" if repeat else "Call")

    async def _announce_watch(self, live: Live, head: str) -> None:
        trade, levels = live.trade, live.levels
        await self.subscribe(live)
        await self.watch_legs(live)
        # The quote/clock path still owns cancellation. Avoid a misleading watch alert
        # when the entry cutoff has already passed or a quote ended the wait during subscribe.
        now = self.clock()
        if trade.state != WAITING or self.rules.entry_cutoff_reason(now, live.contract.expiry):
            return
        size = (f"{self.rules.lots} lot ({live.planned_qty}), {self.rules.max_entry_lots} if OI favours it,"
                if self.rules.smarter and self.rules.second_lot else f"{self.rules.lots} lot ({live.planned_qty})")
        if self.rules.stretch3 and self.rules.second_lot:
            most = self.rules.most_lots(live.contract.underlying)
            size = f"1 lot ({live.planned_qty})" + (f", up to {most} with OI, depth and cash," if most > 1 else "")
            if self.rules.always_two(live.contract.underlying):
                near = (f"T1 is less than {self.rules.nifty_close:.0%} above the price or "
                        if self.rules.near_one(live.contract.underlying) else "")
                size = f"2 lots ({2 * live.planned_qty}), 1 if {near}the money or the offers do not cover 2,"
            if self.rules.one_or_three(live.contract.underlying):
                size = (f"3 lots ({3 * live.planned_qty}), 1 if T1 is less than {self.rules.nifty_close:.0%} above the "
                        f"price, fewer if the day's loss limit, the money or the offers do not cover 3,")
            if trade.second is not None and most > 1 and self.rules.always_two(live.contract.underlying):
                size = (f"{most} lots ({most * live.planned_qty}), fewer if the day's loss limit, the money or the offers do "
                        f"not cover {most},")
            s = trade.expiry_steps
            if s is not None and min(most, s.near_lots) > 1 and self.rules.always_two(live.contract.underlying):
                late = f" and the stop at most {s.far_stop} points away" if self._late(live) else ""
                size = (f"{min(most, s.near_lots)} lots ({min(most, s.near_lots) * live.planned_qty}) if T1 is at most {s.near:.0%} "
                        f"above the price{late}, else {s.far_lots}; fewer if the day's loss limit, the money or the offers do not cover them,")
                if self._may_buy_more(most):
                    size = size.replace("; fewer if", f"; up to {MORE_LOTS.most} if today's SENSEX profit pays for them; fewer if")
        if self.rules.wallet_part is not None:
            size = size.rstrip(",") + f", never more than {self.rules.wallet_part} of the wallet,"
        cap = " (higher up to halfway to T1)" if self.rules.smarter else ""
        await self.say(f"📥 {head} {live.label()} T {', '.join(map(str, levels.targets))}"
                       f" SL {levels.stop}. Watching for entry, {size} between {trade.band_low} and {trade.band_high}{cap}.",
                       live.call_id)

    # ------------------------------------------------------------------ one waiting call for another
    def _take_place(self, old: Live, call_id: str, contract: Contract, levels: CallLevels,
                    received: datetime, reason: str):
        """Give an untouched waiting call's slot to another one: (new Live, None) or (None, why) with
        the old call as it was. The caller holds old.lock; nothing is awaited here, and both trades
        are saved in one write, so no crash can leave two watches or none."""
        if not old.untouched or self.broker is None or self.broker.unsettled(old.contract.tradingsymbol):
            return None, "an_order_was_already_tried"
        trade, why = self.book.replace(old.call_id, call_id, contract.tradingsymbol, levels, received,
                                       expiry=contract.expiry, reason=reason, underlying=contract.underlying)
        if trade is None:
            return None, why
        live = Live(call_id, self.day, contract, levels, trade, received, self.rules.lots * contract.lot_size)
        old.version += 1
        self.live[call_id] = live
        self.store.save(self.mode, old, live)
        return live, None

    async def _replace_with_fresh(self, call_id: str, contract: Contract, levels: CallLevels,
                                  received: datetime) -> bool:
        """TE_FRESH_REPLACE: an explicit fresh call takes the place of a call on the same option that
        is still waiting and was never ordered. False: nothing changed, the usual rules decide."""
        old = next((lv for lv in self.live.values() if lv.trade.state in ACTIVE
                    and lv.contract.tradingsymbol == contract.tradingsymbol), None)
        if old is None or old.levels == levels or not old.untouched:
            return False
        async with old.lock:                  # (a buy of the old call may have been under way)
            live, why = self._take_place(old, call_id, contract, levels, received, "replaced_by_fresh_call")
        if live is None:
            self.log(f"fresh call does not replace {old.label()}: {why}", call_id)
            return False
        self.store.note_call(self.mode, old.call_id, f"replaced by the fresh call at {received.astimezone(IST):%H:%M}")
        self.log(f"{old.label()} from {old.received_at.astimezone(IST):%H:%M} gave its place to {call_id}",
                 old.call_id)
        await self._announce_watch(live, f"Fresh call (replaces the {old.received_at.astimezone(IST):%H:%M} call "
                                         f"@{old.levels.entry_low}, never bought)")
        return True

    def _current(self, call_id: Optional[str]) -> Optional[str]:
        """The call that carries this one on after a correction (itself when there was none)."""
        while call_id is not None and f"{call_id}/c" in self.live:
            call_id = f"{call_id}/c"
        return call_id

    def _named_option(self, ev, reasons: list, live: Live) -> Optional[tuple]:
        """(underlying, strike, CE/PE, levels) when this reply or edit names another option than the
        one the call is on now; None otherwise."""
        f, c = json.loads(ev["fields"] or "{}"), live.contract
        if CORRECTION in reasons:
            named = {(m[0] or c.underlying, m[1], m[2]) for m in f.get("mentions", [])}
            row = self.ledger.call(ev["call_id"])
            named -= {(c.underlying, c.strike, c.option_type)}
            if row is not None and len(named) > 1:
                named -= {(row["underlying"], row["strike"], row["option_type"])}
            return (*next(iter(named)), live.levels) if len(named) == 1 else None
        if ev["ekind"] != "edit" or reasons != ["edited_after_receipt"] or ev["kind"] not in ENTRY_KINDS:
            return None
        named = (f.get("underlying"), f.get("strike"), f.get("option_type"))
        first = self.live.get(ev["call_id"])  # an edit of the levels alone still shows the first option
        if None in named or any(lv is not None and named == (lv.contract.underlying, lv.contract.strike,
                                                             lv.contract.option_type) for lv in (live, first)):
            return None
        try:
            return (*named, CallLevels(_d(f["entry_low"]), _d(f["entry_high"]),
                                       tuple(_d(t) for t in f["targets"]), _d(f["stop"])))
        except (ValueError, TypeError, KeyError):
            return None

    def _save_fix(self, live: Live) -> None:
        self.store.put(f"fix_{self.mode}_{live.call_id}", json.dumps(live.fix))

    async def propose(self, live: Live, underlying: str, strike: int, side: str, levels: CallLevels,
                      text: str) -> None:
        """TE_CORRECTIONS: the teacher says this call is about another option. Waiting to buy: the buy
        is paused (saved, so a restart keeps it) and an owner chooses. Bought, or an order is out:
        nothing is switched; the owner is told and may exit."""
        async with live.lock:                 # (a buy under way ends first)
            state = live.trade.state
            if state not in ACTIVE:
                return
            named = [underlying, int(strike), side]
            if live.fix is not None and live.fix["option"] == named:
                return                        # asked or answered already (a reply, then the edit)
            asked = live.fix
            live.fix = {"option": named, "levels": levels_to_json(levels), "text": text,
                        "status": "open" if state == WAITING else "bought", "token": None,
                        "old_dead": bool(asked and asked["old_dead"]), "new_dead": False}
            self._save_fix(live)
        for aid in [a for a, (cid, _) in self.fix_asks.items() if cid == live.call_id]:
            self.fix_asks.pop(aid)            # an older question can never answer this one
        if live.paused:
            await self._ask_fix(live)
            return
        ap = None
        if not any(a.call_id == live.call_id for a in self.approvals.values()):
            ap = Approval(secrets.token_hex(6), live.call_id, self.clock() + timedelta(seconds=UNTAGGED_ASK_SEC),
                          False, text)
            self.approvals[ap.aid] = ap
        mid = await self.say(f"❓ Teacher: “{text}”. That names {underlying} {strike} {side}, but {live.label()} is "
                             f"already {'being bought' if state == BUYING else 'bought'}. It is not switched and "
                             f"carries on by the rules. Exit it?", live.call_id,
                             buttons=[("Exit now", f"x:{ap.aid}"), ("Keep", f"k:{ap.aid}")] if ap else None)
        if ap is not None:
            ap.message_id = mid

    async def _ask_fix(self, live: Live) -> None:
        """Ask which option to follow. Not delivered, or lost in a restart: asked again."""
        fix, old = live.fix, live.contract
        u, strike, side = fix["option"]
        self.fix_next[live.call_id] = _time.monotonic() + 30
        try:                                  # watched from now: its own stop may be hit meanwhile
            contract = await self.instruments.resolve(u, strike, side, old.expiry, self.day)
            fix["token"] = contract.token
            if self.feed is not None:
                await self.feed.subscribe(contract.token)
        except (LookupError, ValueError, KiteError, TypeError, AttributeError) as exc:
            self.log(f"{u} {strike} {side} not found yet: {exc}", live.call_id)
        cutoff = self.rules.early_stop if old.expiry == self.day else self.rules.entry_cutoff
        until = min(live.received_at.astimezone(IST) + self.rules.entry_wait,
                    datetime.combine(self.day, cutoff, IST))
        aid = secrets.token_hex(6)
        self.fix_asks[aid] = (live.call_id, None)
        lv = levels_from_json(fix["levels"])
        mid = await self.say(f"✏️ Teacher: “{fix['text']}”. The call {live.label()} now names {u} {strike} {side} "
                             f"(entry {lv.entry_low}, SL {lv.stop}). Not bought yet: buying is paused. Which one? "
                             f"No answer: nothing is bought (the call ends at {until:%H:%M}).", live.call_id,
                             buttons=[(f"Use {strike} {side}", f"c:{aid}"),
                                      (f"Keep {old.strike} {old.option_type}", f"o:{aid}"), ("Drop both", f"d:{aid}")])
        if self.bot is not None and mid is None:
            self.fix_asks.pop(aid, None)      # not delivered: again in 30 s
            return
        if aid in self.fix_asks:
            self.fix_asks[aid] = (live.call_id, mid)

    def _note_fix_prices(self, token: int, q: Quote) -> None:
        """While a correction waits for its answer, either option touching the teacher's stop ends
        that option's call, as it would for any call still waiting to buy."""
        if q.ltp is None:
            return
        for live in self.live.values():
            if not live.paused:
                continue
            fix = live.fix
            if token == live.contract.token and not fix["old_dead"] and q.ltp <= live.levels.stop:
                fix["old_dead"] = True
            elif token == fix["token"] and not fix["new_dead"] and q.ltp <= levels_from_json(fix["levels"]).stop:
                fix["new_dead"] = True
            else:
                continue
            self._save_fix(live)

    async def _answer_fix(self, kind: str, aid: str, who: str) -> str:
        call_id, mid = self.fix_asks.pop(aid, (None, None))
        live = self.live.get(call_id) if call_id else None
        if live is None or not live.paused:
            return "This question is closed."
        u, strike, side = live.fix["option"]
        contract = None
        if kind == "c":
            try:
                contract = await self.instruments.resolve(u, strike, side, live.contract.expiry, self.day)
            except (LookupError, ValueError, KiteError, TypeError, AttributeError) as exc:
                self.log(f"{u} {strike} {side} not found: {exc}", call_id)
                return "That option could not be looked up. Still paused; asking again."
        async with live.lock:
            if not live.paused or [u, strike, side] != live.fix["option"]:
                return "This question is closed."
            fix = live.fix
            fix["status"] = {"c": "used", "o": "kept", "d": "dropped"}[kind]
            new, said = None, f"{who} dropped both options."
            if kind == "o":
                said = f"{who} kept {live.label()}."
                acts = live.trade.teacher_exit("stop_hit_before_entry") if fix["old_dead"] else []
            elif kind == "d":
                acts = live.trade.teacher_exit("dropped_by_owner")
            else:
                why = "it touched the teacher's stop meanwhile"
                if not fix["new_dead"]:
                    new, why = self._take_place(live, f"{call_id}/c", contract, levels_from_json(fix["levels"]),
                                                live.received_at, "contract_corrected")
                said = f"{who} chose {u} {strike} {side}."
                if new is None:               # the teacher took the old option back either way
                    said += f" Not watched: {why.replace('_', ' ')}."
                    self.store.note_call(self.mode, call_id, f"corrected to {strike} {side}, not watched: "
                                                             f"{why.replace('_', ' ')}")
                    acts = live.trade.teacher_exit("contract_corrected")
                else:
                    self.store.note_call(self.mode, call_id, f"corrected to {strike} {side}")
                    acts = []
            self._save_fix(live)
            await self.execute(live, acts, None)
        self.log(said, call_id)
        if self.bot is not None and mid:
            await self.bot.edit(mid, f"✏️ {said}")
        if new is not None:
            self._partner_call(new.call_id, new.contract, new.levels, new.received_at)
            await self._announce_watch(new, "Corrected call")
            await self.unsubscribe_if_unused(live)
        return said[:190]

    # ------------------------------------------------------------------ teacher follow-ups
    async def teacher_instruction(self, live: Live, intent: str, text: str, *, tagged: bool) -> None:
        if tagged and live.trade.state == WAITING:
            async with live.lock:
                if live.trade.state == WAITING:
                    await self.execute(live, live.trade.teacher_exit(f"teacher_{intent}"), None)
                    return
        state = live.trade.state               # bought meanwhile: ask, as for a held trade
        if state not in ACTIVE:
            return
        if any(a.call_id == live.call_id for a in self.approvals.values()):
            return                            # one question per trade at a time
        auto = tagged and state in (OPEN, BUYING, SELLING)
        secs = self.s.approval_sec if auto else UNTAGGED_ASK_SEC
        aid = secrets.token_hex(6)
        while aid in self.approvals:
            aid = secrets.token_hex(6)
        ap = Approval(aid, live.call_id, self.clock() + timedelta(seconds=secs), auto, text)
        self.approvals[aid] = ap
        held = "held" if state != WAITING else "waiting to buy"
        tail = (f"No answer in {secs} s: I exit." if auto else
                "It was not a reply to this call, so I will not exit without your answer.")
        ap.message_id = await self.say(f"❓ Teacher: “{text}”. Exit {live.label()} ({held})? {tail}",
                                       live.call_id, buttons=[("Exit now", f"x:{aid}"), ("Keep", f"k:{aid}")])

    async def ask_about_unclear(self, now: datetime) -> None:
        """An order Zerodha has not shown for UNCLEAR_ASK_SEC: the owner is asked to look in
        Zerodha (asked again every 10 min while it stays so; a question Telegram did not deliver
        is tried again after 30 s). Each new question closes the earlier ones about that order.
        Nothing more is bought or sold on that option until it shows in Zerodha's list or the
        owner says it is not there."""
        for row in self.broker.pending.open():
            tag = row["tag"]
            if row["order_id"]:
                continue                      # Zerodha shows it: nothing to ask
            age = (now - datetime.fromisoformat(row["since"])).total_seconds()
            last = self.asked_at.get(tag)
            if age < UNCLEAR_ASK_SEC or (last is not None and _time.monotonic() - last < 600):
                continue
            for old in [a for a, t in self.unclear_asks.items() if t == tag]:
                self.unclear_asks.pop(old)    # an older question can never answer this one
            aid = secrets.token_hex(6)
            live = next((lv for lv in self.live.values() if tag.startswith(tag_prefix(lv.call_id))), None)
            what = {"B": "buy", "S": "stop", "X": "sell"}.get(row["kind"], "order")
            mid = await self.say(f"❓ A {what} order for {row['qty']} of {live.label() if live else row['sym']} went "
                                 f"to Zerodha {int(age)} s ago but its outcome is unknown (reply lost, not in "
                                 f"Zerodha's order list). Until it shows, nothing more is bought or sold on this "
                                 f"option, not even at the square-off. Look in Zerodha's order book for tag {tag}: "
                                 f"if it is not there, press 'Not at Zerodha'. (Older questions about it are closed.)",
                                 live.call_id if live else None,
                                 buttons=[("Not at Zerodha", f"u:{aid}"), ("It is there", f"w:{aid}")])
            if self.bot is not None and mid is None:
                self.asked_at[tag] = _time.monotonic() - 600 + 30     # not delivered: again in 30 s
                self.log(f"the question about order {tag} was not delivered: asking again in 30 s")
                continue
            self.asked_at[tag] = _time.monotonic()
            self.unclear_asks[aid] = tag

    def allowed(self, uid: Optional[int], *, override: bool = False) -> bool:
        """Whether this Telegram account may press the group's buttons. TEACHER_OWNER_IDS names
        the accounts; without it every member may press Exit / Keep, but no one may give the
        "Not at Zerodha" answer (it lets orders go out again on the option)."""
        if not self.s.owner_ids:
            return not override
        return uid is not None and int(uid) in self.s.owner_ids

    async def on_press(self, data: str, who: str, uid: Optional[int] = None) -> str:
        kind, _, raw = data.partition(":")
        if not self.allowed(uid, override=kind in ("u", "c")):    # (both let new orders go out)
            self.log(f"button {kind} pressed by {who} (Telegram id {uid}): not allowed")
            return (f"Not allowed for this Telegram account (id {uid}). Only the accounts in TEACHER_OWNER_IDS "
                    f"may answer this.")
        self.log(f"button {kind} pressed by {who} (Telegram id {uid})")
        if kind in ("c", "o", "d"):
            return await self._answer_fix(kind, raw, who)
        if kind in ("u", "w"):
            tag = self.unclear_asks.get(raw)
            if tag is None or self.broker is None or not hasattr(self.broker, "pending"):
                return "This question is closed (answered, or replaced by a newer one)."
            for old in [a for a, t in self.unclear_asks.items() if t == tag]:
                self.unclear_asks.pop(old)    # one answer per question round
            if kind == "u":
                row = next((r for r in self.broker.pending.open() if r["tag"] == tag), None)
                if row is None or row["order_id"]:
                    return "Zerodha shows this order meanwhile: nothing changed."
                self.broker.pending.resolve(tag, f"owner: not at Zerodha ({who}, id {uid})")
                self.log(f"{who}: order {tag} is not at Zerodha; orders on the option go on")
                return "Noted: not at Zerodha."
            self.asked_at[tag] = _time.monotonic()
            self.log(f"{who}: order {tag} is at Zerodha; waiting for Zerodha's order list to show it")
            return "Waiting for Zerodha's order list."
        ap = self.approvals.get(raw) if kind in ("x", "k") else None
        if ap is None:
            return "This question is closed."         # answered, timed out, or from before a restart
        self.approvals.pop(raw, None)
        live = self.live.get(ap.call_id)
        if kind == "x":
            self.remember_exit(ap.call_id, "owner_exit")      # saved before anything is said or done
            await self._edit(ap, f"✅ {who} chose Exit: {live.label() if live else ap.call_id}")
            await self.exit_trade(ap.call_id, "owner_exit")
            return "Exiting."
        await self._edit(ap, f"👍 {who} chose Keep: {live.label() if live else ap.call_id}")
        self.log(f"{who} kept the trade", ap.call_id)
        return "Kept."

    async def _edit(self, ap: Approval, text: str) -> None:
        self.log(text, ap.call_id)
        if self.bot is not None and ap.message_id:
            await self.bot.edit(ap.message_id, text)

    def remember_exit(self, call_id: str, reason: str) -> None:
        """An exit decision is saved before anything is done about it (a crash, or an order out,
        cannot lose it: the clock retries it until the trade is closed)."""
        live = self.live.get(call_id)
        if live is not None and live.trade.state in ACTIVE and not live.retry_exit:
            live.retry_exit, live.next_retry = reason, 0.0
            self.store.save(self.mode, live)

    async def exit_trade(self, call_id: str, reason: str) -> None:
        live = self.live.get(call_id)
        if live is None:
            return
        self.remember_exit(call_id, reason)
        async with live.lock:
            if live.trade.state in (BUYING, SELLING):
                live.retry_exit = reason      # an order is out: exit as soon as it settles
                return
            await self.execute(live, live.trade.teacher_exit(reason), None)

    # ------------------------------------------------------------------ prices and clock
    def _note_tick(self, token: int, q: Quote) -> bool:
        """What every price is noted for, whatever is under way. False: nothing to trade on it."""
        if self.rules.smarter:
            self.oi.sample(q.at)              # grid points before this tick first, then the tick
            self.oi.note(token, q.oi, q.at)
            if self.rules.pinnacle and token in INDEX_TOKEN.values():
                self.index_history.note(token, q.at, q.ltp)
                return False
        if self.broker is None:
            return False
        self._note_fix_prices(token, q)
        self._note_room(token, q)
        return True

    async def on_tick(self, token: int, q: Quote) -> None:
        """Real mode's price feed. An order takes seconds at Zerodha and the feed must never wait for
        it: every price is only queued here, for the trades on that option, and each trade has its
        own worker. So no other trade misses a price, and none is stamped later than it came."""
        if not self._note_tick(token, q):
            return
        for live in list(self.live.values()):
            if live.contract.token != token or live.trade.state not in ACTIVE:
                continue
            self._remember_price(live, q)
            live.ticks.append(q)
            if live.worker is None:
                live.worker = asyncio.create_task(self._work(live))
        self._for_partner("tick", token, q)

    async def _work(self, live: Live) -> None:
        """Takes a trade's queued prices in order through the same rules as paper. Those that came
        while its own order was out are looked at after it, as of their own time; orders are always
        priced from the newest. Zerodha's stop order is moved once, to the latest level."""
        move = None
        try:
            while live.ticks or move is not None:
                async with live.lock:
                    try:
                        if live.ticks:
                            move = await self._one_tick(live, live.ticks.popleft(), move)
                        else:
                            a, move = move, None
                            if self._listening(live) and live.trade.state == OPEN and live.trade.stop == a.price:
                                await self.execute(live, [a], None)
                    except BaseException as exc:      # (also a cancel: the state must stay recoverable)
                        if isinstance(exc, (Exception, asyncio.CancelledError)):
                            self._broke_off(live, exc)
                        if not isinstance(exc, Exception):
                            raise
                        move = None
        finally:
            live.worker = None

    @staticmethod
    def _listening(live: Live) -> bool:
        return (live.trade.state in (WAITING, OPEN) and not live.needs_recovery and not live.retry_exit
                and not live.paused and not live.withdrawn)

    async def _one_tick(self, live: Live, q: Quote, move):
        """One queued price (the trade's lock is held). Returns the stop move still to be sent."""
        t = live.trade
        if not self._listening(live):
            return None
        if t.state == WAITING and live.ticks and not (q.ltp is not None and q.ltp <= live.levels.stop):
            return None                       # never a buy on a price that is no longer the newest
        if t.state == OPEN and t.entry_at is not None and q.at < t.entry_at:
            return move                       # from before the buy filled
        seen = sized(q, live.held if t.state == OPEN and live.held > 0 else live.planned_qty) \
            if self.rules.smarter else q
        actions = t.on_quote(seen, self.oi_signal(live, q.at)) if self.rules.smarter else t.on_quote(q)
        if not actions:
            return move
        if [a.kind for a in actions] == [MOVE_STOP]:
            return actions[0]                 # sent once the queue is empty (or replaced by a later one)
        if any(a.kind == SELL_PART for a in actions):      # the other lots go on: their stop move is still to be sent
            move = next((a for a in actions if a.kind == MOVE_STOP), move)
            await self.execute(live, [a for a in actions if a.kind != MOVE_STOP], seen)
            return move
        await self.execute(live, actions, seen)
        return None

    def _broke_off(self, live: Live, exc: BaseException) -> None:
        """An action ended in an unexpected error: leave the trade as a restart would find it, so an
        order that may be out is looked for before anything else."""
        t = live.trade
        if t.state == BUYING and not live.needs_recovery:
            live.needs_recovery = True
            live.unclear_tag = order_tag(live.call_id, "B", live.buy_attempts)
            live.unclear_until = _time.monotonic() + UNCLEAR_BUY_SEC
        elif t.state == SELLING:
            live.retry_exit = live.retry_exit or t.end_reason or "retry"
            t.sell_failed()
            live.next_retry = _time.monotonic() + 5
        live.version += 1
        self.store.save(self.mode, live)
        self.log(f"action broke off: {type(exc).__name__}: {exc}", live.call_id)
        self.notices.append((f"⚠️ {live.label()}: an action broke off ({type(exc).__name__}). Checking Zerodha.",
                             live.call_id))

    async def settle_workers(self, seconds: float = 30) -> None:
        """Before the Kite session closes: let orders under way finish."""
        tasks = [lv.worker for lv in self.live.values() if lv.worker is not None]
        if tasks:
            _, late = await asyncio.wait(tasks, timeout=seconds)
            for task in late:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)

    async def on_quote(self, token: int, q: Quote) -> None:
        """A price, handled to the end before returning (paper's feed; real mode's is on_tick)."""
        if self.mode == "real":
            await self.on_tick(token, q)
            for live in list(self.live.values()):
                if live.contract.token == token and live.worker is not None:
                    await live.worker
            return
        if not self._note_tick(token, q):
            return
        self._for_partner("tick", token, q)
        for live in list(self.live.values()):
            if live.contract.token == token and live.trade.state in ACTIVE:
                self._remember_price(live, q)
            if live.contract.token != token or live.trade.state not in (WAITING, OPEN):
                continue
            if live.lock.locked() or live.needs_recovery or live.retry_exit or live.paused \
                    or live.withdrawn:
                continue
            async with live.lock:
                if self.rules.smarter:       # prices for the whole position (depth), and the OI reading
                    seen = sized(q, live.held if live.trade.state == OPEN and live.held > 0 else live.planned_qty)
                    await self.execute(live, live.trade.on_quote(seen, self.oi_signal(live, q.at)), seen)
                else:
                    await self.execute(live, live.trade.on_quote(q), q)

    async def clock_tick(self) -> None:
        now = self.clock()
        self.ensure_day(now.date())
        if self.rules.smarter:
            self.oi.sample(now)
            try:
                await self.watch_chain()
            except Exception as exc:          # noqa: BLE001 - the watch must never stop the clock
                self.log(f"option chain watch failed: {type(exc).__name__}: {exc}")
        while self.notices:
            text, call_id = self.notices.pop(0)
            await self.say(text, call_id)
        for live in list(self.live.values()) if self.broker is not None else []:
            if live.trade.state not in ACTIVE or live.lock.locked():
                continue
            async with live.lock:
                if live.needs_recovery:
                    if _time.monotonic() >= live.next_retry:
                        await self.recover(live)
                elif live.retry_exit and live.trade.state in (WAITING, OPEN):
                    if _time.monotonic() >= live.next_retry:
                        live.next_retry = _time.monotonic() + 5
                        await self.execute(live, live.trade.teacher_exit(live.retry_exit), None)
                elif live.withdrawn:          # after a restart, or an order that ended with nothing filled
                    await self.execute(live, live.trade.teacher_exit("teacher_deleted"), None)
                elif live.trade.state in (WAITING, OPEN):
                    await self.execute(live, live.trade.on_quote(Quote(now, None, None, None)), None)
                    if live.trade.part_due and live.trade.state == OPEN and _time.monotonic() >= live.next_part:
                        live.version += 1     # the lots above three are still to be sold: again every 5 s
                        await self._sell_part(live)
        try:
            await self._hard_day_stop()
        except Exception as exc:              # noqa: BLE001 - never stops the clock (Zerodha's stops keep working)
            self.log(f"day limit check failed: {type(exc).__name__}: {exc}")
        await self._room_clock(now)
        asked = {cid for cid, _ in self.fix_asks.values()}
        for live in [lv for lv in self.live.values() if lv.paused and lv.call_id not in asked]:
            if self.instruments is not None and _time.monotonic() >= self.fix_next.get(live.call_id, 0.0):
                await self._ask_fix(live)
        if self.mode == "real" and self.broker is not None and _time.monotonic() - self.last_stop_check >= 5:
            self.last_stop_check = _time.monotonic()
            await self.check_broker_stops()
        for ap in [a for a in self.approvals.values() if a.deadline <= now]:
            self.approvals.pop(ap.aid, None)
            if ap.auto:
                self.remember_exit(ap.call_id, "teacher_exit_timeout")
                await self._edit(ap, f"⏱ No answer in {self.s.approval_sec} s: exiting.")
                await self.exit_trade(ap.call_id, "teacher_exit_timeout")
            else:
                await self._edit(ap, "⏱ No answer: the trade is kept.")
        if (now.time() >= self.s.report_at and calendar.market_day(now.date())
                and self.store.get(f"report_{self.mode}") != now.date().isoformat()
                and _time.monotonic() >= self.report_next):
            self.report_next = _time.monotonic() + 60     # not delivered: tried again in a minute
            await self.close_leftovers()          # the day is marked reported only after both are done
            self._set_aside(now.date())
            if await self.report(now.date()):
                self.store.put(f"report_{self.mode}", now.date().isoformat())
            else:
                self.log("the day's report was not delivered to the Teacher group: trying again in a minute")
        if self.mode == "real" and self.broker is not None:
            await self.ask_about_unclear(now)
        if self.old_checked != self.day and _time.monotonic() >= self.old_next:
            if await self.settle_old_days():
                self._set_aside(self.day - timedelta(days=1))
                self.old_checked = self.day
            else:
                self.old_next = _time.monotonic() + 60

    # ------------------------------------------------------------------ Zerodha is the truth (real)
    async def _routine_read(self) -> tuple:
        """Zerodha's orders and positions, checked against the trade book. Also kept as the first of
        the two reads every buy needs, so a buy does not have to wait a second for it."""
        began = _time.monotonic()
        snap = await self.broker.snapshot(check=True)
        self.broker.note_read(snap, began)
        return snap

    async def check_broker_stops(self) -> None:
        """Real mode, every 5 s, from one read of Zerodha's orders and position:
          1. finished orders of a call not yet counted are counted (a stop order that sold, also
             while the trader was down; a sell or buy whose reply was lost; a buy that filled late)
          2. a buy order still working for a call that is not buying is cancelled
          3. the stop orders of each option must cover what Zerodha holds, less what working sell
             orders will sell. The position and the order list are cross-checked: cover is placed
             only for what both agree on and cut only past what either shows (never a stop order
             on a position that is gone: it would sell short; never protection cut on one
             inconsistent read). After a cancel, Zerodha is read again before placing.
        A read taken while any of the option's trades acted on an order is not used."""
        lives = [lv for lv in self.live.values() if lv.day == self.day]
        if not lives:
            if self.entry_segments and time(9, 15) <= self.clock().time() < self.rules.entry_cutoff:
                try:                          # the first call of the day can come at any moment
                    await self._routine_read()
                except Exception as exc:      # noqa: BLE001 - the buy then makes both reads itself
                    self.log(f"Zerodha read skipped: {exc}")
            return
        before = {lv.call_id: lv.version for lv in lives}
        try:
            snap = await self._routine_read()
        except Exception as exc:              # noqa: BLE001 - read again in 5 s
            self.log(f"Zerodha check skipped: {exc}")
            return
        groups: Dict[str, list] = {}
        for lv in lives:
            groups.setdefault(lv.contract.tradingsymbol, []).append(lv)
        for group in groups.values():
            if any(lv.lock.locked() or lv.version != before[lv.call_id] for lv in group):
                continue                      # an order moved since the read: next time
            for lv in group:
                await lv.lock.acquire()
            try:
                await self._reconcile(group, snap)
            finally:
                for lv in group:
                    lv.lock.release()

    async def _reconcile(self, group: list, snap) -> None:
        """Bring one option's trades and stop orders in line with Zerodha. After anything is
        cancelled, Zerodha is read again before deciding more (a stop order may have sold
        meanwhile: a new one is sized from the fresh read, never from the old one)."""
        ctx: dict = {}
        for round_no in range(4):
            if round_no:
                try:
                    snap = await self.broker.snapshot(check=True)
                except Exception as exc:          # noqa: BLE001 - read again in 5 s
                    self.log(f"Zerodha check stopped: {exc}")
                    return
            if await self._reconcile_once(group, snap, ctx):
                return
        self.log(f"Zerodha check of {group[0].contract.tradingsymbol}: still changing, again in 5 s")

    def _note_mismatch(self, sym: str, pos: int, book: int) -> bool:
        """True once the position and the order list have disagreed for MISMATCH_ALERT_SEC."""
        if pos == book:
            self.mismatch.pop(sym, None)
            return False
        since = self.mismatch.setdefault(sym, _time.monotonic())
        return _time.monotonic() - since >= MISMATCH_ALERT_SEC

    async def _reconcile_once(self, group: list, snap, ctx: dict) -> bool:
        """One pass on one read. True when settled; False when something was cancelled (read again)."""
        sym = group[0].contract.tradingsymbol
        gone = self.broker.missing(snap[0], set().union(*(lv.counted for lv in group))) | self.broker.stale(snap[0], sym)
        if not gone and self.broker.unsure(snap, group[0].contract):
            gone = {"(executions the order list does not show yet)"}
        if gone:                              # the list lags: it leaves out orders already counted
            self.log(f"Zerodha's order list of {sym} leaves out {len(gone)} known order(s): not used")
            if self._note_mismatch(sym, -1, 0):
                await self.alert_once(f"mismatch:{sym}", f"Zerodha's order list has been leaving out orders of "
                                      f"{sym} for over {MISMATCH_ALERT_SEC} s. The stop order stays as it is until "
                                      f"it is whole again. Check Zerodha.")
            return True
        for lv in group:
            await self._absorb(lv, self.broker.call_view(snap, lv.contract, lv.call_id, lv.counted))
        views = {lv.call_id: self.broker.call_view(snap, lv.contract, lv.call_id, lv.counted) for lv in group}
        stray = [lv for lv in group if lv.trade.state != BUYING and views[lv.call_id].working_buy > 0]
        if stray:                             # a buy order that may still fill for a call not buying
            for lv in stray:
                lv.version += 1
                try:
                    await self.broker.cancel_buys(lv.call_id, lv.counted)
                    self.log(f"a working buy order of {lv.label()} cancelled (the call is {lv.trade.state})",
                             lv.call_id)
                except Exception as exc:      # noqa: BLE001
                    self.log(f"working buy order not cancelled: {exc}", lv.call_id)
            return False
        blocked = bool(self.broker.unclear(sym))   # an order Zerodha has not shown: no new orders, no resizing
        v0 = views[group[0].call_id]
        pos, book = v0.held, v0.book
        if pos is None or book is None:
            return True
        selling = sum(v.working_sell for v in views.values())
        sure = max(0, min(pos, book) - selling)        # what both the position and the order list hold
        maybe = max(0, max(pos, book) - selling)       # what either of them holds
        owners = [lv for lv in group if lv.trade.state == BUYING or (lv.trade.state == OPEN and lv.held > 0)]
        stops = [(lv, oid, qty) for lv in group for oid, qty in views[lv.call_id].stops]
        owner = owners[0] if len(owners) == 1 else None
        listed = {str((o or {}).get("order_id")) for o in snap[0]}
        extra = [(owner, owner.stop_order, "S")] if owner is not None and owner.stop_order else []
        for row in self.broker.unsettled(sym):    # orders Zerodha confirmed that no trade has taken over yet
            lv = next((x for x in group if row["tag"].startswith(tag_prefix(x.call_id))), None)
            if row["order_id"] and row["order_id"] not in listed:
                extra.append((lv, row["order_id"], row["kind"]))
            elif row["order_id"] and (row["kind"] != "S" or lv is None):
                blocked = True                # a buy or sell order still settling: no resizing around it
        for lv, oid, kind in extra:           # not in the list read (placed after it, or a lagging list): ask
            if oid in listed or oid in {o for _, o, _ in stops}:
                continue
            try:
                st = await self.broker.stop_check(oid, lv.counted if lv is not None else set())
            except Exception:                 # noqa: BLE001
                return True
            if st.status != "WORKING":
                continue
            if kind == "S" and lv is not None:
                stops.append((lv, oid, st.pending))
            else:
                blocked = True
        cover = sum(qty for _, _, qty in stops)
        if self._note_mismatch(sym, pos, book):
            await self.alert_once(f"mismatch:{sym}", f"Zerodha's position in {sym} shows {pos}, its order list "
                                  f"adds up to {book}, for over a minute. The stop order stays as it is ({cover}) "
                                  f"until they agree. Check Zerodha.")
        if maybe == 0:
            if stops:                         # both say nothing is held: a stop order now would sell short
                await self._cancel_stops(stops, f"Zerodha holds {pos} of {sym}: nothing to protect")
                return False
            return True
        if owner is None:
            if len(owners) > 1:
                await self.alert_once(f"owners:{sym}", f"Two trades on {sym} at once: check Zerodha "
                                      f"(it holds {pos}).")
            elif sure > 0:
                await self.alert_once(f"orphan:{sym}", f"Zerodha holds {pos} of {sym} that no open trade owns. "
                                      f"Check Zerodha and sell it there if it is not yours to keep.")
            return True
        own = owner.held if owner.trade.state == OPEN else owner.planned_qty
        if min(pos, book) - selling > own:    # more in the account than this trade's own orders bought
            await self.alert_once(f"extra:{sym}", f"Zerodha holds {min(pos, book)} of {sym}; this trade's own orders "
                                  f"hold {own}. The other {min(pos, book) - selling - own} is not the trader's: it is "
                                  f"neither protected nor sold by it, and not in its results. Check Zerodha.")
        sure, maybe = min(sure, own), min(maybe, own)   # only what its own orders bought is managed
        other = [st for st in stops if st[0] is not owner]
        if blocked:                           # (cancelling and placing again could leave no stop at all)
            return True
        if other:
            await self._cancel_stops(other, "a closed call's stop order")
            return False
        mine = [(oid, qty) for _, oid, qty in stops]
        if sure <= cover <= maybe:            # enough, and not more than may be held: leave it
            if cover and owner.stop_order not in {oid for oid, _ in mine}:
                owner.stop_order = mine[-1][0]
                if owner.trade.state == OPEN and owner.trade.stop:      # at the trade's stop of now
                    owner.stop_moves += 1
                    owner.version += 1
                    try:
                        owner.stop_order = await self.broker.move_protect(
                            owner.contract, cover, owner.stop_order, owner.trade.stop, owner.call_id,
                            owner.stop_moves) or owner.stop_order
                    except Exception as exc:  # noqa: BLE001
                        self.log(f"adopted stop order not moved: {exc}", owner.call_id)
                self.store.save(self.mode, owner)
                problem = await self._verify_stop(owner, owner.trade.stop if owner.trade.state == OPEN else None)
                await self.say(f"🛡 {owner.label()}: found its stop order at Zerodha ({cover})"
                               + (f".\n⚠️ {problem}" if problem else ", confirmed by Zerodha; keeping it."),
                               owner.call_id)
                return True
            await self._check_triggers(owner, mine, views[owner.call_id].triggers)
            return True
        if _time.monotonic() < owner.next_protect:
            return True
        keep = [(oid, qty) for oid, qty in mine if oid == owner.stop_order]
        if len(mine) > 1 and keep and sure <= keep[0][1] <= maybe:   # its own stop order alone is right
            await self._cancel_stops([(owner, oid, qty) for oid, qty in mine if oid != owner.stop_order],
                                     f"a second stop order: Zerodha holds {pos}")
            return False
        if mine:                              # too much or too little: cancel, read again, then place
            ctx.setdefault("was", cover)
            await self._cancel_stops([(owner, oid, qty) for oid, qty in mine],
                                     f"resizing: Zerodha holds {pos}, cover {cover}")
            return False
        await self._place_cover(owner, sure, pos, views[owner.call_id].stop_why, ctx.get("was"))
        return True

    async def _check_triggers(self, owner: Live, mine: list, triggers: dict) -> None:
        """Zerodha's stop orders must sit at the trade's stop (a refused move leaves them lower)."""
        stop = owner.trade.stop
        if owner.trade.state != OPEN or not stop or _time.monotonic() < owner.next_protect:
            return
        for oid, qty in mine:
            if oid not in triggers or triggers[oid] == stop:
                continue
            was = triggers[oid]
            owner.stop_moves += 1
            owner.version += 1
            try:
                new = await self.broker.move_protect(owner.contract, qty, oid, stop, owner.call_id, owner.stop_moves)
            except Exception as exc:          # noqa: BLE001
                self.log(f"stop order not moved: {type(exc).__name__}: {exc}", owner.call_id)
                new = None
            st = None
            if new:
                try:
                    st = await self.broker.confirm_stop(new, owner.counted, trigger=stop)
                except Exception:             # noqa: BLE001
                    st = None
            if owner.stop_order == oid:
                owner.stop_order = new
            self.store.save(self.mode, owner)
            if st is not None and st.status == "WORKING" and st.confirmed and st.trigger == stop:
                self.log(f"Zerodha's stop order moved from {was} to the trade's stop {stop}", owner.call_id)
                continue
            owner.next_protect = _time.monotonic() + 30
            if st is not None and st.status == "WORKING":     # still working, at its trigger of now
                await self.alert_once(f"trigger:{owner.call_id}", f"Zerodha's stop order for {owner.label()} is at "
                                      f"{st.trigger}{'' if st.confirmed else ' (not confirmed yet)'}, the trade's "
                                      f"stop is {stop}, and it could not be moved. Trying every 30 s; the trader's "
                                      f"own stop works while this PC is on. Check Zerodha.")
                continue
            if owner.stop_order == new and (st is None or st.status in ("CANCELLED", "REJECTED", "UNKNOWN")):
                if st is not None and st.status != "UNKNOWN":
                    owner.stop_order = None   # gone: the 5 s check places one again after 30 s
                self.store.save(self.mode, owner)
            unread = st is None or st.status == "UNKNOWN"
            what = "could not be read" if unread else f"was {st.status.lower()}" + (f" ({st.why})" if st.why else "")
            head = (f"Zerodha's stop order for {owner.label()} is not confirmed" if unread else
                    f"NO stop order at Zerodha for {owner.label()}")
            await self.alert_once(f"trigger:{owner.call_id}", f"{head}: the stop at {was} could not be moved to "
                                  f"{stop}, so it was cancelled, and its replacement {what}. The trader's own stop "
                                  f"at {stop} works while this PC is on; trying again every 30 s. Check Zerodha.")

    async def _place_cover(self, owner: Live, qty: int, pos: int, why: str, was: Optional[int]) -> None:
        if why.startswith("rejected") and owner.trade.first_stop_only():
            self.log(f"no second chance: Zerodha refused its stop order ({why})", owner.call_id)
        trigger = owner.trade.stop or owner.levels.stop
        owner.stop_moves += 1
        owner.version += 1
        try:
            oid = await self.broker.protect(owner.contract, qty, trigger, owner.call_id, owner.stop_moves)
        except Exception as exc:              # noqa: BLE001
            self.log(f"stop order not placed: {type(exc).__name__}: {exc}", owner.call_id)
            oid = None
        owner.stop_order = oid
        self.store.save(self.mode, owner)     # (its stop order is taken over in the same write)
        last = f" (the last one was {why})" if why and not was else ""
        problem = await self._verify_stop(owner, trigger) if oid else ""
        if oid and not problem:
            owner.next_protect = 0.0
            what = f"resized from {was} to {qty}" if was else f"placed again for {qty}"
            await self.say(f"🛡 {owner.label()}: stop order at Zerodha {what} at {trigger}, confirmed by Zerodha "
                           f"(Zerodha holds {pos}){last}.", owner.call_id)
        elif owner.stop_order:                # placed, but not confirmed (yet): say exactly that
            await self.alert_once(f"stop:{owner.call_id}", f"{owner.label()}: a stop order for {qty} at {trigger} "
                                  f"was sent. {problem} Check Zerodha.")
        elif problem:                         # sent, then cancelled or rejected by Zerodha
            await self.alert_once(f"stop:{owner.call_id}", f"{owner.label()}: {problem} Check Zerodha.")
        else:
            owner.next_protect = _time.monotonic() + 30
            await self.alert_once(f"stop:{owner.call_id}", f"NO stop order at Zerodha for {owner.label()}"
                                  f"{f' (Zerodha {why})' if why else ''}. The trader's own stop at {trigger} works "
                                  f"while this PC is on; trying again every 30 s. Check Zerodha.")

    async def _cancel_stops(self, stops: list, why: str) -> bool:
        """Cancel these stop orders; what one sold meanwhile is booked. False if one is unclear."""
        ok = True
        for lv, oid, _ in stops:
            lv.version += 1
            try:
                got = await self.broker.cancel_stops([oid])
            except Exception as exc:          # noqa: BLE001 - read again next time
                self.log(f"stop order {oid} not cancelled: {exc}", lv.call_id)
                ok = False
                continue
            self.log(f"stop order {oid} cancelled ({why})", lv.call_id)
            if lv.stop_order == oid:
                lv.stop_order = None
            if got.qty and lv.trade.state == OPEN:
                await self._book_found(lv, Fill(), got)
            elif not got.qty:                 # (a fill for a trade not open is counted by _absorb later)
                lv.counted.update(got.ids)
            self.store.save(self.mode, lv)
        return ok

    async def _absorb(self, live: Live, view) -> None:
        """Count a call's finished orders that the trader had not counted yet, and sells made
        outside the trader that took its holding (booked at their own price: see ownership)."""
        b, s, out = view.bought, view.sold, view.outside
        state = live.trade.state
        if state in (BUYING, SELLING):
            return                            # its own buy / sell code is counting them
        if out.qty and state == CLOSED:       # (already booked; the result was marked unknown then)
            live.counted.update(out.ids)
            self.store.save(self.mode, live)
            out = Fill()
        if out.qty:
            s = s.join(out)
            await self.say(f"✋ Zerodha shows {out.qty} of {live.label()} sold outside the trader (by hand or "
                           f"another system) at {out.price:.2f}: booked at that price.", live.call_id)
        if not (b.qty or s.qty):
            new = set(b.ids + s.ids) - live.counted
            if new:                           # finished with nothing filled (rejected, cancelled)
                live.counted.update(new)
                self.store.save(self.mode, live)
            return
        if state == CLOSED and not b.qty:     # sold more after the close: nothing of ours to manage
            live.counted.update(b.ids + s.ids)
            self.store.save(self.mode, live)
            await self.alert_once(f"late:{live.call_id}", f"Zerodha shows a sell of {live.label()} that finished "
                                  f"after the trade closed ({s.qty} sold). Check Zerodha for a short position.")
            return
        if state in (WAITING, CANCELLED, CLOSED):
            closed = state == CLOSED
            if closed:                        # it holds again: its result is taken back until it closes again
                if live.call_id in self.book.recorded:
                    self.book.reopen(live.call_id, live.net)
                live.net, live.stop_order = None, None
            live.absorb_buy(b)
            live.absorb_sell(s)
            live.version += 1
            price = b.value / b.qty if b.qty else live.buy_value / max(1, live.bought_qty)
            if live.bought_qty <= 0 and not closed:   # nothing of ours (bought and sold unseen is booked below)
                self.store.save(self.mode, live)
                return
            more = live.trade.late_fill(price, self.clock(), cost=self._cost(live, price),
                                        least_stop=self._least_stop(live, price, live.held))
            if live.held <= 0:                # bought and sold again unseen: book it once more
                live.trade.teacher_exit("late_fill")
                await self.after_sell(live, "found at Zerodha")
                return
            unwanted = closed or state == CANCELLED or self.book.over_for(live.trade) is not None
            if unwanted:
                live.retry_exit, live.next_retry = "late_fill", 0.0
            self.store.save(self.mode, live)
            await self.subscribe(live)
            when = "after the trade closed" if closed else "late"
            await self._opened(live, more, f"⚠️ Zerodha filled an earlier buy of {live.instrument()} {when}: "
                                           f"{live.held} held, bought at {price:.2f}. "
                               + ("The call had ended, so it is sold now." if unwanted
                                  else "Traded by the rules from here."))
            return
        await self._book_found(live, b, s, "sold_outside" if out.qty else None)    # OPEN

    async def _book_found(self, live: Live, bought: Fill, sold: Fill, why: Optional[str] = None) -> None:
        """An open trade's orders that finished without the trader seeing it."""
        live.absorb_buy(bought)
        part, due = live.part, live.trade.part_due
        live.absorb_sell(sold)
        if due:
            self._note_part(live, part, sold)
        live.version += 1
        if live.held <= 0:
            live.trade.teacher_exit(why or live.retry_exit or live.trade.stop_reason or "stop")   # OPEN -> SELLING
            await self.after_sell(live, "found at Zerodha")
            return
        self.store.save(self.mode, live)
        if bought.qty:
            await self.fill_notice(live, f"➕ Bought {live.instrument()} · {bought.qty} more at {bought.price:.2f}. "
                                   f"Holding {live.held}.\n{live.target_text()}\nStrategy SL {money(live.trade.stop)}")
        if sold.qty:
            await self.fill_notice(live, live.partial_sale(sold))

    # ------------------------------------------------------------------ the close and earlier days
    def _last_price(self, live: Live):
        """The last sell-side price of the trade's own day (the feed's, else the saved one)."""
        q = self.quote_of(live)
        if q is not None and (q.bid or q.ltp) is not None and q.at.date() == live.day:
            return q.bid or q.ltp, q.at
        return live.last_px, live.last_px_at

    async def close_leftovers(self) -> None:
        """At the report time: a paper trade still held (no live price came to sell it) is booked
        at the last price seen, marked as an estimate. Real: Zerodha squares MIS off itself; one
        still open here is reported."""
        for live in list(self.live.values()):
            if live.day != self.day or live.trade.state not in (OPEN, SELLING) or live.lock.locked():
                continue
            async with live.lock:
                if self.mode == "paper" and self.broker is not None:
                    await self._book_at_last_price(live, record=True)
                else:
                    await self.alert_once(f"open:{live.call_id}", f"{live.label()} is still open after the "
                                          f"close by the trader's books. Check Zerodha.")

    async def settle_old_days(self) -> bool:
        """Once a day (and at start): earlier days' trades never booked. Waiting ones end; held
        ones are booked at the last price seen (an estimate). Real: only once Zerodha shows the
        option is not held any more (MIS is squared off by Zerodha), with its position and order
        list agreeing, on OLD_ZERO_READS reads a minute apart (one empty answer is not enough);
        while it is held, or cannot be read, the trade stays on the books, the owner is told,
        and it is looked at again every minute. True when nothing is left to look at again."""
        done = True
        for row in self.store.unfinished_before(self.mode, self.day):
            live = self._live_from_row(row)
            state = live.trade.state
            if state == WAITING:
                live.trade.stop_waiting("day_ended")
                self.store.save(self.mode, live)
                self.log(f"{live.label()} from {live.day} ended unbought", live.call_id)
            elif state == BUYING:
                await self.alert_once(f"oldbuy:{live.call_id}", f"{live.label()} from {live.day:%d %b}: a buy was "
                                      f"never confirmed. Check Zerodha's orders of that day.")
            elif live.held > 0 and self.mode == "paper":
                await self._book_at_last_price(live, record=False)
            elif live.held > 0:
                if self.broker is None:       # no Kite session yet (before the morning login)
                    done = False
                    continue
                held = await self.broker.held_sure(live.contract)    # position and order list agree
                if held == 0:
                    seen = self.old_zero[live.call_id] = self.old_zero.get(live.call_id, 0) + 1
                    if seen >= OLD_ZERO_READS:        # nothing held, on separate reads a minute apart
                        self.old_zero.pop(live.call_id, None)
                        await self._book_at_last_price(live, record=False)
                    else:
                        done = False
                    continue
                self.old_zero.pop(live.call_id, None)
                done = False
                await self.alert_once(f"old:{live.call_id}", (
                    f"{live.label()} bought {live.day:%d %b}: Zerodha still holds {held} of it. It stays on the "
                    f"books until Zerodha shows it sold: sell it in Zerodha." if held is not None else
                    f"{live.label()} bought {live.day:%d %b} is not booked yet: Zerodha's position and order "
                    f"list cannot be read or disagree now. Checking again every minute."), every_sec=1800)
        return done

    async def _book_at_last_price(self, live: Live, *, record: bool) -> None:
        px, at = self._last_price(live)
        if px is not None:
            how = f"the last price seen, {px} at {at:%d %b %H:%M}"
        else:
            px, how = live.trade.entry or Decimal(0), "the buy price (no price was seen after the buy)"
        if live.trade.state == SELLING:
            live.trade.sell_failed()
        live.trade.teacher_exit("close_estimate")             # OPEN -> SELLING
        live.version += 1
        note = f" No live price before the close: booked at {how}, an estimate."
        if self.mode == "paper":
            q = Quote(self.clock(), px, px, None)
            fill = await self.broker.sell(live.contract, live.held, lambda: q, live.call_id, live.counted,
                                          live.sell_rounds)
            live.sell_rounds += 1
            live.absorb_sell(fill)
            await self.after_sell(live, "close_estimate", record=record, note=note)
        else:
            await self.after_sell(live, "close_estimate", record=record, est=px,
                                  note=note + " Check the real price in Zerodha's contract note.")

    async def recover(self, live: Live) -> None:
        """A buy whose outcome is unknown (an unclear reply, an error or a restart while it was out).
        Its order is looked for in Zerodha's list for UNCLEAR_BUY_SEC; if it never shows, the call
        ends (it may still fill: the 5 s check then counts it and sells it), so a second buy can
        never join a first one that is still out."""
        live.version += 1
        expect = live.unclear_tag if _time.monotonic() < live.unclear_until else None
        try:
            fill = await self.broker.recover_buy(live.contract, live.call_id, live.counted, live.held, expect)
        except Exception as exc:              # noqa: BLE001
            live.next_retry = _time.monotonic() + 3
            await self.alert_once(f"recover:{live.call_id}", f"Cannot check the buy of {live.label()} ({exc}). "
                                  f"Retrying; please check Zerodha.")
            return
        live.needs_recovery = False
        unseen = live.unclear_tag is not None and live.unclear_tag not in fill.tags
        live.unclear_tag = None
        live.absorb_buy(fill)
        for n in fill.notes:
            self.log(n, live.call_id)
        if live.trade.state != BUYING:
            self.store.save(self.mode, live)
            return
        if live.bought_qty > 0:
            price = live.buy_value / live.bought_qty
            more = live.trade.bought(price, self.clock(), cost=self._cost(live, price),
                                     least_stop=self._least_stop(live, price, live.held))
            self.store.save(self.mode, live)
            await self._opened(live, more, f"✅ Bought {live.instrument()} · {live.bought_qty} at {price:.2f} "
                                           f"(found at Zerodha after an unclear reply or a restart).")
        elif unseen:                          # never seen: it may still fill, so never buy again
            live.trade.buy_unfilled()
            acts = live.trade.stop_waiting("buy_order_unclear")
            self.store.save(self.mode, live)
            await self.alert_once(f"unseen:{live.call_id}", f"The buy order of {live.label()} never showed in "
                                  f"Zerodha's order list. The call is not bought again; if Zerodha fills that "
                                  f"order later, it is protected and sold at once. Check Zerodha's orders.")
            await self.execute(live, acts, None)
        else:
            live.trade.buy_unfilled()
            self.store.save(self.mode, live)
            over = self.book.over_for(live.trade)
            if over:
                await self.execute(live, live.trade.stop_waiting(over), None)

    # ------------------------------------------------------------------ the partner (TE_PARTNER_BUYS)
    def _for_partner(self, what: str, *args) -> None:
        """Tell teacher_partner.PartnerBuys (called, tick, heard). None of it waits: what takes time
        runs there in tasks of its own."""
        if self.partner is None:
            return
        try:
            getattr(self.partner, what)(*args)
        except Exception as exc:              # noqa: BLE001 - nothing about the partner may touch our own trades
            self.log(f"partner: {what} failed: {type(exc).__name__}: {exc}")

    def _partner_call(self, call_id: str, contract: Contract, levels: CallLevels, received: datetime,
                      fresh: bool = False) -> None:
        """A call of the teacher, for the partner: watched for them on its own, whatever our account does with it."""
        if self.partner is not None:
            self._for_partner("called", self._call_for_partner(call_id, contract, levels, received), fresh)

    def _call_for_partner(self, call_id: str, contract: Contract, levels: CallLevels, received: datetime) -> Live:
        """A waiting trade of one lot, bought in the same price range. Never in self.live: no slot, no money, no order
        of ours."""
        trade = TeacherTrade(levels, self.rules, received, expiry=contract.expiry, underlying=contract.underlying)
        return Live(call_id, self.day, contract, levels, trade, received, contract.lot_size)

    def kept_for_partner(self, live: Live) -> tuple:
        return contract_to_json(live.contract), levels_to_json(live.levels), live.received_at.isoformat()

    def live_for_partner(self, row) -> Live:
        """... rebuilt from what kept_for_partner saved."""
        return self._call_for_partner(row["call_id"], contract_from_json(row["contract"]), levels_from_json(row["levels"]),
                                      datetime.fromisoformat(row["received"]))

    async def _opened(self, live: Live, more: list, text: str) -> None:
        """Just bought: place the protective stop first, then post one message for both."""
        text += f"\n{live.target_text()}"
        if live.trade.stop != live.levels.stop:
            text += f"\nTeacher SL {money(live.levels.stop)}"
        if live.trade.waits_below:
            text += (f"\nFirst stop {money(live.trade.watched)}: a touch does not sell. From then on it has "
                     f"{live.trade.second.wait.total_seconds() / 60:.0f} min to come back to the buy price")
        if live.trade.near:
            text += "\nProfit steps: " + ", ".join(f"from +{at} keeps {keep:.0%}" for at, keep in live.trade.expiry_steps.steps)
        if live.part:
            text += (f"\nThe {live.part} above {live.usual_qty}: from +{MORE_LOTS.arm} their own stop {MORE_LOTS.behind} points behind "
                     f"the best price")
        if live.trade.stop_reason == "day_limit_stop":
            _, limit, whose = self._day_room(live)
            text += f"\nStop placed closer so {whose or 'the day'} stays within {money(limit)}"
        stops = [a for a in more if a.kind in (SET_STOP, MOVE_STOP)]
        for i, a in enumerate(stops):
            await self._stop(live, a, lead=text if i == 0 else None)
        if not stops:
            await self.fill_notice(live, text)
        await self.execute(live, [a for a in more if a.kind not in (SET_STOP, MOVE_STOP)], None)

    # ------------------------------------------------------------------ actions
    async def execute(self, live: Live, actions: list, q: Optional[Quote]) -> None:
        if actions:
            live.version += 1
        for a in list(actions):
            if a.kind == BUY:
                await self._buy(live, a, q)
            elif a.kind in (SET_STOP, MOVE_STOP):
                await self._stop(live, a)
            elif a.kind == SELL:
                await self._sell(live, a)
            elif a.kind == SELL_PART:
                await self._sell_part(live)
            elif a.kind == TOUCHED:
                self.store.save(self.mode, live)
                t = live.trade
                if a.reason == FELL:
                    await self.say(f"⏳ {live.label()}: {t.expiry_steps.fell} points under the buy price {money(t.entry)}. It is sold as "
                                   f"soon as it is back there, or at its stop {money(t.stop)}.", live.call_id)
                    continue
                until = min((t.touched + t.second.wait).astimezone(IST).time(), t.rules.square_off)
                await self.say(f"⏳ {live.label()}: the first stop {money(t.watched)} was touched, no sale yet. It is sold "
                               f"back at the buy plus costs, at the emergency stop {money(t.stop)}, or at {until:%H:%M}.",
                               live.call_id)
            elif a.kind == A_CANCEL:
                self.store.save(self.mode, live)
                await self.unsubscribe_if_unused(live)
                await self.say(live.watch_ended(a.reason), live.call_id)

    async def _give_up(self, live: Live, reason: str) -> None:
        live.trade.buy_unfilled()
        await self.execute(live, live.trade.stop_waiting(reason), None)

    async def _buy(self, live: Live, a, q: Optional[Quote]) -> None:
        if not self.rules.takes(live.contract.underlying, live.contract.expiry == self.clock().date()):
            await self._give_up(live, "paper_only")     # whatever way the call came in: no order leaves
            return
        if self.mode != "real":
            await self._buy_now(live, a, q)
            return
        if self.buying is not None:           # one buy at a time: the cash, the lot rules and the day's
            live.trade.buy_unfilled()         # result of one are settled before the next is decided
            return
        self.buying = live.call_id
        try:
            await self._buy_now(live, a, q)
        finally:
            self.buying = None

    def _day_mark(self) -> tuple:
        b = self.book
        return None if b is None else (len(b.recorded), b.day_net, b.halted, b.last_loss, b.gave_back, b.steps_halted)

    def _still_good(self, live: Live, limit: Decimal, base: int, mark: tuple) -> tuple:
        """Real, after the account checks: (newest price, "") if the buy still stands, else (None, why)."""
        if live.retry_exit:
            return None, "an exit was asked for meanwhile"
        if live.deleted:
            return None, "the teacher deleted the call meanwhile"
        if self._day_mark() != mark or self.entries_halted():
            return None, "the day's result changed meanwhile"
        q = self.fresh_quote(live)
        if q is None:
            return None, "no fresh price"
        ask, ltp = sized(q, base).ask, q.ltp
        if ltp is not None and ltp <= live.levels.stop:
            return None, f"price {ltp} is at the teacher's stop"
        if ask is None or not live.trade.band_low <= ask <= limit:
            return None, f"ask {ask} is outside {live.trade.band_low}-{limit} now"
        return q, ""

    async def _buy_now(self, live: Live, a, q: Optional[Quote]) -> None:
        if self.entry_segments is not None and live.contract.exchange not in self.entry_segments:
            await self._give_up(live, f"{live.contract.exchange}_live_entry_check_failed")
            return
        over = self.book.over_for(live.trade) if self.book is not None else None
        if over:
            await self._give_up(live, over)    # never a buy once the day's loss limit is hit
            return
        if self.entries_halted():
            await self._give_up(live, "day_result_unknown")   # a sale's real price is not known today
            return
        if live.buy_attempts >= self.s.buy_attempts:
            await self._give_up(live, "buy_not_filled")
            return
        if _time.monotonic() - live.last_unfilled < 3:
            live.trade.buy_unfilled()          # let the price settle before another order
            return
        mark = self._day_mark()
        qty, limit = live.planned_qty, a.price
        two, why_two, after_loss, even = False, "", False, False
        if self.rules.smarter and live.bought_qty == 0:
            at = q.at if q is not None else self.clock()
            oi = self.oi_signal(live, at)
            decision, even = None, self.rules.always_two(live.contract.underlying)
            if self.rules.pinnacle:
                c = live.contract
                early = oi == 0 and self.oi.early_support(self._legs(live), c.option_type, at)
                decision = self.index_history.entry(c.underlying, c.option_type, at, oi, early)
                self.log(f"Pinnacle-G {c.tradingsymbol} OI={oi} {decision.reason}", live.call_id)
                if decision.skip:
                    await self._give_up(live, "index_ran_without_oi")
                    return
                if decision.single and oi <= 0 and not even:
                    why_two = f"1 lot: {decision.reason}"
            if self.book is not None and self.book.gave_back and oi <= 0:
                await self._give_up(live, "today_gave_back_half_its_best_and_OI_does_not_favour_this_call")
                return
            base = self.rules.lots * live.contract.lot_size
            qty = live.planned_qty = base
            most = self.rules.most_lots(live.contract.underlying)
            live.trade.choose((q.ask if q is not None else None) or limit)
            if even:                          # two lots, whatever open interest says and also after a loss
                most, why_two = self._even_lots(live, q, limit)      # (T1 near: 1; else start_iii: 3)
                two = most >= 2 and self._offers(q, 2 * base, limit)
                if most >= 2 and not two:
                    why_two = "1 lot: too little offered for 2 lots"
            elif self.rules.second_lot and oi > 0:
                if most < 2 * self.rules.lots:
                    why_two = f"1 lot: the limit for {live.contract.underlying}"
                elif decision is not None and decision.single:
                    why_two = f"1 lot: {decision.reason}"
                else:
                    after_loss = self.book is not None and self.book.last_loss
                    if after_loss and not self.rules.loss_two:
                        why_two = "1 lot: the last trade lost"
                    elif after_loss and not self.index_history.with_us(live.contract.underlying,
                                                                       live.contract.option_type, at):
                        why_two = "1 lot: the last trade lost and the index is not clearly moving our way"
                    elif not self._offers(q, 2 * base, limit):
                        why_two = "1 lot: too little offered for 2 lots"
                    else:
                        two = True
        if self.broker.unsettled(live.contract.tradingsymbol):   # an earlier order may still fill or sell
            await self._give_up(live, "an_earlier_order_of_this_option_is_unclear")
            return
        try:
            started = _time.monotonic()
            funds = await self.broker.funds(live.contract)     # (this read must show the option free too)
            if await self.broker.holds_other(live.contract):   # the last reads before the order
                raise AlreadyHeld("read just before the order")
        except AlreadyHeld:
            await self._give_up(live, "account_already_holds_this_option")
            return
        except Exception as exc:              # noqa: BLE001 - nothing was sent
            live.trade.buy_unfilled()
            live.last_unfilled = _time.monotonic()
            self.log(f"funds check failed: {type(exc).__name__}: {exc}", live.call_id)
            return
        if self.mode == "real":
            self.log(f"prebuy msg={live.call_id.split(':')[-1]} "
                     f"checks_ms={(_time.monotonic()-started)*1000:.0f} free={funds}", live.call_id)
        wait = self._unbooked(live)           # the day's result must be whole before a buy
        if wait:
            live.trade.buy_unfilled()
            live.last_unfilled = _time.monotonic()
            self.last_stop_check = 0.0        # book it at the next 5 s check (now)
            self.log(f"buy waits: {wait}", live.call_id)
            return
        if self.mode == "real":               # the checks took time: decide on the price of now
            now_q, why = self._still_good(live, limit, live.contract.lot_size, mark)
            if now_q is None:
                live.trade.buy_unfilled()     # nothing was sent: the next price decides again
                self.log(f"buy waits: {why}", live.call_id)
                return
            q = now_q
            live.trade.choose(q.ask or limit)
            if even and (self.rules.near_one(live.contract.underlying) or live.trade.expiry_steps is not None):
                most, why_two = self._even_lots(live, q, limit)
                two = most >= 2
            if two and not self._offers(q, 2 * qty, limit):
                two, why_two = False, "1 lot: too little offered for 2 lots"
        if two:                               # extra lots share the Pinnacle entry gate
            need2 = limit * 2 * qty + side_charges(live.contract.exchange, "BUY", limit * 2 * qty) + 50
            if funds is not None and funds >= need2:
                count = 2
                if self.rules.stretch3 and most >= 3 and not after_loss:      # after a loss: 2 at most
                    # Three requires actual depth within the limit. A cheap top level
                    # can hide an unfillable third lot in the average ask.
                    for n in range(3, most + 1):
                        value = limit * n * qty
                        need3 = value + side_charges(live.contract.exchange, "BUY", value) + 50
                        if not (funds >= need3 and q.asks and self._offers(q, n * qty, limit)):
                            break
                        count = n
                qty = live.planned_qty = count * qty
                why_two = f"{count} lots" if even else f"{count} lots: OI favours it" + (
                    ", and after a loss the index moves our way" if after_loss else "")
                if count > EXPIRY_STEPS.near_lots:
                    why_two += ": today's SENSEX profit pays for more than 3"
            else:
                why_two = "1 lot: not enough money for 2"
        if self.rules.wallet_part is not None and funds is not None:
            lot, wallet = live.contract.lot_size, self._wallet_size(funds)
            lots = self._lots_in_wallet(live, q, qty, limit, wallet)
            one = limit * lot + side_charges(live.contract.exchange, "BUY", limit * lot) + 50
            if not lots and funds >= one:     # (with less money than that, the check below says so)
                await self.say(f"🚫 Skipped {live.label()}: one lot costs {money(self._outlay(live, q, lot, limit))}, more than "
                               f"{self.rules.wallet_part} of the wallet ({money(wallet)}). {live.entry_status()}", live.call_id)
                live.trade.buy_unfilled()
                live.trade.stop_waiting("one_lot_is_too_much_of_the_wallet")
                self.store.save(self.mode, live)
                await self.unsubscribe_if_unused(live)
                return
            if 0 < lots * lot < qty:
                qty = live.planned_qty = lots * lot
                why_two = f"{lots} lot{'s' if lots > 1 else ''}: {lots + 1} would use more than {self.rules.wallet_part} of the wallet"
        if self._limited(live):               # the stop itself must keep the day inside its limit
            lots = self._lots_in_day_limit(live, q, qty, limit)
            if lots * live.contract.lot_size < qty:
                qty = live.planned_qty = lots * live.contract.lot_size
                why_two = f"{lots} lot{'s' if lots > 1 else ''}: today's loss limit leaves no room for more"
            if not lots:
                left, day_limit, whose = self._day_room(live)
                live.planned_qty = live.contract.lot_size
                await self.say(f"🛑 Skipped {live.label()}: only {money(max(Decimal(0), left))} is left of today's "
                               f"{money(day_limit)} {whose + ' ' if whose else ''}loss limit (open trades counted at their stops), "
                               f"too little for a sensible stop. {live.entry_status()}", live.call_id)
                live.trade.buy_unfilled()
                live.trade.stop_waiting("too_little_left_of_the_day_limit")
                self.store.save(self.mode, live)
                await self.unsubscribe_if_unused(live)
                return
        need = limit * qty + side_charges(live.contract.exchange, "BUY", limit * qty) + 50
        if funds is None or funds < need:
            detail = ("free cash could not be verified" if funds is None else
                      f"not enough money. Free {money(funds)}, short by {money(need - funds)}")
            await self.say(f"💸 Skipped {live.label()}: {detail}. Need {money(need)} for {qty} units "
                           f"at the {money(limit)} limit including fees and ₹50 reserve. "
                           f"{live.entry_status()}", live.call_id)
            live.trade.buy_unfilled()
            live.trade.stop_waiting("not_enough_money")   # skipped quietly: the line above says why
            self.store.save(self.mode, live)
            await self.unsubscribe_if_unused(live)
            return
        if self.entry_segments is not None:
            if live.contract.exchange not in self.entry_segments:
                await self._give_up(live, f"{live.contract.exchange}_live_entry_check_failed")
                return
            if q is None or (self.clock() - q.at).total_seconds() > FRESH_QUOTE_SEC:
                live.trade.buy_unfilled()
                self.log("buy waits for a fresh quote after broker checks", live.call_id)
                return
        # Broker checks can finish after a qualifying quote's entry window closes.
        reason = self.rules.entry_cutoff_reason(self.clock(), live.contract.expiry)
        if reason:
            await self._give_up(live, reason)
            return
        live.buy_attempts += 1
        self.store.save(self.mode, live)       # the attempt number is saved before the order leaves
        live.sent_at = _time.monotonic()
        try:
            fill = await self.broker.buy(live.contract, qty, limit,
                                         sized(q, qty) if (q is not None and self.rules.smarter) else q,
                                         live.call_id, live.buy_attempts)
        except Exception as exc:              # noqa: BLE001 - outcome unknown: ask Zerodha before anything else
            live.needs_recovery = True        # look for it in Zerodha's order list for up to a minute
            live.unclear_tag = order_tag(live.call_id, "B", live.buy_attempts)
            live.unclear_until = _time.monotonic() + UNCLEAR_BUY_SEC
            self.store.save(self.mode, live)
            await self.alert_once(f"buy:{live.call_id}", f"Buy of {live.label()} ended unclear ({exc}). "
                                  f"Checking Zerodha.")
            return
        if self.mode == "real":
            self.log(f"buy result msg={live.call_id.split(':')[-1]} "
                     f"total_ms={(_time.monotonic()-started)*1000:.0f} filled={fill.qty}", live.call_id)
        live.absorb_buy(fill)
        for n in fill.notes:
            self.log(n, live.call_id)
        if self.mode == "real":
            live.why_unfilled = "" if fill.qty else "; ".join(fill.notes)[:200]
        if live.bought_qty > 0:
            price = live.buy_value / live.bought_qty
            more = live.trade.bought(price, self.clock(), cost=self._cost(live, price),
                                     least_stop=self._least_stop(live, price, live.held))
            self.store.save(self.mode, live)
            extra = f" (wallet {money(self.wallet())})" if self.mode == "paper" else ""
            if why_two:
                extra += f" ({why_two})"
            if live.trade.chased:
                extra += " (above the called range, within halfway to T1)"
            await self._opened(live, more, f"✅ Bought {live.instrument()} · {live.bought_qty} at {price:.2f}{extra}.")
        else:
            live.trade.buy_unfilled()
            live.last_unfilled = _time.monotonic()
            self.store.save(self.mode, live)

    def _even_lots(self, live: Live, q: Optional[Quote], limit: Decimal) -> tuple:
        """Lots that do not wait for open interest: (most lots, why it is only one). SENSEX: up to its own most. NIFTY:
        one when T1 is near (if that is on). Else start_ii: two; start_iii: three if the first stops of everything open
        and of these three lots leave the day above its loss limit, else two."""
        if live.contract.underlying == "SENSEX":           # (the day's limit decides after the money: _lots_in_day_limit)
            most = self.rules.most_lots("SENSEX")
            steps = live.trade.expiry_steps if self.rules.sensex_steps else None
            if steps is None:
                return most, ""
            if not live.trade.near:
                return min(most, steps.far_lots), f"{steps.far_lots} lot: T1 is more than {steps.near:.0%} above the price"
            price = (q.ask if q is not None else None) or limit
            if price - live.trade.deepest_stop(price) > steps.far_stop and self._late(live):
                return min(most, steps.far_lots), (f"{steps.far_lots} lot: a late call (more than {steps.late_after} SENSEX calls "
                                                   f"before it) with its stop more than {steps.far_stop} points away")
            usual = min(most, steps.near_lots)
            if self._may_buy_more(most):
                return MORE_LOTS.lots(price - live.trade.deepest_stop(price), live.contract.lot_size, usual, self._steps_earned()), ""
            return usual, ""
        if not self.rules.near_one(live.contract.underlying):
            return 2, ""
        price, t1 = (q.ask if q is not None else None) or limit, live.levels.targets[0]
        if t1 - price < self.rules.nifty_close * price:
            return 1, f"1 lot: T1 is less than {self.rules.nifty_close:.0%} above the price"
        if not self.rules.one_or_three(live.contract.underlying):
            return 2, ""
        room = self.rules.max_day_loss + min(self.book.counted_net if self.book is not None else Decimal(0), Decimal(0))
        for lv in self.live.values():
            if lv is not live and lv.held > 0 and lv.trade.entry is not None:
                room -= self._first_stop_loss(lv, lv.trade.entry, lv.held)
        three = self._first_stop_loss(live, price, 3 * live.contract.lot_size) + ORDER_COSTS
        return (3 if three <= room else 2), ""

    def _may_buy_more(self, most: int) -> bool:
        """TE_SENSEX_FIVE: may a near call buy more than the usual three lots at all? Not when the owner allows fewer."""
        return self.rules.sensex_five and most >= EXPIRY_STEPS.near_lots

    def _steps_earned(self) -> Decimal:
        """What the trades of TE_SENSEX_STEPS have made today: the booked ones, and what is already sold of one that goes on
        (less all it paid to buy and sell so far)."""
        total = self.book.steps_net() if self.book is not None else Decimal(0)
        for lv in self._steps_open():
            if lv.sold_qty:
                ex = lv.contract.exchange
                total += (lv.sell_value - lv.buy_value / lv.bought_qty * lv.sold_qty - side_charges(ex, "BUY", lv.buy_value, lv.buy_orders)
                          - side_charges(ex, "SELL", lv.sell_value, lv.sell_orders))
        return total

    def _late(self, live: Live) -> bool:
        """TE_SENSEX_STEPS: had the teacher posted more than late_after SENSEX calls before this one that day, bought or not?
        When the reader's ledger cannot be read: yes, the careful answer (asked again at the next price)."""
        if live.before is None:
            mine = int(live.call_id.split("/", 1)[0].rsplit(":", 1)[1])
            try:
                live.before = sum(c["message_id"] < mine and c["what"].startswith("SENSEX") for c in self.ledger.day_calls(live.day))
            except sqlite3.Error as exc:
                self.log(f"earlier calls of the day could not be read: {type(exc).__name__}: {exc}", live.call_id)
                return True
        return live.before > EXPIRY_STEPS.late_after

    def _first_stop_loss(self, live: Live, price: Decimal, qty: int) -> Decimal:
        """What units bought at this price lose when their first stop sells them, a little rough: sold 2% of the
        distance below the stop, and charges of 0.23% of the buy (the orders' fixed fees are not in it)."""
        t = live.trade
        fall = price - t.deepest_stop(price)
        return max(Decimal(0), (fall * Decimal("1.02") + price * Decimal("0.0023")) * qty)

    # ------------------------------------------------------------------ a day limit that counts open trades
    def _limited(self, live: Live) -> bool:
        """Must this trade's own stop keep the day inside its limit? On a day with hard_day_loss every one, else only
        SENSEX with the second chance: its stop is far away, and NIFTY goes on as if SENSEX were not there. And SENSEX
        with a loss limit of its own (TE_SENSEX_STEPS)."""
        return self.rules.hard_day_loss or live.trade.second is not None or live.trade.expiry_steps is not None

    @staticmethod
    def _net_at(live: Live, price: Decimal) -> Decimal:
        """This trade's result if all it still holds were sold at this price, after charges."""
        ex, value = live.contract.exchange, live.sell_value + price * live.held
        return (value - live.buy_value - side_charges(ex, "BUY", live.buy_value, live.buy_orders)
                - side_charges(ex, "SELL", value, live.sell_orders + 1))

    def _worst_day(self, but: Optional[Live] = None) -> Decimal:
        """The day's result if every other open trade were sold at its stop (their gains are not counted)."""
        total = self.book.counted_net
        for lv in self.live.values():
            if lv is not but and lv.day == self.day and lv.held > 0 and lv.trade.state != CLOSED:
                total += min(Decimal(0), self._net_at(lv, lv.trade.stop or Decimal(0)))
        return total

    def _day_room(self, live: Live) -> tuple:
        """What the day may still lose on this trade, with every other open trade at its stop: (rupees, the limit it is
        left of, whose limit: "" for the whole day's, "SENSEX" for that of TE_SENSEX_STEPS when less is left of it)."""
        limit = self.rules.max_day_loss
        left, steps = limit + self._worst_day(live), live.trade.expiry_steps
        if steps is not None:
            own = steps.day_limit + self.book.steps_net()
            for lv in self._steps_open():
                if lv is not live:
                    own += min(Decimal(0), self._net_at(lv, lv.trade.stop or Decimal(0)))
            if own < left:
                return own, steps.day_limit, "SENSEX"
        return left, limit, ""

    def _steps_open(self) -> list:
        return [lv for lv in self.live.values() if lv.day == self.day and lv.held > 0 and lv.trade.state != CLOSED
                and lv.trade.expiry_steps is not None]

    def _least_stop(self, live: Live, price: Decimal, qty: int) -> Optional[Decimal]:
        """The lowest stop of this buy that keeps the day inside its limit; None when it is not limited (_limited)."""
        if not self._limited(live) or qty <= 0:
            return None
        ex, value = live.contract.exchange, price * qty
        room = (self._day_room(live)[0] - DAY_LIMIT_RESERVE
                - side_charges(ex, "BUY", value) - side_charges(ex, "SELL", value))
        return price - room / qty

    # ------------------------------------------------------------------ how much of the wallet one trade may use
    def _wallet_size(self, funds: Decimal) -> Decimal:
        """Just before a buy: the free cash plus what the open trades cost. Zerodha's free cash leaves out a profit of the day
        (own_uncommitted_cash), so paper does too."""
        inside = sum((lv.buy_value / lv.bought_qty * lv.held for lv in self.live.values() if lv.held > 0), Decimal(0))
        gained = max(Decimal(0), self.book.day_net) if self.mode == "paper" and self.book is not None else Decimal(0)
        return funds + inside - gained

    @staticmethod
    def _outlay(live: Live, q: Optional[Quote], qty: int, limit: Decimal) -> Decimal:
        """What buying qty takes out of the wallet at the offers of now, charges included."""
        value = ((sized(q, qty).ask if q is not None else None) or limit) * qty
        return value + side_charges(live.contract.exchange, "BUY", value)

    def _lots_in_wallet(self, live: Live, q: Optional[Quote], qty: int, limit: Decimal, wallet: Decimal) -> int:
        """TE_WALLET_PART: the most lots (up to qty) that take no more than that part of the wallet; 0: not even one."""
        lot, part = live.contract.lot_size, self.rules.wallet_part
        return next((n for n in range(qty // lot, 0, -1)
                     if self._outlay(live, q, n * lot, limit) * part.denominator <= wallet * part.numerator), 0)

    def _lots_in_day_limit(self, live: Live, q: Optional[Quote], qty: int, limit: Decimal) -> int:
        """The most lots (up to qty) for which the day's limit still allows the usual stop, or one at least as
        far below the price as T1 is above it. 0: not even one lot. TE_SENSEX_SECOND: more than one lot only
        when the limit allows its emergency stop (a near call of TE_SENSEX_STEPS: its first stop)."""
        lot = live.contract.lot_size
        for lots in range(qty // lot, 0, -1):
            price = (sized(q, lots * lot).ask if q is not None else None) or limit
            least = self._least_stop(live, price, lots * lot)
            if lots > 1 and (live.trade.second is not None or live.trade.expiry_steps is not None):
                if least <= live.trade.deepest_stop(price):
                    return lots
                continue
            if least <= self.rules.initial_stop(price, live.levels.stop) \
                    or price - least >= live.levels.targets[0] - price:
                return lots
        return 0

    async def _hard_day_stop(self) -> None:
        """Once booked results plus open trades at the price of now reach the limit, sell the trades that must keep
        it (_limited) and, when nothing else is open, stop for the day. (The stop orders at Zerodha are set to act
        before this.) An open NIFTY trade counts too, but goes on by its own rules."""
        if self.book is None or self.broker is None:
            return
        held = [lv for lv in self.live.values() if lv.day == self.day and lv.held > 0 and lv.trade.state == OPEN]
        if not any(self._limited(lv) for lv in held):
            return
        now = {}
        for lv in held:
            q = self.fresh_quote(lv)
            seen = [] if q is None else [p for p in (sized(q, lv.held).bid, q.ltp) if p]
            now[lv.call_id] = self._net_at(lv, max(seen) if seen else lv.last_px or lv.trade.stop)
        total = self.book.counted_net + sum(now.values(), Decimal(0))
        await self._steps_day_stop([lv for lv in held if lv.trade.expiry_steps is not None], now)
        going = [lv for lv in held if lv.trade.state == OPEN and not lv.retry_exit and self._limited(lv)]
        if not going or total > -self.rules.max_day_loss:
            return
        staying = [lv for lv in held if not self._limited(lv)]
        self.log(f"hard day stop: booked and open {total}")
        if not staying:
            self.book.halt()
            self._save_halt()
        for lv in going:
            await self.exit_trade(lv.call_id, "day_loss_limit")
        if staying:
            await self.say(f"🛑 Today's loss limit {money(self.rules.max_day_loss)} reached with open trades counted: "
                           f"{', '.join(lv.label() for lv in going)} is sold. "
                           f"{', '.join(lv.label() for lv in staying)} goes on by its own stop.")
            return
        await self.say(f"🛑 Today's loss limit {money(self.rules.max_day_loss)} reached with open trades counted: "
                       f"everything open is sold, no new trades today.")
        for key, acts in self.book.cancel_waiting():
            other = self.live.get(key)
            if other is not None:
                await self.execute(other, acts, None)

    async def _steps_day_stop(self, held: list, now: dict) -> None:
        """The same for the trades of TE_SENSEX_STEPS and their own limit. NIFTY goes on."""
        going = [lv for lv in held if not lv.retry_exit]
        if not going:
            return
        limit, total = going[0].trade.expiry_steps.day_limit, self.book.steps_net() + sum(now[lv.call_id] for lv in held)
        if total > -limit:
            return
        self.log(f"SENSEX day stop: booked and open {total}")
        self.book.steps_halted = True
        for lv in going:
            await self.exit_trade(lv.call_id, "sensex_loss_limit")
        await self.say(f"🛑 Today's SENSEX loss limit {money(limit)} reached with open trades counted: "
                       f"{', '.join(lv.label() for lv in going)} is sold, no new SENSEX trades today. NIFTY goes on.")
        for key, acts in self.book.cancel_waiting():
            other = self.live.get(key)
            if other is not None:
                await self.execute(other, acts, None)

    @staticmethod
    def _offers(q: Optional[Quote], qty: int, limit: Decimal) -> bool:
        """Is all of qty offered inside the limit? A limit order fills nothing above it, whatever the
        average price. (A quote without depth is judged by its ask alone.)"""
        if q is None:
            return False
        ask, room = sized(q, qty).ask, offered(q, limit)
        return ask is not None and ask <= limit and (room is None or room >= qty)

    async def _verify_stop(self, live: Live, price: Optional[Decimal]) -> str:
        """Every stop order the trader reports on is read back from Zerodha first (waiting a few
        seconds while Zerodha is still validating it). Returns "" when Zerodha confirms it
        working at `price` (any price when None); otherwise the warning for the group. A
        cancelled or rejected one is dropped from the trade, and the 5 s check places one again
        after 30 s."""
        own = (f"the trader's own stop at {price} works while this PC is on" if price else
               "the trader's own stop works while this PC is on")
        if not live.stop_order:
            then = ("an earlier order's reply was lost: none is placed until it shows"
                    if self.broker.unclear(live.contract.tradingsymbol) else "the 5 s check places one")
            return f"NO stop order at Zerodha: {own}; {then}."
        try:
            st = await self.broker.confirm_stop(live.stop_order, live.counted, trigger=price)
        except Exception:                     # noqa: BLE001
            st = None
        if st is None or st.status == "UNKNOWN":
            return f"Zerodha's stop order could not be confirmed: {own}; the 5 s check reads it again."
        if st.status in ("CANCELLED", "REJECTED"):
            why = st.status.lower() + (f": {st.why}" if st.why else "")
            live.stop_order, live.next_protect = None, _time.monotonic() + 30
            self.store.save(self.mode, live)
            return f"NO stop order at Zerodha (Zerodha {why}): {own}; placing one again in 30 s."
        if st.status == "COMPLETE":
            return "Zerodha's stop order has sold: booking it."
        if st.status == "WORKING" and not st.confirmed:
            return (f"Zerodha has not confirmed the stop order yet ({st.raw}): {own}; the 5 s check reads it "
                    f"again.")
        if st.status == "WORKING" and price is not None and st.trigger is not None and st.trigger != price:
            return (f"Zerodha's stop order is still at {st.trigger}: the 5 s check keeps trying to move it "
                    f"(the trader's own stop is {price} while this PC is on).")
        return ""

    async def _stop(self, live: Live, a, lead: Optional[str] = None) -> None:
        """Set or move the stop (real: Zerodha's stop order too). lead: a message to post with it."""
        live.stop_moves += 1
        try:
            live.stop_order = await self.broker.move_protect(live.contract, live.held, live.stop_order, a.price,
                                                             live.call_id, live.stop_moves)
        except Exception as exc:              # noqa: BLE001 - the trader's own stop still works
            self.log(f"stop order not set at Zerodha: {type(exc).__name__}: {exc}", live.call_id)
        self.store.save(self.mode, live)       # (its stop order is taken over in the same write)
        lag = ""
        if self.mode == "real":               # say only what Zerodha confirms
            sent = live.stop_order
            problem = await self._verify_stop(live, a.price)
            nearer = live.trade.first_stop_only() if sent and not live.stop_order else []
            if nearer:                        # refused so far below the price: never without an order at Zerodha
                self.log(f"no second chance: Zerodha refused the stop at {a.price}", live.call_id)
                note = f"⚠️ Zerodha refused the stop order at {a.price}: no second chance for this trade, its first stop sells."
                live.next_protect = 0.0
                await self._stop(live, nearer[0], lead=f"{lead}\n{note}" if lead else f"{live.label()}\n{note}")
                return
            lag = f"\n⚠️ {problem}" if problem else ""
        if lead or a.kind == SET_STOP or a.reason in NOTIFY_STOP_REASONS or a.reason.startswith("target_"):
            what = {"stop": "stop", "stop_raised": "stop (raised)", "profit_lock": "profit lock: stop"}.get(
                a.reason, a.reason.replace("_", " ") + ": stop")
            if lead:
                exposure = ""
                if live.held > 0 and live.trade.entry is not None and live.trade.entry > a.price:
                    distance = (live.trade.entry - a.price) * live.held
                    exposure = f"\nLoss at SL {money(distance)} before costs. A worse fill can lose more."
                await self.fill_notice(live, f"{lead}\n🛡 Stop loss (strategy SL) {money(a.price)}{lag}{exposure}")
            else:
                await self.say(f"🛡 {live.label()}: {what} {a.price}." + lag, live.call_id)
        elif lag:
            await self.alert_once(f"stop:{live.call_id}", f"{live.label()}: stop {a.price}.{lag}")
        else:
            self.log(f"{a.reason}: stop {a.price}", live.call_id)

    async def _sell(self, live: Live, a) -> None:
        if not live.retry_exit:               # the exit is saved before any order is touched
            live.retry_exit = a.reason
        self.store.save(self.mode, live)
        if not live.sale:                     # (a retry keeps the first decision's time)
            q = self._sell_quote(live)
            live.sale = {"at": self.clock(), "mono": _time.monotonic(), "stop_order": live.stop_order,
                         "bid": None if q is None else q.bid, "ltp": None if q is None else q.ltp, "steps": []}
        try:
            fill = await self.broker.sell(live.contract, live.held, lambda: self._sell_quote(live), live.call_id,
                                          live.counted, live.sell_rounds, restop=live.trade.stop,
                                          stops=[live.stop_order] if live.stop_order else [], known=live.counted)
        except Exception as exc:              # noqa: BLE001 - still held: retried every 5 s
            live.sell_rounds += 1
            live.trade.sell_failed()
            live.retry_exit, live.next_retry = a.reason, _time.monotonic() + 5
            self.store.save(self.mode, live)
            await self.alert_once(f"sell:{live.call_id}", f"Sell of {live.label()} failed ({exc}). Retrying every "
                                  f"5 s; check Zerodha.", every_sec=120)
            return
        live.sell_rounds += 1
        live.sale["steps"] += fill.steps
        live.absorb_sell(fill)
        for n in fill.notes:
            self.log(n, live.call_id)
        if fill.stop_cancelled:
            live.stop_order = fill.stop_order          # the old stop order is gone: this is the new one (or None)
        if fill.left > 0:
            live.trade.sell_failed()
            live.retry_exit, live.next_retry = a.reason, _time.monotonic() + 5
            self.store.save(self.mode, live)
            why = ("no live price" if any("no live price" in n for n in fill.notes) else
                   "Zerodha's position and order list disagree" if any("disagree" in n for n in fill.notes)
                   else "an earlier order's reply was lost" if any("reply was lost" in n for n in fill.notes)
                   else "not sold")
            guard, kind = (await self._stop_guard(live)) if self.mode == "real" else ("", "")
            if fill.qty:
                await self.fill_notice(live, live.partial_sale(fill) + f" Retrying every 5 s. Check Zerodha.{guard}")
                return
            await self.alert_once(f"sell:{live.call_id}:{kind}", f"{live.label()}: {fill.left} still held ({why}). "
                                  f"Retrying every 5 s; check Zerodha.{guard}", every_sec=120)
            return
        await self.after_sell(live, a.reason)

    def _note_part(self, live: Live, before: int, fill: Fill) -> None:
        """Units above three were sold at their own stop (before: how many there were). Not when the whole trade was sold."""
        gone = before - live.part
        if gone > 0 and fill.qty and live.held >= live.usual_qty:
            live.trade.part_sold(gone, fill.price, self.clock())

    async def _sell_part(self, live: Live) -> None:
        """TE_SENSEX_FIVE: the lots above three reached their own stop: sold at once at the market bid, the others go on. Tried
        again every 5 s (clock_tick) until they are sold; the trade's own exits sell everything, these lots too."""
        qty, keep, stop = live.part, live.usual_qty, live.trade.part_stop
        self.store.save(self.mode, live)      # that they are to be sold is saved before any order is touched
        if qty <= 0:
            return
        live.next_part = _time.monotonic() + 5
        began, q = _time.monotonic(), self._sell_quote(live, qty)
        try:
            fill = await self.broker.sell_part(live.contract, qty, keep, lambda: self._sell_quote(live, qty), live.call_id,
                                               live.counted, live.stop_order, live.trade.stop, live.sell_rounds, known=live.counted)
        except Exception as exc:              # noqa: BLE001 - still held: tried again
            live.sell_rounds += 1
            live.next_part = _time.monotonic() + 5
            self.store.save(self.mode, live)
            await self.alert_once(f"part:{live.call_id}", f"Sale of {qty} of {live.label()} at their own stop failed ({exc}). "
                                  f"Retrying every 5 s; check Zerodha.", every_sec=120)
            return
        live.sell_rounds += 1
        live.next_part = _time.monotonic() + 5
        live.absorb_sell(fill)
        self._note_part(live, qty, fill)
        for n in fill.notes:
            self.log(n, live.call_id)
        if fill.stop_cancelled:
            live.stop_order = fill.stop_order          # the old stop order is gone: this is the new one (or None)
        self.log(f"part sale msg={live.call_id.split(':')[-1]} stop={stop} bid={None if q is None else q.bid} sold={fill.qty} "
                 f"price={fill.price} left={live.part} total_ms={(_time.monotonic() - began) * 1000:.0f} "
                 f"steps={[[what, round((at - began) * 1000)] for what, at in fill.steps]}", live.call_id)
        if live.held <= 0:                    # (its stop order sold everything meanwhile)
            live.trade.teacher_exit(live.trade.stop_reason or "stop")        # OPEN -> SELLING
            await self.after_sell(live, "found at Zerodha")
            return
        self.store.save(self.mode, live)
        guard, kind = (await self._stop_guard(live)) if self.mode == "real" else ("", "")
        if fill.qty:
            await self.fill_notice(live, live.partial_sale(fill) + (
                f" {live.part} more to sell at their own stop: again in 5 s.{guard}" if live.part else
                f"\nThese were the lots above 3, at their own stop{'' if stop is None else f' {money(stop)}'}. The others go on, "
                f"stop {money(live.trade.stop)}.{guard}"))
        if live.part and not fill.qty:
            await self.alert_once(f"part:{live.call_id}:{kind}", f"{live.label()}: {live.part} to sell at their own stop, not sold yet "
                                  f"({'; '.join(fill.notes)[:200] or 'not filled'}). Again every 5 s; check Zerodha.{guard}", every_sec=120)

    async def _stop_guard(self, live: Live) -> tuple:
        """What Zerodha says about the stop order right now: (text for the group, kind)."""
        if not live.stop_order:
            return " No stop order at Zerodha now: the 5 s check places one for whatever Zerodha still holds.", "none"
        try:
            st = await self.broker.confirm_stop(live.stop_order, live.counted)
        except Exception:                     # noqa: BLE001
            st = None
        if st is None or st.status == "UNKNOWN":
            return " Could not confirm Zerodha's stop order: check it.", "unknown"
        if st.status == "WORKING" and not st.confirmed:
            return f" Zerodha has not confirmed the stop order yet ({st.raw}): check it.", "unconfirmed"
        if st.status == "WORKING":
            return " Zerodha's stop order is in place.", "working"
        if st.status == "COMPLETE":
            return " Zerodha's stop order has sold: booking it.", "sold"
        then = (": none is placed until the unclear order shows" if self.broker.unclear(live.contract.tradingsymbol)
                else ": placing one")
        return (f" NO working stop order at Zerodha (it was {st.status.lower()}"
                + (f": {st.why}" if st.why else "") + f"){then}."), "gone"

    async def after_sell(self, live: Live, reason: str, *, record: bool = True, note: str = "",
                         est: Optional[Decimal] = None) -> None:
        """Book the closed trade (state SELLING; everything sold, or nothing left at Zerodha).
        record=False: a trade of an earlier day (today's book and loss limit are not touched).
        est: the price for what was not sold through the trader (default: last price, else stop)."""
        live.version += 1
        if live.held > 0 and record and self.mode == "real":
            await self._take_outside(live)    # sold outside the trader: booked at its real price
        missing = live.held
        unknown = False
        if missing > 0:                        # Zerodha holds less than we bought: sold elsewhere
            unknown = record and self.mode == "real"
            if est is None:
                q = self.quote_of(live)
                est = (q.ltp if q is not None and q.ltp else live.trade.stop) or Decimal(0)
            live.sold_qty += missing
            live.sell_value += est * missing
            if not note:
                note = f" {missing} were not at Zerodha any more: priced at {est} (estimate)."
        if unknown:                            # the day's real loss is not known: no new entries today
            self.store.put(f"unpriced_{self.mode}", live.day.isoformat())
            note += (f" 🛑 Its real sale price is not known, so the day's loss limit cannot be trusted: no new "
                     f"trades for the rest of today. Check Zerodha's contract note.")
        extra = live.sold_qty - live.bought_qty
        if extra > 0:                          # its orders sold more than they bought: not ours to book
            avg = live.sell_value / live.sold_qty
            live.sell_value -= avg * extra
            live.sold_qty = live.bought_qty
            note += (f" ⚠️ Zerodha's orders for this trade sold {extra} more than it bought: only its own "
                     f"{live.bought_qty} are booked. Check Zerodha for a short or another holding sold.")
        exit_price = (live.sell_value / live.sold_qty) if live.sold_qty else Decimal(0)
        live.trade.sold(exit_price, self.clock())
        live.retry_exit = None
        ex = live.contract.exchange
        charges = (side_charges(ex, "BUY", live.buy_value, live.buy_orders)
                   + side_charges(ex, "SELL", live.sell_value, live.sell_orders))
        live.net = (live.sell_value - live.buy_value - charges).quantize(PAISA)
        if not record:
            self.store.save(self.mode, live)
            await self.unsubscribe_if_unused(live)
            extra = f" Wallet {money(self.wallet())}." if self.mode == "paper" else ""
            receipt = live.sale_text(exit_price, charges, missing > 0)
            await self.fill_notice(live, f"📕 {live.day:%d %b} · {receipt}{extra}{note}")
            return
        was_halted, sensex_over = self.book.stopped_for_the_day, self.book.steps_halted
        cancels = self.book.record_result(live.call_id, live.net)
        if self.book.stopped_for_the_day:
            self._save_halt()
        self.store.save(self.mode, live)
        for key, _ in cancels:                 # saved before any message, so a restart cannot revive them
            other = self.live.get(key)
            if other is not None:
                self.store.save(self.mode, other)
        self._note_sale(live)
        await self.unsubscribe_if_unused(live)
        extra = f" Wallet {money(self.wallet())}." if self.mode == "paper" else ""
        receipt = live.sale_text(exit_price, charges, missing > 0)
        own = f" ({money(self.book.counted_net)} with your own trade)" if self.rules.outside_net else ""
        await self.fill_notice(live, f"{receipt}\nDay net {money(self.book.day_net)}{own}.{extra}{note}")
        if self.book.stopped_for_the_day and not was_halted:
            await self.say(f"🛑 Day loss limit {money(self.rules.max_day_loss)} reached: no new trades for the "
                           f"rest of today, even if open trades win some back.")
        elif self.book.steps_halted and not sensex_over:
            await self.say(f"🛑 SENSEX loss limit {money(EXPIRY_STEPS.day_limit)} reached: no new SENSEX trades today. "
                           f"NIFTY goes on.")
        for key, acts in cancels:
            other = self.live.get(key)
            if other is not None:
                await self.execute(other, acts, None)

    def _note_sale(self, live: Live) -> None:
        """Real: when this trade's sale was decided, how long each step took, Zerodha's own time of the
        executions, and what was on the bid when it was decided (teacher_daycheck compares it with a
        replay). Written after the sale is booked; whatever goes wrong here changes nothing."""
        if self.mode != "real":
            return
        sale, live.sale = live.sale, {}
        ids, live.sell_ids = sorted(order_ids(live.sell_ids)), []
        try:
            when = getattr(self.broker, "sold_at", {})
            t0, stop_order = sale.get("mono"), sale.get("stop_order") or live.stop_order
            by = "zerodha_stop" if stop_order in ids else "trader" if sale else "found"
            took = None if t0 is None else round((_time.monotonic() - t0) * 1000)
            steps = [[what, round((at - t0) * 1000)] for what, at in sale.get("steps", ())]
            text = lambda x: None if x is None else str(x)
            data = {"reason": live.trade.end_reason, "by": by, "stop": text(live.trade.stop), "qty": live.sold_qty,
                    "price": str((live.sell_value / live.sold_qty).quantize(Decimal("0.0001"))),
                    "decided": sale["at"].isoformat() if sale else None, "bid": text(sale.get("bid")),
                    "ltp": text(sale.get("ltp")), "took_ms": took, "steps": steps,
                    "zerodha": {i: when.get(i) for i in ids}, "booked": self.clock().isoformat()}
            if live.trade.part_qty:
                data["part"] = {"qty": live.trade.part_qty, "price": str(live.trade.part_exit.quantize(Decimal("0.0001"))),
                                "at": live.trade.part_at.isoformat()}
            self.store.save_sale(self.mode, live, data)
            self.log(f"sale msg={live.call_id.split(':')[-1]} by={by} reason={data['reason']} stop={data['stop']} "
                     f"bid={data['bid']} price={data['price']} decided={sale['at'].time().isoformat('milliseconds') if sale else None} "
                     f"total_ms={took} steps={steps} zerodha={sorted(set(filter(None, data['zerodha'].values())))}",
                     live.call_id)
        except Exception as exc:              # noqa: BLE001 - the sale itself is booked
            self.log(f"sale times not recorded: {type(exc).__name__}: {exc}", live.call_id)

    async def _take_outside(self, live: Live) -> None:
        """Real: sells made outside the trader that took this trade's holding (by hand or
        another system), found in one whole, consistent read of Zerodha, are counted at their
        own prices, one execution at a time. Nothing on a read that cannot be trusted (the price
        then stays unknown); a trade book that does not show every execution yet is read again
        (up to three reads a second apart)."""
        sym = live.contract.tradingsymbol
        for n in range(3):
            if n:
                await getattr(self.broker, "sleep", asyncio.sleep)(1.0)
            try:
                snap = await self.broker.snapshot()
            except Exception as exc:          # noqa: BLE001
                self.log(f"Zerodha unreadable while booking: {exc}", live.call_id)
                continue
            if self.broker.missing(snap[0], live.counted) or self.broker.stale(snap[0], sym):
                continue
            view = self.broker.call_view(snap, live.contract, live.call_id, live.counted)
            if view.own is not None:
                break
        else:
            return
        out = view.outside
        if out.qty:
            live.absorb_sell(out)
            self.log(f"{out.qty} sold outside the trader at {out.price:.2f} (orders {', '.join(out.ids)})",
                     live.call_id)

    def _unbooked(self, live: Live) -> str:
        """Why a buy must wait for the day's result to be booked first ("" when it need not).
        Another trade's exit is under way; or (real) the last read before this buy (holds_other)
        shows another of today's trades with an order that finished (or partly sold) and is not
        booked yet (a stop order that sold, a sale by hand, a late buy), or ownership it cannot
        work out. The day's loss limit is then checked again on the booked result before any buy
        (this read was the last one: nothing between it and the order)."""
        others = [lv for lv in self.live.values() if lv is not live and lv.day == self.day]
        if any(lv.trade.state == SELLING for lv in others):
            return "another trade's exit is under way"
        if self.mode != "real":
            return ""
        snap = getattr(self.broker, "last_read", None)
        if snap is None:
            return "no last read of Zerodha"
        for lv in others:
            view = self.broker.call_view(snap, lv.contract, lv.call_id, lv.counted)
            if view.bought.qty or view.sold.qty or view.outside.qty:
                return f"{lv.label()} has orders that finished and are not booked yet"
            if view.own is None and any(str((o or {}).get("tradingsymbol")) == lv.contract.tradingsymbol
                                        for o in snap[0]):
                return f"who holds {lv.contract.tradingsymbol} is not known yet"
            prefix = tag_prefix(lv.call_id)
            for o in snap[0]:
                try:
                    part = int((o or {}).get("filled_quantity") or 0) > 0 and not self.broker._done(o)
                except (TypeError, ValueError):
                    part = True
                if part and str(o.get("tag") or "").startswith(prefix):
                    return f"{lv.label()} has an order that filled in part"
        return ""

    def entries_halted(self) -> bool:
        """A trade of today whose real sale price is not known: no new entries (see after_sell)."""
        return self.store.get(f"unpriced_{self.mode}") == self.day.isoformat()

    # ------------------------------------------------------------------ report
    _READER_WHY = {"target_implausible": "a target is not a possible price",
                   "stale_signal": "it reached us too late", "expiry_missing": "no expiry",
                   "outside_entry_window": "posted outside market hours",
                   "duplicate_contract_open": "repeat of an earlier call on this option",
                   "entry_via_edit": "it became a call only by an edit",
                   "no_stop_zero_hero": "no stop loss given (zero hero)", "overnight_call": "to be held overnight",
                   "stop_too_far": "the stop loss lost a digit"}

    def calls_text(self, day: date, rows: list) -> list:
        """Every call the teacher posted that day, each once: how many were bought, and what became
        of the ones that never reached the trade list above."""
        try:
            calls = self.ledger.day_calls(day)
        except (sqlite3.Error, ValueError, AttributeError) as exc:
            self.log(f"calls of the day unreadable: {type(exc).__name__}")
            return ["⚠️ The reader's call list could not be read: calls we refused are not shown."]
        if not calls:
            return []
        trades, notes = {r["call_id"]: r for r in rows}, self.store.call_notes(self.mode)
        bought = watched = 0
        out, marks = [], []
        for c in calls:
            chain = [c["call_id"]]
            while f"{chain[-1]}/c" in trades:       # carried on by a corrected call
                chain.append(f"{chain[-1]}/c")
            seen = [trades[k] for k in chain if k in trades]
            head = f"• {c['at']:%H:%M} {c['what']}"
            if any(r["bought_qty"] for r in seen):
                bought += 1
            elif seen:
                watched += 1
            else:
                why = notes.get(c["call_id"])
                if why is None:
                    held = [self._READER_WHY.get(r, r.replace("_", " ")) for r in c["reasons"]]
                    why = "held by the reader: " + ", ".join(held) if held else "the trader never saw it"
                out.append(f"{head}: {why}")
            if c["deleted"] or c["edited"]:
                marks.append(f"{head}: {' and '.join(w for w in ('edited', 'deleted') if c[w])} by the teacher later")
        lines = [f"Calls posted: {len(calls)}. Bought {bought}, watched but not bought {watched}, "
                 f"never watched {len(out)}."]
        if out:
            lines += ["Never watched:", *out]
        if marks:
            lines += ["Changed afterwards:", *marks]
        return lines

    def report_text(self, day: date) -> str:
        rows = self.store.trades(self.mode, day)
        notes = self.store.call_notes(self.mode)
        lines, old, total, done = [], [], Decimal(0), 0
        for r in rows:
            snap = json.loads(r["snap"])
            c = contract_from_json(r["contract"])
            at = datetime.fromisoformat(r["received_at"]).astimezone(IST)
            what = f"{at:%H:%M} {c.underlying} {c.strike} {c.option_type}"
            if r["net"] is not None:
                done += 1
                total += _d(r["net"])
                reason = (snap.get("end_reason") or "").replace("_", " ")
                if reason == "protected":
                    reason = "trailing stop"
                elif reason == "guardian":
                    reason = "SENSEX guardian stop"
                elif reason == "emergency":
                    reason = "SENSEX emergency stop"
                elif reason == "sensex loss limit":
                    reason = "SENSEX loss limit"
                elif reason.replace(" ", "_") in SECOND_REASONS:
                    reason = SECOND_REASONS[reason.replace(" ", "_")]
                elif reason == "early_lock":
                    reason = "early profit lock"
                entry = money(snap["entry"]) if snap.get("entry") is not None else "?"
                exit_px = money(snap["exit"]) if snap.get("exit") is not None else "?"
                lines.append(f"• {what} × {r['sold_qty']}: {entry} → {exit_px} ({reason}) {money(r['net'])}")
                if snap.get("part_qty"):
                    lines.append(f"   {snap['part_qty']} of them were the lots above 3, sold earlier at {money(snap['part_exit'])} "
                                 f"by their own stop")
                if snap.get("old_exit") is not None and snap.get("exit") is not None:
                    gain = (_d(snap["exit"]) - _d(snap["old_exit"])) * int(r["sold_qty"])
                    old.append(gain)
                    if gain:
                        lines.append(f"   old trail: about {money(snap['old_exit'])}, so the new one made "
                                     f"{money(abs(gain))} {'more' if gain > 0 else 'less'}")
                lines += self._room_line(r)
            else:
                reason = snap.get("end_reason") or snap.get("state") or ""
                detail = {"index_ran_without_oi": "index move without OI confirmation",
                          "expiry_day_stop": "expiry entry cutoff",
                          "entry_wait_over": "price never came into range in time"}.get(reason, reason.replace("_", " "))
                if reason in ("replaced_by_fresh_call", "contract_corrected"):
                    detail = notes.get(r["call_id"], detail)
                status = "Skipped · " if snap.get("state") == CANCELLED and not r["buy_attempts"] else ""
                lines.append(f"• {what}: {status}{detail}")
        if old:
            lines.append(f"New NIFTY trail against the old, before charges: {money(sum(old))} on {len(old)} "
                         f"trade{'s' if len(old) != 1 else ''}. Later trades might have differed.")
        lines += self._room_total(day)
        head = f"📊 {day:%d %b}: {done} trade{'s' if done != 1 else ''}, net {money(total)}"
        if self.mode == "paper":
            head += f", wallet {money(self.wallet())}"
            if aside := self.store.get("paper_aside"):
                head += f", paper surplus set aside to date {money(aside)}"
        return "\n".join([head, *(lines or ["No calls traded."]), *self.calls_text(day, rows)])

    def _room_line(self, r) -> list:
        """The lock that was not in use, on one booked trade whose lock started."""
        w = self.store.room(self.mode, r["call_id"])
        if w is None or not w["locked"] or w["exit"] is None or not r["sold_qty"]:
            return []
        diff = _d(w["exit"]) * r["sold_qty"] - _d(r["sell_value"])      # the other lock less ours
        gap = " (some prices were missed)" if json.loads(w["snap"]).get("restarted") else ""
        if w["kind"] == ROOM:
            word = f"{money(abs(diff))} {'more' if diff > 0 else 'less'}" if diff else "the same"
            return [f"   roomier lock, recording only: about {money(w['exit'])}, {word}{gap}"]
        ours, other = ("new", "wide") if w["kind"] == WIDE else ("roomier", "earlier")
        word = f"the {ours} lock made {money(abs(diff))} {'less' if diff > 0 else 'more'}" if diff else "the same"
        return [f"   {other} lock: about {money(w['exit'])}, {word}{gap}"]

    def _room_total(self, day: date) -> list:
        out = []
        for kind, sign, name in ((ROOM, 1, "Roomier NIFTY lock, recording only"),
                                 (T1, -1, "Roomier NIFTY lock against the earlier one"),
                                 (WIDE, -1, "New NIFTY lock against the wide one")):
            done = [(d, sign * x) for d, x in self.store.room_results(self.mode, kind, day)]
            today = [x for d, x in done if d == day.isoformat()]
            if not today:
                continue
            better, worse = sum(x > 0 for _, x in done), sum(x < 0 for _, x in done)
            out.append(f"{name}, before charges: {money(sum(today))} today. Since {date.fromisoformat(done[0][0]):%d %b}: "
                       f"{money(sum(x for _, x in done))} on {len(done)} trade{'s' if len(done) != 1 else ''}, "
                       f"{better} better, {worse} worse. Later trades might have differed.")
        return out

    async def report(self, day: date) -> bool:
        """Send the day's report; True once Telegram confirmed it (or there is no group to send to).
        A long one goes in parts (Telegram cuts a message at 4,096 characters), and a part already
        confirmed is not sent again when a later one has to be retried."""
        parts = [""]
        for line in self.report_text(day).split("\n"):
            if len(parts[-1]) + len(line) > 3500:
                parts.append("")
            parts[-1] += ("\n" if parts[-1] else "") + line
        key = f"report_parts_{self.mode}"
        sent_day, _, n = (self.store.get(key) or "").partition("|")
        sent = int(n) if sent_day == day.isoformat() else 0
        for i, text in enumerate(parts):
            if i < sent:
                continue
            if await self.say(text, confirmed=True) is None and self.bot is not None:
                return False
            self.store.put(key, f"{day.isoformat()}|{i + 1}")
        return True


# =============================================================================== running
class Delivery:
    """One bounded FIFO for routine notices and receipt wakeups. SQLite owns the fills.

    Never acknowledge a button or daily report via the queue. Those paths need the
    Telegram message id. Urgent warnings use a separate lane so a backed-up queue
    cannot hide a missing stop. No order or trade action enters either queue.
    """
    def __init__(self, trader: Trader, capacity=64):
        self.trader = trader
        self.normal = asyncio.Queue(maxsize=capacity)
        self.urgent = asyncio.Queue(maxsize=capacity)

    def enqueue(self, text: Optional[str], ident: Optional[int] = None):
        urgent = bool(text and text.startswith(("⚠", "🛑")))
        queue = self.urgent if urgent else self.normal
        if queue.full():
            # Receipt ids are hints only. The idle scan also recovers missed hints.
            self.trader.log("Telegram backlog full. A fill stays on disk, other notices stay in the log.")
            return
        queue.put_nowait((text, ident, _time.monotonic()))

    async def _deliver(self, queue, urgent):
        t = self.trader
        # At startup and on an idle timeout recover receipts from the previous process.
        deadline = _time.monotonic()
        while True:
            try:
                if not urgent and _time.monotonic() >= deadline:
                    deadline = _time.monotonic() + 30
                    await t.retry_fills()
                    continue
                if urgent:
                    item = await queue.get()
                else:
                    item = await asyncio.wait_for(queue.get(), max(.01, deadline - _time.monotonic()))
            except asyncio.TimeoutError:
                continue
            except Exception as exc:
                t.log(f"receipt retry failed ({type(exc).__name__})")
                continue
            text, ident, queued = item
            try:
                if ident is None:
                    if t.bot is not None:
                        await t.bot.send(f"{t.mode_tag()} · {text}")
                else:
                    row = t.store.db.execute(
                        "SELECT id,text FROM tt_fill_notices WHERE mode=? ORDER BY id LIMIT 1",
                        (t.mode,)).fetchone()
                    # A failed earlier receipt must be acknowledged first. The retry
                    # scan will send the entire backlog in order, including this one.
                    if row and row["id"] == ident:
                        await t._send_fill(ident, row["text"])
            except Exception as exc:
                t.log(f"Telegram delivery failed ({type(exc).__name__})")
            finally:
                queue.task_done()
                elapsed = _time.monotonic() - queued
                if elapsed >= 1:
                    t.log(f"Telegram delivery slow elapsed_ms={elapsed*1000:.0f} pending={queue.qsize()}")

    async def run(self):
        workers = [asyncio.create_task(self._deliver(q, q is self.urgent))
                   for q in (self.normal, self.urgent)]
        try:
            await asyncio.gather(*workers)
        finally:
            for task in workers:
                task.cancel()
            await asyncio.gather(*workers, return_exceptions=True)


OPTIONS = frozenset({"NFO", "BFO"})


async def inspect_account(rest: KiteRest, product: str):
    """Read-only. Instrument downloads are not proof of permission to trade."""
    from teacher_kite import own_uncommitted_cash
    issues = []
    allowed = frozenset()
    try:
        profile = await rest.profile()
        proxy = await rest.profile(via_proxy=True)
        if not profile.get("user_id") or profile["user_id"] != proxy.get("user_id"):
            issues.append("Kite account mismatch across routes")
        elif any(product not in p["products"] or not {"LIMIT", "SL"}.issubset(p["order_types"])
                 for p in (profile, proxy)):
            issues.append(f"{product}, LIMIT and SL permissions required")
        else:
            allowed = OPTIONS.intersection(profile["exchanges"], proxy["exchanges"])
            if OPTIONS - allowed:
                issues.append("Trading segment unavailable: " + ", ".join(sorted(OPTIONS - allowed)))
    except Exception as exc:
        issues.append(f"Could not verify Kite profile on both routes ({type(exc).__name__})")
    try:
        cash = own_uncommitted_cash(await rest.margins(), await rest.positions(), await rest.orders())
    except Exception:
        cash = None
    if cash is None or cash <= 0:
        allowed = frozenset()
        issues.append("No verified positive free cash")
    return allowed, cash, issues


class Runtime:
    """Wires the trader to Kite, the bot and the clock, and keeps them going all day."""

    def __init__(self, settings: TraderSettings, rules: TradeRules, partner: PartnerSettings = PartnerSettings()):
        if settings.mode == "paper":              # everything is on paper then: SENSEX is traded as well
            rules = replace(rules, sensex_paper=False)
        self.s, self.rules = settings, rules
        self.store = Store(TRADER_DB)
        self.ledger = Ledger(LEDGER_DB, settings.channel_id)
        self.bot, self.bot_task = None, None
        self.trader = Trader(settings, rules, self.store, self.ledger, bot=None)
        self.trader.delivery = Delivery(self.trader)
        if settings.mode == "real":
            self.trader.entry_segments = frozenset()
        if settings.mode == "paper":
            self.trader.broker = PaperBroker(self.trader.wallet)
        if settings.mode == "paper" and partner.mode == "on":      # everything on paper: theirs too, no order leaves
            partner = replace(partner, mode="trial")
        self.partner_says = partner.text()
        if partner.mode != "off":
            self.trader.partner = PartnerBuys(self.trader, partner)
        self.rest: Optional[KiteRest] = None
        self.cfg = None                           # the Kite login in use
        self.login_next = 0.0
        self.session_day: Optional[date] = None
        self.feed_task: Optional[asyncio.Task] = None
        self.stop = asyncio.Event()

    def ensure_bot(self) -> None:
        """Join the Teacher group as soon as TEACHER_CHAT_ID is set (no restart needed)."""
        if self.bot is not None:
            return
        token, chat = tt.read_setting("TEACHER_BOT_TOKEN"), tt.read_setting("TEACHER_CHAT_ID")
        if not (token and chat):
            return
        from teacher_bot import TeacherBot
        self.bot = self.trader.bot = TeacherBot(token, int(chat), log=self.trader.log)
        self.bot_task = asyncio.create_task(self.bot.poll(self.trader.on_press, self.stop))
        self.trader.log("Teacher group connected")

    async def refresh_access(self):
        """Do not disable the broker or recovery of existing trades when new buys are blocked."""
        if self.s.mode != "real" or self.rest is None:
            return
        allowed, _, issues = await inspect_account(self.rest, self.s.product)
        if not self.s.owner_ids or self.bot is None:
            allowed = frozenset()
            issues.append("Missing group or button owners")
        previous = self.trader.entry_segments
        self.trader.entry_segments = allowed
        if issues:
            summary = "; ".join(issues)
            await self.trader.alert_once("access:" + summary,
                f"Live buy checks: {summary}. Allowed: {', '.join(sorted(allowed)) or 'none'}. "
                "Retrying in a minute. Exits and protection remain active.")
        if allowed - previous:
            await self.trader.say("Live buy checks passed for " + ", ".join(sorted(allowed)))

    async def renew_login(self) -> None:
        """A second Kite login in a day (any use of Sentinel's login page) can end the first. When
        Zerodha refuses ours, or the price feed is down, take over the newest one Sentinel saved."""
        rest, feed = self.rest, self.trader.feed
        if rest is None or self.cfg is None or _time.monotonic() < self.login_next:
            return
        if not rest.denied and (feed is None or feed.connected):
            return
        self.login_next = _time.monotonic() + 15
        why = "it is the same login"
        try:
            cfg = await asyncio.to_thread(load_config, self.session_day)
        except KiteError as exc:
            cfg, why = self.cfg, str(exc)
        if self.rest is not rest:
            return                                # the session closed meanwhile
        if cfg.access_token != self.cfg.access_token:
            self.cfg = cfg
            rest.renew(cfg)
            self.trader.log("newer Kite login taken over")
            await self.trader.say("A newer Kite login was found and is in use.")
        elif rest.denied:
            await self.trader.alert_once("login", "Zerodha no longer accepts today's Kite login. Log in to Kite "
                                         "again on Sentinel's page: the trader takes it over by itself. Until then "
                                         "it cannot buy or sell; stop orders already at Zerodha keep working.",
                                         every_sec=300)
            self.trader.log(f"Kite login refused, no newer one: {why}")

    async def calendar_note(self, now: datetime) -> None:
        """Once on a holiday: why nothing happens today. And a week apart: the next year's list is needed."""
        today, store = now.date(), self.trader.store
        why = calendar.closed(today)
        if now.time() < self.s.session_from or why == "weekend":
            return
        if why and store.get("holiday_told") != today.isoformat():
            store.put("holiday_told", today.isoformat())
            await self.trader.say(f"🏖 Market holiday today ({why}): NIFTY and SENSEX are closed. No trades, and "
                                  f"nothing is asked of Zerodha. Next trading day: "
                                  f"{calendar.next_market_day(today):%a %d %b}.")
        if calendar.list_ends(today):
            told = store.get("holiday_list_told")
            if told is None or today - date.fromisoformat(told) >= timedelta(days=7):
                store.put("holiday_list_told", today.isoformat())
                await self.trader.say(f"📅 The holiday list ends with {calendar.LAST_YEAR}. Please have NSE's list for "
                                      f"{calendar.LAST_YEAR + 1} added, else the trader tries to work on holidays.")

    async def ensure_session(self, now: datetime) -> None:
        self.ensure_bot()
        if not (calendar.market_day(now.date()) and self.s.session_from <= now.time() <= self.s.session_until):
            await self.close_session()
            return
        if self.session_day == now.date() and self.rest is not None:
            if self.s.mode == "real" and self.trader.entry_segments != OPTIONS:
                await self.refresh_access()
            return
        await self.close_session()
        try:
            cfg = await asyncio.to_thread(load_config, now.date())
            if self.s.mode == "real" and not cfg.order_proxy:
                raise KiteError("no static-IP order route in Production's .env: real orders refused")
        except KiteError as exc:
            if now.time() >= time(9, 15):     # before that the morning login may simply not be done yet
                await self.trader.alert_once("session", f"Trader has no Kite session today: {exc}. Calls are "
                                             f"not traded until it has one (retrying every minute).",
                                             every_sec=6 * 3600)
            else:
                self.trader.log(f"no Kite session yet: {exc}")
            return
        self.rest, self.cfg = KiteRest(cfg, require_proxy=self.s.mode == "real"), cfg
        self.session_day = now.date()
        self.trader.instruments = Instruments(lambda: self.rest, DATA)
        if self.s.mode == "real":
            self.trader.broker = KiteBroker(self.rest, RealSettings(product=self.s.product), log=self.trader.log,
                                            push=self.s.order_push)
        self.trader.feed = TickFeed(cfg.api_key, lambda: self.cfg.access_token,
                                    self.trader.on_tick if self.s.mode == "real" else self.trader.on_quote,
                                    on_order=self.trader.broker.order_update
                                    if self.s.mode == "real" and self.s.order_push else None,
                                    log=self.trader.log)
        for live in self.trader.live.values():
            if live.trade.state in ACTIVE or (live.room is not None and live.room.running):
                await self.trader.feed.subscribe(live.contract.token)
        for token in self.trader.partner.tokens() if self.trader.partner is not None else ():
            await self.trader.feed.subscribe(token)
        self.feed_task = asyncio.create_task(self.trader.feed.run(self.stop))
        self.trader.log(f"Kite session ready for {now.date()} ({self.s.mode})")
        await self.refresh_access()

    async def end_feed(self, tries: int = 5, seconds: float = 3) -> None:
        """Stop the price feed, never waiting without a limit: a feed that missed its cancel once held the
        close of the day for ever, and that process would not have traded the next day (24 Dec 2026)."""
        task, self.feed_task = self.feed_task, None
        if task is None:
            return
        if self.trader.feed is not None:
            self.trader.feed.end()                # from here on it passes nothing on
        for _ in range(tries):
            task.cancel()
            if (await asyncio.wait({task}, timeout=seconds))[0]:
                break
        else:
            self.trader.log(f"the price feed did not stop within {tries * seconds:.0f} s; it is left behind")
            return
        if not task.cancelled() and task.exception() is not None:
            self.trader.log(f"price feed ended with {type(task.exception()).__name__}")

    async def close_session(self) -> None:
        await self.end_feed()
        await self.trader.settle_workers()    # an order under way finishes before its connection closes
        if self.rest is not None:
            await self.rest.close()
            self.rest = None
        if self.s.mode == "real":
            if self.s.order_push and self.trader.broker is not None:
                self.trader.log(self.trader.broker.push_summary())
            self.trader.entry_segments = frozenset()
            self.trader.broker = None             # the closed session cannot place or read orders
        self.session_day = None

    async def loop(self, every: float, fn, name: str) -> None:
        while not self.stop.is_set():
            try:
                await fn()
            except Exception as exc:          # noqa: BLE001 - keep every loop alive; the log says why
                self.trader.log(f"{name} error: {type(exc).__name__}: {exc}")
            try:
                await asyncio.wait_for(self.stop.wait(), timeout=every)
            except asyncio.TimeoutError:
                pass

    async def ledger_loop(self):
        """Watch a single read-only SQLite connection. No write lock or long transaction."""
        conn = None
        previous = None
        check_at = 0.
        try:
            while not self.stop.is_set():
                try:
                    if conn is None:
                        conn = self.ledger._conn()
                        conn.execute("PRAGMA busy_timeout=25")
                    version = conn.execute("PRAGMA data_version").fetchone()[0]
                    if version != previous or _time.monotonic() >= check_at:
                        await self.trader.poll_ledger()
                        previous = version
                        check_at = _time.monotonic() + 1
                except Exception as exc:
                    if conn is not None:
                        conn.close()
                        conn = None
                    previous = None
                    self.trader.log(f"ledger read failed ({type(exc).__name__})")
                    await asyncio.sleep(1)
                await asyncio.sleep(.05)
        finally:
            if conn is not None:
                conn.close()

    async def run(self) -> None:
        t = self.trader
        self.ensure_bot()
        t.ensure_day(now_ist().date())
        rules = t.rules                           # (with today's own terms, if there are any)
        wallet = f" Paper wallet {money(t.wallet())}." if self.s.mode == "paper" else ""
        await t.say(("Trader started in PAPER mode: live prices, no real orders." if self.s.mode == "paper" else
                     "Trader started in REAL mode: it places orders on your Zerodha account.") + wallet
                    + f" Strategy {self.rules.strategy}: {self.rules.lots} lot"
                    + lots_text(self.rules)
                    + sensex_terms(rules, t.day, "SENSEX at most {}")
                    + f", max {rules.max_open} trades, day loss limit {money(rules.max_day_loss)}"
                    + (" today only, open trades counted" if rules.hard_day_loss else "")
                    + (f", with {money(rules.outside_net)} from your own trade." if rules.outside_net else ".")
                    + (" Roomier NIFTY profit lock: ON" + (f", {CLOSER} {self.rules.close_t1} points away."
                                                           if self.rules.close_t1 is not None else ".")
                       + (f" {KEEPER} T1 itself is kept when it is under {self.rules.keep_t1} points away, else "
                          f"{self.rules.keep_early:.0%} of the way for a buy before {self.rules.early_buy:%H:%M}."
                          if self.rules.keep_t1 is not None else "")
                       if self.rules.smarter and self.rules.nifty_room == "on" else "")
                    + (f" {LOCK_FROM} {rules.nifty_protect_at:.0%} of the way to T1."
                       if rules.smarter and rules.nifty_protect_at != rules.protect_at else "")
                    + (f" {rules.wallet_part} {WALLET_PART}" if rules.wallet_part is not None else "")
                    + (f" {READS_ALL}" if self.s.read_all else "")
                    + (" Today only: early NIFTY profit steps from 30% of the way to T1." if rules.early_steps else "")
                    + (f" {self.partner_says}" if self.partner_says else ""))
        tasks = [asyncio.create_task(self.loop(60, lambda: self.ensure_session(now_ist()), "session")),
                 asyncio.create_task(self.loop(60, lambda: self.calendar_note(now_ist()), "calendar")),
                 asyncio.create_task(self.loop(3, self.renew_login, "login")),
                 asyncio.create_task(t.delivery.run()),
                 asyncio.create_task(self.ledger_loop()),
                 asyncio.create_task(self.loop(1.0, t.clock_tick, "clock"))]
        if t.partner is not None:
            tasks += [asyncio.create_task(self.loop(60, lambda: t.partner.keep(now_ist()), "partner")),
                      asyncio.create_task(self.loop(3, t.partner.watch, "partner stops"))]
        try:
            await asyncio.gather(*tasks)
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            try:
                if t.partner is not None:
                    await t.partner.close()
            finally:
                await self.close_session()


def lots_text(rules: TradeRules) -> str:
    """' (...)' after '1 lot' in the start message and the check: when more lots are bought."""
    if not rules.smarter or not rules.second_lot:
        return ""
    if rules.near_one("NIFTY"):
        return (f" (NIFTY 1 when T1 is less than {rules.nifty_close:.0%} above the price, "
                f"else {rules.most_lots('NIFTY')})")
    if rules.nifty_two:
        return " (NIFTY 2 on every call the money and the offers cover)"
    return (f" (up to {rules.max_entry_lots} with OI, depth and cash"
            + (", 2 after a loss if the index moves our way" if rules.loss_two else "") + ")")


def steps_text() -> str:
    """TE_SENSEX_STEPS in a few words, for the start message and the check."""
    s = EXPIRY_STEPS
    return (f" when T1 is at most {s.near:.0%} above the price, else {s.far_lots}; profit steps "
            + ", ".join(f"+{at} keeps {keep:.0%}" for at, keep in s.steps)
            + f"; {s.far_lots} lot after more than {s.late_after} SENSEX calls that day when the stop is over {s.far_stop} points away; "
            + f"once {s.fell} points down sold back at the buy price; own loss limit {money(s.day_limit)} a day")


def five_text() -> str:
    """TE_SENSEX_FIVE in a few words, for the same two places."""
    m, usual = MORE_LOTS, EXPIRY_STEPS.near_lots
    return (f"; {usual + 1} or {m.most} lots when today's SENSEX profit covers what they can lose more and the trade loses at most "
            f"{money(m.risk)} at its first stop, those above {usual} sold {m.behind} points behind the best price from +{m.arm}")


def sensex_terms(rules: TradeRules, day: date, lots: str) -> str:
    """', ...' for the start message and the check: how SENSEX is traded on this day."""
    back, today = rules.sensex_real_from, rules.for_day(day)
    if today.paper_only:
        only = ", only on its expiry day" if rules.sensex_expiry_from else ""
        return ", SENSEX on paper only" + (f" (real money from {back:%d %b}{only})" if back else "")
    if today.expiry_only:
        return (f", SENSEX by {SENSEX_NAME}: real money only on its expiry day (Thursday), on paper on all others ("
                + lots.format(rules.sensex_lots) + (steps_text() + (five_text() if rules.sensex_five else "") if rules.sensex_steps else
                                                    " with the second chance and the later profit lock") + ")")
    return ((", " + lots.format(rules.sensex_lots) if rules.sensex_lots else "")
            + (f" with the second chance ({'profit steps' if rules.sensex_steps else 'later profit lock'} on its expiry day)"
               if rules.sensex_second else "")
            + (f" (on paper only from {SENSEX_PAPER_FROM:%d %b})" if rules.sensex_paper and day < SENSEX_PAPER_FROM else ""))


def status_text(settings: TraderSettings) -> str:
    store = Store(TRADER_DB)
    trader = Trader.__new__(Trader)
    trader.store, trader.mode, trader.s = store, settings.mode, settings
    trader.ledger, trader.log = Ledger(LEDGER_DB, settings.channel_id), lambda *a: None
    return f"mode {settings.mode}\n" + Trader.report_text(trader, now_ist().date())


async def check(settings: TraderSettings) -> int:
    """Read-only readiness check; places nothing."""
    print(f"mode: {settings.mode} (TE_MODE), product {settings.product}, trading "
          f"{'on' if settings.trading else 'OFF'}")
    rules = TradeRules.from_env(tt.read_setting)
    print(f"strategy: {rules.strategy} (TE_STRATEGY), {rules.lots} lot"
          + (f"{', ' + lots_text(rules)[2:-1] if rules.nifty_two else f', up to {rules.max_entry_lots} with OI, depth and cash'}"
             f", give-back check from {money(rules.giveback_arm)}" if rules.smarter and rules.second_lot else ""))
    if not rules.nifty_oi_exit:
        print(f"NIFTY: no open interest exit, a buy needs {rules.room('NIFTY')} points to T1")
    print("right after a loss (TE_LOSS_TWO): " + ("as any call" if rules.nifty_two and rules.second_lot else "up to 2 lots when OI favours the call and the index moved our way "
          "over 1 and 3 minutes, else 1" if rules.smarter and rules.second_lot and rules.loss_two else "1 lot"))
    print(f"max calls: {rules.max_open}, day loss lock {money(rules.max_day_loss)}"
          + sensex_terms(rules, now_ist().date(), "SENSEX at most {} lot"))
    today = rules.for_day(now_ist().date())
    if now_ist().date() in SPECIAL_DAYS and today != rules:
        print(f"TODAY ONLY: day loss limit {money(today.max_day_loss)} with open trades counted"
              + (f", and {money(today.outside_net)} from the owner's own trade" if today.outside_net else "")
              + (", early NIFTY profit steps" if today.early_steps else ""))
    day = now_ist().date()
    print(f"today: {'market closed (' + calendar.closed(day) + ')' if calendar.closed(day) else 'trading day'}, next "
          f"trading day {calendar.next_market_day(day):%a %d %b %Y}, holidays known through {calendar.LAST_YEAR}")
    on = lambda flag: "on" if flag else "off"
    print(f"instructions: merged targets {on(tt.onoff(tt.read_setting('TE_REPAIR_TARGETS') or 'on'))} (reader), "
          f"untidy calls {on(settings.read_all)} (reader), "
          f"corrections {on(settings.corrections)}, fresh call replaces waiting {on(settings.fresh_replace)}, "
          f"deleted call not bought ends {on(settings.delete_cancels)}, deleted call we hold is sold or gets a stop "
          f"at the buy plus costs {on(settings.delete_exits)}")
    print(f"Zerodha's order messages (TE_ORDER_PUSH): {on(settings.order_push)}")
    if not (rules.smarter and rules.nifty_room == "on"):
        print(f"NIFTY trail: {'held near T1, then half of D (at least 1.50 wide)' if rules.smarter and rules.t1_lock else '10% of D'}")
    print("roomier NIFTY lock (TE_NIFTY_ROOM): " + {"off": "off", "watch": "recorded beside each trade, never trades",
                                                   "on": "ON, it sells real trades"}[rules.nifty_room if rules.smarter else "off"])
    if rules.smarter and rules.nifty_room == "on":
        print("NIFTY lock for a close first target (TE_CLOSE_T1_LOCK): " + ("off" if rules.close_t1 is None else
              f"ON, T1 under {rules.close_t1} points above the buy: after T1 it follows by at most that distance until "
              f"{rules.close_t1_until} points are gained"))
        print("NIFTY lock when it is not expiry day (TE_OTHER_DAYS_LOCK): " + ("off" if rules.keep_t1 is None else
              f"ON, once T1 is reached the stop holds T1 itself when it is under {rules.keep_t1} points above the buy, "
              f"else {rules.keep_early:.0%} of the way for a buy before {rules.early_buy:%H:%M} (usual: {rules.room_hold:.0%})"))
    if rules.smarter:
        print(f"NIFTY profit lock (TE_NIFTY_LOCK_AT): starts at {rules.nifty_protect_at:.0%} of the way to T1")
    print("one trade (TE_WALLET_PART): " + ("no limit beyond the money" if rules.wallet_part is None else
          f"at most {rules.wallet_part} of the wallet, fewer lots until it fits, no buy when one lot is more"))
    if rules.strategy in GUARDIANS:
        print(f"SENSEX guardian: from {rules.guard_arm} points of gain the stop holds {rules.guard_keep:.0%} of it; "
              f"OI exit at most {rules.guard_oi_exit} points below the fill")
    print("SENSEX second chance (TE_SENSEX_SECOND): " + ("off" if not rules.sensex_second else "; ".join(
        f"{name}: emergency stop {x.far} x the teacher's distance, {x.wait.total_seconds() / 60:.0f} min after the touch, "
        f"lock from {x.lock_at:.0%} of the way to T1 or {x.guard_arm} points holding {x.guard_keep:.0%}"
        for name, x in (("usual days", USUAL_SECOND), ("its expiry day", EXPIRY_SECOND)))))
    print("SENSEX on its expiry day (TE_SENSEX_STEPS): " + (
        f"up to {EXPIRY_STEPS.near_lots} lots{steps_text()}; no open interest exit; the second chance only on the far calls"
        if rules.sensex_steps else "off"))
    print("SENSEX with more lots (TE_SENSEX_FIVE): " + (f"on{five_text()}" if rules.sensex_five else "off"))
    if settings.mode == "paper":
        print(f"paper starting balance: {money(settings.paper_wallet)}")
    try:
        cfg = load_config(now_ist().date())
    except KiteError as exc:
        print(f"Kite: NOT READY - {exc}")
        return 1
    print("Kite login today: yes")
    print(f"static-IP order route: {'set' if cfg.order_proxy else 'MISSING - real orders are refused'}")
    rest = KiteRest(cfg, require_proxy=False)
    problems = int(not settings.trading)
    try:
        allowed, cash, issues = await inspect_account(rest, settings.product)
        print(f"own free cash at Zerodha: {'unreadable or negative' if cash is None else money(cash)}")
        print("Live entries passing account checks: " + (", ".join(sorted(allowed)) or "none"))
        for issue in issues:
            print(f"Live warning: {issue}")
        for ex in sorted(OPTIONS):
            text = await rest.instruments(ex)
            rows = max(0, len(text.splitlines()) - 1)
            print(f"{ex} instrument list: {rows} rows")
            problems += int(rows == 0)
    except KiteError as exc:
        print(f"Kite read failed: {exc}")
        problems += 1
    finally:
        await rest.close()
    for line in await partner_check(PartnerSettings.from_env(tt.read_setting), now_ist()):
        print(line)
    token, chat = tt.read_setting("TEACHER_BOT_TOKEN"), tt.read_setting("TEACHER_CHAT_ID")
    print(f"Teacher group: {'set' if token and chat else 'NOT SET (notices only in the log)'}")
    if settings.owner_ids:
        print(f"button accounts (TEACHER_OWNER_IDS): {len(settings.owner_ids)} set")
    else:
        print("button accounts (TEACHER_OWNER_IDS): NOT SET - anyone in the group may press Exit / Keep and no one "
              "may answer 'Not at Zerodha'" + (" (needed for real mode)" if settings.mode == "real" else ""))
    live_ready = bool(not issues and cfg.order_proxy and settings.owner_ids and token and chat and not problems)
    print("Live checks: " + ("passed (read only)" if live_ready else "NOT READY for both indices"))
    if settings.mode == "real":
        problems += int(not live_ready)
    print(f"{settings.mode} ready" if not problems else f"{settings.mode} NOT READY")
    return 1 if problems else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Teacher Execution trader (paper or real)")
    ap.add_argument("command", choices=["run", "status", "check"])
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):         # ₹ and emoji on any Windows console
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    settings, rules = TraderSettings.from_env(), TradeRules.from_env(tt.read_setting)
    if args.command == "status":
        print(status_text(settings))
        return 0
    if args.command == "check":
        return asyncio.run(check(settings))
    from teacher_userclient import single_instance
    with single_instance(DATA / "teacher_trader"):
        asyncio.run(Runtime(settings, rules, PartnerSettings.from_env(tt.read_setting)).run())
    return 0


if __name__ == "__main__":
    sys.exit(main())
