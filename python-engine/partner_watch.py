"""[O24-PW 2026-10-24] The partner's trade watch: a companion that only sends messages.

Owner's rule (Oct 24): the watch sends messages and never trades. The
partner follows a message or not. Its first job is cutting the partner's
losses; more profit comes second.

How it runs
  - 09:00 on a trading day: one Telegram message with the partner's Kite
    login button ("Start today's watch"), unless a login is already held.
  - After a login before the close (partner_broker_sync.on_login) the
    partner gets one "watch on" message. Until the 15:40 close, every
    PARTNER_WATCH_POLL_SEC (5 s) the watch reads the partner's order book
    (GET /orders with the partner's own read-only key) and compares it with
    the last read.
  - A restart loses the login (it is kept only in memory). During the
    session the watch then sends one "reconnect" button for each lost login.
  - [O24g] One tick at a time. With PARTNER_WATCH_STREAM_ENABLED, Kite's
    order updates on the websocket (partner_watch_stream) wake a tick at once
    (``wake``, at least WAKE_GAP_SEC apart); the 5 s ticks go on regardless.
    Each message records whether a 5 s tick or a woken one found it
    (``detected_by``), and the day's tick timings are saved for
    partner_watch_report.

[O24c] What is held (``fills_of``, ``trips_from_fills``, ``holdings_of``)
  - Each fill from Zerodha's trade book (GET /trades, read when a fill is
    new), one round trip per exchange, option and product. The part of an
    order the trade book has not shown yet counts as one fill at the order's
    last update.
  - A position carried in from yesterday starts at its overnight quantity;
    today's fills move it from there.
  - Zerodha's positions (GET /portfolio/positions: after a new fill, every
    30 s, and on each tick while they differ) confirm the count. When the
    two differ for longer than a fill can lag (POSITIONS_LAG), the messages
    use Zerodha's number and say so. With no positions read, they say the
    count comes from the orders.

[O24c] What protects it (``cover_of``): FULL / PARTIAL / ABSENT / UNKNOWN
  - Only stops of the holding's own product count (a stop of another
    product would not sell these units). The units they cover are:
    - SL orders waiting (TRIGGER PENDING, or a modify in flight);
    - active GTT stop legs.
  - A stop that fired and has not filled is "exiting": it has its own alarm.
  - GTTs are read only when the SL orders do not cover everything, and
    reused for 20 s.
  - An unreadable GTT list makes the state UNKNOWN: nothing is said, and the
    list is read again on the next tick.

What it sends (live, loss first)
  PLAN      right after a buy fills: the stop that the system's own readings
            give, the loss if it sells there (with charges, against the day's
            cash) and the target zone. [N06c] No facts line any more (the swing,
            the run, the trend; the check keeps them). Also, when they apply: a
            buy much bigger than usual, a buy within 30 minutes of a losing exit
            (each one line, with the partner's record when supported), a bigger
            size after that loss, and from the 5th trade the day's trades and
            charges. [O24d] Its last line starts from the stops already in place
            (``stop_advice``).
  ADDED     a new buy order on a trade already open: the new size and
            average, and the loss at the plan stop now and before.
  NO_STOP   120 s after the buy with nothing protecting it.
  BROKEN    [N06c] the price is read under the plan stop after being read over it, and no stop of the partner's
            own rests at or above the plan stop (that one sells by itself; UNFILLED tells it if it does not).
            Once a trade, from 120 s after the buy (before that NO_STOP and the PLAN say it). What selling all now
            gives against the bids, and half when two lots or more are held: choices, never an order.
  PARTIAL   stops cover only part of what is held, for 20 s, 120 s after
            the buy (a stop of another product is named).
  REMOVED   units that were covered are not any more, for 20 s: a stop
            cancelled, a GTT gone, or a stop that sold only part.
  UNFILLED  a stop that fired and still has not sold after 10 s: the
            trigger, the limit, the bid, and what selling at the bid gives.
  LOWERED   a resting stop moved down (modified, or replaced by a lower
            one): the result if it is hit, then and before ([O24e] for the
            units that stop sells, the rest said apart). Told the first
            time in a trade, and after that only when the move puts the stop
            under the plan's stop or gives up a stop that was guarding the
            buy price. Oct 23 had 20 moves down, 7 of them on one trade; every
            move is still in the evening review.
  REFUSED   Zerodha refused an order: why, in plain words
            (partner_insights.refusal_plain), and whether the trade is still
            open.
  EXCESS    [O24e] sell orders (SL, limit, GTT; an OCO once) that together
            would sell more than is held, for 20 s: the extra is a short sale.
  ORPHAN    [O24e] sell orders still waiting on an option no longer held.
            [O24f] "You hold none" only when Zerodha's positions show it;
            when they cannot be read, the order may protect a holding not
            seen (one from an earlier day), so it is "keep it if you hold it".
  PRODUCT   [O24f] sell orders of a product not held, on an option held as
            another (an MIS sell on NRML units opens an MIS short).
  CLOSE     15:20 with an option still held: what the close does to it.
  DAY       [O26] each time the day's loss passes another DAY_STEP (10%) of
            the day's cash (``day_so_far``): today's closed trades after
            charges, the wins and losses, the trades bought within 30 minutes
            of a losing exit and what they made, what is still open, and the
            check to send before the next buy. Once a step a day; built from
            the latest read, so a day back above the step (or past the next,
            whose own message tells it) is not sent. Without the day's cash
            it is never sent (no step is invented). Oct 26: 21 buys in under
            three hours, about 30% of the day's cash lost, and nothing about
            the day as a whole was said.
  LOTS      [LP01] a buy left more than 2 lots held, all options together
            (partner_lot_promise): "BROKEN PROMISE" and a crying sticker, and
            the owner is told; back at 2 or less only the owner is told.
            PARTNER_WATCH_LOT_PROMISE_ENABLED in the environment switches it.
  BLIND     [O24f] a read the watch needs has failed for a while: the orders
            (60 s), the positions while the overnight list is unknown
            (120 s), the GTTs while a holding's protection is unknown
            (120 s). BACK when that read works again.
  [N06c 2026-11-04] No "Quiet today" button any more (owner: an accidental tap would silence the watch; the
  partner can mute the chat in Telegram). A tap on one in an old message changes nothing (``handle_button``).

[O26] Every trade is stored when it changes (``partner_watch_trips``): its
fills and result after charges, and what a check would have warned about at
its buy. partner_watch_report lists the day's trades from it (exact during
the day); partner_watch_score scores the warnings on later days. [O26d] What
was known at the buy (the run, the usual share, the day's cash, the trade
closed last before it) is kept apart from the opening order's fills, which
are written again as they grow, so a first partial fill does not fix its
size.

[O24g] Every stop moved down in one read (SL orders modified, GTTs
modified, a stop replaced) is one LOWERED message, judged together
(``moves_reason``): none is dropped because another was looked at first. A
claim of no stop (NO_STOP, PARTIAL, REMOVED), or a sell-order claim that
counts a GTT (EXCESS, ORPHAN, PRODUCT), is made only from a GTT list read in
that tick, the first time it is due: the list is otherwise reused for 20 s
(60 s for the sell-order check), and a GTT placed or deleted since was not in
it.

[O24f] A stop replaced (``_track_stops``): stops taken away and stops placed
are kept for REPLACE_WINDOW (120 s), whether seen in one read or several,
in either order. One taken away and one placed lower is that stop moved, for
the units both sell; several are told as one change, never paired; a stop
taken away with nothing placed is not a move (REMOVED or PARTIAL tell it);
a GTT modified down (same id) is a move. "Placed" means new to every stop
the holding had, not new to what ``cover_of`` needed to read. One option
held as MIS and NRML is two holdings, named with the product; units Zerodha
shows in a product the orders did not buy look converted, and say so.

[O24c] Every level in a message is checked against the price read just
before it (``level_state``). Kite refuses an SL sell whose trigger is at or
above the last price, so:
  - a plan stop the price is already under is said as that, with what
    selling at the bid would give, never as a stop to place;
  - a target already passed is said as passed;
  - a level that could not be checked says when it was set.
[O24d] Only a fresh price checks a level: our read within QUOTE_FRESH (15 s)
and the exchange's last quote update within QUOTE_MAX_AGE (15 s, [O24e])
before we received it (else STALE). [O25M] Both clocks must say their zone
and the exchange's may be at most QUOTE_CLOCK_SKEW after our receipt; a
missing, unreadable or later one is UNVERIFIED (unknown, not old) and checks
nothing either (``quote_freshness``). The same rule decides which quotes a
plan uses (the option's mid, the future's price), whether or not the price
was given. A level not checked is an earlier
reference to check first, never "place an SL now". What selling now gives
is priced against the bids' sizes: a best bid for fewer units than are held
is not the price of all of them.

[O24d] The stop advice (``stop_advice``) starts from what already protects
the units: a stop at or above the plan stop is enough (no second SL); a lower
one is compared with the plan stop (not called worse: [O24e] a tighter stop
is not a better one until scored); a part covered gets an SL for the rest
only; an unreadable GTT list says "if you have no stop yet". [O24e] Without
a plan stop (no market data, a swing as big as the price) the stop line
still starts from the stops in place (``_no_level_line``).

[O24d] The outbox (``partner_watch_messages``)
  - The tick finds what to say and stores it with its key and context; the
    text is built when it is sent, from the latest book read (``View``). A
    message no longer true then (the trade closed, a stop is back, the size
    changed) is "superseded" and not sent; with no fresh read it waits.
  - Keys name the trade (``_episode``: its opening buy's order id, or the
    carried position, with the day) and the incident (the size, or the
    stops lost): a later trade in the same option is warned too, a repeat
    within one incident is not. What covered each trade is kept in
    partner_watch_state, so a restart still knows it.
  - [O24e] A message is sent only if the view it was built from is still
    the latest after the build (and after its row is marked): building
    awaits prices and the database, and a newer read is built from again.
  - [O24e] A plan version and the message it owes (PLAN, ADDED) are written
    in one transaction, so a failed write leaves neither and is retried.
  - One sender (``_drain``), the most urgent first (PRIORITY). Telegram's
    own answer is kept. A message that provably did not leave (no
    connection, the rate limit, a Telegram 5xx) is sent again RETRY_GAP
    later, rebuilt, within LIFETIME_SEC and MAX_ATTEMPTS; this survives a
    restart, because the outbox is in the database. A timeout after the
    request left may have arrived, so it is not repeated.
  - [O25M] A CHECK reply's prices are current for QUOTE_FRESH after they
    were read (``valid_until``, kept with its request and the option and
    expiry worked out). Past that it is not sent: it is worked out again
    for the same option and expiry (once), else a note to ask again.
  - The broker's event time, the detection time and Telegram's
    acknowledgement time are stored for each message.

[O24c] Timing
  - The tick reads the book and finds the protection alarms first. [O24d]
    Its reads and waits share TICK_BUDGET_SEC: each read is bounded by
    READ_TIMEOUT_SEC and by what is left; an optional read (the trade book,
    positions, GTTs, cash) with under MIN_READ_SEC left waits for the next
    tick, keeping the last one. Sending goes beside the tick.
  - The plan's market reads (candles, quotes) run beside the tick within
    PLAN_DEADLINE_SEC; the tick waits at most PLAN_INLINE_SEC for them.
  - A plan that cannot be computed in time says only the premium at risk.

[O24c] Plans (``partner_watch_plan_versions``)
  - A trade's first plan is kept as it was computed (version 1).
  - Each later version (a new buy order, more fills, a partial sale) has its
    reason, quantity and average.
  - A restart loads the plan instead of computing it again.
  - [O24d] The quantity and average are what is held (Zerodha's count when
    it differs from the orders'); bought and sold are the orders'. Every
    message about a position uses that one count, and says what was bought
    (and sold) apart from what is held.

The plan, computed once per buy (``build_plan``, pure)
  - Stop: the futures level where the trade is wrong, as the F&O engine
    sets it (fno_engine_mom). That is the tighter of:
    - the opposite opening-range edge, once the 09:15-09:45 range is
      complete and on the losing side;
    - 1.5 x ATR(14) of 5-minute futures bars.
    It is priced into the option with Black-76 at the option's own implied
    volatility (fno_chain's time to expiry).
  - When that stop is inside the option's normal 5-minute swing W (the
    median 5-minute high-low of the 30 minutes before the buy), normal moves
    would take it out. The stop is then P - W, and the message says so.
    [N10] W needs three complete 5-minute windows; before that (the first
    15 minutes after the open) there is no W and the futures stop stands.
  - Loss at the stop: (P - stop) x qty plus the round trip's charges
    (partner_coach.round_trip_costs), as a share of the day's cash: a fact,
    not a limit. [O24-SZ] The partner sizes as they choose, so the message
    warns only when the money in this buy is much more than they usually put
    in (partner_insights.usual_size over partner_coach.size_history: 1.5 x
    the median share of their last 20 trades, once there are 5). The usual
    is their habit, not a safe size.
  - Target zone: the future at 1.8 R (FNO_TARGET_R), priced the same way.
  - Without market data the plan says only what is known: the premium at
    risk, and "place a stop". It never invents a level.
Market data: the partner's own key when it has it (the paid plan; tried once
a day), else the owner's quotes (management lane) and candles.

Shadow (recorded, not sent)
  - Every 15 s each holding's quote goes into ``partner_watch_looks``, with
    the front future:
    - bid and ask, with their quantities, and the LTP;
    - the exchange's quote and last-trade times, and our receipt time.
  - The judgment messages (protect at a gain, trail, idea broken, target,
    trend, no progress) are scored on recorded days before any of them is
    switched on (owner rule: freeze, then score).

[N06 2026-11-04] The Sentinel's own way of trading, as advice (partner_sentinel; PARTNER_SENTINEL_ADVICE_ENABLED)
  - PLAN and a check say the size the Sentinel's rule gives the buy (at most FNO_MAX_RISK_PCT, 2%, of the day's
    cash lost at the plan stop); after a loss its rule (one lot at most); on an oversized or after-loss buy the
    partner's own record, only while partner_watch_score's frozen verdict SUPPORTS that warning. A check leaves out
    the chased-spike warning while that verdict says NOT_SUPPORTED, and says what the Sentinel holds now.
  - ADDED under the first buy says the Sentinel adds only to a trade up a full stop; DAY says its after-loss rule.
  - The watch-on message carries the partner's records and today's expiries.
  - SENTINEL / SENTINEL_EXIT: the Sentinel's own main trades (the F&O paper main book; the expiry book's E03.2
    main ticket), each buy while 5 minutes fresh, each sale once its buy was sent; fixed texts, never muted.
  Owner's order (Nov 4): "they follow the trades of the sentinel"; still "only advice". Each says it is paper, can
  lose, and its record.

[N07] After material booked profit, compare held and proposed plan losses with
the partner's profit floor. The latest completed futures bars and a current
trade distinguish support, pressure and uncertainty for the relevant option.

Never: an order, a change or a cancellation (partner_broker_sync's read-only
allowlist), or a prediction. [N06] The only buy ideas are the Sentinel's own paper trades, told as they happen.
"""
from __future__ import annotations

import asyncio
import json
import math
import re
import sqlite3
import statistics
import time as _time
from dataclasses import asdict, dataclass, field, replace
from datetime import date, datetime, timedelta
from types import SimpleNamespace
from typing import Awaitable, Callable, Optional

import aiosqlite
import pandas as pd
import pytz
import structlog

import background_tasks
import partner_broker_sync as zerodha
import partner_lot_promise as lot_promise
import partner_pnl_levels as pnl_levels
import partner_profit_protection as profit_protection
from config import settings

logger = structlog.get_logger()
IST = pytz.timezone("Asia/Kolkata")

OPEN_MIN = 9 * 60 + 15
NO_STOP_AFTER = timedelta(seconds=120)
COVER_GRACE = timedelta(seconds=20)        # a loss of cover is told once it has lasted this long (room to replace)
UNFILLED_AFTER = timedelta(seconds=10)     # a fired stop still unsold this long is told
PLAN_STALE = timedelta(minutes=5)          # a buy older than this when first seen (a restart) gets no PLAN message
LOOK_EVERY = timedelta(seconds=15)
QUOTE_FRESH = timedelta(seconds=15)        # a quote this recent checks a level without a new read
# [O24e] An exchange quote this much older than its receipt checks no level. The same 15 s as our own read: the
# partner's index options are quoted many times a second, so a quote unchanged this long is either a stalled feed
# or a contract too thin to place a level against. partner_watch_looks keeps both clocks to check it on live days.
QUOTE_MAX_AGE = timedelta(seconds=15)
# [O25M] How far the exchange's quote time may be after our receipt (the two clocks differ a little) before it is
# not believed. Production's Kite quotes of Oct 21-22 (69,480 NIFTY/SENSEX options and futures): never missing, never
# more than 0.5 s after receipt; receipt 1.1 s after it at the median, 2.3 s at the 99th percentile.
QUOTE_CLOCK_SKEW = timedelta(seconds=5)
POSITIONS_EVERY = timedelta(seconds=30)
POSITIONS_LAG = timedelta(seconds=10)      # a fill this recent may not be in Zerodha's positions yet
POSITIONS_MAX_AGE = timedelta(minutes=2)   # an older positions read (later reads failed) confirms nothing
GTT_EVERY = timedelta(seconds=20)
GTT_REFRESH = timedelta(seconds=60)        # [O24e] the GTT list for the exit-size check
REPLACE_WINDOW = timedelta(seconds=120)    # [O24f] a stop taken away and one placed this close together: a replacement
# [O24f] How long a read may fail before the partner is told the watch cannot see it.
BLIND_AFTER = {"orders": timedelta(seconds=60), "positions": timedelta(seconds=120), "gtts": timedelta(seconds=120)}
READ_TIMEOUT_SEC = 4.0                     # one read of the partner's book
MIN_READ_SEC = 0.5                         # an optional read with less of the tick's budget left waits a tick
QUOTE_TIMEOUT_SEC = 3.0
PLAN_DEADLINE_SEC = 25.0                   # the plan's market reads
PLAN_INLINE_SEC = 1.5                      # how long a tick waits for a plan before going on
PLAN_TRIES = 3                             # a plan that failed (not timed out: that is the premium plan) is retried
TICK_BUDGET_SEC = 4.0                      # the tick's reads and waits together (the cadence is 5 s)
DELIVERY_INLINE_SEC = 1.5                  # how long a tick (or a login) waits for its messages to go
VIEW_FRESH = timedelta(seconds=15)         # a message is built only from a book read this recent
CASH_TRIES = 3
CASH_REFRESH = timedelta(minutes=5)        # [O29] the day's cash is read again this often (money added during the day)
REFUSED_FIRST_READ = timedelta(minutes=5)  # [O29] a refusal the first read finds is told when this recent
BUILD_TRIES = 3                            # [O24e] builds of one message while newer book reads keep arriving
WAKE_GAP_SEC = 1.0                         # [O24g] ticks woken by the stream are at least this far apart
TICK_STATS_EVERY = timedelta(seconds=60)   # [O24g] the tick timings are saved this often (partner_watch_report)
TICK_SAMPLES = 6000                        # [O24g] timings kept per process and day (8 h of 5 s ticks)
CLOSE_WARN_MIN = 15 * 60 + 20
SWING_LOOKBACK_MIN = 30
SWING_WINDOW_MIN = 5
# [N10] A median needs at least three windows. Nov 9 09:27: two windows after the open (its first 5-minute fall
# among them) put a NIFTY 24750 CE's plan stop at ₹138.15, under the futures stop's ₹190.40.
SWING_MIN_WINDOWS = 3
RUN_LOOKBACK_MIN = 15
COUNT_FROM_TRADE = 5
# [O26] The day so far (DAY) is told each time the day's loss passes another step of this share of the day's cash.
# A fixed share of the partner's own cash, so it scales with what they trade; not fitted to any day's numbers.
DAY_STEP = 0.10
PROFIT_MARKET_TIMEOUT = 1.0
FUTURE_BARS_DAYS = 21                      # as the F&O engine (fno_orchestrator.RVOL_FETCH_CALENDAR_DAYS)
TICK = 0.05
# [N06] SENTINEL / SENTINEL_EXIT: the Sentinel's own main trades as advice (partner_sentinel), fixed texts.
ALWAYS_SENT = ("WATCH_ON", "PROMPT", "RECONNECT", "BLIND", "BACK", "CHECK", "SENTINEL", "SENTINEL_EXIT",
               # [N09] fixed texts: the morning plan, the partner's own rule, a range break, the full plan on request
               "GAMEPLAN", "RULE", "BREAK", "MORE", "GOOD",
               # [LP01] a buy that took them over the promised lots: what happened, true whenever it is read
               "LOTS")
GUARD_TOLERANCE = 0.005                    # a stop within 0.5% under the buy price still guards it
QUIET_PREFIX = "watch"
# Kite states in which an SL order still waits to protect (a modify in flight included).
WAITING = ("TRIGGER PENDING", "MODIFY PENDING", "MODIFY VALIDATION PENDING", "VALIDATION PENDING", "OPEN PENDING",
           "PUT ORDER REQ RECEIVED", "AMO REQ RECEIVED")
COVERED = ("FULL", "PARTIAL")
# How long a message is still worth sending again after a failed send (seconds).
LIFETIME_SEC = {"PLAN": 180, "ADDED": 180, "NO_STOP": 900, "PARTIAL": 900, "REMOVED": 900, "UNFILLED": 120,
                "LOWERED": 120, "REFUSED": 300, "BROKEN": 120, "CLOSE": 1200, "WATCH_ON": 600, "PROMPT": 1800, "RECONNECT": 1800,
                "EXCESS": 900, "ORPHAN": 900, "PRODUCT": 900, "BLIND": 600, "BACK": 300, "CHECK": 120, "DAY": 600,
                "SENTINEL": 120, "SENTINEL_EXIT": 900,
                "GAMEPLAN": 1800, "RULE": 300, "STREAK": 180, "BREAK": 180, "MORE": 120, "GOOD": 300,
                "LEVEL": 120, "HOLD": 300, "PAUSE": 120, "LOCK": 60, "LOTS": 300}
MAX_ATTEMPTS = 4
RETRY_GAP = timedelta(seconds=10)
# [O24d] The outbox sends the most urgent first.
PRIORITY = {"UNFILLED": 0, "BROKEN": 1, "REMOVED": 1, "LOWERED": 1, "REFUSED": 1, "EXCESS": 1, "ORPHAN": 1, "PRODUCT": 1,
            "BLIND": 1, "CHECK": 1, "NO_STOP": 2, "PARTIAL": 2, "DAY": 2, "ADDED": 3,
            "PLAN": 3, "CLOSE": 4, "BACK": 4, "WATCH_ON": 5, "PROMPT": 5, "RECONNECT": 5, "SENTINEL": 2,
            "SENTINEL_EXIT": 2, "MORE": 1, "RULE": 2, "STREAK": 2, "BREAK": 2, "GAMEPLAN": 4, "GOOD": 4,
            "LEVEL": 1, "HOLD": 2, "PAUSE": 1, "LOCK": 1, "LOTS": 1}
SENT, DONE, RETRY, MUTED, WAIT, LATER = "SENT", "DONE", "RETRY", "MUTED", "WAIT", "LATER"
QUEUED = "queued"
REFRESHING = "refreshing"                 # [O25M] a CHECK being worked out again: still due until replaced

_DDL = """
CREATE TABLE IF NOT EXISTS partner_watch_messages (
  message_key TEXT PRIMARY KEY,
  session_date TEXT NOT NULL,
  kind TEXT NOT NULL,
  exchange TEXT,
  tradingsymbol TEXT,
  position_key TEXT,
  created_at TEXT NOT NULL,
  sent INTEGER NOT NULL DEFAULT 0,
  text TEXT NOT NULL,
  summary TEXT
);
CREATE INDEX IF NOT EXISTS ix_partner_watch_messages_day ON partner_watch_messages(session_date);
CREATE TABLE IF NOT EXISTS partner_watch_plan_versions (
  position_key TEXT NOT NULL,
  version INTEGER NOT NULL,
  session_date TEXT NOT NULL,
  exchange TEXT NOT NULL,
  tradingsymbol TEXT NOT NULL,
  computed_at TEXT NOT NULL,
  reason TEXT NOT NULL,
  qty INTEGER NOT NULL,
  entry REAL NOT NULL,
  bought INTEGER NOT NULL,
  sold INTEGER NOT NULL,
  buy_ids TEXT NOT NULL,
  plan_json TEXT NOT NULL,
  PRIMARY KEY (position_key, version)
);
CREATE INDEX IF NOT EXISTS ix_partner_watch_plan_versions_day
  ON partner_watch_plan_versions(session_date, exchange, tradingsymbol);
CREATE TABLE IF NOT EXISTS partner_watch_looks (
  position_key TEXT NOT NULL,
  at TEXT NOT NULL,
  session_date TEXT NOT NULL,
  bid REAL,
  ask REAL,
  ltp REAL,
  fut REAL,
  PRIMARY KEY (position_key, at)
);
CREATE TABLE IF NOT EXISTS partner_watch_state (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS partner_watch_trips (
  session_date TEXT NOT NULL,
  position_key TEXT NOT NULL,
  exchange TEXT NOT NULL,
  tradingsymbol TEXT NOT NULL,
  product TEXT NOT NULL,
  first_at TEXT NOT NULL,
  closed_at TEXT,
  bought INTEGER NOT NULL,
  sold INTEGER NOT NULL,
  entry REAL,
  exit REAL,
  realised REAL,
  orders INTEGER NOT NULL,
  exact INTEGER NOT NULL,
  carried INTEGER NOT NULL,
  run_pct REAL,
  prior_exit TEXT,
  usual REAL,
  cash REAL,
  opening_order TEXT,
  opening_qty INTEGER,
  opening_value REAL,
  opening_final INTEGER,
  opening_exact INTEGER,
  paid_share REAL,
  updated_at TEXT NOT NULL,
  PRIMARY KEY (session_date, position_key)
);
"""
# [O24c] Added in place to tables written by O24.
_ADDED_COLS = {
    "partner_watch_messages": (("attempts", "INTEGER NOT NULL DEFAULT 0"), ("outcome", "TEXT"), ("error", "TEXT"),
                               ("event_at", "TEXT"), ("detected_at", "TEXT"), ("last_attempt_at", "TEXT"),
                               ("sent_at", "TEXT"), ("message_id", "INTEGER"),
                               # [O24d] the outbox: what to build the text from, the trade, the order
                               ("context", "TEXT"), ("episode", "TEXT"), ("priority", "INTEGER NOT NULL DEFAULT 5"),
                               # [O24g] poll (the 5 s tick) | stream (a tick the order stream woke)
                               ("detected_by", "TEXT")),
    "partner_watch_looks": (("bid_qty", "INTEGER"), ("ask_qty", "INTEGER"), ("quote_at", "TEXT"),
                            ("trade_at", "TEXT"), ("received_at", "TEXT"),
                            # [N05-P3] the future's own clocks: its LTP can be minutes old on a fresh quote
                            # (Nov 2, SENSEX: the same price in 65% of consecutive looks)
                            ("fut_quote_at", "TEXT"), ("fut_trade_at", "TEXT")),
    # [O26d] a Dev table made by O26b, before the opening order's fills and the evidence were stored apart
    "partner_watch_trips": (("prior_exit", "TEXT"), ("cash", "REAL"), ("opening_order", "TEXT"),
                            ("opening_qty", "INTEGER"), ("opening_value", "REAL"), ("opening_final", "INTEGER"),
                            ("opening_exact", "INTEGER")),
}


def enabled() -> bool:
    from partner_bot import partner_enabled
    return bool(settings.PARTNER_WATCH_ENABLED and settings.PARTNER_ZERODHA_SYNC_ENABLED and zerodha.configured()
                and partner_enabled())


_ready: set = set()      # databases whose watch tables exist (the tick runs every 5 s)


async def init_partner_watch_db(db_path: str) -> None:
    if db_path in _ready:
        return
    async with aiosqlite.connect(db_path) as db:
        await db.executescript(_DDL)
        for table, cols in _ADDED_COLS.items():
            have = {row[1] for row in await (await db.execute(f"PRAGMA table_info({table})")).fetchall()}
            for name, kind in cols:
                if name not in have:
                    await db.execute(f"ALTER TABLE {table} ADD COLUMN {name} {kind}")
        await db.execute("CREATE INDEX IF NOT EXISTS ix_partner_watch_messages_outbox "
                         "ON partner_watch_messages(session_date, sent, outcome)")
        await db.commit()
    _ready.add(db_path)


def _dt(value) -> Optional[datetime]:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value))
    except ValueError:
        return None
    return parsed.astimezone(IST) if parsed.tzinfo else IST.localize(parsed)


def _px(value: Optional[float]) -> str:
    from partner_coach import _px as coach_px
    return coach_px(value)


def _amt(value: float) -> str:
    from partner_coach import _amt as coach_amt
    return coach_amt(value)


def _signed(value: float) -> str:
    return f"{'−' if value < 0 else '+'}{_amt(value)}"


def _pct_down(value: float) -> str:
    """[O26] A share in whole percent, rounded down (its size; the words say up or down). A figure shown as 20%
    is then at least 20%, so a warning at a threshold and the number beside it agree: on Oct 26 at 09:38 a
    19.7% run read "up 20%" with no chased-spike warning, two minutes after a 20% one that had it."""
    return f"{math.floor(abs(value) * 100 + 1e-9)}%"


def _hhmm(at: Optional[datetime]) -> str:
    return at.astimezone(IST).strftime("%H:%M") if at else "--:--"


def _hms(at: Optional[datetime]) -> str:
    return at.astimezone(IST).strftime("%H:%M:%S") if at else "--:--:--"


def _name(position) -> str:
    """[O24f] A holding's option, with its product when the option is held as two products."""
    name = _option(position.tradingsymbol)
    return f"{name} {position.product}" if getattr(position, "twin", False) else name


def _option(symbol: str) -> str:
    parsed = zerodha.parse_option_symbol(symbol)
    if parsed is None:
        return symbol
    return f"{parsed['underlying']} {parsed['strike']:g} {parsed['opt_type']}"


def _future_of(symbol: str) -> str:
    """[O24c] How a futures level is named: the plan's levels come from the front future, not the index."""
    parsed = zerodha.parse_option_symbol(symbol)
    return f"{parsed['underlying']} future" if parsed else "future"


def _floor_tick(value: float) -> float:
    return round(int(value / TICK + 1e-9) * TICK, 2)


def _round_tick(value: float) -> float:
    return round(round(value / TICK) * TICK, 2)


def _closing_orders(holding) -> int:
    """[N04-G] The orders a sale at a stop completes: the trade's buy orders and that one sale (at least 2)."""
    trip = holding if isinstance(holding, Trip) else getattr(holding, "trip", None)
    buys = len(trip.buys) if trip is not None and trip.buys else (trip.buy_orders if trip is not None else 1)
    return max(int(buys) + 1, 2)


def _result_for(holding, price: float, qty: int) -> float:
    """The result after charges if ``qty`` of the holding sold at ``price`` (``holding``: a Trip or a Holding).
    [N04-G] Charged for every buy order of the trade (Nov 2: an added buy was left out, ₹23.60)."""
    from partner_coach import round_trip_costs
    return round((price - holding.entry) * qty - round_trip_costs(holding.entry, price, qty, holding.exchange,
                                                                  orders=_closing_orders(holding)), 2)


def _result_at(holding, price: float) -> float:
    """The trade's result after charges if all of it sold at ``price``."""
    return _result_for(holding, price, holding.open_qty)


# ---------------------------------------------------------------------------
# what is held (pure)
# ---------------------------------------------------------------------------

@dataclass
class Fill:
    order_id: str
    exchange: str
    tradingsymbol: str
    product: str
    side: str
    qty: int
    price: float
    at: datetime
    exact: bool         # from Zerodha's trade book; False: the order's unshown part at its last update


@dataclass
class Trip:
    """One round trip on one option and product: from the buy that opened it to the sale that closed it."""
    key: str
    exchange: str
    tradingsymbol: str
    product: str
    first_at: datetime
    bought: int = 0
    sold: int = 0
    buy_value: float = 0.0
    sell_value: float = 0.0
    buy_orders: int = 0
    sell_orders: int = 0
    closed_at: Optional[datetime] = None
    carried: bool = False
    buys: dict = field(default_factory=dict)        # buy order id -> {"qty", "value", "at" (first fill), "exact"}
    sell_ids: list = field(default_factory=list)
    last_fill_at: Optional[datetime] = None
    exact: bool = True                              # every fill from Zerodha's trade book

    @property
    def position_key(self) -> str:
        return self.key

    @property
    def open_qty(self) -> int:
        return max(self.bought - self.sold, 0)

    @property
    def entry(self) -> Optional[float]:
        return self.buy_value / self.bought if self.bought else None

    @property
    def exit(self) -> Optional[float]:
        return self.sell_value / self.sold if self.sold else None

    def charges(self) -> Optional[float]:
        """[O26c] A closed trip's charges: what ``realised`` takes off (every order's brokerage counted)."""
        if self.open_qty or not self.sold or self.entry is None or self.exit is None:
            return None
        from partner_coach import round_trip_costs
        return round_trip_costs(self.entry, self.exit, min(self.bought, self.sold), self.exchange,
                                orders=self.buy_orders + self.sell_orders)

    def realised(self) -> Optional[float]:
        """Net result of a closed trip after charges."""
        charges = self.charges()
        if charges is None:
            return None
        return round((self.exit - self.entry) * min(self.bought, self.sold) - charges, 2)


def _fill_at(row: dict) -> Optional[datetime]:
    return _dt(row.get("updated_at")) or _dt(row.get("placed_at"))


def fills_of(rows: list, trades: Optional[list] = None) -> list:
    """[O24c] Each fill of the day's option orders (``option_orders`` rows),
    oldest first (a buy before a sale in the same second).

    A fill comes from Zerodha's trade book (GET /trades rows) when the book
    has it. The part of an order it has not shown yet is one fill at the
    order's last update, priced so the order's average holds."""
    by_order: dict = {}
    for trade in trades or []:
        by_order.setdefault(str(trade.get("order_id") or ""), []).append(trade)
    fills = []
    for row in rows or []:
        filled = int(row.get("filled_quantity") or 0)
        side = row.get("transaction_type")
        if filled <= 0 or side not in ("BUY", "SELL"):
            continue
        own = []
        for trade in by_order.get(str(row["order_id"]), []):
            qty, price = int(trade.get("quantity") or 0), zerodha._num(trade.get("average_price")) or 0.0
            at = zerodha.kite_time(trade.get("fill_timestamp") or trade.get("exchange_timestamp"))
            if qty > 0 and price > 0 and at is not None:
                own.append((qty, price, at))
        base = {"order_id": str(row["order_id"]), "exchange": row["exchange"], "tradingsymbol": row["tradingsymbol"],
                "product": str(row.get("product") or ""), "side": side}
        for qty, price, at in own:
            fills.append(Fill(**base, qty=qty, price=price, at=at, exact=True))
        rest = filled - sum(q for q, _, _ in own)
        average, at = zerodha._num(row.get("average_price")) or 0.0, _fill_at(row)
        if rest > 0 and average > 0 and at is not None:
            value = average * filled - sum(q * p for q, p, _ in own)
            fills.append(Fill(**base, qty=rest, price=round(value / rest, 4) if value > 0 else average, at=at,
                              exact=False))
    return sorted(fills, key=lambda f: (f.at, 0 if f.side == "BUY" else 1, f.order_id))


def trips_from_fills(fills: list, carried: Optional[list] = None, day: Optional[date] = None) -> list:
    """[O24c] Round trips per exchange, option and product, in fill order.
    ``carried``: positions held from an earlier day (``option_positions``
    rows); each starts at its overnight quantity, at the position's average
    price (Kite gives only that one for the whole position)."""
    trips: list = []
    open_by: dict = {}
    keys: dict = {}
    for item in carried or []:
        qty = int(item.get("overnight_quantity") or 0)
        price = zerodha._num(item.get("average_price")) or 0.0
        if qty <= 0 or price <= 0:
            continue
        key3 = (item["exchange"], item["tradingsymbol"], str(item.get("product") or ""))
        midnight = datetime.combine(day or date.today(), datetime.min.time())
        trip = Trip(key=f"carry:{':'.join(key3)}", exchange=key3[0], tradingsymbol=key3[1], product=key3[2],
                    first_at=IST.localize(midnight + timedelta(minutes=OPEN_MIN)), bought=qty, buy_value=qty * price,
                    buy_orders=1, carried=True)
        trips.append(trip)
        open_by[key3] = trip
    for fill in fills or []:
        key3 = (fill.exchange, fill.tradingsymbol, fill.product)
        trip = open_by.get(key3)
        if fill.side == "BUY":
            if trip is None or not trip.open_qty:
                # The opening buy's order id; a later trip opened by the same order's later fill is "<id>#2".
                keys[fill.order_id] = keys.get(fill.order_id, 0) + 1
                key = fill.order_id if keys[fill.order_id] == 1 else f"{fill.order_id}#{keys[fill.order_id]}"
                trip = Trip(key=key, exchange=fill.exchange, tradingsymbol=fill.tradingsymbol,
                            product=fill.product, first_at=fill.at)
                trips.append(trip)
                open_by[key3] = trip
            trip.bought += fill.qty
            trip.buy_value += fill.qty * fill.price
            if fill.order_id not in trip.buys:
                trip.buys[fill.order_id] = {"qty": 0, "value": 0.0, "at": fill.at, "exact": True}
                trip.buy_orders += 1
            trip.buys[fill.order_id]["qty"] += fill.qty
            trip.buys[fill.order_id]["value"] += fill.qty * fill.price
            trip.buys[fill.order_id]["exact"] = trip.buys[fill.order_id]["exact"] and fill.exact
        elif trip is not None and trip.open_qty:
            take = min(fill.qty, trip.open_qty)
            trip.sold += take
            trip.sell_value += take * fill.price
            if fill.order_id not in trip.sell_ids:
                trip.sell_ids.append(fill.order_id)
                trip.sell_orders += 1
            if not trip.open_qty:
                trip.closed_at = fill.at
        else:
            continue          # a sale with nothing held here: no round trip of this product
        trip.last_fill_at = fill.at
        trip.exact = trip.exact and fill.exact
    return sorted(trips, key=lambda t: t.first_at)


def trips_from_orders(rows: list, carried: Optional[list] = None, day: Optional[date] = None,
                      trades: Optional[list] = None) -> list:
    """Round trips from the day's option orders (and, when read, the trade book's fills)."""
    return trips_from_fills(fills_of(rows, trades), carried, day)


@dataclass
class Holding:
    """[O24c] What is held now in one option and product, and how sure the count is."""
    exchange: str
    tradingsymbol: str
    product: str
    qty: int
    orders_qty: int                  # what today's fills (from the overnight start) give
    broker_qty: Optional[int]        # Zerodha's positions; None: not read
    basis: str                       # CONFIRMED | ZERODHA (they differ: Zerodha's count) | ORDERS (orders only)
    trip: Optional[Trip] = None
    average: Optional[float] = None
    twin: bool = False               # [O24f] the same option is held as another product too (texts name the product)
    converted: Optional[str] = None  # [O24f] the product today's orders bought these units as (Zerodha shows them here)

    @property
    def hkey(self) -> str:
        return f"{self.exchange}:{self.tradingsymbol}:{self.product}"

    @property
    def position_key(self) -> Optional[str]:
        return self.trip.key if self.trip is not None else None

    @property
    def entry(self) -> Optional[float]:
        return self.average

    @property
    def open_qty(self) -> int:
        return self.qty

    @property
    def first_at(self) -> Optional[datetime]:
        return self.trip.first_at if self.trip is not None else None

    @property
    def carried(self) -> bool:
        return bool(self.trip is not None and self.trip.carried)


def holdings_of(trips: list, positions: Optional[list], positions_at: Optional[datetime] = None) -> list:
    """[O24c] Holdings from the round trips, checked against Zerodha's positions.

    Equal counts are CONFIRMED. A trip whose last fill is newer than the
    positions read (by POSITIONS_LAG) keeps its own count (ORDERS). Any other
    difference uses Zerodha's count (ZERODHA). Without positions every count
    is the orders' (ORDERS)."""
    mine = {(t.exchange, t.tradingsymbol, t.product): t for t in trips if t.open_qty}
    if positions is None:
        out = [Holding(*key, qty=t.open_qty, orders_qty=t.open_qty, broker_qty=None, basis="ORDERS", trip=t,
                       average=t.entry) for key, t in mine.items()]
        return _mark_holdings(out, mine, {})
    broker = {(p["exchange"], p["tradingsymbol"], str(p.get("product") or "")): p for p in positions}
    out = []
    for key in sorted(set(mine) | {k for k, p in broker.items() if int(p.get("quantity") or 0) > 0}):
        trip, position = mine.get(key), broker.get(key)
        ours = trip.open_qty if trip is not None else 0
        theirs = int(position.get("quantity") or 0) if position else 0
        if ours == theirs:
            basis, qty = "CONFIRMED", ours
        elif (trip is not None and positions_at is not None and trip.last_fill_at is not None
              and trip.last_fill_at >= positions_at - POSITIONS_LAG):
            basis, qty = "ORDERS", ours
        else:
            basis, qty = "ZERODHA", theirs
        if qty <= 0:
            continue
        average = trip.entry if trip is not None and basis != "ZERODHA" else None
        if average is None:
            average = (zerodha._num(position.get("average_price")) if position else None) or (
                trip.entry if trip is not None else None)
        out.append(Holding(*key, qty=qty, orders_qty=ours, broker_qty=theirs, basis=basis, trip=trip,
                           average=average))
    return _mark_holdings(out, mine, broker)


def _mark_holdings(out: list, mine: dict, broker: dict) -> list:
    """[O24f] One option held as two products is two holdings (``twin``: the
    texts name the product). Units Zerodha shows in a product today's orders
    did not buy, while the orders' own product shows fewer, look converted
    (``converted``: a conversion places no order)."""
    for holding in out:
        option = (holding.exchange, holding.tradingsymbol)
        holding.twin = any(h is not holding and (h.exchange, h.tradingsymbol) == option for h in out)
        if holding.basis == "ZERODHA" and holding.orders_qty < holding.qty:
            holding.converted = next((key[2] for key in sorted(mine) if key[:2] == option and key[2] != holding.product
                                      and mine[key].open_qty > int((broker.get(key) or {}).get("quantity") or 0)),
                                     None)
    return out


# ---------------------------------------------------------------------------
# what protects it (pure)
# ---------------------------------------------------------------------------

@dataclass
class Cover:
    state: str                  # FULL | PARTIAL | ABSENT | UNKNOWN (the GTTs could not be read)
    held: int
    covered: int                # units under a waiting stop of this product (at most held)
    exiting: int                # units a fired stop is still trying to sell
    stops: list                 # waiting stops of this product: {"id", "trigger", "units", "kind"}
    other_product: list         # waiting stops that would not sell these units: {"id", "trigger", "units", "product"}
    fired: list                 # fired, unfilled: {"order_id", "trigger", "limit", "pending", "kind"}


def _pending(row: dict) -> int:
    return max(int(row.get("quantity") or 0) - int(row.get("filled_quantity") or 0), 0)


def _same_product(product: Optional[str], holding: Holding) -> bool:
    return not product or str(product).upper() == holding.product


def gtt_legs(gtts: list, holding: Holding) -> tuple[list, list]:
    """The stop legs of the GTTs on this option: (waiting, fired). A GTT stop
    is an OCO's lower leg, or a single trigger set under the price at
    creation (a single one above it is a target). Waiting: active, with the
    leg's units and product. Fired: triggered, with the order it placed."""
    waiting, fired = [], []
    for gtt in gtts or []:
        condition = gtt.get("condition") or {}
        if (str(condition.get("exchange") or "").upper() != holding.exchange
                or str(condition.get("tradingsymbol") or "").upper() != holding.tradingsymbol):
            continue
        triggers = [float(v) for v in condition.get("trigger_values") or [] if v]
        orders = gtt.get("orders") or []
        if not triggers or not orders:
            continue
        if str(gtt.get("type") or "").lower() == "two-leg":
            index = triggers.index(min(triggers))
        else:
            last = float(condition.get("last_price") or 0)
            if not (last and triggers[0] < last):
                continue
            index = 0
        if index >= len(orders) or str(orders[index].get("transaction_type") or "").upper() != "SELL":
            continue
        leg, status = orders[index], str(gtt.get("status") or "").lower()
        units = int(leg.get("quantity") or 0)
        if status == "active" and units > 0:
            waiting.append({"id": f"gtt:{gtt.get('id')}", "trigger": triggers[index], "units": units,
                            "product": str(leg.get("product") or "").upper() or None, "kind": "GTT"})
        elif status == "triggered":
            placed = ((leg.get("result") or {}).get("order_result") or {}).get("order_id")
            if placed:
                fired.append((str(placed), triggers[index]))
    return waiting, fired


def cover_of(holding: Holding, rows: list, gtts: Optional[list]) -> Cover:
    """[O24c] What protects the holding now. ``gtts``: the GTT list, or None
    when it was not read; the GTTs are needed only when the SL orders leave
    units uncovered, and without them that is UNKNOWN."""
    stops, other, fired = [], [], []
    by_id = {str(r["order_id"]): r for r in rows or []}
    for row in rows or []:
        if (row["exchange"] != holding.exchange or row["tradingsymbol"] != holding.tradingsymbol
                or not zerodha.carries_trigger(row)):
            continue
        status, units = str(row.get("status") or "").upper(), _pending(row)
        trigger = zerodha._num(row.get("trigger_price")) or 0.0
        if status in WAITING and units:
            stop = {"id": f"kite:{row['order_id']}", "trigger": trigger, "units": units, "kind": "SL",
                    "product": row.get("product") or None}
            (stops if _same_product(row.get("product"), holding) else other).append(stop)
        elif status == "OPEN" and units and _same_product(row.get("product"), holding):
            fired.append({"order_id": str(row["order_id"]), "trigger": trigger, "limit": zerodha._num(row.get("price")),
                          "pending": units, "kind": "SL"})

    def totals():
        return sum(s["units"] for s in stops), sum(f["pending"] for f in fired)

    covered, exiting = totals()
    if covered + exiting < holding.qty and gtts is not None:
        waiting, gtt_fired = gtt_legs(gtts, holding)
        for leg in waiting:
            (stops if _same_product(leg["product"], holding) else other).append(leg)
        for order_id, trigger in gtt_fired:
            row = by_id.get(order_id)
            if (row is not None and str(row.get("status") or "").upper() == "OPEN" and _pending(row)
                    and _same_product(row.get("product"), holding)
                    and not any(f["order_id"] == order_id for f in fired)):
                fired.append({"order_id": order_id, "trigger": trigger, "limit": zerodha._num(row.get("price")),
                              "pending": _pending(row), "kind": "GTT"})
        covered, exiting = totals()
    covered = min(covered, holding.qty)
    exiting = min(exiting, holding.qty - covered)
    if covered + exiting >= holding.qty:
        state = "FULL"
    elif gtts is None:
        state = "UNKNOWN"
    else:
        state = "PARTIAL" if covered + exiting > 0 else "ABSENT"
    return Cover(state=state, held=holding.qty, covered=covered, exiting=exiting, stops=stops, other_product=other,
                 fired=fired)


# ---------------------------------------------------------------------------
# the plan (pure)
# ---------------------------------------------------------------------------

@dataclass
class Plan:
    entry: float
    qty: int
    stop: Optional[float] = None
    stop_basis: str = "PREMIUM"        # INDEX (the future's level) | SWING | NONE (swing as big as the price) | PREMIUM
    stop_index: Optional[float] = None     # the future's level (named so before O24c)
    index_stop_option: Optional[float] = None
    swing: Optional[float] = None
    loss: Optional[float] = None       # at the stop with charges; the whole premium without a stop
    cash: Optional[float] = None
    loss_pct: Optional[float] = None
    target: Optional[float] = None
    target_index: Optional[float] = None
    run_pct: Optional[float] = None
    run_from: Optional[float] = None
    trend: Optional[str] = None        # WITH | AGAINST
    fut: Optional[float] = None
    atr: Optional[float] = None
    range_edge: Optional[float] = None
    iv: Optional[float] = None
    delta: Optional[float] = None
    theta_day: Optional[float] = None  # per unit, per calendar day (negative)
    expiry: Optional[str] = None


def option_swing(bars: list, bought_at: datetime) -> tuple[Optional[float], Optional[float]]:
    """(W, low) from 1-minute bars [(ts naive IST, o, h, l, c)]: W = the
    median high-low of the 5-minute windows in the 30 minutes before the
    buy's minute (None under three complete windows: [N10] in the first 15
    minutes after the open a "median" of two windows was their average, the
    open's own move half of it); low = the lowest low in the 15 minutes
    before it, the start of the run to the buy."""
    start = bought_at.astimezone(IST).replace(tzinfo=None, second=0, microsecond=0)
    prior = [b for b in bars if start - timedelta(minutes=SWING_LOOKBACK_MIN) <= b[0] < start]
    windows = [prior[i:i + SWING_WINDOW_MIN] for i in range(0, len(prior), SWING_WINDOW_MIN)]
    ranges = [max(b[2] for b in w) - min(b[3] for b in w) for w in windows if len(w) == SWING_WINDOW_MIN]
    swing = round(statistics.median(ranges), 2) if len(ranges) >= SWING_MIN_WINDOWS else None
    recent = [b for b in bars if start - timedelta(minutes=RUN_LOOKBACK_MIN) <= b[0] < start]
    low = min((b[3] for b in recent), default=None)
    return swing, low if low and low > 0 else None


FORWARD_GAP_MAX = 0.02      # [N03-P1] a parity forward more than 2% from the future is a bad read


def option_forward(fut: float, *, now: datetime, expiry: Optional[date], fut_expiry: Optional[date] = None,
                   forward: Optional[float] = None) -> tuple:
    """[N03-P1] The option's own forward when the front future is at ``fut``, as (a function from a future level
    to the option's forward, basis): PARITY from ``forward`` (the twin options' put-call parity at ``fut``),
    else CARRY (the future's level carried back from its expiry to the option's), else FUTURE (as before).

    Nov 2: plans priced weekly options off the monthly future (75,711 for an option whose own forward was about
    75,370), so a call's stop came out ₹5-16 too low and its target 10-20% too high (SENSEX 75800 CE: stop
    270.20 and target 450.35, about 283 and 424 on the option's own forward)."""
    from fno_chain import RISK_FREE_RATE, years_to_expiry
    if forward and fut and abs(fut - forward) <= FORWARD_GAP_MAX * fut:
        gap = fut - forward
        return (lambda level: level - gap), "PARITY"
    if fut_expiry is not None and expiry is not None and fut_expiry > expiry:
        carry = years_to_expiry(fut_expiry, now) - years_to_expiry(expiry, now)
        if carry > 0:
            ratio = math.exp(-RISK_FREE_RATE * carry)
            return (lambda level: level * ratio), "CARRY"
    return (lambda level: level), "FUTURE"


def parity_forward(call_mid: Optional[float], put_mid: Optional[float], strike: float, years: float) -> Optional[float]:
    """[N03-P1] F = K + (C - P) e^(rT) from the call and put of one strike and expiry (None without both)."""
    from fno_chain import RISK_FREE_RATE
    if not call_mid or not put_mid or call_mid <= 0 or put_mid <= 0 or years <= 0 or strike <= 0:
        return None
    return strike + (call_mid - put_mid) * math.exp(RISK_FREE_RATE * years)


def build_plan(*, entry: float, qty: int, exchange: str, opt_type: str, strike: float, expiry: Optional[date],
               now: datetime, bought_at: datetime, cash: Optional[float], option_bars: Optional[list],
               fut_bars: Optional[pd.DataFrame], fut_price: Optional[float], option_mid: Optional[float],
               fut_expiry: Optional[date] = None, forward: Optional[float] = None) -> Plan:
    """The plan for one buy from the system's own readings (see the module doc). [N03-P1] The levels stay on
    the front future (what the message names); the option is priced on its own expiry's forward at each level
    (``option_forward``: ``forward`` is the twin options' parity forward at the future's price now)."""
    import options_math as om
    from fno_chain import RISK_FREE_RATE, years_to_expiry
    from fno_engine_mom import SESSION_OPEN_MIN, wilder_atr
    from partner_coach import round_trip_costs
    plan = Plan(entry=entry, qty=qty, cash=cash, expiry=expiry.isoformat() if expiry else None)
    is_call = opt_type == "CE"
    if option_bars:
        plan.swing, low = option_swing(option_bars, bought_at)
        if low:
            plan.run_from, plan.run_pct = low, round((entry - low) / low, 4)
    naive_now = now.astimezone(IST).replace(tzinfo=None)
    closed = None
    if fut_bars is not None and not fut_bars.empty:
        closed = fut_bars[fut_bars.index + timedelta(minutes=5) <= naive_now]
    if closed is not None and len(closed):
        plan.atr = wilder_atr(closed, settings.FNO_ATR_LEN)
        if len(closed) > settings.FNO_EMA_SLOW:
            fast = float(closed["close"].ewm(span=settings.FNO_EMA_FAST, adjust=False).mean().iloc[-1])
            slow = float(closed["close"].ewm(span=settings.FNO_EMA_SLOW, adjust=False).mean().iloc[-1])
            rising = fast > slow
            plan.trend = "WITH" if rising == is_call else "AGAINST"
        today = [t for t in closed.index if t.date() == naive_now.date()]
        or_end = SESSION_OPEN_MIN + settings.FNO_OR_MINUTES
        or_rows = closed.loc[[t for t in today if SESSION_OPEN_MIN <= t.hour * 60 + t.minute < or_end]]
        complete = len(or_rows) >= settings.FNO_OR_MINUTES // 5
        plan.fut = float(fut_price) if fut_price else float(closed["close"].iloc[-1])
        if complete:
            edge = float(or_rows["low"].min()) if is_call else float(or_rows["high"].max())
            if (is_call and edge < plan.fut) or (not is_call and edge > plan.fut):
                plan.range_edge = edge
    price_now = option_mid or entry
    if plan.fut and plan.atr and expiry is not None:
        years = years_to_expiry(expiry, now.astimezone(IST))
        own, basis = option_forward(plan.fut, now=now.astimezone(IST), expiry=expiry, fut_expiry=fut_expiry,
                                    forward=forward)
        fwd = own(plan.fut)
        # [N05-P3] Where the future's level came from: a current quote, or (none current) the last closed bar.
        logger.info("partner_watch_plan_forward basis=%s fut=%.2f fut_source=%s forward=%.2f strike=%.0f", basis,
                    plan.fut, "QUOTE" if fut_price else "BAR", fwd, strike)
        plan.iv = om.implied_vol(price_now, fwd, strike, years, RISK_FREE_RATE, is_call) if years > 0 else None
        if plan.iv:
            plan.delta = round(om.delta(fwd, strike, years, plan.iv, RISK_FREE_RATE, is_call), 3)
            plan.theta_day = round(om.theta(fwd, strike, years, plan.iv, RISK_FREE_RATE, is_call), 2)
            room = settings.FNO_STOP_ATR_MULT * plan.atr
            vol_stop = plan.fut - room if is_call else plan.fut + room
            if plan.range_edge is not None:
                index_stop = max(plan.range_edge, vol_stop) if is_call else min(plan.range_edge, vol_stop)
            else:
                index_stop = vol_stop
            r_points = abs(plan.fut - index_stop)
            target_index = plan.fut + settings.FNO_TARGET_R * r_points * (1 if is_call else -1)
            plan.stop_index, plan.target_index = round(index_stop, 1), round(target_index, 1)
            plan.index_stop_option = _floor_tick(om.black76_price(own(index_stop), strike, years, plan.iv,
                                                                  RISK_FREE_RATE, is_call))
            plan.target = _round_tick(om.black76_price(own(target_index), strike, years, plan.iv, RISK_FREE_RATE,
                                                       is_call))
            if plan.index_stop_option < entry:      # a jump since the fill can price it above the buy: no stop then
                plan.stop, plan.stop_basis = plan.index_stop_option, "INDEX"
    if plan.swing and (plan.stop is None or entry - plan.stop < plan.swing):
        # The futures stop is inside the option's normal swing (or the future could not be read).
        plan.stop, plan.stop_basis = _floor_tick(entry - plan.swing), "SWING"
    if plan.stop is not None and plan.stop < TICK:
        plan.stop, plan.stop_basis = None, ("NONE" if plan.swing else "PREMIUM")
    if plan.stop is not None:
        plan.loss = round((entry - plan.stop) * qty + round_trip_costs(entry, plan.stop, qty, exchange), 2)
    else:
        plan.loss = round(entry * qty, 2)
    if cash:
        plan.loss_pct = round(plan.loss / cash, 4)
    return plan


def revised(plan: Plan, *, entry: float, qty: int, exchange: str, orders: int = 2) -> Plan:
    """[O24c] The same plan levels for a new size and average: the loss at the stop moves with them. [N04-G]
    ``orders``: the buy orders made plus the sale at the stop (Nov 2: two buys and a sale were costed as two
    orders, ₹23.60 short)."""
    from partner_coach import round_trip_costs
    out = replace(plan, entry=entry, qty=qty)
    if plan.stop is not None:
        out.loss = round((entry - plan.stop) * qty + round_trip_costs(entry, plan.stop, qty, exchange,
                                                                      orders=max(orders, 2)), 2)
    else:
        out.loss = round(entry * qty, 2)
    out.loss_pct = round(out.loss / plan.cash, 4) if plan.cash else None
    return out


def _aware(value) -> Optional[datetime]:
    """[O25M] A clock that says its zone (an aware datetime, or ISO text with an offset); None when it is missing,
    unreadable or without a zone. ``_dt`` reads a zoneless time as IST; a quote's clocks are not guessed."""
    if isinstance(value, datetime):
        return value if value.utcoffset() is not None else None
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.utcoffset() is not None else None


def quote_freshness(quote: Optional[dict], now: Optional[datetime] = None) -> str:
    """[O25M] Whether a quote is current enough to check a level or price a check:
      - FRESH;
      - STALE: our read is older than QUOTE_FRESH, or the exchange's quote
        time is more than QUOTE_MAX_AGE before we received it ([O24d]: an
        option nobody has quoted for a minute);
      - UNVERIFIED: the exchange's quote time or our receipt time is missing,
        unreadable or without a zone (unknown, not old);
      - INVALID: the exchange's quote time is more than QUOTE_CLOCK_SKEW after
        we received it, or [O26c] our read or receipt is more than
        QUOTE_FRESH after ``now`` (a clock that went back, or a stored time
        from later);
      - MISSING: no quote.
    [O25M] Before, a quote without the exchange's time, or with one ten
    minutes ahead, passed as fresh when our own read was recent. [O26c]
    Before, a quote whose three clocks were all ten minutes ahead passed."""
    if not quote:
        return "MISSING"
    received = _aware(quote.get("received_at"))
    looked = quote.get("looked_at")
    read = _aware(looked) if looked is not None else received
    if now is not None and any(t is not None and t - now > QUOTE_FRESH for t in (read, received)):
        return "INVALID"
    if now is not None and read is not None and now - read > QUOTE_FRESH:
        return "STALE"
    exchange = _aware(quote.get("quote_at"))
    if exchange is None or received is None or read is None:
        return "UNVERIFIED"
    if exchange - received > QUOTE_CLOCK_SKEW:
        return "INVALID"
    return "STALE" if received - exchange > QUOTE_MAX_AGE else "FRESH"


def stale(quote: Optional[dict], now: Optional[datetime] = None) -> bool:
    """[O24d] A price too old to check a level against (``quote_freshness``
    STALE). [O25M] A quote whose clocks cannot be verified is not stale but
    unknown: it checks no level either."""
    return quote_freshness(quote, now) == "STALE"


def _exchange_time(quote: Optional[dict]) -> Optional[datetime]:
    """[O25M] The exchange's quote time when it can be believed (it says its zone and is not after our receipt)."""
    exchange, received = _aware((quote or {}).get("quote_at")), _aware((quote or {}).get("received_at"))
    if exchange is None or (received is not None and exchange - received > QUOTE_CLOCK_SKEW):
        return None
    return exchange


def level_state(level: Optional[float], quote: Optional[dict], now: Optional[datetime] = None) -> str:
    """[O24c] A plan stop against the last price: VALID (an SL sell can be
    placed there: Kite needs the trigger under the last price), CROSSED (the
    price is at or under it), UNCHECKED (no price read), NONE (no stop).
    [O24d] STALE: the price read is too old to tell (``stale``). [O25M]
    UNVERIFIED: the price's clocks are missing or not believable
    (``quote_freshness`` UNVERIFIED or INVALID): it checks nothing."""
    if level is None:
        return "NONE"
    ltp = (quote or {}).get("ltp")
    if not ltp:
        return "UNCHECKED"
    state = quote_freshness(quote, now)
    if state == "STALE":
        return "STALE"
    if state != "FRESH":
        return "UNVERIFIED"
    return "CROSSED" if ltp <= level + 1e-9 else "VALID"


def _exit_price(quote: Optional[dict]) -> Optional[float]:
    """What selling now would get: the best bid, else the last price."""
    return (quote or {}).get("bid") or (quote or {}).get("ltp")


def exit_fill(quote: Optional[dict], qty: int) -> tuple:
    """[O24d] Selling ``qty`` now into the bids the quote shows: (average
    price, units they take, the best bid, the lowest bid used, whether the
    bids' sizes are known). Without sizes it is the best bid (or the last
    price) for all."""
    bids = [(float(p), int(q)) for p, q in (quote or {}).get("bids") or [] if p and q]
    if not bids:
        price = _exit_price(quote)
        return price, (qty if price else 0), price, price, False
    left, value, low = qty, 0.0, None
    for price, size in bids:
        take = min(left, size)
        value, left, low = value + take * price, left - take, price
        if not left:
            break
    taken = qty - left
    return (value / taken if taken else None), taken, bids[0][0], low, True


# ---------------------------------------------------------------------------
# message texts (pure)
# ---------------------------------------------------------------------------

def _share(loss: Optional[float], cash: Optional[float]) -> str:
    return f", {loss / cash:.0%} of your cash" if loss is not None and cash else ""


def _sell_now(holding, quote: Optional[dict], cash: Optional[float] = None) -> str:
    """What selling everything now gives. [O24d] Against the bids' sizes when
    the quote has them: a best bid for fewer units than are held is not the
    price of all of them."""
    qty = holding.open_qty
    average, taken, best, low, sized = exit_fill(quote, qty)
    if not average or holding.entry is None or not qty:
        return ""
    if not sized or (taken >= qty and abs(low - best) < 1e-9):
        price = best if sized else average
        result = _result_at(holding, price)
        where = "at the bid" if sized or (quote or {}).get("bid") else "at the last price"
        share = _share(-result, cash) if result < 0 else ""
        return f" Selling {where} {_px(price)} now: about {_signed(result)} with charges{share}."
    if taken >= qty:
        result = _result_at(holding, average)
        share = _share(-result, cash) if result < 0 else ""
        return (f" Selling all {qty} now into the bids ({_px(best)} down to {_px(low)}): about {_signed(result)} with "
                f"charges{share}.")
    # The bids shown take only part: the rest would sell at the lowest shown or under it.
    result = _result_at(holding, (average * taken + low * (qty - taken)) / qty)
    share = _share(-result, cash) if result < 0 else ""
    return (f" The bids shown take only {taken} of your {qty} ({_px(best)} down to {_px(low)}); selling all now: "
            f"about {_signed(result)} or worse with charges{share}.")


def _upper(text: str) -> str:
    return text[:1].upper() + text[1:]


def _checked(quote: Optional[dict]) -> str:
    """When the price a level was checked against was read ("" without the read time)."""
    if not quote or not quote.get("looked_at") or not quote.get("ltp"):
        return ""
    return f"; the price was {_px(quote['ltp'])} at {_hms(quote['looked_at'])}"


def _unchecked(stop: float, quote: Optional[dict], set_at: Optional[datetime], state: Optional[str] = None) -> str:
    """[O24d] A plan stop that could not be checked against a current price:
    an earlier reference, not an instruction. [O25M] A price whose time
    cannot be verified is said so (a future exchange time is never shown)."""
    since = f" is from {_hms(set_at)}" if set_at else ""
    exchange = _exchange_time(quote)
    if quote and quote.get("ltp") and state == "UNVERIFIED":
        why = "the time of the last price I read could not be verified"
    elif quote and quote.get("ltp") and exchange:
        why = f"the last price update I have is from {_hms(exchange)}"
    elif quote and quote.get("ltp") and quote.get("looked_at"):
        why = f"the last price I read was at {_hms(quote['looked_at'])}"
    else:
        why = "the price could not be read now"
    return (f"the plan stop {_px(stop)}{since}, and {why}: check the option is still above {_px(stop)} before "
            f"placing an SL there (Zerodha refuses an SL sell at or above the price).")


def _triggers(stops: list) -> str:
    levels = sorted({round(s["trigger"], 2) for s in stops}, reverse=True)
    names = [_px(level) for level in levels]
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def _result_at_stops(position, stops: list) -> float:
    """The result if the waiting stops sell at their triggers (the highest
    first, for the units held)."""
    left, value = position.open_qty, 0.0
    for stop in sorted(stops, key=lambda s: -s["trigger"]):
        take = min(left, int(stop["units"]))
        value, left = value + take * stop["trigger"], left - take
    sold = position.open_qty - left
    return _result_at(position, value / sold if sold else min(s["trigger"] for s in stops))


def stop_advice(position, plan: Optional[Plan], cover: Optional[Cover], quote: Optional[dict], *,
                now: Optional[datetime] = None, set_at: Optional[datetime] = None) -> str:
    """[O24d] The PLAN's last line: what to do about a stop, given what
    already protects these units and how fresh the price is.

    - FULL: never a second SL. A stop at or above the plan stop is said to
      be enough; a lower one is compared with the plan stop. [O24e] Raising
      it is not suggested: a tighter stop is not a better one until scored.
    - PARTIAL: an SL for the units left only.
    - UNKNOWN (the GTTs could not be read): "if you have no stop yet".
    - ABSENT: "Place an SL sell now", only against a fresh price; otherwise
      the plan stop is an earlier reference to check first.
    "" when the price is already under the plan stop (the stop line says it)
    or there is no plan stop."""
    if plan is None or plan.stop is None:
        return ""
    state = level_state(plan.stop, quote, now)
    if state == "CROSSED":
        return ""
    held = position.open_qty
    fresh = state == "VALID"
    order = f"an SL sell, trigger {_px(plan.stop)}, limit a little under it{_checked(quote)}."
    unsure = _unchecked(plan.stop, quote, set_at, state)
    if cover is not None and cover.state == "FULL":
        if not cover.stops:
            return "Your stop has triggered and is selling."
        yours = _triggers(cover.stops)
        if min(s["trigger"] for s in cover.stops) >= plan.stop - 1e-9:
            return (f"Your SL at {yours} already covers all {held}. The plan stop {_px(plan.stop)} is lower than "
                    f"yours: no second SL is needed.")
        # [O24e] A comparison, not a call to tighten: a tighter stop is not a better one until it is scored.
        return (f"Your SL at {yours} covers all {held}, under the plan stop {_px(plan.stop)}: if it sells there, "
                f"about {_signed(_result_at_stops(position, cover.stops))} with charges, against "
                f"{_signed(_result_at(position, plan.stop))} at the plan stop.")
    if cover is not None and cover.state == "PARTIAL":
        protected = cover.covered + cover.exiting
        whose = f"Your SL at {_triggers(cover.stops)}" if cover.stops else "A stop"
        head = f"{whose} covers {protected} of your {held}. For the other {held - protected}: "
        return head + (order if fresh else unsure)
    if cover is not None and cover.state == "UNKNOWN":
        return "Your GTTs could not be read. If you have no stop yet: " + (order if fresh else unsure)
    if fresh:
        return f"Place an SL sell now: trigger {_px(plan.stop)}, limit a little under it{_checked(quote)}."
    return _upper(unsure)


def _held_line(position, bought: int) -> Optional[str]:
    """[O24d] When what is held now is not what was bought: the count the
    lines below use, apart from what was bought (and sold)."""
    held = position.open_qty
    note = _count_note(position).strip()
    if held == bought and not note:
        return None
    trip = getattr(position, "trip", position if isinstance(position, Trip) else None)
    if getattr(position, "basis", "") == "ZERODHA" or held == bought:
        line = note
    elif held < bought:
        line = f"{held} still held"
        if trip is not None and trip.sold and trip.exit is not None and trip.entry is not None:
            from partner_coach import round_trip_costs
            done = round((trip.exit - trip.entry) * trip.sold
                         - round_trip_costs(trip.entry, trip.exit, trip.sold, trip.exchange), 2)
            line += f": you sold {trip.sold} at {_px(trip.exit)}, {_signed(done)} with charges"
        line += "." + (f" {note}" if note else "")
    else:
        line = f"{held} held now, with your later buys." + (f" {note}" if note else "")
    return f"• {line} The lines below are for the {held} held."


def _no_level_line(position, plan: Plan, cover: Optional[Cover], share: str) -> str:
    """[O24e] The stop line without a plan stop (no market data, or a swing
    as big as the price), from what already protects the units: never
    "place it now" over a stop already in place. A stop is a level an order
    waits at, not a floor under the loss."""
    held = position.open_qty
    if plan.stop_basis == "NONE":
        why = (f"This option's normal 5-minute swing ({_px(plan.swing)}) is as big as its price: any stop sits inside "
               f"the noise.")
    else:
        why = "I could not work out a fresh reference level (no market data)."
    if cover is not None and cover.state == "FULL":
        if not cover.stops:
            return f"Your stop has triggered and is selling. {why}"
        return (f"Your SL at {_triggers(cover.stops)} covers all {held}. {why} If it sells there: about "
                f"{_signed(_result_at_stops(position, cover.stops))} with charges; in a fast fall an SL order can "
                f"trigger and still not fill.")
    if cover is not None and cover.state == "PARTIAL":
        protected = cover.covered + cover.exiting
        rest = held - protected
        whose = f"Your SL at {_triggers(cover.stops)}" if cover.stops else "A stop"
        return (f"{whose} covers {protected} of your {held}; the other {rest} have none: "
                f"{_amt((position.entry or 0.0) * rest)} of what you paid is at risk on them. {why}")
    unread = cover is not None and cover.state == "UNKNOWN"
    if plan.stop_basis == "NONE":
        return (f"{why} At risk: the whole {_amt(plan.loss)}{share}"
                + (", unless a GTT covers it (your GTTs could not be read)." if unread else "."))
    if unread:
        return (f"At risk: the whole {_amt(plan.loss)} you paid{share}, unless a GTT covers it (your GTTs could not be "
                f"read). {why} If you have no stop yet, decide it and place it now.")
    return f"At risk: the whole {_amt(plan.loss)} you paid{share}. Decide your stop and place it now."


# ---------------------------------------------------------------------------
# [N04-A] the card behind a buy: one plan for the trade
# ---------------------------------------------------------------------------
# Nov 2 (both audits, high): the 10:36 card said SL 272.60 / target ≈360-423, the trade watch's plan for the
# partner's 10:37 buy of the same option said 270.20 / 450.35, and nothing said which one applied. A buy of a
# card's option inside its buy window now gets the card's stop and target as its plan; any other buy of a carded
# option is told plainly that it is not that card's trade.
CARD_FILL_GRACE = timedelta(seconds=60)     # a buy placed by the skip-after time can fill a little after it


async def card_for(db_path: str, day: str, trip) -> Optional[dict]:
    """The latest card delivered on ``day`` for this option before its first buy, with what closed it (an
    exit or target message delivered before the buy), as plain values for a message context. None: no card."""
    from partner_coach import CARD_KIND, UPDATE_KIND
    first = trip.first_at
    try:
        async with aiosqlite.connect(db_path) as db:
            sent = await (await db.execute(
                "SELECT kind, dedup_key, sent_at FROM partner_hedge_messages WHERE kind IN (?,?) AND delivered=1",
                (CARD_KIND, UPDATE_KIND))).fetchall()
            delivered = {(kind, key): _dt(at) for kind, key, at in sent}
            keys = [key for (kind, key), at in delivered.items()
                    if kind == CARD_KIND and at is not None and at <= first]
            if not keys:
                return None
            marks = ",".join("?" * len(keys))
            ideas = await (await db.execute(
                f"SELECT advisory_id, underlying, payload FROM partner_advisory_ideas WHERE advisory_id IN ({marks})",
                keys)).fetchall()
            found = []
            for advisory_id, underlying, payload_json in ideas:
                try:
                    payload = json.loads(payload_json)
                except (TypeError, ValueError):
                    continue
                view = payload.get("buyer_view") or {}
                if view.get("symbol") != trip.tradingsymbol or str(payload.get("session_date") or day) != day:
                    continue
                found.append((delivered[(CARD_KIND, advisory_id)], advisory_id, underlying, payload, view))
            if not found:
                return None
            at, advisory_id, underlying, payload, view = max(found, key=lambda f: f[0])
            updates = await (await db.execute(
                "SELECT update_id, event_type FROM partner_advisory_updates WHERE advisory_id=?",
                (advisory_id,))).fetchall()
    except aiosqlite.OperationalError:              # no card tables (the watch alone): no card
        return None
    closes = sorted((delivered[(UPDATE_KIND, uid)], event) for uid, event in updates
                    if event in ("INVALIDATION", "TARGET_ZONE") and delivered.get((UPDATE_KIND, uid)) is not None)
    basis = view.get("level_basis") or "FUTURES"
    index = basis == "INDEX"
    made = _dt(view.get("quote_at")) or at
    return {"advisory_id": advisory_id, "underlying": underlying, "at": made.astimezone(IST).strftime("%H:%M"),
            "delivered_at": at.isoformat(), "fill_by": view.get("fill_by"), "buy_limit": view.get("buy_limit"),
            "sl": view.get("sl_premium"), "target_low": view.get("target_premium_low"),
            "target": view.get("target_premium"), "basis": basis,
            "stop_level": view.get("invalidation_index") if index else payload.get("invalidation_level"),
            "target_level": view.get("target_index") if index else payload.get("target_level"),
            "closed": {"event": closes[0][1], "at": closes[0][0].isoformat()} if closes else None}


HELD_VIEW_FRESH = timedelta(seconds=60)     # [N08-C2] a book read this recent says what is held, for card follow-ups


def held_units(symbol: str, now: datetime) -> Optional[int]:
    """[N08-C2] Units of one option the partner holds now, from the watch's last reconciled book read (orders, fills
    and Zerodha's positions), for a card's follow-up message. None when the watch cannot say: it is off, has not read
    the book today, or its last read is older than HELD_VIEW_FRESH. Then the follow-up goes as before.

    Nov 6: the 09:50 card's option was sold by the partner's stop at 10:54 (and a re-buy at 11:00). The card's 13:20
    "target reached. Book profit" and 15:10 "square off by 15:15" still went out, about an option they no longer held."""
    view = _state.view
    if not symbol or view is None or not enabled():
        return None
    now = now.astimezone(IST)
    if view.day != now.date().isoformat() or abs(now - view.at) > HELD_VIEW_FRESH:
        return None
    return sum(int(h.qty) for h in view.holdings if h.tradingsymbol == symbol)


def card_relation(card: Optional[dict], trip) -> Optional[str]:
    """How a buy stands to the card on its option: ON_CARD (inside the card's buy window, the card still open
    and its stop under the price), AFTER_CLOSE (the card's exit or target message came first), AFTER_WINDOW
    (bought after the skip-after time), UNDER_STOP (bought at or under the card's stop: its idea had failed),
    None without a card or a card without a premium stop."""
    if not card:
        return None
    closed = card.get("closed")
    if closed and (_dt(closed.get("at")) or trip.first_at) <= trip.first_at:
        return "AFTER_CLOSE"
    fill_by = _dt(card.get("fill_by"))
    if fill_by is not None and trip.first_at > fill_by + CARD_FILL_GRACE:
        return "AFTER_WINDOW"
    sl = card.get("sl")
    if not sl:
        return None                    # a card without a premium stop has no plan to adopt or compare
    if (trip.entry or 0.0) <= float(sl):
        return "UNDER_STOP"
    return "ON_CARD"


def adopt_card(plan: Plan, card: dict, exchange: str) -> Plan:
    """The card's stop and target as the plan (``stop_basis`` CARD); the loss at the stop for what is held."""
    from partner_coach import round_trip_costs
    stop = float(card["sl"])
    out = replace(plan, stop=stop, stop_basis="CARD",
                  target=float(card["target"]) if card.get("target") else plan.target)
    out.loss = round((plan.entry - stop) * plan.qty + round_trip_costs(plan.entry, stop, plan.qty, exchange), 2)
    out.loss_pct = round(out.loss / plan.cash, 4) if plan.cash else None
    return out


def _card_level(card: dict, key: str) -> str:
    from partner_buyer import level_label
    value = card.get(key)
    return level_label(card.get("underlying") or "", float(value), card.get("basis") or "FUTURES") if value else ""


def _card_note(card: dict, relation: str, *, checking: bool = False) -> str:
    """Why this buy is not the card's trade. [N08-C4] ``checking``: for a check before a buy (no buy yet)."""
    if relation == "AFTER_CLOSE":
        closed = card["closed"]
        what = "stop level hit" if closed["event"] == "INVALIDATION" else "target reached"
        when = (_dt(closed["at"]) or datetime.now(IST)).astimezone(IST).strftime("%H:%M")
        return f"• Not the {card['at']} card's trade: that card closed at {when} ({what}). This plan is for your own buy."
    if relation == "AFTER_WINDOW":
        fill = _dt(card.get("fill_by"))
        ended = f" ended {fill.astimezone(IST):%H:%M}" if fill else " has ended"
        return f"• Not the {card['at']} card's trade: its buy window{ended}. This plan is for your own buy."
    if checking:
        return (f"• Not the {card['at']} card's trade: the price is at or under its stop {_px(float(card['sl']))}, "
                f"so its idea has failed. This plan is for your own buy.")
    return (f"• Not the {card['at']} card's trade: you bought at or under its stop {_px(float(card['sl']))}, so its "
            f"idea had already failed. This plan is for your own buy.")


def plan_text(position, plan: Plan, *, lots: Optional[int], bought: Optional[tuple] = None,
              cover: Optional[Cover] = None, after_loss: Optional[dict] = None, day_line: Optional[str] = None,
              usual: Optional[float] = None, quote: Optional[dict] = None, now: Optional[datetime] = None,
              set_at: Optional[datetime] = None, card: Optional[dict] = None,
              card_relation_: Optional[str] = None, size_note: str = "", size_tail: str = "",
              after_tail: str = "") -> str:
    """The PLAN message. ``position``: what is held now (a Holding; a Trip
    in the pure tests), with ``plan`` for that size. ``bought``: (qty, price)
    of the buy the plan is for (the plan's own by default). ``quote``: the
    option's price read just before sending; a stop the price is already
    under is never offered as a stop. [O24d] ``cover``: what already
    protects the units (``stop_advice``). [N04-A] ``card``/``card_relation_``: the card on this option and how
    the buy stands to it (``card_relation``); a CARD plan says the card's stop and target. [N06] ``size_note``: the
    loss at the stop for 1 and 2 lots (partner_sentinel.size_line), after the stop. [N06c] ``size_tail`` and
    ``after_tail`` end the size and after-loss warning lines (the partner's own record, the Sentinel's rule), so
    each warning is one line. No facts line (the swing, the run, the trend): owner, Nov 4, "long long paragraph
    with market on reading is impossible"; the check, which the partner asks for, keeps them."""
    from partner_insights import USUAL_SIZE_MULT
    name = _name(position)
    future = _future_of(position.tradingsymbol)
    bought_qty, bought_px = bought or (plan.qty, plan.entry)
    size = f"{lots} lot{'s' if lots != 1 else ''} ({bought_qty})" if lots else f"{bought_qty}"
    lines = [f"🟢 You bought {name} · {size} at {_px(bought_px)}"]
    on_card = card is not None and plan.stop_basis == "CARD"
    if on_card:
        lines[0] += f" on the {card['at']} card"
        limit = card.get("buy_limit")
        if limit and bought_px > float(limit) + 1e-9:
            lines.append(f"⚠️ You paid {_px(bought_px)}; the card said buy up to {_px(float(limit))}.")
    elif card is not None and card_relation_:
        lines.append(_card_note(card, card_relation_))
    held = _held_line(position, bought_qty)
    if held:
        lines.append(held)
    share = _share(plan.loss, plan.cash)
    stop_now = level_state(plan.stop, quote, now)
    if stop_now == "CROSSED":
        lines.append(f"🛑 The price ({_px(quote['ltp'])}) is already under the plan stop {_px(plan.stop)}, the level "
                     f"where this trade is wrong.{_sell_now(position, quote, plan.cash)}")
    elif on_card:
        level = _card_level(card, "stop_level")
        past = "under" if position.tradingsymbol.endswith("CE") else "over"
        lines.append(f"🛑 The card's stop {_px(plan.stop)}" + (f" (or exit on a 5-min close {past} {level})" if level
                                                                else "")
                     + f". If it sells there: about −{_amt(plan.loss)} with charges{share}.")
    elif plan.stop_basis == "INDEX":
        lines.append(f"🛑 Plan stop {_px(plan.stop)} ({future} {plan.stop_index:,.0f}). If it sells there: about "
                     f"−{_amt(plan.loss)} with charges{share}.")
    elif plan.stop_basis == "SWING":
        lines.append(f"🛑 Plan stop {_px(plan.stop)}: one normal 5-minute swing ({_px(plan.swing)}) under your "
                     f"price. If it sells there: about −{_amt(plan.loss)} with charges{share}.")
    else:
        lines.append("🛑 " + _no_level_line(position, plan, cover, share))
    paid = bought_px * bought_qty
    if usual and plan.cash and paid / plan.cash > USUAL_SIZE_MULT * usual:
        lines.append(f"⚠️ {_amt(paid)} in this trade, {paid / plan.cash:.0%} of your cash: much bigger than your "
                     f"usual {usual:.0%}." + size_tail)
    if size_note:
        lines.append(size_note)
    if on_card and card.get("target"):
        low, high = card.get("target_low"), float(card["target"])
        # As the card shows it: a modelled range in whole rupees, never read as a quote.
        zone = f"≈₹{float(low):,.0f}–{high:,.0f}" if low else f"≈₹{high:,.0f}"
        level = _card_level(card, "target_level")
        lines.append(f"🎯 The card's target: option {zone}" + (f" ({level})" if level else "") + ".")
    elif plan.target is not None and plan.target_index is not None:
        ltp = (quote or {}).get("ltp")
        if ltp and ltp >= plan.target:
            lines.append(f"🎯 Already above the target zone {_px(plan.target)} (price {_px(ltp)}).")
        else:
            lines.append(f"🎯 Target zone {_px(plan.target)} ({future} {plan.target_index:,.0f}).")
    if after_loss:
        line = (f"⚠️ Your last trade closed −{_amt(after_loss['loss'])} at {after_loss['at']}, "
                f"{after_loss['minutes']} min before this buy.")
        if after_loss.get("bigger"):
            line += f" This is {after_loss['bigger']}."
        lines.append(line + after_tail)
    if day_line:
        lines.append(day_line)
    advice = stop_advice(position, plan, cover, quote, now=now, set_at=set_at)
    if advice:
        lines.append(advice)
    return "\n".join(lines)


def plan_summary(plan: Plan, quote: Optional[dict] = None, cover: Optional[Cover] = None,
                 now: Optional[datetime] = None) -> str:
    if level_state(plan.stop, quote, now) == "CROSSED":
        return f"the price was already under the plan stop {_px(plan.stop)}"
    if (plan.stop is not None and cover is not None and cover.state == "FULL" and cover.stops
            and min(s["trigger"] for s in cover.stops) >= plan.stop - 1e-9):
        return f"plan stop {_px(plan.stop)}; your SL at {_triggers(cover.stops)} already covered it"
    if plan.stop is not None:
        return f"plan stop {_px(plan.stop)}, loss if it sells there about −{_amt(plan.loss)}"
    if cover is not None and cover.state == "FULL" and cover.stops:
        return f"no plan stop; your SL at {_triggers(cover.stops)} covered all {cover.held}"
    return f"at risk: the whole {_amt(plan.loss)}"


def _count_note(holding) -> str:
    """[O24c] Where the count comes from when Zerodha's positions do not confirm it ("" when they do)."""
    if getattr(holding, "basis", "CONFIRMED") == "ZERODHA" and getattr(holding, "converted", None):
        return (f" Zerodha's positions show {holding.qty} held as {holding.product}; your orders today bought them "
                f"as {holding.converted}, so they look converted. The count is Zerodha's.")
    if getattr(holding, "basis", "CONFIRMED") == "ZERODHA":
        return (f" Zerodha's positions show {holding.qty} held; your orders today give {holding.orders_qty}, so the "
                f"count is Zerodha's.")
    if getattr(holding, "basis", "CONFIRMED") == "ORDERS" and getattr(holding, "broker_qty", 0) is None:
        return " The count is from your orders: Zerodha's positions could not be read."
    return ""


def plan_stop_line(holding, plan: Optional[Plan], quote: Optional[dict], *, set_at: Optional[datetime] = None,
                   now: Optional[datetime] = None) -> str:
    """[O24c] The plan stop for the units held now, checked against the price
    just read; "" without a plan stop."""
    if plan is None or plan.stop is None or holding.entry is None:
        return ""
    state = level_state(plan.stop, quote, now)
    read = f" at {_hms(quote['looked_at'])}" if quote and quote.get("looked_at") else ""
    if state == "CROSSED":
        return (f" The price ({_px(quote['ltp'])}{read}) is already under the plan stop {_px(plan.stop)}."
                f"{_sell_now(holding, quote, plan.cash)}")
    loss = -_result_at(holding, plan.stop)
    if state == "VALID":
        return (f" Plan stop {_px(plan.stop)} (price {_px(quote['ltp'])}{read}); if it sells there, about "
                f"−{_amt(loss)} with charges.")
    since = f"set at {_hhmm(set_at)}; " if set_at else ""
    exchange = _exchange_time(quote)
    why = (f"the last price update was {_hms(exchange)}" if state == "STALE" and exchange else
           "the time of the last price could not be verified" if state == "UNVERIFIED" else
           "the price could not be read now")
    return (f" Plan stop {_px(plan.stop)} ({since}{why}); if it sells there, about −{_amt(loss)} with charges.")


def _product_note(cover: Optional[Cover], holding) -> str:
    if cover is None or not cover.other_product:
        return ""
    stop = cover.other_product[0]
    return (f" Your stop for {stop['units']} is {stop.get('product') or 'another product'} and these are "
            f"{holding.product}: it would not sell them.")


def _sell_units(holding, quote: Optional[dict], units: int) -> Optional[tuple]:
    """[N06c] Selling ``units`` of the holding now into the bids: (result after charges, whether the bids shown
    take them all). None without a price."""
    average, taken, _best, low, sized = exit_fill(quote, units)
    if not average or holding.entry is None or not units:
        return None
    price = average if taken >= units else (average * taken + low * (units - taken)) / units
    return _result_for(holding, price, units), (not sized or taken >= units)


def broken_text(holding, plan: Plan, quote: dict, cover: Optional[Cover], lot: int,
                cash: Optional[float] = None) -> str:
    """[N06c] BROKEN, two lines: where the price is against the plan stop, then what selling all (and half, when
    two lots or more are held) gives now, against the bids' sizes. Choices; the partner decides."""
    qty = holding.open_qty
    lines = [f"⛔ {_name(holding)} ({qty}) is under its plan stop {_px(plan.stop)}: {_px(quote['ltp'])} now."]
    choices = []
    whole = _sell_units(holding, quote, qty)
    if whole is not None:
        result, full = whole
        share = _share(-result, cash) if result < 0 else ""
        choices.append(f"Sell all now {_signed(result)}{'' if full else ' or worse'}{share}")
        half = (qty // lot // 2) * lot if lot else 0
        if half >= lot > 0:
            part = _sell_units(holding, quote, half)
            if part is not None:
                n = half // lot
                choices.append(f"sell {n} lot{'s' if n != 1 else ''} ({half}) {_signed(part[0])}"
                               f"{'' if part[1] else ' or worse'}")
    choices.append("or hold: your call.")
    line = " · ".join(choices)
    if cover is not None and cover.stops:
        line += f" Your SL at {_triggers(cover.stops)} is lower."
    lines.append(line)
    return "\n".join(lines)


def no_stop_text(holding, plan: Optional[Plan], quote: Optional[dict] = None, cover: Optional[Cover] = None,
                 set_at: Optional[datetime] = None, *, now: Optional[datetime] = None) -> str:
    when = "held from yesterday" if holding.carried else (
        f"bought {_hhmm(holding.first_at)}" if holding.first_at else "held")
    line = f"⏰ {_name(holding)} ({holding.open_qty}): no stop order yet ({when})."
    return line + _count_note(holding) + _product_note(cover, holding) + plan_stop_line(holding, plan, quote,
                                                                                       set_at=set_at, now=now)


def partial_text(holding, cover: Cover, plan: Optional[Plan], quote: Optional[dict] = None,
                 set_at: Optional[datetime] = None, *, now: Optional[datetime] = None) -> str:
    protected = cover.covered + cover.exiting
    line = (f"⚠️ {_name(holding)}: protection incomplete. A stop covers {protected} of your "
            f"{cover.held}; the other {cover.held - protected} have none.")
    return line + _count_note(holding) + _product_note(cover, holding) + plan_stop_line(holding, plan, quote,
                                                                                       set_at=set_at, now=now)


def exits_of(rows: list, gtts: Optional[list], exchange: str, symbol: str, product: Optional[str]) -> list:
    """[O24e] The sell orders waiting to sell one option and product: SL
    orders waiting, sells open (a limit, or a stop that fired) and active
    GTT sells. An OCO GTT counts once, for its bigger leg: only one leg can
    fire. ``product`` None: any product. Each: {"id", "kind" (SL | SELL |
    GTT | OCO), "price", "units", "product"} (an OCO also "low" and "high")."""
    def same(value) -> bool:
        return product is None or str(value or "").upper() in ("", product)

    out = []
    for row in rows or []:
        if (row["exchange"] != exchange or row["tradingsymbol"] != symbol or row["transaction_type"] != "SELL"
                or not same(row.get("product"))):
            continue
        status, units = str(row.get("status") or "").upper(), _pending(row)
        if not units:
            continue
        prod = str(row.get("product") or "").upper()
        if status in WAITING and zerodha.carries_trigger(row):
            out.append({"id": f"kite:{row['order_id']}", "kind": "SL", "units": units,
                        "price": zerodha._num(row.get("trigger_price")) or 0.0, "product": prod})
        elif status == "OPEN" or status in WAITING:          # a limit, a fired stop, or an after-market sell
            out.append({"id": f"kite:{row['order_id']}", "kind": "SELL", "units": units,
                        "price": zerodha._num(row.get("price")) or 0.0, "product": prod})
    for gtt in gtts or []:
        condition = gtt.get("condition") or {}
        if (str(gtt.get("status") or "").lower() != "active"
                or str(condition.get("exchange") or "").upper() != exchange
                or str(condition.get("tradingsymbol") or "").upper() != symbol):
            continue
        legs = [leg for leg in gtt.get("orders") or [] if str(leg.get("transaction_type") or "").upper() == "SELL"
                and same(leg.get("product")) and int(leg.get("quantity") or 0) > 0]
        triggers = [float(v) for v in condition.get("trigger_values") or [] if v]
        if not legs or not triggers:
            continue
        big = max(legs, key=lambda leg: int(leg.get("quantity") or 0))
        units, prod = int(big.get("quantity") or 0), str(big.get("product") or "").upper()
        if str(gtt.get("type") or "").lower() == "two-leg" and len(triggers) > 1:
            out.append({"id": f"gtt:{gtt.get('id')}", "kind": "OCO", "units": units, "price": min(triggers),
                        "low": min(triggers), "high": max(triggers), "product": prod})
        else:
            out.append({"id": f"gtt:{gtt.get('id')}", "kind": "GTT", "units": units, "price": triggers[0],
                        "product": prod})
    return out


def _exit_list(exits: list) -> str:
    names = {"SL": "SL", "SELL": "sell", "GTT": "GTT"}
    parts = []
    for item in exits:
        if item["kind"] == "OCO":
            parts.append(f"OCO GTT {_px(item['low'])}/{_px(item['high'])} for {item['units']}")
        else:
            at = f" {_px(item['price'])}" if item.get("price") else ""
            parts.append(f"{names[item['kind']]}{at} for {item['units']}")
    return ", ".join(parts)


def excess_text(holding, exits: list) -> str:
    """[O24e] Sell orders that together would sell more than is held. [O24f]
    With where the count comes from when Zerodha's positions do not confirm it."""
    total, held = sum(e["units"] for e in exits), holding.open_qty
    return (f"⚠️ {_name(holding)}: your sell orders add up to {total} but you hold {held} "
            f"({_exit_list(exits)}).{_count_note(holding)} If more than {held} fill, the extra {total - held} is a new "
            f"short sale: Zerodha needs margin for it, and a short option can lose far more than its premium. An OCO "
            f"GTT links a stop and a target so that only one of them can fill.")


def none_held(positions: Optional[list], carried_known: bool) -> str:
    """[O24f] How sure "none held" is, for an option and product with no
    holding: ZERODHA (Zerodha's positions, read within POSITIONS_MAX_AGE,
    show none); ORDERS (they cannot be read now; today's orders, from the
    overnight list read earlier today, show none); UNREAD (they were not read
    today, so a position from an earlier day would not show)."""
    if positions is not None:
        return "ZERODHA"
    return "ORDERS" if carried_known else "UNREAD"


def _unverified(basis: str, held: str = "none held now") -> str:
    if basis == "UNREAD":
        return "Zerodha's positions could not be read today, so a position from an earlier day does not show."
    return f"Zerodha's positions could not be read just now, and your orders today show {held}."


def orphan_text(symbol: str, exits: list, basis: str = "ZERODHA") -> str:
    """[O24e] Sell orders still waiting on an option no longer held. [O24f]
    Said as fact only when Zerodha's positions show none (``none_held``);
    otherwise the order may be the protection of a holding not seen, so it is
    never "cancel it"."""
    total, many = sum(e["units"] for e in exits), len(exits) > 1
    orders = "these sell orders are" if many else "this sell order is"
    if basis == "ZERODHA":
        return (f"⚠️ {_option(symbol)}: Zerodha shows you hold none now, but {orders} still waiting: "
                f"{_exit_list(exits)}. If {'they trigger they sell' if many else 'it triggers it sells'} {total} you "
                f"do not have: a short sale. Cancel {'them' if many else 'it'} if the trade is over.")
    return (f"⚠️ {_option(symbol)}: {orders} waiting: {_exit_list(exits)}, and I could not check whether you hold "
            f"this option: {_unverified(basis)} If you hold it, "
            f"{'these orders are' if many else 'this order is'} its protection: keep {'them' if many else 'it'}. If "
            f"you don't, {'they' if many else 'it'} would sell {total} you do not have: a short sale.")


def product_text(symbol: str, product: str, exits: list, held: list, basis: str = "ZERODHA") -> str:
    """[O24f] Sell orders of a product that is not held, on an option held as
    another product (``held``: those holdings). Kite keeps a position per
    product: an MIS sell does not sell NRML units, it opens an MIS short."""
    total, many = sum(e["units"] for e in exits), len(exits) > 1
    other = held[0].product
    qty = sum(h.qty for h in held)
    line = (f"⚠️ {_option(symbol)}: {'these sell orders are' if many else 'this sell order is'} {product}: "
            f"{_exit_list(exits)}, but your {qty} are {other}. {'They' if many else 'It'} would not sell them")
    trigger = "if they trigger, they open" if many else "if it triggers, it opens"
    if basis == "ZERODHA":
        line += (f": {trigger} a new {product} short of {total} (Zerodha needs margin for it) and your {other} units "
                 f"stay as they are.")
    else:
        line += (f". {_unverified(basis, f'no {product} units held')} Unless you hold {product} units of it, "
                 f"{trigger} a new {product} short of {total}, and your {other} units stay as they are.")
    return line + f" A stop for them has to be {other}."


def lowered_reason(trip, old: float, new: float, plan: Optional[Plan], first: bool) -> Optional[str]:
    """Why a stop moved down is worth a message now: GUARD (it guarded the
    buy price and no longer does), BELOW_PLAN (under the plan's stop), FIRST
    in this trade, else AGAIN.

    [N03-L1] Every stop moved down is told (owner, Oct 24: a stop lowered is
    never rate-limited; WATCH_ON promises it). Before, a later move above the
    plan stop was dropped as "within the plan": Nov 2, 310 → 300 → 290 → 280
    on SENSEX 75800 CE, no message, and the trade sold at 280."""
    entry = trip.entry or 0.0
    guard = entry * (1 - GUARD_TOLERANCE)
    if entry and old >= guard > new:
        return "GUARD"
    if plan is not None and plan.stop is not None and new < plan.stop - 1e-9:
        return "BELOW_PLAN"
    return "FIRST" if first else "AGAIN"


def _rest_note(cover: Optional[Cover], stop_id, rest: int) -> str:
    """[O24e] After a stop for part of a holding moved: what the other units
    have. [O24g] ``stop_id``: the stop moved, or the ids of several."""
    if cover is None or rest <= 0:
        return ""
    moved = {stop_id} if stop_id is None or isinstance(stop_id, str) else set(stop_id)
    others = [s for s in cover.stops if s["id"] not in moved]
    covered = min(sum(int(s["units"]) for s in others), rest)
    if covered >= rest:
        return f" The other {rest} keep their stop at {_triggers(others)}."
    if covered:
        return f" Of the other {rest}, {covered} have a stop at {_triggers(others)} and {rest - covered} have none."
    return f" The other {rest} have no stop."


def lowered_text(trip, old: float, new: float, reason: str = "FIRST", plan: Optional[Plan] = None, *,
                 units: Optional[int] = None, cover: Optional[Cover] = None, stop_id: Optional[str] = None) -> str:
    """A stop moved down and what it changes if it is hit. [O24e] ``units``:
    what that stop sells (when it covers only part of the holding, the
    result is for those units, and the rest is said apart)."""
    held = trip.open_qty
    part = units is not None and 0 < units < held
    qty = units if part else held
    before, after = _result_for(trip, old, qty), _result_for(trip, new, qty)
    name = _name(trip)
    if part:
        line = (f"⚠️ {name}: you moved your stop for {units} of your {held} down {_px(old)} → {_px(new)}. If it is "
                f"hit, on those {units}: {_signed(after)} instead of {_signed(before)}."
                + _rest_note(cover, stop_id, held - units))
    else:
        line = (f"⚠️ {name}: you moved your stop down {_px(old)} → {_px(new)}. If it is hit: "
                f"{_signed(after)} instead of {_signed(before)}.")
    return line + _lowered_why(reason, plan, units if part else None, after=after, new=new)


def _within_plan(plan: Optional[Plan], new: Optional[float]) -> bool:
    return plan is not None and plan.stop is not None and new is not None and new >= plan.stop - 1e-9


def _lowered_why(reason: str, plan: Optional[Plan], units: Optional[int] = None, *,
                 after: Optional[float] = None, new: Optional[float] = None) -> str:
    """[N03-L2] ``after``: the result at the new stop. A stop still above the buy price gives back profit; it
    does not add to a loss (Nov 2: "+₹2,003 instead of +₹2,522 ... adds to the loss").

    [N08-L1] ``new``: the new stop. Still at or above the plan stop, the move is within the plan and is said so (it is
    still told: owner, Oct 24). Nov 6: 9 of 10 stops moved down stayed above the plan stop (e.g. 98 → 96 with the plan
    stop at 82.05) and each was told "adds to the loss you chose"; 23 of the 24 morning trades closed before their
    plan stop was reached, on stops much closer than the plan's."""
    if reason == "GUARD":
        return (f" It was guarding your buy price; now those {units} can end in a loss." if units else
                " It was guarding your buy price; now this trade can end in a loss.")
    if reason == "BELOW_PLAN" and plan is not None and plan.stop is not None:
        return f" That is under your plan stop {_px(plan.stop)}: the loss can now be bigger than planned."
    if after is not None and after >= 0:
        return " A stop moved down gives back profit it had kept for you."
    if _within_plan(plan, new):
        return f" Still above the plan stop {_px(plan.stop)}."
    if reason == "AGAIN":
        return " Moved down again: each move adds to the loss if it is hit."
    return " A stop moved down adds to the loss you chose when you placed it."


def moves_reason(trip, moves: list, plan: Optional[Plan], first: bool) -> Optional[str]:
    """[O24g] Why the stops moved down in one read are worth a message: the
    most serious of their reasons (GUARD, then BELOW_PLAN, then FIRST). The
    read is judged as one change, so a move is never dropped because another
    in the same read was looked at first. ``moves``: {"old", "new"}."""
    reasons = {lowered_reason(trip, m["old"], m["new"], plan, first) for m in moves}
    return next((r for r in ("GUARD", "BELOW_PLAN", "FIRST", "AGAIN") if r in reasons), None)


def _held_moves(trip, moves: list) -> list:
    """(move, units) for the units held: each stop's units, at most what is left."""
    left, used = trip.open_qty, []
    for move in moves:
        take = min(int(move["units"]), left)
        if take > 0:
            used.append((move, take))
            left -= take
    return used


def _moves_why(reason: str, plan: Optional[Plan], used: list, trip, *, after: Optional[float] = None) -> str:
    """[O24g] ``_lowered_why`` for several moves: which of them gave up the buy price, or went under the plan stop."""
    held = trip.open_qty
    if reason == "GUARD":
        guard = (trip.entry or 0.0) * (1 - GUARD_TOLERANCE)
        gave = [(m, u) for m, u in used if m["old"] >= guard > m["new"]]
        units = sum(u for _m, u in gave)
        many = len(gave) > 1
        return (f" Your stop{'s' if many else ''} at {_triggers([{'trigger': m['old']} for m, _u in gave])} "
                f"{'were' if many else 'was'} guarding your buy price; now "
                f"{'this trade' if units >= held else f'those {units}'} can end in a loss.")
    if reason == "BELOW_PLAN" and plan is not None and plan.stop is not None:
        below = [m for m, _u in used if m["new"] < plan.stop - 1e-9]
        return (f" {_triggers([{'trigger': m['new']} for m in below])} {'are' if len(below) > 1 else 'is'} under your "
                f"plan stop {_px(plan.stop)}: the loss can now be bigger than planned.")
    if after is not None and after >= 0:
        return " Stops moved down give back profit they had kept for you."
    if used and _within_plan(plan, min(m["new"] for m, _u in used)):
        return f" Still above the plan stop {_px(plan.stop)}."                 # [N08-L1]
    return " Stops moved down add to the loss you chose when you placed them."


def moved_text(trip, moves: list, reason: str = "FIRST", plan: Optional[Plan] = None, *,
               cover: Optional[Cover] = None) -> str:
    """[O24g] Stops moved down in one read (modified, a GTT changed, or one
    replaced): every move, and the result if they are hit, on the units they
    sell (each stop's own units, at most what is held). ``moves``: {"id",
    "old", "new", "units"}."""
    used = _held_moves(trip, moves)
    if len(used) == 1:
        move, units = used[0]
        return lowered_text(trip, move["old"], move["new"], reason, plan, units=units, cover=cover, stop_id=move["id"])
    held = trip.open_qty
    qty = sum(u for _m, u in used)
    old = sum(m["old"] * u for m, u in used) / qty
    new = sum(m["new"] * u for m, u in used) / qty
    before, after = _result_for(trip, old, qty), _result_for(trip, new, qty)
    each = [f"{_px(m['old'])} → {_px(m['new'])} for {u}" for m, u in used]
    on = f"on your {held}" if qty >= held else f"on those {qty} of your {held}"
    line = (f"⚠️ {_name(trip)}: you moved {len(used)} stops down: {', '.join(each[:-1])} and {each[-1]}. If they are "
            f"hit, {on}: {_signed(after)} instead of {_signed(before)}.")
    if qty < held:
        line += _rest_note(cover, [m["id"] for m, _u in used], held - qty)
    return line + _moves_why(reason, plan, used, trip, after=after)


def _average_trigger(stops: list) -> float:
    units = sum(int(s["units"]) for s in stops)
    return sum(s["trigger"] * int(s["units"]) for s in stops) / units if units else min(s["trigger"] for s in stops)


def changed_text(trip, gone: list, added: list, reason: str = "FIRST", plan: Optional[Plan] = None) -> str:
    """[O24f] Several stops taken away and new ones placed within
    REPLACE_WINDOW, lower on average: the change they make together. No new
    stop is paired with an old one (that would be a guess); the results are
    at each set's average trigger (by units), on the units both cover."""
    held = trip.open_qty
    qty = min(sum(int(s["units"]) for s in gone), sum(int(s["units"]) for s in added), held)
    before = _result_for(trip, _average_trigger(gone), qty)
    after = _result_for(trip, _average_trigger(added), qty)
    on = f"on your {held}" if qty >= held else f"on {qty} of your {held}"
    new = f"new ones at {_triggers(added)}" if len(added) > 1 else f"a new one at {_triggers(added)}"
    return (f"⚠️ {_name(trip)}: your stops changed: {_triggers(gone)} cancelled, {new}. If they are "
            f"hit, {on}: about {_signed(after)} instead of about {_signed(before)}."
            + _lowered_why(reason, plan, qty if qty < held else None, after=after,
                           new=min(float(s["trigger"]) for s in added) if added else None))


def removed_text(holding, why: dict, plan: Optional[Plan], quote: Optional[dict] = None,
                 set_at: Optional[datetime] = None, *, now: Optional[datetime] = None) -> str:
    """[O24c] Units that had a stop and no longer have one. ``why``: {"kind":
    CANCELLED | SOLD | GTT_GONE | FIRED_CANCELLED | GONE, "trigger", "sold",
    "via" (GTT: [O24f] a GTT that fired)}."""
    name, trigger = _name(holding), why.get("trigger")
    kind = why.get("kind")
    if kind == "SOLD" and why.get("via") == "GTT":
        line = (f"⚠️ {name}: your GTT at {_px(trigger)} fired and sold {why.get('sold')}; the other "
                f"{holding.open_qty} have no stop now.")
    elif kind == "SOLD":
        line = (f"⚠️ {name}: your stop at {_px(trigger)} sold {why.get('sold')}; the {holding.open_qty} still held "
                f"have no stop.")
    elif kind == "FIRED_CANCELLED":
        line = (f"⚠️ {name}: your GTT at {_px(trigger)} fired, but its sell order was cancelled before it sold. No "
                f"other stop is in Zerodha: nothing limits this trade's loss now.")
    elif kind == "GTT_GONE":
        line = (f"⚠️ {name}: your GTT at {_px(trigger)} is no longer active and no other stop is in Zerodha. "
                f"Nothing limits this trade's loss now.")
    elif kind == "CANCELLED":
        line = (f"⚠️ {name}: your stop at {_px(trigger)} is cancelled and no other stop is in Zerodha. Nothing "
                f"limits this trade's loss now.")
    else:
        line = (f"⚠️ {name}: your stop at {_px(trigger)} is no longer waiting and no other stop is in Zerodha. "
                f"Nothing limits this trade's loss now.")
    return line + _count_note(holding) + plan_stop_line(holding, plan, quote, set_at=set_at, now=now)


def unfilled_text(holding, fired: dict, quote: Optional[dict] = None, now: Optional[datetime] = None) -> str:
    """[O24c] A stop that fired and has not sold: the price is under its limit.
    [O25M] The bid is said only from a current quote (``quote_freshness``)."""
    what = "GTT" if fired.get("kind") == "GTT" else "stop"
    limit = fired.get("limit")
    line = (f"🚨 {_name(holding)}: your {what} triggered at {_px(fired['trigger'])}, but its sell "
            f"order{f' (limit {_px(limit)})' if limit else ''} has not filled: {fired['pending']} of "
            f"{holding.open_qty} still to sell.")
    bid = (quote or {}).get("bid")
    if bid and quote_freshness(quote, now) != "FRESH":
        line += " The last bid I read is not current: check the bid in Zerodha."
    elif bid and limit and bid < limit:
        line += (f" The bid is {_px(bid)}, under your limit: it sells only at {_px(limit)} or better."
                 f"{_sell_now(holding, quote)} To sell now, the limit has to come down to the bid.")
    elif bid:
        line += f" The bid is {_px(bid)}."
    else:
        line += " The price could not be read now."
    return line


def _cover_note(cover: Optional[Cover], held: int) -> str:
    """[O24d] After an add: how much of the new size a stop covers ("" when all of it, or unknown)."""
    if cover is None or cover.state not in ("PARTIAL", "ABSENT"):
        return ""
    protected = cover.covered + cover.exiting
    return f" A stop covers {protected} of the {held} now held." if protected else " No stop order covers them yet."


def added_text(holding, *, added: int, added_px: float, first_px: Optional[float], plan: Optional[Plan],
               loss_before: Optional[float], quote: Optional[dict] = None, cover: Optional[Cover] = None,
               now: Optional[datetime] = None, rule: str = "") -> str:
    """[O24c] A new buy order on an open trade: the new size and what the plan stop now costs. [N06] ``rule``: the
    Sentinel's own rule on adding (partner_sentinel.ADD_RULE), said when this buy is under the first one."""
    under = (f", under your first buy at {_px(first_px)}" if first_px and added_px < first_px - 1e-9 else "")
    line = (f"➕ You added {added} to {_name(holding)} at {_px(added_px)}{under}: now "
            f"{holding.open_qty} at {_px(holding.entry)}.{_count_note(holding)}")
    covers = _cover_note(cover, holding.open_qty)
    if (plan is None or plan.stop is None) and cover is not None and cover.state == "FULL" and cover.stops:
        return line + (f" Your SL at {_triggers(cover.stops)} covers all {holding.open_qty}: if it sells there, about "
                       f"{_signed(_result_at_stops(holding, cover.stops))} with charges.")
    if plan is None or plan.stop is None:
        paid = (holding.entry or 0.0) * holding.open_qty
        line += f" At risk now: the whole {_amt(paid)}" + (f" (it was {_amt(loss_before)})." if loss_before else ".")
        return line + covers
    if level_state(plan.stop, quote, now) == "CROSSED":
        return line + plan_stop_line(holding, plan, quote, now=now) + covers
    loss = -_result_at(holding, plan.stop)
    line += f" If the plan stop {_px(plan.stop)} sells: about −{_amt(loss)} with charges"
    line += f" (it was −{_amt(loss_before)})." if loss_before is not None else "."
    if under:
        line += " Buying more of a falling option makes the loss at the stop bigger."
        if rule:
            line += f" {rule}"
    return line + covers


def _order_value(row: dict) -> Optional[float]:
    """[N03-R1] What a priced buy order costs (its limit price x quantity); None for a market order (no price)."""
    price = zerodha._num(row.get("price")) or 0.0
    qty = int(zerodha._num(row.get("quantity")) or 0)
    return round(price * qty, 2) if price > 0 and qty > 0 else None


def refused_text(row: dict, rows: list, still_open: Optional[int], *, cash: Optional[float] = None,
                 usual: Optional[float] = None, unprotected: str = "", in_trades: Optional[float] = None) -> str:
    """[O26c] A buy refused for funds also says what share of the day's cash it was, and the usual share.
    [O29] ``unprotected``: for a refused stop, what the trade has now (``_b_refused``).

    [N03-R1] Zerodha's "margin required" is its whole check, not this buy's price: it also counts the open
    trades (``in_trades``: what was paid for what is held now). Nov 2: five buys of 37-61% of the cash were each
    told "more than all of your cash in one trade". The share is said only for a priced (limit) order, from its
    own price; a market order has none."""
    from partner_insights import _MARGIN, refusal_plain
    side = "buy" if row["transaction_type"] == "BUY" else "sell"
    why = refusal_plain(row, rows) or (row.get("status_message") or "no reason given").strip()
    line = f"❗ Zerodha refused your {side} order on {_option(row['tradingsymbol'])}: {why}"
    if not line.endswith("."):
        line += "."
    if side == "sell" and still_open:
        line += f" The trade ({still_open}) is still open.{unprotected}"
    found = _MARGIN.search(str(row.get("status_message") or "")) if side == "buy" else None
    if found:
        if in_trades and in_trades > 0:
            line += (f" That figure is not this buy alone: it also counts your open trades (about "
                     f"{_amt(in_trades)} paid for them).")
        own = _order_value(row)
        if own and cash:
            line += f" This buy alone was about {_amt(own)}, {own / cash:.0%} of your {_amt(cash)} cash"
            line += f"; your usual is {usual:.0%}." if usual else "."
    return line


def _to_close(now: Optional[datetime]) -> str:
    """[N03-C1] The time left to the derivatives close, counted when the message is built (Nov 2: a CLOSE sent
    at 15:30 still said "20 minutes"). Without ``now``, the 20 minutes of the first warning."""
    from partner_broker_sync import CLOSE_MIN, close_min
    cm = CLOSE_MIN if now is None else close_min(now)      # [SN329] 15:45 from 2026-12-07
    close = f"{cm // 60}:{cm % 60:02d}"
    if now is None:
        return f"20 minutes to the {close} close"
    local = now.astimezone(IST)
    left = cm * 60 - (local.hour * 3600 + local.minute * 60 + local.second)
    minutes = max(left // 60, 0)
    if minutes < 1:
        return f"Under a minute to the {close} close"
    return f"{minutes} minute{'s' if minutes != 1 else ''} to the {close} close"


def close_text(trip, *, expiry_today: bool, theta_day: Optional[float], expires_next: Optional[date] = None,
               value: Optional[float] = None, now: Optional[datetime] = None) -> str:
    """[O29] ``expires_next``: the option expires on the next weekday's close, said instead of a day's decay; the
    decay of one day is never more than what the option is worth now (``value``). Oct 28: "time decay is about
    ₹46,725 a day" on 380 of a SENSEX put worth about ₹42,000 and expiring the next day."""
    line = f"⏳ {_to_close(now)} and you still hold {_name(trip)} ({trip.open_qty})."
    if expiry_today:
        line += (" It expires today: after the close it is settled in cash at its in-the-money value, "
                 "and an option out of the money ends at zero.")
    elif trip.product == "MIS":
        line += " As MIS, Zerodha squares it off near the close and charges for it."
    elif expires_next is not None:
        line += (f" As NRML it stays open overnight, and it expires at the next session's close ({expires_next:%d %b}):"
                 f" an option out of the money then ends at zero")
        line += f". It is worth about {_amt(value)} now." if value else "."
    else:
        line += " As NRML it stays open overnight"
        decay = abs(theta_day) * trip.open_qty if theta_day else None
        if decay and value:
            decay = min(decay, value)
        line += f": time decay is about {_amt(decay)} a day on it." if decay else "."
    return line


def _next_weekday(day: date) -> date:
    """The next Monday-to-Friday date (a holiday between is not known here)."""
    day += timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day


# [N06c] Short: what it watches, and the one thing to send. Owner: "long long paragraph with market on reading is
# impossible".
WATCH_ON_TEXT = ("✅ Trade watch on until {close}: stops missing, moved or not selling, refused orders, a trade "
                 f"under its plan stop, and each {DAY_STEP:.0%} of cash the day loses or gives back. Messages only: "
                 "nothing is placed for you.\n🔎 Before a buy, send the option, e.g. 76700 ce.")
PROMPT_TEXT = ("🌅 Good morning. Log in to Zerodha to switch on today's trade watch: I'll message you when a buy "
               "has no stop, when a stop is moved down, cancelled or does not sell, and when Zerodha refuses an "
               "order. Messages only: nothing is ever placed for you.")
RECONNECT_TEXT = ("🔌 The trade watch stopped (the system restarted) and needs your Zerodha login again. "
                  "Your orders are untouched.")
# [N04-C] A restart in the session that kept the login (partner_broker_sync.restore_session).
RESTORED_TEXT = ("🔌 The trade watch restarted and is on again; your login was kept. Changes you made while it was "
                 "off are not told one by one: check your stops in Zerodha.")
# A button's answer is cut at 190 characters (partner_fill_capture._answer; Telegram allows 200).
# [N06c] The answer to a tap on an old "Quiet today" button: the button is gone and nothing is muted.
QUIET_GONE = "Quiet was removed: every watch message keeps coming. To silence the chat, mute it in Telegram."
# [O24f] The watch cannot see part of the book (``_health``), and then can again.
BLIND_TEXT = {
    "orders": ("⚠️ The trade watch cannot read your Zerodha orders since {since} (it tries every 5 s). Until it can, "
               "it cannot warn you about your trades. Your orders at Zerodha are not affected."),
    "positions": ("⚠️ The trade watch cannot read your Zerodha positions since {since}. Until it can, an option you "
                  "hold from an earlier day is not watched, and what you hold is counted from today's orders."),
    "gtts": ("⚠️ The trade watch cannot read your GTTs since {since}, so it cannot tell whether {names} {has} a stop: "
             "your SL orders do not cover all of {it}. Until it can, it does not warn you about {it}."),
}
READ_NAMES = {"orders": "Zerodha orders", "positions": "Zerodha positions", "gtts": "GTTs"}
BACK_TEXT = ("✅ The trade watch can read your {what} again (it could not from {since} to {now}). It checks what "
             "changed meanwhile now.")


def login_keyboard(label: str) -> Optional[dict]:
    return zerodha.review_keyboard(label)


# ---------------------------------------------------------------------------
# market data: the partner's key when it has it, else the owner's
# ---------------------------------------------------------------------------

class Market:
    """Quotes and candles for the watch (injected in tests)."""

    def __init__(self) -> None:
        self.partner_ok: Optional[bool] = None     # None: not tried today
        self.day: Optional[str] = None

    def roll(self, day: str) -> None:
        if day != self.day:
            self.day, self.partner_ok = day, None

    async def _partner(self, path: str, params: dict):
        if self.partner_ok is False:
            return None
        try:
            data = await zerodha._read(path, params=params)
        except zerodha.BrokerError as exc:
            if exc.code in ("PermissionException", "http_403", "InputException"):
                logger.info("partner_watch_partner_market_data_unavailable code=%s", exc.code)
                self.partner_ok = False
                return None
            raise
        self.partner_ok = True
        return data

    async def quote(self, contracts: list) -> dict:
        """{tradingsymbol: {"bid", "ask", "ltp", "bid_qty", "ask_qty", "quote_at", "trade_at", "received_at"}}."""
        out: dict = {}
        names = {f"{c.segment}:{c.tradingsymbol}": c for c in contracts}
        try:
            data = await self._partner("/quote", {"i": list(names)})
        except zerodha.BrokerError as exc:
            logger.warning("partner_watch_quote_failed source=partner code=%s", exc.code)
            data = None
        if data:
            received = datetime.now(IST)
            for name, quote in (data or {}).items():
                if name in names:
                    out[names[name].tradingsymbol] = _top(quote, received)
            return out
        try:
            import main as _main
            kite = _main.kite
            if not getattr(kite, "access_token", None):
                return out
            quotes, _timing = await kite.get_quote_with_timing([c.token for c in contracts], priority="management")
        except Exception as exc:
            logger.warning("partner_watch_quote_failed source=owner err=%s", type(exc).__name__)
            return out
        received = datetime.now(IST)
        for contract in contracts:
            quote = (quotes or {}).get(int(contract.token)) or (quotes or {}).get(str(contract.token))
            if quote:
                out[contract.tradingsymbol] = _top(quote, received)
        return out

    async def candles(self, contract, interval: str, start: datetime, end: datetime) -> Optional[pd.DataFrame]:
        """Candles indexed by naive IST bar start (open, high, low, close, volume)."""
        fmt = "%Y-%m-%d %H:%M:%S"
        start_s, end_s = start.astimezone(IST).strftime(fmt), end.astimezone(IST).strftime(fmt)
        try:
            data = await self._partner(f"/instruments/historical/{int(contract.token)}/{interval}",
                                       {"from": start_s, "to": end_s})
        except zerodha.BrokerError as exc:
            logger.warning("partner_watch_candles_failed source=partner code=%s", exc.code)
            data = None
        if data and data.get("candles"):
            frame = pd.DataFrame([row[:6] for row in data["candles"]],
                                 columns=["ts", "open", "high", "low", "close", "volume"])
            stamps = pd.to_datetime(frame.pop("ts"))
            if stamps.dt.tz is not None:
                stamps = stamps.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
            frame.index = stamps
            return frame.astype(float)
        try:
            import main as _main
            frame = await _main.kite.get_intraday_by_token(int(contract.token), start_s, end_s, interval=interval)
        except Exception as exc:
            logger.warning("partner_watch_candles_failed source=owner err=%s", type(exc).__name__)
            return None
        if frame is None or frame.empty:
            return None
        frame = frame.copy()
        index = pd.DatetimeIndex(frame.index)
        if index.tz is not None:
            index = index.tz_convert("Asia/Kolkata").tz_localize(None)
        frame.index = index
        return frame


def _stamp(value) -> Optional[str]:
    if isinstance(value, datetime):
        return (value.astimezone(IST) if value.tzinfo else IST.localize(value)).isoformat()
    parsed = zerodha.kite_time(value) if value else None
    return parsed.isoformat() if parsed else None


def _top(quote: dict, received: Optional[datetime] = None) -> dict:
    """[O24c] Best bid and ask with their quantities, the LTP, the exchange's
    quote and last-trade times, and when we received it. [O24d] Also the
    bids shown ([price, quantity], best first), for what selling a whole
    holding would get."""
    depth = quote.get("depth") or {}

    def best(side):
        levels = depth.get(side) or []
        price = float(levels[0].get("price") or 0) if levels else 0.0
        qty = int(levels[0].get("quantity") or 0) if levels else 0
        return (price, qty) if price > 0 else (None, None)

    bid, bid_qty = best("buy")
    ask, ask_qty = best("sell")
    bids = [[float(level.get("price") or 0), int(level.get("quantity") or 0)] for level in depth.get("buy") or []]
    return {"bid": bid, "ask": ask, "ltp": float(quote.get("last_price") or 0) or None, "bid_qty": bid_qty,
            "ask_qty": ask_qty, "bids": [b for b in bids if b[0] > 0 and b[1] > 0],
            "quote_at": _stamp(quote.get("timestamp")), "trade_at": _stamp(quote.get("last_trade_time")),
            "received_at": (received or datetime.now(IST)).isoformat()}


def _mid(quote: Optional[dict]) -> Optional[float]:
    if not quote:
        return None
    if quote.get("bid") and quote.get("ask"):
        return (quote["bid"] + quote["ask"]) / 2
    return quote.get("ltp")


def contract_of(exchange: str, symbol: str):
    """The option's contract from the morning books, with its segment."""
    try:
        from fno_underlyings import SPECS, get_instruments_for
        for name, spec in SPECS.items():
            if spec.segment != exchange:
                continue
            contract = get_instruments_for(name).by_symbol.get(symbol)
            if contract is not None:
                return _Contract(contract, spec.segment, get_instruments_for(name))
    except Exception as exc:
        logger.warning("partner_watch_book_lookup_failed err=%s", type(exc).__name__)
    return None


class _Contract:
    """A book contract with its segment (quote names are SEGMENT:SYMBOL)."""

    def __init__(self, contract, segment: str, book) -> None:
        self._c, self.segment, self.book = contract, segment, book

    def __getattr__(self, name):
        return getattr(self._c, name)

    def front_future(self, today: date) -> Optional["_Contract"]:
        future = self.book.front_future(today)
        return _Contract(future, self.segment, self.book) if future is not None else None


# ---------------------------------------------------------------------------
# storage
# ---------------------------------------------------------------------------

def _retryable(state: Optional[str], error: Optional[str]) -> bool:
    """[O24c] Provably not delivered, so safe to send again (``partner_bot.provably_unsent``)."""
    from partner_bot import provably_unsent
    return provably_unsent(state, error)


def _who(subject) -> tuple:
    if subject is None:
        return None, None, None
    return subject.exchange, subject.tradingsymbol, getattr(subject, "position_key", None)


async def _get_state(db_path: str, key: str) -> Optional[str]:
    async with aiosqlite.connect(db_path) as db:
        row = await (await db.execute("SELECT value FROM partner_watch_state WHERE key=?", (key,))).fetchone()
    return row[0] if row else None


async def _set_state(db_path: str, key: str, value: str, now: datetime) -> None:
    async with aiosqlite.connect(db_path) as db:
        await db.execute("INSERT INTO partner_watch_state(key,value,updated_at) VALUES(?,?,?) ON CONFLICT(key) DO "
                         "UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
                         (key, value, now.isoformat()))
        await db.commit()


@dataclass
class _Entry:
    """[O24d] One message in the outbox, as read for sending."""
    key: str
    kind: str
    context: Optional[str]
    attempts: int
    outcome: Optional[str]
    error: Optional[str]
    created_at: str
    last_attempt_at: Optional[str]
    episode: Optional[str]
    detected_at: Optional[str]
    event_at: Optional[str]


# [O24d] The sender: one at a time. ``pending``: something may still be due
# (True after a start, so what a restart left is looked at).
_outbox: dict = {"task": None, "again": False, "pending": True}


def _now() -> datetime:
    """The watch's clock: the last tick's time plus the time since (the
    tests drive the tick's time)."""
    if _state.clock is None:
        return datetime.now(IST)
    at, mono = _state.clock
    return at + timedelta(seconds=max(_time.monotonic() - mono, 0.0))


async def _enqueue_many(db_path: str, day: str, items: list, now: datetime, by: Optional[str] = None) -> int:
    """[O24d] Put messages in the outbox, each once: its key is its identity
    (the trade, the order, the incident). ``items``: (key, kind, subject,
    context, event_at, episode). The text is built when it is sent, from the
    book read then (``_build``). Returns how many were new."""
    fresh = [item for item in items if item[0] not in _state.enqueued]
    if not fresh:
        return 0
    async with aiosqlite.connect(db_path) as db:
        new = await _insert_outbox(db, day, fresh, now, by)
        await db.commit()
    _noted(fresh, new)
    return len(new)


async def _insert_outbox(db, day: str, items: list, now: datetime, by: Optional[str] = None) -> list:
    """[O24e] Write outbox rows on an open connection; the caller commits
    (so a plan version and its message go in one transaction). The keys
    that were new. [O24g] ``by``: the tick that found them (poll | stream)."""
    new = []
    for key, kind, subject, context, event_at, episode in items:
        exchange, symbol, position = _who(subject)
        cursor = await db.execute(
            "INSERT OR IGNORE INTO partner_watch_messages(message_key,session_date,kind,exchange,tradingsymbol,"
            "position_key,created_at,sent,text,summary,attempts,outcome,event_at,detected_at,context,episode,"
            "priority,detected_by) VALUES(?,?,?,?,?,?,?,0,'',NULL,0,?,?,?,?,?,?,?)",
            (key, day, kind, exchange, symbol, position, now.isoformat(), QUEUED,
             event_at.isoformat() if event_at else None, now.isoformat(), json.dumps(context, default=str),
             episode, PRIORITY.get(kind, 5), by))
        if cursor.rowcount == 1:
            new.append(key)
    return new


def _noted(items: list, new: list) -> None:
    """After a commit: the keys are in the outbox; new ones wake the sender."""
    _state.enqueued.update(item[0] for item in items)
    if new:
        _outbox["pending"] = _outbox["again"] = True


async def _enqueue(db_path: str, key: str, day: str, kind: str, subject, now: datetime, *, context: dict,
                   event_at: Optional[datetime] = None, episode: Optional[str] = None) -> bool:
    return bool(await _enqueue_many(db_path, day, [(key, kind, subject, context, event_at, episode)], now))


def _kick() -> asyncio.Task:
    """[O24d] Start sending what is due. A sender already running takes
    another look before it stops."""
    loop = asyncio.get_running_loop()
    task = _outbox["task"]
    if task is not None and not task.done() and task.get_loop() is loop:
        _outbox["again"] = True
        return task
    _outbox["again"] = False
    task = background_tasks.spawn(_drain(settings.DB_PATH), name="partner_watch_outbox", loop=loop)
    task.add_done_callback(_drain_done)
    _outbox["task"] = task
    return task


def _flush() -> None:
    """[O24d] A tick that reads no book (outside the session, no login, a
    failed read) still sends what is due: a login prompt to retry, or what a
    restart left. A message about a trade waits for a fresh book read
    (``_build``). A tick that reads the book starts the sender only after its
    view is built, so nothing due goes out on the read before it."""
    if _outbox["pending"]:
        _kick()


def _drain_done(task: asyncio.Task) -> None:
    if task.cancelled():
        _outbox["pending"] = True         # stopped part-way (a shutdown): look again on the next start or tick
    elif task.exception() is not None:
        _outbox["pending"] = True
        logger.error("partner_watch_delivery_failed err=%s", type(task.exception()).__name__)


async def _drain(db_path: str) -> int:
    """[O24d] Send what is due, most urgent first. A retry not due yet, or a
    message waiting for a fresh book read, keeps the outbox pending: the next
    tick (every 5 s, all day) looks again."""
    sent = 0
    for _round in range(MAX_ATTEMPTS + 2):
        _outbox["again"] = False
        entries = await _due(db_path, _now())
        await _prefetch(entries, _now())
        waiting = again = False
        for entry in entries:
            status = await _deliver(db_path, entry, _now())
            sent += status == SENT
            waiting = waiting or status in (WAIT, LATER, RETRY)
            again = again or (status == RETRY and RETRY_GAP <= timedelta(0))
        if not (_outbox["again"] or again):
            _outbox["pending"] = waiting
            return sent
    _outbox["pending"] = True
    return sent


async def _due(db_path: str, now: datetime) -> list:
    """Today's messages that may still go: queued, or provably unsent with tries left."""
    await init_partner_watch_db(db_path)
    async with aiosqlite.connect(db_path) as db:
        rows = await (await db.execute(
            "SELECT message_key, kind, context, attempts, outcome, error, created_at, last_attempt_at, episode, "
            "detected_at, event_at FROM partner_watch_messages WHERE session_date=? AND sent=0 AND outcome IN "
            "('queued','unsent_connect','rate_limited','rejected','refreshing') AND attempts<? "
            "ORDER BY priority, created_at",
            (now.date().isoformat(), MAX_ATTEMPTS))).fetchall()
    entries = [_Entry(*row) for row in rows]
    return [e for e in entries if e.outcome in (QUEUED, REFRESHING) or _retryable(e.outcome, e.error)]


async def _close(db_path: str, key: str, outcome: str) -> None:
    async with aiosqlite.connect(db_path) as db:
        await db.execute("UPDATE partner_watch_messages SET outcome=? WHERE message_key=?", (outcome, key))
        await db.commit()


async def _deliver(db_path: str, entry: _Entry, now: datetime) -> str:
    """[O24d] One message: expired (past LIFETIME_SEC),
    WAIT (no fresh book read to build it from), superseded (no longer true:
    not sent), or sent with the text built now. Telegram's own outcome is
    kept; a provably unsent one is tried again RETRY_GAP later, rebuilt."""
    created, last = _dt(entry.created_at), _dt(entry.last_attempt_at)
    if created is not None and now - created > timedelta(seconds=LIFETIME_SEC.get(entry.kind, 300)):
        await _close(db_path, entry.key, "expired")
        logger.info("partner_watch_expired kind=%s key=%s attempts=%d", entry.kind, entry.key, entry.attempts)
        return DONE
    if entry.outcome != QUEUED and last is not None and now - last < RETRY_GAP:
        return LATER
    if entry.kind == "CHECK":
        # [O25M] A check's prices are current for QUOTE_FRESH after they were read. Past that (a retry, a slow first
        # send, a restart) the text is never sent: it is worked out again beside the sender. The row stays due
        # (REFRESHING) until what replaces it is in the outbox, so a restart meanwhile works it out again.
        if entry.outcome == REFRESHING and entry.key in _refreshing:
            return LATER
        outdated = _outdated_check(entry, now)
        if outdated is None and entry.outcome == REFRESHING:
            outdated = {}
        if outdated is not None:
            await _close(db_path, entry.key, REFRESHING)
            logger.info("partner_watch_check_outdated key=%s attempts=%d", entry.key, entry.attempts)
            _refresh_later(db_path, entry, outdated, now)
            return DONE
    # [O24e] Building awaits prices and the database, and a newer book read can arrive meanwhile: the message is
    # sent only if the view it was built from is still the latest, checked after the build and again after the
    # row is marked; otherwise it is built again from the newer view.
    for _try in range(BUILD_TRIES):
        view = _state.view
        try:
            built = await _build(db_path, entry, now, view)
        except Exception as exc:      # a message that cannot be built now waits (and expires); never the tick
            logger.warning("partner_watch_build_failed kind=%s key=%s err=%s", entry.kind, entry.key,
                           type(exc).__name__)
            return WAIT
        if built == WAIT:
            return WAIT
        if not _still(entry, view):
            now = _now()
            continue
        if built is None:
            await _close(db_path, entry.key, "superseded")
            logger.info("partner_watch_superseded kind=%s key=%s", entry.kind, entry.key)
            return DONE
        text, summary, keyboard = built
        await _mark(db_path, entry, text, summary, now)
        if _still(entry, view):
            break
        await _unmark(db_path, entry)
        now = _now()
    else:
        logger.info("partner_watch_build_again_later kind=%s key=%s", entry.kind, entry.key)
        return WAIT                   # the book kept changing while it was built: the next tick tries again
    if entry.kind == "CHECK":
        # [O26c] Building and marking awaited the database: prices that went past valid_until meanwhile are not
        # sent either. The row as it was, then worked out again as above, from prices read now.
        late = _now()
        outdated = _outdated_check(entry, late)
        if outdated is not None:
            await _unmark(db_path, entry)
            await _close(db_path, entry.key, REFRESHING)
            logger.info("partner_watch_check_outdated key=%s attempts=%d at_send=1", entry.key, entry.attempts)
            _refresh_later(db_path, entry, outdated, late)
            return DONE
    from partner_bot import send_partner_result
    kind = f"watch_{entry.kind.lower()}"
    if (entry.kind == "DAY" and summary == "give-back stop"
            and text.partition("\n")[0] == profit_protection.GIVEBACK_PROFIT_HEADLINE):
        result = await send_partner_result(text, kind=kind, large_heading=True, stop_lead_in=entry.attempts == 0)
    elif entry.kind == "LEVEL":
        # [PL01] The level text (bold for a warning), then its sticker once the text is acknowledged.
        meta = pnl_levels.PARTNER.get(_level_name(entry))
        result = await send_partner_result(text, kind=kind, bold=bool(meta and meta.bold),
                                           sticker_after=meta.sticker if meta else None,
                                           sticker_emoji=meta.emoji if meta else None)
    elif entry.kind == "LOTS":
        result = await send_partner_result(text, kind=kind, bold=True, sticker_after=lot_promise.STICKER,
                                           sticker_emoji=lot_promise.STICKER_EMOJI)
    else:
        result = await send_partner_result(text, kind=kind, reply_markup=keyboard)
    delivered = bool(result.delivered)
    state = getattr(result, "state", None) or ("acknowledged" if delivered else "failed")
    error = getattr(result, "error", None)
    acked = datetime.now(IST)
    async with aiosqlite.connect(db_path) as db:
        await db.execute("UPDATE partner_watch_messages SET sent=?, outcome=?, error=?, sent_at=?, message_id=? "
                         "WHERE message_key=?",
                         (int(delivered), state, error, acked.isoformat() if delivered else None,
                          getattr(result, "message_id", None), entry.key))
        await db.commit()
    event, detected = _dt(entry.event_at), _dt(entry.detected_at)
    logger.info("partner_watch_message kind=%s key=%s state=%s detect_s=%s queue_s=%s", entry.kind, entry.key, state,
                f"{(detected - event).total_seconds():.1f}" if event and detected else "-",
                f"{(now - detected).total_seconds():.1f}" if detected else "-")
    if delivered:
        _state.delivered += 1
        return SENT
    return RETRY if _retryable(state, error) else DONE


def _still(entry: _Entry, view) -> bool:
    """[O24e] Whether the view a message was built from is still the latest (fixed texts need none)."""
    return entry.kind in ALWAYS_SENT or _state.view is view


async def _mark(db_path: str, entry: _Entry, text: str, summary: Optional[str], now: datetime) -> None:
    """The row is "attempting" (with its text) before the send: a crash after it is never repeated."""
    async with aiosqlite.connect(db_path) as db:
        await db.execute("UPDATE partner_watch_messages SET attempts=attempts+1, outcome='attempting', text=?, "
                         "summary=?, last_attempt_at=? WHERE message_key=?",
                         (text, summary, now.isoformat(), entry.key))
        await db.commit()


async def _unmark(db_path: str, entry: _Entry) -> None:
    """[O24e] Not sent after all (a newer view came): the row as it was."""
    async with aiosqlite.connect(db_path) as db:
        await db.execute("UPDATE partner_watch_messages SET attempts=?, outcome=?, last_attempt_at=? "
                         "WHERE message_key=?", (entry.attempts, entry.outcome, entry.last_attempt_at, entry.key))
        await db.commit()


async def _build(db_path: str, entry: _Entry, now: datetime, view=None):
    """[O24d] The message from a book read (``view``, the latest when the
    build starts): (text, summary, keyboard); None when it is no longer true
    (the trade closed, a stop is back, the size changed...); WAIT when there
    is no fresh read to build it from."""
    try:
        context = json.loads(entry.context or "null")
    except ValueError:
        context = None
    if not isinstance(context, dict):
        return None
    if entry.kind in ALWAYS_SENT:
        return context.get("text") or "", context.get("summary"), context.get("keyboard")
    if (view is None or view.day != now.date().isoformat() or now - view.at > VIEW_FRESH
            or (_state.tick_at is not None and view.at < _state.tick_at)):
        return WAIT                       # no book read, or the last tick's is still being read
    builder = _BUILDERS.get(entry.kind)
    return await builder(db_path, context, view, now) if builder else None


_QUOTED = ("PLAN", "ADDED", "NO_STOP", "PARTIAL", "REMOVED", "UNFILLED", "BROKEN")


async def _prefetch(entries: list, now: datetime) -> None:
    """[O24d] One quote read for the holdings the due messages are about (a
    quote from the last 15 s is used as it is)."""
    view, market = _state.view, _state.market
    if view is None or market is None:
        return
    wanted: dict = {}
    for entry in entries:
        holding = view.holding(entry.episode) if entry.kind in _QUOTED and entry.episode else None
        if holding is None or holding.tradingsymbol in wanted:
            continue
        cached = _state.quotes.get(holding.tradingsymbol)
        if cached and now - cached["looked_at"] <= QUOTE_FRESH:
            continue
        contract = contract_of(holding.exchange, holding.tradingsymbol)
        if contract is not None:
            wanted[holding.tradingsymbol] = contract
    if wanted:
        await _quotes(market, list(wanted.values()), now)


def _meta(row) -> dict:
    version, computed_at, reason, qty, entry, bought, sold, buy_ids, plan_json = row
    return {"version": version, "computed_at": computed_at, "reason": reason, "qty": qty, "entry": entry,
            "bought": bought, "sold": sold, "buy_ids": json.loads(buy_ids), "plan": Plan(**json.loads(plan_json))}


_META_COLS = "version, computed_at, reason, qty, entry, bought, sold, buy_ids, plan_json"


async def _store_plan(db_path: str, trip: Trip, plan: Plan, now: datetime, reason: str, *,
                      announce: Optional[tuple] = None, day: Optional[str] = None, by: Optional[str] = None) -> dict:
    """[O24c] Add a plan version. The first ("BUY") is never replaced: when
    one is stored already, it is returned instead. [O24e] ``announce``: its
    message (an outbox item), written in the same transaction, so a plan is
    never stored without the message it owes (a failed write leaves
    neither, and the plan is tried again)."""
    async with aiosqlite.connect(db_path) as db:
        latest = await (await db.execute(
            f"SELECT {_META_COLS} FROM partner_watch_plan_versions WHERE position_key=? ORDER BY version DESC LIMIT 1",
            (trip.key,))).fetchone()
        if latest is not None and reason == "BUY":
            meta = _meta(latest)
        else:
            version = (latest[0] if latest else 0) + 1
            values = (trip.key, version, now.date().isoformat(), trip.exchange, trip.tradingsymbol, now.isoformat(),
                      reason, plan.qty, plan.entry, trip.bought, trip.sold, json.dumps(list(trip.buys)),
                      json.dumps(asdict(plan)))
            await db.execute("INSERT INTO partner_watch_plan_versions(position_key,version,session_date,exchange,"
                             "tradingsymbol,computed_at,reason,qty,entry,bought,sold,buy_ids,plan_json) "
                             "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", values)
            meta = _meta(values[1:2] + values[5:])
        new = await _insert_outbox(db, day or now.date().isoformat(), [announce], _now(), by) if announce else []
        await db.commit()
    if announce:
        _noted([announce], new)
    return meta


async def _load_meta(db_path: str, key: str) -> Optional[dict]:
    async with aiosqlite.connect(db_path) as db:
        row = await (await db.execute(
            f"SELECT {_META_COLS} FROM partner_watch_plan_versions WHERE position_key=? ORDER BY version DESC LIMIT 1",
            (key,))).fetchone()
    return _meta(row) if row else None


async def plan_versions(db_path: str, key: str) -> list:
    """Every version of a trade's plan, the first first."""
    await init_partner_watch_db(db_path)
    async with aiosqlite.connect(db_path) as db:
        rows = await (await db.execute(
            f"SELECT {_META_COLS} FROM partner_watch_plan_versions WHERE position_key=? ORDER BY version",
            (key,))).fetchall()
    return [_meta(row) for row in rows]


async def _plan_for(db_path: str, holding, day: str) -> tuple[Optional[Plan], Optional[datetime]]:
    """The latest plan for a holding (its trade's, else the day's latest on that option) and when it was set."""
    meta = _state.planned.get(holding.position_key) if holding.position_key else None
    if meta is None and holding.position_key:
        meta = await _load_meta(db_path, holding.position_key)
    if meta is None:
        async with aiosqlite.connect(db_path) as db:
            row = await (await db.execute(
                f"SELECT {_META_COLS} FROM partner_watch_plan_versions WHERE session_date=? AND exchange=? AND "
                "tradingsymbol=? ORDER BY computed_at DESC, version DESC LIMIT 1",
                (day, holding.exchange, holding.tradingsymbol))).fetchone()
        meta = _meta(row) if row else None
    if meta is None:
        return None, None
    return meta["plan"], _dt(meta["computed_at"])


async def messages_between(db_path: str, first_day: str, last_day: str) -> list:
    """The watch's recorded messages in the window (for the review), oldest first."""
    await init_partner_watch_db(db_path)
    async with aiosqlite.connect(db_path) as db:
        rows = await (await db.execute(
            "SELECT message_key, session_date, kind, exchange, tradingsymbol, position_key, created_at, sent, summary "
            "FROM partner_watch_messages WHERE session_date>=? AND session_date<=? AND sent=1 ORDER BY created_at",
            (first_day, last_day))).fetchall()
    cols = ("message_key", "session_date", "kind", "exchange", "tradingsymbol", "position_key", "created_at", "sent",
            "summary")
    return [dict(zip(cols, row)) for row in rows]


# ---------------------------------------------------------------------------
# the tick
# ---------------------------------------------------------------------------

@dataclass
class _Guard:
    """[O24c] One holding's protection over time. [O24d] One per trade (its
    episode), remembered in partner_watch_state so that a restart still knows
    what covered it."""
    since: datetime                 # from when the units held need a stop (the newest buy order's first fill)
    held: int
    state: Optional[str] = None
    state_at: Optional[datetime] = None
    covered_once: bool = False
    full_once: bool = False
    stops: list = field(default_factory=list)      # the waiting stops when it was last covered
    full_ids: list = field(default_factory=list)   # their ids when it was last fully covered
    lowered_told: bool = False                     # its first stop move down was told
    saved: Optional[str] = None                    # what partner_watch_state holds for it
    # [O24f] For replacements (``_track_stops``): the stops at the last look, and within REPLACE_WINDOW the stops
    # taken away and the stops placed (each with "at"). ``tracked``: ``seen`` is a real look (not a new guard's).
    seen: list = field(default_factory=list)
    withdrawn: list = field(default_factory=list)
    fresh: list = field(default_factory=list)
    tracked: bool = False

    def memory(self) -> str:
        return json.dumps({"covered_once": self.covered_once, "full_once": self.full_once, "stops": self.stops,
                           "full_ids": self.full_ids, "lowered_told": self.lowered_told, "seen": self.seen,
                           "withdrawn": self.withdrawn, "fresh": self.fresh, "tracked": self.tracked},
                          sort_keys=True)


@dataclass
class View:
    """[O24d] One tick's reconciled book. Every message is built from the
    latest one just before it is sent."""
    day: str
    at: datetime
    rows: list
    trips: list
    holdings: list
    covers: dict = field(default_factory=dict)     # holding key -> Cover
    gtts: Optional[list] = None                    # [O24e] the GTT list when read within GTT_REFRESH, else None
    positions: Optional[list] = None               # [O24f] Zerodha's positions (None: not read within POSITIONS_MAX_AGE)
    carried_known: bool = False                    # [O24f] the overnight positions were read today

    def holding(self, episode: Optional[str]) -> Optional[Holding]:
        return next((h for h in self.holdings if _episode(self.day, h) == episode), None)


def _episode(day: str, holding) -> str:
    """[O24d] The trade a message is about: its round trip (keyed by the
    opening buy's order id), else the holding Zerodha shows; with the day, so
    a position carried in is a new one each day."""
    key = getattr(holding, "position_key", None)
    return f"{day}:{key}" if key else f"{day}:zerodha:{holding.hkey}"


@dataclass
class _State:
    day: Optional[str] = None
    trading_day: Optional[bool] = None
    login_at: Optional[str] = None
    seeded: bool = False
    orders: dict = field(default_factory=dict)        # order_id -> (status, trigger, filled)
    stop_trigger: dict = field(default_factory=dict)  # order_id -> its trigger while it waited
    carried: list = field(default_factory=list)
    carried_known: bool = False
    cash: Optional[float] = None
    cash_tries: int = 0
    cash_at: Optional[datetime] = None                # [O29] when the cash was last read (or a refresh failed)
    profit_choice_day: Optional[str] = None
    profit_choice: Optional[float] = None
    gb_day: Optional[str] = None                      # [SN121] the give-back stop's day, best and last told best
    gb_best: float = 0.0
    gb_told: float = 0.0
    profit_bars: dict = field(default_factory=dict)  # future symbol -> (five-minute boundary, candles)
    trades: Optional[list] = None
    fills_sig: Optional[tuple] = None
    trades_complete: bool = False
    positions: Optional[list] = None
    positions_at: Optional[datetime] = None
    differs: set = field(default_factory=set)         # holdings whose count Zerodha does not confirm
    gtts: Optional[list] = None
    gtts_at: Optional[datetime] = None
    gtts_tried_at: Optional[datetime] = None
    quotes: dict = field(default_factory=dict)        # tradingsymbol -> the last quote (with "looked_at")
    looks_at: Optional[datetime] = None
    looks_task: Optional[asyncio.Task] = None
    planned: dict = field(default_factory=dict)       # trip key -> the latest plan version (``_meta``)
    plan_tasks: dict = field(default_factory=dict)    # trip key -> the task computing its first plan
    plan_tries: dict = field(default_factory=dict)    # trip key -> plans started
    guards: dict = field(default_factory=dict)        # episode -> _Guard
    fired_seen: dict = field(default_factory=dict)    # order_id -> when it was first seen fired and unfilled
    exit_seen: dict = field(default_factory=dict)     # [O24e] exit-size message key -> when first seen
    close_checked: set = field(default_factory=set)   # episodes
    enqueued: set = field(default_factory=set)        # message keys already in the outbox
    view: Optional[View] = None
    market: Optional[Market] = None
    clock: Optional[tuple] = None                     # (the last tick's time, its monotonic time)
    tick_at: Optional[datetime] = None                # the last tick (its view is the one to build from)
    delivered: int = 0
    size_shares: Optional[list] = None                # the usual-size history before today
    last_tick_ms: Optional[float] = None
    unread: dict = field(default_factory=dict)        # [O24f] read -> its first failure since it last worked
    detected_by: Optional[str] = None                 # [O24g] the tick now running: poll | stream
    blind: dict = field(default_factory=dict)         # [O24f] read -> the failure the partner was told of (BLIND)
    trip_sigs: dict = field(default_factory=dict)     # [O26] trip key -> what its stored row was written from
    above: set = field(default_factory=set)           # [N06c] episodes whose price was read over their plan stop
    # [N09] the coach: the partner's own rule for the day, the record before today, armed range breaks
    rule_day: Optional[str] = None
    rule: Optional[dict] = None                       # {"trades": n | None, "stop": share | None}; {} = no rule
    habits: Optional[tuple] = None                    # (day, partner_habits.record before it)
    gameplan_task: Optional[asyncio.Task] = None
    breaks_day: Optional[str] = None
    breaks: dict = field(default_factory=dict)        # underlying -> the armed break (``_arm_break``)
    break_checked: Optional[datetime] = None          # the five-minute boundary last looked at
    break_task: Optional[asyncio.Task] = None
    coach_bars: dict = field(default_factory=dict)    # future symbol -> (five-minute boundary, candles)
    line_bars: dict = field(default_factory=dict)     # [HL01] future symbol -> (five-minute boundary, today's candles)
    line_checked: Optional[datetime] = None           # [HL01] the five-minute boundary the exit lines were judged at
    line_task: Optional[asyncio.Task] = None
    signs_bars: dict = field(default_factory=dict)    # [EQ01] future symbol -> (minute, today's 1-minute candles)
    signs_normal: dict = field(default_factory=dict)  # [EQ01] (future symbol, day) -> the normal 5-minute move
    headsup_day: Optional[str] = None                 # [N09b] the day the owner's heads-up went
    headsup_task: Optional[asyncio.Task] = None
    headsup_retry_at: Optional[datetime] = None
    levels: Optional[pnl_levels.Levels] = None        # [PL01] the day's P&L levels (also in partner_watch_state)
    owner_tasks: set = field(default_factory=set)     # [PL01] the owner's level messages being sent
    lots: Optional[lot_promise.Told] = None           # [LP01] the day's lot-promise memory (also in partner_watch_state)
    lot_sizes: dict = field(default_factory=dict)     # [LP01] tradingsymbol -> lot size (0: not known yet)
    lots_owner: list = field(default_factory=list)    # [LP01] the owner's lot messages still to send, in order
    lots_task: Optional[asyncio.Task] = None
    locks: dict = field(default_factory=dict)         # [PX01] episode -> partner_profit_lock.Lock (best bid since the buy)
    lock_task: Optional[asyncio.Task] = None


_state = _State()
_market = Market()


def reset() -> None:
    """Forget the in-memory watch (tests; a new day; a new login). [O24d]
    The outbox is in the database: what is still due is sent from the next
    book read, rebuilt."""
    global _state
    for task in [*_state.plan_tasks.values(), _state.looks_task, _state.gameplan_task, _state.break_task,
                 _state.line_task, _state.lock_task,
                 _state.headsup_task]:
        if task is not None and not task.done():
            try:
                task.cancel()
            except RuntimeError:          # its loop is gone (tests)
                pass
    _state = _State()
    _outbox["pending"] = True


async def settle() -> None:
    """Wait for the plans being computed, the looks being recorded and the
    messages being sent (tests, shutdown)."""
    loop = asyncio.get_running_loop()
    for _round in range(20):
        tasks = [t for t in [*_state.plan_tasks.values(), _state.looks_task, _state.gameplan_task,
                             _state.break_task, _state.headsup_task, _outbox["task"]]
                 if t is not None and not t.done() and t.get_loop() is loop]
        if not tasks:
            return
        await asyncio.gather(*tasks, return_exceptions=True)


async def _wait_within(tasks: list, cap: float, deadline: float) -> None:
    """Wait for tasks up to ``cap`` seconds, never past the tick's deadline."""
    loop = asyncio.get_running_loop()
    tasks = [t for t in tasks if t is not None and not t.done() and t.get_loop() is loop]
    left = min(cap, deadline - _time.monotonic())
    if tasks and left > 0:
        await asyncio.wait(tasks, timeout=left)


async def _book(path: str, deadline: Optional[float] = None):
    """[O24c] One read of the partner's book, bounded by READ_TIMEOUT_SEC.
    [O24d] And by what is left of the tick's budget: with less than
    MIN_READ_SEC left, an optional read waits for the next tick."""
    timeout = READ_TIMEOUT_SEC
    if deadline is not None:
        timeout = min(timeout, deadline - _time.monotonic())
        if timeout < MIN_READ_SEC:
            raise zerodha.BrokerError("budget", path)
    try:
        return await asyncio.wait_for(zerodha._read(path), timeout)
    except asyncio.TimeoutError as exc:
        raise zerodha.BrokerError("timeout", path) from exc


async def _is_trading_day(now: datetime) -> bool:
    if _state.trading_day is None:
        try:
            import main as _main
            _state.trading_day = bool(await _main.is_trading_day(now.date(), settings.DB_PATH))
        except Exception as exc:     # fail closed: no watch on an unknown day
            logger.warning("partner_watch_calendar_failed err=%s", type(exc).__name__)
            return False
    return _state.trading_day


async def _seed_cash(deadline: Optional[float] = None, now: Optional[datetime] = None) -> None:
    """The day's cash, read after the book; tried again (CASH_TRIES) while unknown.

    [O29] Once known, read again every CASH_REFRESH: money added during the day is cash too. Oct 27: ₹50,000 came in
    by 13:40 on ₹10,677, and every size and loss share after it was said against ₹10,677 ("200% of your cash" for a
    third of it). A refresh that fails keeps the last cash and is tried at the next refresh."""
    if _state.cash is None:
        if _state.cash_tries >= CASH_TRIES:
            return
    elif now is None or (_state.cash_at is not None and now - _state.cash_at < CASH_REFRESH):
        return
    try:
        account = zerodha.account_row(await _book("/user/margins/equity", deadline))
    except zerodha.BrokerError as exc:
        if exc.code == "TokenException":
            raise
        if exc.code != "budget":
            if _state.cash is None:
                _state.cash_tries += 1
            else:
                _state.cash_at = now
            logger.warning("partner_watch_cash_unread code=%s", exc.code)
        return
    from partner_insights import cash_of
    cash = cash_of(account) if account else None
    if _state.cash is None:
        _state.cash_tries += 1
        _state.cash = cash
    elif cash:
        _state.cash = cash
    _state.cash_at = now


def _trades_cover(rows: list, trades: Optional[list]) -> bool:
    """Whether the trade book shows every filled unit of the orders."""
    if trades is None:
        return False
    shown: dict = {}
    for trade in trades:
        shown[str(trade.get("order_id") or "")] = shown.get(str(trade.get("order_id") or ""), 0) + int(
            trade.get("quantity") or 0)
    return all(shown.get(str(r["order_id"]), 0) >= int(r.get("filled_quantity") or 0) for r in rows
               if int(r.get("filled_quantity") or 0) > 0)


async def _refresh_book(rows: list, now: datetime, deadline: Optional[float] = None) -> None:
    """[O24c] The trade book when a fill is new or not shown yet; Zerodha's
    positions after a new fill, every 30 s and while they differ.

    [O24d] A read that fails, or finds no budget left, keeps the last one and
    is tried on the next tick: the trade book only grows, and a fill newer
    than a positions read keeps the orders' count over it (``holdings_of``).
    A positions read older than POSITIONS_MAX_AGE confirms nothing."""
    sig = tuple(sorted((str(r["order_id"]), int(r.get("filled_quantity") or 0)) for r in rows
                       if int(r.get("filled_quantity") or 0) > 0))
    new_fill = sig != _state.fills_sig
    _state.fills_sig = sig
    if sig and (new_fill or not _state.trades_complete):
        try:
            _state.trades = list(await _book("/trades", deadline) or [])
            _state.trades_complete = _trades_cover(rows, _state.trades)
        except zerodha.BrokerError as exc:
            if exc.code == "TokenException":
                raise
            logger.warning("partner_watch_trades_unread code=%s", exc.code)
            _state.trades_complete = False
    if (new_fill or _state.differs or not _state.carried_known or _state.positions_at is None
            or now - _state.positions_at >= POSITIONS_EVERY):
        try:
            positions = zerodha.option_positions(await _book("/portfolio/positions", deadline))
        except zerodha.BrokerError as exc:
            if exc.code == "TokenException":
                raise
            logger.warning("partner_watch_positions_unread code=%s", exc.code)
            _read_failed("positions", exc.code, now)
        else:
            _state.positions, _state.positions_at = positions, now
            _state.unread.pop("positions", None)
            if not _state.carried_known:
                _state.carried = [p for p in positions if p["overnight_quantity"] > 0]
                _state.carried_known = True
    if _state.positions_at is not None and now - _state.positions_at > POSITIONS_MAX_AGE:
        _state.positions, _state.positions_at = None, None


# [O24g] One tick at a time: the scheduler's (every PARTNER_WATCH_POLL_SEC) skips while another runs; one the
# order stream wakes waits for it. ``again``: a wake came while the woken tick was running.
_tick: dict = {"lock": None, "loop": None, "woken": None, "again": False, "last": 0.0}


def _tick_lock() -> asyncio.Lock:
    loop = asyncio.get_running_loop()
    if _tick["lock"] is None or _tick["loop"] is not loop:
        _tick["lock"], _tick["loop"] = asyncio.Lock(), loop
    return _tick["lock"]


async def watch_tick(now: Optional[datetime] = None, *, market: Optional[Market] = None,
                     woken: Optional[str] = None) -> dict:
    """One look at the partner's book (see the module doc). [O24d] Its reads
    and waits share TICK_BUDGET_SEC. It finds what to say and puts it in the
    outbox; the sender goes beside it, and the tick waits for it only within
    the budget. [O24g] One at a time (``_tick_lock``); ``woken``: the order
    stream asked for it (``wake``). Each tick's timing goes to the day's tick
    statistics (``_ticks``)."""
    lock = _tick_lock()
    if lock.locked() and woken is None:
        _ticks.note(_state.day, "SKIPPED", "busy", None, None)
        return {"status": "SKIPPED", "reason": "busy"}
    async with lock:
        _tick["last"] = _time.monotonic()
        result = await _watch_tick(now, market=market, woken=woken)
    if result.get("status") != "SKIPPED" or result.get("reason") not in ("disabled", "outside_session", "holiday"):
        _ticks.note(_state.day, result.get("status"), result.get("reason"), result.get("ms"), woken)
        await _ticks.save(settings.DB_PATH, _now())
    return result


def wake(reason: str = "order") -> None:
    """[O24g] Something changed at Zerodha (an order update on the stream):
    read the book now, not at the next 5 s tick. Wakes arriving while a
    woken tick runs are one more tick after it; woken ticks are WAKE_GAP_SEC
    apart (Kite's read limits)."""
    if not enabled():
        return
    _tick["again"] = True
    task = _tick["woken"]
    if task is not None and not task.done() and task.get_loop() is asyncio.get_running_loop():
        return
    _tick["woken"] = background_tasks.spawn(_woken(reason), name="partner_watch_woken")


async def _woken(reason: str) -> None:
    while _tick["again"]:
        _tick["again"] = False
        gap = WAKE_GAP_SEC - (_time.monotonic() - _tick["last"])
        if gap > 0:
            await asyncio.sleep(gap)
        try:
            await watch_tick(_now(), woken=reason)
        except Exception as exc:          # the 5 s tick goes on regardless
            logger.warning("partner_watch_woken_tick_failed err=%s", type(exc).__name__)


async def _watch_tick(now: Optional[datetime] = None, *, market: Optional[Market] = None,
                      woken: Optional[str] = None) -> dict:
    started = _time.monotonic()
    deadline = started + TICK_BUDGET_SEC
    now = (now or datetime.now(IST)).astimezone(IST)
    if not enabled():
        return {"status": "SKIPPED", "reason": "disabled"}
    db_path = settings.DB_PATH
    await init_partner_watch_db(db_path)
    day = now.date().isoformat()
    if _state.day != day:
        reset()
        _state.day = day
    _state.clock, _state.tick_at = (now, started), now
    market = market or (_state.market if woken else None) or _market
    market.roll(day)
    minute = now.hour * 60 + now.minute
    if not OPEN_MIN <= minute <= zerodha.close_min(now):
        _flush()
        return {"status": "SKIPPED", "reason": "outside_session"}
    if not await _is_trading_day(now):
        _flush()
        return {"status": "SKIPPED", "reason": "holiday"}
    if not zerodha.connected(now):
        await _reconnect_prompt(db_path, day, now)
        _flush()
        return {"status": "SKIPPED", "reason": "not_connected"}
    # [N04-C] A restart in the session kept the login: say the watch is back and what it could not see.
    restored = zerodha.take_restored()
    if (restored is not None and restored.astimezone(IST).date() == now.date()
            and OPEN_MIN <= restored.astimezone(IST).hour * 60 + restored.astimezone(IST).minute <= zerodha.close_min(now)):
        await _say(db_path, f"on:{day}:restored:{restored.isoformat()}", day, "WATCH_ON", RESTORED_TEXT, now)
    login = zerodha.status(now).get("login_at")
    if login != _state.login_at:
        reset()
        _state.day, _state.login_at, _state.clock, _state.tick_at = day, login, (now, started), now
    _state.market = market
    _state.detected_by = "stream" if woken else "poll"
    import partner_watch_stream
    partner_watch_stream.ensure()
    before = _state.delivered
    try:
        try:
            read_at = _time.monotonic()
            rows = zerodha.option_orders(await _book("/orders", deadline))
        except zerodha.BrokerError as exc:
            _read_failed("orders", exc.code, now)
            raise
        _ticks.orders_ms(_state.day, (_time.monotonic() - read_at) * 1000)
        _state.unread.pop("orders", None)
        await _refresh_book(rows, now, deadline)
        await _seed_cash(deadline, now)
    except zerodha.BrokerError as exc:
        logger.warning("partner_watch_read_failed code=%s", exc.code)
        await _enqueue_many(db_path, day, await _health(db_path, day, now), now)
        _flush()
        await _wait_within([_outbox["task"]], DELIVERY_INLINE_SEC, deadline)
        return {"status": "FAILED", "reason": exc.code}
    plans = await _events(db_path, day, rows, now, market, deadline)
    _state.seeded = True
    _state.orders = {r["order_id"]: (str(r.get("status") or "").upper(), zerodha._num(r.get("trigger_price")) or 0.0,
                                     int(r.get("filled_quantity") or 0)) for r in rows}
    await _wait_within(plans, PLAN_INLINE_SEC, deadline)
    await _wait_within([_outbox["task"]], DELIVERY_INLINE_SEC, deadline)
    await _wait_within([_state.looks_task], TICK_BUDGET_SEC, deadline)      # shadow only: whatever budget is left
    elapsed = (_time.monotonic() - started) * 1000
    _state.last_tick_ms = round(elapsed, 1)
    if elapsed > TICK_BUDGET_SEC * 1000 + 250:
        logger.warning("partner_watch_tick_slow ms=%.0f", elapsed)
    return {"status": "COMPLETED", "sent": _state.delivered - before, "ms": _state.last_tick_ms}


class _TickStats:
    """[O24g] This process's ticks for the day: how many, how they ended,
    how long they and the order-book read took, and the order stream's own
    numbers. Saved every TICK_STATS_EVERY to partner_watch_state as
    ``ticks:<day>:<process start>`` (a restart starts a new part), for
    partner_watch_report. Timings are kept up to TICK_SAMPLES."""

    def __init__(self) -> None:
        self.day: Optional[str] = None
        self.started = datetime.now(IST).isoformat()
        self.counts: dict = {}
        self.tick_ms: list = []
        self.read_ms: list = []
        self.saved_at: Optional[datetime] = None

    def _for(self, day: Optional[str]) -> bool:
        if day is None:
            return False
        if day != self.day:
            self.day, self.counts, self.tick_ms, self.read_ms, self.saved_at = day, {}, [], [], None
        return True

    def note(self, day: Optional[str], status: Optional[str], reason: Optional[str], ms: Optional[float],
             woken: Optional[str]) -> None:
        if not self._for(day):
            return
        name = f"{status}:{reason}" if reason else str(status)
        self.counts[name] = self.counts.get(name, 0) + 1
        if woken:
            self.counts["woken"] = self.counts.get("woken", 0) + 1
        if ms is not None and len(self.tick_ms) < TICK_SAMPLES:
            self.tick_ms.append(round(ms))

    def orders_ms(self, day: Optional[str], ms: float) -> None:
        if self._for(day) and len(self.read_ms) < TICK_SAMPLES:
            self.read_ms.append(round(ms))

    async def save(self, db_path: str, now: datetime, force: bool = False) -> None:
        if self.day is None or self.day != _state.day or (
                not force and self.saved_at is not None and now - self.saved_at < TICK_STATS_EVERY):
            return
        import partner_watch_stream
        value = json.dumps({"started": self.started, "counts": self.counts, "tick_ms": self.tick_ms,
                            "read_ms": self.read_ms, "stream": partner_watch_stream.stats()}, sort_keys=True)
        try:
            await _set_state(db_path, f"ticks:{self.day}:{self.started}", value, now)
            self.saved_at = now
        except Exception as exc:          # statistics never fail a tick
            logger.warning("partner_watch_tick_stats_failed err=%s", type(exc).__name__)


_ticks = _TickStats()


def _note_differences(holdings: list) -> None:
    """Remember (and log once) the holdings whose count Zerodha's positions do
    not confirm; the positions are read again on each tick while any differ."""
    differs = set()
    for holding in holdings:
        if holding.broker_qty is not None and holding.broker_qty != holding.orders_qty:
            seen = (holding.hkey, holding.orders_qty, holding.broker_qty)
            if seen not in _state.differs:
                logger.warning("partner_watch_holding_differs key=%s orders=%d zerodha=%d basis=%s", holding.hkey,
                               holding.orders_qty, holding.broker_qty, holding.basis)
            differs.add(seen)
    _state.differs = differs


def _holding_for(holdings: list, row: dict) -> Optional[Holding]:
    same = [h for h in holdings if h.exchange == row["exchange"] and h.tradingsymbol == row["tradingsymbol"]]
    return next((h for h in same if _same_product(row.get("product"), h)), None)


async def _events(db_path: str, day: str, rows: list, now: datetime, market: Market, deadline: float) -> list:
    """What this book read has to say. Protection first; then the view the
    messages are built from and the outbox; then the plans (returned: the
    tasks started) and the shadow looks."""
    fills = fills_of(rows, _state.trades)
    trips = trips_from_fills(fills, _state.carried, now.date())
    holdings = holdings_of(trips, _state.positions, _state.positions_at)
    _note_differences(holdings)
    seeded = _state.seeded
    out: list = []
    moves: dict = {}          # [O24g] holding key -> its SL orders modified down in this read (told with the guard)
    # 1. Refusals and stop moves are told only when seen happening (not from a book read after a restart). [O29] A
    # refusal on the first read is told when it is REFUSED_FIRST_READ recent (``_refused_just_now``).
    for row in rows:
        before = _state.orders.get(row["order_id"])
        status = str(row.get("status") or "").upper()
        if status == "REJECTED" and (before is None or before[0] != "REJECTED") and (
                seeded or _refused_just_now(row, now)):
            out.append(_refused(day, row, holdings, trips))
        trigger = zerodha._num(row.get("trigger_price")) or 0.0
        if row["transaction_type"] != "SELL" or status not in WAITING or trigger <= 0:
            continue
        old = _state.stop_trigger.get(row["order_id"])
        _state.stop_trigger[row["order_id"]] = trigger
        holding = _holding_for(holdings, row)
        if seeded and old is not None and trigger < old - 1e-6 and holding is not None:
            moves.setdefault(holding.hkey, []).append(
                {"id": f"kite:{row['order_id']}", "old": old, "new": trigger,
                 "units": min(_pending(row), holding.qty), "at": row.get("updated_at")})
    # 2. Protection, trade by trade; then [O24e] sell orders bigger than what is held, or with nothing held.
    if not _gtts_fresh(now, GTT_REFRESH) and _state.gtts_tried_at != now:
        await _read_gtts(now, deadline)
    covers = {}
    for holding in holdings:
        covers[holding.hkey] = await _guard(db_path, day, holding, rows, now, deadline, seeded, out,
                                            moves.get(holding.hkey))
    # 2b. [N06c] A trade under its plan stop with no stop of its own at or above it (BROKEN), once a trade.
    for holding in holdings:
        item = _broken_item(day, holding, covers.get(holding.hkey), now)
        if item is not None:
            out.append(item)
    found: list = []
    _exits(day, rows, _state.gtts if _gtts_fresh(now, GTT_REFRESH) else None, holdings, now, found)
    if _state.gtts_at != now and any(_counts_gtt(item) for item in found):
        # [O24g] A sell-order claim that counts a GTT is made only from a GTT list read in this tick (it is reused
        # for GTT_REFRESH, and a GTT deleted since was still in it). Without that read, those claims wait a tick.
        if _state.gtts_tried_at != now:
            await _read_gtts(now, deadline)
        if _state.gtts_at == now:
            found = []
            _exits(day, rows, _state.gtts, holdings, now, found)
        else:
            found = [item for item in found if not _counts_gtt(item)]
    out.extend(found)
    out.extend(await _health(db_path, day, now, holdings, covers))
    live = {_episode(day, h) for h in holdings}
    for key in [k for k in _state.guards if k not in live]:
        del _state.guards[key]
    # 3. The close.
    if now.hour * 60 + now.minute >= CLOSE_WARN_MIN:
        for holding in holdings:
            episode = _episode(day, holding)
            trip = getattr(holding, "trip", None)
            # [N05-C2] A buy made after the warning time gets its PLAN first: Nov 2, 15:30, the CLOSE note went
            # out 0.7 s before the PLAN for the same buy. Held until its plan is stored, at most 60 s.
            if (trip is not None and not trip.carried and trip.key not in _state.planned
                    and now - trip.first_at < timedelta(seconds=60)):
                continue
            if episode not in _state.close_checked:
                _state.close_checked.add(episode)
                out.append((f"close:{episode}", "CLOSE", holding, {"episode": episode}, None, episode))
    # 4. [O26] The day so far, once each time its loss passes another DAY_STEP of the day's cash: only the step
    # reached now (a jump past two steps is one message), its key the day and the step, so a restart repeats none.
    so_far = day_so_far(trips, _state.cash)
    profit = None
    if _profit_on() and so_far is not None and so_far["best"] > 0:
        await _load_profit_choice(db_path, day)
        profit = _profit_floor(so_far, trips)
    # [N09] With the coach, only the steps in COACH_DAY_STEPS are told (20%, 40%, 60%): the losing run and the
    # partner's own rule come first, and six identical updates on Nov 9 were read as noise.
    coach = _coach_on()
    told = (coach_step(so_far["step"]) if coach else so_far["step"]) if so_far is not None else 0
    if told > 0:
        out.append((f"day:{day}:{told}", "DAY", None, {"step": told, **({"coach": True} if coach else {})},
                    so_far["at"], None))
    # [SN121] The give-back stop: "stop for today" once a good day has given back 30% of its best. When it is due
    # it replaces the N04-B give-back steps for the same best (one message, the action first).
    stop_item = _giveback_item(day, so_far, holdings, now)
    stopped = (stop_item is not None or (_giveback_on() and _state.gb_day == day and _state.gb_told > 0
                                         and so_far is not None and so_far["best"] <= _state.gb_told + 1e-6))
    # [N07] While a profit floor is active, measure further warnings from that floor.
    # This catches a breached floor between the legacy cash-loss steps and avoids duplicate DAY messages.
    if profit is not None and so_far["net"] >= 0:
        marked = _profit_mark(holdings, now, so_far["net"])
        phase = _profit_phase(so_far["net"], marked, profit, _state.cash)
        out.append((f"profit:{day}:{phase}", "DAY", None, {"profit": phase}, now, None))
    # [N04-B] Without an active floor, retain the existing cash-based giveback messages.
    elif not stopped and so_far is not None and so_far["giveback"] > 0 and so_far["best_at"] is not None:
        best = so_far["best_at"].astimezone(IST).strftime("%H%M%S")
        out.append((f"day:{day}:gb:{best}:{so_far['giveback']}", "DAY", None,
                    {"giveback": so_far["giveback"], "best_at": so_far["best_at"].isoformat()}, so_far["at"], None))
    if stop_item is not None:
        out.append(stop_item)
    # [PL01] The P&L levels against the day's starting amount (+25/+50 up, back to +50/+25/+10, the start, -25/-50).
    out.extend(await _level_items(db_path, day, so_far, holdings, now))
    # [LP01] More than the promised lots after a buy (both are told), and back to them (only the owner).
    out.extend(await _lots_items(db_path, day, fills, now))
    # [EQ01] A pause after each losing sale, with the partner's record on buying again at once.
    out.extend(_pause_items(day, trips, now))
    # [PX01] The profit lock: one SELL once an open trade has risen and given part of it back (beside the tick).
    _check_locks(db_path, day, holdings, now)
    # [HL01] The open trades' armed exit lines, judged beside the tick once a five-minute bar has ended.
    _check_lines(db_path, day, now)
    # 4b. [N06] The Sentinel's own main trades as advice: its buys while fresh, its sales after a buy that was told.
    out.extend(await _sentinel_items(db_path, day, now, holdings))
    # 4c. [N09] The coach: the morning plan, the partner's own rule, a losing run, a range break.
    if coach:
        out.extend(await _coach_items(db_path, day, now, trips, so_far))
    # 4d. [N09b] Once a day, a heads-up to the owner (not the partner) when the day turns bad.
    if _headsup_on():
        _owner_headsup(db_path, day, now, trips, so_far)
    # The view every message is built from; then the outbox goes.
    _state.view = View(day=day, at=now, rows=rows, trips=trips, holdings=holdings, covers=covers,
                       gtts=_state.gtts if _gtts_fresh(now, GTT_REFRESH) else None, positions=_state.positions,
                       carried_known=_state.carried_known)
    await _enqueue_many(db_path, day, out, now, _state.detected_by)
    if _outbox["pending"]:
        _kick()
    # 5. Plans: a new trade's first plan beside the tick; later versions here.
    started = []
    held = {(h.exchange, h.tradingsymbol, h.product) for h in holdings}
    for trip in trips:
        if not trip.open_qty or trip.carried or (trip.exchange, trip.tradingsymbol, trip.product) not in held:
            continue
        meta = _state.planned.get(trip.key)
        task = _state.plan_tasks.get(trip.key)
        if (meta is None and task is not None and task.done() and not task.cancelled()
                and _state.plan_tries.get(trip.key, 0) < PLAN_TRIES):
            del _state.plan_tasks[trip.key]               # it failed (a database error): start it again
        if meta is None and trip.key not in _state.plan_tasks:
            try:
                meta = await _load_meta(db_path, trip.key)
            except Exception as exc:  # [O24e] read again next tick; the tick goes on
                logger.warning("partner_watch_plan_read_failed key=%s err=%s", trip.key, type(exc).__name__)
                continue
            if meta is not None:
                _state.planned[trip.key] = meta          # a restart: the plan stored before it
            else:
                holding = next((h for h in holdings if h.position_key == trip.key), None)
                started.append(_start_plan(db_path, day, trip, holding, trips, now, market))
                continue
        if meta is not None:
            try:
                await _revise(db_path, day, trip, meta, holdings, now, trips)
            except Exception as exc:  # [O24e] nothing stored: the change is seen again next tick; the tick goes on
                logger.warning("partner_watch_revise_failed key=%s err=%s", trip.key, type(exc).__name__)
    # 6. [O26] The day's trades, stored when one changes: exact results during the day, and the warnings a check
    # would have given at each buy (scored later by partner_watch_score). A failed write is tried on the next tick.
    try:
        await _store_trips(db_path, day, trips, now, rows)
    except Exception as exc:
        logger.warning("partner_watch_trips_write_failed err=%s", type(exc).__name__)
    # 7. The shadow looks, beside the tick.
    if (holdings and (_state.looks_at is None or now - _state.looks_at >= LOOK_EVERY)
            and (_state.looks_task is None or _state.looks_task.done())):
        _state.looks_at = now
        _state.looks_task = background_tasks.spawn(_record_looks(db_path, day, holdings, now, market),
                                                   name="partner_watch_looks")
    return started


def _refused_just_now(row: dict, now: datetime) -> bool:
    """[O29] Oct 28: the partner's two stop orders for options held overnight were refused at 09:15:00, the market
    opening under their triggers, before the watch's first read of the day; a refusal on that read was never told.
    One this recent is told now. After a restart the outbox already has a refusal told before it (its key), so it is
    not sent twice."""
    at = _dt(row.get("updated_at")) or _dt(row.get("placed_at"))
    return at is not None and -timedelta(minutes=1) <= now - at <= REFUSED_FIRST_READ  # Zerodha's clock may lead


def _refused(day: str, row: dict, holdings: list, trips: list) -> tuple:
    holding = _holding_for(holdings, row)
    subject = holding or next((t for t in reversed(trips) if t.exchange == row["exchange"]
                               and t.tradingsymbol == row["tradingsymbol"]), None) or Trip(
        key=str(row["order_id"]), exchange=row["exchange"], tradingsymbol=row["tradingsymbol"], product="",
        first_at=_dt(row.get("placed_at")) or _now())
    episode = _episode(day, holding) if holding is not None else None
    return (f"refused:{row['order_id']}", "REFUSED", subject, {"order_id": str(row["order_id"])},
            _dt(row.get("updated_at")) or _dt(row.get("placed_at")), episode)


async def _quotes(market: Market, contracts: list, now: datetime) -> dict:
    try:
        got = await asyncio.wait_for(market.quote(contracts), QUOTE_TIMEOUT_SEC)
    except Exception as exc:          # a missing price leaves levels unchecked; it never fails the tick
        logger.warning("partner_watch_quote_unread err=%s", type(exc).__name__)
        _state.unread.setdefault("quotes", now)
        return {}
    _state.unread.pop("quotes", None)
    for symbol, quote in (got or {}).items():
        _state.quotes[symbol] = dict(quote, looked_at=now)
    return {symbol: _state.quotes[symbol] for symbol in got or {}}


async def _price_now(holding, now: datetime) -> Optional[dict]:
    """[O24c] The option's quote, read now unless one from the last 15 s is
    at hand; None when it cannot be read (an older one is not used)."""
    cached = _state.quotes.get(holding.tradingsymbol)
    if cached and now - cached["looked_at"] <= QUOTE_FRESH:
        return cached
    market = _state.market
    contract = contract_of(holding.exchange, holding.tradingsymbol) if market is not None else None
    if contract is None:
        return None
    return (await _quotes(market, [contract], now)).get(holding.tradingsymbol)


async def _guard_for(db_path: str, episode: str, holding: Holding, now: datetime) -> _Guard:
    """The trade's guard: in memory, else what partner_watch_state kept of it (a restart), else new."""
    since = _since(holding, now)
    guard = _state.guards.get(episode)
    if guard is None:
        guard = _Guard(since=since, held=holding.qty)
        saved = await _get_state(db_path, f"guard:{episode}")
        try:
            kept = json.loads(saved) if saved else {}
        except ValueError:
            kept = {}
        if isinstance(kept, dict):
            guard.covered_once = bool(kept.get("covered_once"))
            guard.full_once = bool(kept.get("full_once"))
            guard.stops = list(kept.get("stops") or [])
            guard.full_ids = list(kept.get("full_ids") or [])
            guard.lowered_told = bool(kept.get("lowered_told"))
            guard.seen = list(kept.get("seen") or [])
            guard.withdrawn = list(kept.get("withdrawn") or [])
            guard.fresh = list(kept.get("fresh") or [])
            guard.tracked = bool(kept.get("tracked"))
            guard.saved = saved
        _state.guards[episode] = guard
    elif holding.qty > guard.held:
        guard.since, guard.held = max(guard.since, since), holding.qty     # new units need their own stop
    else:
        guard.held = holding.qty
    return guard


async def _save_guard(db_path: str, episode: str, guard: _Guard, now: datetime) -> None:
    memory = guard.memory()
    if memory != guard.saved:
        await _set_state(db_path, f"guard:{episode}", memory, now)
        guard.saved = memory


def _plain(values: dict) -> dict:
    return {k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in values.items()}


async def _guard(db_path: str, day: str, holding: Holding, rows: list, now: datetime, deadline: float,
                 seeded: bool, out: list, moves: Optional[list] = None) -> Cover:
    """[O24c] One holding's protection: told when it is missing, partial,
    lost, lowered by a replacement, or fired without filling.

    [O24d] Per trade. Each message's key names the trade and the incident
    (the size, or the stops lost), so a later trade in the same option, or a
    second loss of cover in one trade, is told too; a repeat within one
    incident is not. Returns the cover (for the view).

    [O24g] ``moves``: the holding's SL orders modified down in this read.
    With its GTTs modified down and a stop replaced lower, they are told in
    one message (``_lowered``)."""
    episode = _episode(day, holding)
    guard = await _guard_for(db_path, episode, holding, now)
    moves = list(moves or [])
    fresh = _state.gtts_at is not None and now - _state.gtts_at < GTT_EVERY
    cover = cover_of(holding, rows, _state.gtts if fresh else None)
    if cover.state == "UNKNOWN" and not fresh and _state.gtts_tried_at != now:
        await _read_gtts(now, deadline)           # once a tick, shared by the holdings
        cover = cover_of(holding, rows, _state.gtts)
    _unfilled(episode, holding, cover, now, out)
    if cover.state == "UNKNOWN":
        if moves:                     # an SL order moved down is seen in the orders alone
            item = await _lowered(db_path, day, holding, moves, now)
            if item is not None:
                out.append(item)
        return cover                  # the GTTs could not be read: nothing is claimed; read again next tick
    if cover.state != guard.state:
        guard.state, guard.state_at = cover.state, now
    moved = _track_stops(guard, holding, cover, rows, now, baseline=not seeded)
    if seeded:
        first = not guard.lowered_told            # every move of this read is part of the trade's first, or none is
        moves += [{"id": after["id"], "old": before["trigger"], "new": after["trigger"],
                   "units": min(int(after["units"]), holding.qty)} for before, after in moved]
        found = _replacement(guard, holding)
        if found is not None and found[0] == "MOVE":
            moves.append(found[1])
        items = [await _lowered(db_path, day, holding, moves, now, first=first) if moves else None,
                 await _changed(db_path, day, holding, found[1], found[2], now, first=first)
                 if found is not None and found[0] == "CHANGED" else None]
        out.extend(item for item in items if item is not None)
    if cover.state in COVERED:
        guard.covered_once = True
        if cover.stops:
            guard.stops = [dict(s) for s in cover.stops]
        if cover.state == "FULL":
            guard.full_once, guard.full_ids = True, sorted(s["id"] for s in cover.stops)
    await _save_guard(db_path, episode, guard, now)
    if now - guard.state_at < COVER_GRACE:
        return cover
    claim = _cover_claim(episode, holding, guard, cover, rows, now)
    if claim is not None and claim[0] not in _state.enqueued and _state.gtts_at != now:
        # [O24g] "No stop" is claimed only from a GTT list read in this tick: the list is reused for GTT_EVERY, and a
        # GTT placed since the last read was not in it. One read a tick; without it the claim waits for the next.
        if _state.gtts_tried_at != now:
            await _read_gtts(now, deadline)
        if _state.gtts_at != now:
            return cover
        fresh = cover_of(holding, rows, _state.gtts)
        if fresh.state != cover.state:
            return fresh                  # a GTT changed it: the next read goes on from there
        cover, claim = fresh, _cover_claim(episode, holding, guard, fresh, rows, now)
    if claim is not None:
        out.append(claim)
    return cover


def _cover_claim(episode: str, holding: Holding, guard: _Guard, cover: Cover, rows: list,
                 now: datetime) -> Optional[tuple]:
    """The REMOVED, NO_STOP or PARTIAL message a lasting loss of cover owes (an outbox item), or None."""
    held, protected = holding.qty, cover.covered + cover.exiting
    base = {"episode": episode, "held": held}
    if cover.state == "ABSENT" and guard.covered_once:
        lost = ",".join(sorted(s["id"] for s in guard.stops)) or "stop"
        why = _lost_why(guard.stops, rows, holding, _state.gtts)
        return (f"removed:{episode}:{lost}", "REMOVED", holding, base | {"why": _plain(why)}, why.get("at"),
                episode)
    if cover.state == "ABSENT" and now - guard.since >= NO_STOP_AFTER:
        return f"nostop:{episode}:{held}", "NO_STOP", holding, base, guard.since + NO_STOP_AFTER, episode
    if cover.state == "PARTIAL" and now - guard.since >= NO_STOP_AFTER:
        now_ids = {s["id"] for s in cover.stops}
        lost = [i for i in guard.full_ids if i not in now_ids] if guard.full_once else []
        tail = f"lost:{','.join(lost)}" if lost else str(protected)
        return (f"partial:{episode}:{held}:{tail}", "PARTIAL", holding, base,
                max(guard.since + NO_STOP_AFTER, guard.state_at), episode)
    return None


def _gtts_fresh(now: datetime, within: timedelta) -> bool:
    return _state.gtts_at is not None and now - _state.gtts_at < within


def _sell_products(rows: list, gtts: Optional[list]) -> set:
    """[O24f] (exchange, option, product) of every sell order waiting: SL
    orders, open sells, and active GTT sell legs."""
    out = set()
    for row in rows:
        status = str(row.get("status") or "").upper()
        if row["transaction_type"] == "SELL" and _pending(row) and (status in WAITING or status == "OPEN"):
            out.add((row["exchange"], row["tradingsymbol"], str(row.get("product") or "").upper()))
    for gtt in gtts or []:
        condition = gtt.get("condition") or {}
        if str(gtt.get("status") or "").lower() != "active":
            continue
        for leg in gtt.get("orders") or []:
            if str(leg.get("transaction_type") or "").upper() == "SELL":
                out.add((str(condition.get("exchange") or "").upper(), str(condition.get("tradingsymbol") or "").upper(),
                         str(leg.get("product") or "").upper()))
    return out


def _exits(day: str, rows: list, gtts: Optional[list], holdings: list, now: datetime, out: list) -> None:
    """[O24e] Sell orders that together would sell more than is held
    (EXCESS), or that wait on an option not held at all (ORPHAN): what is
    sold beyond the holding is a new short sale. Told once it has lasted
    COVER_GRACE (a stop replaced by placing the new one first is not told).
    Without a fresh GTT list only the orders are counted.

    [O24f] By exchange, option and product throughout: Kite keeps a position
    per product, so a holding of one product never hides a sell of another
    (PRODUCT: an MIS sell on NRML units opens an MIS short). An option with
    no holding of any product is one ORPHAN message for all its sells."""
    held = {(h.exchange, h.tradingsymbol, h.product) for h in holdings}
    held_options = {(h.exchange, h.tradingsymbol) for h in holdings}
    sells = _sell_products(rows, gtts)
    live = set()

    def due(key: str) -> Optional[datetime]:
        live.add(key)
        seen = _state.exit_seen.setdefault(key, now)
        return seen if now - seen >= COVER_GRACE else None

    for holding in holdings:
        exits = exits_of(rows, gtts, holding.exchange, holding.tradingsymbol, holding.product)
        if sum(e["units"] for e in exits) <= holding.qty:
            continue
        episode = _episode(day, holding)
        ids = ",".join(sorted(e["id"] for e in exits))
        key = f"excess:{episode}:{holding.qty}:{ids}"
        if (seen := due(key)) is not None:
            out.append((key, "EXCESS", holding, {"episode": episode, "held": holding.qty, "ids": ids}, seen,
                        episode))
    for exchange, symbol in sorted({(e, s) for e, s, _p in sells} - held_options):
        exits = exits_of(rows, gtts, exchange, symbol, None)
        if not exits:
            continue
        ids = ",".join(sorted(e["id"] for e in exits))
        key = f"orphan:{day}:{exchange}:{symbol}:{ids}"
        if (seen := due(key)) is not None:
            subject = SimpleNamespace(exchange=exchange, tradingsymbol=symbol, position_key=None)
            out.append((key, "ORPHAN", subject, {"option": [exchange, symbol], "ids": ids}, seen, None))
    for exchange, symbol, product in sorted(sells):
        if not product or (exchange, symbol) not in held_options or (exchange, symbol, product) in held:
            continue
        exits = [e for e in exits_of(rows, gtts, exchange, symbol, product) if e.get("product") == product]
        if not exits:
            continue
        ids = ",".join(sorted(e["id"] for e in exits))
        key = f"product:{day}:{exchange}:{symbol}:{product}:{ids}"
        if (seen := due(key)) is not None:
            subject = SimpleNamespace(exchange=exchange, tradingsymbol=symbol, position_key=None)
            out.append((key, "PRODUCT", subject, {"option": [exchange, symbol, product], "ids": ids}, seen, None))
    for key in [k for k in _state.exit_seen if k not in live]:
        del _state.exit_seen[key]


def _counts_gtt(item: tuple) -> bool:
    """[O24g] An EXCESS, ORPHAN or PRODUCT claim, new to the outbox, that counts a GTT."""
    return item[0] not in _state.enqueued and "gtt:" in str((item[3] or {}).get("ids") or "")


def _since(holding: Holding, now: datetime) -> datetime:
    """From when the units held need a stop: the newest buy order's first fill (now for a carried or unmatched holding)."""
    trip = holding.trip
    if trip is None or trip.carried or not trip.buys:
        return now
    return max(b["at"] for b in trip.buys.values())


async def _read_gtts(now: datetime, deadline: Optional[float] = None) -> None:
    """The GTT list. [O24f] A read skipped for want of the tick's budget keeps
    the last list (its age still decides what it can confirm)."""
    _state.gtts_tried_at = now
    try:
        _state.gtts = list(await _book("/gtt/triggers", deadline) or [])
        _state.gtts_at = now
        _state.unread.pop("gtts", None)
    except zerodha.BrokerError as exc:
        if exc.code == "budget":
            return
        logger.warning("partner_watch_gtts_unavailable code=%s", exc.code)
        _state.gtts, _state.gtts_at = None, None
        _read_failed("gtts", exc.code, now)


def _read_failed(read: str, code: Optional[str], now: datetime) -> None:
    """[O24f] A read that failed (not one skipped for the budget, nor a lost
    login: that has its own message): from when it has been failing."""
    if code not in ("budget", "TokenException", "not_connected"):
        _state.unread.setdefault(read, now)


async def _health(db_path: str, day: str, now: datetime, holdings: Optional[list] = None,
                  covers: Optional[dict] = None) -> list:
    """[O24f] What the partner should know about the watch itself (outbox
    items, fixed texts): BLIND once a read it needs has failed for
    BLIND_AFTER (the orders always; the positions while the overnight list
    is unknown; the GTTs while a holding's protection is UNKNOWN), and BACK
    when a read that BLIND was sent for works again. A short failure is not
    told. ``holdings`` None: the orders could not be read, so only they are
    looked at."""
    items = []
    for read, told in list(_state.blind.items()):
        if read in _state.unread:
            continue
        del _state.blind[read]
        key = f"blind:{day}:{read}:{told.isoformat()}"
        async with aiosqlite.connect(db_path) as db:
            row = await (await db.execute("SELECT sent FROM partner_watch_messages WHERE message_key=?",
                                          (key,))).fetchone()
        if row and row[0]:
            text = BACK_TEXT.format(what=READ_NAMES[read], since=_hms(told), now=_hms(now))
            items.append((f"back:{day}:{read}:{told.isoformat()}", "BACK", None, {"text": text}, now, None))
    for read, since in _state.unread.items():
        if (read not in BLIND_TEXT or read in _state.blind or now - since < BLIND_AFTER[read]
                or (holdings is None and read != "orders")):
            continue
        fields = {"since": _hms(since)}
        if read == "positions" and _state.carried_known:
            continue                      # the overnight list is known: the messages say the count is the orders'
        if read == "gtts":
            unknown = [h for h in holdings or [] if (covers or {}).get(h.hkey) is not None
                       and covers[h.hkey].state == "UNKNOWN"]
            if not unknown:
                continue                  # every holding's SL orders cover it: the GTTs are not needed
            names = [f"{_name(h)} ({h.qty})" for h in unknown]
            many = len(names) > 1
            fields |= {"names": f"{', '.join(names[:-1])} and {names[-1]}" if many else names[0],
                       "has": "have" if many else "has", "it": "them" if many else "it"}
        _state.blind[read] = since
        items.append((f"blind:{day}:{read}:{since.isoformat()}", "BLIND", None,
                      {"text": BLIND_TEXT[read].format(**fields)}, since, None))
    return items


def _lost_why(stops: list, rows: list, holding: Holding, gtts: Optional[list] = None) -> dict:
    """Why the last covering stops no longer cover: the first one's fate.
    [O24f] A GTT that fired is told by its order's fate (sold part, or
    cancelled unsold), not as a GTT no longer active."""
    by_id = {f"kite:{r['order_id']}": r for r in rows}
    for stop in stops:
        row = by_id.get(stop["id"])
        if stop["kind"] == "GTT":
            gtt = next((g for g in gtts or [] if f"gtt:{g.get('id')}" == stop["id"]), None)
            placed = None
            if gtt is not None and str(gtt.get("status") or "").lower() == "triggered":
                for leg in gtt.get("orders") or []:
                    placed = placed or ((leg.get("result") or {}).get("order_result") or {}).get("order_id")
            row = by_id.get(f"kite:{placed}") if placed else None
            if row is None:
                return {"kind": "GTT_GONE", "trigger": stop["trigger"]}
            filled, at = int(row.get("filled_quantity") or 0), _dt(row.get("updated_at"))
            if filled > 0:
                return {"kind": "SOLD", "trigger": stop["trigger"], "sold": filled, "at": at, "via": "GTT"}
            return {"kind": "FIRED_CANCELLED", "trigger": stop["trigger"], "at": at}
        if row is None:
            continue
        status, filled = str(row.get("status") or "").upper(), int(row.get("filled_quantity") or 0)
        at = _dt(row.get("updated_at"))
        if filled > 0 and status in ("COMPLETE", "CANCELLED"):
            return {"kind": "SOLD", "trigger": stop["trigger"], "sold": filled, "at": at}
        if status == "CANCELLED":
            return {"kind": "CANCELLED", "trigger": stop["trigger"], "at": at}
        return {"kind": "GONE", "trigger": stop["trigger"], "at": at}
    first = stops[0] if stops else {}
    return {"kind": "GONE", "trigger": first.get("trigger")}


def _unfilled(episode: str, holding: Holding, cover: Cover, now: datetime, out: list) -> None:
    for fired in cover.fired:
        seen = _state.fired_seen.setdefault(fired["order_id"], now)
        if now - seen >= UNFILLED_AFTER:
            out.append((f"unfilled:{fired['order_id']}", "UNFILLED", holding,
                        {"episode": episode, "order_id": fired["order_id"]}, seen, episode))


def _withdrawn(stop_id: str, rows: list, gtts: Optional[list]) -> bool:
    """A stop taken away by the partner: an SL order cancelled with nothing
    sold, or a GTT no longer listed (or cancelled or deleted). A stop that
    fired or sold was not taken away."""
    kind, _sep, ident = stop_id.partition(":")
    if kind == "kite":
        row = next((r for r in rows if str(r["order_id"]) == ident), None)
        return (row is not None and str(row.get("status") or "").upper() == "CANCELLED"
                and not int(row.get("filled_quantity") or 0))
    if gtts is None:
        return False
    gtt = next((g for g in gtts if str(g.get("id")) == ident), None)
    return gtt is None or str(gtt.get("status") or "").lower() in ("cancelled", "deleted", "disabled")


def _all_stops(holding, cover: Optional[Cover], gtts: Optional[list], last: Optional[list] = None) -> list:
    """[O24f] Every waiting stop of the holding's product, whatever
    ``cover_of`` needed to look at (it reads the GTTs only when the SL orders
    leave units uncovered): its SL orders, and the GTT stop legs of ``gtts``
    (a list read within GTT_REFRESH); without one, the GTTs in ``last``."""
    stops = [s for s in (cover.stops if cover else []) if s["kind"] == "SL"]
    if gtts is not None:
        waiting, _fired = gtt_legs(gtts, holding)
        return stops + [leg for leg in waiting if _same_product(leg["product"], holding)]
    if last is not None:
        return stops + [s for s in last if s["kind"] == "GTT"]
    return list(cover.stops if cover else [])


def _track_stops(guard: _Guard, holding: Holding, cover: Cover, rows: list, now: datetime, *,
                 baseline: bool = False) -> list:
    """[O24f] Stops taken away (``_withdrawn``) and stops placed, kept for
    REPLACE_WINDOW: a replacement is seen in one read or across several, the
    new stop placed before or after the old one goes. A stop is placed when
    it is new to every stop the holding had (``_all_stops``), not when
    ``cover_of`` first needed it. ``baseline`` (a new guard, the first read
    after a restart): this read is only remembered. Returns the GTTs
    modified down (same id, lower trigger) as (before, now)."""
    gtts = _state.gtts if _gtts_fresh(now, GTT_REFRESH) else None
    now_by = {s["id"]: s for s in _all_stops(holding, cover, gtts, guard.seen)}
    moved = []
    if guard.tracked and not baseline:
        seen = {s["id"]: s for s in guard.seen}
        for stop_id, stop in seen.items():
            if stop_id not in now_by and _withdrawn(stop_id, rows, gtts):
                guard.withdrawn.append(dict(stop, at=now.isoformat()))
            elif stop_id in now_by and stop["kind"] == "GTT" and now_by[stop_id]["trigger"] < stop["trigger"] - 1e-6:
                moved.append((stop, now_by[stop_id]))
        guard.fresh.extend(dict(s, at=now.isoformat()) for i, s in now_by.items() if i not in seen)
    else:
        guard.withdrawn, guard.fresh = [], []
    cutoff = now - REPLACE_WINDOW
    guard.withdrawn = [s for s in guard.withdrawn if (_dt(s.get("at")) or now) >= cutoff]
    guard.fresh = [s for s in guard.fresh if (_dt(s.get("at")) or now) >= cutoff and s["id"] in now_by]
    guard.seen, guard.tracked = [dict(s) for s in now_by.values()], True
    return moved


def _replacement(guard: _Guard, holding: Holding) -> Optional[tuple]:
    """A stop cancelled and replaced by a lower one is a stop moved down (a
    stop that fired, leaving a lower one, is not).

    [O24f] The new stop is matched to the one it replaced, never to a stop
    that stayed: one taken away and one placed within REPLACE_WINDOW are a
    move of that stop, for the units both sell (("MOVE", move)); several are
    told as the change they make together, without pairing them (("CHANGED",
    gone, added): ``changed_text``). A stop taken away with nothing placed is
    not a move (REMOVED and PARTIAL tell it). None: nothing to tell."""
    if not guard.withdrawn or not guard.fresh:
        return None
    gone, added = guard.withdrawn, guard.fresh
    guard.withdrawn, guard.fresh = [], []
    if _average_trigger(added) >= _average_trigger(gone) - 1e-6:
        return None                       # replaced at the same level or higher
    if len(gone) == 1 and len(added) == 1:
        units = min(int(added[0]["units"]), int(gone[0]["units"]), holding.qty)
        return "MOVE", {"id": added[0]["id"], "old": gone[0]["trigger"], "new": added[0]["trigger"], "units": units}

    def plain(stops: list) -> list:
        return [{"id": s["id"], "trigger": s["trigger"], "units": s["units"]} for s in stops]

    return "CHANGED", plain(gone), plain(added)


async def _lowered(db_path: str, day: str, holding: Holding, moves: list, now: datetime, *,
                   first: Optional[bool] = None) -> Optional[tuple]:
    """Stops moved down, worth a message. [O24e] Each is bound to the stop now
    at its new level (``id``) and what it sells (``units``). [O24g] Every
    stop moved down in one read goes in one message, judged together
    (``moves_reason``): before, two GTTs moved together told only the first
    one found, and of two SL orders modified together the other was dropped
    as "within the plan" even when it was the bigger move. ``moves``: {"id",
    "old", "new", "units", "at" (the broker's update time, when known)}."""
    episode = _episode(day, holding)
    guard = await _guard_for(db_path, episode, holding, now)
    plan, _set_at = await _plan_for(db_path, holding, day)
    first = not guard.lowered_told if first is None else first
    reason = moves_reason(holding, moves, plan, first)
    guard.lowered_told = True
    if reason is None:
        logger.info("partner_watch_lowered_within_plan key=%s moves=%s", episode,
                    ",".join(f"{m['id']}:{m['old']:.2f}>{m['new']:.2f}" for m in moves))
        return None
    plain = sorted(({"id": m["id"], "old": m["old"], "new": m["new"], "units": m["units"]} for m in moves),
                   key=lambda m: m["id"])
    # [N03-L1] The move's old level is in the key: the same stop moved down to a level it already had once
    # (145 → 140, up to 150, down to 140 again) is a new move, told again.
    key = "lowered:" + "+".join(f"{m['id']}@{m['old']:.2f}>{m['new']:.2f}" for m in plain)
    at = min((t for t in (_dt(m.get("at")) for m in moves) if t is not None), default=None)
    return key, "LOWERED", holding, {"episode": episode, "moves": plain, "first": first, "reason": reason}, at, episode


async def _changed(db_path: str, day: str, holding: Holding, gone: list, added: list, now: datetime, *,
                   first: Optional[bool] = None) -> Optional[tuple]:
    """[O24f] Several stops taken away and new ones placed lower within
    REPLACE_WINDOW: told as one change at the average triggers (``changed_text``)."""
    episode = _episode(day, holding)
    guard = await _guard_for(db_path, episode, holding, now)
    plan, _set_at = await _plan_for(db_path, holding, day)
    old, new = _average_trigger(gone), _average_trigger(added)
    first = not guard.lowered_told if first is None else first
    reason = lowered_reason(holding, old, new, plan, first)
    guard.lowered_told = True
    if reason is None:
        logger.info("partner_watch_lowered_within_plan key=%s old=%.2f new=%.2f", episode, old, new)
        return None
    key = f"lowered:{'+'.join(sorted(s['id'] for s in gone))}:{new:.2f}"
    return (key, "LOWERED", holding, {"episode": episode, "gone": gone, "added": added, "reason": reason,
                                      "first": first}, None, episode)


async def _usual_share(db_path: str, trip: Optional[Trip], trips: list, now: datetime, *,
                       before: Optional[datetime] = None) -> Optional[float]:
    """[O24-SZ] The share of cash the partner usually puts into a trade:
    their earlier trades as the review counts them
    (partner_coach.size_history), then today's trips before this one
    ([O26c] or before ``before``: a refused buy has no trip)."""
    from partner_coach import size_history
    from partner_insights import usual_size
    if _state.size_shares is None:
        try:
            _state.size_shares = await size_history(db_path, now.date().isoformat())
        except Exception as exc:     # no usual known: no size warning
            logger.warning("partner_watch_size_history_failed err=%s", type(exc).__name__)
            return None
    shares = list(_state.size_shares)
    if _state.cash:
        cut = before if before is not None else trip.first_at
        shares += [round(t.entry * t.bought / _state.cash, 4) for t in trips
                   if not t.carried and t.first_at < cut and t.entry]
    return usual_size(shares)


def _after_loss(trip: Trip, trips: list) -> Optional[dict]:
    from partner_coach import REENTRY_WINDOW_MIN
    closed = [t for t in trips if t.closed_at is not None and t.closed_at <= trip.first_at and t is not trip]
    if not closed:
        return None
    last = max(closed, key=lambda t: t.closed_at)
    result = last.realised()
    minutes = int((trip.first_at - last.closed_at).total_seconds() // 60)
    if result is None or result >= 0 or minutes >= REENTRY_WINDOW_MIN:
        return None
    out = {"loss": -result, "at": _hhmm(last.closed_at), "minutes": minutes}
    if trip.bought > last.bought:
        out["bigger"] = f"{trip.bought} after {last.bought}"
    if last.buy_value:
        out["last_value"] = round(last.buy_value, 2)  # [N09] what the lost trade was worth: "4× its size"
    return out


def _day_line(trip: Trip, trips: list) -> Optional[str]:
    from partner_coach import round_trip_costs
    today = [t for t in trips if not t.carried and t.first_at <= trip.first_at]
    if len(today) < COUNT_FROM_TRADE:
        return None
    charges = 0.0
    for t in today:
        if t is trip or t.exit is None or t.entry is None:
            continue
        qty = min(t.bought, t.sold)
        charges += round_trip_costs(t.entry, t.exit, qty, t.exchange, orders=t.buy_orders + t.sell_orders)
    return f"Trade {len(today)} today · {_amt(charges)} in charges so far."


_TRIP_COLS = ("session_date", "position_key", "exchange", "tradingsymbol", "product", "first_at", "closed_at",
              "bought", "sold", "entry", "exit", "realised", "orders", "exact", "carried", "run_pct", "prior_exit",
              "usual", "cash", "opening_order", "opening_qty", "opening_value", "opening_final", "opening_exact",
              "paid_share", "updated_at")
# [O26d] Two kinds of fact (independent review R4). What was known at the buy is kept as first known: the plan's
# run, the usual share, the day's cash (a restart reads the cash again later in the day, after its results; and
# before the plan is read again it would write the run as unknown). The opening order's fills are execution facts:
# they grow until it is done, and the trade book can make them exact later, so they are written again each time,
# and its share of cash is worked out from them and the first-known cash.
_AT_BUY = ("run_pct", "usual", "cash")
_TRIP_UPSERT = (
    f"INSERT INTO partner_watch_trips({','.join(_TRIP_COLS)}) VALUES({','.join('?' * len(_TRIP_COLS))}) "
    "ON CONFLICT(session_date, position_key) DO UPDATE SET "
    + ", ".join(f"{c}=COALESCE(partner_watch_trips.{c}, excluded.{c})" if c in _AT_BUY
                else "paid_share=ROUND(excluded.opening_value / COALESCE(partner_watch_trips.cash, excluded.cash), 4)"
                if c == "paid_share" else f"{c}=excluded.{c}"
                for c in _TRIP_COLS if c not in ("session_date", "position_key")))
_DONE = ("COMPLETE", "CANCELLED", "REJECTED")


def _prior_exit(trip: Trip, trips: list) -> dict:
    """[O26d] What a check could know at this buy about the trade closed last before it today: its result after
    charges, when, how many minutes before the buy and how many units it had; ``{"state": "NONE"}`` when none had
    closed (known: no exit before it). Only trades closed by the buy count, so a later fill cannot change it.
    partner_watch_score applies its frozen window and sign to it (review R2/R6)."""
    closed = [t for t in trips if t is not trip and t.closed_at is not None and t.closed_at <= trip.first_at]
    if not closed:
        return {"state": "NONE"}
    last = max(closed, key=lambda t: t.closed_at)
    result = last.realised()
    return {"state": "KNOWN" if result is not None else "UNKNOWN", "result": result, "at": _hhmm(last.closed_at),
            "minutes": int((trip.first_at - last.closed_at).total_seconds() // 60), "bought": last.bought}


def trip_row(day: str, trip: Trip, trips: list, *, run_pct: Optional[float], usual: Optional[float],
             cash: Optional[float], now: datetime, opening_status: Optional[str] = None) -> dict:
    """[O26] One trade as stored in ``partner_watch_trips``: its fills (``exact`` when every one is from Zerodha's
    trade book) and its result after charges once closed; and what a check could have known at its buy: the
    15-minute run before it (the plan's), the trade closed last before it (``_prior_exit``), the partner's usual
    share of cash and the day's cash. [O26d] And the opening order: its id, the units and value it has filled in
    this trade, whether it is done (Zerodha says so, or the trade closed: its later fills open another trade) and
    exact; ``paid_share`` is that value over the cash."""
    opening_id, opening = next(iter(trip.buys.items()), (None, None))
    final = trip.closed_at is not None or str(opening_status or "").upper().startswith(_DONE)
    return {"session_date": day, "position_key": trip.key, "exchange": trip.exchange,
            "tradingsymbol": trip.tradingsymbol, "product": trip.product, "first_at": trip.first_at.isoformat(),
            "closed_at": trip.closed_at.isoformat() if trip.closed_at else None, "bought": trip.bought,
            "sold": trip.sold, "entry": round(trip.entry, 4) if trip.entry else None,
            "exit": round(trip.exit, 4) if trip.exit else None, "realised": trip.realised(),
            "orders": trip.buy_orders + trip.sell_orders, "exact": int(trip.exact), "carried": int(trip.carried),
            "run_pct": run_pct, "prior_exit": None if trip.carried else json.dumps(_prior_exit(trip, trips)),
            "usual": usual, "cash": cash, "opening_order": opening_id,
            "opening_qty": opening["qty"] if opening else None,
            "opening_value": round(opening["value"], 2) if opening else None,
            "opening_final": int(final) if opening else None,
            "opening_exact": int(opening["exact"]) if opening else None,
            "paid_share": round(opening["value"] / cash, 4) if opening and cash else None,
            "updated_at": now.isoformat()}


async def _store_trips(db_path: str, day: str, trips: list, now: datetime, orders: Optional[list] = None) -> int:
    """[O26] Write the trades that changed since their row was written (every one after a restart): a buy, a
    sale, a fill the trade book showed later, the plan's run, the day's cash read; [O26d] the opening order done.
    ``orders``: the day's order rows (their status). How many were written."""
    statuses = {str(row.get("order_id")): row.get("status") for row in orders or []}
    rows, sigs = [], {}
    for trip in trips:
        meta = _state.planned.get(trip.key)
        run = meta["plan"].run_pct if meta is not None else None
        opening_status = statuses.get(next(iter(trip.buys), None))
        sig = (trip.bought, trip.sold, round(trip.buy_value, 2), round(trip.sell_value, 2), trip.closed_at,
               trip.exact, run, _state.cash, opening_status)
        if _state.trip_sigs.get(trip.key) == sig:
            continue
        usual = None if trip.carried else await _usual_share(db_path, trip, trips, now)
        rows.append(trip_row(day, trip, trips, run_pct=run, usual=usual, cash=_state.cash, now=now,
                             opening_status=opening_status))
        sigs[trip.key] = sig
    if not rows:
        return 0
    async with aiosqlite.connect(db_path) as db:
        await db.executemany(_TRIP_UPSERT, [tuple(row[c] for c in _TRIP_COLS) for row in rows])
        await db.commit()
    _state.trip_sigs.update(sigs)
    return len(rows)


DAY_NOTE = "The numbers, not a rule: whether to trade on is your call."


def day_so_far(trips: list, cash: Optional[float]) -> Optional[dict]:
    """[O26] Today's closed trades (not ones carried in): their result after charges, the wins and the losses, the
    ones bought within REENTRY_WINDOW_MIN of a losing exit (``_after_loss``), what is still open, and ``step``: how
    many DAY_STEPs of the day's cash the loss is (0 when not under). None without the day's cash or a closed
    trade. [O26c] Also the charges in that result and the orders they were paid on (Oct 26: ₹1,669 on 55
    orders, a quarter of the day's loss).

    [O29] Options held from an earlier day and sold today are in the day's result too, counted apart ("held_*"):
    Oct 28 opened with two calls bought at Oct 27's close selling for −₹12,444, and the first DAY message said −₹11,526
    (16%) where the day had lost −₹23,970 (33%). A buy soon after such a losing sale counts as one after a loss, as
    in the plan's warning."""
    if not cash:
        return None
    today = [t for t in trips if not t.carried]
    closed = [(t, t.realised()) for t in today]
    closed = [(t, r) for t, r in closed if r is not None]
    held = [(t, t.realised()) for t in trips if t.carried]
    held = [(t, r) for t, r in held if r is not None]
    if not closed and not held:
        return None
    every = closed + held
    net = round(sum(r for _, r in every), 2)
    # [N04-B] The day's best so far (its running result after each closed trade) and what has been given back
    # from it, in DAY_STEPs of the cash, while the day is still up (under zero the loss steps tell it). Nov 2:
    # +₹12,921 at 12:20 to −₹1,669 at 13:28, 51% of the cash given back, and no message.
    running, best, best_at = 0.0, 0.0, None
    for t, r in sorted(every, key=lambda tr: tr[0].closed_at):
        running += r
        if running > best + 1e-9:
            best, best_at = running, t.closed_at
    given = round(best - net, 2) if best > 0 else 0.0
    giveback = math.floor(given / (DAY_STEP * cash) + 1e-9) if net >= 0 and given > 0 else 0
    won = [r for _, r in closed if r > 0]
    lost = [r for _, r in closed if r < 0]
    quick = [r for t, r in closed if _after_loss(t, trips) is not None]
    latest = max(today or [t for t, _ in held], key=lambda t: t.first_at)
    return {"net": net, "closed": len(closed), "won": len(won), "won_sum": round(sum(won), 2), "lost": len(lost),
            "lost_sum": round(sum(lost), 2), "quick": len(quick), "quick_sum": round(sum(quick), 2),
            "held": len(held), "held_sum": round(sum(r for _, r in held), 2),
            "charges": round(sum(t.charges() for t, _ in every), 2),
            "orders": sum(t.buy_orders + t.sell_orders for t, _ in every),
            "open": sum(1 for t in trips if t.open_qty), "at": max(t.closed_at for t, _ in every),
            "step": math.floor(-net / (DAY_STEP * cash) + 1e-9) if net < 0 else 0, "share": max(-net, 0.0) / cash,
            "best": round(best, 2), "best_at": best_at, "given": given, "giveback": giveback,
            "check": _check_example(latest.tradingsymbol)}


def _check_example(symbol: str) -> Optional[str]:
    """[O26] The check for an option as the partner would send it: "check 22800 ce", "check sensex 81000 ce"."""
    parsed = zerodha.parse_option_symbol(symbol)
    if parsed is None:
        return None
    index = "" if parsed["underlying"] == "NIFTY" else f"{parsed['underlying'].lower()} "
    return f"check {index}{parsed['strike']:g} {parsed['opt_type'].lower()}"


def day_text(day: dict, cash: float, *, giveback: bool = False) -> str:
    """[O26] The DAY message: the day's closed trades as numbers, and the check before the next buy. [N04-B]
    ``giveback``: told for what the day gave back from its best (the day still up)."""
    from partner_coach import REENTRY_WINDOW_MIN
    if giveback:
        best_at = _dt(day.get("best_at"))
        when = f" at {best_at.astimezone(IST):%H:%M}" if best_at else ""
        lines = [f"📉 Today so far: {_signed(day['net'])} after charges, {_amt(day['given'])} under today's best "
                 f"({_signed(day['best'])}{when}): {_pct_down(day['given'] / cash)} of your {_amt(cash)} cash "
                 f"given back."]
    else:
        lines = [f"📉 Today so far: {_signed(day['net'])} after charges, {_pct_down(day['share'])} of your "
                 f"{_amt(cash)} cash."]
    parts = ([f"{day['won']} won {_signed(day['won_sum'])}"] if day["won"] else []) + (
        [f"{day['lost']} lost {_signed(day['lost_sum'])}"] if day["lost"] else [])
    if day["closed"]:
        closed = f"{day['closed']} trade{'s' if day['closed'] != 1 else ''} closed"
        lines.append(f"{closed}: {', '.join(parts)}." if parts else f"{closed}.")
    if day.get("held"):
        # [O29] Options held from an earlier day and sold today: their result against what was paid for them.
        lines.append(f"{day['held']} held from an earlier day and sold today: {_signed(day['held_sum'])} against "
                     f"what you paid.")
    if day.get("charges"):
        # [O26d] Worked out from the fills, not read from the contract note: said so.
        lines.append(f"That includes about {_amt(day['charges'])} of charges (estimated) on {day['orders']} orders.")
    if day["quick"]:
        lines.append(f"{day['quick']} of them bought within {REENTRY_WINDOW_MIN} min of a losing exit: "
                     f"{_signed(day['quick_sum'])} together.")
        rule = _sentinel_rule("AFTER_LOSS")
        if rule:
            lines.append(rule)
    if day["open"]:
        lines.append(f"{day['open']} trade{'s' if day['open'] != 1 else ''} still open.")
    if day.get("check"):
        lines.append(f"Before the next buy, a check shows its stop and loss first: send {day['check']}.")
    lines.append(DAY_NOTE)
    return "\n".join(lines)


def _start_plan(db_path: str, day: str, trip: Trip, holding: Optional[Holding], trips: list, now: datetime,
                market: Market) -> asyncio.Task:
    """[O24d] The plan is for what is held (Zerodha's count and average
    when they differ from the orders'), the buy's own price kept apart."""
    snapshot = replace(trip, buys={k: dict(v) for k, v in trip.buys.items()}, sell_ids=list(trip.sell_ids))
    size = ((holding.qty, holding.entry) if holding is not None and holding.entry and holding.qty
            else (trip.open_qty, trip.entry))
    task = background_tasks.spawn(_plan_job(db_path, day, snapshot, list(trips), now, market, size=size,
                                            announce=now - trip.first_at <= PLAN_STALE, owner=_state,
                                            by=_state.detected_by),
                                  name="partner_watch_plan")
    task.add_done_callback(_plan_done)
    _state.plan_tasks[trip.key] = task
    _state.plan_tries[trip.key] = _state.plan_tries.get(trip.key, 0) + 1
    return task


def _plan_done(task: asyncio.Task) -> None:
    if not task.cancelled() and task.exception() is not None:
        logger.error("partner_watch_plan_failed err=%s", type(task.exception()).__name__)


async def _market_plan(trip: Trip, now: datetime, market: Market, size: Optional[tuple] = None,
                       inputs: Optional[dict] = None) -> tuple:
    """The plan from the option's and the front future's candles and quotes.
    [O25M] A quote is used only when current (``quote_freshness``), whether
    or not the price was given: the option's mid prices its volatility, the
    future's price places its levels. Without a current future price the plan
    takes the last closed 5-minute bar, as when the future cannot be read.
    ``inputs`` (when given) gets each quote's freshness: option, future."""
    contract = contract_of(trip.exchange, trip.tradingsymbol)
    option_bars, fut_bars, fut_price, quote, fut_quote = None, None, None, None, None
    future, twin, twin_quote = None, None, None
    if contract is not None:
        future = contract.front_future(now.date())
        # [N03-P1] The same strike's other option prices the option's own forward (put-call parity).
        symbol = trip.tradingsymbol
        if symbol.endswith(("CE", "PE")):
            twin = contract_of(trip.exchange, symbol[:-2] + ("PE" if symbol.endswith("CE") else "CE"))
        try:
            frame = await market.candles(contract, "minute", trip.first_at - timedelta(minutes=SWING_LOOKBACK_MIN + 5),
                                         now)
            if frame is not None:
                option_bars = [(ts.to_pydatetime(), float(r["open"]), float(r["high"]), float(r["low"]),
                                float(r["close"])) for ts, r in frame.iterrows()]
            if future is not None:
                start = (now - timedelta(days=FUTURE_BARS_DAYS)).replace(hour=9, minute=15, second=0, microsecond=0)
                fut_bars = await market.candles(future, "5minute", start, now)
            quotes = await _quotes(market, [c for c in (contract, future, twin) if c is not None], now)
            quote = quotes.get(contract.tradingsymbol)
            fut_quote = quotes.get(future.tradingsymbol) if future is not None else None
            twin_quote = quotes.get(twin.tradingsymbol) if twin is not None else None
        except Exception as exc:          # the plan says less, it never fails the tick
            logger.warning("partner_watch_market_failed err=%s", type(exc).__name__)
    option_state, fut_state = quote_freshness(quote, now), quote_freshness(fut_quote, now)
    if _profit_on() and future is not None and fut_bars is not None:
        _state.profit_bars[future.tradingsymbol] = (_profit_boundary(now), fut_bars)
    if fut_state == "FRESH":
        fut_price = fut_quote.get("ltp")
    forward = None
    expiry = getattr(contract, "expiry", None) if contract is not None else None
    if expiry is not None and option_state == "FRESH" and quote_freshness(twin_quote, now) == "FRESH":
        from fno_chain import years_to_expiry
        mine, other = _mid(quote), _mid(twin_quote)
        call, put = (mine, other) if trip.tradingsymbol.endswith("CE") else (other, mine)
        forward = parity_forward(call, put, float(getattr(contract, "strike", 0.0) or 0.0),
                                 years_to_expiry(expiry, now.astimezone(IST)))
    if inputs is not None:
        inputs.update(option=option_state, future=fut_state)
        # [EQ01] What the entry signs reuse: the future's 5-minute bars and its current price.
        inputs.update(fut_bars=fut_bars, fut_price=fut_price)
        if _profit_on():
            inputs["profit_direction"] = _profit_direction(fut_bars, fut_quote, now)
    lot = int(getattr(contract, "lot_size", 0) or 0)
    if size is not None and size[1] is None:
        # [O24h] A check before a buy: the price is the ask just read, and only a current one.
        ask = (quote or {}).get("ask")
        if not ask or ask <= 0 or option_state != "FRESH":
            return None, quote, lot
        size = (size[0], float(ask))
    plan = _plan_of(trip, contract, now, size=size, option_bars=option_bars, fut_bars=fut_bars, fut_price=fut_price,
                    mid=_mid(quote) if option_state == "FRESH" else None,
                    fut_expiry=getattr(future, "expiry", None) if future is not None else None, forward=forward)
    return plan, quote, lot


def _plan_of(trip: Trip, contract, now: datetime, *, size: Optional[tuple] = None, option_bars=None, fut_bars=None,
             fut_price=None, mid=None, fut_expiry=None, forward=None) -> Plan:
    qty, entry = size or (trip.open_qty, trip.entry)
    return build_plan(entry=round(entry, 2), qty=qty, exchange=trip.exchange,
                      opt_type=getattr(contract, "instrument_type", None) or trip.tradingsymbol[-2:],
                      strike=float(getattr(contract, "strike", 0.0) or 0.0),
                      expiry=getattr(contract, "expiry", None), now=now, bought_at=trip.first_at, cash=_state.cash,
                      option_bars=option_bars, fut_bars=fut_bars, fut_price=fut_price, option_mid=mid,
                      fut_expiry=fut_expiry, forward=forward)


async def _plan_job(db_path: str, day: str, trip: Trip, trips: list, now: datetime, market: Market, *,
                    announce: bool, owner: _State, size: Optional[tuple] = None, by: Optional[str] = None) -> int:
    """A new trade's first plan: computed within PLAN_DEADLINE_SEC (else only
    the premium at risk) and stored as version 1; then the PLAN message goes
    to the outbox. [O24d] Its text is built when it is sent, from the book
    read then: nothing for a trade closed meanwhile, and the risk of what is
    held then."""
    inputs: dict = {}
    try:
        plan, _quote, lot = await asyncio.wait_for(_market_plan(trip, now, market, size, inputs=inputs),
                                                   PLAN_DEADLINE_SEC)
    except asyncio.TimeoutError:
        logger.warning("partner_watch_plan_slow key=%s", trip.key)
        plan, lot = _plan_of(trip, None, now, size=size), 0
    except Exception as exc:          # odd market data: the plan says only the premium at risk
        logger.warning("partner_watch_plan_market_failed key=%s err=%s", trip.key, type(exc).__name__)
        plan, lot = _plan_of(trip, None, now, size=size), 0
    if owner is not _state:
        return 0                      # a new day or login started meanwhile
    # [N04-A] A buy of a card's option inside its buy window takes the card's stop and target: one plan.
    # [N08-C1] Looked up for every buy. It used to run only when ``size`` was None, but _start_plan always passes the
    # held size, so no buy ever took its card's plan (Nov 6: the 09:50 SENSEX 79800 CE card said SL ₹636.85, the
    # watch told the 09:50:29 buy "Plan stop ₹671.1"; the partner's stop at ₹680 sold at 10:54, the option's low was
    # ₹648, and the card reached its target at 13:20).
    card = await card_for(db_path, day, trip)
    relation = card_relation(card, trip)
    if relation == "ON_CARD":
        plan = adopt_card(plan, card, trip.exchange)
    if owner is not _state:
        return 0
    item = None
    if announce:
        bought = int(trip.bought)
        lots = bought // lot if lot and bought % lot == 0 else None
        after, line = _after_loss(trip, trips), _day_line(trip, trips)
        usual = await _usual_share(db_path, trip, trips, now)
        if owner is not _state:
            return 0
        episode = _episode(day, trip)
        context = {"episode": episode, "lots": lots, "bought": bought, "bought_px": round(trip.entry, 2),
                   "after_loss": after, "day_line": line, "usual": usual, "card": card, "card_relation": relation,
                   "lot": lot or None}
        # [EQ01] What was true of the moment of the buy, kept once (the evening split counts it).
        signs = await _entry_signs(trip, trips, now, market, inputs=inputs)
        if owner is not _state:
            return 0
        if signs is not None:
            context["signs"] = signs
            try:
                import partner_entry_signs as pes
                await pes.store(db_path, day, trip.key, signs, now)
            except Exception as exc:      # the message goes without the record
                logger.warning("partner_entry_signs_store_failed err=%s", type(exc).__name__)
        item = (f"plan:{episode}", "PLAN", trip, context, trip.first_at, episode)
    # [O24e] Version 1 and its PLAN message in one transaction: a failed write leaves neither, and the plan
    # (still missing) is started again on the next tick.
    meta = await _store_plan(db_path, trip, plan, now, "BUY", announce=item, day=day, by=by)
    if owner is not _state:
        return 0
    _state.planned[trip.key] = meta
    if item is not None:
        _kick()
    return int(item is not None)


async def _revise(db_path: str, day: str, trip: Trip, meta: dict, holdings: list, now: datetime,
                  trips: Optional[list] = None) -> None:
    """[O24c] A later plan version when the trade's size changed: a new buy
    order (ADDED, told while fresh), more fills of a known one (FILLED) or a
    partial sale (TRIMMED). [O24d] The version's size and average are what
    is held (Zerodha's count when it differs); its bought and sold, the
    orders'."""
    new_ids = [i for i in trip.buys if i not in meta["buy_ids"]]
    if new_ids:
        reason = "ADDED"
    elif trip.bought != meta["bought"]:
        reason = "FILLED"
    elif trip.sold != meta["sold"]:
        reason = "TRIMMED"
    else:
        return
    holding = next((h for h in holdings if h.position_key == trip.key), None)
    current = holding if holding is not None and holding.entry else trip
    plan = revised(meta["plan"], entry=round(current.entry, 2), qty=current.open_qty, exchange=trip.exchange,
                   orders=len(trip.buys) + 1)
    first_new = min(trip.buys[i]["at"] for i in new_ids) if new_ids else None
    item = None
    if reason == "ADDED" and holding is not None and now - first_new <= PLAN_STALE:
        added = sum(trip.buys[i]["qty"] for i in new_ids)
        first = trip.buys[next(iter(trip.buys))]
        old = meta["plan"]
        loss_before = (round((meta["entry"] - old.stop) * meta["qty"]
                             + _costs(meta["entry"], old.stop, meta["qty"], trip.exchange), 2)
                       if old.stop is not None else round(meta["entry"] * meta["qty"], 2))
        episode = _episode(day, holding)
        context = {"episode": episode, "added": added,
                   "added_px": round(sum(trip.buys[i]["value"] for i in new_ids) / added, 4),
                   "first_px": round(first["value"] / first["qty"], 4), "loss_before": loss_before,
                   "held_value": round(current.entry * current.open_qty, 2),
                   "usual": await _usual_share(db_path, trip, trips or [trip], now)}
        item = (f"added:{episode}:{new_ids[-1]}", "ADDED", holding, context, first_new, episode)
    # [O24e] The version and its ADDED message in one transaction: a failed write leaves neither, and the change
    # is seen again on the next tick.
    _state.planned[trip.key] = await _store_plan(db_path, trip, plan, now, reason, announce=item, day=day,
                                                 by=_state.detected_by)
    if item is not None:
        _kick()


def _costs(entry: float, exit_: float, qty: int, exchange: str) -> float:
    from partner_coach import round_trip_costs
    return round_trip_costs(entry, exit_, qty, exchange)


def _clock_text(value) -> Optional[str]:
    """A quote clock as stored text (ISO for a datetime, the text as given, None when absent)."""
    if value is None:
        return None
    return value.isoformat() if isinstance(value, datetime) else str(value)


async def _record_looks(db_path: str, day: str, holdings: list, now: datetime, market: Market) -> None:
    contracts = {h.position_key or h.hkey: contract_of(h.exchange, h.tradingsymbol) for h in holdings}
    wanted = [c for c in contracts.values() if c is not None]
    futures = {}
    for contract in wanted:
        future = contract.front_future(now.date())
        if future is not None:
            futures[contract.tradingsymbol] = future
    if not wanted:
        return
    quotes = await _quotes(market, wanted + list({f.tradingsymbol: f for f in futures.values()}.values()), now)
    if not quotes:
        return
    async with aiosqlite.connect(db_path) as db:
        for key, contract in contracts.items():
            if contract is None or contract.tradingsymbol not in quotes:
                continue
            quote = quotes[contract.tradingsymbol]
            future = futures.get(contract.tradingsymbol)
            fut_quote = (quotes.get(future.tradingsymbol) or {}) if future is not None else {}
            fut = fut_quote.get("ltp")
            await db.execute(
                "INSERT OR IGNORE INTO partner_watch_looks(position_key,at,session_date,bid,ask,ltp,fut,bid_qty,ask_qty,"
                "quote_at,trade_at,received_at,fut_quote_at,fut_trade_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (key, now.isoformat(), day, quote.get("bid"), quote.get("ask"), quote.get("ltp"), fut,
                 quote.get("bid_qty"), quote.get("ask_qty"), quote.get("quote_at"), quote.get("trade_at"),
                 quote.get("received_at"), _clock_text(fut_quote.get("quote_at")),
                 _clock_text(fut_quote.get("trade_at"))))
        await db.commit()


# ---------------------------------------------------------------------------
# [O24d] the messages, built from the latest book read just before sending
# ---------------------------------------------------------------------------

def _current(plan: Optional[Plan], holding) -> Optional[Plan]:
    """The plan's levels for what is held now: the loss at the stop moves with the size and average."""
    if plan is None or holding.entry is None or not holding.open_qty:
        return plan
    entry = round(holding.entry, 2)
    if plan.qty == holding.open_qty and abs(plan.entry - entry) < 1e-9:
        return plan
    trip = getattr(holding, "trip", None)
    orders = len(trip.buys) + 1 if trip is not None and trip.buys else 2
    return revised(plan, entry=entry, qty=holding.open_qty, exchange=holding.exchange, orders=orders)


async def _b_plan(db_path: str, context: dict, view: View, now: datetime):
    holding = view.holding(context.get("episode"))
    if holding is None:
        return None                       # sold before the plan was ready
    plan, set_at = await _plan_for(db_path, holding, view.day)
    if plan is None:
        return None
    plan = _current(plan, holding)
    cover = view.covers.get(holding.hkey)
    quote = await _price_now(holding, now)
    size_note, size_tail, after_tail = await _sentinel_notes(db_path, view.day, plan, lot=context.get("lot"),
                                             exchange=holding.exchange, bought=context["bought"],
                                             bought_px=context["bought_px"], lots=context.get("lots"),
                                             usual=context.get("usual"), after_loss=context.get("after_loss"))
    text = plan_text(holding, plan, lots=context.get("lots"), bought=(context["bought"], context["bought_px"]),
                     cover=cover, after_loss=context.get("after_loss"), day_line=context.get("day_line"),
                     usual=context.get("usual"), quote=quote, now=now, set_at=set_at, card=context.get("card"),
                     card_relation_=context.get("card_relation"), size_note=size_note, size_tail=size_tail,
                     after_tail=after_tail)
    if _coach_on():
        # [N09] The short plan goes; the full one is kept for "more".
        await _keep_full_plan(db_path, view.day, holding, text, now)
        text = short_plan_text(holding, plan, lots=context.get("lots"),
                               bought=(context["bought"], context["bought_px"]), cover=cover,
                               after_loss=context.get("after_loss"), usual=context.get("usual"), quote=quote, now=now,
                               set_at=set_at, card=context.get("card"), card_relation_=context.get("card_relation"))
    text = _with_signs(text, context, holding.tradingsymbol)
    note = await _profit_risk_note(view, now, holding)
    return (f"{note}\n{text}" if note else text), plan_summary(plan, quote, cover, now), None


async def _b_added(db_path: str, context: dict, view: View, now: datetime):
    holding = view.holding(context.get("episode"))
    if holding is None:
        return None
    plan, _set_at = await _plan_for(db_path, holding, view.day)
    plan = _current(plan, holding)
    added = int(context["added"])
    text = added_text(holding, added=added, added_px=context["added_px"], first_px=context.get("first_px"), plan=plan,
                      loss_before=context.get("loss_before"), quote=await _price_now(holding, now),
                      cover=view.covers.get(holding.hkey), now=now, rule=_sentinel_rule("ADD"))
    summary = (f"you added {added}: the plan stop now costs about −{_amt(-_result_at(holding, plan.stop))}"
               if plan is not None and plan.stop is not None else f"you added {added}")
    note = await _profit_risk_note(view, now, holding)
    return (f"{note}\n{text}" if note else text), summary, None


def _own_stop_covers(cover: Optional[Cover], plan: Plan) -> bool:
    """[N06c] The partner's own stops cover every unit at or above the plan stop: they sell by themselves."""
    return (cover is not None and cover.state == "FULL" and bool(cover.stops)
            and min(s["trigger"] for s in cover.stops) >= plan.stop - 1e-9)


def _broken_item(day: str, holding, cover: Optional[Cover], now: datetime) -> Optional[tuple]:
    """[N06c] The BROKEN outbox item when this read sees the trade's price under its plan stop for the first time
    after seeing it over (``_state.above``), from NO_STOP_AFTER past the buy, with no stop of the partner's own at
    or above the plan stop; None otherwise. Only a fresh quote counts (``level_state``)."""
    if not getattr(settings, "PARTNER_WATCH_BROKEN_ENABLED", True):
        return None
    trip = getattr(holding, "trip", None)
    if not holding.open_qty or not holding.position_key or trip is None or trip.carried:
        return None
    meta = _state.planned.get(holding.position_key)
    plan = meta["plan"] if meta is not None else None
    if plan is None or plan.stop is None:
        return None
    episode = _episode(day, holding)
    state = level_state(plan.stop, _state.quotes.get(holding.tradingsymbol), now)
    if state == "VALID":
        _state.above.add(episode)
        return None
    if (state != "CROSSED" or episode not in _state.above or now - trip.first_at < NO_STOP_AFTER
            or _own_stop_covers(cover, plan)):
        return None
    return (f"broken:{episode}", "BROKEN", holding, {"episode": episode}, now, episode)


async def _b_broken(db_path: str, context: dict, view: View, now: datetime):
    """[N06c] Only while still true at send: held, still under the plan stop on a fresh price, no stop of its own
    at or above it."""
    holding = view.holding(context.get("episode"))
    if holding is None or not holding.open_qty:
        return None
    plan, _set_at = await _plan_for(db_path, holding, view.day)
    plan = _current(plan, holding)
    if plan is None or plan.stop is None:
        return None
    quote = await _price_now(holding, now)
    cover = view.covers.get(holding.hkey)
    if level_state(plan.stop, quote, now) != "CROSSED" or _own_stop_covers(cover, plan):
        return None
    contract = contract_of(holding.exchange, holding.tradingsymbol)
    lot = int(getattr(contract, "lot_size", 0) or 0)
    return (broken_text(holding, plan, quote, cover, lot, _state.cash),
            f"under the plan stop {_px(plan.stop)}", None)


async def _b_cover(kind: str, db_path: str, context: dict, view: View, now: datetime):
    """NO_STOP, PARTIAL and REMOVED: only while still true, for the units held then."""
    holding = view.holding(context.get("episode"))
    if holding is None:
        return None
    cover = view.covers.get(holding.hkey)
    if cover is None or cover.state == "UNKNOWN":
        return WAIT
    if cover.state != ("PARTIAL" if kind == "PARTIAL" else "ABSENT"):
        return None                       # a stop is back (or this is now another incident)
    if kind != "REMOVED" and holding.qty != context.get("held"):
        return None                       # the size changed: that has its own message
    plan, set_at = await _plan_for(db_path, holding, view.day)
    plan = _current(plan, holding)
    quote = await _price_now(holding, now)
    if kind == "NO_STOP":
        return (no_stop_text(holding, plan, quote, cover, set_at, now=now), "no stop order yet",
                None)
    if kind == "PARTIAL":
        return (partial_text(holding, cover, plan, quote, set_at, now=now),
                f"a stop covered {cover.covered + cover.exiting} of {holding.qty}", None)
    why = context.get("why") or {}
    summary = "stop sold part, the rest has none" if why.get("kind") == "SOLD" else "stop gone, nothing in its place"
    return removed_text(holding, why, plan, quote, set_at, now=now), summary, None


async def _b_unfilled(db_path: str, context: dict, view: View, now: datetime):
    holding = view.holding(context.get("episode"))
    cover = view.covers.get(holding.hkey) if holding is not None else None
    fired = next((f for f in (cover.fired if cover else []) if f["order_id"] == context.get("order_id")), None)
    if fired is None:
        return None                       # it sold, or it was changed or cancelled
    return (unfilled_text(holding, fired, await _price_now(holding, now), now), "your stop fired and had not sold",
            None)


async def _b_lowered(db_path: str, context: dict, view: View, now: datetime):
    """LOWERED, rebuilt from the latest read: only the moves whose stop still
    waits at its new level (a retry is never about a stop changed since), for
    the units it sells now; judged again on what is left."""
    holding = view.holding(context.get("episode"))
    if holding is None:
        return None
    cover = view.covers.get(holding.hkey)
    stops = {s["id"]: s for s in _all_stops(holding, cover, view.gtts)}
    plan, _set_at = await _plan_for(db_path, holding, view.day)
    if context.get("added"):              # [O24f] several stops changed together: all the new ones still wait
        added, gone = context["added"], context.get("gone") or []
        if any(s["id"] not in stops or abs(stops[s["id"]]["trigger"] - s["trigger"]) > 1e-6 for s in added):
            return None
        return (changed_text(holding, gone, added, context.get("reason") or "FIRST", plan),
                f"stops changed {_triggers(gone)} → {_triggers(added)}", None)
    valid = []
    for move in context.get("moves") or []:
        stop = stops.get(move["id"])
        if stop is None or abs(stop["trigger"] - float(move["new"])) > 1e-6:
            continue                      # that stop no longer waits at the new level
        # [O24f] A replacement is told for the units both stops sell, never more than the stop has now.
        valid.append(dict(move, units=min(int(stop["units"]), holding.qty, int(move.get("units") or holding.qty))))
    reason = moves_reason(holding, valid, plan, bool(context.get("first"))) if valid else None
    if reason is None:
        return None
    if len(valid) == 1:
        move = valid[0]
        part = f" for {move['units']} of {holding.qty}" if move["units"] < holding.qty else ""
        return (lowered_text(holding, move["old"], move["new"], reason, plan, units=move["units"], cover=cover,
                             stop_id=move["id"]), f"stop moved down {_px(move['old'])} → {_px(move['new'])}{part}", None)
    return moved_text(holding, valid, reason, plan, cover=cover), f"{len(valid)} stops moved down", None


async def _b_refused(db_path: str, context: dict, view: View, now: datetime):
    row = next((r for r in view.rows if str(r["order_id"]) == context.get("order_id")), None)
    if row is None:
        return None
    same = [h for h in view.holdings if h.exchange == row["exchange"] and h.tradingsymbol == row["tradingsymbol"]]
    usual = None
    if row["transaction_type"] == "BUY" and _state.cash:
        usual = await _usual_share(db_path, None, view.trips, now, before=_dt(row.get("placed_at")) or now)
    unprotected = ""
    holding = _holding_for(view.holdings, row)
    if row["transaction_type"] == "SELL" and (zerodha._num(row.get("trigger_price")) or 0) > 0 and holding:
        # [O29] A refused stop that leaves the option held with no stop: said, with what selling now gives.
        cover = view.covers.get(holding.hkey)
        if cover is not None and cover.state == "ABSENT":
            unprotected = " No other stop is in Zerodha: nothing limits its loss now."
            quote = await _price_now(holding, now)
            if quote_freshness(quote, now) == "FRESH":
                unprotected += _sell_now(holding, quote, _state.cash)
    in_trades = None
    if row["transaction_type"] == "BUY":
        in_trades = round(sum((h.entry or 0.0) * h.open_qty for h in view.holdings if h.open_qty > 0), 2)
    return (refused_text(row, view.rows, sum(h.qty for h in same) or None, cash=_state.cash, usual=usual,
                         unprotected=unprotected, in_trades=in_trades), "explained Zerodha's refusal", None)


async def _b_close(db_path: str, context: dict, view: View, now: datetime):
    holding = view.holding(context.get("episode"))
    if holding is None:
        return None
    contract = contract_of(holding.exchange, holding.tradingsymbol)
    expiry = getattr(contract, "expiry", None) if contract is not None else None
    expiry_today = expiry == now.date()
    plan, _set_at = await _plan_for(db_path, holding, view.day)
    value = None
    if not expiry_today:
        # [O29] What it is worth now (a current bid, else the last price), the most a night's decay can take.
        quote = await _price_now(holding, now)
        price = ((quote or {}).get("bid") or (quote or {}).get("ltp")) if quote_freshness(quote, now) == "FRESH" else None
        value = price * holding.open_qty if price else None
    expires_next = expiry if expiry is not None and expiry == _next_weekday(now.date()) else None
    return (close_text(holding, expiry_today=expiry_today, theta_day=plan.theta_day if plan else None,
                       expires_next=expires_next, value=value, now=now), _to_close(now).lower(), None)


async def _b_excess(db_path: str, context: dict, view: View, now: datetime):
    holding = view.holding(context.get("episode"))
    if holding is None or holding.qty != context.get("held"):
        return None                       # the size changed: counted again from the next read
    if view.gtts is None and "gtt:" in str(context.get("ids") or ""):
        return WAIT                       # a GTT was counted: wait for the list
    exits = exits_of(view.rows, view.gtts, holding.exchange, holding.tradingsymbol, holding.product)
    total = sum(e["units"] for e in exits)
    if total <= holding.qty:
        return None
    return excess_text(holding, exits), f"sell orders for {total} with {holding.qty} held", None


async def _b_orphan(db_path: str, context: dict, view: View, now: datetime):
    exchange, symbol = context["option"]
    if any(h.exchange == exchange and h.tradingsymbol == symbol for h in view.holdings):
        return None                       # held again
    if view.gtts is None and "gtt:" in str(context.get("ids") or ""):
        return WAIT
    exits = exits_of(view.rows, view.gtts, exchange, symbol, None)
    if not exits:
        return None
    basis = none_held(view.positions, view.carried_known)
    summary = ("sell orders waiting with nothing held" if basis == "ZERODHA" else
               "sell orders waiting; whether anything is held could not be checked")
    return orphan_text(symbol, exits, basis), summary, None


async def _b_product(db_path: str, context: dict, view: View, now: datetime):
    """[O24f] Sells of a product not held, on an option held as another product: only while still so."""
    exchange, symbol, product = context["option"]
    same = [h for h in view.holdings if h.exchange == exchange and h.tradingsymbol == symbol]
    if not same or any(h.product == product for h in same):
        return None                       # nothing held any more (ORPHAN's), or that product is held now
    if view.gtts is None and "gtt:" in str(context.get("ids") or ""):
        return WAIT
    exits = [e for e in exits_of(view.rows, view.gtts, exchange, symbol, product) if e.get("product") == product]
    if not exits:
        return None
    return (product_text(symbol, product, exits, same, none_held(view.positions, view.carried_known)),
            f"{product} sell orders on {same[0].product} units", None)


def _profit_on() -> bool:
    return _sentinel_on() and settings.PARTNER_WATCH_PROFIT_PROTECTION_ENABLED


async def _load_profit_choice(db_path: str, day: str) -> None:
    owner = _state
    if owner.profit_choice_day == day:
        return
    try:
        saved = await _get_state(db_path, f"profit_floor:{day}")
        choice = float(saved) if saved and saved != "auto" else None
    except (sqlite3.Error, ValueError):
        return  # retry the read on a later tick, without discarding any saved choice
    if owner is _state and owner.profit_choice_day != day:
        owner.profit_choice_day, owner.profit_choice = day, choice


def _profit_floor(day: dict, trips: list) -> Optional[float]:
    if not _state.cash or any(not t.exact for t in trips):
        return None
    session = day["at"].astimezone(IST).date().isoformat()
    if _state.profit_choice_day != session:
        return None
    return profit_protection.floor_for(day["best"], _state.cash, _state.profit_choice)


def _profit_exit_result(holding: Holding, price: float) -> Optional[float]:
    """Whole open trip, including partial sales, on the same basis as booked P&L."""
    trip = holding.trip
    if (trip is None or not trip.exact or holding.open_qty != trip.open_qty or holding.converted
            or holding.basis == "ZERODHA" or not trip.entry or not math.isfinite(price) or price <= 0):
        return None
    from partner_coach import round_trip_costs
    proceeds = trip.sell_value + price * holding.open_qty
    costs = round_trip_costs(trip.entry, proceeds / trip.bought, trip.bought, trip.exchange,
                            orders=max(2, trip.buy_orders + trip.sell_orders + 1))
    return proceeds - trip.buy_value - costs


def _profit_mark(holdings: list, now: datetime, booked: float) -> Optional[float]:
    """Mark the whole watched book only with enough fresh displayed bid depth."""
    if len({h.tradingsymbol for h in holdings}) != len(holdings):
        return None  # two products must not reuse the same displayed depth
    total = booked
    for h in holdings:
        quote = _state.quotes.get(h.tradingsymbol)
        if (quote_freshness(quote, now) != "FRESH"
                or _aware(quote["quote_at"]).astimezone(IST).date() != now.date()):
            return None
        price, qty, _, _, sized = exit_fill(quote, h.open_qty)
        if not sized or qty != h.open_qty or price is None:
            return None
        result = _profit_exit_result(h, price)
        if result is None:
            return None
        total += result
    return round(total, 2)


def _profit_phase(booked: float, marked: Optional[float], floor: float, cash: float) -> str:
    observed = min(booked, marked) if marked is not None else booked
    if observed >= floor:
        return "milestone"
    step = int((floor - observed) / (DAY_STEP * cash))
    return f"floor:{step}"


def _giveback_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_GIVEBACK_STOP_ENABLED", False))


def _giveback_value(so_far: dict, holdings: list, now: datetime) -> Optional[float]:
    """The day as it stands: booked, plus open trades at their displayed bids; None while an open trade has no fresh
    full-size bid (no message on an unknown value)."""
    if not holdings:
        return so_far["net"]
    return _profit_mark(holdings, now, so_far["net"])


def _giveback_item(day: str, so_far: Optional[dict], holdings: list, now: datetime):
    """[SN121] The outbox item when the day has been up >= the arm share of the cash and stands at <= 70% of its
    best (booked best and marked values seen this session). At most once per best; a later message needs a new best
    at least 20% higher."""
    if not _giveback_on() or so_far is None or not _state.cash:
        return None
    if _state.gb_day != day:
        _state.gb_day, _state.gb_best, _state.gb_told = day, 0.0, 0.0
    value = _giveback_value(so_far, holdings, now)
    _state.gb_best = max(_state.gb_best, so_far["best"], value if value is not None else 0.0)
    best = _state.gb_best
    if value is None or not profit_protection.giveback_stop(best, value, _state.cash, settings.PARTNER_WATCH_GIVEBACK_ARM,
                                                             settings.PARTNER_WATCH_GIVEBACK_STOP):
        return None
    if _state.gb_told and best < 1.2 * _state.gb_told:
        return None
    _state.gb_told = best
    return (f"gbstop:{day}:{round(best)}", "DAY", None, {"gbstop": round(best, 2)}, now, None)


# --- [PL01 2026-12-02] the P&L levels (partner_pnl_levels) ------------------------------------------------------

LEVEL_LTP_MAX_AGE = timedelta(seconds=60)   # a last traded price read this recently values a warning


def _levels_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_PNL_LEVELS_ENABLED", False))


def _ltp_mark(holdings: list, now: datetime, booked: float) -> Optional[float]:
    """[PL01] The day with open trades at their sizable bids, else at their last traded price (a warning is never
    lost to a thin book). None when an open trade has neither, read in the last LEVEL_LTP_MAX_AGE today."""
    total = booked
    for h in holdings:
        quote = _state.quotes.get(h.tradingsymbol)
        if not quote:
            return None
        price = None
        if quote_freshness(quote, now) == "FRESH":
            fill, qty, _, _, sized = exit_fill(quote, h.open_qty)
            if sized and qty == h.open_qty and fill is not None:
                price = fill
        if price is None:
            looked = _aware(quote.get("looked_at") or quote.get("received_at"))
            ltp = quote.get("ltp")
            if (looked is None or not timedelta(0) <= now - looked <= LEVEL_LTP_MAX_AGE
                    or looked.astimezone(IST).date() != now.astimezone(IST).date() or not ltp):
                return None
            price = float(ltp)
        result = _profit_exit_result(h, price)
        if result is None:
            return None
        total += result
    return round(total, 2)


def _level_values(so_far: Optional[dict], holdings: list, now: datetime) -> tuple:
    """[PL01] (up, down): the day's P&L with open trades at their displayed bids (None when one has no sizable fresh
    bid), and the same with the last traded price where a bid is missing. Booked is after charges, as DAY."""
    booked = so_far["net"] if so_far is not None else 0.0
    if not holdings:
        return booked, booked
    up = _profit_mark(holdings, now, booked)
    return up, (up if up is not None else _ltp_mark(holdings, now, booked))


def _level_name(entry) -> Optional[str]:
    try:
        context = json.loads(entry.context or "null")
    except ValueError:
        return None
    return context.get("level") if isinstance(context, dict) else None


async def _load_levels(db_path: str, day: str) -> pnl_levels.Levels:
    if _state.levels is not None and _state.levels.day == day:
        return _state.levels
    levels = pnl_levels.Levels(day=day)
    try:
        saved = await _get_state(db_path, f"pnl_levels:{day}")
        if saved:
            levels = pnl_levels.Levels.from_json(json.loads(saved))
    except (sqlite3.Error, ValueError, KeyError, TypeError) as exc:
        logger.warning("partner_watch_levels_unread err=%s", type(exc).__name__)
    _state.levels = levels
    return levels


async def _level_items(db_path: str, day: str, so_far: Optional[dict], holdings: list, now: datetime) -> list:
    """[PL01] This tick's level messages: the partner's (into the outbox, kind LEVEL) and the owner's (sent beside
    the tick). The levels are saved whenever they move, so a restart neither repeats nor forgets one."""
    if not _levels_on() or not _state.cash:
        return []
    levels = await _load_levels(db_path, day)
    before = json.dumps(levels.to_json(), sort_keys=True)
    up, down = _level_values(so_far, holdings, now)
    fired = pnl_levels.step(levels, _state.cash, up, down)
    if json.dumps(levels.to_json(), sort_keys=True) != before:
        try:
            await _set_state(db_path, f"pnl_levels:{day}", json.dumps(levels.to_json()), now)
        except sqlite3.Error as exc:
            logger.warning("partner_watch_levels_unsaved err=%s", type(exc).__name__)
    if not fired:
        return []
    logger.info("partner_watch_levels fired=%s up=%s down=%s start=%s", ",".join(sorted(fired)), up, down,
                _state.cash)
    out = []
    partner = pnl_levels.for_partner(fired)
    if partner is not None:
        out.append((f"level:{day}:{partner}:{levels.told[partner]}", "LEVEL", None,
                    {"level": partner, "start": _state.cash, "up": up, "down": down}, now, None))
    owner = pnl_levels.for_owner(fired)
    if owner is not None and getattr(settings, "PARTNER_WATCH_PNL_LEVELS_OWNER_ENABLED", True):
        task = background_tasks.spawn(_send_owner_level(owner, f"{day}:{owner}:{levels.told[owner]}", db_path),
                                      name="partner_watch_owner_level")
        _state.owner_tasks.add(task)
        task.add_done_callback(_state.owner_tasks.discard)
    return out


async def _send_owner_level(name: str, key: str, db_path: Optional[str] = None) -> None:
    """[PL01] The owner's message for a level: bold text, then its sticker, straight to the owner's chat; the
    gateway's relay (plain text) only when the direct send provably did not go. [HL01] A sell-type level carries the
    partner's open trades' exit lines, as the partner's own message does."""
    import partner_market_lines as pml
    message = pnl_levels.OWNER[name]
    try:
        from operator_alert import notify_operator_message
        text = message.text
        if db_path and name in pml.SELL_LEVELS and _state.view is not None:
            note = await _lines_note(db_path, _state.view, datetime.now(IST))
            text = f"{text}\n{note}" if note else text
        ok = await notify_operator_message(text, bold=message.bold, sticker=message.sticker,
                                           sticker_emoji=message.emoji, event="partner_pnl_level")
        logger.info("partner_watch_owner_level key=%s sent=%s", key, ok)
    except Exception as exc:              # never the tick
        logger.warning("partner_watch_owner_level_failed key=%s err=%s", key, type(exc).__name__)


async def _b_level(db_path: str, context: dict, view: View, now: datetime):
    """[PL01] Sent while it is still the news: a congratulation not after the P&L fell back past the buffer, a
    warning not after it climbed back past it. [HL01] A sell-type level carries the open trades' exit lines."""
    import partner_market_lines as pml
    name = context.get("level")
    message = pnl_levels.PARTNER.get(name)
    if message is None or not _state.cash:
        return None
    so_far = day_so_far(view.trips, _state.cash)
    up, down = _level_values(so_far, view.holdings, now)
    if not pnl_levels.still_true(name, _state.cash, up, down):
        return None
    text = message.text
    if name in pml.SELL_LEVELS:
        note = await _lines_note(db_path, view, now)
        text = f"{text}\n{note}" if note else text
    return text, f"P&L level {name}", None


# --- [LP01 2026-12-25] the lot promise (partner_lot_promise) -----------------------------------------------------

LOTS_OWNER_TRIES = 3
LOTS_OWNER_GAP_SEC = 10.0


def _lots_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_LOT_PROMISE_ENABLED", False))


def _lot_of(exchange: str, symbol: str) -> Optional[int]:
    """The option's lot size, kept once known: the morning books, else its underlying's (``zerodha.resolve_option``).
    An option with none is not counted (logged once) and looked up again."""
    if not _state.lot_sizes.get(symbol):
        lot = int(getattr(contract_of(exchange, symbol), "lot_size", 0) or 0)
        if not lot:
            lot = int((zerodha.resolve_option(symbol, exchange) or {}).get("lot_size") or 0)
        if not lot and symbol not in _state.lot_sizes:
            logger.warning("partner_watch_lot_unknown symbol=%s", symbol)
        _state.lot_sizes[symbol] = lot
    return _state.lot_sizes[symbol] or None


async def _load_lots(db_path: str, day: str) -> lot_promise.Told:
    if _state.lots is not None and _state.lots.day == day:
        return _state.lots
    told = lot_promise.Told(day=day)
    try:
        saved = await _get_state(db_path, f"lot_promise:{day}")
        if saved:
            told = lot_promise.Told.from_json(json.loads(saved))
    except (sqlite3.Error, ValueError, KeyError, TypeError, AttributeError) as exc:
        logger.warning("partner_watch_lots_unread err=%s", type(exc).__name__)
    _state.lots = told
    return told


async def _lots_items(db_path: str, day: str, fills: list, now: datetime) -> list:
    """[LP01] This tick's lot-promise message to the partner (outbox, kind LOTS); the owner's go beside the tick. Never
    raises: the tick's protection messages do not depend on it. Waits for the overnight list (what is held today)."""
    if not _lots_on() or not _state.carried_known:
        return []
    try:
        limit = int(settings.PARTNER_WATCH_LOT_PROMISE_MAX)
        found = lot_promise.crossings(fills, _state.carried, _lot_of, limit)
        told = await _load_lots(db_path, day)
        before = json.dumps(told.to_json())
        over, back = lot_promise.step(told, found, now)
        if json.dumps(told.to_json()) != before:
            try:
                await _set_state(db_path, f"lot_promise:{day}", json.dumps(told.to_json()), now)
            except sqlite3.Error as exc:
                logger.warning("partner_watch_lots_unsaved err=%s", type(exc).__name__)
        out = []
        if over is not None:
            logger.info("partner_watch_lots_over lots=%g orders=%s", over.lots, ",".join(over.orders))
            _tell_owner_lots(lot_promise.owner_over_text(over, limit, _option))
            out.append((f"lots:{day}:{'+'.join(over.orders)}", "LOTS", None,
                        {"text": lot_promise.partner_text(over, limit), "summary": "broken lot promise",
                         "lots": over.lots}, over.at, None))
        if back is not None:
            logger.info("partner_watch_lots_back lots=%g", back.lots)
            _tell_owner_lots(lot_promise.owner_back_text(back, limit, _option))
        return out
    except Exception as exc:
        logger.warning("partner_watch_lots_failed err=%s", type(exc).__name__)
        return []


def _tell_owner_lots(text: str) -> None:
    """[LP01] The owner's lot messages, one after the other beside the tick (the way back never before the buy)."""
    _state.lots_owner.append(text)
    if _state.lots_task is None or _state.lots_task.done():
        _state.lots_task = background_tasks.spawn(_send_owner_lots(_state.lots_owner), name="partner_watch_owner_lots")
        _state.owner_tasks.add(_state.lots_task)
        _state.lots_task.add_done_callback(_state.owner_tasks.discard)


async def _send_owner_lots(waiting: list) -> None:
    """Each text up to LOTS_OWNER_TRIES times: a rare second copy is better than the owner not knowing."""
    from operator_alert import notify_operator_message
    while waiting:
        sent = False
        for attempt in range(LOTS_OWNER_TRIES):
            if attempt:
                await asyncio.sleep(LOTS_OWNER_GAP_SEC)
            try:
                sent = bool(await notify_operator_message(waiting[0], bold=True, event="partner_lot_promise"))
            except Exception as exc:      # never the tick
                logger.warning("partner_watch_owner_lots_failed err=%s", type(exc).__name__)
            if sent:
                break
        logger.info("partner_watch_owner_lots sent=%s", sent)
        waiting.pop(0)


def _profit_plan_loss(holdings: list) -> Optional[float]:
    loss = 0.0
    for holding in holdings:
        meta = _state.planned.get(holding.position_key)
        plan = meta["plan"] if meta else None
        if plan is None or plan.stop is None:
            return None
        result = _profit_exit_result(holding, plan.stop)
        if result is None:
            return None
        loss += max(-result, 0.0)  # no credit for projected profits on another leg
    return round(loss, 2)


def _profit_direction(bars, quote: Optional[dict], now: datetime) -> str:
    if quote_freshness(quote, now) != "FRESH":
        return "UNKNOWN"
    traded = _aware(quote.get("trade_at"))
    if traded is None or not -QUOTE_CLOCK_SKEW <= now - traded <= QUOTE_FRESH:
        return "UNKNOWN"
    price = zerodha._num(quote.get("ltp"))
    if price is None:
        return "UNKNOWN"
    return profit_protection.futures_direction(bars, price, now.astimezone(IST).replace(tzinfo=None))


def _profit_boundary(now: datetime) -> datetime:
    return now.replace(minute=now.minute // 5 * 5, second=0, microsecond=0)


async def _profit_read_direction(subject, now: datetime) -> str:
    market = _state.market
    contract = contract_of(subject.exchange, subject.tradingsymbol) if market and subject is not None else None
    future = contract.front_future(now.date()) if contract is not None else None
    if future is None:
        return "UNKNOWN"
    symbol = future.tradingsymbol
    boundary = _profit_boundary(now)
    saved_at, bars = _state.profit_bars.get(symbol, (None, None))
    quote = _state.quotes.get(symbol)
    if saved_at == boundary and quote_freshness(quote, now) == "FRESH":
        return _profit_direction(bars, quote, now)

    async def read():
        return await asyncio.gather(
            market.candles(future, "5minute", now - timedelta(minutes=20), now) if saved_at != boundary
            else asyncio.sleep(0, result=bars),
            _quotes(market, [future], now),
        )

    owner = _state
    try:
        bars, quotes = await asyncio.wait_for(read(), PROFIT_MARKET_TIMEOUT)
        if owner is _state:
            owner.profit_bars[symbol] = (boundary, bars)
        return _profit_direction(bars, quotes.get(symbol), now)
    except Exception as exc:
        logger.info("partner_profit_trend_unavailable err=%s", type(exc).__name__)
        return "UNKNOWN"


async def _profit_trend(subject, now: datetime, direction: Optional[str] = None, *, advise: bool = True) -> str:
    symbol = subject.tradingsymbol if subject is not None else ""
    label = _future_of(symbol).removesuffix(" future")
    if direction is None:
        direction = await _profit_read_direction(subject, now)
    return profit_protection.trend_note(direction, label, symbol[-2:], advise=advise)


async def _profit_risk_note(view: Optional[View], now: datetime, subject, *,
                            candidate: Optional[Plan] = None, direction: Optional[str] = None) -> str:
    if (not _profit_on() or view is None or view.day != now.date().isoformat()
            or not timedelta(0) <= now - view.at <= VIEW_FRESH):
        return ""
    day = day_so_far(view.trips, _state.cash)
    floor = _profit_floor(day, view.trips) if day else None
    if floor is None:
        return ""
    if direction is None:
        direction = await _profit_read_direction(subject, now)
    side = subject.tradingsymbol[-2:]
    adverse = (direction, side) in (("DOWN", "CE"), ("UP", "PE"))
    loss = _profit_plan_loss(view.holdings)
    if loss is None or (candidate is not None and (candidate.stop is None or candidate.loss is None)):
        if candidate is None and not adverse:
            return ""
        return (f"🛡 Profit floor {_amt(floor)}. Combined risk is unclear until all plan stops are known.\n"
                f"{await _profit_trend(subject, now, direction, advise=adverse)}")
    if candidate is not None:
        loss += max(candidate.loss, 0.0)
    projected = day["net"] - loss
    if projected >= floor and candidate is None and not adverse:
        return ""
    risk = ("Reduce size or pause new buys." if projected < floor else "Keep risk within this buffer.")
    return (f"🛡 Profit floor {_amt(floor)}. After combined plan losses of {_amt(loss)}, "
            f"estimated profit {_signed(projected)}. {risk}\n"
            f"{await _profit_trend(subject, now, direction, advise=projected >= floor)}")


async def _profit_day_text(day: dict, floor: float, view: View, now: datetime, phase: str) -> str:
    marked = _profit_mark(view.holdings, now, day["net"])
    current = _profit_phase(day["net"], marked, floor, _state.cash)
    if current != phase or day["net"] < 0:
        return ""  # newer profit state or the existing loss message takes precedence
    breached = phase != "milestone"
    subject = max(view.holdings, key=lambda h: (h.entry or 0) * h.open_qty, default=None)
    if subject is None:
        subject = max((t for t in view.trips if t.closed_at), key=lambda t: t.closed_at, default=None)
    room = max(0.0, day["net"] - floor)
    mark = f" With open positions at displayed bids {_signed(marked)}." if view.holdings and marked is not None else ""
    action = ("Profit floor breached. Pause new buys and review open risk." if breached else
              f"Booked profit buffer {_amt(room)}.")
    if not breached and _state.profit_choice is None:
        action += f" Send protect {floor:.0f} to set this floor for today."
    return (f"🛡 Booked {_signed(day['net'])}, best {_signed(day['best'])}, profit floor {_amt(floor)}.{mark}\n"
            f"{action}\n{await _profit_trend(subject, now, advise=not breached)}")


async def _b_day(db_path: str, context: dict, view: View, now: datetime):
    """[HL01] The DAY message (``_b_day_text``) with the open trades' exit lines after it."""
    built = await _b_day_text(db_path, context, view, now)
    if built is None or not view.holdings:
        return built
    note = await _lines_note(db_path, view, now)
    return (f"{built[0]}\n{note}", *built[1:]) if note else built


async def _b_day_text(db_path: str, context: dict, view: View, now: datetime):
    """[O26] From the latest read: not sent when the day is no longer at that step (back above it, or past the
    next one, whose own message tells it)."""
    so_far = day_so_far(view.trips, _state.cash)
    if so_far is None:
        return None
    if context.get("gbstop") is not None:
        # [SN121] Rebuilt at send time: not sent when the day has recovered above the stop line.
        value = _giveback_value(so_far, view.holdings, now)
        best = max(float(context["gbstop"]), so_far["best"], value if value is not None else 0.0)
        if value is None or not profit_protection.giveback_stop(best, value, _state.cash or 0.0,
                                                                settings.PARTNER_WATCH_GIVEBACK_ARM,
                                                                settings.PARTNER_WATCH_GIVEBACK_STOP):
            return None
        return (profit_protection.giveback_stop_text(best, value), "give-back stop", None)
    floor = _profit_floor(so_far, view.trips) if _profit_on() else None
    if context.get("profit"):
        if floor is None:
            return None
        text = await _profit_day_text(so_far, floor, view, now, context["profit"])
        return (text, "profit protection", None) if text else None
    if context.get("giveback"):
        # [N04-B] Still at that step from the same best (a new best or a further step has its own message).
        best_at = so_far["best_at"].isoformat() if so_far["best_at"] is not None else None
        if so_far["giveback"] != context["giveback"] or best_at != context.get("best_at"):
            return None
        if floor is not None:
            return None  # the active floor replaces the prior giveback message
        return (day_text(so_far, _state.cash, giveback=True),
                f"day so far {_signed(so_far['net'])}, {_amt(so_far['given'])} under its best", None)
    if context.get("coach"):
        # [N09] Still at that told step (a later one has its own message), in two lines.
        if coach_step(so_far["step"]) != context.get("step"):
            return None
        return short_day_text(so_far, _state.cash), f"day so far {_signed(so_far['net'])}", None
    if so_far["step"] != context.get("step"):
        return None
    return day_text(so_far, _state.cash), f"day so far {_signed(so_far['net'])}", None


# ---------------------------------------------------------------------------
# [N06 2026-11-04] The Sentinel's own way of trading, as advice (partner_sentinel)
# ---------------------------------------------------------------------------

def _sentinel_on() -> bool:
    return bool(getattr(settings, "PARTNER_SENTINEL_ADVICE_ENABLED", False))


def _sentinel_rule(which: str) -> str:
    """The Sentinel's own rule on adding to a trade ("ADD") or after a loss ("AFTER_LOSS"); "" when off."""
    if not _sentinel_on():
        return ""
    import partner_sentinel as ps
    return ps.ADD_RULE if which == "ADD" else ps.AFTER_LOSS_RULE


async def _sentinel_records(db_path: str, day: str) -> dict:
    """The partner's records on the warnings (partner_watch_score's frozen rule, the days before today); {} when
    off or unreadable. Worked out once a day."""
    if not _sentinel_on():
        return {}
    import partner_sentinel as ps
    try:
        return await asyncio.to_thread(ps.records, db_path, day)
    except Exception as exc:          # no record: the lines are left out, never the message
        logger.warning("partner_sentinel_records_failed err=%s", type(exc).__name__)
        return {}


async def _sentinel_notes(db_path: str, day: str, plan: Optional[Plan], *, lot: Optional[int], exchange: str,
                          bought: Optional[int], bought_px: Optional[float], lots: Optional[int],
                          usual: Optional[float], after_loss: Optional[dict]) -> tuple:
    """(size line, size tail, after-loss tail) for a PLAN or a check. The size line: the loss at the plan stop for
    1 and 2 lots. The tails end the size warning and the after-loss warning lines: the partner's own record on
    that warning (only while the frozen score supports it) and, after a loss, the Sentinel's own rule. The text
    decides whether each warning line appears; the tails go only on a line that does. ("", "", "") when off."""
    if not _sentinel_on() or plan is None:
        return "", "", ""
    import partner_sentinel as ps
    size_note = ""
    if plan.stop is not None and plan.stop_basis in ("INDEX", "SWING", "CARD") and lot:
        size_note = ps.size_line(ps.size_advice(plan.entry, plan.stop, lot, plan.cash, exchange or "NFO"))
    recs = await _sentinel_records(db_path, day)
    size_tail = ps.record_tail(recs, "UNUSUAL_SIZE")
    after_tail = (ps.record_tail(recs, "AFTER_LOSS") + " " + ps.AFTER_LOSS_RULE) if after_loss else ""
    return size_note, size_tail, after_tail


async def _sentinel_items(db_path: str, day: str, now: datetime, holdings: list) -> list:
    """The Sentinel's own main trades to tell now, as outbox items with fixed text (partner_sentinel.events): a buy
    while fresh; a sale only once its buy was sent, with what the partner still holds of that option. [] when off.
    Never fails the tick."""
    if not _sentinel_on():
        return []
    import partner_sentinel as ps
    try:
        found = await asyncio.to_thread(ps.events, db_path, day, now)
    except Exception as exc:
        logger.warning("partner_sentinel_read_failed err=%s", type(exc).__name__)
        return []
    found = [f for f in found if f[0] not in _state.enqueued]
    if not found:
        return []
    told: set = set()
    wanted = sorted({ps.buy_key(f[0]) for f in found if ps.is_sale(f[0])})
    if wanted:
        async with aiosqlite.connect(db_path) as db:
            rows = await (await db.execute(
                f"SELECT message_key FROM partner_watch_messages WHERE sent=1 AND message_key IN "
                f"({','.join('?' * len(wanted))})", wanted)).fetchall()
        told = {row[0] for row in rows}
    items = []
    for key, kind, build, at, symbol in found:
        if ps.is_sale(key) and ps.buy_key(key) not in told:
            continue                  # its buy was not told (seen late, or still sending): not this sale either
        try:
            text = build(_state.cash)
        except Exception as exc:      # odd stored values: this one is left out, never the tick
            logger.warning("partner_sentinel_text_failed key=%s err=%s", key, type(exc).__name__)
            continue
        if ps.is_sale(key):
            held = sum(h.open_qty for h in holdings if h.tradingsymbol == symbol)
            if held:
                text += f" You still hold {held} of it."
        items.append((key, kind, None, {"text": text, "summary": text.split("\n", 1)[0][:120]}, at, None))
    return items


# ---------------------------------------------------------------------------
# [N09 2026-11-09] The coach: a plan before the open with the partner's own rule, a losing run with something to
# wait for, short buy and day messages, the full plan on request (partner_habits: the record)
# ---------------------------------------------------------------------------
# Nov 9: 31 buys from 09:15 to 12:04, 25 of 30 closed trades lost, while the watch sent 59 messages (PLANs of six to
# eight lines after each buy, six identical DAY updates) and the 09:50 plan came after 11 trades. The partner's
# record over 10 sessions: mornings ended down on 8; trades closed within 2 minutes won 14%, trades held 15-60
# minutes 49%. The coach says that record before the open, lets them choose their own rule and reminds them of it
# once, and after a losing run gives them a level to wait for. Nothing is blocked, placed or recommended.

GAMEPLAN_FROM_MIN = 9 * 60             # the 09:00 prompt job sends it (the watch's ticks start at 09:15)
GAMEPLAN_UNTIL_MIN = 11 * 60
EARLY_END_MIN = 10 * 60
COACH_DAY_STEPS = (2, 4, 6)             # DAY_STEPs of the day's loss that are told (20%, 40%, 60% of cash)
STREAK_AT = (2, 4)                      # losses in a row that are told
STREAK_GAP = timedelta(minutes=10)      # a later size is told only this long after the run's first told loss
                                        # (Nov 9: the 2nd loss at 09:26 and the 4th at 09:27 would be two messages)
RANGE_BARS = 6                          # the five-minute bars a range is read over (30 minutes)
RANGE_MIN_BARS = 2
COACH_MARKET_TIMEOUT = 1.5
BREAK_SETTLE = timedelta(seconds=5)     # a five-minute bar is looked at this long after it ends
BREAK_UNTIL_MIN = 15 * 60 + 15
RULE_TRADES = 3
RULE_STOP = 0.10
RULE_CHOICES = {"T3": {"trades": RULE_TRADES, "stop": None}, "S10": {"trades": None, "stop": RULE_STOP},
                "BOTH": {"trades": RULE_TRADES, "stop": RULE_STOP}, "NONE": {"trades": None, "stop": None}}
MORE_WORDS = ("more", "details")
WATCH_ON_COACH_TEXT = ("✅ Trade watch on until {close}: missing or moved stops, refused orders, a trade under its "
                       "plan stop, a losing run, the day's loss at 20/40/60% of cash. Messages only.\n"
                       "🔎 Before a buy, send the option, e.g. 76700 ce.")
RULE_HELP = ("🧭 Send rule 3 (trades before 10:00), rule 10% (stop the day at −10% of cash), rule 3 10% for both, or "
             "rule none.")


def _coach_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_COACH_ENABLED", False))


def coach_step(step: int) -> int:
    """The told step for a day's loss ``step`` (in DAY_STEPs): the largest of COACH_DAY_STEPS reached, or 0."""
    return max((s for s in COACH_DAY_STEPS if s <= step), default=0)


def _minute(at: datetime) -> int:
    local = at.astimezone(IST)
    return local.hour * 60 + local.minute


def losing_run(trips: list) -> list:
    """Today's trades closed at a loss since the last close that was not a loss, in close order; [] when the
    latest close was not a loss."""
    closed = sorted((t for t in trips if not t.carried and t.closed_at is not None and t.realised() is not None),
                    key=lambda t: (t.closed_at, t.key))
    run: list = []
    for trip in reversed(closed):
        if trip.realised() >= 0:
            break
        run.append(trip)
    return run[::-1]


def streak_size(run: list) -> int:
    """The told size of a losing run: the largest of STREAK_AT it has reached (0 under the first), a later size
    only once its loss came STREAK_GAP after the loss that reached the first size."""
    first = STREAK_AT[0]
    sizes = [k for k in STREAK_AT if k <= len(run)
             and (k == first or run[k - 1].closed_at - run[first - 1].closed_at >= STREAK_GAP)]
    return max(sizes, default=0)


def _floor_times(value: float) -> int:
    return int(math.floor(value + 1e-9))


def _plan_warning(plan: Plan, *, card: Optional[dict], on_card: bool, relation: Optional[str], paid: float,
                  bought_px: float, after_loss: Optional[dict], usual: Optional[float]) -> str:
    """The short plan's one warning, the strongest: the card (paid over its limit, or not its trade); a buy at
    least twice the size of the trade just lost; a buy far over the partner's usual share; minutes after a
    loss. Sizes are rounded down, so "4×" is at least four times."""
    from partner_insights import USUAL_SIZE_MULT
    import partner_habits
    if on_card:
        limit = card.get("buy_limit")
        if limit and bought_px > float(limit) + 1e-9:
            return f"⚠️ You paid {_px(bought_px)}; the card said buy up to {_px(float(limit))}."
    elif card is not None and relation:
        return _card_note(card, relation)
    last = (after_loss or {}).get("last_value")
    if after_loss and last and paid >= partner_habits.BIG_MULT * last:
        return (f"⚠️ {_floor_times(paid / last)}× the size of the trade you just lost (−{_amt(after_loss['loss'])}), "
                f"{after_loss['minutes']} min after it.")
    if usual and plan.cash and paid / plan.cash > USUAL_SIZE_MULT * usual:
        return f"⚠️ {_pct_down(paid / plan.cash)} of your cash in this trade: much more than your usual {usual:.0%}."
    if after_loss:
        return f"⚠️ {after_loss['minutes']} min after a −{_amt(after_loss['loss'])} loss."
    return ""


def short_plan_text(position, plan: Plan, *, lots: Optional[int], bought: Optional[tuple] = None,
                    cover: Optional[Cover] = None, after_loss: Optional[dict] = None, usual: Optional[float] = None,
                    quote: Optional[dict] = None, now: Optional[datetime] = None, set_at: Optional[datetime] = None,
                    card: Optional[dict] = None, card_relation_: Optional[str] = None) -> str:
    """[N09] The PLAN in at most four lines: the buy; its stop and the loss there (the card's target too, on a
    card buy); one warning (``_plan_warning``); what to do about the stop (``stop_advice``). The full plan
    (``plan_text``) is sent on "more"."""
    name = _name(position)
    bought_qty, bought_px = bought or (plan.qty, plan.entry)
    size = f"{lots} lot{'s' if lots != 1 else ''} ({bought_qty})" if lots else f"{bought_qty}"
    on_card = card is not None and plan.stop_basis == "CARD"
    lines = [f"🟢 You bought {name} · {size} at {_px(bought_px)}" + (f" on the {card['at']} card" if on_card else "")]
    share = _share(plan.loss, plan.cash)
    state = level_state(plan.stop, quote, now)
    warning = _plan_warning(plan, card=card, on_card=on_card, relation=card_relation_, paid=bought_qty * bought_px,
                            bought_px=bought_px, after_loss=after_loss, usual=usual)
    if (state == "VALID" and (cover is None or cover.state == "ABSENT") and plan.stop_basis in ("INDEX", "SWING")
            and not on_card):
        # The common case in one line: nothing protects it yet and the price was just read over the stop.
        lines.append(f"🛑 Place an SL sell now: trigger {_px(plan.stop)}, limit a little under it. If it sells there: "
                     f"about −{_amt(plan.loss)} with charges{share}.")
        return "\n".join(lines + ([warning] if warning else []))
    if state == "CROSSED":
        lines.append(f"🛑 The price ({_px(quote['ltp'])}) is already under the plan stop {_px(plan.stop)}, the level "
                     f"where this trade is wrong.{_sell_now(position, quote, plan.cash)}")
    elif on_card:
        line = f"🛑 Card stop {_px(plan.stop)}: about −{_amt(plan.loss)} with charges{share} if it sells there."
        if card.get("target"):
            low, high = card.get("target_low"), float(card["target"])
            line += f" 🎯 Card target ≈₹{float(low):,.0f}–{high:,.0f}." if low else f" 🎯 Card target ≈₹{high:,.0f}."
        lines.append(line)
    elif plan.stop is not None and plan.stop_basis in ("INDEX", "SWING"):
        lines.append(f"🛑 Plan stop {_px(plan.stop)}: about −{_amt(plan.loss)} with charges{share} if it sells "
                     f"there.")
    else:
        lines.append("🛑 " + _no_level_line(position, plan, cover, share))
    if warning:
        lines.append(warning)
    advice = stop_advice(position, plan, cover, quote, now=now, set_at=set_at)
    if advice:
        lines.append(advice)
    return "\n".join(lines)


def short_day_text(day: dict, cash: float) -> str:
    """[N09] The day's loss in two lines (three with options held from an earlier day)."""
    from partner_coach import REENTRY_WINDOW_MIN
    counts = []
    if day["closed"]:
        counts.append(f"{day['closed']} closed, {day['lost']} lost")
    if day.get("charges"):
        counts.append(f"charges ≈{_amt(day['charges'])}")
    lines = [f"📉 Today so far: {_signed(day['net'])} after charges, {_pct_down(day['share'])} of your cash"
             + "".join(f" · {part}" for part in counts) + "."]
    if day.get("held"):
        lines.append(f"{day['held']} held from an earlier day and sold today: {_signed(day['held_sum'])} against "
                     f"what you paid.")
    if day["quick"]:
        lines.append(f"{day['quick']} of them bought within {REENTRY_WINDOW_MIN} min of a losing exit: "
                     f"{_signed(day['quick_sum'])} together.")
    return "\n".join(lines)


async def _keep_full_plan(db_path: str, day: str, holding, text: str, now: datetime) -> None:
    await _set_state(db_path, f"plan_long:{day}",
                     json.dumps({"name": _name(holding), "at": _hms(now), "text": text}), now)


# --- the partner's own rule -----------------------------------------------------------------------------------

def rule_label(rule: Optional[dict]) -> str:
    parts = []
    if rule and rule.get("trades"):
        parts.append(f"{rule['trades']} trades before 10:00")
    if rule and rule.get("stop"):
        parts.append(f"stop at −{rule['stop']:.0%} of cash")
    return " · ".join(parts) if parts else "no rule"


def parse_rule(text: str) -> Optional[dict]:
    """"rule 3", "rule 10%", "rule 3 10%", "rule 3 trades", "rule none" -> {"trades", "stop"}; None when unclear.
    Trades 1-20 before 10:00; a stop of 1-50% of the day's cash."""
    words = text.strip().lower().replace("−", "-").split()[1:]
    if not words:
        return None
    if words in (["none"], ["off"], ["no"]):
        return {"trades": None, "stop": None}
    trades = stop = None
    for word in words:
        percent = re.fullmatch(r"-?(\d{1,2})%", word)
        count = re.fullmatch(r"(\d{1,2})", word)
        if percent and stop is None and 1 <= int(percent[1]) <= 50:
            stop = int(percent[1]) / 100
        elif count and trades is None and 1 <= int(count[1]) <= 20:
            trades = int(count[1])
        elif word not in ("trades", "trade", "and", "before", "10:00"):
            return None
    return {"trades": trades, "stop": stop} if (trades or stop) else None


def rule_set_text(rule: dict) -> str:
    if not rule.get("trades") and not rule.get("stop"):
        return "✅ No rule today. The watch goes on as usual."
    return (f"✅ Today's rule: {rule_label(rule)}. Your choice: I'll remind you once when you reach it; nothing is "
            f"blocked.")


def rule_trades_text(count: int, chosen: int) -> str:
    return f"🧭 Trade {count} before 10:00: your rule this morning was {chosen}. Your call from here."


def rule_stop_text(day: dict, stop: float) -> str:
    return (f"🧭 Today is at {_signed(day['net'])} after charges, {_pct_down(day['share'])} of your cash: past the "
            f"−{stop:.0%} you chose this morning. Your call from here.")


async def _save_rule(db_path: str, day: str, rule: dict, now: datetime) -> None:
    await _set_state(db_path, f"rule:{day}", json.dumps(rule), now)
    _state.rule_day, _state.rule = day, rule


async def _load_rule(db_path: str, day: str) -> None:
    if _state.rule_day == day:
        return
    try:
        saved = await _get_state(db_path, f"rule:{day}")
        rule = json.loads(saved) if saved else None
    except (sqlite3.Error, ValueError):
        return                            # read again on a later tick
    _state.rule_day, _state.rule = day, rule if isinstance(rule, dict) else None


async def _tap_rule(db_path: str, ymd: str, code: str, now: datetime) -> str:
    """A tap on the morning plan's buttons (``watch:rule:YYYYMMDD:CODE``): saved for that day only, confirmed in
    the chat; the tap's answer is the same line."""
    now = now.astimezone(IST)
    rule = RULE_CHOICES.get(code)
    if rule is None:
        return "Unknown button."
    if ymd != now.strftime("%Y%m%d"):
        return "That plan was for an earlier day."
    day = now.date().isoformat()
    await init_partner_watch_db(db_path)
    _state.clock = _state.clock or (now, _time.monotonic())
    await _save_rule(db_path, day, dict(rule), now)
    text = rule_set_text(rule)
    await _say(db_path, f"rule_set:{day}:{now.isoformat()}", day, "RULE", text, now)
    logger.info("partner_watch_rule source=button rule=%s", code)
    return text[:190]


async def _answer_rule(db_path: str, text: str, now: datetime, key: str, asked_at: Optional[datetime]) -> str:
    now = now.astimezone(IST)
    day = now.date().isoformat()
    await init_partner_watch_db(db_path)
    _state.clock = _state.clock or (now, _time.monotonic())
    rule = parse_rule(text)
    if asked_at is not None and asked_at.astimezone(IST).date() != now.date():
        reply = "🧭 Send today's rule again. That one was for an earlier day."
    elif rule is None:
        reply = RULE_HELP
    else:
        await _save_rule(db_path, day, rule, now)
        reply = rule_set_text(rule)
    await _say(db_path, key, day, "RULE", reply, now, event_at=asked_at)
    logger.info("partner_watch_rule source=text parsed=%s", rule is not None)
    return "rule"


async def _last_full_check(db_path: str, day: str) -> Optional[dict]:
    """[CQ01] The latest sent short check's full text today: {"name", "at" (HH:MM:SS of its prices), "text"}."""
    try:
        async with aiosqlite.connect(db_path) as db:
            rows = await (await db.execute(
                "SELECT context FROM partner_watch_messages WHERE session_date=? AND kind='CHECK' AND sent=1 "
                "ORDER BY COALESCE(sent_at, created_at) DESC LIMIT 5", (day,))).fetchall()
    except sqlite3.Error:
        return None
    for (raw,) in rows:
        try:
            ctx = json.loads(raw or "null")
        except ValueError:
            continue
        if isinstance(ctx, dict) and ctx.get("full"):
            symbol = (ctx.get("contract") or {}).get("tradingsymbol")
            at = _dt(ctx.get("read_at"))
            return {"name": _option(symbol) if symbol else "the option", "text": ctx["full"],
                    "at": _hms(at) if at else ""}
        return None                       # the latest check was a full one already
    return None


async def _answer_more(db_path: str, now: datetime, key: str, asked_at: Optional[datetime]) -> str:
    """"more": the full plan of the latest buy, as it was worked out for its PLAN (its prices are that time's).
    [CQ01] Or the full check, when the latest short check came after that plan."""
    now = now.astimezone(IST)
    day = now.date().isoformat()
    await init_partner_watch_db(db_path)
    _state.clock = _state.clock or (now, _time.monotonic())
    try:
        raw = await _get_state(db_path, f"plan_long:{day}")
        saved = json.loads(raw) if raw else None
    except (sqlite3.Error, ValueError):
        saved = None
    check = await _last_full_check(db_path, day)
    if check is not None and (not isinstance(saved, dict) or not saved.get("text")
                              or check["at"] >= str(saved.get("at") or "")):
        # [CQ01] The latest short check came after the latest buy's plan: its full check.
        reply = f"🔎 The full check of {check['name']}, as worked out at {check['at']}:\n{check['text']}"
    elif not isinstance(saved, dict) or not saved.get("text"):
        reply = "📋 No buy today yet: the full plan comes with the first one."
    else:
        reply = f"📋 The full plan for your {saved['name']} buy, as worked out at {saved['at']}:\n{saved['text']}"
    await _say(db_path, key, day, "MORE", reply, now, event_at=asked_at)
    return "more"


# --- the morning plan -----------------------------------------------------------------------------------------

async def _record_today(db_path: str, day: str) -> dict:
    """The partner's record over the sessions before ``day`` (partner_habits), read once a day."""
    import partner_habits
    if _state.habits is not None and _state.habits[0] == day:
        return _state.habits[1]
    try:
        rec = await asyncio.to_thread(partner_habits.record_before, db_path, day)
    except Exception as exc:              # no record: its lines are left out, never the message
        logger.warning("partner_watch_habits_failed err=%s", type(exc).__name__)
        return {}
    _state.habits = (day, rec)
    return rec


def _expiry_lines(today: date) -> list:
    """Which index's weekly options expire today, from today's instrument book (none said when it is not
    today's): Nov 9, NIFTY's Tuesday expiry moved to Monday for a holiday."""
    lines = []
    try:
        from fno_underlyings import get_instruments_for
        for name in ("NIFTY", "SENSEX"):
            book = get_instruments_for(name)
            if book.ready(today) and book.is_expiry_day(today):
                lines.append(f"⏳ {name} options expire today: without a move they lose value fast.")
    except Exception as exc:
        logger.warning("partner_watch_gameplan_expiry_failed err=%s", type(exc).__name__)
    return lines


def gameplan_text(today: date, expiry: list, record_line: str) -> str:
    lines = [f"🧭 Plan for today · {today:%a %d %b}", *expiry]
    if record_line:
        lines.append(record_line)
    lines.append("Pick a rule for today: your choice, and I'll remind you once when you reach it. Buy messages are "
                 "short now: send more for the full plan.")
    return "\n".join(lines)


def rule_keyboard(today: date) -> dict:
    ymd = today.strftime("%Y%m%d")

    def button(label: str, code: str) -> dict:
        return {"text": label, "callback_data": f"{QUIET_PREFIX}:rule:{ymd}:{code}"}

    return {"inline_keyboard": [[button(f"{RULE_TRADES} trades before 10:00", "T3"),
                                 button(f"Stop at −{RULE_STOP:.0%} today", "S10")],
                                [button("Both", "BOTH"), button("No rule today", "NONE")]]}


async def send_gameplan(now: Optional[datetime] = None) -> bool:
    """[N09] The morning plan, once a day: from the 09:00 prompt job, after a later login, or (missed) from the
    first ticks, between 09:00 and 11:00. Whether it was put in the outbox now."""
    now = (now or datetime.now(IST)).astimezone(IST)
    if not (enabled() and _coach_on()) or not GAMEPLAN_FROM_MIN <= _minute(now) < GAMEPLAN_UNTIL_MIN:
        return False
    if not await _is_trading_day(now):
        return False
    db_path = settings.DB_PATH
    await init_partner_watch_db(db_path)
    _state.clock = _state.clock or (now, _time.monotonic())
    return await _send_gameplan(db_path, now.date().isoformat(), now)


async def _send_gameplan(db_path: str, day: str, now: datetime) -> bool:
    import partner_habits
    if f"gameplan:{day}" in _state.enqueued:
        return False
    try:
        today = date.fromisoformat(day)
        record_line = partner_habits.record_line(await _record_today(db_path, day) or {})
        text = gameplan_text(today, _expiry_lines(today), record_line)
        if await _enqueue(db_path, f"gameplan:{day}", day, "GAMEPLAN", None, now,
                          context={"text": text, "summary": "plan for today", "keyboard": rule_keyboard(today)}):
            await _wait_within([_kick()], DELIVERY_INLINE_SEC, _time.monotonic() + DELIVERY_INLINE_SEC)
            return True
    except Exception as exc:              # the plan is left out today, never the job or the tick
        logger.warning("partner_watch_gameplan_failed err=%s", type(exc).__name__)
    return False


# --- the items a tick adds -------------------------------------------------------------------------------------

async def _coach_items(db_path: str, day: str, now: datetime, trips: list, so_far: Optional[dict]) -> list:
    """The morning plan (started beside the tick, once a day, 09:05-11:00); the partner's own rule reminded once
    each; a losing run at STREAK_AT; and an armed range break looked at once a five-minute bar."""
    items: list = []
    minute = _minute(now)
    if (GAMEPLAN_FROM_MIN <= minute < GAMEPLAN_UNTIL_MIN and f"gameplan:{day}" not in _state.enqueued
            and (_state.gameplan_task is None or _state.gameplan_task.done())):
        _state.gameplan_task = background_tasks.spawn(_send_gameplan(db_path, day, now),
                                                      name="partner_watch_gameplan")
    await _load_rule(db_path, day)
    rule = _state.rule if _state.rule_day == day else None
    today = [t for t in trips if not t.carried]
    if rule and rule.get("trades"):
        early = sorted((t for t in today if _minute(t.first_at) < EARLY_END_MIN), key=lambda t: t.first_at)
        if len(early) >= rule["trades"]:
            items.append((f"rule:{day}:trades", "RULE", None,
                          {"text": rule_trades_text(len(early), rule["trades"]), "summary": "own rule: trades"},
                          early[rule["trades"] - 1].first_at, None))
    if (rule and rule.get("stop") and so_far is not None and _state.cash
            and so_far["net"] <= -rule["stop"] * _state.cash):
        items.append((f"rule:{day}:stop", "RULE", None,
                      {"text": rule_stop_text(so_far, rule["stop"]), "summary": "own rule: day stop"},
                      so_far["at"], None))
    run = losing_run(trips)
    k = streak_size(run)
    if k:
        key = f"streak:{day}:{run[0].key}:{k}"
        items.append((key, "STREAK", None, {"first": run[0].key, "n": k, "key": key}, run[k - 1].closed_at, None))
    good = first_good_hold(trips)
    if good is not None and f"good:{day}" not in _state.enqueued:
        record = await _record_today(db_path, day)
        items.append((f"good:{day}", "GOOD", None, {"text": good_text(good, record), "summary": "a patient win"},
                      good.closed_at, None))
    _check_breaks(db_path, day, now)
    return items


GOOD_HOLD = timedelta(minutes=15)


def first_good_hold(trips: list) -> Optional[Trip]:
    """Today's first trade closed in profit after being held GOOD_HOLD or longer: the partner's best pattern in
    their own record (15-60 minutes won 49% against 14% under 2 minutes, 10 sessions to Nov 9)."""
    done = sorted((t for t in trips if not t.carried and t.closed_at is not None and (t.realised() or 0) > 0
                   and t.closed_at - t.first_at >= GOOD_HOLD), key=lambda t: t.closed_at)
    return done[0] if done else None


def good_text(trip: Trip, record: Optional[dict]) -> str:
    """[N09] Said once a day, as it happens: what went right, in their own numbers when the record supports them."""
    import partner_habits
    minutes = int((trip.closed_at - trip.first_at).total_seconds() // 60)
    move = (trip.exit / trip.entry - 1) if trip.entry and trip.exit else None
    head = (f"✅ {_option(trip.tradingsymbol)}: held {minutes} min, {_signed(trip.realised())} after charges"
            + (f" ({move:+.0%})." if move is not None else "."))
    rec = record or {}
    if partner_habits.hold_part(rec):
        wins, n = rec["long"]
        return head + f" That's your strongest pattern: trades you hold 15–60 min won {round(100 * wins / n)}%."
    return head + " Giving it time worked here."


# --- a losing run, and the range to wait for -------------------------------------------------------------------

def five_minute_range(bars, now: datetime) -> Optional[dict]:
    """The high and low of today's last RANGE_BARS completed five-minute bars (at least RANGE_MIN_BARS), and the
    start of the next bar (a break is read from there). Bars are indexed by naive IST bar start."""
    if bars is None or len(bars) == 0:
        return None
    local = now.astimezone(IST).replace(tzinfo=None)
    opened = local.replace(hour=9, minute=15, second=0, microsecond=0)
    frame = bars[~bars.index.duplicated(keep="last")].sort_index()
    done = frame[(frame.index >= opened) & (frame.index + timedelta(minutes=5) <= local)].tail(RANGE_BARS)
    if len(done) < RANGE_MIN_BARS:
        return None
    low, high = float(done["low"].min()), float(done["high"].max())
    if not (math.isfinite(low) and math.isfinite(high) and 0 < low <= high):
        return None
    return {"low": low, "high": high, "bars": len(done),
            "after": (done.index[-1] + timedelta(minutes=5)).isoformat()}


def first_break(bars, now: datetime, arm: dict) -> Optional[dict]:
    """The first completed five-minute bar from the arm's ``after`` that closed outside its range."""
    if bars is None or len(bars) == 0:
        return None
    local = now.astimezone(IST).replace(tzinfo=None)
    after = datetime.fromisoformat(arm["after"])
    frame = bars[~bars.index.duplicated(keep="last")].sort_index()
    for start, bar in frame[(frame.index >= after) & (frame.index + timedelta(minutes=5) <= local)].iterrows():
        close = float(bar["close"])
        if not math.isfinite(close):
            continue
        if close > arm["high"] or close < arm["low"]:
            return {"side": "UP" if close > arm["high"] else "DOWN", "close": close,
                    "end": start + timedelta(minutes=5)}
    return None


def break_text(arm: dict, hit: dict) -> str:
    where = "above" if hit["side"] == "UP" else "below"
    return (f"🔔 {arm['label']}: the 5-min bar to {hit['end']:%H:%M} closed at {hit['close']:,.0f}, {where} the "
            f"{arm['low']:,.0f}–{arm['high']:,.0f} range I sent at {arm['told_at']}. The range has broken "
            f"{'upward' if hit['side'] == 'UP' else 'downward'}.")


async def _coach_candles(future, now: datetime):
    """The future's five-minute candles, read once a five-minute bar (``Market.candles``, as the profit floor
    reads them); None when they do not come in COACH_MARKET_TIMEOUT."""
    boundary = _profit_boundary(now)
    saved = _state.coach_bars.get(future.tradingsymbol)
    if saved is not None and saved[0] == boundary:
        return saved[1]
    market = _state.market
    if market is None:
        return None
    try:
        bars = await asyncio.wait_for(
            market.candles(future, "5minute", now - timedelta(minutes=5 * (RANGE_BARS + 2)), now),
            COACH_MARKET_TIMEOUT)
    except Exception as exc:
        logger.info("partner_watch_coach_bars_unavailable err=%s", type(exc).__name__)
        return None
    _state.coach_bars[future.tradingsymbol] = (boundary, bars)
    return bars


async def _coach_range(trip, now: datetime) -> Optional[dict]:
    parsed = zerodha.parse_option_symbol(trip.tradingsymbol)
    contract = contract_of(trip.exchange, trip.tradingsymbol) if parsed else None
    future = contract.front_future(now.date()) if contract is not None else None
    if future is None:
        return None
    found = five_minute_range(await _coach_candles(future, now), now)
    if found is None:
        return None
    return {**found, "underlying": parsed["underlying"], "label": f"{parsed['underlying']} fut",
            "exchange": trip.exchange, "option": trip.tradingsymbol}


def _next_boundary(now: datetime) -> datetime:
    return _profit_boundary(now) + timedelta(minutes=5)


async def _b_streak(db_path: str, context: dict, view: View, now: datetime):
    """[N09] A losing run: its losses, the last 30 minutes' range of that index's future with a message promised
    on a five-minute close outside it (``_arm_break``), and the partner's hold-time record when it meets its
    sample. Not sent once a win (or another run) has followed."""
    import partner_habits
    run = losing_run(view.trips)
    if not run or run[0].key != context.get("first") or len(run) < int(context.get("n") or 0):
        return None
    when = (f"({', '.join(_hhmm(t.closed_at) for t in run)})" if len(run) <= 3
            else f"since {_hhmm(run[0].closed_at)}")
    lines = [f"⏸ {len(run)} losses in a row {when}."]
    if _pause_on() and _pause_due(run[-1], view.trips, now):
        import partner_entry_signs as pes   # [EQ01] the pause after this sale, in the same message
        lines.append(pes.pause_line(run[-1].closed_at))
    found = await _coach_range(run[-1], now)
    if found is not None:
        lines.append(f"{found['label']} {found['low']:,.0f}–{found['high']:,.0f} over the last {5 * found['bars']} "
                     f"min (5-min bars): no break yet. I'll message you when a 5-min bar closes outside it.")
        await _arm_break(db_path, view.day, found, context.get("key"), now)
    else:
        lines.append(f"The next 5-min bar closes at {_hhmm(_next_boundary(now))}.")
    hold = partner_habits.hold_line(await _record_today(db_path, view.day) or {})
    if hold:
        lines.append(hold)
    return "\n".join(lines), f"{len(run)} losses in a row", None


async def _arm_break(db_path: str, day: str, found: dict, streak_key: Optional[str], now: datetime) -> None:
    """Promise a break message on this range (one per index, the newest range replacing an older one). It goes only
    once the losing-run message that promised it was sent."""
    arm = {"underlying": found["underlying"], "label": found["label"], "exchange": found["exchange"],
           "option": found["option"], "low": found["low"], "high": found["high"], "after": found["after"],
           "streak": streak_key, "armed_at": now.isoformat(), "told_at": _hhmm(now), "state": "ARMED"}
    await _load_breaks(db_path, day)      # the other index's arm, kept over a restart
    await _set_state(db_path, f"break:{day}:{found['underlying']}", json.dumps(arm), now)
    _state.breaks[found["underlying"]] = arm


async def _load_breaks(db_path: str, day: str) -> None:
    if _state.breaks_day == day:
        return
    async with aiosqlite.connect(db_path) as db:
        rows = await (await db.execute("SELECT key, value FROM partner_watch_state WHERE key LIKE ?",
                                       (f"break:{day}:%",))).fetchall()
    breaks = {}
    for _key, value in rows:
        try:
            arm = json.loads(value)
        except ValueError:
            continue
        if isinstance(arm, dict) and arm.get("underlying"):
            breaks[arm["underlying"]] = arm
    _state.breaks_day, _state.breaks = day, breaks


async def _end_break(db_path: str, day: str, arm: dict, state: str, now: datetime) -> None:
    arm["state"] = state
    await _set_state(db_path, f"break:{day}:{arm['underlying']}", json.dumps(arm), now)


async def _promise_state(db_path: str, key: Optional[str]) -> str:
    """SENT, WAITING or GONE: whether the losing-run message that promised a break was sent."""
    if not key:
        return "GONE"
    async with aiosqlite.connect(db_path) as db:
        row = await (await db.execute("SELECT sent, outcome FROM partner_watch_messages WHERE message_key=?",
                                      (key,))).fetchone()
    if row is None:
        return "WAITING"
    if row[0]:
        return "SENT"
    return "GONE" if row[1] in ("expired", "superseded") else "WAITING"


def _check_breaks(db_path: str, day: str, now: datetime) -> None:
    """Once a five-minute bar has ended, the armed breaks are looked at beside the tick."""
    if _state.break_task is not None and not _state.break_task.done():
        return
    boundary = _profit_boundary(now)
    if _state.break_checked == boundary or now - boundary < BREAK_SETTLE:
        return
    _state.break_checked = boundary
    _state.break_task = background_tasks.spawn(_break_job(db_path, day, now), name="partner_watch_break")


async def _break_job(db_path: str, day: str, now: datetime) -> None:
    try:
        await _load_breaks(db_path, day)
        for underlying, arm in list(_state.breaks.items()):
            if arm.get("state") != "ARMED":
                continue
            if _minute(now) >= BREAK_UNTIL_MIN:
                await _end_break(db_path, day, arm, "EXPIRED", now)
                continue
            promise = await _promise_state(db_path, arm.get("streak"))
            if promise != "SENT":
                if promise == "GONE":
                    await _end_break(db_path, day, arm, "UNSENT", now)
                continue
            contract = contract_of(arm["exchange"], arm["option"])
            future = contract.front_future(now.date()) if contract is not None else None
            hit = first_break(await _coach_candles(future, now), now, arm) if future is not None else None
            if hit is None:
                continue
            text = break_text(arm, hit)
            if _state.view is not None and _state.view.day == day:
                note = await _lines_note(db_path, _state.view, now)
                text = f"{text}\n{note}" if note else text
            await _enqueue(db_path, f"break:{day}:{underlying}:{arm['armed_at']}", day, "BREAK", None, now,
                           context={"text": text, "summary": text.split(":", 1)[0][:120]},
                           event_at=IST.localize(hit["end"]))
            await _end_break(db_path, day, arm, "FIRED", now)
            _kick()
    except Exception as exc:              # a break not looked at now is looked at on the next bar
        logger.warning("partner_watch_break_failed err=%s", type(exc).__name__)


# --- [HL01 2026-12-11] exit lines: Sentinel's own exit rule on the partner's open trades (partner_market_lines) ------

LINE_MAX = 2                            # open trades given a line in one message (the largest first)
LINE_TIMEOUT = 2.5                      # the whole note's market reads
HOLD_FRESH = timedelta(minutes=10)      # a crossing found later than this after its bar is not told


def _lines_alert_on() -> bool:
    return _market_lines_on() and bool(getattr(settings, "PARTNER_WATCH_EXIT_LINE_ALERT_ENABLED", False))


async def _line_candles(future, now: datetime):
    """Today's five-minute candles of the future, read once a five-minute bar (None when they do not come)."""
    boundary = _profit_boundary(now)
    saved = _state.line_bars.get(future.tradingsymbol)
    if saved is not None and saved[0] == boundary:
        return saved[1]
    market = _state.market
    if market is None:
        return None
    start = now.astimezone(IST).replace(hour=9, minute=15, second=0, microsecond=0)
    try:
        bars = await asyncio.wait_for(market.candles(future, "5minute", start, now), COACH_MARKET_TIMEOUT)
    except Exception as exc:
        logger.info("partner_watch_line_bars_unavailable err=%s", type(exc).__name__)
        return None
    _state.line_bars[future.tradingsymbol] = (boundary, bars)
    return bars


def _line_rows(frame, first_at: datetime, now: datetime, *, closed_only: bool) -> list:
    """(start, high, low, close) of the bars after the one holding the buy; ``closed_only``: ended by ``now``."""
    import partner_market_lines as pml
    if frame is None or len(frame) == 0:
        return []
    local = now.astimezone(IST).replace(tzinfo=None)
    frame = frame[~frame.index.duplicated(keep="last")].sort_index()
    rows = [(ts.to_pydatetime(), float(r["high"]), float(r["low"]), float(r["close"])) for ts, r in frame.iterrows()
            if not closed_only or ts + timedelta(minutes=5) <= local]
    return pml.bars_after(rows, first_at)


async def _holding_line(db_path: str, holding, day: str, now: datetime, *, closed_only: bool = False) -> Optional[dict]:
    """One open trade's exit line now: {"line", "fut", "label", "plan", "rows"}; None when it has none (no plan
    with the future's levels, not an option, the future's candles not read)."""
    import partner_market_lines as pml
    side = holding.tradingsymbol[-2:]
    trip = holding.trip
    if side not in ("CE", "PE") or trip is None or trip.carried:
        return None
    plan, _set_at = await _plan_for(db_path, holding, day)
    if plan is None or not plan.atr or not plan.fut or plan.stop_index is None:
        return None
    contract = contract_of(holding.exchange, holding.tradingsymbol)
    future = contract.front_future(now.date()) if contract is not None else None
    if future is None:
        return None
    frame = await _line_candles(future, now)
    rows = _line_rows(frame, trip.first_at, now, closed_only=closed_only)
    line = pml.exit_line(side=side, fut0=plan.fut, atr=plan.atr, stop_index=plan.stop_index,
                         target_index=plan.target_index, bars=rows)
    if line is None:
        return None
    quote = _state.quotes.get(future.tradingsymbol)
    fut = quote.get("ltp") if quote_freshness(quote, now) == "FRESH" else None
    if not fut and frame is not None and len(frame):
        fut = float(frame["close"].iloc[-1])       # no current quote: the latest bar's close
    return {"line": line, "fut": float(fut) if fut else None,
            "label": _future_of(holding.tradingsymbol).replace(" future", " fut"), "plan": plan, "rows": rows}


async def _lines_note(db_path: str, view: Optional[View], now: datetime) -> str:
    """[HL01] The open trades' exit lines for a warning ("" when off, nothing is open, or within LINE_TIMEOUT no
    line could be worked out). Never raises."""
    if not _market_lines_on() or view is None or not view.holdings:
        return ""
    import partner_market_lines as pml
    held = sorted(view.holdings, key=lambda h: -((h.average or (h.trip.entry if h.trip else 0) or 0) * h.qty))

    async def work() -> list:
        out = []
        for holding in held[:LINE_MAX]:
            found = await _holding_line(db_path, holding, view.day, now)
            if found is not None:
                out.append(pml.line_text(_name(holding), found["label"], found["line"], found["fut"],
                                         found["plan"].target_index))
        return out

    try:
        return "\n".join(await asyncio.wait_for(work(), LINE_TIMEOUT))
    except Exception as exc:              # the warning goes without them
        logger.info("partner_watch_lines_unavailable err=%s", type(exc).__name__)
        return ""


def _check_lines(db_path: str, day: str, now: datetime) -> None:
    """[HL01] Once a five-minute bar has ended, the open trades' trailing exit lines are judged beside the tick."""
    if not _lines_alert_on() or (_state.line_task is not None and not _state.line_task.done()):
        return
    boundary = _profit_boundary(now)
    if _state.line_checked == boundary or now - boundary < BREAK_SETTLE:
        return
    _state.line_checked = boundary
    _state.line_task = background_tasks.spawn(_line_job(db_path, day, now), name="partner_watch_lines")


async def _line_job(db_path: str, day: str, now: datetime) -> None:
    """A trade whose future closed a five-minute bar past its armed trail (the target reached first): one HOLD
    message, told while the bar is recent. The plan stop itself is told by BROKEN, on the option's price."""
    import partner_market_lines as pml
    try:
        view = _state.view
        if view is None or view.day != day:
            return
        items = []
        for holding in view.holdings:
            found = await _holding_line(db_path, holding, day, now, closed_only=True)
            if found is None or not found["line"]["armed"]:
                continue
            plan = found["plan"]
            cross = pml.first_cross(side=holding.tradingsymbol[-2:], fut0=plan.fut, atr=plan.atr,
                                    stop_index=plan.stop_index, target_index=plan.target_index, bars=found["rows"])
            if cross is None or now.astimezone(IST).replace(tzinfo=None) - cross["end"] > HOLD_FRESH:
                continue
            episode = _episode(day, holding)
            items.append((f"hold:{episode}", "HOLD", holding,
                          {"episode": episode, "text": pml.cross_text(_name(holding), found["label"], cross),
                           "level": cross["level"], "close": cross["close"], "best": cross["best"]},
                          IST.localize(cross["end"]), episode))
        if items and await _enqueue_many(db_path, day, items, now):
            _kick()
    except Exception as exc:              # judged again on the next bar
        logger.warning("partner_watch_lines_failed err=%s", type(exc).__name__)


async def _b_hold(db_path: str, context: dict, view: View, now: datetime):
    """[HL01] Sent only while the trade is still open."""
    if view.holding(context.get("episode")) is None:
        return None
    return context.get("text"), "exit line crossed", None


# --- [PX01] the profit lock: one SELL once an open trade has risen and given part of it back ------------------------
def _lock_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_PROFIT_LOCK_ENABLED", False))


def _check_locks(db_path: str, day: str, holdings: list, now: datetime) -> None:
    """Every tick (PARTNER_WATCH_POLL_SEC) while a trade is open: its bid read beside the tick (never blocking it)."""
    if not _lock_on() or _state.market is None or (_state.lock_task is not None and not _state.lock_task.done()):
        return
    held = [h for h in holdings if h.open_qty and h.entry and not h.carried and h.position_key]
    if not held:
        _state.locks.clear()
        return
    _state.lock_task = background_tasks.spawn(_lock_job(db_path, day, held, now), name="partner_watch_lock")


async def _lock_seed(db_path: str, holding) -> Optional[float]:
    """After a restart: the best bid the looks kept for this trade since its buy (None: nothing kept)."""
    first = holding.first_at
    async with aiosqlite.connect(db_path) as db:
        row = await (await db.execute(
            "SELECT MAX(bid) FROM partner_watch_looks WHERE position_key=? AND at>=?",
            (holding.position_key, first.isoformat() if first else ""))).fetchone()
    return float(row[0]) if row and row[0] else None


async def _lock_job(db_path: str, day: str, holdings: list, now: datetime) -> None:
    import partner_profit_lock as ppl
    try:
        live = {_episode(day, h) for h in holdings}
        for episode in [k for k in _state.locks if k not in live]:
            del _state.locks[episode]
        contracts = [c for c in (contract_of(h.exchange, h.tradingsymbol) for h in holdings) if c is not None]
        if not contracts:
            return
        quotes = await _quotes(_state.market, contracts, now)
        items = []
        for holding in holdings:
            episode = _episode(day, holding)
            bid = (quotes.get(holding.tradingsymbol) or {}).get("bid")
            lock = _state.locks.get(episode)
            if lock is None:
                lock = ppl.update(ppl.update(None, await _lock_seed(db_path, holding)), bid)
                if lock is None:
                    continue
                _state.locks[episode] = lock
            else:
                ppl.update(lock, bid)
            if not ppl.due(lock, holding.entry, bid):
                continue
            lock.told = True                  # once per trade; the outbox key keeps it once across a restart
            from partner_coach import round_trip_costs
            qty = holding.open_qty
            net = (bid - holding.entry) * qty - round_trip_costs(holding.entry, bid, qty, holding.exchange)
            items.append((f"lock:{episode}", "LOCK", holding,
                          {"episode": episode, "entry": holding.entry, "peak": lock.peak, "bid": bid, "qty": qty,
                           "net": round(net, 2), "line": round(ppl.sell_line(holding.entry, lock.peak), 2),
                           "text": ppl.text(_name(holding), qty, holding.entry, lock.peak, bid, net)},
                          now, episode))
        if items and await _enqueue_many(db_path, day, items, now):
            _kick()
    except Exception as exc:                  # looked at again on the next tick
        logger.warning("partner_watch_lock_failed err=%s", type(exc).__name__)


async def _b_lock(db_path: str, context: dict, view: View, now: datetime):
    """[PX01] Sent only while the trade is still open."""
    if view.holding(context.get("episode")) is None:
        return None
    return context.get("text"), "profit lock", None


# --- [EQ01] entry signs: the moment of a buy, with the partner's own record (partner_entry_signs) ----------------
SIGNS_TIMEOUT = 2.0                      # each market read the signs make
PAUSE_DETECT = timedelta(seconds=60)     # a losing sale is told only while this fresh


def _signs_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_ENTRY_SIGNS_ENABLED", False))


def _pause_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_PAUSE_AFTER_LOSS_ENABLED", False))


def _limit_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_LIMIT_HINT_ENABLED", False))


def _moment_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_CHECK_MOMENT_ENABLED", False))


def _strategy_view_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_STRATEGY_VIEW_ENABLED", False))


async def _strategy_lines(db_path: Optional[str], underlying: str, opt_type: str, now: datetime, plan: Plan) -> tuple:
    """[SV01] (lines, summary) of the check's "Sentinel's rules" block: ([], None) when off, for an index the main book
    does not trade, before the F&O scan has read today's market, or on any trouble (the check goes without it)."""
    if not _strategy_view_on():
        return [], None
    try:
        import partner_strategy_view as psv
        snap = psv.latest(underlying, now)
        if snap is None:
            if underlying == "NIFTY" and now.hour * 60 + now.minute < int(settings.FNO_ENTRY_START_MIN):
                from fno_underlyings import get_instruments_for
                book = get_instruments_for(underlying)
                expiry_day = bool(book.ready(now.date()) and book.is_expiry_day(now.date()))
                return [psv.early_line(now, expiry_day, underlying)], None
            return [], None
        view = await asyncio.wait_for(asyncio.to_thread(psv.evaluate, snap, opt_type, now, underlying), timeout=2.0)
        held = (await asyncio.wait_for(asyncio.to_thread(psv.books, db_path, now.date().isoformat()), timeout=2.0)
                if db_path else None)
        lines = psv.view_lines(view, held, now=now, fut=plan.fut, entry=plan.entry, delta=plan.delta, underlying=underlying)
        return lines, psv.summary(view)
    except Exception as exc:
        logger.warning("partner_strategy_view_failed err=%s", type(exc).__name__)
        return [], None


def _underlying_of(symbol: str) -> str:
    parsed = zerodha.parse_option_symbol(symbol)
    return parsed["underlying"] if parsed else "The index"


async def _signs_minutes(future, now: datetime, market: Market):
    """Today's 1-minute candles of ``future``, read at most once a minute."""
    minute = now.astimezone(IST).replace(second=0, microsecond=0)
    cached = _state.signs_bars.get(future.tradingsymbol)
    if cached is not None and cached[0] == minute:
        return cached[1]
    start = minute.replace(hour=9, minute=15)
    frame = await asyncio.wait_for(market.candles(future, "minute", start, now), SIGNS_TIMEOUT)
    _state.signs_bars[future.tradingsymbol] = (minute, frame)
    return frame


async def _entry_signs(trip: Trip, trips: list, now: datetime, market: Market, *,
                       inputs: Optional[dict] = None, force: bool = False) -> Optional[dict]:
    """The signs of a buy at ``trip.first_at`` (a check: now): the book's always; the index's when its front future's
    candles come in time (``partner_entry_signs.combine``: ``index`` None otherwise). None when off."""
    if not _signs_on() and not force:
        return None
    import partner_entry_signs as pes
    book = pes.trip_signs(trip.first_at, trip.tradingsymbol, trips, key=trip.key)
    index = None
    side = pes.side_of(trip.tradingsymbol)
    contract = contract_of(trip.exchange, trip.tradingsymbol)
    future = contract.front_future(now.date()) if contract is not None else None
    if future is not None and side:
        try:
            day = now.astimezone(IST).date()
            normal = _state.signs_normal.get((future.tradingsymbol, day))
            if normal is None:
                five = (inputs or {}).get("fut_bars")
                if five is None:
                    start = (now - timedelta(days=7)).astimezone(IST).replace(hour=9, minute=15, second=0,
                                                                              microsecond=0)
                    five = await asyncio.wait_for(market.candles(future, "5minute", start, now), SIGNS_TIMEOUT)
                normal = pes.normal_move(five, day)
                if normal:
                    _state.signs_normal[(future.tradingsymbol, day)] = normal
            minutes = await _signs_minutes(future, now, market)
            fresh = now - trip.first_at <= timedelta(seconds=30)
            index = pes.index_signs(minutes, side=side, at=trip.first_at, normal=normal,
                                    price=(inputs or {}).get("fut_price") if fresh else None)
        except Exception as exc:          # the book's signs still go
            logger.warning("partner_entry_signs_index_failed err=%s", type(exc).__name__)
    return pes.combine(index, book)


def _with_signs(text: str, context: dict, symbol: str) -> str:
    """A buy's message with its signs (a sign another line already says is left out by name)."""
    found = context.get("signs")
    if not found or not _signs_on():
        return text
    import partner_entry_signs as pes
    lines = pes.signs_lines(found, _underlying_of(symbol), pes.side_of(symbol),
                            skip=("AFTER_LOSS",) if context.get("after_loss") else ())
    return "\n".join([text, *lines]) if lines else text


def _pause_items(day: str, trips: list, now: datetime) -> list:
    """A PAUSE for each losing sale seen within PAUSE_DETECT of it (its key the trade: told once)."""
    if not _pause_on():
        return []
    items = []
    for trip in trips:
        if trip.carried or trip.closed_at is None or now - trip.closed_at > PAUSE_DETECT:
            continue
        result = trip.realised()
        if result is None or result >= 0:
            continue
        items.append((f"pause:{day}:{trip.key}", "PAUSE", None, {"trip": trip.key}, trip.closed_at, None))
    return items


def _pause_due(trip: Trip, trips: list, now: datetime) -> bool:
    """A pause still means something: inside its minutes and no buy since the sale."""
    import partner_entry_signs as pes
    return (now - trip.closed_at < timedelta(minutes=pes.PAUSE_MIN)
            and not any(not t.carried and t.first_at > trip.closed_at for t in trips))


async def _b_pause(db_path: str, context: dict, view: View, now: datetime):
    """[EQ01] After a losing sale: its loss and the partner's record on buying again within PAUSE_MIN. Not sent once
    they bought again (that buy's message has its signs) or once the minutes are over; when a losing-run message
    is due for the same sale, that message carries the pause line instead."""
    trip = next((t for t in view.trips if t.key == context.get("trip")), None)
    if trip is None or trip.closed_at is None:
        return None
    result = trip.realised()
    if result is None or result >= 0 or not _pause_due(trip, view.trips, now):
        return None
    if _coach_on():
        run = losing_run(view.trips)
        k = streak_size(run)
        if k and run[k - 1].key == trip.key:
            return None
    import partner_entry_signs as pes
    return pes.pause_text(_option(trip.tradingsymbol), -result, trip.closed_at), "pause after a loss", None


# --- [N09b] the owner's heads-up ---------------------------------------------------------------------------------
# Nov 9: the owner heard of the partner's morning only when the partner called, hours in. After the owner's call the
# buying slowed from about 11 an hour to 5, the sizes fell to 4-7% of the cash and the pre-buy check was used for the
# first time in days. One message a day to the owner's own chat (operator_alert), with no money figures (owner:
# "don't report me the number"); the partner's messages are unchanged.

HEADSUP_RUN = 4                         # losses in a row
HEADSUP_DAY_SHARE = 0.20                # or the day's loss past this share of the cash
HEADSUP_RETRY = timedelta(minutes=5)    # a send that failed is tried again this much later


def _headsup_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_OWNER_HEADSUP_ENABLED", False))


def headsup_text(now: datetime, trips: list, so_far: Optional[dict], cash: Optional[float]) -> Optional[str]:
    """The owner's heads-up, or None while the day has not turned: HEADSUP_RUN losses in a row, or the day's loss
    past HEADSUP_DAY_SHARE of the cash. Counts and times only."""
    run = losing_run(trips)
    reasons = []
    if len(run) >= HEADSUP_RUN:
        reasons.append(f"{len(run)} losses in a row since {_hhmm(run[0].closed_at)}")
    if so_far is not None and cash and so_far["net"] <= -HEADSUP_DAY_SHARE * cash:
        reasons.append(f"the day is past −{HEADSUP_DAY_SHARE:.0%} of their cash")
    if not reasons:
        return None
    today = [t for t in trips if not t.carried]
    quick = sum(1 for t in today if (_after_loss(t, trips) or {}).get("minutes", 99) < 2)
    first = reasons[0][0].upper() + " · ".join(reasons)[1:]
    facts = (f"{len(today)} buy{'s' if len(today) != 1 else ''} today"
             + (f", {quick} within 2 min of a loss" if quick else ""))
    return (f"🤝 Partner heads-up · {_hhmm(now)}\n{first} · {facts}.\n"
            "A call may help: on Nov 9 their buying slowed from about 11 an hour to 5 after yours.")


def _owner_headsup(db_path: str, day: str, now: datetime, trips: list, so_far: Optional[dict]) -> None:
    if _state.headsup_day == day or (_state.headsup_task is not None and not _state.headsup_task.done()):
        return
    if _state.headsup_retry_at is not None and now < _state.headsup_retry_at:
        return
    text = headsup_text(now, trips, so_far, _state.cash)
    if text is not None:
        _state.headsup_task = background_tasks.spawn(_send_headsup(db_path, day, now, text),
                                                     name="partner_watch_headsup")


async def _send_headsup(db_path: str, day: str, now: datetime, text: str) -> None:
    """Once a day: the day is marked only once the gateway took the message (a restart sends no second one)."""
    try:
        if await _get_state(db_path, f"headsup:{day}"):
            _state.headsup_day = day
            return
        from operator_alert import notify_operator
        if await notify_operator(text, event="partner_headsup"):
            await _set_state(db_path, f"headsup:{day}", now.isoformat(), now)
            _state.headsup_day = day
            logger.info("partner_watch_headsup_sent day=%s", day)
        else:
            _state.headsup_retry_at = now + HEADSUP_RETRY
    except Exception as exc:              # never the tick; tried again later
        _state.headsup_retry_at = now + HEADSUP_RETRY
        logger.warning("partner_watch_headsup_failed err=%s", type(exc).__name__)


_BUILDERS = {
    "PLAN": _b_plan, "ADDED": _b_added, "UNFILLED": _b_unfilled, "LOWERED": _b_lowered, "REFUSED": _b_refused,
    "CLOSE": _b_close, "EXCESS": _b_excess, "ORPHAN": _b_orphan, "PRODUCT": _b_product, "DAY": _b_day,
    "LEVEL": lambda *args: _b_level(*args),
    "HOLD": lambda *args: _b_hold(*args),
    "PAUSE": lambda *args: _b_pause(*args),
    "LOCK": lambda *args: _b_lock(*args),
    "STREAK": lambda *args: _b_streak(*args),
    "NO_STOP": lambda *args: _b_cover("NO_STOP", *args),
    "BROKEN": lambda *args: _b_broken(*args),
    "PARTIAL": lambda *args: _b_cover("PARTIAL", *args),
    "REMOVED": lambda *args: _b_cover("REMOVED", *args),
}


# ---------------------------------------------------------------------------
# login, morning prompt, reconnect, an old quiet button
# ---------------------------------------------------------------------------

async def _say(db_path: str, key: str, day: str, kind: str, text: str, now: datetime, *,
               keyboard: Optional[dict] = None, event_at: Optional[datetime] = None,
               context: Optional[dict] = None) -> bool:
    """[O24d] A fixed-text message (WATCH_ON, PROMPT, RECONNECT; [O24h]
    CHECK) through the outbox: sent at once when it can be; one that provably
    did not leave is tried again from the later ticks. Whether it went now.
    [O25M] ``context``: kept with it (a check's request and prices)."""
    deadline = _time.monotonic() + DELIVERY_INLINE_SEC
    if not await _enqueue(db_path, key, day, kind, None, now,
                          context={**(context or {}), "text": text, "keyboard": keyboard}, event_at=event_at):
        return False
    await _wait_within([_kick()], DELIVERY_INLINE_SEC, deadline)
    async with aiosqlite.connect(db_path) as db:
        row = await (await db.execute("SELECT sent FROM partner_watch_messages WHERE message_key=?",
                                      (key,))).fetchone()
    return bool(row and row[0])


# ---------------------------------------------------------------------------
# [O24h] "check 22300 pe": the plan before a buy
# ---------------------------------------------------------------------------

CHECK_WORDS = ("check", "chk")
CHECK_DEADLINE_SEC = 12.0                  # the check's market reads (the inbox waits for it)
CHECK_REFRESHES = 1                        # [O25M] times a check not sent while current is worked out again
MAX_CHECK_LOTS = 50
CHECK_HELP = ("🔎 Before a buy, send the option, e.g. 76700 ce. With your price and lots: 76700 ce 120 2 lots. "
              "I reply with its stop, the loss there and its target.")
CHECK_NOTE = "A check, not a tip: whether to buy is your call."


def parse_check(text: str) -> Optional[dict]:
    """A check request: "check 22300 pe", "chk nifty 22300pe 75.5 x2",
    "check sensex 81000 ce 120 2 lots". None when the message is not a check.
    The fields not given are None; "unclear" when a word or number could
    not be read (the reply is then the help).
    [N06c] Also the option alone, without "check": "76700 ce", "sensex 76700ce 120 2 lots". Such a message is a
    check only when every word reads and it names a strike and CE or PE; anything else ("b 22300 pe 75", "ok",
    "75.5") is not one, so other chat and trade reports go on as before."""
    words = re.sub(r"(?<=\d),(?=\d)", "", str(text or "")).strip().lower().replace(",", " ").split()
    # [EQ02] "25750 ce 1 lot." / "26900 pe, lot 1!": end punctuation is not a word of its own.
    words = [w.rstrip(".!?;:") if not re.fullmatch(r"[.!?;:]+", w) else "" for w in words]
    words = [w for w in words if w]
    if not words:
        return None
    bare = words[0].lstrip("/").split("@", 1)[0] not in CHECK_WORDS
    try:
        from fno_underlyings import SPECS
        names = set(SPECS)
    except Exception:
        names = {"NIFTY", "SENSEX"}
    out = {"underlying": None, "strike": None, "opt_type": None, "price": None, "lots": None, "unclear": False}
    numbers: list = []
    lots_next = False                      # [EQ02] "lot 2": the number after the word
    for word in (words if bare else words[1:]):
        if lots_next:
            lots_next = False
            if re.fullmatch(r"\d{1,2}", word):
                out["lots"] = int(word)
                continue
        if word.upper() in names:
            out["underlying"] = word.upper()
        elif re.fullmatch(r"\d{4,6}(ce|pe)", word):
            out["strike"], out["opt_type"] = float(word[:-2]), word[-2:].upper()
        elif word in ("ce", "pe", "call", "put"):
            out["opt_type"] = "CE" if word in ("ce", "call") else "PE"
        elif re.fullmatch(r"x\d{1,2}|\d{1,2}(l|lot|lots)", word):
            out["lots"] = int(re.sub(r"\D", "", word))
        elif word in ("lot", "lots") and numbers and numbers[-1] == int(numbers[-1]) and numbers[-1] < 100:
            out["lots"] = int(numbers.pop())
        elif word in ("lot", "lots") and out["lots"] is None:
            lots_next = True
        elif word in ("at", "@", "for", "rs", "₹", "price", "option"):
            continue
        elif re.fullmatch(r"₹?\d+(\.\d+)?", word):
            numbers.append(float(word.lstrip("₹")))
        else:
            out["unclear"] = True
    for value in numbers:
        if out["strike"] is None and value >= 1000 and value == int(value):
            out["strike"] = value
        elif out["price"] is None and 0.05 <= value < 100000:
            out["price"] = value
        else:
            out["unclear"] = True
    if out["lots"] is not None and not 1 <= out["lots"] <= MAX_CHECK_LOTS:
        out["unclear"] = True
    if bare and (out["unclear"] or out["strike"] is None or out["opt_type"] is None):
        return None
    return out


def infer_underlying(strike: float, opt_type: str, today: date) -> Optional[str]:
    """[N06c] The index a check without one is about: the one whose nearest expiry lists this strike (NIFTY's are
    near 24,000 in 50s, SENSEX's near 77,000 in 100s, so one at most matches). None when none or several do."""
    from fno_models import OptionType
    from fno_underlyings import SPECS, get_instruments_for
    kind = OptionType(opt_type)
    found = []
    for name in sorted(SPECS):
        try:
            book = get_instruments_for(name)
            expiry = book.nearest_option_expiry(today)
            if expiry is not None and book.option(expiry, strike, kind) is not None:
                found.append(name)
        except Exception:             # an index without an instrument list cannot be the one
            continue
    return found[0] if len(found) == 1 else None


def check_text(name: str, expiry: Optional[date], plan: Plan, quote: Optional[dict], *, lots: int, qty: int,
               given: Optional[float], future: str, opt_type: str, after_loss: Optional[dict] = None,
               day_line: Optional[str] = None, usual: Optional[float] = None, expires_today: bool = False,
               price_note: Optional[str] = None, future_live: bool = True,
               refreshed_at: Optional[datetime] = None, size_note: str = "", size_tail: str = "",
               after_tail: str = "", spike_warn: bool = True, sentinel_line: str = "",
               card: Optional[dict] = None, card_relation_: Optional[str] = None,
               market_lines: Optional[list] = None, entry_lines: Optional[list] = None,
               moment_lines: Optional[list] = None, strategy_lines: Optional[list] = None) -> str:
    """[O24h] The reply to a check: the plan for this option bought now, at
    the price the partner gave or the ask just read, then only the facts
    that stand out. Never "buy" or "don't buy".
    [O25M] ``quote`` is a current one only (None otherwise): ``price_note``
    then says why there is no live price, and the levels are worked from the
    price given. ``future_live``: whether the future's price was current.
    ``refreshed_at``: the prices were read again, the first answer late.
    [N06] ``size_note``: the loss at the stop for 1 and 2 lots; [N06c] ``size_tail``/``after_tail`` end the size and
    after-loss warning lines (the partner's record, the Sentinel's rule); ``spike_warn`` False: the chased-spike warning is left out (its frozen score does not
    support it, partner_watch_score: the run stays among the facts); ``sentinel_line``: what the Sentinel holds.
    [N08-C4] ``card``/``card_relation_``: the card on this option and how a buy now stands to it; a CARD plan gives
    the card's stop and target (the PLAN after the buy says the same), any other relation says it is not the card's.
    [HL01] ``market_lines``: the index's calibrated 30-minute range, how often normal moves reach the stop's
    distance, and that the direction has no reliable lean (``partner_market_lines``), after the facts.
    [EQ01] ``entry_lines``: the moment's entry signs with the partner's record and a limit price between the bid
    and the ask (``partner_entry_signs``), after the after-loss warning.
    [EQ02] ``moment_lines``: where the index is now and the premium's time value, after the market lines.
    [SV01] ``strategy_lines``: the main book's rules for this side now, what it and Gold hold, right after the first
    line; with them, ``sentinel_line`` is left out (the block says what the main book holds)."""
    from partner_insights import SPIKE_RUN_PCT, USUAL_SIZE_MULT
    state = quote_freshness(quote)
    if quote is not None and state != "FRESH":     # never "the ask now" from a quote whose clocks do not hold
        price_note, quote = price_note or _live_price_note(quote, state), None
    ask, bid = (quote or {}).get("ask"), (quote or {}).get("bid")
    when = f" ({expiry:%d %b})" if expiry else ""
    if given is not None:
        price = f"at your {_px(given)}" + (f" (the ask now {_px(ask)})" if ask else
                                           f" ({price_note}, so the levels are worked from your price)"
                                           if price_note else "")
    elif quote is not None:
        price = f"at {_px(plan.entry)} (the ask now" + (f"; bid {_px(bid)})" if bid else ")")
    else:
        price = f"at {_px(plan.entry)} ({price_note or 'no current price to compare'})"
    lines = [f"🔎 Check: {name}{when} · {lots} lot{'s' if lots != 1 else ''} ({qty}) {price}."]
    lines.extend(line for line in (strategy_lines or []) if line)
    if strategy_lines:
        sentinel_line = ""
    on_card = card is not None and plan.stop_basis == "CARD"
    if on_card:
        limit = card.get("buy_limit")
        line = f"🃏 On the {card['at']} card" + (f": buy up to {_px(float(limit))}" if limit else "") + "."
        if limit and plan.entry > float(limit) + 1e-9:
            line += f" {_px(plan.entry)} is over it."
        lines.append(line)
    elif card is not None and card_relation_:
        lines.append(_card_note(card, card_relation_, checking=True))
    share = _share(plan.loss, plan.cash)
    if on_card:
        level = _card_level(card, "stop_level")
        past = "under" if opt_type == "CE" else "over"
        lines.append(f"🛑 If you buy: the card's stop {_px(plan.stop)}"
                     + (f" (or exit on a 5-min close {past} {level})" if level else "")
                     + f". If it sells there: about −{_amt(plan.loss)} with charges{share}.")
    elif plan.stop_basis == "INDEX" and plan.stop is not None:
        lines.append(f"🛑 If you buy: plan stop {_px(plan.stop)} ({future} {plan.stop_index:,.0f}). If it sells "
                     f"there: about −{_amt(plan.loss)} with charges{share}.")
    elif plan.stop_basis == "SWING" and plan.stop is not None:
        lines.append(f"🛑 If you buy: plan stop {_px(plan.stop)}, one normal 5-minute swing ({_px(plan.swing)}) "
                     f"under the price. If it sells there: about −{_amt(plan.loss)} with charges{share}.")
    else:
        lines.append(f"🛑 No plan stop could be worked out now ({'no market data' if plan.stop_basis == 'PREMIUM' else 'its normal swing is as big as the price'}): "
                     f"all {_amt(plan.entry * qty)} you would pay is at risk without a stop{share}.")
    if size_note:
        lines.append(size_note)
    if on_card and card.get("target"):
        low, high = card.get("target_low"), float(card["target"])
        zone = f"≈₹{float(low):,.0f}–{high:,.0f}" if low else f"≈₹{high:,.0f}"
        level = _card_level(card, "target_level")
        lines.append(f"🎯 The card's target: option {zone}" + (f" ({level})" if level else "") + ".")
    elif plan.target is not None and plan.target_index is not None:
        lines.append(f"🎯 Target zone {_px(plan.target)} ({future} {plan.target_index:,.0f}).")
    kind = "call" if opt_type == "CE" else "put"
    facts = []
    if plan.stop_basis in ("INDEX", "SWING", "CARD") and plan.swing:
        facts.append(f"normal 5-min swing {_px(plan.swing)}")
    if plan.run_pct is not None and plan.run_from:
        facts.append(f"{'up' if plan.run_pct >= 0 else 'down'} {_pct_down(plan.run_pct)} in the last 15 min "
                     f"(from {_px(plan.run_from)})")
    if plan.trend:
        facts.append(f"the {future}'s 5-min trend is {'with' if plan.trend == 'WITH' else 'against'} this {kind}")
    if ask and bid:
        facts.append(f"bid-ask gap {_px(ask - bid)} ({_amt((ask - bid) * qty)} on {qty})")
    if facts:
        lines.append("• " + "; ".join(facts) + ".")
    lines.extend(line for line in (market_lines or []) if line)
    lines.extend(line for line in (moment_lines or []) if line)
    if not future_live:
        lines.append(f"• The {future}'s live price could not be checked now: "
                     + ("its levels are from its last closed 5-minute bar." if plan.fut is not None else
                        "no futures stop or target."))
    if spike_warn and plan.run_pct is not None and plan.run_pct >= SPIKE_RUN_PCT:
        lines.append(f"⚠️ It rose {_pct_down(plan.run_pct)} in 15 minutes: your review calls a buy after a run like "
                     f"this a chased spike.")
    if after_loss:
        line = (f"⚠️ Your last trade closed −{_amt(after_loss['loss'])} at {after_loss['at']}, "
                f"{after_loss['minutes']} min ago.")
        if after_loss.get("bigger"):
            line += f" This would be {after_loss['bigger']}."
        lines.append(line + after_tail)
    lines.extend(line for line in (entry_lines or []) if line)
    paid = plan.entry * qty
    if usual and plan.cash and paid / plan.cash > USUAL_SIZE_MULT * usual:
        lines.append(f"⚠️ {_amt(paid)} is {paid / plan.cash:.0%} of your cash: much bigger than your usual "
                     f"{usual:.0%}." + size_tail)
    if day_line:
        lines.append(day_line.replace("Trade ", "This would be trade ", 1))
    if sentinel_line:
        lines.append(sentinel_line)
    if expires_today:
        lines.append("⏳ It expires today: after the close it is settled at its in-the-money value, and its time "
                     "value falls fastest today.")
    if refreshed_at is not None:
        lines.append(f"🔁 Prices read again at {_hms(refreshed_at)}: my first answer could not reach you while its "
                     f"prices were current.")
    lines.append(CHECK_NOTE)
    return "\n".join(lines)


def _live_price_note(quote: Optional[dict], state: str) -> str:
    """[O25M] Why a check has no current price for the option ("" when it has one)."""
    if state == "FRESH":
        return ""
    if state == "STALE":
        at = _exchange_time(quote)
        return f"its last price update was {_hms(at)}, too old to use" if at else "its last price is too old to use"
    if state in ("UNVERIFIED", "INVALID"):
        return "the time of its last price could not be verified"
    return "its price could not be read now"


def _check_words(request: Optional[dict]) -> str:
    """[O25M] The check as the partner would send it again ("check 22300 pe", "check sensex 81000 ce 120 2 lots")."""
    if not isinstance(request, dict) or request.get("strike") is None or not request.get("opt_type"):
        return "the check"
    words = ["check"]
    if request.get("underlying") and request["underlying"] != "NIFTY":
        words.append(str(request["underlying"]).lower())
    words += [f"{float(request['strike']):g}", str(request["opt_type"]).lower()]
    if request.get("price") is not None:
        words.append(f"{float(request['price']):g}")
    if request.get("lots") and int(request["lots"]) != 1:
        words.append(f"{int(request['lots'])} lots")
    return " ".join(words)


def check_late_text(request: Optional[dict], contract: Optional[dict]) -> str:
    """[O25M] A check that could not be sent while its prices were current and is not worked out again: no numbers,
    the option and expiry it was about, and the words to ask again."""
    name = _option(contract["tradingsymbol"]) if isinstance(contract, dict) and contract.get("tradingsymbol") else ""
    expiry = _iso_date(contract.get("expiry")) if isinstance(contract, dict) else None
    about = f" {name}" + (f" ({expiry:%d %b})" if expiry else "") if name else ""
    return (f"🔎 Check{':' if about else ''}{about}: my answer could not reach you while its prices were current. "
            f"Send {_check_words(request)} again for the current plan.")


def _iso_date(value) -> Optional[date]:
    try:
        return date.fromisoformat(str(value)) if value else None
    except ValueError:
        return None


async def _check_reply(parsed: dict, now: datetime, market: Market, db_path: Optional[str] = None, *,
                       pin: Optional[dict] = None, refreshed: bool = False) -> tuple:
    """[O24h] The reply to one check: the option (the nearest expiry with that
    strike), its plan as if bought now, and the day's context when the watch
    has read the book today (the last loss, the trade count, the usual size,
    the cash).

    [O25M] (text, evidence): with prices in the reply, what they rest on (the
    option and expiry worked out, when they were read, and ``valid_until``:
    QUOTE_FRESH later); None for a reply without prices. ``pin``: an earlier
    answer's option and expiry, worked out again for that option only (never
    another expiry)."""
    from fno_models import OptionType
    from fno_underlyings import SPECS, get_instruments_for
    name = ((pin or {}).get("underlying") or parsed["underlying"]
            or infer_underlying(parsed["strike"], parsed["opt_type"], now.date()) or "NIFTY")
    spec = SPECS.get(name)
    if spec is None:
        return f"🔎 I can check {', '.join(sorted(SPECS))} options.", None
    book = get_instruments_for(name)
    label = f"{name} {parsed['strike']:g} {parsed['opt_type']}"
    kind = OptionType(parsed["opt_type"])
    if pin is not None:
        expiry = _iso_date(pin.get("expiry"))
        raw = book.option(expiry, parsed["strike"], kind) if expiry else None
        if raw is None or raw.tradingsymbol != pin.get("tradingsymbol"):
            return (f"🔎 I could not find {label}{f' ({expiry:%d %b})' if expiry else ''} to check it again. Send "
                    f"{_check_words(parsed)} for the nearest expiry."), None
    else:
        expiry = book.nearest_option_expiry(now.date())
        raw = book.option(expiry, parsed["strike"], kind) if expiry else None
        if raw is None:
            return f"🔎 I could not find {label} for the nearest expiry{f' ({expiry:%d %b})' if expiry else ''}.", None
    when = f" ({expiry:%d %b})" if expiry else ""
    lots = parsed["lots"] or 1
    qty = lots * int(raw.lot_size or 1)
    trip = Trip(key=f"check:{raw.tradingsymbol}", exchange=spec.segment, tradingsymbol=raw.tradingsymbol,
                product="NRML", first_at=now)
    inputs: dict = {}
    plan, quote, _lot = await _market_plan(trip, now, market, size=(qty, parsed["price"]), inputs=inputs)
    live = inputs.get("option") == "FRESH"
    note = _live_price_note(quote, inputs.get("option", "MISSING"))
    if plan is None:
        return (f"🔎 {label}{when}: {note or 'its price could not be read now'} (the market may be closed). Send the "
                f"price you would pay to check it: check {parsed['strike']:g} {parsed['opt_type'].lower()} 75."), None
    trip.bought, trip.buy_value = qty, qty * plan.entry
    # [N08-C4] A check of a card's option inside its buy window gives the card's stop and target, the plan its buy
    # would get (_plan_job), never a second stop. Nov 6 audit: the check still gave the watch's own stop then.
    card = relation = None
    if db_path:
        try:
            card = await card_for(db_path, now.date().isoformat(), trip)
        except Exception as exc:      # the check goes with the watch's plan
            logger.warning("partner_watch_check_card_failed err=%s", type(exc).__name__)
        relation = card_relation(card, trip)
        if relation == "ON_CARD":
            plan = adopt_card(plan, card, spec.segment)
    view = _state.view if _state.view is not None and _state.view.day == now.date().isoformat() else None
    trips = list(view.trips) if view is not None else []
    usual = await _usual_share(db_path, trip, trips, now) if db_path and view is not None else None
    after_loss = _after_loss(trip, trips) if view is not None else None
    # [N06] The Sentinel's size, its rule and the partner's record on what applies, and what the Sentinel holds.
    size_note, size_tail, after_tail, spike_warn, sentinel_line = "", "", "", True, ""
    if db_path and _sentinel_on():
        import partner_sentinel as ps
        day = now.date().isoformat()
        size_note, size_tail, after_tail = await _sentinel_notes(db_path, day, plan, lot=int(raw.lot_size or 0),
                                                                 exchange=spec.segment,
                                                 bought=qty, bought_px=plan.entry, lots=lots, usual=usual,
                                                 after_loss=after_loss)
        spike_warn = not ps.refuted(await _sentinel_records(db_path, day), "CHASED_SPIKE")
        try:
            sentinel_line = await asyncio.to_thread(ps.open_line, db_path, day, name)
        except Exception as exc:      # the check goes without it
            logger.warning("partner_sentinel_open_failed err=%s", type(exc).__name__)
    # [EQ01] The moment's entry signs with the partner's record, and a limit price between the bid and the ask.
    entry_lines: list = []
    signs = await _entry_signs(trip, trips, now, market, inputs=inputs) if db_path else None
    # [EQ02] The moment: where the index is now and the premium's time value.
    moment_lines: list = []
    if _moment_on():
        import partner_entry_signs as pes
        index = signs.get("index") if signs is not None else None
        if signs is None:                 # the signs off (or no database): the index is read for this line alone
            found = await _entry_signs(trip, trips, now, market, inputs=inputs, force=True)
            index = (found or {}).get("index")
        moment_lines = [pes.moment_line(index, name, pes.side_of(raw.tradingsymbol)),
                        pes.time_value_line(plan.entry, parsed["strike"], parsed["opt_type"], plan.fut, expiry,
                                            now.date(), name)]
    if signs is not None:
        import partner_entry_signs as pes
        entry_lines += pes.signs_lines(signs, name, pes.side_of(raw.tradingsymbol),
                                       skip=("AFTER_LOSS",) if after_loss else ())
    if _limit_on() and live:
        import partner_entry_signs as pes
        entry_lines.append(pes.limit_line((quote or {}).get("bid"), (quote or {}).get("ask"), qty))
    market_lines, market = _check_market_lines(name, plan, card_stop=plan.stop_basis == "CARD", now=now)
    # [SV01] The main book's four rules for this side, on the F&O scan's latest data; what it and Gold hold.
    strategy_lines, strategy = await _strategy_lines(db_path, name, parsed["opt_type"], now, plan)
    text = check_text(_option(raw.tradingsymbol), expiry, plan, quote if live else None, lots=lots, qty=qty,
                      given=parsed["price"], future=_future_of(raw.tradingsymbol), opt_type=parsed["opt_type"],
                      after_loss=after_loss,
                      day_line=_day_line(trip, [*trips, trip]) if view is not None else None, usual=usual,
                      expires_today=expiry == now.date(), price_note=note or None,
                      future_live=inputs.get("future") == "FRESH", refreshed_at=now if refreshed else None,
                      size_note=size_note, size_tail=size_tail, after_tail=after_tail, spike_warn=spike_warn,
                      sentinel_line=sentinel_line, card=card, card_relation_=relation, market_lines=market_lines,
                      entry_lines=entry_lines, moment_lines=moment_lines, strategy_lines=strategy_lines)
    first = text.split("\n", 1)[0]
    risk_note = ""
    if db_path and _profit_on() and view is not None:
        await _load_profit_choice(db_path, view.day)
        risk_note = await _profit_risk_note(view, now, trip, candidate=plan,
                                            direction=inputs.get("profit_direction", "UNKNOWN")) or ""
        if risk_note:
            text = f"{risk_note}\n{text}"
    short = None
    if _short_on():
        # [CQ01] The short check: target, stop, range, the measured confidence and why; the full one on "more".
        try:
            import partner_check_short as pcs
            conf = pcs.confidence(name, plan, qty=qty, exchange=spec.segment, now=now, opt_type=parsed["opt_type"])
            found = pcs.reasons(plan, conf, qty=qty, exchange=spec.segment, quote=quote if live else None,
                                strike=parsed["strike"], opt_type=parsed["opt_type"],
                                expires_today=expiry == now.date(), after_loss=after_loss, usual=usual)
            warn = "\n".join(x for x in (risk_note, f"🔁 Prices read again at {_hms(now)}: my first answer could "
                                                    f"not reach you while its prices were current." if refreshed
                                         else "") if x)
            short = (pcs.short_text(first, plan, conf, why=pcs.why_line(conf, found),
                                    range_=pcs.range_text(name, plan),
                                    rules=pcs.rules_line(strategy_lines, strategy, parsed["opt_type"]), warn=warn),
                     pcs.record(conf))
        except Exception as exc:          # the full check goes instead
            logger.warning("partner_watch_check_short_failed err=%s", type(exc).__name__)
    evidence = {"contract": {"underlying": name, "exchange": spec.segment, "tradingsymbol": raw.tradingsymbol,
                             "expiry": expiry.isoformat() if expiry else None},
                "read_at": now.isoformat(), "valid_until": (now + QUOTE_FRESH).isoformat()}
    if market is not None:
        evidence["market"] = market
    if signs is not None:
        evidence["signs"] = signs.get("signs") or []
    if strategy is not None:
        evidence["strategy_view"] = strategy
    if short is not None:
        evidence["full"] = text
        if short[1] is not None:
            evidence["confidence"] = short[1]
        return short[0], evidence
    return text, evidence


def _short_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_CHECK_SHORT_ENABLED", False))


def _market_lines_on() -> bool:
    return bool(getattr(settings, "PARTNER_WATCH_MARKET_LINES_ENABLED", False))


def _check_market_lines(underlying: str, plan: Plan, *, card_stop: bool, now: datetime) -> tuple:
    """[HL01] The check's market lines and the numbers they rest on (kept with the check for the scorecard):
    ([], None) when off. The range and stop-odds lines are for calibrated indices only; the no-lean line always."""
    if not _market_lines_on():
        return [], None
    import partner_market_lines as pml
    lines = [pml.range_line(underlying, plan.fut, plan.atr, price=plan.entry, delta=plan.delta)]
    distance = pml.stop_distance(fut=plan.fut, atr=plan.atr, stop_index=plan.stop_index,
                                 basis=plan.stop_basis, entry=plan.entry, stop=plan.stop, delta=plan.delta)
    lines.append(pml.stop_odds_line(underlying, distance, card=card_stop))
    lines.append(pml.NO_LEAN)
    market = ({"underlying": underlying, "fut": plan.fut, "atr": round(plan.atr, 2), "at": now.isoformat(),
               "stop_atr": round(distance, 2) if distance is not None else None}
              if plan.fut and plan.atr and underlying in pml.CALIBRATED else None)
    return [line for line in lines if line], market


async def check_message(parsed: dict, now: datetime, market: Market, db_path: Optional[str] = None) -> str:
    """[O24h] The reply to one check (``_check_reply``'s text)."""
    return (await _check_reply(parsed, now, market, db_path))[0]


def _outdated_check(entry: _Entry, now: datetime) -> Optional[dict]:
    """[O25M] A CHECK whose prices are no longer current (past ``valid_until``): its context; None otherwise (no
    prices in it, or still current). A check kept without what its text rests on (no ``base``: not written by
    answer_check) may hold prices as old as the row: current for QUOTE_FRESH after it was written."""
    try:
        context = json.loads(entry.context or "null")
    except ValueError:
        context = None
    if not isinstance(context, dict):
        context = {}
    until = _aware(context.get("valid_until"))
    if until is None and "base" not in context:
        created = _dt(entry.created_at)
        until = created + QUOTE_FRESH if created is not None else None
    return context if until is not None and now > until else None


_check_tasks: set = set()
_refreshing: set = set()                   # [O25M] the CHECK rows being worked out again in this process


def _refresh_later(db_path: str, entry: _Entry, context: dict, now: datetime) -> None:
    task = background_tasks.spawn(_refresh_check(db_path, entry, context, now), name="partner_watch_check_refresh")
    _check_tasks.add(task)
    _refreshing.add(entry.key)
    task.add_done_callback(lambda done, key=entry.key: _refresh_done(done, key))


def _refresh_done(task: asyncio.Task, key: str) -> None:
    _check_tasks.discard(task)
    _refreshing.discard(key)
    if not task.cancelled() and task.exception() is not None:
        logger.error("partner_watch_check_refresh_failed err=%s", type(task.exception()).__name__)


async def _refresh_check(db_path: str, entry: _Entry, context: dict, now: datetime) -> None:
    """[O25M] A check whose prices went out of date before it could be sent
    (a send that never left, a slow first send, a restart): worked out again
    from prices read now, for the same option and expiry, CHECK_REFRESHES
    times; after that (or when it cannot be worked out) a note to ask again,
    with no numbers. The old numbers are never sent. Beside the sender, so
    an urgent alarm never waits for these market reads. The old row is
    closed "outdated" only once its replacement is in the outbox (whose key
    is fixed: a second work-out after a restart adds nothing)."""
    base = str(context.get("base") or entry.key)
    done = int(context.get("refreshes") or 0)
    request, pin = context.get("request"), context.get("contract")
    day, asked = now.date().isoformat(), _dt(entry.event_at)
    if done < CHECK_REFRESHES and isinstance(request, dict) and isinstance(pin, dict):
        try:
            reply, evidence = await asyncio.wait_for(
                _check_reply(request, now, _state.market or _market, db_path, pin=pin, refreshed=True),
                CHECK_DEADLINE_SEC)
        except Exception as exc:          # TimeoutError included: the note to ask again instead
            logger.warning("partner_watch_check_refresh_unworked key=%s err=%s", entry.key, type(exc).__name__)
        else:
            await _say(db_path, f"{base}:r{done + 1}", day, "CHECK", reply, now, event_at=asked,
                       context={"request": request, "base": base, "refreshes": done + 1, **(evidence or {})})
            await _close(db_path, entry.key, "outdated")
            logger.info("partner_watch_check_refreshed key=%s", entry.key)
            return
    await _say(db_path, f"{base}:late", day, "CHECK", check_late_text(request, pin), now, event_at=asked,
               context={"base": base})
    await _close(db_path, entry.key, "outdated")


async def answer_check(db_path: str, text: str, now: datetime, *, key: str, asked_at: Optional[datetime] = None,
                       market: Optional[Market] = None) -> str:
    """[O24h] Answer a check from the partner's chat (partner_fill_capture
    calls this before reading a message as a trade report). "not_check" when
    the message is not one (or the watch is off); the reply goes through the
    outbox (kind CHECK).
    [O25M] The request, the option and expiry worked out and until when its
    prices are current are kept with it: a reply not sent by then is worked
    out again (``_refresh_check``), never sent with old prices."""
    if not enabled():
        return "not_check"
    if _profit_on() and re.match(r"^protect(?:\s|$)", text.strip(), re.I):
        return await _answer_profit_choice(db_path, text, now, key, asked_at)
    if _coach_on() and re.match(r"^rule(?:\s|$)", text.strip(), re.I):
        return await _answer_rule(db_path, text, now, key, asked_at)
    if (_coach_on() or _short_on()) and text.strip().lower() in MORE_WORDS:      # [CQ01] the full check too
        return await _answer_more(db_path, now, key, asked_at)
    parsed = parse_check(text)
    if parsed is None:
        return "not_check"
    await init_partner_watch_db(db_path)
    _state.clock = _state.clock or (now, _time.monotonic())
    evidence = None
    if parsed["unclear"] or parsed["strike"] is None or parsed["opt_type"] is None:
        reply, outcome = CHECK_HELP, "check_help"
    else:
        try:
            reply, evidence = await asyncio.wait_for(
                _check_reply(parsed, now, market or _state.market or _market, db_path), CHECK_DEADLINE_SEC)
            outcome = "check"
        except asyncio.TimeoutError:
            reply, outcome = "🔎 The market data did not come in time for this check. Try again in a minute.", "check_slow"
        except Exception as exc:          # a check that cannot be worked out is said so, never a crash
            logger.warning("partner_watch_check_failed err=%s", type(exc).__name__)
            reply, outcome = "🔎 I could not work out this check now. Try again in a minute.", "check_failed"
    await _say(db_path, key, now.date().isoformat(), "CHECK", reply, now, event_at=asked_at,
               context={"request": parsed, "base": key, "refreshes": 0, **(evidence or {})})
    logger.info("partner_watch_check outcome=%s", outcome)
    return outcome


async def _answer_profit_choice(db_path: str, text: str, now: datetime, key: str,
                                asked_at: Optional[datetime]) -> str:
    """Handle the existing authenticated partner chat's daily floor preference."""
    now = now.astimezone(IST)
    day = now.date().isoformat()
    match = re.fullmatch(r"protect\s+(auto|\d{1,9}|\d{1,3}(?:,\d{3}){1,2})", text.strip(), re.I)
    value = match[1].lower().replace(",", "") if match else None
    await init_partner_watch_db(db_path)
    _state.clock = _state.clock or (now, _time.monotonic())
    if asked_at is not None and asked_at.astimezone(IST).date() != now.date():
        reply = "🛡 Send today's profit floor again. That request was for an earlier day."
    elif value is None or (value != "auto" and int(value) <= 0):
        reply = "🛡 Send protect 40000 to set a daily profit floor, or protect auto for the suggested floor."
    else:
        await _set_state(db_path, f"profit_floor:{day}", value, now)
        _state.profit_choice_day = day
        _state.profit_choice = None if value == "auto" else float(value)
        reply = ("🛡 Back to the suggested floor of 90% of your best booked profit after a material gain."
                 if value == "auto" else
                 f"🛡 Today's chosen floor is {_amt(float(value))}. It takes effect once booked profit reaches it.")
    await _say(db_path, key, day, "CHECK", reply, now, event_at=asked_at)
    return "profit_protection"


async def on_login(now: Optional[datetime] = None) -> None:
    """After the partner's Kite login: remember it, and before the close say the watch is on."""
    now = (now or datetime.now(IST)).astimezone(IST)
    if not enabled():
        return
    db_path = settings.DB_PATH
    await init_partner_watch_db(db_path)
    day = now.date().isoformat()
    await _set_state(db_path, f"login:{day}", now.isoformat(), now)
    minute = now.hour * 60 + now.minute
    if minute < zerodha.close_min(now) and await _is_trading_day(now):
        close = f"{zerodha.close_min(now) // 60}:{zerodha.close_min(now) % 60:02d}"
        _state.clock = (now, _time.monotonic())
        text = (WATCH_ON_COACH_TEXT if _coach_on() else WATCH_ON_TEXT).format(close=close)
        extra = await _morning_lines(db_path, day, now)
        if extra:
            text += "\n" + "\n".join(extra)
        await _say(db_path, f"on:{day}:{now.isoformat()}", day, "WATCH_ON", text, now)
        if _coach_on():
            await send_gameplan(now)      # [N09] a login after 09:00 and before 11:00 (once a day)


async def _morning_lines(db_path: str, day: str, now: datetime) -> list:
    """[N06] For the watch-on message: the partner's own records on the supported warnings, what the Sentinel will
    send, and which index's weekly options expire today. [] when off; never stops the message."""
    if not _sentinel_on():
        return []
    import partner_sentinel as ps
    lines = []
    try:
        from fno_underlyings import get_instruments_for
        for name in ("NIFTY", "SENSEX"):
            if get_instruments_for(name).is_expiry_day(now.date()):
                lines.append(f"⏳ {name} expires today: its options lose time value fastest and settle at the close.")
    except Exception as exc:          # no instrument list: the expiry line is left out
        logger.warning("partner_sentinel_expiry_check_failed err=%s", type(exc).__name__)
    return ps.morning_lines(await _sentinel_records(db_path, day)) + lines


async def watch_prompt(now: Optional[datetime] = None) -> dict:
    """09:00: the login button for today's watch, unless a login is held."""
    now = (now or datetime.now(IST)).astimezone(IST)
    if not enabled():
        return {"status": "SKIPPED", "reason": "disabled"}
    if _coach_on():
        await send_gameplan(now)          # [N09] the morning plan, before the open, logged in or not
    if zerodha.connected(now):
        return {"status": "SKIPPED", "reason": "connected"}
    if not await _is_trading_day(now):
        return {"status": "SKIPPED", "reason": "holiday"}
    db_path = settings.DB_PATH
    await init_partner_watch_db(db_path)
    day = now.date().isoformat()
    keyboard = login_keyboard("🔐 Start today's watch")
    if keyboard is None:
        return {"status": "SKIPPED", "reason": "no_login_url"}
    _state.clock = (now, _time.monotonic())
    sent = await _say(db_path, f"prompt:{day}", day, "PROMPT", PROMPT_TEXT, now, keyboard=keyboard)
    return {"status": "COMPLETED", "sent": sent}


async def _reconnect_prompt(db_path: str, day: str, now: datetime) -> None:
    login = await _get_state(db_path, f"login:{day}")
    if not login:
        return
    keyboard = login_keyboard("🔐 Reconnect the watch")
    if keyboard is None:
        return
    await _say(db_path, f"reconnect:{day}:{login}", day, "RECONNECT", RECONNECT_TEXT, now, keyboard=keyboard)


async def handle_button(db_path: str, data: str, now: datetime) -> Optional[str]:
    """[N06c] A tap on an old "Quiet today" button (``watch:quiet:YYYYMMDD``): it changes nothing now, and the
    answer says so; None when the button is not the watch's."""
    parts = str(data or "").split(":")
    if len(parts) == 4 and parts[0] == QUIET_PREFIX and parts[1] == "rule":
        return await _tap_rule(db_path, parts[2], parts[3], now)      # [N09] the morning plan's buttons
    if len(parts) != 3 or parts[0] != QUIET_PREFIX or parts[1] != "quiet":
        return None
    logger.info("partner_watch_old_quiet_tap data=%s", data)
    return QUIET_GONE


async def watch_status(now: Optional[datetime] = None) -> dict:
    """For the review page: is the watch on now? [N06c] ``quiet`` is always False (no quiet any more). [O24f] ``unread``:
    the reads failing now, each since when (a lasting one is also told on
    Telegram: BLIND)."""
    now = (now or datetime.now(IST)).astimezone(IST)
    minute = now.hour * 60 + now.minute
    on = enabled() and zerodha.connected(now) and OPEN_MIN - 15 <= minute < zerodha.close_min(now)
    close = f"{zerodha.close_min(now) // 60}:{zerodha.close_min(now) % 60:02d}"
    return {"on": bool(on), "until": close,
            "quiet": False,
            "unread": {read: since.isoformat() for read, since in sorted(_state.unread.items())} if on else {},
            "stream": _stream_state() if on else None}


def _stream_state() -> Optional[str]:
    """[O24g] The order stream's state (OFF | CONNECTING | LIVE | DOWN | REFUSED), or None when it is not enabled."""
    import partner_watch_stream
    return partner_watch_stream.stats()["state"] if partner_watch_stream.enabled() else None
