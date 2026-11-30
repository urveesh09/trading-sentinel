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
    # Opt-in buy stress: never fill better than the decision close plus slippage.
    no_better_than_last: bool = False
    # Opt-in prompt proxy: buys and sells may take the open of the bar that starts
    # at the decision. That first trade can come before a real order arrives, so it
    # needs zero modeled delay. The default waits for a strictly later bar.
    fill_at_decision_open: bool = False
    # Opt-in cash settlement (expiring contracts): a position still open at the last management
    # clock settles at BarSession.settlement (intrinsic value, exercise costs) instead of being
    # sold. The mark-based net stop and target are not applied, because the position is held to
    # settlement unless a study's own exit callback sells it. A requested early sale that finds
    # no later fill settles too. Needs hold to reach the flat clock.
    cash_settle: bool = False
    # Opt-in: the first filled position ends the session's entries (one position per expiry).
    one_position: bool = False

    def __post_init__(self):
        if type(self.slippage_ticks) is not int or self.slippage_ticks < 1 or type(self.full_bins) is not bool:
            raise ValueError("Bar proxies need one or more slippage ticks and a coverage rule")
        if type(self.no_better_than_last) is not bool:
            raise ValueError("The no-better-than-last-print rule is on or off")
        if type(self.fill_at_decision_open) is not bool:
            raise ValueError("The decision-open fill rule is on or off")
        if type(self.cash_settle) is not bool or type(self.one_position) is not bool:
            raise ValueError("Cash settlement and one-position are on or off")


def too_early(start, decision, rules):
    """A bar that cannot fill an order decided at `decision`."""
    return start < decision or (start == decision and not rules.fill_at_decision_open)


def records_decision_close(tape, rules):
    """Opt-in: attempts keep the leg close known at the decision clock."""
    return rules.no_better_than_last or getattr(tape, "record_decision_close", False)


def bar_cues(tape, enter, rules, *, period, phase=0, first=None, allow_subnative_decisions=False):
    tape.interval(rules.feature_seconds)
    cal = tape.spec.calendar
    start = cal.entry_open if first is None else first
    if type(allow_subnative_decisions) is not bool:
        raise ValueError("Subnative source decisions are explicitly opt-in")
    minimum = 1 if allow_subnative_decisions else tape.spec.native_seconds
    if (type(start) is not int or not 0 <= start <= cal.entry_open or type(period) is not int
            or period < minimum or type(phase) is not int or not 0 <= phase < period):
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


@dataclass(frozen=True)
class FilledBarPosition:
    intent: Intent
    entered: int
    units: int
    premium: int
    fees: int

    @property
    def cost(self):
        return self.premium + self.fees


def marked_sale(view, token, units, tariff, rules):
    """Known, one-lot fee-net liquidation price model. Freshness is caller-specific."""
    mark = view.latest(token)
    if mark is None:
        return None
    gross = price_proxy(mark.close, view.tick, rules.slippage_ticks, False)*units
    return gross-tariff.all(gross, False) if gross > 0 else None


def simulate(tape, tape_settings, rules, enter, *, period, phase=0, first=None, exit_policy=None,
             filled_exit_policy=None, entry_period=None, entry_phase=None):
    """One wallet per date and arm; open bars serve as explicit proxy fill prices."""
    cfg, cal, fee = tape_settings, tape.spec.calendar, tape.spec.tariff
    if (type(period) is not int or period < tape.spec.native_seconds
            or type(phase) is not int or not 0 <= phase < period):
        raise ValueError("Cannot infer subnative management prices")
    if entry_period is None and entry_phase is not None:
        raise ValueError("An entry phase requires an explicit entry period")
    source_period = period if entry_period is None else entry_period
    source_phase = phase if entry_phase is None else entry_phase
    if cfg.sizing != "one" or cfg.sale_mode != "whole" or cfg.exit_same_receipt_batch:
        raise ValueError("Trade bars support one lot and whole sales without quote controls")
    if rules.cash_settle:
        # No forced sale at the flat clock: unsold positions settle in cash.
        if tape.spec.settlement is None:
            raise ValueError("Cash settlement needs the session's official settlement value")
        if cfg.hold < cal.flat - cal.entry_open:
            raise ValueError("Cash settlement needs a hold that reaches the flat clock")
    elif cfg.delay + tape.spec.native_seconds > cal.last_sale - cal.flat:
        raise ValueError("Bar liquidation needs arrival and next-open headroom")
    if rules.fill_at_decision_open and cfg.delay != 0:
        raise ValueError("A decision-open fill models no order delay")
    records = records_decision_close(tape, rules)
    if records and rules.feature_seconds != tape.spec.native_seconds:
        raise ValueError("Decision closes need native-width feature bars")
    bank = Ledger(cfg.opening, cfg.allowance, "FIFO_LOT", 1, fee.fixed, fee.label, tape.spec.underlying)
    if exit_policy is not None and filled_exit_policy is not None:
        raise ValueError("Choose a single bar exit callback contract")
    orders, trace, refused = [], [], Counter()
    peak, ready, reset = 0, cal.entry_open, cal.entry_open
    tick = tape.spec.tick_paise
    for clock, intent in bar_cues(tape, enter, rules, period=source_period, phase=source_phase,
                                  first=first, allow_subnative_decisions=entry_period is not None):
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
        if records:
            attempt["decision_close"] = visible.close
        last_print = (price_proxy(visible.close, tick, rules.slippage_ticks, True)
                      if rules.no_better_than_last else 0)
        trace.append(attempt)
        for i, bar in tape.openings(intent.token, arrival, expiry):
            if too_early(bar.start, clock, rules):
                continue
            buy = max(price_proxy(bar.open, tick, rules.slippage_ticks, True), last_print)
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
        position = FilledBarPosition(intent, bar.start, fee.lot, paid, charge)
        exit_clock, reason = _exit(tape, cfg, rules, position, period, phase, exit_policy,
                                   filled_exit_policy)
        attempt["exit"] = dict(decided=exit_clock, reason=reason)
        if reason == "SETTLE":
            orders.append(settlement_order(tape, bank, key, intent.token, exit_clock))
            break
        sale_arrival = exit_clock + cfg.delay
        for j, future in tape.openings(intent.token, sale_arrival, cal.last_sale):
            if too_early(future.start, exit_clock, rules):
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
            if rules.cash_settle:
                # The requested early sale found no later fill: the position stays and settles.
                attempt["exit"]["unfilled"] = True
                refused["EXIT_NONFILL_SETTLED"] += 1
                orders.append(settlement_order(tape, bank, key, intent.token, cal.flat))
                break
            refused["UNRESOLVED_EXIT"] += 1
            break
        if rules.one_position:
            break
    return account_result(bank, orders, trace, refused, peak)


def matched_bar_purchase(tape, settings, rules, clock, intent, buy, *, period=1, phase=0,
                         filled_exit_policy=None):
    """Isolate an observed model purchase and preserve its executable identity."""
    row = simulate(tape, settings, rules, lambda v: intent if v.clock == clock else None,
                   period=period, phase=phase, filled_exit_policy=filled_exit_policy)
    fields = ("token", "packet", "proxy_open", "decision", "arrival", "premium", "fees", "units")
    orders = row["orders"]
    if not orders or orders[0]["side"] != "BUY" or any(orders[0][f] != buy[f] for f in fields):
        raise ValueError("Matched bar purchase differs from the reference")
    return row


def _exit(tape, cfg, rules, position, period, phase, exit_policy, filled_exit_policy):
    fee = tape.spec.tariff
    intent, started = position.intent, position.entered
    flat = tape.spec.calendar.flat
    end = min(started + cfg.hold, flat)
    check = (filled_exit_policy(BarView(tape, started, rules.feature_seconds, rules.full_bins), position)
             if filled_exit_policy is not None else None)
    # Keep features and cadence explicit. Decisions use available closes, not
    # intrabar touches. No assumption about high versus low order is needed.
    start = floor(started) + 1
    for clock in range(start + (phase - start) % period, ceil(end), period):
        view = BarView(tape, clock, rules.feature_seconds, rules.full_bins)
        mark = view.latest(intent.token)
        if (not rules.cash_settle and mark is not None and mark.start >= started
                and mark.observed_end + tape.spec.availability_lag > clock - period):
            gross = price_proxy(mark.close, tape.spec.tick_paise, rules.slippage_ticks, False) * fee.lot
            net = gross - fee.all(gross, False) - position.cost
            if 100 * net <= -cfg.stop_percent * position.premium:
                return clock, "NET_STOP"
            if cfg.target_percent is not None and 100 * net >= cfg.target_percent * position.premium:
                return clock, "NET_TARGET"
        if exit_policy is not None and (reason := exit_policy(view, intent, started)):
            return clock, reason
        if check is not None and (reason := check(view, marked_sale(
            view, intent.token, position.units, fee, rules
        ))):
            return clock, reason
    if rules.cash_settle:
        return end, "SETTLE"
    return end, "FLAT" if end == flat else f"H{cfg.hold:g}"


def order(side, key, token, i, bar, decision, arrival, premium, fees, units, bank, reason=None):
    return dict(side=side, key=key, token=token, packet=i, proxy_open=bar.start,
                decision=decision, arrival=arrival, reason=reason, premium=premium,
                units=units, fees=fees,
                cash=bank.cash, risk=bank.amounts()["used"])


def settlement_order(tape, bank, key, token, clock):
    """Cash-settle the one open lot at the session's official value; record it in the ledger.

    Intrinsic value per unit is max(S - K, 0) for a call and max(K - S, 0) for a put, in paise.
    The exercise cost (dated STT and charges on that value, plus brokerage) applies only when
    the option is in the money. The order is `SETTLE`, never a market sale.
    """
    spec = tape.spec
    meta, fee = tape.meta[token], spec.tariff
    strike, official = round(meta["strike"] * 100), spec.settlement.price_paise
    unit = max(0, official - strike) if meta["type"] == "CE" else max(0, strike - official)
    gross = unit * fee.lot
    fixed = fee.exercise_fixed if gross > 0 else 0
    variable = round(gross * fee.exercise_rate)
    identity = f"X{key}"
    bank.record("sell_intent", identity, key, 1)
    bank.record("sell_fill", identity, 1, gross, variable, fixed)
    return dict(side="SETTLE", key=key, token=token, packet=None, proxy_open=None,
                decision=clock, arrival=clock, reason="SETTLE", premium=gross, units=fee.lot,
                fees=variable + fixed, cash=bank.cash, risk=bank.amounts()["used"],
                settlement=official, strike=strike)
