"""Whole-lot quote dispatcher: a parameterized port of book49 with new variants.

With default arguments the result dictionary is identical to book49.replay for
the same inputs (checked byte for byte by the parity stage). Variants add:
exit policies for EN559-EN561, the EN557 immediate-or-cancel fill, the EN562
latched decision schedule, EN556 one-intent-per-excursion deduplication and
the frozen-intent pure-fee stress.
"""
from collections import Counter
from dataclasses import asdict, replace
from heapq import merge
from math import ceil, inf, isfinite

from adapter554 import usable
from dispatch46 import Cue, Depth, Ledger, order
from source554 import WINDOW, Thesis, friction, reclaim_state

OPENING = 3_000_000
ALLOWANCE = 1_000_000
HOLD = 480
GAP = 5
MAX_INTENTS = 6
EXITS = ("c0", "boundary_confirm", "adverse_confirm", "deadline_unproven",
         "deadline_damaged", "range_target", "no_target")


class SellDepth(Depth):
    """Observed bid levels, debited while a displayed level is unchanged."""

    def observe(self, q):
        key = (q.token, False)
        previous, old = self.state.get(key, (-1, {}))
        if q.packet < previous:
            raise ValueError("Out-of-order sale book")
        if q.packet == previous:
            return old

        def debit(price, size):
            old_size, used = old.get(price, (0, 0))
            return used if old_size == size else 0

        levels = {p: (n, debit(p, n)) for p, n in q.bid}
        self.state[key] = (q.packet, levels)
        return levels

    def sell(self, q, units, lot, commit=False):
        levels = self.observe(q)
        capacity = sum(n - d for n, d in levels.values()) // lot * lot
        if not 0 < units <= capacity:
            return []
        remaining, legs = units, []
        for p, (n, d) in levels.items():
            fill = min(n - d, remaining)
            if fill:
                legs.append((p, fill))
                if commit:
                    levels[p] = (n, d + fill)
                remaining -= fill
            if not remaining:
                break
        return legs


def depth_state(depth):
    return [[token, buy, packet, [[p, list(v)] for p, v in levels.items()]]
            for (token, buy), (packet, levels) in depth.state.items()]


def restore_depth(cls, rows):
    instance = cls()
    for token, buy, packet, levels in rows:
        instance.state[(token, buy)] = (packet, {p: tuple(v) for p, v in levels})
    return instance


def value(q, units, fee):
    if q is None:
        return None
    legs = SellDepth().sell(q, units, fee.lot)
    if not legs:
        return None
    gross = sum(p * n for p, n in legs)
    return gross - fee.all(gross, False)


def reserve(lots, limit, fee):
    premium = limit * fee.lot * lots
    return (premium + fee.all(premium, True) + lots - 1) // lots


def size(q, limit, fee, room, profile):
    cap = min(sum(n for p, n in q.ask if p <= limit) // fee.lot, room // (limit * fee.lot + fee.fixed))
    if profile == "one":
        cap = min(cap, 1)
    while cap and cap * (reserve(cap, limit, fee) + fee.fixed) > room:
        cap -= 1
    return cap


# --- Exit decisions -----------------------------------------------------------

def adverse_level(ep):
    """EN559 C: never tighter than the return price, K beyond the broken edge."""
    if ep.side == 1:
        return min(ep.range_edge - ep.K, ep.return_price)
    return max(ep.range_edge + ep.K, ep.return_price)


def range_target(ep):
    return ep.range_edge + ep.side * (ep.range_high - ep.range_low)


def last_index(tape, clock):
    """Latest valid index receipt at or before a clock, without an age limit."""
    recv = tape.spot
    for back in (30, 600, 86400):
        rows = [y for y in tape.events(recv, clock - back, clock + 1e-9)
                if isfinite(y.trade) and y.trade > 0]
        if rows:
            return rows[-1]
    return None


def deadline_state(tape, ep, entry, units, fee, policy, initial_value):
    """EN560 state as of the check clock. Returns (request, detail)."""
    check = ep.break_clock + WINDOW
    reclaim = reclaim_state(tape, ep, through=check + 1e-9)
    if reclaim is not None:
        return False, dict(state="RECLAIMED", check=check, reclaim_clock=reclaim.recv)
    stamps = [ep.return_clock,
              *[y.recv for y in tape.events(tape.spot, ep.return_clock + 1e-9, check + 1e-9)], check]
    widest = max(b - a for a, b in zip(stamps, stamps[1:]))
    if tape.at(tape.spot, check) is None or widest > GAP:
        return False, dict(state="UNKNOWN_NO_DECISION", check=check, why="INDEX", widest_gap=widest)
    if policy == "deadline_damaged":
        current = value(tape.at(entry.token, check), units, fee)
        if current is None or initial_value is None:
            return False, dict(state="UNKNOWN_NO_DECISION", check=check, why="LIQUIDATION")
        if current >= initial_value:
            return False, dict(state="VALUE_NOT_DAMAGED", check=check, value=current,
                               entry_value=initial_value)
    return True, dict(state="REQUEST", check=check)


def manage(tape, thesis, entry, units, premium, buy_fee, fee, policy, episodes=None, flat=None):
    """C0 plus one named overlay. Output keys match the ancestor for c0."""
    if policy not in EXITS:
        raise ValueError(policy)
    flat = tape.spec.calendar.flat if flat is None else flat
    end = min(entry.recv + HOLD, flat)
    initial_value = value(entry, units, fee)
    ep = None
    if policy not in ("c0", "boundary_confirm"):
        ep = episodes[thesis.episode]
    boundary = thesis.boundary
    if policy == "adverse_confirm":
        boundary = adverse_level(ep)
    confirmed = policy in ("boundary_confirm", "adverse_confirm")
    deadline = policy in ("deadline_unproven", "deadline_damaged")
    detail = None
    check = None
    if deadline:
        check = ep.break_clock + WINDOW
        if check <= entry.recv:
            detail = dict(state="DEADLINE_NOT_APPLICABLE", check=check)
            check = None
    target = range_target(ep) if policy == "range_target" else None
    before = None
    if target is not None:
        row = last_index(tape, entry.recv)
        before = None if row is None else row.trade
        detail = dict(state="NO_POST_FILL_CROSS", level=target, side=thesis.side,
                      index_at_fill=before)
    if policy == "adverse_confirm":
        detail = dict(level=boundary, return_price=ep.return_price, edge=ep.range_edge, K=ep.K)
    pending = None
    missing = marks = 0

    def result(clock, reason):
        out = dict(decided=clock, reason=reason, usable_marks=marks, missing_depth_marks=missing,
                   noise_pairs=None, prior_noise=None)
        if policy not in ("c0", "boundary_confirm"):
            note = detail
            if deadline and note is None:
                note = dict(state="EXITED_BEFORE_CHECK", check=check)
            out["detail"] = note
        return out

    if confirmed and boundary is None:
        return result(None, "UNSUPPORTED_BOUNDARY")
    option_events = ((q.recv, 0, q) for q in tape.events(entry.token, entry.recv + 1e-9, end))
    needs_index = confirmed or target is not None
    market_events = (((x.recv, 1, x) for x in tape.events(tape.spot, entry.recv + 1e-9, end))
                     if needs_index else ())
    for when, kind, q in merge(option_events, market_events, key=lambda z: z[:2]):
        if check is not None and when > check:
            request, detail = deadline_state(tape, ep, entry, units, fee, policy, initial_value)
            at, check = check, None
            if request:
                return result(at, "DEADLINE_UNPROVEN")
        if kind == 1:
            x = q
            if target is not None:
                if isfinite(x.trade) and x.trade > 0:
                    if (before is not None and thesis.side * (before - target) < 0
                            and thesis.side * (x.trade - target) >= 0):
                        detail = detail | dict(state="CROSSED", cross_clock=when, price=x.trade)
                        return result(when, "RANGE_TARGET")
                    before = x.trade
                continue
            if not isfinite(x.trade):
                pending = None
                continue
            if thesis.side * (x.trade - boundary) >= 0:
                pending = None
                continue
            current = value(tape.at(entry.token, when), units, fee)
            if current is None:
                pending = None
                continue
            if (pending is not None and x.recv - pending.recv >= 1 and x.exch > pending.exch
                    and x.trade != pending.trade and initial_value is not None and current < initial_value):
                return result(when, "CONFIRMED_BOUNDARY")
            if pending is None:
                pending = x
            continue
        current = value(q, units, fee)
        if current is None:
            missing += 1
            pending = None
            continue
        marks += 1
        net = current - premium - buy_fee
        if 100 * net <= -35 * premium:
            return result(q.recv, "NET_STOP")
        if policy not in ("range_target", "no_target") and 2 * net >= premium:
            return result(q.recv, "NET_TARGET")
    if check is not None and check < end:
        request, detail = deadline_state(tape, ep, entry, units, fee, policy, initial_value)
        at, check = check, None
        if request:
            return result(at, "DEADLINE_UNPROVEN")
    return result(end, "FLAT" if end == flat else "H480")


def decide(tape, record, fee, policy, episodes=None):
    """Decision-only dry run on one frozen purchase. No sale is priced."""
    entry, legs = record["fill"]
    premium = sum(p * n for p, n in legs)
    return manage(tape, record["thesis"], entry, record["lots"] * fee.lot, premium,
                  fee.all(premium, True), fee, policy, episodes)


# --- Fills, sales and marks ----------------------------------------------------

def first_supported_ask(tape, cue, when, delay):
    """The first supported post-arrival packet of the TTL window."""
    arrival = when + delay
    last = tape.spec.calendar.last_sale
    for q in tape.events(cue.token, arrival, min(arrival + 2, last) + 1e-9):
        if q.recv <= when or q.packet <= cue.packet or q.recv > last or not q.ask:
            continue
        return q
    return None


def first_fill(tape, cue, when, delay, units, limit, depth, mode="ttl", commit=True):
    arrival = when + delay
    last = tape.spec.calendar.last_sale
    if mode == "first_packet":
        q = first_supported_ask(tape, cue, when, delay)
        if q is None:
            return None
        legs = depth.walk(q, True, units, limit, commit=commit)
        return (q, legs) if legs else None
    if mode != "ttl":
        raise ValueError(mode)
    for q in tape.events(cue.token, arrival, min(arrival + 2, last) + 1e-9):
        if q.recv <= when or q.packet <= cue.packet or q.recv > last:
            continue
        if legs := depth.walk(q, True, units, limit, commit=commit):
            return q, legs
    return None


def liquidate(tape, entry, key, remaining, decision, delay, depth, fee, bank):
    """One confirmed sale on the first later packet that takes the remainder."""
    orders = []
    last = tape.spec.calendar.last_sale
    arrival = decision["decided"] + delay
    for q in tape.events(entry.token, arrival, last + 1e-9):
        if q.recv <= decision["decided"] or q.recv > last:
            continue
        legs = depth.sell(q, remaining, fee.lot)
        if not legs:
            continue
        sold = sum(n for _, n in legs)
        sale_id = f"S{key}.{q.packet}"
        bank.record("sell_intent", sale_id, key, sold // fee.lot)
        assert depth.sell(q, remaining, fee.lot, commit=True) == legs
        gross = sum(p * n for p, n in legs)
        variable = fee.variable(gross, False)
        bank.record("sell_fill", sale_id, sold // fee.lot, gross, variable, fee.fixed)
        orders.append(order("SELL", key, q, decision["decided"], arrival, legs,
                            variable + fee.fixed, bank, decision["reason"]))
        remaining -= sold
        if not remaining:
            break
    return orders, remaining


def path_marks(tape, entry, units, fee, sales, cash, high):
    """Mark the supported remainder only; absent marks are counted separately."""
    last = tape.spec.calendar.last_sale
    final = sales[-1]["recv"] if sales and sum(x["units"] for x in sales) == units else last
    marks = missing = drawdown = 0
    at = 0
    depth = SellDepth()
    for q in tape.events(entry.token, entry.recv, final + 1e-9):
        while at < len(sales) and sales[at]["recv"] <= q.recv:
            sold = sales[at]
            cash += sold["premium"] - sold["fees"]
            units -= sold["units"]
            depth.sell(q, sold["units"], fee.lot, commit=True)
            at += 1
        legs = depth.sell(q, units, fee.lot) if units else []
        gross = sum(p * n for p, n in legs)
        mark = gross - fee.all(gross, False) if legs else None if units else 0
        if mark is None:
            missing += 1
            continue
        marks += 1
        equity = cash + mark
        high = max(high, equity)
        drawdown = max(drawdown, high - equity)
    return marks, missing, drawdown, high


# --- One account ---------------------------------------------------------------

class Book:
    def __init__(self, tape, fee, delay, profile, policy="c0", episodes=None,
                 fill_mode="ttl", excursions=None, tariff_name="ARCHIVED_PROXY"):
        if fee.lot != tape.spec.lot_units:
            raise ValueError("Fee lot differs from the dated lot")
        self.tape, self.fee, self.delay, self.profile = tape, fee, delay, profile
        self.policy, self.episodes, self.fill_mode = policy, episodes, fill_mode
        self.excursions = excursions
        self.bank = Ledger(OPENING, ALLOWANCE, "FIFO_LOT", 1, fee.fixed, tariff_name, "NFO")
        self.buy_depth, self.sell_depth = Depth(), SellDepth()
        self.refused = Counter()
        self.orders, self.trace, self.held = [], [], []
        self.peak = self.count = 0
        self.high = OPENING
        self.observed = self.unknown = self.drawdown = 0
        self.ready = self.reset = tape.spec.calendar.entry_open
        self.consumed = []
        self.halted = False

    def admissible(self, cue):
        return cue.clock >= self.ready and cue.anchor >= self.reset

    def attempt(self, thesis, record=None, extra=None):
        """One cue at its decision clock. Returns the admission status."""
        tape, fee, cue = self.tape, self.fee, thesis.cue
        calendar = tape.spec.calendar
        q = tape.at(cue.token, cue.clock)
        if not usable(q) or not calendar.entry_open <= cue.clock < calendar.entry_end:
            self.refused["NO_QUOTE_OR_WINDOW"] += 1
            return "NO_QUOTE_OR_WINDOW"
        limit = cue.limit
        amounts = self.bank.amounts()
        room = min(amounts["free"], ALLOWANCE - amounts["used"])
        lots = size(q, limit, fee, room, self.profile) if q.ask[0][0] <= limit else 0
        if record is not None:
            lots = record["lots"]
        if not lots:
            self.refused["SIZE_CASH_DEPTH_OR_LIMIT"] += 1
            return "ABOVE_LIMIT" if q.ask[0][0] > limit else "SIZE_CASH_OR_DEPTH"
        self.count += 1
        key = str(self.count)
        units = lots * fee.lot
        self.bank.record("buy_intent", "B" + key, key, lots, reserve(lots, limit, fee))
        self.peak = max(self.peak, self.bank.amounts()["used"])
        if self.excursions is not None:
            self.consumed.append(self.excursions[thesis.episode])
        got = record["fill"] if record else first_fill(
            tape, cue, cue.clock, self.delay, units, limit, self.buy_depth, self.fill_mode)
        row = dict(key=key, cue=asdict(cue), episode=thesis.episode, side=thesis.side,
                   boundary=thesis.boundary, midpoint=thesis.midpoint, cross=thesis.cross,
                   decision=cue.clock, arrival=cue.clock + self.delay, ttl=cue.clock + self.delay + 2,
                   lots=lots, limit=limit, result="NONFILL" if got is None else "FUNDED")
        if extra:
            row |= extra
        if self.excursions is not None:
            row["excursion"] = self.excursions[thesis.episode]
        self.trace.append(row)
        if got is None:
            self.bank.record("cancel", "B" + key)
            self.ready = self.reset = row["ttl"]
            self.refused["ENTRY_NONFILL"] += 1
            return "NONFILL"
        self.held.append(dict(thesis=thesis, lots=lots, fill=got))
        entry, legs = got
        premium = sum(p * n for p, n in legs)
        buy_fee = fee.all(premium, True)
        self.bank.record("buy_fill", "B" + key, lots, premium, buy_fee)
        self.orders.append(order("BUY", key, entry, cue.clock, row["arrival"], legs, buy_fee, self.bank))
        cash_after_buy = self.bank.cash
        decision = manage(tape, thesis, entry, units, premium, buy_fee, fee, self.policy, self.episodes)
        row["exit"] = decision
        if decision["decided"] is None:
            raise ValueError("Unsupported exit decision in a priced book")
        sold, residue = liquidate(tape, entry, key, units, decision, self.delay,
                                  self.sell_depth, fee, self.bank)
        self.orders.extend(sold)
        marks, missing, dd, self.high = path_marks(tape, entry, units, fee, sold, cash_after_buy, self.high)
        self.observed += marks
        self.unknown += missing
        self.drawdown = max(self.drawdown, dd)
        if residue:
            self.refused["UNRESOLVED_EXIT"] += 1
            self.halted = True
            return "UNRESOLVED"
        self.reset = sold[-1]["recv"]
        self.ready = self.reset + 60
        return "FUNDED"

    def result(self):
        bank = self.bank
        open_lots = sum(len(c.lots) for c in bank.campaigns.values())
        realized = sum(c.realized for c in bank.campaigns.values())
        sweep = max(realized, 0) // 2 if not open_lots else 0
        return dict(opening=OPENING, cash=bank.cash, realized_net=realized,
                    open_lots=open_lots, risk_peak=self.peak, trace=self.trace, orders=self.orders,
                    gross_premium_flow=sum(o["premium"] * (1 if o["side"] == "SELL" else -1)
                                           for o in self.orders),
                    total_fees=sum(o["fees"] for o in self.orders), final_risk=bank.amounts(),
                    retained_cash=bank.cash - sweep, sweep=sweep, drawdown=self.drawdown,
                    observed_marks=self.observed, unknown_marks=self.unknown,
                    attempts=dict(self.refused),
                    journal=bank.snapshot(),
                    closed_campaigns=sum(not c.lots for c in bank.campaigns.values()))

    STATE = ("peak", "count", "high", "observed", "unknown", "drawdown", "ready", "reset", "halted")

    def snapshot(self):
        """Restartable account state between campaigns (JSON serializable)."""
        return dict(bank=self.bank.snapshot(), buy_depth=depth_state(self.buy_depth),
                    sell_depth=depth_state(self.sell_depth), refused=dict(self.refused),
                    orders=self.orders, trace=self.trace, consumed=self.consumed,
                    scalars={k: getattr(self, k) for k in self.STATE})

    def restore(self, saved):
        self.bank = Ledger.restore(saved["bank"])
        self.buy_depth = restore_depth(Depth, saved["buy_depth"])
        self.sell_depth = restore_depth(SellDepth, saved["sell_depth"])
        self.refused = Counter(saved["refused"])
        self.orders, self.trace = list(saved["orders"]), list(saved["trace"])
        self.consumed = list(saved["consumed"])
        for key, item in saved["scalars"].items():
            setattr(self, key, item)


def replay(tape, entries, fee, delay, profile, *, policy="c0", episodes=None,
           fill_mode="ttl", excursions=None, purchases=None):
    """Event-driven dispatch in generator order."""
    book = Book(tape, fee, delay, profile, policy, episodes, fill_mode, excursions)
    fixed = iter(purchases) if purchases is not None else None
    if purchases is not None:
        entries = (row["thesis"] for row in purchases)
    for thesis in entries:
        if fixed is None and not book.admissible(thesis.cue):
            book.refused["BUSY_COOLDOWN_OR_PRIOR_ANCHOR"] += 1
            continue
        if book.count == MAX_INTENTS:
            break
        if excursions is not None and excursions[thesis.episode] in book.consumed:
            book.refused["DEDUP_CONSUMED"] += 1
            continue
        book.attempt(thesis, next(fixed) if fixed is not None else None)
        if book.halted:
            break
    return book.result(), book.held


def paired(tape, record, fee, delay, policy="c0", episodes=None):
    """One identical purchase in a reset single-campaign book."""
    return replay(tape, [], fee, delay, "one", policy=policy, episodes=episodes,
                  purchases=[record])[0]


# --- EN562 retained-state schedule ----------------------------------------------

def next_check(clock, period, phase):
    return phase + period * ceil((clock - phase) / period)


class Scheduler:
    """Retain generator state; submit only at scheduled checks. Single latch."""

    def __init__(self, book, period, phase):
        self.book, self.period, self.phase = book, period, phase
        self.pending = None
        self.log = []

    def note(self, thesis, status, check=None):
        self.log.append(dict(episode=thesis.episode, token=thesis.cue.token,
                             source_clock=thesis.cue.clock, anchor=thesis.cue.anchor,
                             check=check, status=status))

    def advance(self, until):
        """Run the latched check strictly before a later receipt is ingested."""
        if self.pending is not None and self.pending[0] < until:
            self.fire()

    def feed(self, thesis):
        cue = thesis.cue
        self.advance(cue.clock)
        if self.book.halted:
            self.note(thesis, "BOOK_HALTED")
            return
        if self.pending is not None:
            self.note(thesis, "SHADOWED_BY_LATCH", self.pending[0])
            return
        if not self.book.admissible(cue):
            self.book.refused["BUSY_COOLDOWN_OR_PRIOR_ANCHOR"] += 1
            self.note(thesis, "BUSY_COOLDOWN_OR_PRIOR_ANCHOR")
            return
        if self.book.count == MAX_INTENTS:
            self.note(thesis, "SIX_INTENT_CAP")
            return
        self.pending = (next_check(cue.clock, self.period, self.phase), thesis)

    def fire(self):
        check, thesis = self.pending
        self.pending = None
        calendar = self.book.tape.spec.calendar
        if check >= calendar.entry_end:
            status = "AFTER_ENTRY_WINDOW"
        elif check >= thesis.cue.anchor + WINDOW:
            status = "EXPIRED_AT_CHECK"
        else:
            q = self.book.tape.at(thesis.cue.token, check)
            if not usable(q):
                status = "STALE_AT_CHECK"
            else:
                submitted = replace(thesis, cue=replace(thesis.cue, clock=check, packet=q.packet),
                                    opposite=None)
                status = self.book.attempt(submitted, extra=dict(source_clock=thesis.cue.clock,
                                                                 source_packet=thesis.cue.packet))
                if status == "ABOVE_LIMIT":
                    status = "ABOVE_CEILING_AT_CHECK"
        if status in ("AFTER_ENTRY_WINDOW", "EXPIRED_AT_CHECK", "STALE_AT_CHECK"):
            self.book.refused[status] += 1
        self.note(thesis, status, check)

    def finish(self):
        self.advance(inf)

    def snapshot(self):
        pending = None
        if self.pending is not None:
            check, thesis = self.pending
            pending = [check, dict(cue=asdict(thesis.cue), episode=thesis.episode, side=thesis.side,
                                   boundary=thesis.boundary, midpoint=thesis.midpoint,
                                   cross=thesis.cross)]
        return dict(pending=pending, log=self.log, book=self.book.snapshot(),
                    period=self.period, phase=self.phase)

    def restore(self, saved):
        self.book.restore(saved["book"])
        self.log = list(saved["log"])
        self.period, self.phase = saved["period"], saved["phase"]
        self.pending = None
        if saved["pending"] is not None:
            check, row = saved["pending"]
            thesis = Thesis(Cue(**row["cue"]), row["episode"], row["side"], row["boundary"],
                            row["midpoint"], row["cross"], None)
            self.pending = (check, thesis)


def scheduled(tape, entries, fee, delay, profile, period, phase):
    book = Book(tape, fee, delay, profile)
    clock = Scheduler(book, period, phase)
    for thesis in entries:
        clock.feed(thesis)
    clock.finish()
    result = book.result()
    result["schedule"] = dict(period=period, phase=phase, log=clock.log)
    return result, book.held


# --- Pure +5 rupee per order stress with frozen intents --------------------------

def reprice(tape, row, fee, extra=500):
    """Same intents, quantities, packets and decisions at a higher order fee."""
    stressed = fee.plus(extra)
    lot = fee.lot
    bank = Ledger(row["opening"], ALLOWANCE, "FIFO_LOT", 1, stressed.fixed, "PURE_PLUS5_FROZEN", "NFO")
    orders, trace, receipts = [], [], []
    peak, high = 0, row["opening"]
    observed = unknown = drawdown = 0
    for intent in row["trace"]:
        key, lots, limit = intent["key"], intent["lots"], intent["limit"]
        higher = reserve(lots, limit, stressed)
        amounts = bank.amounts()
        room = min(amounts["free"], ALLOWANCE - amounts["used"])
        feasible = bank.can_buy(key, lots, higher)
        receipts.append(dict(key=key, lots=lots, limit=limit, base_reserve=reserve(lots, limit, fee),
                             stressed_reserve=higher, required=lots * (higher + stressed.fixed),
                             room=room, feasible=feasible))
        note = dict(intent)
        if not feasible:
            note["result"] = "REFUSED_HIGHER_RESERVE"
            note.pop("exit", None)
            trace.append(note)
            continue
        trace.append(note)
        bank.record("buy_intent", "B" + key, key, lots, higher)
        peak = max(peak, bank.amounts()["used"])
        buys = [o for o in row["orders"] if o["key"] == key and o["side"] == "BUY"]
        if not buys:
            bank.record("cancel", "B" + key)
            continue
        buy, = buys
        assert buy["fees"] == fee.all(buy["premium"], True)
        bank.record("buy_fill", "B" + key, lots, buy["premium"], buy["fees"] + extra)
        orders.append(dict(buy, fees=buy["fees"] + extra, cash=bank.cash, risk=bank.amounts()["used"]))
        cash_after_buy = bank.cash
        sales = []
        for sale in (o for o in row["orders"] if o["key"] == key and o["side"] == "SELL"):
            count = sale["units"] // lot
            sale_id = f"S{key}.{sale['packet']}"
            variable = sale["fees"] - fee.fixed
            assert variable == fee.variable(sale["premium"], False)
            bank.record("sell_intent", sale_id, key, count)
            bank.record("sell_fill", sale_id, count, sale["premium"], variable, stressed.fixed)
            sales.append(dict(sale, fees=sale["fees"] + extra, cash=bank.cash,
                              risk=bank.amounts()["used"]))
        orders.extend(sales)
        entry = tape.row(buy["token"], buy["packet"])
        marks, missing, dd, high = path_marks(tape, entry, buy["units"], stressed, sales,
                                              cash_after_buy, high)
        observed += marks
        unknown += missing
        drawdown = max(drawdown, dd)
    open_lots = sum(len(c.lots) for c in bank.campaigns.values())
    realized = sum(c.realized for c in bank.campaigns.values())
    sweep = max(realized, 0) // 2 if not open_lots else 0
    return dict(opening=row["opening"], cash=bank.cash, realized_net=realized, open_lots=open_lots,
                risk_peak=peak, trace=trace, orders=orders,
                gross_premium_flow=sum(o["premium"] * (1 if o["side"] == "SELL" else -1) for o in orders),
                total_fees=sum(o["fees"] for o in orders), final_risk=bank.amounts(),
                retained_cash=bank.cash - sweep, sweep=sweep, drawdown=drawdown,
                observed_marks=observed, unknown_marks=unknown, attempts={},
                journal=bank.snapshot(), closed_campaigns=sum(not c.lots for c in bank.campaigns.values()),
                fee_treatment="PURE_PLUS5_FROZEN",
                feasibility=dict(intents=len(receipts),
                                 refused=sum(not r["feasible"] for r in receipts), receipts=receipts))
