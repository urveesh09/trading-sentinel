"""Teacher Execution: each evening, the day's real trades beside a replay of the same day.

The replay is the trader itself (teacher_trader.Trader in paper mode, the same strategy and settings) fed with
the day's recorded messages at the time they really arrived, the owner's button presses, and the tick recorder's
prices. It buys at the ask and sells at the bid of the moment it decides. The difference to the real prices is
what the time and the orders at Zerodha cost.

An index on paper only (SENSEX from 28 Dec 2026, TE_SENSEX_PAPER; from 30 Dec 2026 on days that are not its expiry) is
not in that comparison: the real trader does not buy it. The day's SENSEX calls are replayed twice more, each time with their own Rs 25,000: by the SENSEX main
strategy and by its shadow (teacher_sensex_rules.py), both on paper. On days that are not a SENSEX expiry three times more, on
paper too: by Start_I_Sensex_NonExpiry (from 31 Dec 2026 on at any price), by Start_I_Sensex_NonExpiry_30 (no option over
250, held longer) and by Start_I_Sensex_NonExpiry_Both (the calls of _30 the same way, and the ones it leaves out once they
have proved themselves).

One other strategy trades the same NIFTY calls on paper in one more replay, with the same cash: Start_III (start_iii,
1 or 3 lots) while Start_II (start_ii) trades with real money, and the other way round (BESIDE). From 31 Dec 2026 on the
strategy as it was before the close-T1 lock (TE_CLOSE_T1_LOCK) does so too, in a replay of its own: Start_II_Old_Lock, whose
lock also starts at 80% of the way to T1 as before (TE_NIFTY_LOCK_AT). Which lock a day was traded with, and how much of the
wallet one trade could use (TE_WALLET_PART), is read from the trader's own start message, so an earlier day is replayed with
the rules it had.

While Start_I trades with real money, its replay from 28 Dec 2026 on also keeps its extra NIFTY lot on paper beside
its trades (teacher_extra.py). It changes nothing in the replay, and no real order knows about it.

A separate program that only reads: the trader's and the reader's databases are opened read only, the ticks are
the recorder's checked archive, nothing is sent to Zerodha, and it does not run in market hours. It writes
data/teacher_daycheck/<day>.json and, with --notify, one short message to the Teacher group.

    python teacher_daycheck.py run --ticks ARCHIVE [--day 2026-12-24] [--notify] [--wait-until 21:00]
"""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import dataclasses
import hashlib
import json
import lzma
import os
import re
import sqlite3
import struct
import sys
import tempfile
import time as _time
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from typing import Optional

import teacher_observer as to
import teacher_sensex_rules as sx
import teacher_telegram as tt
import teacher_trade
import teacher_trader as tr
from teacher_calendar import market_day
from teacher_extra import ExtraLots
from teacher_kite import Instruments, decode_quote
from teacher_oi import INDEX_TOKEN
from teacher_trade import ACTIVE, IST, SENSEX_GUARDIAN, SENSEX_NAME, START_II, START_III, Quote, TradeRules
from teacher_trader import LEDGER_DB, TRADER_DB, contract_from_json, money

OUT = tr.DATA / "teacher_daycheck"
RECORD = struct.Struct(">qHI")                # receipt time (unix ns), packet length, the packet's first field (token)
BUSY = (time(8, 30), time(15, 50))            # never on a trading day between these
START_CASH = Decimal(25000)                   # when the day's log does not say what was free
JUDGE_CLASS_2 = 25                            # Start_I_Sensex_NonExpiry_Both is judged after so many buys of class 2
PRESS = re.compile(r"^button ([xkcod]) pressed by (.+) \(Telegram id \d+\)$")
SAME_EXIT_SEC = 30                            # exits further apart than this went differently, not slower
BESIDE = {START_II: START_III, START_III: START_II}       # the one strategy on paper beside the real one
NAMES = {START_II: "Start_II", START_III: "Start_III"}    # what the owner calls them
OLD_LOCK = "_old_lock"                        # the same strategy with the NIFTY lock as it was until 30 Dec 2026
USUAL_LOCK_AT = str(TradeRules().protect_at)  # where that lock starts, and every day's before 31 Dec 2026
NAMES |= {k + OLD_LOCK: v + "_Old_Lock" for k, v in NAMES.items()}
EXTRA_OF = (SENSEX_GUARDIAN,)                 # only Start_I has the paper extra lot (teacher_extra.py)
EXTRA_FROM = date(2026, 12, 28)               # the extra lot's paper trial starts here (the owner's choice of 25 Dec 2026)


def read_only(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


# =============================================================================== the recorded day
@dataclasses.dataclass
class Day:
    day: date
    channel_id: int
    strategy: str
    cash: Decimal
    events: list                              # to.ChannelEvent, in the order the reader got them
    presses: list                             # (time, button, call id)
    trades: list                              # the real trades of the day (tt_trades rows)
    sales: dict                               # call id -> how its sale went (tt_sales)
    close_t1: Optional[bool] = None           # was the close-T1 lock on? None: as the settings say
    keep_t1: Optional[bool] = None            # ... and TE_OTHER_DAYS_LOCK?
    lock_at: Optional[str] = None             # ... where did the NIFTY lock start (TE_NIFTY_LOCK_AT) ...
    wallet_part: Optional[str] = None         # ... and how much of the wallet could one trade use (TE_WALLET_PART)?
    read_all: Optional[bool] = None           # ... and TE_READ_ALL?


def load_day(day: date, ledger_db: Path = LEDGER_DB, trader_db: Path = TRADER_DB,
             channel_id: Optional[int] = None) -> Optional[Day]:
    """What was recorded of one day; None when the trader did not run in real mode on it."""
    channel_id = channel_id or tr.TraderSettings.from_env().channel_id
    start = datetime.combine(day, time(0), IST)
    with contextlib.closing(read_only(trader_db)) as db:
        trades = [dict(r) for r in db.execute("SELECT * FROM tt_trades WHERE mode='real' AND day=? ORDER BY "
                                              "received_at", (day.isoformat(),))]
        lines = [(datetime.fromisoformat(r["at"]).astimezone(IST), r["call_id"], r["text"])
                 for r in db.execute("SELECT at,call_id,text FROM tt_journal WHERE mode='real' AND at>=? AND at<? "
                                     "ORDER BY id", ((start - timedelta(days=7)).isoformat(),
                                                     (start + timedelta(days=1)).isoformat()))]
        sales = {}
        if db.execute("SELECT 1 FROM sqlite_master WHERE name='tt_sales'").fetchone():
            sales = {r["call_id"]: json.loads(r["data"]) for r in
                     db.execute("SELECT call_id,data FROM tt_sales WHERE mode='real' AND day=?", (day.isoformat(),))}
    today = [ln for ln in lines if ln[0].date() == day]
    if not any(time(9, 15) <= at.time() < time(15, 30) for at, _, _ in today) and not trades:
        return None
    first = min([datetime.fromisoformat(t["received_at"]) for t in trades] or [datetime.combine(day, time(15), IST)])
    strategy = close_t1 = keep_t1 = read_all = lock_at = wallet_part = None
    for at, _, text in lines:                 # the last start before the day's first trade
        m = re.search(r"Strategy (\w+):", text) if "Trader started in" in text else None
        if m and (strategy is None or at <= first):
            strategy, close_t1, keep_t1, read_all = m[1], tr.CLOSER in text, tr.KEEPER in text, tr.READS_ALL in text
            start = re.search(re.escape(tr.LOCK_FROM) + r" (\d+)%", text)
            part = re.search(r"([\d/]+) " + re.escape(tr.WALLET_PART), text)
            lock_at = str(Decimal(start[1]) / 100) if start else USUAL_LOCK_AT
            wallet_part = part[1] if part else "off"
    if strategy is None:
        raise ValueError(f"no trader start found in the log for {day}")
    cash = next((Decimal(m[1]) for _, _, text in today if (m := re.search(r"^prebuy .* free=([\d.]+)$", text))),
                START_CASH)
    presses = []
    for i, (at, _, text) in enumerate(today):
        m = PRESS.match(text)
        call = next((c for _, c, t in today[i + 1:i + 40] if c and re.search(
            re.escape(m[2]) + r" (chose|kept|dropped)", t)), None) if m else None
        if call:
            presses.append((at, m[1], call))
    with contextlib.closing(read_only(ledger_db)) as db:
        events = [to.ChannelEvent(channel_id=r["channel_id"], message_id=r["message_id"], kind=r["kind"],
                                  source_time=datetime.fromisoformat(r["source_time"]),
                                  receipt_time=datetime.fromisoformat(r["receipt_time"]), text=r["text"] or "",
                                  revision=r["revision"], reply_to=r["reply_to"], author=r["author"])
                  for r in db.execute("SELECT * FROM te_events WHERE channel_id=? AND substr(receipt_time,1,10) IN "
                                      "(?,?) ORDER BY event_id", (channel_id, day.isoformat(),
                                                                  (day - timedelta(days=1)).isoformat()))]
    events = [e for e in events if e.receipt_time.astimezone(IST).date() == day
              and time(8, 55) <= e.receipt_time.astimezone(IST).time() < time(15, 35)]
    return Day(day, channel_id, strategy, cash, events, presses, trades, sales, close_t1, keep_t1, read_all=read_all,
               lock_at=lock_at, wallet_part=wallet_part)


def archive_ready(folder: Path) -> bool:
    try:
        return bool(json.loads((folder / "manifest.json").read_text(encoding="utf-8")).get("complete"))
    except (OSError, ValueError):
        return False


def records(folder: Path, wanted: set):
    """(receipt unix ns, token, packet) of the wanted instruments, in the order received. Every file is checked
    against its hash first. One file is in memory at a time."""
    for chunk in json.loads((folder / "manifest.json").read_text(encoding="utf-8"))["chunks"]:
        raw = (folder / chunk["file"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != chunk["sha256"]:
            raise ValueError(f"{chunk['file']} is not the file that was recorded")
        data, at, rows = lzma.decompress(raw), 0, []
        end, unpack = len(data), RECORD.unpack_from
        while at < end:
            ns, size, token = unpack(data, at)
            at += 10
            if token in wanted:
                rows.append((ns, token, data[at:at + size]))
            at += size
        rows.sort(key=lambda r: r[0])
        yield from rows


class ListedOptions(Instruments):
    """The options the recorder listed that day, in place of Zerodha's instrument file."""

    def __init__(self, folder: Path):
        self.rows_ = [json.loads(line) for line in (folder / "instruments.jsonl").read_text(encoding="utf-8").splitlines()]
        super().__init__(lambda: None, folder)

    async def _load(self, exchange: str, day: date) -> list:
        key = (exchange, day)
        if key not in self._rows:
            self._rows[key] = [dict(r, segment=f"{exchange}-OPT", name=r["underlying"], instrument_type=r["type"],
                                    instrument_token=r["token"], tick_size=str(r["tick_size"]))
                               for r in self.rows_ if r["exchange"] == exchange and r["type"] in ("CE", "PE")]
        return self._rows[key]

    def tokens(self, day: date) -> set:
        """Both indices and every option of each index's nearest expiry (what the trader can watch or trade),
        and any later expiry, so a call that names one can be replayed too."""
        return set(INDEX_TOKEN.values()) | {r["token"] for r in self.rows_ if r["type"] in ("CE", "PE")
                                            and r["underlying"] in INDEX_TOKEN and r["expiry"] >= day.isoformat()}


# =============================================================================== the replay
class Feed:
    def __init__(self):
        self.latest, self.tokens = {}, set()

    async def subscribe(self, token):
        self.tokens.add(token)

    async def unsubscribe(self, token):
        self.tokens.discard(token)
        self.latest.pop(token, None)


class SilentBot:
    """Takes the trader's messages and sends nothing."""

    def __init__(self):
        self.n = 0

    async def send(self, text, buttons=None):
        self.n += 1
        return self.n

    async def edit(self, mid, text):
        return None


def day_rules(d: Day, setting=tt.read_setting) -> TradeRules:
    """The settings the trader had, whatever it traded with."""
    known = {"TE_STRATEGY": d.strategy} | {name: "on" if was else "off" for name, was in (
        ("TE_CLOSE_T1_LOCK", d.close_t1), ("TE_OTHER_DAYS_LOCK", d.keep_t1)) if was is not None} | {
        name: was for name, was in (("TE_NIFTY_LOCK_AT", d.lock_at), ("TE_WALLET_PART", d.wallet_part)) if was is not None}
    return TradeRules.from_env(lambda name: known[name] if name in known else setting(name))


async def replay(d: Day, folder: Path, tmp: Path, setting=tt.read_setting, ticks=None, paper_side: bool = False,
                 extra: Optional[ExtraLots] = None, sensex: Optional[str] = None) -> dict:
    """The day through the trader's own code. {call id: {...}} of what it bought, and the rest with the reason.
    paper_side: only the indices that are on paper only that day, with their own START_CASH.
    extra: follows the NIFTY trades with the paper extra lot; it only looks.
    sensex: SENSEX is traded by this strategy of teacher_sensex_rules."""
    known = {"TE_MODE": "paper", "TE_STRATEGY": d.strategy} | (
        {} if d.read_all is None else {"TE_READ_ALL": "on" if d.read_all else "off"})
    get = lambda name: known.get(name) or setting(name)
    rules = dataclasses.replace(day_rules(d, setting), paper_side=paper_side)
    rules = sx.rules_for(rules) if sensex else rules
    cash = START_CASH if paper_side else d.cash
    settings = dataclasses.replace(tr.TraderSettings.from_env(get), owner_ids=frozenset({1}), channel_id=d.channel_id,
                                   paper_wallet=cash)
    observer = to.TeacherObserver(str(tmp / "reader.db"), to.TeacherPolicy(
        channel_id=d.channel_id, store_text=True, repair_targets=tt.onoff(setting("TE_REPAIR_TARGETS") or "on"),
        read_all=settings.read_all))
    store, start = tr.Store(tmp / "trader.db"), datetime.combine(d.day, time(0), IST)
    for db in (observer.conn, store.db):
        db.execute("PRAGMA synchronous=OFF")
    store.put("paper_base", cash)
    clock = SimpleNamespace(now=start + timedelta(hours=8, minutes=55))
    options, feed, trouble = ListedOptions(folder), Feed(), []
    saved, tr._time = tr._time, SimpleNamespace(monotonic=lambda: (clock.now - start).total_seconds())
    usual, Trader = teacher_trade.TeacherTrade, sx.trader_class(sensex, tr.Trader) if sensex else tr.Trader
    try:
        if sensex:                            # (this replay's trades only: put back below)
            teacher_trade.TeacherTrade = sx.trade_class(sensex, usual)
        trader = Trader(settings, rules, store, tr.Ledger(tmp / "reader.db", d.channel_id), bot=SilentBot(),
                           instruments=options, feed=feed, clock=lambda: clock.now,
                           log=lambda m: trouble.append(m) if " failed" in m or "broke off" in m else None)
        trader.broker = tr.PaperBroker(trader.wallet)
        presses, events = list(d.presses), list(d.events)
        seconds = start + timedelta(hours=8, minutes=55)
        last = start + timedelta(hours=15, minutes=36)

        async def press():
            for at, button, call in list(presses):
                if at > clock.now:
                    continue
                asks = trader.fix_asks if button in "cod" else trader.approvals
                aid = next((a for a, x in asks.items() if (x[0] if button in "cod" else x.call_id) == call), None)
                if aid is not None:
                    await trader.on_press(f"{button}:{aid}", "Owner", 1)
                if aid is not None or clock.now - at > timedelta(minutes=2):
                    presses.remove((at, button, call))

        async def until(at: datetime) -> None:
            """Messages and clock seconds due before this moment, in order."""
            nonlocal seconds
            while True:
                due = events[0].receipt_time.astimezone(IST) if events else last
                if min(due, seconds) > at or seconds > last:
                    return
                if due < seconds:
                    clock.now = max(clock.now, due)
                    observer.process(events.pop(0))
                    await trader.poll_ledger()
                    if extra is not None:
                        extra.after(trader, None, None)
                else:
                    clock.now = max(clock.now, seconds)
                    seconds += timedelta(seconds=1)
                    await press()
                    await trader.clock_tick()
                    if extra is not None:
                        extra.after(trader, None, None)

        epoch = int(start.timestamp()) * 10**9
        used = 0
        nifty = {INDEX_TOKEN["NIFTY"]} | {r["token"] for r in options.rows_ if r["underlying"] == "NIFTY"}
        for ns, token, packet in ticks if ticks is not None else records(folder, options.tokens(d.day)):
            at = start + timedelta(microseconds=(ns - epoch) // 1000)
            if at < clock.now - timedelta(minutes=1) and at < start + timedelta(hours=8, minutes=55):
                continue
            if at >= seconds or (events and events[0].receipt_time <= at):
                await until(at)
            if token not in feed.tokens:
                continue
            used += 1
            clock.now = max(clock.now, at)
            ours = len(packet) >= 184 and any(lv.contract.token == token and (lv.trade.state in ACTIVE or lv.room is not None)
                                              or lv.fix is not None for lv in trader.live.values())
            if ours:
                _, q = decode_quote(packet, clock.now)
            else:                             # only its price and open interest are looked at
                ltp = int.from_bytes(packet[4:8], "big")
                q = Quote(clock.now, Decimal(ltp) / 100 if ltp else None, None, None,
                          int.from_bytes(packet[48:52], "big") if len(packet) >= 184 else None)
            feed.latest[token] = q
            if extra is not None and token in nifty:
                extra.note(token, clock.now, q.ltp)
            await trader.on_quote(token, q)
            if extra is not None and ours:
                extra.after(trader, token, q)
        await until(last)
        rows = {}
        for key, lv in trader.live.items():
            if lv.bought_qty:
                rows[key] = {"what": lv.instrument(), "expiry": lv.contract.expiry.isoformat(), "qty": lv.bought_qty, "lots": lv.bought_qty // lv.contract.lot_size,
                             "buy": str(lv.buy_value / lv.bought_qty), "sell": str(lv.sell_value / max(1, lv.sold_qty)),
                             "net": None if lv.net is None else str(lv.net), "why": lv.trade.end_reason,
                             "bought_at": lv.trade.entry_at.astimezone(IST).isoformat(),
                             "sold_at": lv.trade.exit_at.astimezone(IST).isoformat() if lv.trade.exit_at else None}
                if isinstance(lv.trade, sx.PullbackTrade):
                    rows[key]["class"] = 2
                if lv.trade.part_qty:         # TE_SENSEX_FIVE: the lots above three, sold before the others
                    rows[key]["part"] = {"qty": lv.trade.part_qty, "price": str(lv.trade.part_exit), "at": lv.trade.part_at.astimezone(IST).isoformat()}
        left = {k: lv.trade.end_reason for k, lv in trader.live.items() if not lv.bought_qty} | {
            k: v for k, v in store.call_notes("paper").items() if k not in trader.live}
        return {"trades": rows, "not_bought": left, "prices_used": used, "trouble": trouble[:20]}
    finally:
        tr._time, teacher_trade.TeacherTrade = saved, usual
        observer.close()
        store.db.close()


# =============================================================================== real beside replay
def compare(d: Day, r: dict) -> dict:
    """Every trade of either side. Rupee gaps are for the real quantity; negative = the real one was worse."""
    rows = []
    real = {}
    for t in d.trades:
        if not t["bought_qty"]:
            continue
        snap, c = json.loads(t["snap"]), contract_from_json(t["contract"])
        iso = lambda k: datetime.fromisoformat(snap[k]).astimezone(IST).isoformat() if snap.get(k) else None
        real[t["call_id"]] = {"what": f"{c.label()}", "qty": t["bought_qty"], "lots": t["bought_qty"] // c.lot_size,
                              "buy": str(Decimal(t["buy_value"]) / t["bought_qty"]),
                              "sell": str(Decimal(t["sell_value"]) / t["sold_qty"]) if t["sold_qty"] else None,
                              "net": t["net"], "why": snap.get("end_reason"), "bought_at": iso("entry_at"),
                              "sold_at": iso("exit_at"), "sale": d.sales.get(t["call_id"])}
    notes = {t["call_id"]: json.loads(t["snap"]).get("end_reason") for t in d.trades if not t["bought_qty"]}
    for key in sorted(real.keys() | r["trades"].keys(),
                      key=lambda k: ((real.get(k) or r["trades"].get(k))["bought_at"] or "", k)):
        a, b = real.get(key), r["trades"].get(key)
        row = {"call": key, "real": a, "replay": b}
        if a and b:
            row["buy_gap"] = str(((Decimal(b["buy"]) - Decimal(a["buy"])) * a["qty"]).quantize(Decimal("0.01")))
            if a["sell"] and a["sold_at"] and b["sold_at"]:
                apart = (datetime.fromisoformat(a["sold_at"]) - datetime.fromisoformat(b["sold_at"])).total_seconds()
                row["sold_later_sec"] = round(apart, 1)
                row["same_exit"] = abs(apart) <= SAME_EXIT_SEC
                row["sell_gap"] = str(((Decimal(a["sell"]) - Decimal(b["sell"])) * a["qty"]).quantize(Decimal("0.01")))
        elif a:
            row["why"] = f"the replay did not buy it: {r['not_bought'].get(key) or 'not a call there'}"
        else:
            row["why"] = f"not bought really: {notes.get(key) or 'not taken as a call'}"
        rows.append(row)
    total = lambda side: str(sum((Decimal(x["net"]) for x in side if x and x["net"] is not None), Decimal(0)))
    return {"day": d.day.isoformat(), "strategy": d.strategy, "start_cash": str(d.cash),
            "real_net": total([x["real"] for x in rows]), "replay_net": total([x["replay"] for x in rows]),
            "rows": rows, "prices_used": r["prices_used"], "trouble": r["trouble"]}


def paper_result(r: dict) -> dict:
    """The paper run of the indices without real orders, as it is kept with the day."""
    rows = sorted(r["trades"].values(), key=lambda x: x["bought_at"])
    return {"trades": rows, "net": str(sum((Decimal(x["net"]) for x in rows if x["net"] is not None), Decimal(0))),
            "not_bought": r["not_bought"], "trouble": r["trouble"]}


def paper_lines(res: dict, earlier: list) -> list:
    """The two SENSEX strategies on paper: the day and since they began, for the evening's message."""
    lines = []
    for key in ("paper", "shadow"):
        p = res.get(key)
        if p is None:
            continue
        name = sx.NAMES.get(p.get("rule"), "SENSEX")
        if p.get("rule") == sx.MAIN and not any(x.get("expiry", res["day"]) == res["day"] for x in p.get("trades", ())):
            name = SENSEX_NAME                # (today these are its own rules: the others are for expiry days only)
        if "failed" in p:
            lines.append(f"🧪 {name} on paper: today's result could not be made ({p['failed']}).")
            continue
        won = lambda rows: sum(Decimal(x["net"] or 0) > 0 for x in rows)
        count = lambda rows: f"{len(rows)} trade{'s' if len(rows) != 1 else ''}, {won(rows)} won"
        rows = p["trades"]
        lines.append(f"🧪 {name} on paper (no real money): " + (
            f"{count(rows)}, {money(Decimal(p['net']))}." if rows else "no trades today."))
        if key == "paper":
            lines += [f"• {x['what']}, {x['lots']} lot{'s' if x['lots'] != 1 else ''}: {money(Decimal(x['net'] or 0))}."
                      for x in rows]
        # Only days that have both, so the two can be compared.
        before = [e for e in earlier if all("trades" in e.get(k, {}) and e[k].get("rule") == res.get(k, {}).get("rule")
                                            for k in ("paper", "shadow"))]
        if before and all("trades" in res.get(k, {}) for k in ("paper", "shadow")):
            days = [e[key] for e in before] + [p]
            since = min(date.fromisoformat(e["day"]) for e in before)
            lines.append(f"Since {since:%d %b}{', expiry days by the rules of other days' if key == 'paper' else ''}: {count([x for e in days for x in e['trades']])}, "
                         f"{money(sum((Decimal(e['net']) for e in days), Decimal(0)))}, "
                         f"worst day {money(min(Decimal(e['net']) for e in days))}.")
        if p["trouble"]:
            lines.append(f"⚠️ This paper run had {len(p['trouble'])} errors: treat its numbers with care.")
    return lines


def non_expiry_lines(res: dict, earlier: list) -> list:
    """The runs for days that are not a SENSEX expiry: Start_I_Sensex_NonExpiry beside the live trader's own rules for
    such days (the run "paper"), Start_I_Sensex_NonExpiry_30, which holds longer and buys nothing over 250, beside it, and
    Start_I_Sensex_NonExpiry_Both, which also buys the calls that one leaves out (class 2), beside that one."""
    return (_non_expiry(res, earlier, "non_expiry", sx.NON_EXPIRY, "paper", sx.MAIN, SENSEX_NAME)
            + _non_expiry(res, earlier, "non_expiry_30", sx.NON_EXPIRY_30, "non_expiry", sx.NON_EXPIRY, sx.NAMES[sx.NON_EXPIRY])
            + _non_expiry(res, earlier, "non_expiry_both", sx.NON_EXPIRY_BOTH, "non_expiry_30", sx.NON_EXPIRY_30,
                          sx.NAMES[sx.NON_EXPIRY_30]))


def _non_expiry(res: dict, earlier: list, key: str, rule: str, beside: str, its_rule: str, its_name: str) -> list:
    """One of them: the day, the calls it left out, and since it began beside the other run on the same days."""
    p = res.get(key)
    if p is None:
        return []
    name = sx.NAMES[rule]
    if "failed" in p:
        return [f"🧪 {name} on paper: today's result could not be made ({p['failed']})."]
    won = lambda rows: sum(Decimal(x["net"] or 0) > 0 for x in rows)
    count = lambda rows: f"{len(rows)} trade{'s' if len(rows) != 1 else ''}, {won(rows)} won"
    rows, why = p["trades"], list(p["not_bought"].values())
    lines = [f"🧪 {name} on paper (no real money): " + (f"{count(rows)}, {money(Decimal(p['net']))}." if rows else "no trades today.")]
    lines += [f"• {x['what']}, {x['lots']} lot{'s' if x['lots'] != 1 else ''}{' (class 2)' if 'class' in x else ''}: "
              f"{money(Decimal(x['net'] or 0))}." for x in rows]
    skipped = [f"{why.count(w)} {w}" for w in (sx.TOO_DEAR, sx.TURNED) if w in why]
    if skipped:                               # (NonExpiry_Both leaves none out for these reasons: they are its class 2)
        lines.append(f"Calls it left out: {', '.join(skipped)}.")
    # A day of Start_I_Sensex_NonExpiry that still left out options over 250 (30 Dec 2026) is not counted with the others.
    same = lambda x, r: "trades" in x and x.get("rule") == r and (r != sx.NON_EXPIRY or x.get("any_price", False))
    both = lambda e: all(same(e.get(k, {}), r) for k, r in ((key, rule), (beside, its_rule)))
    before = [e for e in earlier if both(e)]
    if before and both(res):
        days = [*before, res]
        nets, usual = ([Decimal(e[k]["net"]) for e in days] for k in (key, beside))
        lines.append(f"Since {min(date.fromisoformat(e['day']) for e in before):%d %b} ({len(days)} days): "
                     f"{count([x for e in days for x in e[key]['trades']])}, {money(sum(nets, Decimal(0)))}, without its "
                     f"best day {money(sum(nets, Decimal(0)) - max(nets))}. {its_name}'s rules on the same days: "
                     f"{money(sum(usual, Decimal(0)))}.")
    if rule == sx.NON_EXPIRY_BOTH:
        second = [x for e in (*earlier, res) if e.get(key, {}).get("rule") == rule for x in e[key].get("trades", ()) if "class" in x]
        lines.append(f"Class 2 so far: {len(second)} of {JUDGE_CLASS_2} buys, {won(second)} won, "
                     f"{money(sum((Decimal(x['net'] or 0) for x in second), Decimal(0)))}.")
    if p["trouble"]:
        lines.append(f"⚠️ This paper run had {len(p['trouble'])} errors: treat its numbers with care.")
    return lines


def beside_lines(res: dict, earlier: list, key: str = "beside") -> list:
    """A strategy on paper beside the real one, both at the replay's prices: the day, and since the two run together
    with each one's worst day. key: "beside" (BESIDE) or "old_lock" (the real one's own rules with the lock before)."""
    p = res.get(key)
    if p is None:
        return []
    name, real = NAMES[p["strategy"]], NAMES[res["strategy"]]
    if "failed" in p:
        return [f"🧪 {name} on paper: today's result could not be made ({p['failed']})."]
    both = lambda rs: ([Decimal(r[key]["net"]) for r in rs], [Decimal(r["replay_net"]) for r in rs])
    text = lambda how, rs: "{} {}, {} {}".format(*(x for n, v in zip((name, real), both(rs)) for x in (n, money(how(v)))))
    rows = p["trades"]
    lots = f" (lots {', '.join(str(x['lots']) for x in rows)})" if rows else ""
    nifty = "NIFTY " if all(x["what"].startswith("NIFTY") for x in rows) else ""     # (SENSEX trades by the same rules)
    lines = [f"🧪 {name} on paper (no real money): {len(rows)} {nifty}trade{'s' if len(rows) != 1 else ''}{lots}, "
             f"{sum(Decimal(x['net'] or 0) > 0 for x in rows)} won. {text(sum, [res])} at the same prices."]
    before = [e for e in earlier if e["strategy"] == res["strategy"] and "trades" in e.get(key, {})
              and e[key]["strategy"] == p["strategy"]]
    if before:
        every = [*before, res]
        lines.append(f"Since {min(date.fromisoformat(e['day']) for e in before):%d %b} ({len(every)} days): "
                     f"{text(sum, every)}. Worst day: {text(min, every)}.")
    if p["trouble"]:
        lines.append(f"⚠️ {name}'s paper run had {len(p['trouble'])} errors: treat its numbers with care.")
    return lines


LEFT_OUT = {"ran": "NIFTY had already run {run:.0f} points", "money": "not enough money", "offers": "too few units on offer"}


def extra_lines(res: dict, earlier: list) -> list:
    """The paper extra lot of the day and since the trial began, for the evening's message."""
    x = res.get("extra")
    if x is None:
        return []
    if x.get("failed"):
        return [f"🧪 Extra lot on paper: today's result could not be made ({x['failed'].partition(':')[0]})."]
    ended = lambda rows: [r for r in rows if r["added"] and r["net"] is not None]
    text = lambda rows: (f"{len(rows)} trade{'s' if len(rows) != 1 else ''}, {sum(Decimal(r['net']) > 0 for r in rows)} won, "
                         f"{money(sum((Decimal(r['net']) for r in rows), Decimal(0)))}.")
    rows = x["trades"]
    lines = [f"🧪 Extra lot on paper (no real money): {text(ended(rows))}" if ended(rows) else
             f"🧪 Extra lot on paper: not used today ({len(rows)} NIFTY trade{'s' if len(rows) != 1 else ''})."]
    for r in rows:
        name = f"• {r['what']}, on top of {r['normal_lots']} lot{'s' if r['normal_lots'] != 1 else ''}"
        if r["added"]:
            lines.append(f"{name}: " + ("still open." if r["net"] is None else f"{money(Decimal(r['net']))}."))
        elif r["why"] in LEFT_OUT:
            lines.append(f"{name}: left out, {LEFT_OUT[r['why']].format(run=Decimal(r['run'] or 0))}.")
    before = [e for e in earlier if "trades" in e.get("extra", {}) and not e["extra"].get("failed")]
    if before:
        since = min(date.fromisoformat(e["day"]) for e in before)
        lines.append(f"Extra lot since {since:%d %b}: {text(ended([r for e in before for r in e['extra']['trades']] + rows))}")
    return lines


def like_for_like(results: list) -> dict:
    """What buying and selling cost against the replay's prices, on trades that both sides sold at the same time."""
    rows = [x for res in results for x in res["rows"] if x.get("same_exit")]
    lots = sum(x["real"]["lots"] for x in rows)
    buy, sell = (sum((Decimal(x[k]) for x in rows), Decimal(0)) for k in ("buy_gap", "sell_gap"))
    return {"trades": len(rows), "lots": lots, "buy": buy, "sell": sell}


def message(res: dict, earlier: list) -> str:
    """The day in a few plain lines."""
    day = date.fromisoformat(res["day"])
    real, rep = ([x for x in res["rows"] if x[k]] for k in ("real", "replay"))
    lines = [f"📐 {day:%d %b}, real against a replay of the same calls",
             f"Real {money(Decimal(res['real_net']))} on {len(real)} trade{'s' if len(real) != 1 else ''}, replay "
             f"{money(Decimal(res['replay_net']))} on {len(rep)}."]
    costs = lambda c: (f"bought {money(abs(c['buy']))} {'worse' if c['buy'] < 0 else 'better'} and sold "
                       f"{money(abs(c['sell']))} {'worse' if c['sell'] < 0 else 'better'} than the replay's prices "
                       f"({money((c['buy'] + c['sell']) / c['lots'])} a lot)")
    same = like_for_like([res])
    if same["trades"]:
        lines.append(f"{same['trades']} went the same way: {costs(same)}.")
    took = [x["real"]["sale"]["took_ms"] / 1000 for x in real if (x["real"].get("sale") or {}).get("took_ms")]
    if took:
        lines.append(f"Our sales took {sum(took) / len(took):.1f} s on average, the slowest {max(took):.1f} s.")
    for x in res["rows"]:
        if x["real"] and x["replay"] and not x.get("same_exit"):
            lines.append(f"• {x['real']['what']}: sold at another time. Real {money(Decimal(x['real']['net'] or 0))}, "
                         f"replay {money(Decimal(x['replay']['net'] or 0))}.")
        elif not (x["real"] and x["replay"]):
            side = x["real"] or x["replay"]
            lines.append(f"• {side['what']}: only {'real' if x['real'] else 'in the replay'}, "
                         f"{money(Decimal(side['net'] or 0))} ({x['why'].partition(': ')[2].replace('_', ' ')}).")
    if earlier:
        every = like_for_like([*earlier, res])
        since = min(date.fromisoformat(e["day"]) for e in earlier)
        if every["trades"]:
            lines.append(f"Since {since:%d %b}: {every['trades']} like-for-like trades, {costs(every)}.")
    if res["trouble"]:
        lines.append(f"⚠️ The replay had {len(res['trouble'])} errors: treat its numbers with care.")
    return "\n".join(lines + beside_lines(res, earlier, "old_lock") + beside_lines(res, earlier) + paper_lines(res, earlier)
                     + non_expiry_lines(res, earlier) + extra_lines(res, earlier))


# =============================================================================== running
def results() -> list:
    found = []
    for path in sorted(OUT.glob("20??-??-??.json")):
        with contextlib.suppress(ValueError, OSError):
            found.append(json.loads(path.read_text(encoding="utf-8")))
    return found


def check_day(d: Day, folder: Path) -> dict:
    began = _time.monotonic()
    extra = ExtraLots() if d.strategy in EXTRA_OF and d.day >= EXTRA_FROM else None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        res = compare(d, asyncio.run(replay(d, folder, Path(tmp), extra=extra)))
    other = BESIDE.get(d.strategy)
    if other:                                 # it trades the same calls on paper
        res["beside"] = beside_run(dataclasses.replace(d, strategy=other), folder, other)
        now = day_rules(d)                    # ... and so does the strategy with the lock it had before 30 Dec 2026
        if now.close_t1 is not None or now.keep_t1 is not None or now.nifty_protect_at != now.protect_at:
            res["old_lock"] = beside_run(dataclasses.replace(d, close_t1=False, keep_t1=False, lock_at=USUAL_LOCK_AT), folder,
                                         d.strategy + OLD_LOCK)
    if extra is not None:
        res["extra"] = extra.result()
    rules = day_rules(d).for_day(d.day)
    if "SENSEX" in rules.paper_only or rules.sensex_second:       # (on every day, beside the real trades too)
        res["paper"], res["shadow"] = (sensex_run(d, folder, name) for name in (sx.MAIN, sx.SHADOW))
        if not sensex_expires(folder, d.day):
            for name in (sx.NON_EXPIRY, sx.NON_EXPIRY_30, sx.NON_EXPIRY_BOTH):
                res[name] = sensex_run(d, folder, name)
    res["seconds"] = round(_time.monotonic() - began)
    save(res)
    return res


def beside_run(d: Day, folder: Path, name: str) -> dict:
    """The day's calls on paper with the real strategy's cash, under this name (NAMES)."""
    try:                                      # (a failure here never costs the day its real comparison)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            res = paper_result(asyncio.run(replay(d, folder, Path(tmp))))
    except Exception as exc:                  # noqa: BLE001
        print(f"{d.day}: the paper run of {NAMES[name]} failed: {type(exc).__name__}: {exc}", flush=True)
        res = {"failed": type(exc).__name__}
    return {**res, "strategy": name}


def sensex_expires(folder: Path, day: date) -> bool:
    """Does a SENSEX option expire this day, by the recorder's own list?"""
    return any(r["underlying"] == "SENSEX" and r["type"] in ("CE", "PE") and r["expiry"] == day.isoformat()
               for r in ListedOptions(folder).rows_)


def sensex_run(d: Day, folder: Path, name: str) -> dict:
    """The day's SENSEX calls on paper, by Start_I's rules and this strategy's changes, whatever NIFTY is traded with."""
    try:                                      # (a failure here never costs the day its other results)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            res = paper_result(asyncio.run(replay(dataclasses.replace(d, strategy=SENSEX_GUARDIAN), folder, Path(tmp),
                                                  paper_side=True, sensex=name)))
        if name == sx.NON_EXPIRY:
            res["any_price"] = True           # (so its days before this rule stay apart: _non_expiry)
    except Exception as exc:                  # noqa: BLE001
        print(f"{d.day}: the paper run of {sx.NAMES[name]} failed: {type(exc).__name__}: {exc}", flush=True)
        res = {"failed": type(exc).__name__}
    return {**res, "rule": name}


def save(res: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{res['day']}.json"
    part = path.with_suffix(".tmp")
    part.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    part.replace(path)


def busy(now: datetime) -> bool:
    return market_day(now.date()) and BUSY[0] <= now.time() < BUSY[1]


def run(args, now=tr.now_ist, sleep=_time.sleep) -> int:
    """Every recent real day without a result whose ticks are complete; waits for today's."""
    quiet_priority()
    archive, until, failed = Path(args.ticks), time.fromisoformat(args.wait_until), set()
    while True:
        at = now()
        days = [date.fromisoformat(args.day)] if args.day else [at.date() - timedelta(days=n) for n in range(6, -1, -1)]
        done, waiting = {r["day"] for r in results()}, False
        for day in days:
            if busy(now()):
                print(f"{now():%d %b %H:%M} market hours: not now", flush=True)
                return 0
            if day.isoformat() in done and not args.day or day in failed or not market_day(day):
                continue
            if day == at.date() and at.time() < BUSY[1]:
                continue
            try:
                d = load_day(day)
                if d is None:
                    continue
                if not archive_ready(archive / day.isoformat()):
                    print(f"{at:%d %b %H:%M} {day}: its ticks are not in the archive yet", flush=True)
                    waiting = waiting or day == at.date()
                    continue
                earlier = [r for r in results() if r["day"] < day.isoformat()]
                res = check_day(d, archive / day.isoformat())
                text = message(res, earlier)
                print(text, flush=True)
                if args.notify:
                    res["told"] = tell(text)
                    save(res)
            except Exception as exc:          # noqa: BLE001 - one bad day never stops the others; tried again tomorrow
                failed.add(day)
                print(f"{day}: could not be checked: {type(exc).__name__}: {exc}", flush=True)
        if not waiting or now().time() >= until:
            return 1 if failed else 0
        sleep(600)


def tell(text: str) -> bool:
    """To the Teacher group, once. A failure is only printed."""
    from teacher_userclient import owner_notifier
    notify = owner_notifier()
    if notify is None:
        return False
    try:
        asyncio.run(notify(text))
        return True
    except Exception as exc:                  # noqa: BLE001
        print(f"not sent to the group: {type(exc).__name__}")
        return False


def quiet_priority() -> None:
    """Everything else on this PC goes first."""
    if os.name == "nt":
        import ctypes
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass(ctypes.c_void_p(kernel.GetCurrentProcess()), 0x4000)      # below normal


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("--ticks", required=True, help="the tick recorder's archive (one folder a day)")
    ap.add_argument("--day", help="only this day, again even if it is done")
    ap.add_argument("--notify", action="store_true", help="one short message to the Teacher group")
    ap.add_argument("--wait-until", default="21:00", help="how long to wait for today's ticks")
    args = ap.parse_args(argv)
    if sys.stdout is not None:
        sys.stdout.reconfigure(encoding="utf-8")
        return run(args)
    with open(tr.DATA / "teacher_daycheck.log", "a", encoding="utf-8") as log, contextlib.redirect_stdout(log):
        return run(args)                      # started by the Windows task, without a window


if __name__ == "__main__":
    sys.exit(main())
