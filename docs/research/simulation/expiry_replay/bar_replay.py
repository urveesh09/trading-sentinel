"""Conservative one-lot next-open trade-bar proxy, separate from quote execution."""
from collections import Counter
from dataclasses import dataclass
from math import ceil, floor, isfinite

from .bars import BarView
from .capital import Ledger
from .engine import Intent, account_result, reserve


@dataclass(frozen=True)
class BarRules:
    feature_seconds: int
    slippage_ticks: int
    full_bins: bool = True

    def __post_init__(self):
        if type(self.slippage_ticks) is not int or self.slippage_ticks < 1 or type(self.full_bins) is not bool:
            raise ValueError("Bar proxies need one or more slippage ticks and a coverage rule")


def bar_cues(tape, enter, rules, *, period, phase=0, first=None):
    tape.interval(rules.feature_seconds)
    cal = tape.spec.calendar
    start = cal.entry_open if first is None else first
    if (type(start) is not int or not 0 <= start <= cal.entry_open or type(period) is not int
            or period < tape.spec.native_seconds or type(phase) is not int or not 0 <= phase < period):
        raise ValueError("Invalid historical bar decision clock")
    for clock in range(start + (phase - start) % period, cal.entry_end, period):
        view = BarView(tape, clock, rules.feature_seconds, rules.full_bins)
        intent = enter(view)
        if intent is None or clock < cal.entry_open:
            continue
        if not isinstance(intent, Intent) or intent.token not in view.options:
            raise ValueError("Policy needs an already-observed option")
        if type(intent.limit) is not int or intent.limit <= 0 or intent.limit % tape.spec.tick_paise:
            raise ValueError("Policy needs a positive tick-valid buy ceiling")
        yield clock, intent


def price_proxy(rupees, tick, slippage, buy):
    # Round outwards even when the historical price was between dated ticks.
    ticks = rupees * 100 / tick
    price = (ceil(ticks - 1e-8) + slippage if buy else floor(ticks + 1e-8) - slippage) * tick
    return max(price, 0)


def simulate(tape, tape_settings, rules, enter, *, period, phase=0, first=None, exit_policy=None):
    """One wallet per date and arm; open bars serve as explicit proxy fill prices."""
    cfg, cal, fee = tape_settings, tape.spec.calendar, tape.spec.tariff
    if cfg.sizing != "one" or cfg.sale_mode != "whole" or cfg.exit_same_receipt_batch:
        raise ValueError("Trade bars support one lot and whole sales without quote controls")
    if cfg.delay + tape.spec.native_seconds > cal.last_sale - cal.flat:
        raise ValueError("Bar liquidation needs arrival and next-open headroom")
    bank = Ledger(cfg.opening, cfg.allowance, "FIFO_LOT", 1, fee.fixed, fee.label, tape.spec.underlying)
    orders, trace, refused = [], [], Counter()
    peak, ready, reset = 0, cal.entry_open, cal.entry_open
    tick = tape.spec.tick_paise
    for clock, intent in bar_cues(tape, enter, rules, period=period, phase=phase, first=first):
        if len(trace) == cfg.max_intents:
            break
        anchor = clock if intent.anchor is None else intent.anchor
        if not isfinite(anchor) or anchor > clock:
            raise ValueError("Future or invalid anchor")
        if clock < ready or anchor < reset:
            refused["BUSY_COOLDOWN_OR_PRIOR_ANCHOR"] += 1
            continue
        visible = BarView(tape, clock, rules.feature_seconds, rules.full_bins).latest(intent.token)
        if visible is None or clock - (visible.observed_end + tape.spec.availability_lag) >= rules.feature_seconds:
            refused["NO_FRESH_COMPLETED_OPTION_BAR"] += 1
            continue
        arrival = clock + cfg.delay
        expiry = min(arrival + cfg.ttl, cal.flat)
        if intent.entry_deadline is not None:
            expiry = min(expiry, intent.entry_deadline)
        if expiry < arrival or intent.entry_deadline is not None and clock >= intent.entry_deadline:
            refused["NO_ENTRY_HEADROOM"] += 1
            continue
        key = str(len(trace) + 1)
        unit = reserve(1, intent.limit, fee)
        if not bank.can_buy(key, 1, unit):
            refused["SIZE_CASH_OR_LIMIT"] += 1
            continue
        bank.record("buy_intent", "B" + key, key, 1, unit)
        peak = max(peak, bank.amounts()["used"])
        attempt = dict(key=key, token=intent.token, label=intent.label, decision=clock, arrival=arrival,
                       ttl=expiry, limit=intent.limit, lots=1, result="NONFILL")
        if intent.entry_deadline is not None:
            attempt.update(entry_deadline=intent.entry_deadline, anchor=anchor)
        trace.append(attempt)
        for i, bar in tape.openings(intent.token, arrival, expiry):
            if bar.start <= clock:
                continue
            buy = price_proxy(bar.open, tick, rules.slippage_ticks, True)
            if buy <= intent.limit:
                break
            if cfg.fill_mode == "first_packet":
                bar = None
                break
        else:
            bar = None
        if bar is None:
            bank.record("cancel", "B" + key)
            reset = ready = expiry
            refused["ENTRY_NONFILL"] += 1
            continue
        paid = buy * fee.lot
        charge = fee.all(paid, True)
        bank.record("buy_fill", "B" + key, 1, paid, charge)
        orders.append(order("BUY", key, intent.token, i, bar, clock, arrival, paid, charge, fee.lot, bank))
        attempt["result"] = "FUNDED"
        exit_clock, reason = _exit(tape, cfg, rules, intent, i, paid + charge, paid, period, phase, exit_policy)
        attempt["exit"] = dict(decided=exit_clock, reason=reason)
        sale_arrival = exit_clock + cfg.delay
        for j, future in tape.openings(intent.token, sale_arrival, cal.last_sale):
            if future.start <= exit_clock:
                continue
            price = price_proxy(future.open, tick, rules.slippage_ticks, False)
            if price <= 0:
                continue
            gross = price * fee.lot
            variable = fee.variable(gross, False)
            identity = f"S{key}.{j}"
            bank.record("sell_intent", identity, key, 1)
            bank.record("sell_fill", identity, 1, gross, variable, fee.fixed)
            orders.append(order("SELL", key, intent.token, j, future, exit_clock, sale_arrival,
                                gross, variable + fee.fixed, fee.lot, bank, reason))
            reset = future.start
            ready = reset + cfg.cooldown
            break
        else:
            refused["UNRESOLVED_EXIT"] += 1
            break
    return account_result(bank, orders, trace, refused, peak)


def _exit(tape, cfg, rules, intent, index, cost, premium, period, phase, exit_policy):
    fee = tape.spec.tariff
    entry = tape.raw[intent.token][index]
    flat = tape.spec.calendar.flat
    end = min(entry.start + cfg.hold, flat)
    # Keep features and cadence explicit. Decisions use available closes, not
    # intrabar touches. No assumption about high versus low order is needed.
    start = floor(entry.start) + 1
    for clock in range(start + (phase - start) % period, ceil(end), period):
        view = BarView(tape, clock, rules.feature_seconds, rules.full_bins)
        mark = view.latest(intent.token)
        if mark is not None and mark.start >= entry.start and mark.observed_end + tape.spec.availability_lag > clock - period:
            gross = price_proxy(mark.close, tape.spec.tick_paise, rules.slippage_ticks, False) * fee.lot
            net = gross - fee.all(gross, False) - cost
            if 100 * net <= -cfg.stop_percent * premium:
                return clock, "NET_STOP"
            if cfg.target_percent is not None and 100 * net >= cfg.target_percent * premium:
                return clock, "NET_TARGET"
        if exit_policy is not None and (reason := exit_policy(view, intent, entry.start)):
            return clock, reason
    return end, "FLAT" if end == flat else f"H{cfg.hold:g}"


def order(side, key, token, i, bar, decision, arrival, premium, fees, units, bank, reason=None):
    return dict(side=side, key=key, token=token, packet=i, proxy_open=bar.start,
                decision=decision, arrival=arrival, reason=reason, premium=premium,
                units=units, fees=fees,
                cash=bank.cash, risk=bank.amounts()["used"])
