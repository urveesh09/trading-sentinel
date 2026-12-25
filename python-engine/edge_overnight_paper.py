"""EDGE overnight paper book: buy the EDGE scan near the close, sell at the next open.

Broker-free. It never imports an executor or places an order. Research basis:
docs/2026-10-05-edge-overnight-study.md. The shipped EDGE candidates earn their
move overnight, while the runtime EDGE buys the following morning.

* 15:20 IST (``run_overnight_entry``): one quote batch gives today's provisional
  bar (open/high/low from the session so far, LTP as the close, volume so far)
  for every cached ticker in or near the EDGE price band. The shipped
  ``scan_today`` ranks them on a temporary copy of recent history plus that bar.
  Each pick is bought on paper at LTP + ``ENTRY_SLIPPAGE_BPS``, capped by 1% of
  today's traded value and by own cash.
* 09:17 IST (``run_overnight_exit``): every open position is sold the way it
  could really be sold (``paper_sale``, since 2026-12-25): at today's opening
  price less ``EXIT_SLIPPAGE_BPS`` for up to ``AUCTION_EXIT_SHARE`` of the
  volume the auction matched (read at 09:13), the rest to the bids on display.
  Without proof of the auction the whole lot goes to those bids. A ticker with
  no trade today, or too few buyers, stays open and is retried. Until Dec 24
  the whole lot was booked at the opening price; ``open_exit_net`` keeps that
  figure on every later row.
* Restart catch-up (``catch_up``, every 5 min in market hours): a missed exit
  runs later the same session. It is credited the auction only when the 09:13
  reading proves it, else it sells to the bids then on display
  (``CATCHUP_BIDS``). A missed entry is caught up only before ``ENTRY_LATEST``
  (pre-close).
* Waiting-leg retry (``retry_waiting_exits``, from the same catch-up, audit
  Oct 7 T1): after today's EXIT receipt, a position that could not be sold at
  09:17 is retried by the same rule until ``EXIT_LATEST``. Each refusal keeps
  its exact predicate (``no_quote``, ``no_open_price``, ``no_trade_today`` with
  the quote's last trade time, ``bid_depth_short``). Still unsold at
  ``EXIT_LATEST`` means an explicit carry to the next session.
* Telegram summaries are written to an outbox in the same transaction as the
  phase receipt and sent by ``flush_notices``, which marks a notice sent only
  after a 2xx response, so a failed send retries without re-running the book.

Costs use ``penny_risk.calc_penny_costs`` on the delivery (CNC) schedule.
State lives in a sibling store ``<DB_PATH>.edge-overnight-paper.db``; each phase
runs once per day (restart safe) and nothing touches the operational ledger.
"""
from __future__ import annotations

import asyncio
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime, time, timedelta
import json
import logging
import math
import os
import sqlite3
import tempfile
from typing import Awaitable, Callable, Optional
from zoneinfo import ZoneInfo

from config import settings

logger = logging.getLogger(__name__)

ENTRY_SLIPPAGE_BPS = 25.0
EXIT_SLIPPAGE_BPS = 5.0
MAX_PARTICIPATION = 0.01
MIN_FILL_FRACTION = 0.25
BUY_COST_BUFFER = 0.002
# penny_edge_engine trades closes in [5, 55]; quote a slightly wider band of
# yesterday's closes so a stock that moved into range today is still scored.
UNIVERSE_PRICE_BAND = (4.0, 60.0)
NIFTY_PROXY = "NIFTYBEES"
HISTORY_BARS = 60
IST = ZoneInfo("Asia/Kolkata")
EXIT_START = time(9, 17)
AUCTION_EXIT_LATEST = time(9, 47)     # the 09:17 job's existing misfire grace
EXIT_LATEST = time(15, 20)
RANK_DEPTH = 10
SME_SUFFIXES = ("-SM", "-ST")
SKIP_KINDS = ("MR_mid",)
# [O8-O1 2026-10-08] Entries fill against the visible sell depth: missing
# depth refuses, shares never exceed the displayed ask quantity and the price
# is the walked average ask (never better than the 25 bps model).
# v2 (review, Oct 8 night): the shortlist is re-quoted after the scan, a pick
# whose last trade is older than ENTRY_MAX_TRADE_AGE refuses, and price and
# fees are re-walked for the final (cash-trimmed) share count.
# v3 (follow-up review F1): admission is decided on a clock read after the
# re-quote, refused past ENTRY_LATEST, recorded at that actual time, and each
# quote snapshot must itself be fresh (ENTRY_QUOTE_TTL), separately from the
# last-trade activity rule (ENTRY_MAX_TRADE_AGE).
ENTRY_FILL_CONTRACT = "visible-asks-v3"


@dataclass(frozen=True)
class OvernightShadow:
    """[O21-ON] A forward shadow of this book (research only; it never
    changes the book). ``slots`` None means the book's slot count."""
    name: str
    slots: Optional[int]
    fill_cash_share: bool
    max_entry_cost_pct: Optional[float]
    rationale: str
    # [OV2 2026-11-04] Optional: the shrunk 60-night overnight mean a pick
    # needs (``night_means``), and the entry price its P&L uses. "fill" is the
    # 15:20 walked ask (the book's rule); "official_close" is the entry day's
    # official close, the price of the NSE post-close session (15:40-16:00).
    night_min: Optional[float] = None
    entry_basis: str = "fill"
    # [OV3 2026-11-04] Optional: ranked picks within 1% of their 20-session
    # high go first (order kept otherwise), and a slot the EDGE picks leave
    # empty may take a plain overnight filler (``filler_picks``; "F3").
    hi_first: bool = False
    filler: Optional[str] = None
    # [ON-MO 2026-12-08] Optional: only picks whose kind starts with one of
    # these prefixes are admitted (a refused pick does not use a slot).
    kinds: Optional[tuple] = None
    # [ON-LIQUID 2026-12-25] Optional: only stocks that traded at least this
    # many rupees today by the 15:20 quote, from every ranked candidate
    # (``liquid_picks``) instead of the book's top RANK_DEPTH.
    min_value: Optional[float] = None


# [O21-ON 2026-10-21] Declared before any scoring, from the book's own cost
# structure. Over the 16 trades with a recorded split, close->open earned
# +Rs 986.97 (about +0.77% a trade); the spread paid at the ask cost Rs 462.11
# (about 0.36%; 15:20->close drift only -Rs 108, mixed signs) and delivery
# charges about Rs 33 a trade (about 0.42% at Rs 8k, the DP charge being fixed
# per scrip). The edge is real; the costs take it. Each shadow uses the same
# ranked picks, re-quote and decision time at entry and the same exit quotes,
# with its own cash (EDGE_OVERNIGHT_PAPER_BANKROLL + its realised P&L).
OVERNIGHT_SHADOWS_DECLARED = "2026-10-21"
OVERNIGHT_SHADOWS = (
    OvernightShadow("ON_TWO_LARGER", 2, True, None,
                    "two equal positions of half the book each: the fixed DP charge and the per-order "
                    "minimums weigh less per rupee"),
    OvernightShadow("ON_TIGHT_SPREAD", None, False, 0.0035,
                    "only picks filled within 0.35% of LTP (edge 0.77% less charges 0.42%), so the spread "
                    "cannot take the edge"),
    # [OV2 2026-11-04] Declared before scoring, from
    # docs/research/penny/2026-11-04-overnight-v2/REPORT.md: two equal halves,
    # picks with a shrunk 60-night overnight mean >= 0.1%, bought at the
    # official close (post-close session) and sold at the opening auction.
    # Broad-universe replays: about +80-100% a year over the book at its
    # measured entry cost, if post-close orders fill; the probe below measures
    # whether they could. Scored only on nights from its first entry.
    OvernightShadow("ON_V2", 2, True, None,
                    "two equal halves, overnight-history screen, entry at the official close (post-close "
                    "session) instead of the 15:20 ask, exit at the opening auction",
                    night_min=0.001, entry_basis="official_close"),
    # [ON-LIMIT 2026-12-08] Declared before scoring (docs: test/ lab, owner
    # suggestion 2). Over the book's first 100 trades the walk above the 15:20
    # LTP cost Rs 3,299 against a net of -Rs 814. Same picks, sizes and
    # refusals as the book, but a resting buy limit at the 15:20 LTP worked
    # until LIMIT_DEADLINE; booked only when a later quote proves it filled
    # (``limit_fill``), at the limit price. Unfilled orders expire unbooked.
    OvernightShadow("ON_LIMIT", None, False, None,
                    "the book's picks and sizes, bought with a buy limit at the 15:20 LTP instead of walking the "
                    "asks; filled only if the asks come down to it or trades print below it by 15:29:30",
                    entry_basis="limit_ltp"),
    # [ON-MO 2026-12-08] Declared before scoring (owner suggestion 4): the book
    # without mean-reversion picks. Live Oct 5-Dec 7: MO +0.18% a trade (59),
    # MR -0.53% (41); lab 2025-09..2026-12: MO only 0.38% vs 0.19% a trade
    # (not significant: ~31% chance it is not better).
    OvernightShadow("ON_MO_ONLY", None, False, None,
                    "the book's picks and rules, momentum (MO) picks only; a mean-reversion pick is skipped and "
                    "the next ranked pick may take its slot",
                    kinds=("MO",)),
    # [OV3 2026-11-04] docs/research/penny/2026-11-04-overnight-v3/PLAN.md:
    # ON_V2 plus 20-day-high picks first and F3 fillers for empty slots. In
    # replays it made 10-18% more than ON_V2 in all five periods whenever at
    # least 75% of winning post-close orders fill, but it FAILED its sealed
    # 2011-14 check (robust net and drawdown) when half the winners are denied.
    # Paper only, so the forward record and the probe decide between them.
    OvernightShadow("ON_V3", 2, True, None,
                    "ON_V2 with picks at a 20-day high first and, for a slot the EDGE picks leave empty, a "
                    "plain overnight filler (up >= 5%, upper half of the day's range, >= 2x the 20-day median "
                    "volume, night mean >= 0.1%); failed its sealed check under 50% winner denial",
                    night_min=0.001, entry_basis="official_close", hi_first=True, filler="F3"),
    # [ON-LIQUID 2026-12-25] The one shadow that takes entries (owner's order).
    # docs/research/penny/2026-12-25-edge-tradable/REPORT.md: the book's gain
    # sits in stocks too thin to sell. At 15:15 prices with honest costs this
    # rule made +25,230 (2024-01..2025-06) and +6,952 (2025-09..2026-12, last
    # quarter -2,424). Those years are seen, so only its own nights count.
    OvernightShadow("ON_LIQUID", 2, True, None,
                    "the book's scan and refusals, only stocks that traded Rs 5 crore or more by 15:20, "
                    "two equal halves",
                    min_value=5e7),
)
LIQUID_SHADOW = "ON_LIQUID"
OVERNIGHT_LIQUID_DECLARED = "2026-12-25"
OVERNIGHT_V2_DECLARED = "2026-11-04"
OVERNIGHT_V3_DECLARED = "2026-11-04"
OVERNIGHT_LIMIT_DECLARED = "2026-12-08"
LIMIT_DEADLINE = time(15, 29, 30)    # the close auction window starts at 15:30
LIMIT_POLL_SECONDS = 20.0
LIMIT_MAX_POLLS = 40                 # 15:20 -> 15:29:30 is ~29 polls; bounds a frozen clock
LIMIT_THROUGH_VOLUME_MULTIPLE = 2.0  # a print below the limit counts once 2x our size traded after placement
NIGHT_LOOKBACK = 60          # nights, the last one ending at today's open
NIGHT_PRIOR = 20             # shrinkage: mean x n / (n + NIGHT_PRIOR)
NIGHT_CLIP = 0.05            # each night's return is clipped to +/-5%
# [OV3] Plain overnight fillers (the research's F3 rule, on 15:20 quotes).
FILLER_PRICE_BAND = (5.0, 55.0)
FILLER_MIN_RET = 0.05        # today's LTP vs the previous close
FILLER_MIN_CLV = 0.5         # LTP in the upper half of today's range
FILLER_MIN_RVOL = 2.0        # today's volume vs the median of the prior 20 sessions
RVOL_SESSIONS = 20
FILLER_MIN_NIGHTS = 20       # a shorter overnight history is not scored
FILLER_DEPTH = 10            # best-night fillers re-quoted at entry
HI20_SESSIONS = 20           # today plus the prior 19 sessions
HI20_TOLERANCE = 0.01        # "at the 20-day high" = within 1% of it
ENTRY_MAX_TRADE_AGE = timedelta(minutes=30)     # activity: the stock traded recently
ENTRY_QUOTE_TTL = timedelta(seconds=120)        # snapshot: the displayed depth is current
ENTRY_QUOTE_MAX_AHEAD = timedelta(seconds=5)    # provider clock may lead ours by this much


def prior_session(today_iso: str, db_path: str) -> str:
    """The trading session before ``today_iso`` (weekends and cached NSE holidays).

    Cache only, never the network: ``market_calendar._load_holidays_sync``.
    """
    from datetime import date, timedelta
    from market_calendar import _load_holidays_sync
    holidays = set(_load_holidays_sync(db_path))
    day = date.fromisoformat(today_iso) - timedelta(days=1)
    while day.weekday() >= 5 or day in holidays:
        day -= timedelta(days=1)
    return day.isoformat()


def capacity_exit(evidence: Optional[dict], quote: Optional[dict], shares: int) -> tuple[Optional[float], str]:
    """[ON-AUCTION] (average exit price, basis) for selling ``shares`` at the open
    within AUCTION_EXIT_SHARE of the matched auction volume, the rest walked down
    the exit quote's bids; (None, why) when the evidence or the bids fall short."""
    if not evidence:
        return None, "no_auction_evidence"
    if evidence.get("reason"):
        return None, f"auction_evidence_{evidence['reason']}"
    open_price, volume = evidence.get("open_price"), evidence.get("auction_volume")
    if not _finite_positive(open_price) or not _finite_positive(volume):
        return None, "auction_evidence_incomplete"
    at_open = min(int(shares), int(AUCTION_EXIT_SHARE * float(volume)))
    rest = walk_bids(quote, int(shares) - at_open)
    if rest is None:
        return None, "bid_depth_short"
    value = at_open * float(open_price) * (1 - EXIT_SLIPPAGE_BPS / 10000.0) + rest
    basis = "auction" if at_open == shares else "bids" if at_open == 0 else "auction+bids"
    return round(value / shares, 4), basis


def walk_bids(quote: Optional[dict], shares: int) -> Optional[float]:
    """Rupees for selling ``shares`` into the displayed bids, or None when they cannot take them all."""
    depth = (quote or {}).get("depth")
    bids = sorted(((float(level["price"]), int(level["quantity"])) for level in
                   ((depth.get("buy") if isinstance(depth, dict) else None) or [])
                   if isinstance(level, dict) and _finite_positive(level.get("price"))
                   and _finite_positive(level.get("quantity"))), reverse=True)
    value, left = 0.0, int(shares)
    for price, qty in bids:
        take = min(qty, left)
        value, left = value + take * price, left - take
    return None if left else value


def paper_sale(evidence: Optional[dict], quote: Optional[dict], shares: int) -> tuple[Optional[float], str]:
    """[ON-LIQUID 2026-12-25] (average price, basis) of the booked sale, (None, "bid_depth_short") when the
    buyers on display cannot take it. Today's auction reading, when usable, proves what the open could take;
    without it the whole lot goes to the bids and the basis says why (``bids:<reason>``)."""
    price, basis = capacity_exit(evidence, quote, shares)
    if price is not None:
        return price, basis
    value = walk_bids(quote, shares)
    return (None, "bid_depth_short") if value is None else (round(value / shares, 4), f"bids:{basis}")


def _price_exit(quote: dict, *, today: str, auction: bool, trade_date: str, ticker: str,
                entry_price: float, shares: int, delayed: bool, entry_session_prior: bool,
                retry: bool = False, evidence: Optional[dict] = None) -> tuple[Optional[dict], Optional[dict]]:
    """(closed item, None) or (None, waiting item with the exact refusal predicate)."""
    from penny_risk import calc_penny_costs
    quote = quote or {}
    ohlc = quote.get("ohlc") or {}
    open_price = ohlc.get("open")
    stamp = str(quote.get("last_trade_time") or quote.get("timestamp") or "")
    refusal = ("no_quote" if not quote else "no_open_price" if not _finite_positive(open_price)
               else "no_trade_today" if not stamp.startswith(today) else None)
    exit_price, basis = (None, "") if refusal else paper_sale(evidence, quote, shares)
    if exit_price is None:
        return None, {"ticker": ticker, "trade_date": trade_date, "reason": refusal or basis,
                      "last_trade_time": stamp[:19] or None}

    def net_at(price: float) -> float:
        return round((price - entry_price) * shares
                     - float(calc_penny_costs(entry_price, price, shares, is_intraday=False)), 4)

    costs = float(calc_penny_costs(entry_price, exit_price, shares, is_intraday=False))
    reason = ("CATCHUP_BIDS" if not auction and basis.startswith("bids") else "OPEN_DELAYED" if delayed
              else "OPEN_RETRY" if retry else "NEXT_OPEN")
    item = {"trade_date": trade_date, "ticker": ticker, "exit_open": float(open_price),
            "exit_price": exit_price, "costs": round(costs, 4), "net_pnl": net_at(exit_price), "reason": reason,
            # The honest sale under the names it was measured by from Dec 8 to Dec 24, when it was not booked,
            # and what the old booking (the whole lot at the open) would have shown.
            "capacity_basis": basis, "capacity_exit_price": exit_price, "capacity_exit_net": net_at(exit_price),
            "open_exit_net": net_at(round(float(open_price) * (1 - EXIT_SLIPPAGE_BPS / 10000.0), 4))}
    if evidence and not evidence.get("reason") and _finite_positive(evidence.get("auction_volume")):
        item["auction_volume"] = float(evidence["auction_volume"])
    # [S23-S1 2026-10-23] What selling everything at the quote's best bid would have paid. Measurement only.
    bid = _best_bid(quote)
    if bid is not None:
        item["exit_bid"], item["exit_bid_net"] = bid, net_at(bid)
    # [OVERNIGHT-ATTRIBUTION 2026-10-06, date-checked 2026-10-07 T3] A quote's
    # ohlc.close is the PREVIOUS session's close. It is the entry day's close
    # only when the entry day is the session right before today; a missed
    # session (with or without a failed attempt) would mislabel a later close,
    # so the split is then left out.
    prior_close = ohlc.get("close")
    # An open equal to the previous close may be a no-equilibrium pre-open
    # placeholder, but a discovered open can also equal it, so this is an
    # equality flag for measurement only, not proof of an untraded open.
    # The Oct 5-7 fills had 3 of 6 exactly so.
    if _finite_positive(prior_close):
        item["open_is_prev_close"] = float(open_price) == float(prior_close)
    if entry_session_prior and _finite_positive(prior_close):
        item["entry_day_close"] = float(prior_close)
        item["entry_vs_close_rs"] = round((float(prior_close) - entry_price) * shares, 4)
        item["overnight_rs"] = round((float(open_price) - float(prior_close)) * shares, 4)
        item["after_open_rs"] = round((exit_price - float(open_price)) * shares, 4)
    return item, None
# [ON-AUCTION 2026-12-08] Owner suggestion 3: prove the morning sell. NSE
# pre-open: orders 09:00-09:08, matching by 09:12, continuous trading 09:15.
# A quote in the 09:12-09:15 buffer carries the opening price and the matched
# (auction) volume. A paper sell is credited the opening price only for up to
# AUCTION_EXIT_SHARE of that volume; the rest is walked down the 09:17 bids.
AUCTION_EVIDENCE_WINDOW = (time(9, 12), time(9, 15))
# Order entry closes at random between 09:07 and 09:08, then the match:
# Production's recorded match trades are stamped 09:08:50-09:09:50.
AUCTION_MATCH_TRADES = (time(9, 7), time(9, 12, 1))
AUCTION_EXIT_SHARE = 0.10
ENTRY_CATCHUP_START = time(15, 21)  # after the 15:20 job's own run
ENTRY_LATEST = time(15, 29)
CATCHUP_EVERY_MINUTES = 5           # scheduler_setup edge_overnight_catchup cadence
ENTRY_MIN_QUOTE_COVERAGE = 0.5      # normal days quote ~90% of the universe (877/967 Oct 8)

_SCHEMA = (
    """CREATE TABLE IF NOT EXISTS edge_overnight_paper_trades (
        trade_date TEXT NOT NULL, ticker TEXT NOT NULL, kind TEXT NOT NULL, strength REAL NOT NULL,
        entry_ltp REAL NOT NULL, entry_price REAL NOT NULL, shares INTEGER NOT NULL, entry_ts TEXT NOT NULL,
        status TEXT NOT NULL, exit_date TEXT, exit_open REAL, exit_price REAL, costs REAL, net_pnl REAL,
        exit_reason TEXT, exit_attempts INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY (trade_date, ticker))""",
    """CREATE TABLE IF NOT EXISTS edge_overnight_paper_runs (
        run_date TEXT NOT NULL, phase TEXT NOT NULL, summary TEXT NOT NULL, created_at TEXT NOT NULL,
        PRIMARY KEY (run_date, phase))""",
    """CREATE TABLE IF NOT EXISTS edge_overnight_paper_notices (
        run_date TEXT NOT NULL, phase TEXT NOT NULL, message TEXT NOT NULL, created_at TEXT NOT NULL,
        sent_at TEXT, attempts INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (run_date, phase))""",
    # [O21-ON] Shadow books: one row per variant and position.
    """CREATE TABLE IF NOT EXISTS edge_overnight_shadow_trades (
        variant TEXT NOT NULL, trade_date TEXT NOT NULL, ticker TEXT NOT NULL, kind TEXT NOT NULL,
        entry_ltp REAL NOT NULL, entry_price REAL NOT NULL, shares INTEGER NOT NULL, entry_ts TEXT NOT NULL,
        status TEXT NOT NULL, exit_date TEXT, exit_open REAL, exit_price REAL, costs REAL, net_pnl REAL,
        exit_reason TEXT, entry_day_close REAL, PRIMARY KEY (variant, trade_date, ticker))""",
    # [OV2 2026-11-04] Read-only post-close liquidity probe: the day's ranked
    # picks quoted at CLOSE (15:32) and POST (16:03). The volume difference is
    # what traded in the 15:40-16:00 post-close session, at the official close.
    # [ON-AUCTION 2026-12-08] The opening auction of every held name, read in the 09:12-09:15 buffer.
    """CREATE TABLE IF NOT EXISTS edge_overnight_auction_evidence (
        run_date TEXT NOT NULL, ticker TEXT NOT NULL, open_price REAL, auction_volume REAL,
        last_trade_time TEXT, quote_ts TEXT, reason TEXT, created_at TEXT NOT NULL,
        PRIMARY KEY (run_date, ticker))""",
    # [ON-LIMIT 2026-12-08] Resting paper buy limits (one per variant and pick).
    """CREATE TABLE IF NOT EXISTS edge_overnight_limit_orders (
        variant TEXT NOT NULL, trade_date TEXT NOT NULL, ticker TEXT NOT NULL, kind TEXT NOT NULL,
        limit_price REAL NOT NULL, shares INTEGER NOT NULL, placed_ts TEXT NOT NULL, placed_volume REAL,
        walked_price REAL, ref_bid REAL, ref_ask REAL, status TEXT NOT NULL, filled_ts TEXT, fill_basis TEXT,
        polls INTEGER NOT NULL DEFAULT 0, last_ltp REAL, last_ask REAL, last_volume REAL,
        PRIMARY KEY (variant, trade_date, ticker))""",
    """CREATE TABLE IF NOT EXISTS edge_overnight_postclose_probe (
        run_date TEXT NOT NULL, phase TEXT NOT NULL, ticker TEXT NOT NULL, volume REAL, last_price REAL,
        last_trade_time TEXT, quote_ts TEXT, created_at TEXT NOT NULL, PRIMARY KEY (run_date, phase, ticker))""",
)


def overnight_db_path(db_path: str) -> str:
    return f"{db_path}.edge-overnight-paper.db"


@contextmanager
def _store(path: str):
    """One transaction on the paper store; the handle is always closed."""
    with closing(sqlite3.connect(path, timeout=10)) as conn:
        for statement in _SCHEMA:
            conn.execute(statement)
        columns = {row[1] for row in conn.execute("PRAGMA table_info(edge_overnight_paper_trades)")}
        if "entry_day_close" not in columns:
            conn.execute("ALTER TABLE edge_overnight_paper_trades ADD COLUMN entry_day_close REAL")
        # [S23-S1 2026-10-23] Displayed bid/ask at entry; the bid on the exit
        # quote and the net had the position been sold there.
        for table in ("edge_overnight_paper_trades", "edge_overnight_shadow_trades"):
            have = {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
            for column in ("entry_bid", "entry_ask", "exit_bid", "exit_bid_net"):
                if column not in have:
                    conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} REAL")
            # [ON-AUCTION] The auction's matched volume and the exit at auction capacity.
            for column, kind in (("auction_volume", "REAL"), ("capacity_exit_price", "REAL"),
                                 ("capacity_exit_net", "REAL"), ("capacity_basis", "TEXT"),
                                 # [ON-LIQUID] The net had the whole lot sold at the open: set only on rows
                                 # booked by ``paper_sale``. Older rows booked that figure as their net.
                                 ("open_exit_net", "REAL")):
                if column not in have:
                    conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {kind}")
        # [OV2 2026-11-04] The price a shadow's P&L used, its basis, and the
        # night mean that admitted it (NULL for shadows without a screen).
        have = {row[1] for row in conn.execute("PRAGMA table_info(edge_overnight_shadow_trades)")}
        for column, kind in (("pnl_entry_price", "REAL"), ("entry_basis", "TEXT"), ("night_mean", "REAL")):
            if column not in have:
                conn.execute(f"ALTER TABLE edge_overnight_shadow_trades ADD COLUMN {column} {kind}")
        notice_columns = {row[1] for row in conn.execute("PRAGMA table_info(edge_overnight_paper_notices)")}
        for column in ("next_attempt_at", "last_error"):
            if column not in notice_columns:
                conn.execute(f"ALTER TABLE edge_overnight_paper_notices ADD COLUMN {column} TEXT")
        with conn:
            yield conn


def _read_only(path: str):
    return closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True))


def _finite_positive(value) -> bool:
    try:
        return math.isfinite(float(value)) and float(value) > 0
    except (TypeError, ValueError):
        return False


def buy_charges(entry_price: float, shares: int) -> float:
    """Delivery buy-side charges (STT, stamp, exchange, SEBI, IPFT, GST).

    ``calc_penny_costs`` with a zero sell leg is the buy side plus the DP
    charge, which belongs to the sell. The full round trip is still booked
    once, at exit; this only reserves the buy part while a position is open.
    """
    from penny_risk import calc_penny_costs
    if shares < 1:
        return 0.0
    whole = float(calc_penny_costs(entry_price, 0.0, shares, is_intraday=False))
    return round(max(0.0, whole - float(settings.PENNY_CNC_DP_CHARGE)), 4)


def book_state(conn: sqlite3.Connection, bankroll: float) -> dict:
    """Equity is bankroll + realized P&L; cash also reserves each open
    position's premium and buy charges (rebuilt the same way after a restart)."""
    realized = conn.execute(
        "SELECT COALESCE(SUM(net_pnl), 0), COUNT(*), COALESCE(SUM(net_pnl > 0), 0) "
        "FROM edge_overnight_paper_trades WHERE status='CLOSED'").fetchone()
    held = conn.execute(
        "SELECT ticker, entry_price, shares FROM edge_overnight_paper_trades WHERE status='OPEN'").fetchall()
    equity = bankroll + float(realized[0])
    reserved = sum(buy_charges(price, shares) for _, price, shares in held)
    return {"equity": round(equity, 4), "realized_pnl": round(float(realized[0]), 4), "closed": int(realized[1]),
            "wins": int(realized[2]), "held": {ticker: price * shares for ticker, price, shares in held},
            "reserved_buy_charges": round(reserved, 4),
            "cash": round(equity - sum(price * shares for _, price, shares in held) - reserved, 4)}


def shadows_enabled() -> bool:
    """New entries of the OVERNIGHT_SHADOWS. Their open legs close either way (``_shadow_open``)."""
    return bool(getattr(settings, "EDGE_OVERNIGHT_SHADOWS_ENABLED", False))


def shadow_entries_enabled(shadow: "OvernightShadow") -> bool:
    """[ON-LIQUID] ON_LIQUID has its own switch. The older ones follow the shadows flag, ON_V3 also its own."""
    if shadow.name == LIQUID_SHADOW:
        return bool(settings.EDGE_OVERNIGHT_LIQUID_SHADOW_ENABLED)
    if shadow.name == "ON_V3" and not getattr(settings, "EDGE_OVERNIGHT_V3_SHADOW_ENABLED", True):
        return False
    return shadows_enabled()


def shadow_state(conn: sqlite3.Connection, variant: str, bankroll: float) -> dict:
    """A shadow's own book: the same equity/cash rule as ``book_state``."""
    realized = conn.execute("SELECT COALESCE(SUM(net_pnl), 0) FROM edge_overnight_shadow_trades "
                            "WHERE variant=? AND status='CLOSED'", (variant,)).fetchone()[0]
    held = conn.execute("SELECT ticker, entry_price, shares FROM edge_overnight_shadow_trades "
                        "WHERE variant=? AND status='OPEN'", (variant,)).fetchall()
    equity = bankroll + float(realized)
    reserved = sum(buy_charges(price, shares) for _, price, shares in held)
    return {"equity": round(equity, 4), "held": {ticker: price * shares for ticker, price, shares in held},
            "cash": round(equity - sum(price * shares for _, price, shares in held) - reserved, 4)}


def night_means(cache_path: str, tickers: list[str], today: str, opens: dict) -> dict:
    """[OV2] Shrunk mean of each ticker's last NIGHT_LOOKBACK overnight returns.

    A night is open / previous close - 1, clipped to +/-NIGHT_CLIP, from cached
    daily bars dated before ``today``; the last night ends at today's open (the
    quote's ``ohlc.open``). The mean is multiplied by n / (n + NIGHT_PRIOR), so a
    short history counts for less. Causal: nothing after today's open is read.
    A ticker with no usable night maps to None (a screen then refuses it).
    """
    out: dict = {}
    if not tickers:
        return out
    with _read_only(cache_path) as conn:
        for ticker in tickers:
            rows = conn.execute("SELECT open, close FROM ohlcv_cache WHERE ticker=? AND date < ? "
                                "ORDER BY date DESC LIMIT ?", (ticker, today, NIGHT_LOOKBACK)).fetchall()[::-1]
            mean, _n = _shrunk_night_mean(rows, opens.get(ticker))
            out[ticker] = mean
    return out


def _shrunk_night_mean(rows: list, today_open) -> tuple[Optional[float], int]:
    """(shrunk mean, nights used) from ascending (open, close) rows before today."""
    nights = [max(-NIGHT_CLIP, min(NIGHT_CLIP, float(o) / float(pc) - 1))
              for (o, _c), (_o, pc) in zip(rows[1:], rows[:-1])
              if _finite_positive(o) and _finite_positive(pc)]
    if rows and _finite_positive(today_open) and _finite_positive(rows[-1][1]):
        nights.append(max(-NIGHT_CLIP, min(NIGHT_CLIP, float(today_open) / float(rows[-1][1]) - 1)))
    nights = nights[-NIGHT_LOOKBACK:]
    if not nights:
        return None, 0
    return sum(nights) / len(nights) * len(nights) / (len(nights) + NIGHT_PRIOR), len(nights)


@dataclass(frozen=True)
class FillerPick:
    """[OV3] A plain overnight candidate (no EDGE signal): the fields ``_admit`` reads."""
    ticker: str
    night_mean: float
    near_hi20: float
    signal_subtype: str = "FILL_F3"
    adjusted_strength: float = 0.0
    shares: int = 0


def overnight_features(cache_path: str, bars_today: dict, today: str) -> dict:
    """[OV3] Causal daily features of every quoted ticker at the 15:20 decision.

    History is the cached daily bars dated before ``today`` (one read); today
    is the quote's provisional bar (open, high, low, LTP, volume so far). Per
    ticker: ``ret`` (LTP / previous close - 1), ``clv`` (LTP's place in today's
    range), ``rvol`` (today's volume / median of the prior 20 sessions'),
    ``night_mean`` and ``nights`` (``night_means``' rule), ``near_hi20`` (LTP /
    the highest high of today and the prior 19 sessions - 1). A ticker without
    20 prior sessions has no features. Volume at 15:20 is not the day's total,
    so ``rvol`` reads lower than on the final bar.
    """
    names = [t for t in bars_today if t != NIFTY_PROXY]
    if not names:
        return {}
    history: dict = {}
    with _read_only(cache_path) as conn:
        for ticker, _d, o, h, c, v in conn.execute(
                "SELECT ticker, date, open, high, close, volume FROM ohlcv_cache WHERE date < ? "
                "AND date >= date(?, '-150 days') ORDER BY ticker, date", (today, today)):
            history.setdefault(ticker, []).append((o, h, c, v))
    out = {}
    for ticker in names:
        rows = history.get(ticker, [])[-NIGHT_LOOKBACK:]
        if len(rows) < RVOL_SESSIONS or not _finite_positive(rows[-1][2]):
            continue
        o, h, l, ltp, volume = bars_today[ticker]
        prior_vol = sorted(float(r[3] or 0) for r in rows[-RVOL_SESSIONS:])
        mid = len(prior_vol) // 2
        median_vol = (prior_vol[mid - 1] + prior_vol[mid]) / 2 if len(prior_vol) % 2 == 0 else prior_vol[mid]
        mean, n = _shrunk_night_mean([(r[0], r[2]) for r in rows], o)
        highs = [float(r[1]) for r in rows[-(HI20_SESSIONS - 1):] if _finite_positive(r[1])] + [h]
        prev_close = float(rows[-1][2])
        out[ticker] = {"ret": ltp / prev_close - 1, "clv": (ltp - l) / (h - l) if h > l else 0.5,
                       "rvol": volume / median_vol if median_vol > 0 else 0.0,
                       "night_mean": mean, "nights": n, "near_hi20": ltp / max(highs) - 1,
                       "price": ltp, "prev_close": prev_close}
    return out


def filler_rule(f: dict) -> bool:
    """[OV3] The research's F3 rule (the realism refusals apply later, in ``_admit``)."""
    lo, hi = FILLER_PRICE_BAND
    return (f.get("night_mean") is not None and f["nights"] >= FILLER_MIN_NIGHTS
            and lo <= f["price"] <= hi and f["ret"] >= FILLER_MIN_RET and f["clv"] >= FILLER_MIN_CLV
            and f["rvol"] >= FILLER_MIN_RVOL and f["night_mean"] >= 0.001)


def filler_picks(features: dict, exclude: set, depth: int = FILLER_DEPTH) -> list[FillerPick]:
    """[OV3] The best-night F3 names not already ranked by the EDGE scan.

    One name per company (``CALSOFT`` / ``CALSOFT-BE``): the twin with the
    better night mean, as the admission would refuse the second anyway.
    """
    picks = [FillerPick(t, f["night_mean"], f["near_hi20"]) for t, f in features.items()
             if t not in exclude and not t.endswith(SME_SUFFIXES) and filler_rule(f)]
    picks.sort(key=lambda p: (-p.night_mean, p.ticker))
    seen, out = set(), []
    for p in picks:
        if base_symbol(p.ticker) not in seen:
            seen.add(base_symbol(p.ticker))
            out.append(p)
    return out[:depth]


def _shadow_entries(picks, fresh: dict, shadow_states: dict, *, today: str, decided: datetime,
                    late: Optional[dict], nights: Optional[dict] = None, features: Optional[dict] = None,
                    fillers: Optional[list] = None, filler_fresh: Optional[dict] = None,
                    liquid: Optional[list] = None) -> dict:
    out = {}
    for shadow in OVERNIGHT_SHADOWS:
        state = shadow_states.get(shadow.name)
        if state is None:
            continue
        slots = shadow.slots or int(settings.PENNY_EDGE_MAX_POSITIONS)
        eligible, screened = list(picks), []
        if shadow.night_min is not None:
            # [OV2] A refused pick does not use a slot; the next ranked pick may.
            eligible = []
            for pick in picks:
                mean = (nights or {}).get(pick.ticker)
                if mean is None or mean < shadow.night_min:
                    screened.append({"ticker": pick.ticker, "reason": "night_mean_below_screen",
                                     "night_mean": None if mean is None else round(mean, 6)})
                else:
                    eligible.append(pick)
        if shadow.kinds:
            kept = []
            for pick in eligible:
                if str(pick.signal_subtype).startswith(shadow.kinds):
                    kept.append(pick)
                else:
                    screened.append({"ticker": pick.ticker, "reason": "kind_not_admitted",
                                     "kind": pick.signal_subtype})
            eligible = kept
        quotes, night_of = fresh, dict(nights or {})
        if shadow.min_value is not None:
            eligible = list(liquid or [])
        if shadow.hi_first:
            # [OV3] Stable: the scan's order is kept inside each group.
            eligible.sort(key=lambda p: not _at_hi20((features or {}).get(p.ticker)))
        if shadow.filler:
            # [OV3] Fillers come after every EDGE pick, so they only take a slot
            # the EDGE picks (after the screen and the refusals) leave empty.
            taken = {p.ticker for p in picks}
            extra = [f for f in (fillers or []) if f.ticker not in taken]
            eligible = eligible + extra
            quotes = {**(filler_fresh or {}), **fresh}
            night_of.update({f.ticker: f.night_mean for f in extra})
        opened, skipped, cash = _admit(eligible, quotes, state, slots=slots, today=today, decided=decided, late=late,
                                       fill_cash_share=shadow.fill_cash_share,
                                       max_entry_cost_pct=shadow.max_entry_cost_pct)
        if shadow.night_min is not None:
            for o in opened:
                o["night_mean"] = round(night_of[o["ticker"]], 6)
        if shadow.entry_basis == "limit_ltp":
            # [ON-LIMIT] Admission is the book's (cash checked at the walked
            # price, which is never below the limit); nothing opens until a
            # later quote proves the limit filled.
            pending = [{**o, "limit_price": round(float(o["entry_ltp"]), 4), "walked_price": o["entry_price"],
                        "placed_volume": (quotes.get(o["ticker"]) or {}).get("volume")} for o in opened]
            out[shadow.name] = {"opened": [], "pending": pending, "skipped": screened + skipped,
                                "cash_after": round(state["cash"], 4)}
            continue
        out[shadow.name] = {"opened": opened, "skipped": screened + skipped, "cash_after": round(cash, 4)}
        if shadow.min_value is not None:
            out[shadow.name]["shortlist"] = [p.ticker for p in eligible]
    return out


def liquid_picks(scan: dict, bars_today: dict, equity: float, min_value: float) -> list:
    """[ON-LIQUID] Every ranked candidate of the scan, not only the top RANK_DEPTH, that traded at least
    ``min_value`` rupees today (LTP x volume of the quote the scan used), in the scan's order."""
    from penny_edge_engine import rank_and_pick
    ranked = rank_and_pick(scan["candidates"], scan["regime"], equity, max_positions=len(scan["candidates"]),
                           min_strength=float(settings.PENNY_EDGE_MIN_STRENGTH))
    return [p for p in ranked if p.ticker in bars_today
            and bars_today[p.ticker][3] * bars_today[p.ticker][4] >= min_value]


def _at_hi20(f: Optional[dict]) -> bool:
    return bool(f) and f.get("near_hi20") is not None and f["near_hi20"] > -HI20_TOLERANCE


def _shadow_open(conn: sqlite3.Connection, today: str) -> list:
    # [PENNY-ONE 2026-12-25] Not gated: switched off with legs open, they stayed open for good.
    return conn.execute("SELECT variant, trade_date, ticker, entry_price, shares FROM edge_overnight_shadow_trades "
                        "WHERE status='OPEN' AND trade_date < ?", (today,)).fetchall()


def _official_close_basis(quote: Optional[dict], first_session: bool) -> Optional[float]:
    """[OV2] The entry day's official close from the exit quote, when it is
    provably that day's (the entry session is the session right before today:
    a quote's ``ohlc.close`` is the PREVIOUS session's close)."""
    close = ((quote or {}).get("ohlc") or {}).get("close")
    return float(close) if first_session and _finite_positive(close) else None


def _price_shadows(rows: list, quotes: dict, *, today: str, auction: bool, session_before: Optional[str],
                   retry: bool, evidence: Optional[dict] = None) -> list[dict]:
    """Shadow exits priced exactly as the book's (``_price_exit``) on the same quotes.

    [OV2] A shadow with ``entry_basis="official_close"`` books its P&L from the
    entry day's official close when the exit quote proves it (see
    ``_official_close_basis``); otherwise it keeps its 15:20 fill price
    (``fill_fallback``), which is usually the dearer one.
    """
    basis_of = {s.name: s.entry_basis for s in OVERNIGHT_SHADOWS}
    closed = []
    for variant, trade_date, ticker, entry_price, shares in rows:
        first = trade_date == session_before
        price, basis = entry_price, ("limit_ltp" if basis_of.get(variant) == "limit_ltp" else "fill")
        if basis_of.get(variant) == "official_close":
            close = _official_close_basis(quotes.get(ticker), first)
            price, basis = (close, "official_close") if close is not None else (entry_price, "fill_fallback")
        item, _wait = _price_exit(quotes.get(ticker), today=today, auction=auction, trade_date=trade_date,
                                  ticker=ticker, entry_price=price, shares=shares, delayed=not first,
                                  entry_session_prior=first, retry=retry, evidence=(evidence or {}).get(ticker))
        if item is not None:
            closed.append({**item, "variant": variant, "pnl_entry_price": price, "entry_basis": basis})
    return closed


def _close_shadow_items(conn: sqlite3.Connection, today: str, closed: list[dict]) -> None:
    for c in closed:
        conn.execute(
            "UPDATE edge_overnight_shadow_trades SET status='CLOSED', exit_date=?, exit_open=?, exit_price=?, "
            "costs=?, net_pnl=?, exit_reason=?, entry_day_close=?, exit_bid=?, exit_bid_net=?, "
            "pnl_entry_price=?, entry_basis=?, auction_volume=?, capacity_exit_price=?, capacity_exit_net=?, "
            "capacity_basis=?, open_exit_net=? WHERE variant=? AND trade_date=? AND ticker=? AND status='OPEN'",
            (today, c["exit_open"], c["exit_price"], c["costs"], c["net_pnl"], c["reason"],
             c.get("entry_day_close"), c.get("exit_bid"), c.get("exit_bid_net"),
             c.get("pnl_entry_price"), c.get("entry_basis"), c.get("auction_volume"), c.get("capacity_exit_price"),
             c.get("capacity_exit_net"), c.get("capacity_basis"), c.get("open_exit_net"),
             c["variant"], c["trade_date"], c["ticker"]))


def _already_ran(conn: sqlite3.Connection, day: str, phase: str) -> Optional[dict]:
    row = conn.execute("SELECT summary FROM edge_overnight_paper_runs WHERE run_date=? AND phase=?",
                       (day, phase)).fetchone()
    return json.loads(row[0]) if row else None


def _record_run(conn: sqlite3.Connection, day: str, phase: str, summary: dict, now: datetime,
                message: Optional[str] = None) -> None:
    conn.execute("INSERT OR REPLACE INTO edge_overnight_paper_runs VALUES (?,?,?,?)",
                 (day, phase, json.dumps(summary, sort_keys=True), now.isoformat()))
    if message:
        # Over-long notices become numbered parts, each acknowledged on its
        # own row (the expiry book's splitter; Telegram refuses > 4,096).
        from expiry_paper import notice_parts
        parts = notice_parts(message)
        keys = [phase] if len(parts) == 1 else [f"{phase}:part{i:02d}of{len(parts):02d}"
                                               for i in range(1, len(parts) + 1)]
        conn.executemany("INSERT OR IGNORE INTO edge_overnight_paper_notices (run_date, phase, message, created_at) "
                         "VALUES (?,?,?,?)", [(day, key, part, now.isoformat()) for key, part in zip(keys, parts)])


def _dated_for_delivery(message: str, run_date: str, now: datetime) -> str:
    """[O15-D2 2026-10-15] A notice delivered on a later day says whose day it
    is. Oct 15 09:00 delivered Oct 14's "NO ENTRY - quotes unavailable" with
    no date, reading like that morning's result. The stored text is unchanged."""
    from datetime import date
    try:
        day = date.fromisoformat(str(run_date))
    except ValueError:
        return message
    if day >= now.astimezone(IST).date():
        return message
    return f"[{day.strftime('%a %d %b')}, delivered late] {message}"


_FLUSH_LOCKS: dict[str, asyncio.Lock] = {}
NOTICE_STEP_OVER_AFTER = 3          # unknown-cause failures before a notice may be stepped over


async def flush_notices(send: Callable[[str], Awaitable[None]], db_path: Optional[str] = None,
                        now: Optional[datetime] = None) -> int:
    """Send unsent phase summaries oldest first; ``send`` raises on failure.

    Flushes of one store are serialised (the phase jobs and the catch-up can
    overlap), so a row is never sent twice concurrently; ``sent_at`` is the
    acknowledgement time. Delivery is at-least-once across a crash or a lost
    acknowledgement.

    Failures follow ``notice_outbox``: a message the gateway rejects (422)
    is stepped over at once and retried on a backoff, so any number of bad
    notices cannot block healthy ones; a transport failure stops the round
    in order; an unknown failure keeps order for NOTICE_STEP_OVER_AFTER tries.
    Rows backing off are skipped until due. Failed rows are kept with
    ``last_error`` for inspection.
    """
    import notice_outbox

    store = overnight_db_path(db_path or settings.DB_PATH)
    async with _FLUSH_LOCKS.setdefault(store, asyncio.Lock()):
        with _store(store) as conn:
            pending = conn.execute("SELECT run_date, phase, message, attempts, next_attempt_at "
                                   "FROM edge_overnight_paper_notices WHERE sent_at IS NULL "
                                   "ORDER BY created_at, phase").fetchall()
        sent = 0
        for day, phase, message, attempts, next_attempt_at in pending:
            clock = now or datetime.now(IST)
            if not notice_outbox.is_due(next_attempt_at, clock):
                continue
            try:
                await send(_dated_for_delivery(message, day, clock))
            except Exception as exc:
                kind = notice_outbox.classify_send_failure(exc)
                go_on, retry_at = notice_outbox.after_failure(kind, attempts + 1, clock)
                logger.warning("edge_overnight_notice_failed date=%s phase=%s attempts=%d kind=%s err=%s%s",
                               day, phase, attempts + 1, kind, type(exc).__name__,
                               " stepped_over" if go_on else "")
                with _store(store) as conn:
                    conn.execute("UPDATE edge_overnight_paper_notices SET attempts = attempts + 1, "
                                 "next_attempt_at=?, last_error=? WHERE run_date=? AND phase=?",
                                 (retry_at, f"{kind}:{type(exc).__name__}", day, phase))
                if not go_on:
                    break
                continue
            acked = now or datetime.now(IST)
            with _store(store) as conn:
                conn.execute("UPDATE edge_overnight_paper_notices SET sent_at=?, attempts = attempts + 1, "
                             "next_attempt_at=NULL WHERE run_date=? AND phase=?", (acked.isoformat(), day, phase))
            sent += 1
        return sent


async def catch_up(kite, db_path: Optional[str] = None, now: Optional[datetime] = None) -> list[str]:
    """Run a phase whose receipt is missing today, inside its permitted window."""
    db_path = db_path or settings.DB_PATH
    wall_clock = now is None          # a live call decides entries on the wall clock (F1)
    now = now or datetime.now(IST)
    today, clock = now.date().isoformat(), now.time()
    with _store(overnight_db_path(db_path)) as conn:
        has_exit = _already_ran(conn, today, "EXIT") is not None
        has_entry = _already_ran(conn, today, "ENTRY") is not None
    ran = []
    if not has_exit and EXIT_START <= clock < EXIT_LATEST:
        summary = await run_overnight_exit(kite, db_path, now)
        if not summary.get("repeat"):
            ran.append("EXIT")
    elif has_exit and EXIT_START <= clock < EXIT_LATEST:
        retried = await retry_waiting_exits(kite, db_path, now)
        if retried.get("closed"):
            ran.append("EXIT_RETRY")
    if not has_entry and ENTRY_CATCHUP_START <= clock <= ENTRY_LATEST:
        summary = await run_overnight_entry(kite, db_path, now,
                                            clock=(lambda: datetime.now(IST)) if wall_clock else None)
        if not summary.get("repeat"):
            ran.append("ENTRY")
    if wall_clock and ENTRY_CATCHUP_START <= clock:
        # [ON-LIMIT] Resume resting limits a restart left without a worker;
        # after LIMIT_DEADLINE the worker expires them and records the receipt.
        worked = await work_limit_orders(kite, db_path)
        if worked.get("phase") == "LIMIT":
            ran.append("LIMIT")
    if ran:
        logger.warning("edge_overnight_catch_up date=%s phases=%s at=%s", today, ",".join(ran),
                       now.strftime("%H:%M:%S"))
    return ran


def universe_from_cache(cache_path: str) -> list[str]:
    """Tickers whose latest cached close (last 10 days of data) is near the EDGE band."""
    lo, hi = UNIVERSE_PRICE_BAND
    with _read_only(cache_path) as conn:
        latest = conn.execute("SELECT MAX(date) FROM ohlcv_cache").fetchone()[0]
        if latest is None:
            return []
        rows = conn.execute("""
            SELECT c.ticker FROM ohlcv_cache c
            JOIN (SELECT ticker, MAX(date) AS d FROM ohlcv_cache WHERE date >= date(?, '-10 days') GROUP BY ticker) m
              ON c.ticker = m.ticker AND c.date = m.d
            WHERE c.close BETWEEN ? AND ?""", (latest, lo, hi)).fetchall()
    return sorted({r[0] for r in rows} - {NIFTY_PROXY})


def proxy_history_gap(cache_path: str, today: str) -> Optional[dict]:
    """[ON-DATA 2026-12-08] ``None`` when the regime proxy's cached history
    reaches the session before ``today``, else what is missing.

    The scan's market regime reads NIFTY_PROXY history from ohlcv_cache. From
    2026-10-23 to 2026-12-08 that history stopped at 2026-10-21 and nothing
    said so; the book now names the gap in its receipt and notice.
    """
    # The newest session any cached name has before today is the expected
    # date: a holiday missing from the holiday table then raises no false alarm.
    with _read_only(cache_path) as conn:
        last = conn.execute("SELECT MAX(date) FROM ohlcv_cache WHERE ticker=? AND date < ?",
                            (NIFTY_PROXY, today)).fetchone()[0]
        expected = conn.execute("SELECT MAX(date) FROM ohlcv_cache WHERE date < ?", (today,)).fetchone()[0]
    if expected is None or (last is not None and last >= expected):
        return None
    return {"proxy": NIFTY_PROXY, "last_cached": last, "expected": expected}


def provisional_bar(quote: dict, today: str) -> Optional[tuple]:
    """Today's (open, high, low, close=LTP, volume) from a quote, or None."""
    ohlc = quote.get("ohlc") or {}
    values = (ohlc.get("open"), ohlc.get("high"), ohlc.get("low"), quote.get("last_price"))
    volume = quote.get("volume") or quote.get("volume_traded")
    if not all(_finite_positive(v) for v in values) or not _finite_positive(volume):
        return None
    stamp = str(quote.get("last_trade_time") or quote.get("timestamp") or "")
    if stamp and not stamp.startswith(today):
        return None
    o, h, l, c = (float(v) for v in values)
    if not l <= min(o, c) <= max(o, c) <= h:
        return None
    return o, h, l, c, float(volume)


def build_scan_db(cache_path: str, tickers: list[str], bars_today: dict, today: str) -> str:
    """Temporary ohlcv_cache: recent history (before today) plus today's provisional bars."""
    fd, path = tempfile.mkstemp(prefix="sentinel-edge-overnight-", suffix=".sqlite")
    os.close(fd)
    names = [*tickers, NIFTY_PROXY]
    with _read_only(cache_path) as src, closing(sqlite3.connect(path)) as dst, dst:
        dst.execute("CREATE TABLE ohlcv_cache (ticker TEXT, date TEXT, open REAL, high REAL, low REAL, "
                    "close REAL, volume REAL, PRIMARY KEY (ticker, date))")
        for name in names:
            rows = src.execute("""
                SELECT ticker, date, open, high, low, close, volume FROM ohlcv_cache
                WHERE ticker=? AND date < ? ORDER BY date DESC LIMIT ?""", (name, today, HISTORY_BARS)).fetchall()
            dst.executemany("INSERT INTO ohlcv_cache VALUES (?,?,?,?,?,?,?)", rows)
        dst.executemany("INSERT OR REPLACE INTO ohlcv_cache VALUES (?,?,?,?,?,?,?)",
                        [(t, today, *bar) for t, bar in bars_today.items()])
    return path


SYMBOL_QUOTE_CHUNK = 500           # Kite full-quote limit per request


async def _quotes(kite, tickers: list[str]) -> dict:
    tokens, missing = {}, []
    cache = getattr(kite, "instrument_cache", None) or {}
    for ticker in tickers:
        token = cache.get(ticker)
        if token is not None:
            tokens[int(token)] = ticker
        else:
            missing.append(ticker)
    out = {}
    if tokens:
        raw = await kite.get_quote(list(tokens))
        out = {tokens[int(token)]: quote for token, quote in (raw or {}).items() if int(token) in tokens}
    # [O9-O1 2026-10-09] The empty post-restart cache left the Oct 9 entry
    # with 0 of 971 names quoted. A name the cache cannot resolve is quoted
    # by its documented EXCHANGE:SYMBOL key, in chunks of the 500-key limit.
    if missing and hasattr(kite, "get_quote_by_instruments"):
        for start in range(0, len(missing), SYMBOL_QUOTE_CHUNK):
            chunk = missing[start:start + SYMBOL_QUOTE_CHUNK]
            keyed = {-(start + i + 1): f"NSE:{ticker}" for i, ticker in enumerate(chunk)}
            raw = await kite.get_quote_by_instruments(keyed)
            out.update({chunk[-key - start - 1]: quote for key, quote in (raw or {}).items()
                        if key in keyed})
    return out


def base_symbol(ticker: str) -> str:
    """One company across its series twins (``CALSOFT`` / ``CALSOFT-BE``)."""
    return ticker.split("-")[0]


def visible_asks(quote: dict) -> Optional[list[tuple[float, int]]]:
    """Valid ``(price, quantity)`` sell levels, or ``None`` when depth is absent.

    ``None`` (no depth object or no sell list) is a data gap; ``[]`` means the
    book was quoted but nobody is selling.
    """
    depth = quote.get("depth")
    sell = depth.get("sell") if isinstance(depth, dict) else None
    if not isinstance(sell, list):
        return None
    asks = []
    for level in sell:
        if not isinstance(level, dict):
            continue
        price, qty = level.get("price"), level.get("quantity")
        if _finite_positive(price) and _finite_positive(qty):
            asks.append((float(price), int(qty)))
    return sorted(asks)


def walk_asks(asks: list[tuple[float, int]], shares: int) -> tuple[int, Optional[float]]:
    """Shares the visible asks can fill (up to ``shares``) and their average price."""
    filled, cost = 0, 0.0
    for price, qty in asks:
        take = min(qty, shares - filled)
        if take <= 0:
            break
        filled += take
        cost += take * price
    return filled, (cost / filled if filled else None)


def _best_bid(quote: dict) -> Optional[float]:
    depth = quote.get("depth")
    bids = depth.get("buy") if isinstance(depth, dict) else None
    prices = [float(level["price"]) for level in bids or [] if isinstance(level, dict)
              and _finite_positive(level.get("price")) and _finite_positive(level.get("quantity"))]
    return max(prices) if prices else None


def _stamp_age(quote: dict, field: str, now: datetime) -> Optional[timedelta]:
    """Age at ``now`` of a quote timestamp field, or ``None`` when absent/unparseable."""
    raw = quote.get(field)
    if raw in (None, ""):
        return None
    try:
        stamp = raw if isinstance(raw, datetime) else datetime.fromisoformat(str(raw))
    except (TypeError, ValueError):
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=IST)
    return now - stamp


def _trade_age(quote: dict, now: datetime) -> Optional[timedelta]:
    """Age of the quote's last trade at ``now`` (trading activity)."""
    return _stamp_age(quote, "last_trade_time", now)


def snapshot_refusal(quote: dict, now: datetime) -> Optional[str]:
    """Why the quote packet itself is not current at ``now``, else ``None``."""
    age = _stamp_age(quote, "timestamp", now)
    if age is None:
        return "no_quote_timestamp"
    if age < -ENTRY_QUOTE_MAX_AHEAD:
        return "quote_time_ahead"
    if age > ENTRY_QUOTE_TTL:
        return "stale_quote_snapshot"
    return None


def price_for_cash(asks: list[tuple[float, int]], wanted: int, model_price: float,
                   cash: float) -> tuple[int, float]:
    """Largest share count up to ``wanted`` whose walked price plus buy charges
    fit ``cash``, and that price (never below ``model_price``)."""
    def priced(n: int) -> float:
        _filled, walked = walk_asks(asks, n)
        return round(max(model_price, walked or 0.0), 4)

    def fits(n: int) -> bool:
        price = priced(n)
        return price * n + buy_charges(price, n) <= cash

    shares = wanted
    while shares > 0 and not fits(shares):
        shares = min(shares - 1, int(cash // (priced(shares) * (1 + BUY_COST_BUFFER))))
    # The estimate above uses the larger order's (higher) average; grow back
    # while the next share still fits at its own walked price.
    while 0 < shares < wanted and fits(shares + 1):
        shares += 1
    return (shares, priced(shares)) if shares > 0 else (0, round(model_price, 4))


def realism_refusal(ticker: str, kind: str, quote: dict, bar: tuple, taken_bases: set) -> Optional[str]:
    """[EDGE-OVERNIGHT-REALISM 2026-10-07] Why a pick cannot be bought honestly, else ``None``.

    The live-universe replay (docs/research/edge-overnight/2026-10-07-live-universe)
    found 75% of the modeled profit came from closes locked at the day's high
    after a rise, which have no sellers and cannot be bought at the close.
    Without them, and without SME or duplicate-series picks and the weak
    ``MR_mid`` kind, the book was positive in every quarter
    (+0.62% a trade, max drawdown 13.4% from peak, Jul 2025-Oct 2026).
    """
    series = series_refusal(ticker, kind, taken_bases)
    if series is not None:
        return series
    ltp = bar[3]
    upper = quote.get("upper_circuit_limit")
    if _finite_positive(upper) and ltp >= float(upper) * (1 - 0.005):
        return "at_upper_circuit"
    asks = visible_asks(quote)
    if asks is None:
        return "no_depth"
    if not asks:
        return "no_sellers"
    return day_high_refusal(bar, (quote.get("ohlc") or {}).get("close"))


# The two parts of realism_refusal a daily bar decides on its own; the EDGE
# portfolio replay (EDGE_OVERNIGHT_RUNTIME) applies them unchanged.
def series_refusal(ticker: str, kind: str, taken_bases: set) -> Optional[str]:
    if ticker.endswith(SME_SUFFIXES):
        return "sme_series"
    if base_symbol(ticker) in taken_bases:
        return "duplicate_series"
    if kind in SKIP_KINDS:
        return f"weak_kind_{kind}"
    return None


def day_high_refusal(bar: tuple, prev_close) -> Optional[str]:
    """A close locked at the day's high after a >= 1.9% rise has no sellers."""
    _open, high, _low, ltp, _volume = bar
    if _finite_positive(prev_close) and ltp >= high * 0.999 and ltp / float(prev_close) - 1 >= 0.019:
        return "at_day_high_after_rise"
    return None


def _admit(picks, fresh: dict, state: dict, *, slots: int, today: str, decided: datetime,
           late: Optional[dict], fill_cash_share: bool = False,
           max_entry_cost_pct: Optional[float] = None) -> tuple[list, list, float]:
    """Admit ranked picks into one book: (opened, skipped, cash left).

    The book calls it with the defaults. [O21-ON] A shadow changes only its
    declared fields: ``fill_cash_share`` sizes each pick to its equal share
    of equity instead of the scan's risk plan; ``max_entry_cost_pct`` refuses
    a pick whose fill is further above LTP (it does not use a slot).
    """
    held_bases = {base_symbol(t) for t in state["held"]}
    cash, opened, skipped = state["cash"], [], []
    for pick in picks:
        if late is not None:
            skipped.append({"ticker": pick.ticker, **late})
            continue
        if len(opened) >= slots:
            break
        if pick.ticker in state["held"]:
            skipped.append({"ticker": pick.ticker, "reason": "already_held"})
            continue
        quote = fresh.get(pick.ticker) or {}
        bar = provisional_bar(quote, today)
        if bar is None:
            skipped.append({"ticker": pick.ticker, "reason": "no_fresh_quote"})
            continue
        stale = snapshot_refusal(quote, decided)
        if stale is not None:
            skipped.append({"ticker": pick.ticker, "reason": stale,
                            "quote_timestamp": str(quote.get("timestamp") or "")})
            continue
        age = _trade_age(quote, decided)
        if age is None or age > ENTRY_MAX_TRADE_AGE:
            skipped.append({"ticker": pick.ticker, "reason": "stale_last_trade",
                            "last_trade_time": str(quote.get("last_trade_time") or "")})
            continue
        refusal = realism_refusal(pick.ticker, pick.signal_subtype, quote, bar,
                                  held_bases | {base_symbol(o["ticker"]) for o in opened})
        if refusal is not None:
            skipped.append({"ticker": pick.ticker, "reason": refusal})
            continue
        ltp, volume = bar[3], bar[4]
        asks = visible_asks(quote) or []
        visible = sum(qty for _price, qty in asks)
        model_price = ltp * (1 + ENTRY_SLIPPAGE_BPS / 10000.0)
        capacity = int(MAX_PARTICIPATION * ltp * volume // model_price)
        planned = int(state["equity"] / slots // model_price) if fill_cash_share else int(pick.shares)
        wanted = min(planned, capacity, visible)
        # [O1 2026-10-06] Each admission fits premium plus its own buy charges
        # inside the cash left after earlier picks. The asks are re-walked for
        # the final share count, so price and fees match what is bought.
        # [O19-O1] Each pick may use at most an equal share of the cash still
        # free (cash / open slots), so cash a smaller pick leaves passes to the
        # later picks. Risk sizing alone let one name take half the book (Oct 19
        # KMSUGAR, 50%) and left the third pick cash-limited.
        # The quarter-of-plan dust floor is measured against the plan capped at
        # an equal share of equity, so the cap itself never refuses a pick.
        share_cash = cash / (slots - len(opened))
        plan = min(planned, int(state["equity"] / slots // model_price))
        shares, entry_price = price_for_cash(asks, wanted, model_price, share_cash)
        if shares < 1 or shares < MIN_FILL_FRACTION * plan:
            reason = ("cash" if shares < wanted
                      else "thin_asks" if visible == wanted < planned
                      else "liquidity")
            skipped.append({"ticker": pick.ticker, "reason": f"{reason}_below_quarter_of_plan",
                            "planned": planned, "capacity": capacity, "affordable": shares,
                            "visible_ask_qty": visible})
            continue
        if max_entry_cost_pct is not None and entry_price > ltp * (1 + max_entry_cost_pct):
            skipped.append({"ticker": pick.ticker, "reason": "entry_cost_above_limit",
                            "entry_cost_pct": round(entry_price / ltp - 1, 6)})
            continue
        charges = buy_charges(entry_price, shares)
        cash -= entry_price * shares + charges
        _filled, walked_avg = walk_asks(asks, shares)
        # [O12 rec 10 2026-10-12] The receipt keeps the whole visible ladder,
        # the walked average and which floor set the price, so an audit can
        # re-walk the fill instead of seeing only the best ask and a total.
        opened.append({"ticker": pick.ticker, "kind": pick.signal_subtype,
                       "strength": round(float(pick.adjusted_strength), 4), "entry_ltp": ltp,
                       "entry_price": entry_price, "shares": shares, "buy_charges": charges,
                       "planned": planned, "visible_ask_qty": visible,
                       "best_ask": asks[0][0] if asks else None, "best_bid": _best_bid(quote),
                       "ask_levels": [[price, qty] for price, qty in asks],
                       "walked_avg": round(walked_avg, 4) if walked_avg is not None else None,
                       "price_basis": ("ask_walk" if walked_avg is not None and walked_avg > model_price
                                       else "slippage_floor"),
                       "capacity": capacity,
                       "quote_ts": str(quote.get("timestamp") or quote.get("last_trade_time") or "")})
    return opened, skipped, cash


async def run_overnight_entry(kite, db_path: Optional[str] = None, now: Optional[datetime] = None,
                              clock: Optional[Callable[[], datetime]] = None) -> dict:
    """15:20 IST: score today's provisional bars and open the paper picks.

    ``now`` starts the run; ``clock`` gives the admission decision time after
    the scan and re-quote (defaults to the wall clock, or to ``now`` when only
    ``now`` is injected).
    """
    from penny_edge_live import scan_today

    db_path = db_path or settings.DB_PATH
    if clock is None:
        clock = (lambda: now) if now is not None else (lambda: datetime.now(IST))
    now = now or clock()
    today = now.date().isoformat()
    store = overnight_db_path(db_path)
    with _store(store) as conn:
        previous = _already_ran(conn, today, "ENTRY")
        if previous is not None:
            return {**previous, "repeat": True}
        state = book_state(conn, float(settings.EDGE_OVERNIGHT_PAPER_BANKROLL))
        shadow_states = {shadow.name: shadow_state(conn, shadow.name, float(settings.EDGE_OVERNIGHT_PAPER_BANKROLL))
                         for shadow in OVERNIGHT_SHADOWS if shadow_entries_enabled(shadow)}

    tickers = universe_from_cache(db_path)
    try:
        regime_gap = proxy_history_gap(db_path, today)
    except Exception as exc:                          # noqa: BLE001 - a freshness check never blocks the book
        logger.warning("edge_overnight_proxy_check_failed error=%s", type(exc).__name__)
        regime_gap = None
    if regime_gap is not None:
        logger.warning("edge_overnight_proxy_history_stale proxy=%s last=%s expected=%s",
                       regime_gap["proxy"], regime_gap["last_cached"], regime_gap["expected"])
    quotes = await _quotes(kite, [*tickers, NIFTY_PROXY])
    bars_today = {t: bar for t, q in quotes.items() if (bar := provisional_bar(q, today)) is not None}
    if tickers and len(bars_today) < ENTRY_MIN_QUOTE_COVERAGE * len(tickers):
        return _entry_data_unavailable(store, today, tickers, bars_today, now, clock())
    scan_path = build_scan_db(db_path, tickers, bars_today, today)
    try:
        # Rank deeper than the slots so a refused pick is replaced by the next
        # one (sizing is risk-based per pick, independent of the slot count).
        scan = await asyncio.to_thread(
            scan_today, bankroll=state["equity"], max_positions=RANK_DEPTH,
            min_strength=float(settings.PENNY_EDGE_MIN_STRENGTH), db_path=scan_path, as_of_date=today,
            nifty_ticker=NIFTY_PROXY)
    finally:
        os.remove(scan_path)

    # [ON-LIQUID] The shadow's own ranked list. Both shortlists are re-quoted in one request: the shadow
    # adds no wait before the book decides.
    liquid = []
    if LIQUID_SHADOW in shadow_states:
        try:
            liquid = liquid_picks(scan, bars_today, shadow_states[LIQUID_SHADOW]["equity"],
                                  next(s.min_value for s in OVERNIGHT_SHADOWS if s.name == LIQUID_SHADOW))
        except Exception as exc:                      # noqa: BLE001 - a shadow's input never blocks the book
            logger.warning("edge_overnight_liquid_inputs_failed error=%s", type(exc).__name__)
    # The scan takes minutes; price and refuse on a fresh quote of the shortlist.
    try:
        fresh = await _quotes(kite, list(dict.fromkeys(pick.ticker for pick in [*scan["positions"], *liquid])))
    except Exception as exc:                          # noqa: BLE001 - a failed refresh refuses, never stale fills
        logger.warning("edge_overnight_entry_requote_failed error=%s", type(exc).__name__)
        fresh = {}
    # [OV3] Only for an enabled shadow that orders by the 20-day high or takes
    # fillers: features from the quotes already fetched plus cached history,
    # and one re-quote of the best fillers before the decision clock is read.
    features, fillers, filler_fresh = None, [], {}
    wanted = [s for s in OVERNIGHT_SHADOWS if s.name in shadow_states and (s.hi_first or s.filler)]
    if wanted:
        try:
            features = overnight_features(db_path, bars_today, today)
            if any(s.filler for s in wanted):
                fillers = filler_picks(features, {pick.ticker for pick in scan["positions"]})
        except Exception as exc:                      # noqa: BLE001 - a shadow's input never blocks the book
            logger.warning("edge_overnight_v3_inputs_failed error=%s", type(exc).__name__)
            features, fillers = None, []
        if fillers:
            try:
                filler_fresh = await _quotes(kite, [f.ticker for f in fillers])
            except Exception as exc:                  # noqa: BLE001 - no fresh quote refuses the filler
                logger.warning("edge_overnight_v3_filler_requote_failed error=%s", type(exc).__name__)
                filler_fresh = {}
    # Decide on the clock after the scan and re-quote, not the start time.
    decided = clock()
    if decided.date().isoformat() != today or decided.time() > ENTRY_LATEST:
        fresh = {}
        late = {"reason": "past_entry_cutoff", "decided_at": decided.isoformat()}
    else:
        late = None
    slots = int(settings.PENNY_EDGE_MAX_POSITIONS)
    opened, skipped, cash = _admit(scan["positions"], fresh, state, slots=slots, today=today,
                                   decided=decided, late=late)
    nights = None
    from penny_auction_forward import enabled as auction_shadow_enabled
    if (auction_shadow_enabled() or settings.EDGE_OVERNIGHT_EXECUTION_EVIDENCE_ENABLED       # both record them
            or any(s.night_min is not None and s.name in shadow_states for s in OVERNIGHT_SHADOWS)):
        ranked = [pick.ticker for pick in scan["positions"]]
        opens = {t: ((fresh.get(t) or quotes.get(t) or {}).get("ohlc") or {}).get("open") for t in ranked}
        try:
            nights = night_means(db_path, ranked, today, opens)
        except Exception as exc:                      # noqa: BLE001 - a shadow's input never blocks the book
            logger.warning("edge_overnight_night_means_failed error=%s", type(exc).__name__)
    shadows = _shadow_entries(scan["positions"], fresh, shadow_states, today=today, decided=decided, late=late,
                              nights=nights, features=features, fillers=fillers, filler_fresh=filler_fresh,
                              liquid=liquid)

    # Optional evidence only: archive inputs already known at this decision.
    # Its failure cannot change admissions or block the existing paper book.
    try:
        from overnight_execution_evidence import capture_entry
        capture_entry(db_path, day=today, decided=decided, picks=scan["positions"],
                      quotes=fresh, nights=nights, late=late)
    except Exception as exc:
        logger.warning('overnight_shortlist_evidence_failed err=%s', type(exc).__name__)

    try:
        from penny_auction_forward import capture_overnight
        capture_overnight(db_path, day=today, decided=decided, picks=scan["positions"],
                          nights=nights, features=features, fillers=fillers, late=late)
    except Exception as exc:
        logger.warning("penny_auction_overnight_capture_failed err=%s", type(exc).__name__)

    summary = {"date": today, "phase": "ENTRY", "universe": len(tickers), "quoted": len(bars_today),
               "candidates": len(scan["candidates"]), "opened": opened, "skipped": skipped,
               "equity": state["equity"], "cash_after": round(cash, 4), "fill_contract": ENTRY_FILL_CONTRACT,
               "started_at": now.isoformat(), "decided_at": decided.isoformat()}
    if regime_gap is not None:
        summary["regime_proxy_stale"] = regime_gap
    if wanted:
        summary["v3_inputs"] = {"features": len(features or {}), "fillers": [f.ticker for f in fillers],
                                "fillers_quoted": len(filler_fresh)}
    if shadows:
        summary["shadows"] = {name: {"opened": [{"ticker": o["ticker"], "shares": o["shares"],
                                                 "entry_price": o["entry_price"]} for o in result["opened"]],
                                     "skipped": len(result["skipped"]), "cash_after": result["cash_after"],
                                     **({"shortlist": result["shortlist"],
                                         "refused": [{"ticker": s["ticker"], "reason": s["reason"]}
                                                     for s in result["skipped"]]}
                                        if "shortlist" in result else {}),
                                     **({"pending_limits": [{"ticker": o["ticker"], "shares": o["shares"],
                                                             "limit_price": o["limit_price"]}
                                                            for o in result["pending"]]}
                                        if "pending" in result else {})}
                              for name, result in shadows.items()}
    with _store(store) as conn:
        if _already_ran(conn, today, "ENTRY") is not None:      # a concurrent run won
            return {**_already_ran(conn, today, "ENTRY"), "repeat": True}
        conn.executemany(
            "INSERT INTO edge_overnight_paper_trades (trade_date, ticker, kind, strength, entry_ltp, entry_price, "
            "shares, entry_ts, status, entry_bid, entry_ask) VALUES (?,?,?,?,?,?,?,?, 'OPEN',?,?)",
            [(today, o["ticker"], o["kind"], o["strength"], o["entry_ltp"], o["entry_price"], o["shares"],
              decided.isoformat(), o.get("best_bid"), o.get("best_ask")) for o in opened])
        for name, result in shadows.items():
            conn.executemany(
                "INSERT OR IGNORE INTO edge_overnight_shadow_trades (variant, trade_date, ticker, kind, entry_ltp, "
                "entry_price, shares, entry_ts, status, entry_bid, entry_ask, night_mean) "
                "VALUES (?,?,?,?,?,?,?,?, 'OPEN',?,?,?)",
                [(name, today, o["ticker"], o["kind"], o["entry_ltp"], o["entry_price"], o["shares"],
                  decided.isoformat(), o.get("best_bid"), o.get("best_ask"), o.get("night_mean"))
                 for o in result["opened"]])
            conn.executemany(
                "INSERT OR IGNORE INTO edge_overnight_limit_orders (variant, trade_date, ticker, kind, limit_price, "
                "shares, placed_ts, placed_volume, walked_price, ref_bid, ref_ask, status) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?, 'PENDING')",
                [(name, today, o["ticker"], o["kind"], o["limit_price"], o["shares"], decided.isoformat(),
                  o.get("placed_volume"), o["walked_price"], o.get("best_bid"), o.get("best_ask"))
                 for o in result.get("pending", [])])
        _record_run(conn, today, "ENTRY", summary, decided, format_entry_telegram(summary))
    logger.info("edge_overnight_entry date=%s quoted=%d candidates=%d opened=%d",
                today, len(bars_today), len(scan["candidates"]), len(opened))
    return summary


def limit_fill(order: dict, quote: Optional[dict], now: datetime) -> Optional[str]:
    """[ON-LIMIT] Why a resting buy limit has provably filled on this quote, else ``None``.

    Only a snapshot taken after the order was placed counts.
    ``ask_at_limit``: the displayed asks at or below the limit cover the whole
    order (it could be taken at the limit). ``traded_through``: the previous
    poll (``prev_ltp``/``prev_volume``) and this one both show a last trade
    below the limit, after placement, and at least
    LIMIT_THROUGH_VOLUME_MULTIPLE x the order traded between them, i.e. while
    the price stood below our bid (which would have been ahead of those
    prints, behind an unknown queue). Whole order or nothing; the fill price
    is the limit either way.
    """
    if not quote or snapshot_refusal(quote, now) is not None:
        return None
    placed = datetime.fromisoformat(order["placed_ts"])
    snap = _stamp_age(quote, "timestamp", now)
    if snap is None or now - snap < placed:
        return None
    limit, shares = float(order["limit_price"]), int(order["shares"])
    asks = visible_asks(quote) or []
    if sum(qty for price, qty in asks if price <= limit) >= shares:
        return "ask_at_limit"
    ltp, volume = quote.get("last_price"), _quote_volume(quote)
    prev_ltp, prev_volume = order.get("prev_ltp"), order.get("prev_volume")
    traded = _stamp_age(quote, "last_trade_time", now)
    after_placement = traded is not None and (now - traded) > placed      # the last trade came after placement
    if (_finite_positive(ltp) and float(ltp) < limit and after_placement
            and _finite_positive(prev_ltp) and float(prev_ltp) < limit
            and _finite_positive(volume) and _finite_positive(prev_volume)
            and float(volume) - float(prev_volume) >= LIMIT_THROUGH_VOLUME_MULTIPLE * shares):
        return "traded_through"
    return None


def _quote_volume(quote: dict):
    return quote.get("volume") or quote.get("volume_traded")


_LIMIT_WORKERS: set = set()


async def work_limit_orders(kite, db_path: Optional[str] = None, clock: Optional[Callable[[], datetime]] = None,
                            sleep: Optional[Callable[[float], Awaitable[None]]] = None) -> dict:
    """[ON-LIMIT] Work today's resting paper limits until they fill or LIMIT_DEADLINE.

    Called after the 15:20 entry and by the catch-up (restart safe: orders
    live in the store). One worker per store in this process. A filled order
    opens its shadow position at the limit price; at the deadline the rest
    expire, and a LIMIT receipt and notice record the outcome.
    """
    db_path = db_path or settings.DB_PATH
    clock = clock or (lambda: datetime.now(IST))
    sleep = sleep or asyncio.sleep
    store = overnight_db_path(db_path)
    today = clock().date().isoformat()
    if store in _LIMIT_WORKERS:
        return {"busy": True}
    with _store(store) as conn:
        # An order left PENDING on an earlier day (process down all afternoon) never fills.
        conn.execute("UPDATE edge_overnight_limit_orders SET status='EXPIRED' "
                     "WHERE trade_date < ? AND status='PENDING'", (today,))
        if _already_ran(conn, today, "LIMIT") is not None:
            return {"repeat": True}
        if not conn.execute("SELECT 1 FROM edge_overnight_limit_orders WHERE trade_date=? AND status='PENDING'",
                            (today,)).fetchone():
            return {"pending": 0}
    _LIMIT_WORKERS.add(store)
    try:
        for poll in range(LIMIT_MAX_POLLS + 1):
            now = clock()
            with _store(store) as conn:
                rows = conn.execute(
                    "SELECT variant, ticker, kind, limit_price, shares, placed_ts, placed_volume, ref_bid, ref_ask, "
                    "last_ltp, last_volume "
                    "FROM edge_overnight_limit_orders WHERE trade_date=? AND status='PENDING'", (today,)).fetchall()
            if not rows:
                break
            if now.date().isoformat() != today or now.time() > LIMIT_DEADLINE or poll == LIMIT_MAX_POLLS:
                with _store(store) as conn:
                    conn.execute("UPDATE edge_overnight_limit_orders SET status='EXPIRED' "
                                 "WHERE trade_date=? AND status='PENDING'", (today,))
                break
            try:
                quotes = await _quotes(kite, sorted({r[1] for r in rows}))
            except Exception as exc:                  # noqa: BLE001 - an unanswered poll fills nothing
                logger.warning("edge_overnight_limit_poll_failed error=%s", type(exc).__name__)
                quotes = {}
            now = clock()
            with _store(store) as conn:
                for variant, ticker, kind, limit, shares, placed_ts, placed_volume, bid, ask, prev_ltp, prev_vol in rows:
                    quote = quotes.get(ticker) or {}
                    order = {"limit_price": limit, "shares": shares, "placed_ts": placed_ts,
                             "placed_volume": placed_volume, "prev_ltp": prev_ltp, "prev_volume": prev_vol}
                    basis = limit_fill(order, quote, now) if now.time() <= LIMIT_DEADLINE else None
                    asks = visible_asks(quote) or []
                    conn.execute(
                        "UPDATE edge_overnight_limit_orders SET polls = polls + 1, last_ltp=?, last_ask=?, "
                        "last_volume=? WHERE variant=? AND trade_date=? AND ticker=? AND status='PENDING'",
                        (quote.get("last_price"), asks[0][0] if asks else None, _quote_volume(quote),
                         variant, today, ticker))
                    if basis is None:
                        continue
                    conn.execute("UPDATE edge_overnight_limit_orders SET status='FILLED', filled_ts=?, fill_basis=? "
                                 "WHERE variant=? AND trade_date=? AND ticker=? AND status='PENDING'",
                                 (now.isoformat(), basis, variant, today, ticker))
                    conn.execute(
                        "INSERT OR IGNORE INTO edge_overnight_shadow_trades (variant, trade_date, ticker, kind, "
                        "entry_ltp, entry_price, shares, entry_ts, status, entry_bid, entry_ask, entry_basis) "
                        "VALUES (?,?,?,?,?,?,?,?, 'OPEN',?,?, 'limit_ltp')",
                        (variant, today, ticker, kind, limit, limit, shares, now.isoformat(), bid, ask))
            await sleep(LIMIT_POLL_SECONDS)
        with _store(store) as conn:
            orders = conn.execute(
                "SELECT variant, ticker, shares, limit_price, walked_price, status, fill_basis, polls "
                "FROM edge_overnight_limit_orders WHERE trade_date=?", (today,)).fetchall()
            if any(o[5] == "PENDING" for o in orders) or _already_ran(conn, today, "LIMIT") is not None:
                return {"pending": sum(o[5] == "PENDING" for o in orders)}
            summary = {"date": today, "phase": "LIMIT", "orders": [
                {"variant": v, "ticker": t, "shares": n, "limit_price": lp, "walked_price": wp, "status": st,
                 "fill_basis": fb, "polls": pl} for v, t, n, lp, wp, st, fb, pl in orders]}
            _record_run(conn, today, "LIMIT", summary, clock(), format_limit_telegram(summary))
        return summary
    finally:
        _LIMIT_WORKERS.discard(store)


def format_limit_telegram(summary: dict) -> str:
    orders = summary["orders"]
    filled = [o for o in orders if o["status"] == "FILLED"]
    saved = sum((o["walked_price"] - o["limit_price"]) * o["shares"] for o in filled if o["walked_price"])
    lines = [f"ON_LIMIT (paper) {summary['date']}: {len(filled)} of {len(orders)} buy limits at the 15:20 price "
             f"filled (Rs {saved:,.2f} below the book's fill prices)"]
    for o in orders:
        lines.append(f"  {o['ticker']} {o['shares']} @ {o['limit_price']:.2f} "
                     + (f"filled ({o['fill_basis']})" if o["status"] == "FILLED" else o["status"].lower()))
    return "\n".join(lines)


def _entry_data_unavailable(store: str, today: str, tickers: list, bars_today: dict,
                            started: datetime, decided: datetime) -> dict:
    """[O9-O1 2026-10-09] Missing input is not a valid zero-candidate day.

    Oct 9 stored "971 names, 0 quoted, 0 candidates" as a completed ENTRY, so
    the catch-up never retried. Below ENTRY_MIN_QUOTE_COVERAGE no receipt is
    written while a later catch-up slot still fits before ENTRY_LATEST; the
    last attempt records an explicit DATA_UNAVAILABLE receipt and notice.
    """
    summary = {"date": today, "phase": "ENTRY", "status": "DATA_UNAVAILABLE", "universe": len(tickers),
               "quoted": len(bars_today), "candidates": 0, "opened": [], "skipped": [],
               "fill_contract": ENTRY_FILL_CONTRACT, "started_at": started.isoformat(),
               "decided_at": decided.isoformat()}
    nxt = (decided.replace(second=0, microsecond=0)
           + timedelta(minutes=CATCHUP_EVERY_MINUTES - decided.minute % CATCHUP_EVERY_MINUTES))
    if decided.date().isoformat() == today and nxt.time() <= ENTRY_LATEST:
        logger.warning("edge_overnight_entry_data_unavailable date=%s quoted=%d universe=%d retry_at=%s",
                       today, len(bars_today), len(tickers), nxt.strftime("%H:%M"))
        return {**summary, "retry": True}
    with _store(store) as conn:
        if _already_ran(conn, today, "ENTRY") is not None:
            return {**_already_ran(conn, today, "ENTRY"), "repeat": True}
        state = book_state(conn, float(settings.EDGE_OVERNIGHT_PAPER_BANKROLL))
        summary.update(equity=state["equity"], cash_after=state["cash"])
        _record_run(conn, today, "ENTRY", summary, decided,
                    f"EDGE overnight (paper) {today}: NO ENTRY - quotes unavailable "
                    f"({len(bars_today)} of {len(tickers)} names quoted). Not a no-signal day.")
    logger.error("edge_overnight_entry_data_unavailable date=%s quoted=%d universe=%d final=true",
                 today, len(bars_today), len(tickers))
    return summary


def _auction_evidence(conn: sqlite3.Connection, today: str) -> dict:
    return {ticker: {"open_price": price, "auction_volume": volume, "reason": reason}
            for ticker, price, volume, reason in conn.execute(
                "SELECT ticker, open_price, auction_volume, reason FROM edge_overnight_auction_evidence "
                "WHERE run_date=?", (today,))}


async def record_auction_evidence(kite, db_path: Optional[str] = None, now: Optional[datetime] = None) -> dict:
    """[ON-AUCTION] 09:13 IST: the opening price and matched volume of every held name.

    Read-only quotes in the 09:12-09:15 buffer, judged by the auction-forward
    evidence rule (``penny_auction_forward.quality``: today's settled packet
    whose last trade is from the 09:10-09:12 match). A refused packet is kept
    with its reason, so the 09:17 exit says why no capacity is known.
    """
    from penny_auction_forward import quality
    db_path = db_path or settings.DB_PATH
    now = now or datetime.now(IST)
    today = now.date().isoformat()
    lo, hi = AUCTION_EVIDENCE_WINDOW
    if not lo <= now.time() < hi:
        return {"skipped": "outside_window"}
    store = overnight_db_path(db_path)
    with _store(store) as conn:
        previous = _already_ran(conn, today, "AUCTION")
        if previous is not None:
            return {**previous, "repeat": True}
        names = sorted({r[0] for r in conn.execute(
            "SELECT ticker FROM edge_overnight_paper_trades WHERE status='OPEN' AND trade_date < ?", (today,))}
                       | {r[2] for r in _shadow_open(conn, today)})
    quotes = await _quotes(kite, names) if names else {}
    rows = []
    for ticker in names:
        q = quotes.get(ticker) or {}
        why = ("no_quote" if not q else quality(q, now, trade_window=AUCTION_MATCH_TRADES,
                                                settled_since=time(9, 0)))
        ohlc = q.get("ohlc") or {}
        rows.append((today, ticker, ohlc.get("open") if _finite_positive(ohlc.get("open")) else None,
                     q.get("volume") if _finite_positive(q.get("volume")) else None,
                     str(q.get("last_trade_time") or "") or None, str(q.get("timestamp") or "") or None,
                     why, now.isoformat()))
    summary = {"date": today, "phase": "AUCTION", "names": len(names),
               "usable": sum(r[6] is None for r in rows)}
    with _store(store) as conn:
        if _already_ran(conn, today, "AUCTION") is not None:
            return {**_already_ran(conn, today, "AUCTION"), "repeat": True}
        conn.executemany("INSERT OR IGNORE INTO edge_overnight_auction_evidence VALUES (?,?,?,?,?,?,?,?)", rows)
        _record_run(conn, today, "AUCTION", summary, now)
    logger.info("edge_overnight_auction_evidence date=%s names=%d usable=%d", today, len(names), summary["usable"])
    return summary


async def run_overnight_exit(kite, db_path: Optional[str] = None, now: Optional[datetime] = None) -> dict:
    """09:17 IST: sell every earlier-session paper position (``paper_sale``)."""
    db_path = db_path or settings.DB_PATH
    now = now or datetime.now(IST)
    today = now.date().isoformat()
    store = overnight_db_path(db_path)
    with _store(store) as conn:
        previous = _already_ran(conn, today, "EXIT")
        if previous is not None:
            return {**previous, "repeat": True}
        held = conn.execute(
            "SELECT trade_date, ticker, entry_price, shares, exit_attempts FROM edge_overnight_paper_trades "
            "WHERE status='OPEN' AND trade_date < ?", (today,)).fetchall()
        shadow_held = _shadow_open(conn, today)
        evidence = _auction_evidence(conn, today)
    names = sorted({row[1] for row in held} | {row[2] for row in shadow_held})
    quotes = await _quotes(kite, names) if names else {}
    session_before = prior_session(today, db_path) if names else None

    closed, waiting = [], []
    auction = now.time() <= AUCTION_EXIT_LATEST
    for trade_date, ticker, entry_price, shares, attempts in held:
        first_session = trade_date == session_before
        item, wait = _price_exit(quotes.get(ticker), today=today, auction=auction, trade_date=trade_date,
                                 ticker=ticker, entry_price=entry_price, shares=shares,
                                 delayed=bool(attempts) or not first_session, entry_session_prior=first_session,
                                 evidence=evidence.get(ticker))
        if item is None:
            waiting.append(wait)
        else:
            closed.append(item)
    shadow_closed = _price_shadows(shadow_held, quotes, today=today, auction=auction,
                                   session_before=session_before, retry=False, evidence=evidence)

    with _store(store) as conn:
        if _already_ran(conn, today, "EXIT") is not None:
            return {**_already_ran(conn, today, "EXIT"), "repeat": True}
        _close_items(conn, today, closed)
        _close_shadow_items(conn, today, shadow_closed)
        for w in waiting:
            conn.execute("UPDATE edge_overnight_paper_trades SET exit_attempts = exit_attempts + 1 "
                         "WHERE trade_date=? AND ticker=? AND status='OPEN'", (w["trade_date"], w["ticker"]))
        summary = _exit_summary(conn, today, "EXIT", closed, waiting)
        message = format_exit_telegram(summary) if closed or waiting else None
        _record_run(conn, today, "EXIT", summary, now, message)
    logger.info("edge_overnight_exit date=%s closed=%d waiting=%d session_pnl=%.2f refusals=%s",
                today, len(closed), len(waiting), summary["session_pnl"],
                ",".join(f"{w['ticker']}:{w['reason']}" for w in waiting) or "-")
    return summary


async def retry_waiting_exits(kite, db_path: Optional[str] = None, now: Optional[datetime] = None) -> dict:
    """Retry today's still-waiting exits after the EXIT receipt (audit Oct 7 T1).

    Runs from ``catch_up`` every 5 minutes until ``EXIT_LATEST``. Only legs
    that closed get written; a leg that still has no trade keeps waiting and
    is carried to the next session after ``EXIT_LATEST``. A notice is queued
    per retry that closed something (phase ``EXIT_RETRY_HHMM``).
    """
    db_path = db_path or settings.DB_PATH
    now = now or datetime.now(IST)
    today = now.date().isoformat()
    if not (EXIT_START <= now.time() < EXIT_LATEST):
        return {"closed": [], "waiting": []}
    store = overnight_db_path(db_path)
    with _store(store) as conn:
        if _already_ran(conn, today, "EXIT") is None:
            return {"closed": [], "waiting": []}
        held = conn.execute(
            "SELECT trade_date, ticker, entry_price, shares, exit_attempts FROM edge_overnight_paper_trades "
            "WHERE status='OPEN' AND trade_date < ?", (today,)).fetchall()
        shadow_held = _shadow_open(conn, today)
        evidence = _auction_evidence(conn, today)
    if not held and not shadow_held:
        return {"closed": [], "waiting": []}
    quotes = await _quotes(kite, sorted({row[1] for row in held} | {row[2] for row in shadow_held}))
    session_before = prior_session(today, db_path)
    auction = now.time() <= AUCTION_EXIT_LATEST
    shadow_closed = _price_shadows(shadow_held, quotes, today=today, auction=auction,
                                   session_before=session_before, retry=True, evidence=evidence)
    if shadow_closed:
        with _store(store) as conn:
            _close_shadow_items(conn, today, shadow_closed)
    closed, waiting = [], []
    for trade_date, ticker, entry_price, shares, attempts in held:
        first_session = trade_date == session_before
        # exit_attempts already counts today's 09:17 refusal, so only earlier
        # sessions' refusals or a missed session make this a delayed exit.
        item, wait = _price_exit(quotes.get(ticker), today=today, auction=auction, trade_date=trade_date,
                                 ticker=ticker, entry_price=entry_price, shares=shares,
                                 delayed=not first_session, entry_session_prior=first_session, retry=True,
                                 evidence=evidence.get(ticker))
        if item is None:
            waiting.append(wait)
        else:
            closed.append(item)
    if not closed:
        return {"closed": [], "waiting": waiting}
    phase = f"EXIT_RETRY_{now.strftime('%H%M')}"
    with _store(store) as conn:
        if _already_ran(conn, today, phase) is not None:
            return {"closed": [], "waiting": waiting, "repeat": True}
        _close_items(conn, today, closed)
        summary = _exit_summary(conn, today, phase, closed, waiting)
        _record_run(conn, today, phase, summary, now, format_exit_telegram(summary))
    logger.info("edge_overnight_exit_retry date=%s closed=%d still_waiting=%d session_pnl=%.2f",
                today, len(closed), len(waiting), summary["session_pnl"])
    return summary


def _realism(rows: list, closed: list) -> dict:
    """[S23-S1] What the paper model may flatter, on the same trades.

    ``entry_spread_pct``: displayed (best ask - best bid) / LTP at entry; the
    ON_TIGHT_SPREAD arm measures fill over LTP instead. ``exit_at_bid``: the
    net had each close sold into the exit quote's best bid; ``model_minus_bid``
    is how much the modelled open-auction exit adds. ``entry_at_close``: the
    net had the same shares been bought at the entry day's close. Counter-
    factuals for measurement; rows recorded before S23-S1 lack the fields."""
    from penny_risk import calc_penny_costs
    spreads = [100 * (float(r[7]) - float(r[6])) / float(r[0]) for r in rows
               if r[0] and r[6] is not None and r[7] is not None]
    at_bid = [(float(r[4]), float(r[8])) for r in closed if r[8] is not None]
    at_close = []
    for r in closed:
        if r[9] is None or r[10] is None:
            continue
        close_px, exit_px, shares = float(r[9]), float(r[10]), int(r[2])
        alt = (exit_px - close_px) * shares - float(calc_penny_costs(close_px, exit_px, shares, is_intraday=False))
        at_close.append((float(r[4]), alt))
    return {
        "entry_spread_pct": round(sum(spreads) / len(spreads), 3) if spreads else None,
        "exit_at_bid": {"closes": len(at_bid), "net": round(sum(b for _n, b in at_bid), 2),
                        "model_minus_bid": round(sum(n - b for n, b in at_bid), 2)},
        "entry_at_close": {"closes": len(at_close), "net": round(sum(a for _n, a in at_close), 2),
                           "versus_actual": round(sum(a - n for n, a in at_close), 2)},
    }


def _book_stats(rows: list) -> dict:
    """rows: (entry_ltp, entry_price, shares, status, net_pnl, costs, entry_bid,
    entry_ask, exit_bid_net, entry_day_close, exit_price)."""
    closed = [r for r in rows if r[3] == "CLOSED" and r[4] is not None]
    nets = [float(r[4]) for r in closed]
    wins, losses = [n for n in nets if n > 0], [n for n in nets if n < 0]
    costs = [float(r[5] or 0) for r in closed]
    spreads = [float(r[1]) / float(r[0]) - 1 for r in rows if r[0]]
    values = [float(r[1]) * int(r[2]) for r in rows]
    return {"closed": len(closed), "open": sum(1 for r in rows if r[3] == "OPEN"),
            "net_pnl": round(sum(nets), 2), "wins": len(wins), "losses": len(losses),
            "profit_factor": round(sum(wins) / -sum(losses), 3) if losses else None,
            "avg_net_per_trade": round(sum(nets) / len(nets), 2) if nets else None,
            "charges": round(sum(costs), 2),
            "avg_entry_cost_pct": round(100 * sum(spreads) / len(spreads), 3) if spreads else None,
            "avg_position_value": round(sum(values) / len(values), 2) if values else None,
            "realism": _realism(rows, closed)}


POSTCLOSE_PHASES = {"CLOSE": (time(15, 31), time(15, 39)),   # after the 15:30 close, before 15:40
                    "POST": (time(16, 1), time(16, 30))}     # after the 16:00 end of the post-close session


def postclose_probe_enabled() -> bool:
    return bool(getattr(settings, "EDGE_OVERNIGHT_POSTCLOSE_PROBE_ENABLED", True))


def _probe_tickers(conn: sqlite3.Connection, today: str) -> list[str]:
    """Today's ranked picks from the ENTRY receipt: opened (book and shadows) and refused."""
    row = conn.execute("SELECT summary FROM edge_overnight_paper_runs WHERE run_date=? AND phase='ENTRY'",
                       (today,)).fetchone()
    if row is None:
        return []
    summary = json.loads(row[0])
    names = {o["ticker"] for o in summary.get("opened", [])}
    names |= {s["ticker"] for s in summary.get("skipped", []) if s.get("ticker")}
    for shadow in (summary.get("shadows") or {}).values():
        names |= {o["ticker"] for o in shadow.get("opened", [])}
    return sorted(names)


async def run_postclose_probe(kite, phase: str, db_path: Optional[str] = None,
                              now: Optional[datetime] = None) -> dict:
    """[OV2] Read-only: quote today's ranked picks once per phase and store volume and price.

    POST volume minus CLOSE volume is what traded in the post-close session at
    the official close, i.e. whether an ON_V2 order of half the book could have
    filled there. No order is placed; a missed phase is simply not measured.
    """
    db_path = db_path or settings.DB_PATH
    now = now or datetime.now(IST)
    today = now.date().isoformat()
    start, end = POSTCLOSE_PHASES[phase]
    if not start <= now.time() <= end:
        return {"date": today, "phase": phase, "status": "outside_window"}
    store = overnight_db_path(db_path)
    with _store(store) as conn:
        if conn.execute("SELECT 1 FROM edge_overnight_postclose_probe WHERE run_date=? AND phase=? LIMIT 1",
                        (today, phase)).fetchone():
            return {"date": today, "phase": phase, "repeat": True}
        tickers = _probe_tickers(conn, today)
    if not tickers:
        return {"date": today, "phase": phase, "tickers": 0}
    quotes = await _quotes(kite, tickers)
    rows = [(today, phase, t, q.get("volume") or q.get("volume_traded"), q.get("last_price"),
             str(q.get("last_trade_time") or ""), str(q.get("timestamp") or ""), now.isoformat())
            for t, q in quotes.items() if q]
    with _store(store) as conn:
        conn.executemany("INSERT OR IGNORE INTO edge_overnight_postclose_probe VALUES (?,?,?,?,?,?,?,?)", rows)
    logger.info("edge_overnight_postclose_probe date=%s phase=%s tickers=%d quoted=%d",
                today, phase, len(tickers), len(rows))
    return {"date": today, "phase": phase, "tickers": len(tickers), "quoted": len(rows)}


def postclose_probe_summary(conn: sqlite3.Connection, ticket: float) -> dict:
    """Per (date, ticker) pair with both phases: post-close quantity and value at the official close."""
    seen: dict = {}
    for day, ticker, phase, volume, price in conn.execute(
            "SELECT run_date, ticker, phase, volume, last_price FROM edge_overnight_postclose_probe"):
        seen.setdefault((day, ticker), {})[phase] = (volume, price)
    values = []
    for both in seen.values():
        if "CLOSE" not in both or "POST" not in both:
            continue
        (v0, _p0), (v1, p1) = both["CLOSE"], both["POST"]
        if v0 is None or v1 is None or not _finite_positive(p1):
            continue
        values.append(max(0.0, float(v1) - float(v0)) * float(p1))
    values.sort()
    return {"pairs": len(values), "nights": len({d for d, _t in seen}),
            "traded_share": round(sum(v > 0 for v in values) / len(values), 3) if values else None,
            "median_value": round(values[len(values) // 2], 2) if values else None,
            "ticket": round(ticket, 2),
            "covers_ticket_share": round(sum(v >= ticket for v in values) / len(values), 3) if values else None,
            "note": "post-close value = (16:03 volume - 15:32 volume) x last price; read-only quotes, no orders"}


def overnight_shadow_comparison(db_path: Optional[str] = None) -> dict:
    """[O21-ON] Each shadow against the book on the same nights (since the
    first shadow entry). Paper and research only: nothing here is a fill."""
    store = overnight_db_path(db_path or settings.DB_PATH)
    entering = [s.name for s in OVERNIGHT_SHADOWS if shadow_entries_enabled(s)]
    out = {"declared": OVERNIGHT_SHADOWS_DECLARED, "enabled": bool(entering), "entering": entering, "since": None,
           "book": None, "shadows": [], "research_only": True,
           "notes": ["Same picks, quotes and decision time at entry and the same exit quotes as the book; "
                     "each shadow has its own cash.",
                     "Declared before scoring; compare only on the nights since the first shadow entry.",
                     "[S23-S1] ON_TIGHT_SPREAD limits the fill premium over LTP, not the displayed bid-ask "
                     "spread; realism.entry_spread_pct is the displayed spread. realism.exit_at_bid and "
                     "entry_at_close are counterfactuals on the same trades, for measurement only.",
                     "[ON-LIQUID] A row with open_exit_net was booked at what the auction and the bids could take; "
                     "a row without it booked the whole lot at the open."]}
    from overnight_execution_evidence import summary as execution_evidence_summary
    out['execution_evidence'] = execution_evidence_summary(
        db_path or settings.DB_PATH, ticket=float(settings.EDGE_OVERNIGHT_PAPER_BANKROLL) / 2)
    if not os.path.exists(store):
        return out
    try:
        with _read_only(store) as conn:
            since = conn.execute("SELECT MIN(trade_date) FROM edge_overnight_shadow_trades").fetchone()[0]
            if since is None:
                return out
            wanted = ("entry_ltp", "entry_price", "shares", "status", "net_pnl", "costs", "entry_bid", "entry_ask",
                      "exit_bid_net", "entry_day_close", "exit_price")

            def cols(table):
                # A store not yet migrated by S23-S1 (read-only here) lacks the new fields.
                have = {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
                return ", ".join(c if c in have else f"NULL AS {c}" for c in wanted)

            book_cols = cols("edge_overnight_paper_trades")
            book = conn.execute(f"SELECT {book_cols} FROM edge_overnight_paper_trades "
                                "WHERE trade_date >= ?", (since,)).fetchall()
            shadow_cols = cols("edge_overnight_shadow_trades")
            shadows = {shadow.name: conn.execute(
                f"SELECT {shadow_cols} FROM edge_overnight_shadow_trades WHERE variant=? AND trade_date >= ?",
                (shadow.name, since)).fetchall() for shadow in OVERNIGHT_SHADOWS}
            # [OV2] A shadow declared later is compared with the book on its own nights.
            own = {}
            for shadow in OVERNIGHT_SHADOWS:
                first = conn.execute("SELECT MIN(trade_date) FROM edge_overnight_shadow_trades WHERE variant=?",
                                     (shadow.name,)).fetchone()[0]
                same = (conn.execute(f"SELECT {book_cols} FROM edge_overnight_paper_trades WHERE trade_date >= ?",
                                     (first,)).fetchall() if first else [])
                have = {row[1] for row in conn.execute("PRAGMA table_info(edge_overnight_shadow_trades)")}
                bases = (dict(conn.execute("SELECT COALESCE(entry_basis, 'fill'), COUNT(*) FROM "
                                           "edge_overnight_shadow_trades WHERE variant=? AND status='CLOSED' "
                                           "GROUP BY 1", (shadow.name,)).fetchall())
                         if "entry_basis" in have else {})
                own[shadow.name] = {"since": first, "book_same_nights": _book_stats(same) if first else None,
                                    "entry_basis_counts": bases}
            probe = (postclose_probe_summary(conn, float(settings.EDGE_OVERNIGHT_PAPER_BANKROLL) / 2)
                     if conn.execute("SELECT 1 FROM sqlite_master WHERE name='edge_overnight_postclose_probe'"
                                     ).fetchone() else None)
    except sqlite3.OperationalError:
        return out
    out.update(since=since, book=_book_stats(book), postclose_probe=probe, shadows=[
        {"variant": shadow.name, "rationale": shadow.rationale,
         "config": {k: v for k, v in asdict(shadow).items() if k not in ("name", "rationale")},
         **own[shadow.name], **_book_stats(shadows[shadow.name])} for shadow in OVERNIGHT_SHADOWS])
    return out


def _close_items(conn: sqlite3.Connection, today: str, closed: list[dict]) -> None:
    for c in closed:
        conn.execute(
            "UPDATE edge_overnight_paper_trades SET status='CLOSED', exit_date=?, exit_open=?, exit_price=?, "
            "costs=?, net_pnl=?, exit_reason=?, entry_day_close=?, exit_bid=?, exit_bid_net=?, auction_volume=?, "
            "capacity_exit_price=?, capacity_exit_net=?, capacity_basis=?, open_exit_net=? "
            "WHERE trade_date=? AND ticker=? AND status='OPEN'",
            (today, c["exit_open"], c["exit_price"], c["costs"], c["net_pnl"], c["reason"],
             c.get("entry_day_close"), c.get("exit_bid"), c.get("exit_bid_net"), c.get("auction_volume"),
             c.get("capacity_exit_price"), c.get("capacity_exit_net"), c.get("capacity_basis"),
             c.get("open_exit_net"), c["trade_date"], c["ticker"]))


def _exit_summary(conn: sqlite3.Connection, today: str, phase: str, closed: list, waiting: list) -> dict:
    state = book_state(conn, float(settings.EDGE_OVERNIGHT_PAPER_BANKROLL))
    return {"date": today, "phase": phase, "closed": closed, "waiting": waiting,
            "session_pnl": round(sum(c["net_pnl"] for c in closed), 4), "book": {
                k: state[k] for k in ("equity", "realized_pnl", "closed", "wins")}}


def format_entry_telegram(summary: dict) -> str:
    lines = [f"EDGE overnight (paper) {summary['date']}: bought {len(summary['opened'])} "
             f"of {summary['candidates']} candidates, equity Rs {summary['equity']:,.0f}"]
    for o in summary["opened"]:
        lines.append(f"  {o['ticker']} [{o['kind']}] {o['shares']} @ {o['entry_price']:.2f}")
    gap = summary.get("regime_proxy_stale")
    if gap:
        lines.append(f"  WARNING: {gap['proxy']} daily history ends {gap['last_cached'] or 'nowhere'} "
                     f"(expected {gap['expected']}): the market regime is read on stale prices")
    return "\n".join(lines)


def format_exit_telegram(summary: dict) -> str:
    book = summary["book"]
    lines = [f"EDGE overnight (paper) {summary['date']}: sold {len(summary['closed'])}, "
             f"session Rs {summary['session_pnl']:+,.2f}; book Rs {book['realized_pnl']:+,.2f} "
             f"over {book['closed']} trades, equity Rs {book['equity']:,.0f}"]
    for c in summary["closed"]:
        line = f"  {c['ticker']} @ {c['exit_price']:.2f} net Rs {c['net_pnl']:+,.2f}"
        if c["reason"] != "NEXT_OPEN":
            line += f" [{c['reason']}]"
        if "overnight_rs" in c:
            line += (f" (15:20 entry vs close Rs {c['entry_vs_close_rs']:+,.2f}, "
                     f"overnight close->open Rs {c['overnight_rs']:+,.2f}")
            line += f", open->sale Rs {c['after_open_rs']:+,.2f})"
        lines.append(line)
    if summary["closed"]:
        whole = sum(c["capacity_basis"] == "auction" for c in summary["closed"])
        lines.append(f"  {whole} of {len(summary['closed'])} fully sold in the opening auction"
                     + ("" if whole == len(summary["closed"]) else ", the rest to the buyers after it"))
        if any(c["capacity_basis"].startswith("bids:") for c in summary["closed"]):
            lines.append("  WARNING: the 09:13 auction reading is missing for some of these")
    if summary["waiting"]:
        lines.append("  still held, retried until 15:20: " + ", ".join(
            f"{w['ticker']} ({'too few buyers' if w['reason'] == 'bid_depth_short' else w['reason']})"
            for w in summary["waiting"]))
    return "\n".join(lines)
