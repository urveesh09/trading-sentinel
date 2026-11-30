"""Independent reconciliation of retained order and cash records."""
from collections import defaultdict
from itertools import zip_longest
from math import inf, isfinite, nextafter


def require(ok, message):
    if not ok:
        raise ValueError(message)


def split(amount, lots):
    return [(amount + lots - i - 1) // lots for i in range(lots)]


def verify_execution(tape, settings, row):
    """Rebuild first eligible fills and depth debits in chronological order."""
    pending_orders = defaultdict(list)
    for order in row["orders"]:
        pending_orders[(order["key"], order["side"])].append(order)
    depth = {}
    lot = tape.spec.tariff.lot
    for attempt in row["trace"]:
        cue = attempt["cue"]
        token, decision = cue["intent"]["token"], attempt["decision"]
        calendar = tape.spec.calendar
        deadline = cue["intent"].get("entry_deadline")
        last_entry = min(attempt["arrival"] + settings.ttl, calendar.flat)
        if deadline is not None:
            anchor = cue["intent"].get("anchor")
            require(anchor is None or isfinite(anchor) and anchor <= decision, "Invalid intent anchor")
            require(decision < deadline and attempt["arrival"] <= deadline, "Invalid intent deadline")
            last_entry = min(last_entry, deadline)
        require(cue["clock"] == decision and calendar.entry_open <= decision < calendar.entry_end
                and attempt["arrival"] == decision + settings.delay
                and attempt["ttl"] == last_entry,
                "Entry interval disagrees with the replay settings")
        for buy in (True, False):
            if not buy and attempt["result"] != "FUNDED":
                break
            decided = decision if buy else attempt["exit"]["decided"]
            last = attempt["ttl"] if buy else calendar.last_sale
            side = "BUY" if buy else "SELL"
            actual_fills = iter(pending_orders[(attempt["key"], side)])
            needed = attempt["lots"] * lot
            key = token, buy
            for quote in tape.events(token, decided + settings.delay, nextafter(last, inf)):
                if quote.recv <= decided or buy and (quote.packet <= cue["packet"] or not quote.ask):
                    continue
                previous = depth.get(key, {})
                levels = dict(quote.ask if buy else quote.bid)
                left = {p: previous[p][1] if p in previous and previous[p][0] == q else q
                        for p, q in levels.items()}
                prices = [p for p in levels if not buy or p <= attempt["limit"]]
                available = sum(left[p] for p in prices) // lot * lot
                can_slice = not buy and settings.sale_mode == "sliced"
                units = min(needed, available) if available >= needed or can_slice else 0
                depth[key] = {p: (q, left[p]) for p, q in levels.items()}
                if units:
                    actual = next(actual_fills, None)
                    require(actual is not None and actual["packet"] == quote.packet
                            and actual["units"] == units and actual["token"] == token
                            and actual["decision"] == decided and actual["arrival"] == decided + settings.delay
                            and actual["recv"] == quote.recv and actual["exch"] == quote.exch,
                            "First eligible execution did not match")
                    residual = units
                    expected = []
                    for p in prices:
                        n = min(left[p], residual)
                        if n > 0:
                            expected.append((p, n))
                            depth[key][p] = levels[p], left[p] - n
                            residual -= n
                    require(expected == list(map(tuple, actual["levels"])), "Fill price or depth reuse mismatch")
                    needed -= units
                if not needed or buy and settings.fill_mode == "first_packet":
                    break
            require(next(actual_fills, None) is None, "Recorded fill was outside executable depth")

def audit(tape, settings, row):
    """Check money, clocks, depth, fees, risk and unresolved lots without the book."""
    verify_execution(tape, settings, row)
    return audit_money(tape.spec.tariff, settings, row)


def audit_money(tariff, settings, row):
    """Rebuild FIFO account results for either evidence lane."""
    orders = iter(row["orders"])
    cash = settings.opening
    inventory = defaultdict(list)
    pending, sellers = {}, {}
    gross_loss = profit = realized = peak = fees = flow = 0
    attempts = {x["key"]: x for x in row["trace"]}
    require(len(attempts) == len(row["trace"]) <= settings.max_intents, "Duplicate or excess attempts")
    keys = set()
    for kind, identity, *args in row["journal"]["journal"]:
        if kind == "buy_intent":
            key, lots, unit = args
            attempt = attempts[key]
            bound = lots * tariff.lot * attempt["limit"]
            buy_fee = tariff.fixed + round(bound * tariff.buy_rate)
            require(key not in keys and not pending and not any(inventory.values())
                    and identity == "B" + key and lots == attempt["lots"] and lots > 0
                    and unit == (bound + buy_fee + lots - 1) // lots, "Invalid buy reservation")
            pending[identity] = (key, lots, unit)
            keys.add(key)
        elif kind == "cancel":
            key, _, _ = pending.pop(identity)
            require(attempts[key]["result"] == "NONFILL", "Funded attempt was cancelled")
        elif kind == "sell_intent":
            key, lots = args
            require(identity not in sellers and 0 < lots <= len(inventory[key]), "Oversell reservation")
            sellers[identity] = (key, lots)
        elif kind in ("buy_fill", "sell_fill"):
            buy = kind == "buy_fill"
            lots, gross, *charges = args
            if buy:
                key, reserved_lots, unit = pending.pop(identity)
                require(lots == reserved_lots and gross + charges[0] <= lots * unit, "Buy exceeds reserve")
            else:
                key, reserved_lots = sellers.pop(identity)
                require(lots == reserved_lots, "Sale exceeds reserve")
            current = next(orders)
            attempt = attempts[key]
            settle = not buy and current["side"] == "SETTLE"
            if settle:
                # Cash settlement: exercise costs on the intrinsic value, nothing when worthless.
                fixed = tariff.exercise_fixed if gross > 0 else 0
                fee = fixed + round(gross * tariff.exercise_rate)
            else:
                fixed = tariff.fixed
                fee = tariff.fixed + round(gross * (tariff.buy_rate if buy else tariff.sell_rate))
            require(sum(charges) == fee == current["fees"] and (buy or charges[-1] == fixed),
                    "Fee mismatch")
            require(current["key"] == key and current["side"] == ("BUY" if buy else "SETTLE" if settle else "SELL")
                    and current["units"] == lots * tariff.lot and current["premium"] == gross,
                    "Order identity mismatch")
            fees += fee
            if buy:
                require(attempt["result"] == "FUNDED", "Purchase missing from attempt")
                inventory[key] = split(gross + fee, lots)
                cash -= gross + fee
                flow -= gross
            else:
                costs = inventory[key][:lots]
                require(len(costs) == lots, "Sale exceeds inventory")
                del inventory[key][:lots]
                proceeds = split(gross - fee, lots)
                gross_loss += sum(max(0, spent - received) for spent, received in zip(costs, proceeds))
                profit += sum(max(0, received - spent) for spent, received in zip(costs, proceeds))
                realized += gross - fee - sum(costs)
                cash += gross - fee
                flow += gross
        else:
            raise ValueError(f"Unknown journal operation: {kind}")
        open_lots = sum(map(len, inventory.values()))
        open_cost = sum(sum(lots) for lots in inventory.values())
        reserve = sum(n * unit for _, n, unit in pending.values())
        pending_exit = sum(n * tariff.fixed for _, n, _ in pending.values())
        exit_reserve = open_lots * tariff.fixed
        used = gross_loss + open_cost + reserve + pending_exit + exit_reserve
        free = cash - profit - reserve - pending_exit - exit_reserve
        peak = max(peak, used)
        require(used <= settings.allowance and free >= 0, "Rebuilt cash or loss bound exceeded")
        if kind in ("buy_fill", "sell_fill"):
            require((cash, used) == (current["cash"], current["risk"]), "Cash or risk jump disagrees")
    require(next(orders, None) is None and attempts.keys() == keys and not pending
            and not sellers, "Missing order, attempt or unresolved pending order")
    open_lots = sum(map(len, inventory.values()))
    open_cost = sum(sum(lots) for lots in inventory.values())
    exit_reserve = open_lots * tariff.fixed
    sweep = max(realized, 0) // 2 if not open_lots else 0
    expected = dict(opening=settings.opening, cash=cash, realized_net=realized,
                    open_lots=open_lots, risk_peak=peak, gross_premium_flow=flow, total_fees=fees,
                    retained_cash=cash - sweep, sweep=sweep,
                    closed_campaigns=sum(not lots for lots in inventory.values()),
                    final_risk=dict(used=gross_loss + open_cost + exit_reserve, open_cost=open_cost,
                                    pending=0, exit_reserve=exit_reserve, pending_exit=0, loss=gross_loss,
                                    gross_lot_loss=gross_loss, free=cash - profit - exit_reserve))
    for key, value in expected.items():
        require(row[key] == value, f"Ledger reconciliation failed: {key}")
    return expected


def check_equal_orders(actual, expected):
    """Parity includes price levels, order timing, balances and inventory units."""
    for i, (new, old) in enumerate(zip_longest(actual, expected)):
        if new != old:
            raise ValueError(f"Order {i + 1} differs from the frozen reference")


def audit_bars(tape, settings, rules, row):
    """Independently verify trade-bar time, assumed price and ledger arithmetic."""
    from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR

    fee = tape.spec.tariff
    tick = tape.spec.tick_paise
    cal = tape.spec.calendar
    fills = {(o["key"], o["side"]): o for o in row["orders"]}
    require(len(fills) == len(row["orders"]), "Trade bars can fill only one lot per side")
    stressed = rules.no_better_than_last
    records = stressed or getattr(tape, "record_decision_close", False)
    require(not records or rules.feature_seconds == tape.spec.native_seconds,
            "Decision closes need native-width feature bars")
    prompt = rules.fill_at_decision_open
    require(not prompt or settings.delay == 0, "A decision-open fill models no order delay")
    settling = rules.cash_settle
    require(not settling or (tape.spec.settlement is not None
                             and settings.hold >= cal.flat - cal.entry_open),
            "Cash settlement needs its value and a hold that reaches the flat clock")
    for attempt in row["trace"]:
        token, clock = attempt["token"], attempt["decision"]
        if records:
            # Rebuilt from native rows, without the view used by the dispatcher.
            known = [bar for bar in tape.raw[token] if bar.end <= clock - tape.spec.availability_lag]
            require(bool(known) and attempt.get("decision_close") == known[-1].close,
                    "Recorded decision close differs from the latest completed close")
        else:
            require("decision_close" not in attempt, "Decision close recorded without its opt-in rule")
        deadline = attempt.get("entry_deadline")
        last_entry = min(attempt["arrival"] + settings.ttl, cal.flat)
        if deadline is not None:
            require(attempt["anchor"] <= clock < deadline and attempt["arrival"] <= deadline,
                    "Invalid bar intent deadline or anchor")
            last_entry = min(last_entry, deadline)
        require(cal.entry_open <= clock < cal.entry_end and attempt["arrival"] == clock + settings.delay
                and attempt["ttl"] == last_entry, "Invalid buy window")
        for side in ("BUY", "SELL"):
            buy = side == "BUY"
            if not buy and attempt["result"] != "FUNDED":
                break
            if not buy and attempt["exit"]["reason"] == "SETTLE":
                # Held to the flat clock: intrinsic value at the official value, rebuilt from the
                # raw contract (strike, right) and the session's settlement, not from the book.
                require(settling and attempt["exit"]["decided"] == cal.flat
                        and not attempt["exit"].get("unfilled"), "Settlement without its rule")
                check_settlement(tape, token, fills.pop((attempt["key"], "SETTLE"), None), cal.flat)
                continue
            decision = clock if buy else attempt["exit"]["decided"]
            arrival = decision + settings.delay
            last = attempt["ttl"] if buy else cal.last_sale
            expected = None
            for index, bar in tape.openings(token, arrival, last):
                if bar.start < decision or (bar.start == decision and not prompt):
                    continue
                raw_ticks = Decimal(str(bar.open)) * 100 / tick
                rounding = ROUND_CEILING if buy else ROUND_FLOOR
                shift = rules.slippage_ticks if buy else -rules.slippage_ticks
                price = (int(raw_ticks.to_integral_value(rounding=rounding)) + shift) * tick
                if buy and stressed:
                    last_ticks = (Decimal(str(attempt["decision_close"])) * 100 / tick).to_integral_value(
                        rounding=ROUND_CEILING)
                    price = max(price, (int(last_ticks) + rules.slippage_ticks) * tick)
                if 0 < price and (not buy or price <= attempt["limit"]):
                    expected = index, bar.start, price * fee.lot
                    break
                if buy and settings.fill_mode == "first_packet":
                    break
            actual = fills.pop((attempt["key"], side), None)
            if expected is None:
                require(actual is None, "Bar fill has no eligible open")
                if not buy and settling:
                    # An early sale with no later fill leaves the position to settle.
                    require(attempt["exit"].get("unfilled") is True, "Unfilled sale not marked")
                    check_settlement(tape, token, fills.pop((attempt["key"], "SETTLE"), None), cal.flat)
            else:
                require(not attempt["exit"].get("unfilled") if not buy else True, "Sale was possible")
                require(actual is not None and expected == (actual["packet"], actual["proxy_open"], actual["premium"])
                        and (actual["token"], actual["decision"], actual["arrival"]) == (token, decision, arrival),
                        "Bar proxy fill differs from next eligible open")
    require(not fills, "Unknown bar proxy order")
    return audit_money(fee, settings, row)


def check_settlement(tape, token, order, clock):
    """Rebuild one settlement order from the contract and the official value."""
    from decimal import Decimal

    fee, meta = tape.spec.tariff, tape.meta[token]
    strike = int(Decimal(str(meta["strike"])) * 100)
    official = tape.spec.settlement.price_paise
    unit = official - strike if meta["type"] == "CE" else strike - official
    gross = max(0, unit) * fee.lot
    cost = (fee.exercise_fixed + round(gross * fee.exercise_rate)) if gross > 0 else 0
    require(order is not None and order["token"] == token and order["premium"] == gross
            and order["units"] == fee.lot and order["fees"] == cost
            and (order["decision"], order["arrival"]) == (clock, clock)
            and order["settlement"] == official and order["strike"] == strike,
            "Settlement order differs from intrinsic value at the official settlement")
