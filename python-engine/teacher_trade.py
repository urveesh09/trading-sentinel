"""Teacher Execution trade rules: the owner's buy, stop and exit rules (18 Dec 2026).

Pure and deterministic: quotes in, actions out. No broker, no I/O, no clock.
Paper trading (phase 3) and real orders (phase 4) both drive this one object,
so the rules are written and tested once. Prices are Decimal points of premium.

Owner rules
  * One entry and one exit per call: no averaging, no partial exit, no re-entry,
    and no second trade on an option that is already being traded.
  * Size: TE_LOTS lots (default 1).
  * Buy only between the called price and TE_ENTRY_ABOVE (5) above it, never lower.
    Above that the call is ignored at once (a wrong message, or the move is gone);
    below it, wait for the price to rise into the band.
  * Stop: the teacher's SL, raised by 5 when entry - SL is more than 20, and by 10
    when it is 30 or more ("entry" is our own buy price).
  * Profit lock: once the price has gained TE_LOCK_ARM (3 points), the stop moves to
    entry + TE_LOCK_KEEP (1 point), so the trade cannot become a loss. Each is
    points ("3") or a share of the way from entry to the first target ("66%").
  * Each target reached moves the stop up to that target - TE_TARGET_LOCK (3).
    After the first target the stop also trails the peak by TE_TRAIL (5 points):
    when the price peaks and falls back, it sells. The stop never moves down.
  * TE_ENTRY_CUTOFF (15:00) and TE_EARLY_STOP (14:30 on the option's own expiry)
    close entries only. Open positions keep their normal exits and protection.
    TE_SQUARE_OFF (15:15) is the separate intraday safety exit.
  * Daily loss limit TE_MAX_DAY_LOSS (Rs 5,000 net): once reached, no new trades
    that day and waiting entries are cancelled; open trades keep their stops.
  * The teacher's own exit / cancel for a call (teacher_exit): the runner asks the
    owner and acts on the answer, or after the timeout; this object only executes.

Strategy (TE_STRATEGY, 19 Dec 2026): "gsafe_smarter" (the default when the trader reads .env)
replaces the band, lock, target and trail rules above with the owner's chosen research rules
(docs/teacher-execution/RESEARCH.md, Round 6):
  * Entry (CH): a price above the band is not ignored. If the ask is at most halfway from the top
    of the called range to T1 (and at least TE_MIN_ROOM below T1), buy up to there; higher, keep
    waiting (the usual entry window, stop and cutoffs still apply).
  * Exit (C): D = T1 - our fill. Once the best bid has gained 80% of D, the stop trails the best
    bid's peak by 10% of D, never below the floor fill + max(2, costs per unit + one tick). If the
    bid has fallen a full D below the fill while the open interest of the five strikes around this
    one turns against the trade (3-minute put/call ratio), sell (oi_exit). The adjusted teacher
    stop stays the hard stop; no stop ever moves down.
  * Size and the day's give-back rule are applied by the trader (second lot on favourable OI,
    none right after a loss; after the day gives back half of a gain of TE_GIVEBACK_ARM or more,
    each new call is bought only if OI favours it). The book keeps the facts they need.
"pinnacle_g" adds the index entry filter, two exceptions and the selective one-lot
cap to gsafe_smarter. See teacher_oi.py for the exact decision.
TE_T1_LOCK (22 Dec 2026; on unless set to off for pinnacle_g_stretch3, NIFTY options only) changes that trail:
from 80% of D it is at least 1.50 wide; once the best bid reaches T1 the stop stays at or above
T1 less that width and follows the best bid by half of D, so the trade can run towards T2. The
old trail is still followed on the side (old_exit) for the day's report; it never trades.
"pinnacle_g_stretch3_sensex_guardian" (23 Dec 2026) is pinnacle_g_stretch3 with two more exits, on
SENSEX options only and before the 80% protection starts:
  * once the best bid has gained 20 points, the stop holds half of that gain (never below the floor
    above costs), as long as the price is still above that level; it only moves up;
  * the open interest exit needs the bid 12 points below the fill, or D below it when D is smaller.
  * at most one lot (TE_SENSEX_LOTS, 24 Dec 2026);
  * from 28 Dec 2026 on paper only (TE_SENSEX_PAPER): no real order, the evening check trades it on paper.
TE_LOSS_TWO (24 Dec 2026; on by default with pinnacle_g_stretch3_sensex_guardian, off with the others): right after a
loss two lots, never three, when OI favours the call, the index is not weak and it moved the option's way over the last
minute and the last three (teacher_oi.IndexHistory.with_us). Otherwise one lot, as before.
TE_NIFTY_ROOM (23 Dec 2026; NIFTY options only) is a roomier lock: off, watch or on. "on" is the default of
pinnacle_g_stretch3_sensex_guardian: it trades in place of TE_T1_LOCK, which is followed beside each trade for the
day's report (teacher_room.py). "watch" is the other way round: TE_T1_LOCK trades. It starts at the same 80% of D
(TE_NIFTY_LOCK_AT, below), then:
  * before T1 the stop follows the best bid by 2 points (D under 10), 4 (D 10 to 20) or the larger of 4 and 10% of D;
  * from T1 it holds at least fill + 75% of D and follows by 14 times the option's normal 5-second movement
    (never closer than the trail above; 1% of the fill stands in for the movement when it is not known yet);
  * from T2 it also holds the middle between T1 and T2.
TE_CLOSE_T1_LOCK (30 Dec 2026; on by default with start_ii and start_iii, only while TE_NIFTY_ROOM is on) is for NIFTY
buys whose T1 is less than close_t1 (7) points above our price: from T1 until the best bid has gained close_t1_until (20)
points, the stop follows the best bid by at most D. From there on it is the roomier lock again, so a big run keeps its
room; what was reached stays, no stop moves down. The roomier lock is followed beside those trades for the report.
TE_OTHER_DAYS_LOCK (30 Dec 2026; on by default with start_ii and start_iii, only while TE_NIFTY_ROOM is on) is for NIFTY
buys on days that are not the option's own expiry day. Once T1 is reached the stop holds more than 75% of D:
  * T1 less than keep_t1 (7) points above our price: T1 itself;
  * otherwise, bought before early_buy (10:00): keep_early (85%) of D.
The rest of the lock, its room included, stays as it is, and so does every trade on an expiry day.
TE_NIFTY_LOCK_AT (31 Dec 2026; 0.7 with start_ii and start_iii, 0.8 with the others) is the share of D the best bid must
have gained before the profit lock of a NIFTY trade starts. The lock itself is unchanged, and so is every SENSEX trade.
TE_WALLET_PART (31 Dec 2026; 2/3 with start_ii and start_iii, off with the others) is the most of the wallet one trade may
use, NIFTY or SENSEX: fewer lots until it fits, and no buy when one lot alone is more. The wallet is the free cash plus what
the other open trades cost.
"start_ii" (27 Dec 2026, the owner calls it Start_II) is pinnacle_g_stretch3_sensex_guardian (Start_I) with three
changes on NIFTY calls, and with its own rules for SENSEX (TE_SENSEX_SECOND, below):
  * no open interest exit: a trade ends by its stop, its lock, 15:15 or the teacher's word;
  * a buy needs 5 points of room to T1 and to the teacher's stop (Start_I: TE_MIN_ROOM, 2);
  * two lots, whatever open interest says and also after a loss; one when T1 is less than nifty_close (8%) above the
    price we pay (29 Dec 2026, only with TE_NIFTY_NEAR=on), and when the money or the offers do not cover
    two (TE_SECOND_LOT=off: always one). The two entry filters of Start_I stay (index ran without OI; after a
    given-back day OI must favour the call).
"start_iii" (28 Dec 2026, the owner's "1-or-3 lots", Start_III) is start_ii with another number of lots on NIFTY calls:
  * one lot when T1 is near, as Start_II, with no switch;
  * else three lots, when the first stops of all open NIFTY and SENSEX trades and of this one still leave the day above
    its loss limit (today's profits are not counted); else two. Fewer when the money or the offers do not cover them.
TE_SENSEX_SECOND (29 Dec 2026; on by default with start_ii and start_iii, SENSEX options only), the SENSEX rules for
real money from 30 Dec 2026 (SENSEX_REAL_FROM), only for an option that expires on the day of the call
(SENSEX_EXPIRY_ONLY_FROM; the others are on paper). TE_SENSEX_PAPER=on: always on paper, off: always real:
  * the second chance: touching the first stop does not sell. From then on the trade is sold at the first of: the
    emergency stop (twice the teacher's distance below the buy); back at the buy plus costs; 60 minutes after the
    touch. The stop of the trade, and Zerodha's stop order, is the emergency stop from the start; the first is watched;
  * up to three lots, whatever open interest says; fewer when the day's limit with every open trade at its stop, the
    money or the offers do not cover them; no stop stands lower than that limit allows;
  * on the option's own expiry day the profit lock starts later: at 1.7 of the way to T1, or from 30 points of gain
    holding 70% of it; there the emergency stop is 1.5 times the distance and the wait 40 minutes.
TE_SENSEX_STEPS (30 Dec 2026; on by default with TE_SENSEX_SECOND) changes the calls on the option's own expiry day once
more (EXPIRY_STEPS; off brings the rules above back). The price about to be paid decides which of two kinds a call is:
  * near, T1 at most 20% above the price: up to three lots (TE_SENSEX_FIVE: five), only the first stop and no second chance. From 25 points of
    gain the stop holds 20% of the best gain, from 50 half of it, from 100 80%, never below the buy plus costs. One lot
    only after more than three SENSEX calls of the teacher that day with the first stop more than 28 points away. Once
    the bid was 30 points under the buy, the trade is sold as soon as it is back at the buy price;
  * far, all others: one lot, with the second chance and the later profit lock of the expiry day;
  * no open interest exit on either;
  * these trades have a loss limit of their own, Rs 3,500 a day with the open ones at their stops, inside TE_MAX_DAY_LOSS.
TE_SENSEX_FIVE (30 Dec 2026; on by default with TE_SENSEX_STEPS) adds lots to the near calls (MORE_LOTS; off: three at most):
  * five lots, else four, when the trade loses at most Rs 2,700 at its first stop and the SENSEX result already made that day
    covers what the lots above three can lose more. Otherwise three, as before;
  * from 25 points of gain the lots above three have a stop of their own, 8 points behind the best bid and never below the buy
    plus costs. At it, or once the price jumped below it, they are sold at once and the other three go on by the steps.
"classic" keeps the rules above unchanged.

Recommendations built in (each a setting)
  * Never buy within TE_MIN_ROOM (2) of the stop or of the first target.
  * Give up the entry if the price falls to the teacher's SL first, or after
    TE_ENTRY_WAIT_MIN minutes.
  * Optional, off by default (TE_PRE_TRAIL_ARM): before the first target, once the
    price is that far towards it, trail the peak by TE_PRE_TRAIL (3) so a near-miss
    keeps most of its gain. To be compared side by side on paper.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta, timezone
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal, InvalidOperation
from fractions import Fraction
from typing import Callable, Optional

IST = timezone(timedelta(hours=5, minutes=30))
CLASSIC, GSAFE_SMARTER = "classic", "gsafe_smarter"
PINNACLE_G = "pinnacle_g"
PINNACLE_G_STRETCH3 = "pinnacle_g_stretch3"
SENSEX_GUARDIAN = "pinnacle_g_stretch3_sensex_guardian"
START_II = "start_ii"
START_III = "start_iii"
GUARDIANS = (SENSEX_GUARDIAN, START_II, START_III)     # Start_I, II and III: the same but for the nifty_* rules
STRETCH3 = (PINNACLE_G_STRETCH3, *GUARDIANS)           # everything Stretch 3 does applies to all
STRATEGIES = (CLASSIC, GSAFE_SMARTER, PINNACLE_G, *STRETCH3)
MAX_LOTS = 10          # a typo guard on TE_LOTS ("10" for "1"), not a sizing rule

WAITING, BUYING, OPEN, SELLING, CLOSED, CANCELLED = (
    "WAITING", "BUYING", "OPEN", "SELLING", "CLOSED", "CANCELLED")
ACTIVE = frozenset({WAITING, BUYING, OPEN, SELLING})

BUY, SET_STOP, MOVE_STOP, SELL, CANCEL = "BUY", "SET_STOP", "MOVE_STOP", "SELL", "CANCEL"
TOUCHED = "TOUCHED"    # TE_SENSEX_SECOND: the first stop was touched (TE_SENSEX_STEPS: it fell far, FELL); no order, only
FELL = "fell_far"      # ... to be saved and told
SELL_PART = "SELL_PART"    # TE_SENSEX_FIVE: only the lots above the usual three are sold; the trade stays OPEN


def _d(value) -> Decimal:
    try:
        out = value if isinstance(value, Decimal) else Decimal(str(value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"not a number: {value!r}") from exc
    if not out.is_finite():
        raise ValueError(f"not a number: {value!r}")
    return out


def to_tick(price: Decimal, tick: Decimal, *, up: bool = False) -> Decimal:
    """Round onto the exchange tick: down by default (stops, buy limits), up for floors."""
    steps = (price / tick).to_integral_value(ROUND_CEILING if up else ROUND_FLOOR)
    return (steps * tick).quantize(tick)


@dataclass(frozen=True)
class Amount:
    """Points ("10") or a percentage of the entry-to-first-target distance ("66%")."""
    value: Decimal
    percent: bool = False

    @classmethod
    def parse(cls, text) -> "Amount":
        raw = str(text).strip()
        percent = raw.endswith("%")
        value = _d(raw[:-1] if percent else raw)
        if value < 0 or (percent and value > 100):
            raise ValueError(f"amount out of range: {raw!r}")
        return cls(value, percent)

    def of(self, distance: Decimal) -> Decimal:
        return distance * self.value / 100 if self.percent else self.value

    def __str__(self) -> str:
        return f"{self.value}%" if self.percent else f"{self.value} pts"


def _onoff(text) -> bool:
    raw = str(text).strip().lower()
    if raw in ("1", "on", "yes", "true"):
        return True
    if raw in ("0", "off", "no", "false"):
        return False
    raise ValueError(f"expected on or off, got {text!r}")


def _part(text) -> Optional[Fraction]:
    """A share like 2/3 or 0.5; off: none."""
    raw = str(text).strip().lower()
    if raw in ("off", "none"):
        return None
    try:
        return Fraction(raw)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"expected a share like 2/3, or off, got {text!r}") from exc


def _hhmm(text: str) -> time:
    hh, mm = str(text).strip().split(":")
    return time(int(hh), int(mm))


# The owner's own terms for one single day (24 Dec 2026: "just for today"); every other day keeps the rules as they are.
SPECIAL_DAYS = {
    date(2026, 12, 24): {"max_day_loss": Decimal(6000), "outside_net": Decimal(1900), "hard_day_loss": True, "early_steps": True},
}

# From this day SENSEX calls get no real order with the guardian strategy (the owner's choice of 24 Dec 2026; TE_SENSEX_PAPER).
SENSEX_PAPER_FROM = date(2026, 12, 28)
# ... and from this day it does again with start_ii and start_iii, by the rules of TE_SENSEX_SECOND (the owner's choice of 29 Dec 2026).
SENSEX_REAL_FROM = date(2026, 12, 30)
# ... from this day only for an option that expires that day, on paper on all others (the owner's choice of 29 Dec 2026, night).
SENSEX_EXPIRY_ONLY_FROM = date(2026, 12, 30)
SENSEX_NAME = "Start_I_Sensex_Expiry"         # what the owner calls these SENSEX rules (NIFTY beside them: Start_II)


@dataclass(frozen=True)
class SecondChance:
    """TE_SENSEX_SECOND: what a SENSEX trade does between the buy and its profit lock."""
    far: Decimal                               # emergency stop, times the teacher's distance below the buy
    wait: timedelta                            # sold this long after the first stop was touched
    lock_at: Decimal                           # the usual lock starts at this share of D
    guard_arm: Decimal                         # the guardian at this many points of gain ...
    guard_keep: Decimal                        # ... and holds this share of it

    def __post_init__(self):
        if self.far <= 1 or self.wait <= timedelta(0) or self.lock_at <= 0 or self.guard_arm <= 0 \
                or not 0 < self.guard_keep < 1:
            raise ValueError("bad SENSEX second chance settings")


USUAL_SECOND = SecondChance(Decimal(2), timedelta(minutes=60), Decimal("0.8"), Decimal(20), Decimal("0.5"))
EXPIRY_SECOND = SecondChance(Decimal("1.5"), timedelta(minutes=40), Decimal("1.7"), Decimal(30), Decimal("0.7"))


@dataclass(frozen=True)
class ExpirySteps:
    """TE_SENSEX_STEPS: how a SENSEX call is traded on its option's own expiry day."""
    near: Decimal                              # T1 at most this share above the price paid: a near call, else a far one
    steps: tuple                               # near: (points of gain, share of the best gain held from there), rising
    near_lots: int                             # at most
    far_lots: int                              # ... also of a near call that is late and has its stop far away:
    late_after: int                            # ... more SENSEX calls than this before it that day
    far_stop: Decimal                          # ... and the first stop more points than this below the price
    fell: Decimal                              # near: once the bid was this many points down, it is sold back at the buy
    day_limit: Decimal                         # rupees, net of costs: the loss limit of these trades alone

    def __post_init__(self):
        rising = all(a[0] < b[0] and a[1] < b[1] for a, b in zip(self.steps, self.steps[1:]))
        if not 0 < self.near < 1 or not self.steps or not rising or self.steps[0][0] <= 0 or self.steps[0][1] <= 0 \
                or self.steps[-1][1] >= 1 or min(self.near_lots, self.far_lots) < 1 or self.late_after < 0 \
                or min(self.far_stop, self.fell, self.day_limit) <= 0:
            raise ValueError("bad SENSEX expiry step settings")


EXPIRY_STEPS = ExpirySteps(Decimal("0.20"), ((Decimal(25), Decimal("0.2")), (Decimal(50), Decimal("0.5")),
                                             (Decimal(100), Decimal("0.8"))), 3, 1, 3, Decimal(28), Decimal(30), Decimal(3500))


@dataclass(frozen=True)
class MoreLots:
    """TE_SENSEX_FIVE: lots above EXPIRY_STEPS.near_lots for a near call, and how those are sold."""
    most: int                                  # lots
    risk: Decimal                              # rupees: the most the whole trade may lose at its first stop with them
    fees: Decimal                              # ... with this much for costs, a lot
    arm: Decimal                               # from this many points of gain (best bid) they have a stop of their own ...
    behind: Decimal                            # ... this many points behind the best bid

    def __post_init__(self):
        if self.most < 1 or min(self.risk, self.arm, self.behind) <= 0 or self.fees < 0 or self.behind >= self.arm:
            raise ValueError("bad settings of the lots above three")

    def lots(self, fall: Decimal, lot: int, usual: int, earned: Decimal) -> int:
        """How many lots to buy instead of the usual ones. fall: points from the price down to the first stop; lot: units in
        a lot; earned: what these trades have already made today, in rupees."""
        def lose(n):
            return (fall * lot + self.fees) * n
        for n in range(self.most, usual, -1):
            if lose(n) <= self.risk and earned >= lose(n) - lose(usual):
                return n
        return usual


MORE_LOTS = MoreLots(5, Decimal(2700), Decimal(15), Decimal(25), Decimal(8))


@dataclass(frozen=True)
class TradeRules:
    strategy: str = CLASSIC                    # TradeRules.from_env defaults to GSAFE_SMARTER
    second_lot: bool = True                    # gsafe_smarter: a second lot when OI favours the call
    giveback_arm: Decimal = Decimal(1500)      # gsafe_smarter: the day's best booked result that arms ...
    giveback_keep: Decimal = Decimal("0.5")    # ... the OI check once the day falls to this share of it
    protect_at: Decimal = Decimal("0.8")       # gsafe_smarter: share of D gained that starts the trail
    nifty_protect_at: Decimal = Decimal("0.8")  # ... the same for NIFTY (TE_NIFTY_LOCK_AT)
    protect_trail: Decimal = Decimal("0.10")   # ... trail distance, share of D
    t1_lock: bool = False                      # NIFTY: wider trail, held near T1 once reached (TE_T1_LOCK)
    t1_lock_min: Decimal = Decimal("1.5")      # ... its smallest trail distance
    t1_lock_trail: Decimal = Decimal("0.5")    # ... trail distance after T1, share of D
    nifty_room: str = "off"                    # NIFTY: the roomier lock, "off", "watch" or "on" (TE_NIFTY_ROOM)
    room_gaps: tuple = (Decimal(2), Decimal(4))      # ... before T1: points when D is under 10, and up to 20
    room_d: tuple = (Decimal(10), Decimal(20))       # ... those borders of D
    room_hold: Decimal = Decimal("0.75")       # ... share of D held once T1 is reached
    room_moves: Decimal = Decimal(14)          # ... trail after T1, in normal 5-second movements
    close_t1: Optional[Decimal] = None         # ... T1 less than this many points above our price: after T1 the trail is
    close_t1_until: Decimal = Decimal(20)      # ... at most D, until this many points are gained (TE_CLOSE_T1_LOCK)
    keep_t1: Optional[Decimal] = None          # ... not on expiry day, T1 less than this many points above our price: the
    keep_early: Decimal = Decimal("0.85")      # ... stop holds T1 once it is reached; else this share of D when bought
    early_buy: time = time(10)                 # ... before this time (TE_OTHER_DAYS_LOCK)
    floor_min: Decimal = Decimal(2)            # ... the trail never goes below fill + max(this, costs + tick)
    oi_exit_at: Decimal = Decimal(1)           # ... the OI exit needs the bid this many D below the fill
    guard_arm: Decimal = Decimal(20)           # SENSEX guardian: points gained (best bid) that start the lock
    guard_keep: Decimal = Decimal("0.5")       # ... share of the best gain the stop then holds
    guard_oi_exit: Decimal = Decimal(12)       # ... the OI exit needs at most this many points below the fill
    lots: int = 1
    entry_above: Decimal = Decimal(5)
    min_room: Decimal = Decimal(2)
    stop_gap_small: Decimal = Decimal(20)     # entry - SL more than this: SL + stop_bump_small
    stop_bump_small: Decimal = Decimal(5)
    stop_gap_large: Decimal = Decimal(30)     # entry - SL this or more: SL + stop_bump_large
    stop_bump_large: Decimal = Decimal(10)
    target_lock: Decimal = Decimal(3)
    lock_arm: Amount = Amount(Decimal(3))
    lock_keep: Amount = Amount(Decimal(1))
    trail: Amount = Amount(Decimal(5))         # after the first target; "%" = share of the peak price
    pre_trail_arm: Optional[Amount] = None     # off; e.g. "50%" of the way to the first target
    pre_trail: Amount = Amount(Decimal(3))
    entry_wait: timedelta = timedelta(minutes=60)
    entry_cutoff: time = time(15, 0)
    square_off: time = time(15, 15)
    early_stop: time = time(14, 30)            # on the option's own expiry day
    max_open: int = 2
    wallet_part: Optional[Fraction] = None     # the most of the wallet one trade may use (TE_WALLET_PART); None: any
    max_day_loss: Decimal = Decimal(5000)      # rupees, net of costs
    hard_day_loss: bool = False                # the limit counts open trades too: no first stop risks more than is left
    outside_net: Decimal = Decimal(0)          # the owner's own trades of that day, counted in the limit (rounded down)
    sensex_lots: Optional[int] = None          # most lots of a SENSEX call (TE_SENSEX_LOTS); None: as any other call
    sensex_second: bool = False                # SENSEX by the rules of the second chance (TE_SENSEX_SECOND)
    sensex_steps: bool = False                 # ... and on the option's expiry day by EXPIRY_STEPS (TE_SENSEX_STEPS)
    sensex_five: bool = False                  # ... there with four or five lots when the day pays for them (TE_SENSEX_FIVE)
    sensex_paper: bool = False                 # SENSEX is traded on paper only (TE_SENSEX_PAPER) ...
    sensex_real_from: Optional[date] = None    # ... until this day
    sensex_expiry_from: Optional[date] = None  # ... and from this day real only when the option expires that day
    paper_only: tuple = ()                     # ... the indices without real orders on this day (set by for_day)
    expiry_only: tuple = ()                    # ... those with real orders only for options that expire on this day
    paper_side: bool = False                   # ... the evening's paper run: only those indices, nothing else
    loss_two: bool = False                     # 2 lots right after a loss when OI and the index favour the call (TE_LOSS_TWO)
    nifty_two: bool = False                    # start_ii: two lots of a NIFTY call, whatever OI says
    nifty_min_room: Optional[Decimal] = None   # start_ii: min_room of NIFTY calls; None: as any other call
    nifty_oi_exit: bool = True                 # start_ii: False, no open interest exit on NIFTY
    nifty_close: Optional[Decimal] = None      # start_ii and _iii: 1 NIFTY lot when T1 is less than this share above the price
    nifty_three: bool = False                  # start_iii: ... and else three lots instead of two
    early_steps: bool = False                  # NIFTY: profit steps before the profit lock starts
    step_floor_at: Decimal = Decimal("0.3")    # ... share of D gained that lifts the stop to the floor above costs
    step_from: Decimal = Decimal("0.5")        # ... and that starts the steps of 10% of D, held two steps behind
    tick: Decimal = Decimal("0.05")

    def __post_init__(self):
        if not 1 <= self.lots <= MAX_LOTS:
            raise ValueError(f"TE_LOTS must be 1..{MAX_LOTS}, got {self.lots}")
        if self.max_open < 1:
            raise ValueError("TE_MAX_OPEN must be at least 1")
        if min(self.entry_above, self.min_room, self.target_lock) < 0:
            raise ValueError("entry tolerance, room and target lock must not be negative")
        if self.trail.value <= 0 or self.pre_trail.value <= 0:
            raise ValueError("TE_TRAIL and TE_PRE_TRAIL must be positive")
        if self.early_stop >= self.square_off:
            raise ValueError("TE_EARLY_STOP must be before TE_SQUARE_OFF")
        if self.max_day_loss <= 0:
            raise ValueError("TE_MAX_DAY_LOSS must be positive")
        if self.stop_gap_large < self.stop_gap_small or self.stop_bump_large < self.stop_bump_small:
            raise ValueError("the large stop gap and bump must not be below the small ones")
        if self.lock_arm.percent == self.lock_keep.percent and self.lock_keep.value >= self.lock_arm.value:
            raise ValueError("TE_LOCK_KEEP must be below TE_LOCK_ARM")
        if self.square_off <= self.entry_cutoff:
            raise ValueError("TE_SQUARE_OFF must be after TE_ENTRY_CUTOFF")
        if self.tick <= 0:
            raise ValueError("tick must be positive")
        if self.pinnacle and self.lots != 1:
            raise ValueError(f"{self.strategy} requires TE_LOTS=1 (additional lots are conditional)")
        if self.strategy not in STRATEGIES:
            raise ValueError(f"TE_STRATEGY must be one of {', '.join(STRATEGIES)}, got {self.strategy!r}")
        if self.giveback_arm <= 0 or not 0 < self.giveback_keep < 1:
            raise ValueError("TE_GIVEBACK_ARM must be positive and the kept share between 0 and 1")
        if not 0 < self.protect_at <= 1 or not 0 < self.protect_trail < 1 or self.oi_exit_at <= 0 \
                or self.floor_min <= 0 or self.t1_lock_min <= 0 or not 0 < self.t1_lock_trail < 1:
            raise ValueError("bad gsafe_smarter exit settings")
        if not Decimal("0.5") <= self.nifty_protect_at <= 1 or self.nifty_protect_at * 100 % 1:
            raise ValueError(f"TE_NIFTY_LOCK_AT must be 0.50 to 1.00, got {self.nifty_protect_at}")
        if self.wallet_part is not None and not 0 < self.wallet_part <= 1:
            raise ValueError(f"TE_WALLET_PART must be a share like 2/3, or off, got {self.wallet_part}")
        if self.nifty_room not in ("off", "watch", "on"):
            raise ValueError(f"TE_NIFTY_ROOM must be off, watch or on, got {self.nifty_room!r}")
        if self.keep_t1 is not None and (self.keep_t1 <= 0 or not self.room_hold <= self.keep_early <= 1):
            raise ValueError("the kept distance to T1 must be positive and the kept share between TE_NIFTY_ROOM's and 1")
        if min(self.room_gaps) <= 0 or not 0 < self.room_d[0] <= self.room_d[1] or not 0 < self.room_hold < 1 \
                or self.room_moves <= 0:
            raise ValueError("bad roomier NIFTY lock settings")
        if self.close_t1 is not None and not 0 < self.close_t1 <= self.close_t1_until:
            raise ValueError("bad settings of the lock for a close first target")
        if self.guard_arm <= 0 or not 0 < self.guard_keep < 1 or self.guard_oi_exit <= 0:
            raise ValueError("bad SENSEX guardian settings")
        if self.sensex_lots is not None and not 1 <= self.sensex_lots <= 3:
            raise ValueError(f"TE_SENSEX_LOTS must be 1..3, got {self.sensex_lots}")
        if self.sensex_second and self.strategy not in GUARDIANS:
            raise ValueError("TE_SENSEX_SECOND needs one of the strategies " + ", ".join(GUARDIANS))
        if self.sensex_steps and not self.sensex_second:
            raise ValueError("TE_SENSEX_STEPS needs TE_SENSEX_SECOND")
        if self.sensex_five and not self.sensex_steps:
            raise ValueError("TE_SENSEX_FIVE needs TE_SENSEX_STEPS")
        if self.nifty_two and not self.stretch3:
            raise ValueError("two lots of a NIFTY call need the start_ii rules")
        if self.nifty_min_room is not None and self.nifty_min_room < 0:
            raise ValueError("the NIFTY room must not be negative")
        if self.nifty_close is not None and not (self.nifty_two and 0 < self.nifty_close < 1):
            raise ValueError("one NIFTY lot when T1 is near needs the start_ii rules and a share between 0 and 1")
        if self.nifty_three and self.nifty_close is None:
            raise ValueError("three NIFTY lots need the start_iii rules")
        if not Decimal("0.2") <= self.step_floor_at <= self.step_from <= min(self.protect_at, self.nifty_protect_at):
            raise ValueError("bad early step settings")

    @property
    def smarter(self) -> bool:
        return self.strategy == GSAFE_SMARTER or self.pinnacle

    @property
    def pinnacle(self) -> bool:
        return self.strategy == PINNACLE_G or self.stretch3

    @property
    def stretch3(self) -> bool:
        return self.strategy in STRETCH3

    @property
    def max_entry_lots(self) -> int:
        if not self.smarter or not self.second_lot:
            return self.lots
        return 3 if self.stretch3 else 2 * self.lots

    def most_lots(self, underlying: str) -> int:
        """The most lots one call of this index may buy."""
        if self.always_two(underlying):
            if underlying == "SENSEX":
                return 3 if self.sensex_lots is None else self.sensex_lots
            return 3 if self.nifty_three else 2
        most = self.max_entry_lots
        return most if self.sensex_lots is None or underlying != "SENSEX" else min(most, self.sensex_lots)

    def always_two(self, underlying: str) -> bool:
        """Two lots of every call of this index, whatever open interest says (start_ii, NIFTY)? With near_one,
        one_or_three and the SENSEX second chance the number can be another one, but open interest has no say either."""
        return self.second_lot and (self.nifty_two and underlying == "NIFTY" or self.sensex_second and underlying == "SENSEX")

    def near_one(self, underlying: str) -> bool:
        """One lot on calls with a near first target (start_ii and start_iii, NIFTY only)?"""
        return self.nifty_close is not None and underlying == "NIFTY" and self.always_two(underlying)

    def one_or_three(self, underlying: str) -> bool:
        """... and three on the others (start_iii)?"""
        return self.nifty_three and self.near_one(underlying)

    def room(self, underlying: str) -> Decimal:
        """How far a buy must stay from the first target and from the teacher's stop."""
        return self.nifty_min_room if self.nifty_min_room is not None and underlying == "NIFTY" else self.min_room

    def takes(self, underlying: str, expires_today: bool = False) -> bool:
        """May calls of this index be bought here? An index on paper only never gets a real order, one of expiry_only
        only for an option that expires on the day of the call (expires_today; not known counts as no)."""
        paper = underlying in self.paper_only or underlying in self.expiry_only and not expires_today
        return paper == self.paper_side

    def for_day(self, day: date) -> "TradeRules":
        """These rules with the owner's own terms for that one day, if there are any (SPECIAL_DAYS), and with the
        indices that are on paper only that day."""
        terms = dict(SPECIAL_DAYS.get(day) or {}) if self.strategy in GUARDIANS else {}
        if self.sensex_paper and day >= SENSEX_PAPER_FROM:
            if self.sensex_real_from is None or day < self.sensex_real_from:
                terms["paper_only"] = ("SENSEX",)
            elif self.sensex_expiry_from is not None and day >= self.sensex_expiry_from:
                terms["expiry_only"] = ("SENSEX",)
        return replace(self, **terms) if terms else self

    @classmethod
    def from_env(cls, get: Callable[[str], Optional[str]] = os.environ.get) -> "TradeRules":
        """Read TE_* settings; anything unset keeps its default, except TE_STRATEGY, which is
        gsafe_smarter when unset (the owner's choice of 19 Dec 2026; "classic" rolls back)."""
        kw = {"strategy": GSAFE_SMARTER}

        def take(name, key, conv):
            raw = get(name)
            if raw is not None and str(raw).strip() != "":
                kw[key] = conv(raw)

        take("TE_STRATEGY", "strategy", lambda v: str(v).strip().lower())
        kw["t1_lock"] = kw["strategy"] in STRETCH3      # the owner's choice of 22 Dec 2026
        take("TE_T1_LOCK", "t1_lock", _onoff)
        if kw["strategy"] in (START_II, START_III):     # the owner's choice of 27 Dec 2026
            kw.update(nifty_two=True, nifty_min_room=Decimal(5), nifty_oi_exit=False)
            near = _onoff(get("TE_NIFTY_NEAR") or "off") # ... "NIFTY as it is" of 29 Dec 2026; Start_III always has it
            kw["nifty_three"] = kw["strategy"] == START_III
            if near or kw["nifty_three"]:
                kw["nifty_close"] = Decimal("0.08")
        kw["nifty_room"] = "on" if kw["strategy"] in GUARDIANS else "off"           # the owner's choice of 23 Dec 2026
        take("TE_NIFTY_ROOM", "nifty_room", lambda v: str(v).strip().lower())
        close = get("TE_CLOSE_T1_LOCK")                 # Start_II and Start_III: the owner's idea of 30 Dec 2026
        if _onoff(close) if close is not None and str(close).strip() else kw["strategy"] in (START_II, START_III):
            kw["close_t1"] = Decimal(7)
        keep = get("TE_OTHER_DAYS_LOCK")                # Start_II and Start_III: the owner's choice of 30 Dec 2026
        if _onoff(keep) if keep is not None and str(keep).strip() else kw["strategy"] in (START_II, START_III):
            kw["keep_t1"] = Decimal(7)
        if kw["strategy"] in (START_II, START_III):     # the owner's two choices of 31 Dec 2026
            kw.update(nifty_protect_at=Decimal("0.7"), wallet_part=Fraction(2, 3))
        take("TE_NIFTY_LOCK_AT", "nifty_protect_at", _d)
        take("TE_WALLET_PART", "wallet_part", _part)
        kw["sensex_second"] = kw["strategy"] in (START_II, START_III)               # the owner's choice of 29 Dec 2026
        take("TE_SENSEX_SECOND", "sensex_second", _onoff)
        kw["sensex_steps"] = kw["sensex_second"]                                    # the owner's choice of 30 Dec 2026
        take("TE_SENSEX_STEPS", "sensex_steps", _onoff)
        kw["sensex_five"] = kw["sensex_steps"]                                      # the owner's choice of 30 Dec 2026
        take("TE_SENSEX_FIVE", "sensex_five", _onoff)
        # one lot: the owner's choice of 24 Dec 2026; up to three with the second chance: of 29 Dec 2026
        kw["sensex_lots"] = (3 if kw["sensex_second"] else 1) if kw["strategy"] in GUARDIANS else None
        take("TE_SENSEX_LOTS", "sensex_lots", lambda v: int(str(v).strip()))
        kw["sensex_paper"] = kw["strategy"] in GUARDIANS                            # the owner's choice of 24 Dec 2026
        if kw["sensex_second"]:                                                     # the owner's choice of 29 Dec 2026
            kw["sensex_real_from"], kw["sensex_expiry_from"] = SENSEX_REAL_FROM, SENSEX_EXPIRY_ONLY_FROM
        if (get("TE_SENSEX_PAPER") or "").strip():                                  # said by hand: it holds on every day
            kw.update(sensex_paper=_onoff(get("TE_SENSEX_PAPER")), sensex_real_from=None, sensex_expiry_from=None)
        kw["loss_two"] = kw["strategy"] in GUARDIANS                                # the owner's choice of 24 Dec 2026
        take("TE_LOSS_TWO", "loss_two", _onoff)
        take("TE_SECOND_LOT", "second_lot", _onoff)
        take("TE_GIVEBACK_ARM", "giveback_arm", _d)
        take("TE_LOTS", "lots", lambda v: int(str(v).strip()))
        take("TE_MAX_OPEN", "max_open", lambda v: int(str(v).strip()))
        for name, key in (("TE_ENTRY_ABOVE", "entry_above"),
                          ("TE_MIN_ROOM", "min_room"), ("TE_TARGET_LOCK", "target_lock"),
                          ("TE_STOP_GAP_SMALL", "stop_gap_small"), ("TE_STOP_BUMP_SMALL", "stop_bump_small"),
                          ("TE_STOP_GAP_LARGE", "stop_gap_large"), ("TE_STOP_BUMP_LARGE", "stop_bump_large")):
            take(name, key, _d)
        take("TE_LOCK_ARM", "lock_arm", Amount.parse)
        take("TE_LOCK_KEEP", "lock_keep", Amount.parse)
        take("TE_TRAIL", "trail", Amount.parse)
        take("TE_PRE_TRAIL", "pre_trail", Amount.parse)
        take("TE_PRE_TRAIL_ARM", "pre_trail_arm",
             lambda v: None if str(v).strip().lower() in ("off", "none", "0") else Amount.parse(v))
        take("TE_MAX_DAY_LOSS", "max_day_loss", _d)
        take("TE_ENTRY_WAIT_MIN", "entry_wait", lambda v: timedelta(minutes=float(v)))
        take("TE_ENTRY_CUTOFF", "entry_cutoff", _hhmm)
        take("TE_SQUARE_OFF", "square_off", _hhmm)
        take("TE_EARLY_STOP", "early_stop", _hhmm)
        return cls(**kw)

    def entry_cutoff_reason(self, at: datetime, expiry: date) -> Optional[str]:
        """Return the reason to reject a new buy. Neither cutoff closes an open trade."""
        local = at.astimezone(IST)
        if local.time() >= self.entry_cutoff:
            return "entry_cutoff"
        if local.date() == expiry and local.time() >= self.early_stop:
            return "expiry_day_stop"
        return None

    def initial_stop(self, entry: Decimal, teacher_stop: Decimal) -> Decimal:
        gap = entry - teacher_stop
        if gap >= self.stop_gap_large:
            return teacher_stop + self.stop_bump_large
        if gap > self.stop_gap_small:
            return teacher_stop + self.stop_bump_small
        return teacher_stop


@dataclass(frozen=True)
class CallLevels:
    entry_low: Decimal
    entry_high: Decimal
    targets: tuple
    stop: Decimal

    def __post_init__(self):
        if not self.targets:
            raise ValueError("a call needs at least one target")
        if not 0 < self.stop < self.entry_low <= self.entry_high < self.targets[0]:
            raise ValueError("levels must run stop < entry low <= entry high < first target")
        if any(b <= a for a, b in zip(self.targets, self.targets[1:])):
            raise ValueError("targets must increase")

    @classmethod
    def from_parsed(cls, parsed) -> "CallLevels":
        """From a teacher_parser.ParsedMessage the observer admitted (it may lack only the
        expiry tag, which the nearest-expiry rule fills in)."""
        if parsed.entry_low is None or parsed.entry_high is None or parsed.stop is None or not parsed.targets:
            raise ValueError("only a call with entry, targets and stop can be traded")
        return cls(_d(parsed.entry_low), _d(parsed.entry_high), tuple(_d(t) for t in parsed.targets),
                   _d(parsed.stop))


@dataclass(frozen=True)
class Quote:
    at: datetime                       # aware
    ltp: Optional[Decimal]
    bid: Optional[Decimal] = None
    ask: Optional[Decimal] = None
    oi: Optional[int] = None           # open interest (full-mode option packets)
    bids: tuple = ()                   # up to 5 (quantity, price) levels, best first
    asks: tuple = ()

    def __post_init__(self):
        if self.at.tzinfo is None:
            raise ValueError("quote time must be timezone-aware")


@dataclass(frozen=True)
class Action:
    kind: str                          # BUY / SET_STOP / MOVE_STOP / SELL / CANCEL
    price: Optional[Decimal]           # BUY: limit; *_STOP: stop level; SELL / CANCEL: None
    reason: str


def depth_price(levels, qty: int) -> Optional[Decimal]:
    """The average price of taking qty from these (quantity, price) levels, best first; None when
    they hold less. Kept to 6 decimals, so qty x price rounds to the levels' value to the paisa."""
    if qty <= 0:
        return None
    left, value = qty, Decimal(0)
    for q, p in levels:
        if not q or not p or q <= 0 or p <= 0:
            continue
        take = min(int(q), left)
        value += take * _d(p)
        left -= take
        if not left:
            return (value / qty).quantize(Decimal("0.000001"))
    return None


def sized(q: "Quote", qty: int) -> "Quote":
    """The quote as seen by an order of qty: bid and ask become the depth averages for qty (None
    when the depth is too thin). A quote without depth (older feeds, tests) is kept as it is."""
    if not q.bids and not q.asks:
        return q
    return Quote(q.at, q.ltp, depth_price(q.bids, qty) if q.bids else q.bid,
                 depth_price(q.asks, qty) if q.asks else q.ask, q.oi, q.bids, q.asks)


def offered(q: "Quote", limit: Decimal) -> Optional[int]:
    """How many units the shown offers hold at or below a buy limit (None without depth). The average
    price of a larger order can be inside the limit while part of it is offered only above it."""
    if not q.asks:
        return None
    return sum(int(n) for n, p in q.asks if n and p and n > 0 and 0 < p <= limit)


def _price(value) -> Optional[Decimal]:
    if value is None:
        return None
    p = _d(value)
    return p if p > 0 else None


class TeacherTrade:
    """One call, at most one entry and one exit."""

    def __init__(self, levels: CallLevels, rules: TradeRules, received_at: datetime, *, expiry: date,
                 underlying: str = ""):
        """expiry: the traded option's own expiry date, from the instrument list."""
        if received_at.tzinfo is None:
            raise ValueError("received_at must be timezone-aware")
        if not isinstance(expiry, date) or isinstance(expiry, datetime):
            raise ValueError("expiry must be a date")
        self.levels, self.rules, self.received_at, self.expiry = levels, rules, received_at, expiry
        self.room = rules.smarter and rules.nifty_room == "on" and underlying == "NIFTY"
        self.t1_lock = rules.smarter and rules.t1_lock and underlying == "NIFTY" and not self.room
        self.movement: Optional[Callable] = None     # room: normal 5-second movement at a time (teacher_room.Moves)
        self.move: Optional[Decimal] = None          # ... as measured when the lock started
        self.guardian = rules.strategy in GUARDIANS and underlying == "SENSEX"
        self.second: Optional[SecondChance] = None   # TE_SENSEX_SECOND, by the day of the call
        self.expiry_steps: Optional[ExpirySteps] = None      # TE_SENSEX_STEPS, on the option's own expiry day
        self.near: Optional[bool] = None             # ... a near call or a far one; None until the buy (choose)
        self.fell = False                            # ... near: its bid was once EXPIRY_STEPS.fell under the buy
        self.part = False                            # TE_SENSEX_FIVE: it holds lots above the usual three (kept by the trader)
        self.part_due = False                        # ... they reached their own stop: to be sold, until they are
        self.part_qty, self.part_exit, self.part_at = 0, None, None      # ... units sold that way, their price, and when
        if self.guardian and rules.sensex_second:
            today = received_at.astimezone(IST).date() == expiry
            self.second = EXPIRY_SECOND if today else USUAL_SECOND
            self.expiry_steps = EXPIRY_STEPS if today and rules.sensex_steps else None
        self.watched: Optional[Decimal] = None       # ... the first stop: touching it starts the wait, no order there
        self.touched: Optional[datetime] = None      # ... when it was touched
        own = self.second
        self.lock_at = own.lock_at if own else rules.nifty_protect_at if underlying == "NIFTY" else rules.protect_at
        self.guard_arm, self.guard_keep = (own.guard_arm, own.guard_keep) if own else (rules.guard_arm, rules.guard_keep)
        self.oi_exit = rules.nifty_oi_exit or underlying != "NIFTY"
        self.min_room = rules.room(underlying)
        self.steps = rules.smarter and rules.early_steps and underlying == "NIFTY"
        self.old_stop: Optional[Decimal] = None      # t1_lock: where the old trail would stand ...
        self.old_exit: Optional[Decimal] = None      # ... and the bid when it would have sold
        self.state = WAITING
        self.pre_trail_armed = False
        self.entry: Optional[Decimal] = None
        self.entry_at: Optional[datetime] = None
        self.stop: Optional[Decimal] = None
        self.stop_reason: Optional[str] = None
        self.targets_hit = 0
        self.lock_armed = False
        self.peak: Optional[Decimal] = None
        self.exit: Optional[Decimal] = None
        self.exit_at: Optional[datetime] = None
        self.end_reason: Optional[str] = None
        self.history: list = []
        self.chased = False             # gsafe_smarter: bought above the band, up to the halfway cap
        self.cost = Decimal(0)          # gsafe_smarter: round-trip costs per unit, set at the fill
        self.orphan = False             # TE_DELETE_EXITS: the teacher deleted the post, not dealt with yet
        r, lv = rules, levels
        self.band_low = to_tick(max(lv.entry_low, lv.stop + self.min_room), r.tick, up=True)
        self.band_high = to_tick(min(lv.entry_high + r.entry_above, lv.targets[0] - self.min_room), r.tick)
        if self.band_low > self.band_high:
            self._cancel("no_room_to_buy")

    # -------------------------------------------------------------- driving
    def on_quote(self, q: Quote, oi: int = 0) -> list:
        """oi: +1 when the open interest around this option favours it, -1 against, 0 unknown
        (only gsafe_smarter uses it)."""
        if self.state == WAITING:
            return self._waiting(q)
        if self.state == OPEN:
            acts = ((self.on_deleted(q) if self.orphan else [])
                    or (self._open_smarter(q, oi) if self.rules.smarter else self._open(q)))
            return self._part_hit(_price(q.ltp)) + acts
        return []                       # BUYING / SELLING wait for the fill; ended trades ignore quotes

    def bought(self, price, at: datetime, cost=None, least_stop=None) -> list:
        """The buy filled (paper: at the ask). Places the first stop. cost: round-trip costs per
        unit (gsafe_smarter's floor). least_stop: the lowest stop the day's loss limit allows."""
        self._expect(BUYING)
        price = _d(price)
        if price > self.band_high:
            raise ValueError(f"filled {price} above the buy limit {self.band_high}")
        self.state, self.entry, self.entry_at = OPEN, price, at
        self._start(price, cost)
        return self._first_stop(price, least_stop)

    def choose(self, price: Decimal) -> None:
        """TE_SENSEX_STEPS: a near call or a far one, by the price about to be paid. Its lots and its exit follow."""
        if self.expiry_steps is not None:
            self.near = self.levels.targets[0] - price <= self.expiry_steps.near * price
            self.second = None if self.near else EXPIRY_SECOND

    def deepest_stop(self, price: Decimal) -> Decimal:
        """Where a buy at this price is sold at the latest, before the day's limit."""
        return self.emergency(price) if self.second else self.rules.initial_stop(price, self.levels.stop)

    def _first_stop(self, price: Decimal, least) -> list:
        if self.near is None:                  # (a buy found at Zerodha that was never decided here)
            self.choose(price)
        tick = self.rules.tick
        self.stop = to_tick(self.rules.initial_stop(price, self.levels.stop), tick)
        self.stop_reason = "stop" if self.stop == self.levels.stop else "stop_raised"
        if least is not None:
            least = min(to_tick(_d(least), tick, up=True), to_tick(price - tick, tick))    # (always below the fill)
            if least > self.stop:
                self.stop, self.stop_reason = least, "day_limit_stop"
        self.watched = self.touched = None
        if self.second and self.stop_reason != "day_limit_stop":
            deep = max(to_tick(self.emergency(price), tick), least or tick)
            if deep < self.stop:        # from here the stop is the emergency stop, and the first one is only watched
                self.watched, self.stop, self.stop_reason = self.stop, deep, "emergency"
        return self._emit(Action(SET_STOP, self.stop, self.stop_reason))

    def emergency(self, price: Decimal) -> Decimal:
        """TE_SENSEX_SECOND: the emergency stop of a buy at this price, before the day's limit."""
        return max(self.rules.tick, price - self.second.far * (price - self.levels.stop))

    @property
    def waits_below(self) -> bool:
        """TE_SENSEX_SECOND: no profit lock yet, so a touch of the first stop does not sell."""
        return self.watched is not None and self.stop_reason == "emergency"

    def first_stop_only(self) -> list:
        """Zerodha refused the stop order at the emergency stop: without one there, this trade gets no second chance
        and the first stop sells. Not once that was touched (the trader's own emergency stop then works alone)."""
        if self.state != OPEN or not self.waits_below or self.touched is not None:
            return []
        self.stop, self.watched = self.watched, None
        self.stop_reason = "stop" if self.stop == self.levels.stop else "stop_raised"
        return self._emit(Action(MOVE_STOP, self.stop, self.stop_reason))

    def _start(self, price: Decimal, cost) -> None:
        self.cost = Decimal(0) if cost is None else max(Decimal(0), _d(cost))
        if self.rules.smarter:
            self.peak = price           # the best bid seen since the fill (starts at the fill)
            self.fell = self.part_due = False
            self.part_qty, self.part_exit, self.part_at = 0, None, None
            self.old_stop = self.old_exit = self.move = None

    @property
    def part_stop(self) -> Optional[Decimal]:
        """TE_SENSEX_FIVE: the own stop of the lots above three; None: there are none, or they still share the common stop.
        It hangs on the best bid alone, so it never falls and a restart finds it again."""
        if not self.part or not self.near or self.peak is None or self.peak - self.entry < MORE_LOTS.arm:
            return None
        return to_tick(max(self.floor, self.peak - MORE_LOTS.behind), self.rules.tick)

    def _part_hit(self, ltp: Optional[Decimal]) -> list:
        """The lots above three at this last price, after the rest of the trade was looked at (it goes first)."""
        stop = self.part_stop
        if self.state != OPEN or self.part_due or stop is None or ltp is None or ltp > stop:
            return []
        self.part_due = True
        return self._emit(Action(SELL_PART, stop, "own_stop"))

    def part_sold(self, qty: int, price, at: datetime) -> None:
        """This many of the lots above three are sold, at this price (told again for the rest if it took more than one try)."""
        price = _d(price)
        self.part_exit = price if not self.part_qty else (self.part_exit * self.part_qty + price * qty) / (self.part_qty + qty)
        self.part_qty, self.part_at = self.part_qty + qty, at

    def late_fill(self, price, at: datetime, cost=None, least_stop=None) -> list:
        """A buy order filled after the trade had stopped waiting for it, or after it had
        closed (Zerodha reported it late). The position is real, so the trade is open from
        here, with its first stop; no band check (the order's own limit bounded the price)."""
        if self.state not in (WAITING, BUYING, CANCELLED, CLOSED):
            raise ValueError(f"a late fill needs a trade that holds nothing, not {self.state}")
        price = _d(price)
        self.state, self.entry, self.entry_at, self.end_reason = OPEN, price, at, None
        self.exit = self.exit_at = None
        self._start(price, cost)
        return self._first_stop(price, least_stop)

    def buy_unfilled(self) -> list:
        """The buy order ended with nothing filled: no entry happened, keep waiting."""
        self._expect(BUYING)
        self.state = WAITING
        return []

    def sold(self, price, at: datetime) -> list:
        self._expect(SELLING)
        self.state, self.exit, self.exit_at = CLOSED, _d(price), at
        return []

    def sell_failed(self) -> list:
        """The exit did not complete: the position is still open."""
        self._expect(SELLING)
        self.state = OPEN
        return []

    def teacher_exit(self, reason: str = "teacher_exit") -> list:
        """The teacher's exit / cancel for this call, after the owner's approval (or the
        approval timeout). Before the buy it cancels; while held it sells; otherwise nothing."""
        if self.state == WAITING:
            return self._cancel(reason)
        if self.state == OPEN:
            return self._sell(reason)
        return []                       # an order is out, or the trade has ended

    def on_deleted(self, q: Quote) -> list:
        """The teacher deleted the post of a call we hold (the owner's rule of 29 Dec 2026): sold at once
        when that would not earn anything after costs, else the stop goes up to where it would. Decided
        once, at the first usable price; a price at the stop or the square-off time is left to the rules."""
        self.orphan = True
        ltp, bid = _price(q.ltp), _price(q.bid)
        if (self.state != OPEN or ltp is None or bid is None or ltp <= self.stop
                or q.at.astimezone(IST).time() >= self.rules.square_off):
            return []
        safe = to_tick(self.entry + self.cost + self.rules.tick, self.rules.tick, up=True)
        self.orphan = False
        if min(ltp, bid) <= safe:
            return self._sell("teacher_deleted")
        if safe <= self.stop:
            return []                   # the profit is held already
        self.stop, self.stop_reason = safe, "break_even"      # (TE_SENSEX_SECOND: and no second chance below it)
        return self._emit(Action(MOVE_STOP, safe, "break_even"))

    def stop_waiting(self, reason: str) -> list:
        """Cancel a not-yet-bought entry (daily loss limit reached)."""
        return self._cancel(reason) if self.state == WAITING else []

    @property
    def points(self) -> Optional[Decimal]:
        return None if self.exit is None or self.entry is None else self.exit - self.entry

    # ------------------------------------------------------------- restarts
    _SNAP_DEC = ("entry", "stop", "peak", "exit")
    _SNAP_TIME = ("entry_at", "exit_at")
    _SNAP_PLAIN = ("state", "stop_reason", "targets_hit", "lock_armed", "pre_trail_armed", "end_reason")
    _SNAP_EXTRA = ("band_high", "cost")         # gsafe_smarter (missing in snapshots saved before it)

    _SNAP_OLD = ("old_stop", "old_exit")        # t1_lock only

    def snapshot(self) -> dict:
        """The trade's moving parts as JSON-safe values, to rebuild it after a restart."""
        out = {k: getattr(self, k) for k in self._SNAP_PLAIN}
        out.update({k: None if getattr(self, k) is None else str(getattr(self, k)) for k in self._SNAP_DEC})
        out.update({k: None if getattr(self, k) is None else getattr(self, k).isoformat() for k in self._SNAP_TIME})
        out.update({k: str(getattr(self, k)) for k in self._SNAP_EXTRA})
        out["chased"] = self.chased
        if self.orphan:
            out["orphan"] = True
        if self.second:
            out["watched"] = None if self.watched is None else str(self.watched)
            out["touched"] = None if self.touched is None else self.touched.isoformat()
        if self.expiry_steps:
            out["near"], out["fell"] = self.near, self.fell
            if self.part_due:
                out["part_due"] = True
            if self.part_qty:
                out.update(part_qty=self.part_qty, part_exit=str(self.part_exit), part_at=self.part_at.isoformat())
        if self.room:
            out["move"] = None if self.move is None else str(self.move)
        if self.t1_lock:
            out.update({k: None if getattr(self, k) is None else str(getattr(self, k)) for k in self._SNAP_OLD})
        return out

    def restore(self, snap: dict) -> None:
        """Put back what snapshot() saved (the levels, rules and expiry come from the call)."""
        if snap.get("state") not in (WAITING, BUYING, OPEN, SELLING, CLOSED, CANCELLED):
            raise ValueError(f"bad saved state {snap.get('state')!r}")
        for k in self._SNAP_PLAIN:
            setattr(self, k, snap.get(k))
        self.targets_hit = int(self.targets_hit or 0)
        self.lock_armed, self.pre_trail_armed = bool(self.lock_armed), bool(self.pre_trail_armed)
        for k in self._SNAP_DEC:
            setattr(self, k, None if snap.get(k) is None else _d(snap[k]))
        for k in self._SNAP_TIME:
            setattr(self, k, None if snap.get(k) is None else datetime.fromisoformat(snap[k]))
        for k in self._SNAP_EXTRA:
            if snap.get(k) is not None:
                setattr(self, k, _d(snap[k]))
        self.chased = bool(snap.get("chased", False))
        self.orphan = bool(snap.get("orphan", False))
        self.move = None if snap.get("move") is None else _d(snap["move"])
        self.watched = None if snap.get("watched") is None else _d(snap["watched"])
        self.touched = None if snap.get("touched") is None else datetime.fromisoformat(snap["touched"])
        self.fell, self.part_due = bool(snap.get("fell", False)), bool(snap.get("part_due", False))
        self.part_qty = int(snap.get("part_qty") or 0)
        self.part_exit = None if snap.get("part_exit") is None else _d(snap["part_exit"])
        self.part_at = None if snap.get("part_at") is None else datetime.fromisoformat(snap["part_at"])
        if self.expiry_steps is not None:
            if "near" in snap:
                self.near = snap["near"]
                self.second = None if self.near else EXPIRY_SECOND
            elif self.state not in (WAITING, CANCELLED):
                self.expiry_steps = None        # bought by the rules before TE_SENSEX_STEPS: it ends by them
        for k in self._SNAP_OLD:
            setattr(self, k, None if snap.get(k) is None else _d(snap[k]))
        if self.state in (OPEN, SELLING) and (self.entry is None or self.stop is None):
            raise ValueError("a held trade needs its entry and stop")

    # -------------------------------------------------------------- internals
    def _waiting(self, q: Quote) -> list:
        ltp, ask = _price(q.ltp), _price(q.ask)
        if ltp is not None and ltp <= self.levels.stop:
            return self._cancel("stop_hit_before_entry")
        if q.at - self.received_at > self.rules.entry_wait:
            return self._cancel("entry_wait_over")
        reason = self.rules.entry_cutoff_reason(q.at, self.expiry)
        if reason:
            return self._cancel(reason)
        if ask is None:
            return []
        if ask > self.band_high:
            if not self.rules.smarter:      # a wrong message, or the move is already gone
                return self._cancel("price_above_band")
            lv, r = self.levels, self.rules
            cap = to_tick(min(lv.entry_high + (lv.targets[0] - lv.entry_high) / 2, lv.targets[0] - self.min_room),
                          r.tick)
            if ask > cap:
                return []                   # too far above: keep waiting for it to come back
            self.band_high, self.chased = cap, True
        if ask >= self.band_low:
            self.state = BUYING
            return self._emit(Action(BUY, self.band_high, f"ask {ask} inside {self.band_low}-{self.band_high}"))
        return []                           # below the called price: wait for it to rise

    def _open(self, q: Quote) -> list:
        if q.at.astimezone(IST).time() >= self.rules.square_off:
            return self._sell("square_off")
        ltp = _price(q.ltp)
        if ltp is None:
            return []
        if ltp <= self.stop:
            return self._sell(self.stop_reason)
        r, targets = self.rules, self.levels.targets
        self.peak = ltp if self.peak is None else max(self.peak, ltp)
        new, why = self.stop, None
        while self.targets_hit < len(targets) and ltp >= targets[self.targets_hit]:
            self.targets_hit += 1
            cand = to_tick(targets[self.targets_hit - 1] - r.target_lock, r.tick)
            if cand > new:
                new, why = cand, f"target_{self.targets_hit}"
        distance = targets[0] - self.entry
        if not self.lock_armed and ltp >= self.entry + r.lock_arm.of(distance):
            self.lock_armed = True
            cand = to_tick(self.entry + r.lock_keep.of(distance), r.tick)
            if cand > new:
                new, why = cand, "profit_lock"
        if self.targets_hit:
            cand = to_tick(self.peak - r.trail.of(self.peak), r.tick)
            if cand > new:
                new, why = cand, "peak_trail"
        elif r.pre_trail_arm is not None:
            if not self.pre_trail_armed and ltp >= self.entry + r.pre_trail_arm.of(distance):
                self.pre_trail_armed = True
            if self.pre_trail_armed:
                cand = to_tick(self.peak - r.pre_trail.of(self.peak), r.tick)
                if cand > new:
                    new, why = cand, "pre_target_trail"
        if new > self.stop:
            self.stop, self.stop_reason = new, why
            return self._emit(Action(MOVE_STOP, new, why))
        return []

    def _open_smarter(self, q: Quote, oi: int) -> list:
        """gsafe_smarter's exit (research rule C, Round 6)."""
        r = self.rules
        if q.at.astimezone(IST).time() >= r.square_off:
            return self._sell("square_off")
        ltp = _price(q.ltp)
        if ltp is None:
            return []
        bid = _price(q.bid)
        if self.old_stop is not None and self.old_exit is None and ltp <= self.old_stop:
            self.old_exit = bid or ltp
        if ltp <= self.stop:
            return self._sell(self.stop_reason)
        if self.waits_below:
            if self.touched is None:
                if ltp <= self.watched:
                    self.touched = q.at
                    return self._emit(Action(TOUCHED, None, "first_stop_touched"))
            elif bid is not None and bid >= self.floor:
                return self._sell("second_back")
            elif q.at - self.touched >= self.second.wait:
                return self._sell("second_late")
        if bid is None:
            return []
        e, targets = self.entry, self.levels.targets
        gap = targets[0] - e                                   # D
        self.peak = bid if self.peak is None else max(self.peak, bid)
        while self.targets_hit < len(targets) and self.peak >= targets[self.targets_hit]:
            self.targets_hit += 1                              # for the reports only
        drop = gap * r.oi_exit_at
        if self.guardian:
            drop = min(drop, r.guard_oi_exit)
        if self.oi_exit and self.expiry_steps is None and bid <= e - drop and oi < 0:
            return self._sell("oi_exit")
        if self.near:
            if self.fell and bid >= e:
                return self._sell("back_from_fall")
            if not self.fell and max(bid + self.expiry_steps.fell, ltp) <= e:    # (ltp: not a hole in the order book)
                self.fell = True
                return self._emit(Action(TOUCHED, None, FELL))
        floor = self.floor
        new, why = self.stop, self.stop_reason
        if self.near:
            held = [keep for at, keep in self.expiry_steps.steps if self.peak - e >= at]
            if held:
                cand = max(floor, e + (self.peak - e) * held[-1])
                if cand > new:
                    new, why = cand, "profit_step"
        elif self.peak - e >= gap * self.lock_at and self.peak > floor:
            cand = max(floor, self.peak - gap * r.protect_trail)
            if self.t1_lock:
                self._follow_old(to_tick(cand, r.tick), ltp, bid)
                wide = max(gap * r.protect_trail, r.t1_lock_min)
                cand = self.peak - wide
                if self.peak >= targets[0]:
                    cand = max(targets[0] - wide, self.peak - max(wide, gap * r.t1_lock_trail))
                cand = max(floor, cand)
            elif self.room:
                cand = max(floor, self._room_stop(gap, q.at))
            if cand > new:
                new, why = cand, "protected"
        elif self.guardian and self.peak - e >= self.guard_arm:
            cand = to_tick(max(floor, e + (self.peak - e) * self.guard_keep), r.tick, up=True)
            if cand > new and min(ltp, bid) > cand:
                new, why = cand, "guardian"
        elif self.steps and self.peak - e >= gap * r.step_floor_at:
            cand = floor
            if self.peak - e >= gap * r.step_from:             # 50% gained holds 30%, 60% holds 40%, 70% holds 50%
                cand = max(cand, e + gap * (int((self.peak - e) * 10 / gap) - 2) / 10)
            cand = to_tick(cand, r.tick, up=True)
            if cand > new and min(ltp, bid) > cand:
                new, why = cand, "early_lock"
        new = to_tick(new, r.tick)
        if new > self.stop:
            if min(ltp, bid) <= new:
                return self._sell("crossed_on_raise")
            self.stop, self.stop_reason = new, why
            return self._emit(Action(MOVE_STOP, new, why))
        return []

    @property
    def floor(self) -> Decimal:
        """gsafe_smarter: the lowest price at which a lock, or the second chance, may sell (above costs)."""
        return self.entry + max(self.rules.floor_min, self.cost + self.rules.tick)

    @property
    def close_t1(self) -> bool:
        """TE_CLOSE_T1_LOCK: the first target is close to our price, so the trail after it is shorter."""
        near = self.rules.close_t1
        return self.room and near is not None and self.entry is not None and self.levels.targets[0] - self.entry < near

    @property
    def kept(self) -> Optional[Decimal]:
        """TE_OTHER_DAYS_LOCK: the share of D this trade holds once T1 is reached; None: the usual one."""
        r = self.rules
        if not self.room or r.keep_t1 is None or self.entry is None:
            return None
        bought = self.entry_at.astimezone(IST)
        if bought.date() >= self.expiry:
            return None
        if self.levels.targets[0] - self.entry < r.keep_t1:
            return Decimal(1)
        return r.keep_early if bought.time() < r.early_buy else None

    def _room_stop(self, gap: Decimal, at: datetime) -> Decimal:
        """TE_NIFTY_ROOM: where the roomier lock stands for the best bid so far (gap is D)."""
        r, targets = self.rules, self.levels.targets
        if self.move is None:
            self.move = (self.movement(at) if self.movement else None) or self.entry / 100
        near = max(gap * r.protect_trail, r.t1_lock_min)
        if self.peak < targets[0]:
            small, large = r.room_gaps
            return self.peak - (small if gap < r.room_d[0] else large if gap <= r.room_d[1] else max(near, large))
        hold = self.entry + gap * (self.kept or r.room_hold)
        second = targets[1] if len(targets) > 1 else targets[0] + gap
        if self.peak >= second:
            hold = max(hold, (targets[0] + second) / 2)
        wide = max(near, r.room_moves * self.move)
        if self.close_t1 and self.peak - self.entry < r.close_t1_until:
            wide = min(wide, max(gap, near))
        return max(hold, self.peak - wide)

    def _follow_old(self, stop: Decimal, ltp: Decimal, bid: Decimal) -> None:
        """Where the 10% trail would stand, and the first bid at which it would have sold."""
        if self.old_exit is None and stop > max(self.old_stop or Decimal(0), self.stop):
            self.old_stop = stop
            if min(ltp, bid) <= stop:
                self.old_exit = bid

    def _sell(self, reason: str) -> list:
        self.state, self.end_reason = SELLING, reason
        return self._emit(Action(SELL, None, reason))

    def _cancel(self, reason: str) -> list:
        self.state, self.end_reason = CANCELLED, reason
        return self._emit(Action(CANCEL, None, reason))

    def _emit(self, action: Action) -> list:
        self.history.append(action)
        return [action]

    def _expect(self, state: str) -> None:
        if self.state != state:
            raise RuntimeError(f"trade is {self.state}, expected {state}")


class TeacherBook:
    """One trading day's calls: one trade per message, one per option, at most max_open
    live, and no new trade once the day's net loss reaches max_day_loss. That stop holds for
    the rest of the day, even if a later trade wins some of it back."""

    def __init__(self, rules: TradeRules):
        self.rules = rules
        self.trades: dict = {}          # call key -> (contract, TeacherTrade)
        self.day_net = Decimal(0)       # rupees, net of costs, of closed trades
        self.recorded: set = set()
        self.halted = False             # latched once the loss limit is reached
        self.last_loss = False          # the latest booked result was a loss (no second lot then)
        self.peak_net = Decimal(0)      # the day's best booked result so far
        self.gave_back = False          # latched: the day fell to giveback_keep of a peak >= giveback_arm
        self.steps_nets: dict = {}      # call key -> booked result, of the trades of TE_SENSEX_STEPS only
        self.steps_halted = False       # latched: the trades of TE_SENSEX_STEPS reached their own loss limit

    @property
    def stopped_for_the_day(self) -> bool:
        return self.halted

    @property
    def counted_net(self) -> Decimal:
        """What the day's loss limit is compared with."""
        return self.day_net + self.rules.outside_net

    def halt(self) -> None:
        """Stop new trades for the rest of the day (the loss limit was reached earlier)."""
        self.halted = True

    def steps_net(self) -> Decimal:
        """The booked results of the trades with a loss limit of their own (TE_SENSEX_STEPS)."""
        return sum(self.steps_nets.values(), Decimal(0))

    def _steps_over(self, underlying: str, expires_today: bool) -> bool:
        return self.steps_halted and underlying == "SENSEX" and expires_today

    def over_for(self, trade: "TeacherTrade") -> Optional[str]:
        """Why this trade must not buy any more today: the day's loss limit, or that of TE_SENSEX_STEPS."""
        if self.stopped_for_the_day:
            return "day_loss_limit"
        return "sensex_loss_limit" if self.steps_halted and trade.expiry_steps is not None else None

    def _add_result(self, net_rupees, key=None) -> None:
        net = _d(net_rupees)
        steps = self.trades[key][1].expiry_steps if key in self.trades else None
        if steps is not None:
            self.steps_nets[key] = net
            self.steps_halted = self.steps_halted or self.steps_net() <= -steps.day_limit
        self.day_net += net
        if self.counted_net <= -self.rules.max_day_loss:
            self.halted = True
        self.last_loss = net < 0
        self.peak_net = max(self.peak_net, self.day_net)
        if self.peak_net >= self.rules.giveback_arm and self.day_net <= self.peak_net * self.rules.giveback_keep:
            self.gave_back = True

    def admit(self, key, contract, levels: CallLevels, received_at: datetime, *, expiry: date,
              underlying: str = ""):
        """Returns (trade, None) or (None, reason)."""
        if key in self.trades:
            return None, "already_traded"
        if not self.rules.takes(underlying, received_at.astimezone(IST).date() == expiry):
            return None, "paper_only"
        if self.stopped_for_the_day:
            return None, "day_loss_limit"
        if self._steps_over(underlying, received_at.astimezone(IST).date() == expiry):
            return None, "sensex_loss_limit"
        live = [(c, t) for c, t in self.trades.values() if t.state in ACTIVE]
        if any(c == contract for c, _ in live):
            return None, "already_in_this_option"
        if len(live) >= self.rules.max_open:
            return None, "max_open_trades"
        trade = TeacherTrade(levels, self.rules, received_at, expiry=expiry, underlying=underlying)
        self.trades[key] = (contract, trade)
        return trade, None

    def replace(self, old_key, key, contract, levels: CallLevels, received_at: datetime, *, expiry: date,
                reason: str, underlying: str = ""):
        """A new call takes the place of one still waiting to buy, in one step: the old one is
        cancelled only when the new one is admitted, and its slot is the one used. Returns
        (trade, None), or (None, why) with the old call untouched. The caller has checked that no
        order of the old call was ever sent."""
        if key in self.trades:
            return None, "already_traded"
        if not self.rules.takes(underlying, received_at.astimezone(IST).date() == expiry):
            return None, "paper_only"
        if self.stopped_for_the_day:
            return None, "day_loss_limit"
        if self._steps_over(underlying, received_at.astimezone(IST).date() == expiry):
            return None, "sensex_loss_limit"
        old = self.trades[old_key][1] if old_key in self.trades else None
        if old is None or old.state != WAITING:
            return None, "not_waiting"
        live = [c for k, (c, t) in self.trades.items() if t.state in ACTIVE and k != old_key]
        if contract in live:
            return None, "already_in_this_option"
        if len(live) >= self.rules.max_open:
            return None, "max_open_trades"
        trade = TeacherTrade(levels, self.rules, received_at, expiry=expiry, underlying=underlying)
        if trade.state != WAITING:
            return None, trade.end_reason
        old.stop_waiting(reason)
        self.trades[key] = (contract, trade)
        return trade, None

    def restore(self, key, contract, trade: "TeacherTrade", net_rupees=None) -> None:
        """Put back one of today's trades after a restart (with its result if it has one).
        Restore closed trades in the order they closed, so the loss limit latches as it did."""
        if key in self.trades:
            raise ValueError("trade already in the book")
        self.trades[key] = (contract, trade)
        if net_rupees is not None:
            self.recorded.add(key)
            self._add_result(net_rupees, key)

    def reopen(self, key, net_rupees) -> None:
        """A closed trade holds again (a buy order filled after it closed): its result is taken
        back until it closes again. A loss lock already reached stays."""
        if key not in self.recorded:
            raise ValueError("no recorded result to take back")
        self.recorded.discard(key)
        self.steps_nets.pop(key, None)
        self.day_net -= _d(net_rupees)

    def record_result(self, key, net_rupees) -> list:
        """A closed trade's net result (after costs), once. When the loss limit is
        reached, waiting entries are cancelled; returns [(key, actions)] for those."""
        if key not in self.trades or self.trades[key][1].state != CLOSED:
            raise ValueError("only a closed trade of this book has a result")
        if key in self.recorded:
            raise ValueError("result already recorded")
        self.recorded.add(key)
        self._add_result(net_rupees, key)
        return self.cancel_waiting()

    def cancel_waiting(self) -> list:
        """Once stopped for the day, cancel every entry still waiting to buy (also the ones
        put back after a restart); returns [(key, actions)] for those. Once only the trades of
        TE_SENSEX_STEPS are at their own limit, only theirs."""
        out = []
        for k, (_, trade) in self.trades.items():
            why = self.over_for(trade)
            acts = trade.stop_waiting(why) if why else []
            if acts:
                out.append((k, acts))
        return out
