"""Offline allocation/elapsed-clock contracts; not wired to runtime or P21."""
from dataclasses import dataclass
from typing import Callable

SESSION_MAX_PAISE = 1_000_000
OPENING_WALLET_PAISE = 3_000_000


def integer(value: int, *, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError("Use integer paise/units, with a valid nonnegative bound")
    return value


def session_allowance(opening_spendable_paise: int) -> int:
    """No permanent wallet floor; never grant more risk than available own cash."""
    return min(SESSION_MAX_PAISE, integer(opening_spendable_paise))


def intent_allowance(*, session_limit: int, committed_risk: int,
                     spendable_cash: int, fraction_bps: int = 10_000) -> int:
    """committed includes losses, open premiums/fees and pending reservations.

    Caller must supply the authoritative ledger snapshot, not a planned stop.
    This function does not reserve cash; admission/commit must be serialized.
    """
    for value in (session_limit, committed_risk, spendable_cash, fraction_bps):
        integer(value)
    if session_limit > SESSION_MAX_PAISE or committed_risk > session_limit or fraction_bps > 10_000:
        raise ValueError("Session bound exceeded or invalid allocation fraction")
    return min(session_limit-committed_risk, spendable_cash)*fraction_bps//10_000


@dataclass(frozen=True)
class QuantityPlan:
    lots: int
    units: int
    premium_ceiling: int
    buy_fee_bound: int
    exit_fee_bound: int
    total_reserve: int
    intent_allowance: int


def fit_quantity(*, ceiling_price_paise: int, lot_units: int,
                 capacity_units: int, session_limit: int, committed_risk: int,
                 spendable_cash: int, buy_fee_bound: Callable[[int], int],
                 max_exit_fee_per_lot: int, fraction_bps: int = 10_000) -> QuantityPlan | None:
    """Largest supported whole-lot quantity, no fixed ticket or three-lot cap.

    Fee callback supplies the maximum total buy charges for one submitted
    order at the chosen quantity. Exit envelope must cover every permitted
    sell, including partials; unknown schedules cannot certify real broker risk.
    capacity_units is a declared evidence bound, not invented liquidity.
    """
    integer(ceiling_price_paise, minimum=1)
    integer(lot_units, minimum=1)
    integer(capacity_units)
    integer(max_exit_fee_per_lot)
    room = intent_allowance(session_limit=session_limit, committed_risk=committed_risk,
                            spendable_cash=spendable_cash, fraction_bps=fraction_bps)
    unit_premium = ceiling_price_paise*lot_units
    maximum = min(capacity_units//lot_units, room//(unit_premium+max_exit_fee_per_lot))
    for lots in range(maximum, 0, -1):
        premium = unit_premium*lots
        fee = integer(buy_fee_bound(lots*lot_units))
        exit_fee = max_exit_fee_per_lot*lots
        total = premium+fee+exit_fee
        if total <= room:
            return QuantityPlan(lots,lots*lot_units,premium,fee,exit_fee,total,room)
    return None


@dataclass
class ElapsedDecisionClock:
    """Evaluate once when a checkpoint is due; no exact modulo equality.

    Late polls coalesce missed checkpoints. Feature completeness/freshness
    remains the caller's independent prerequisite. Persist this state for restart.
    """
    period_seconds: int
    next_due_seconds: int
    last_seen_seconds: int | None = None

    def __post_init__(self):
        integer(self.period_seconds, minimum=1)
        integer(self.next_due_seconds)
        if self.last_seen_seconds is not None:
            integer(self.last_seen_seconds)

    def ready(self, now_seconds: int) -> bool:
        integer(now_seconds)
        if self.last_seen_seconds is not None and now_seconds < self.last_seen_seconds:
            raise ValueError("Clock moved backward; reconcile before acting")
        self.last_seen_seconds = now_seconds
        if now_seconds < self.next_due_seconds:
            return False
        skipped = (now_seconds-self.next_due_seconds)//self.period_seconds
        self.next_due_seconds += (skipped+1)*self.period_seconds
        return True
