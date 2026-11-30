"""Single-wallet, whole-lot expiry replay. All money fields are integer paise."""
from collections import Counter
from dataclasses import asdict, dataclass
from heapq import merge
from math import inf, isfinite, nextafter
from types import MappingProxyType

from .capital import Ledger
from .evidence import usable


@dataclass(frozen=True)
class Settings:
    delay: float
    sizing: str = "one"
    hold: float = 480
    ttl: float = 2
    cooldown: float = 60
    max_intents: int = 6
    stop_percent: int = 35
    target_percent: int | None = 50
    fill_mode: str = "ttl"
    sale_mode: str = "whole"
    exit_same_receipt_batch: bool = False
    opening: int = 3_000_000
    allowance: int = 1_000_000

    def __post_init__(self):
        if (not all(isfinite(n) and n >= 0 for n in (self.delay, self.cooldown, self.hold, self.ttl))
                or not self.hold or not self.ttl):
            raise ValueError("Invalid replay durations")
        if self.sizing not in ("one", "full") or self.fill_mode not in ("ttl", "first_packet"):
            raise ValueError("Unknown entry execution contract")
        if type(self.exit_same_receipt_batch) is not bool or self.sale_mode not in ("whole", "sliced"):
            raise ValueError("Unknown sale execution contract")
        ints = (self.max_intents, self.stop_percent, self.opening, self.allowance)
        if (any(type(x) is not int for x in ints) or not 1 <= self.max_intents <= 6
                or not 0 < self.stop_percent <= 100 or not 0 < self.allowance <= self.opening <= 3_000_000
                or self.allowance > 1_000_000):
            raise ValueError("Invalid session risk or stop contract")
        if self.target_percent is not None and (type(self.target_percent) is not int or self.target_percent <= 0):
            raise ValueError("Invalid profit target")


@dataclass(frozen=True)
class Intent:
    token: int
    limit: int
    label: str
    anchor: float | None = None
    boundary: float | None = None
    direction: int = 0
    entry_deadline: float | None = None

    def __post_init__(self):
        if self.entry_deadline is not None and (
            type(self.entry_deadline) not in (int, float) or not isfinite(self.entry_deadline)
            or self.entry_deadline < 0
        ):
            raise ValueError("Entry deadline must be a finite session clock")


@dataclass(frozen=True)
class Cue:
    clock: float
    packet: int
    intent: Intent


@dataclass(frozen=True)
class Position:
    cue: Cue
    entry: object
    units: int
    premium: int
    fee: int
    initial_sale_value: int | None


@dataclass(frozen=True)
class View:
    """Read-only as-of market view supplied to trusted family callbacks."""

    _tape: object
    clock: float
    event: object = None

    @property
    def spot(self):
        return self._tape.spot

    @property
    def future(self):
        return self._tape.future

    @property
    def tick(self):
        return self._tape.spec.tick_paise

    @property
    def calendar(self):
        return self._tape.spec.calendar

    @property
    def options(self):
        return MappingProxyType({
            t: MappingProxyType(m) for t, m in self._tape.options.items()
            if self._tape.registration[t] < self.clock or self.event is not None and self.event.token == t
        })

    def quote(self, token):
        if self.event is not None:
            if token == self.event.token:
                return self.event
            # Receive timestamps can tie across instruments without a global sequence.
            return self._tape.at(token, self.clock, strict=True)
        return self._tape.at(token, self.clock, strict=True)

    def history(self, token, lookback):
        if not isfinite(lookback) or lookback <= 0:
            raise ValueError("History needs a positive finite lookback")
        for row in self._tape.events(token, self.clock - lookback, nextafter(self.clock, inf)):
            if (row.recv < self.clock or self.event is not None and token == self.event.token
                    and row.packet <= self.event.packet):
                yield row

    def bars(self, token):
        return MappingProxyType(self._tape.completed_bars(token, int(self.clock)))

    def recent_bars(self, token, width, count):
        """OHLC of received LTP samples, with incomplete intervals omitted."""
        return self._tape.recent_bars(token, self.clock, width, count)


class Depth:
    """Debit visible liquidity across fills while the displayed level is unchanged."""

    def __init__(self):
        self._books = {}

    def walk(self, quote, buy, units, lot, *, limit=None, partial=False, commit=False):
        key = quote.token, buy
        packet, old = self._books.get(key, (-1, {}))
        if quote.packet < packet:
            raise ValueError("Depth used out of receipt order")
        if quote.packet != packet:
            book = quote.ask if buy else quote.bid
            levels = {p: (n, old[p][1] if p in old and old[p][0] == n else 0) for p, n in book}
            self._books[key] = quote.packet, levels
        else:
            levels = old
        eligible = [(p, n - used) for p, (n, used) in levels.items() if limit is None or p <= limit]
        available = sum(n for _, n in eligible) // lot * lot
        if units > available and not partial:
            return []
        remaining = min(units, available)
        fills = []
        for price, capacity in eligible:
            filled = min(capacity, remaining)
            if filled:
                fills.append((price, filled))
                if commit:
                    displayed, used = levels[price]
                    levels[price] = (displayed, used + filled)
                remaining -= filled
            if not remaining:
                break
        return fills


def premium(levels):
    return sum(p * n for p, n in levels)


def sell_value(q, units, tariff):
    if q is None:
        return None
    legs = Depth().walk(q, False, units, tariff.lot)
    gross = premium(legs)
    return gross - tariff.all(gross, False) if legs else None


def reserve(lots, limit, tariff):
    maximum = lots * limit * tariff.lot
    return (maximum + tariff.all(maximum, True) + lots - 1) // lots


def size(q, limit, tariff, room, sizing):
    cap = min(sum(n for p, n in q.ask if p <= limit) // tariff.lot, room // (limit * tariff.lot))
    if sizing == "one":
        cap = min(cap, 1)
    while cap and cap * (reserve(cap, limit, tariff) + tariff.fixed) > room:
        cap -= 1
    return cap


def confirmed_boundary(position):
    """Bind the EN541 confirmation rule to the entry's original signed boundary."""
    boundary = position.cue.intent.boundary
    direction = position.cue.intent.direction
    if boundary is None or direction not in (-1, 1):
        raise ValueError("Boundary exit requires a frozen signed boundary")
    prior = None

    def check(view, q, value):
        nonlocal prior
        if q.token != view.spot:
            if value is None:
                prior = None
            return None
        if not isfinite(q.trade) or direction * (q.trade - boundary) >= 0 or value is None:
            prior = None
        elif (prior is not None and q.recv - prior.recv >= 1 and q.exch > prior.exch
              and q.trade != prior.trade and position.initial_sale_value is not None
              and value < position.initial_sale_value):
            return "CONFIRMED_BOUNDARY"
        elif prior is None:
            prior = q
        return None
    return check

def _packets(tape, tokens, start, stop):
    streams = (tape.events(token, start, stop) for token in dict.fromkeys(tokens))
    return merge(*streams, key=lambda q: q.recv)


class Book:
    def __init__(self, tape, settings, *, exit_tokens=(), exit_policy=None):
        self.tape, self.settings = tape, settings
        self.fee = tape.spec.tariff
        self.calendar = tape.spec.calendar
        if settings.delay >= self.calendar.last_sale - self.calendar.flat:
            raise ValueError("Liquidation clock must leave arrival headroom")
        self.exit_tokens, self.exit_policy = tuple(exit_tokens), exit_policy
        if any(t not in tape.meta for t in self.exit_tokens):
            raise ValueError("Unknown exit event token")
        self.bank = Ledger(settings.opening, settings.allowance, "FIFO_LOT", 1, self.fee.fixed,
                           self.fee.label, tape.spec.underlying)
        self.buys, self.sells = Depth(), Depth()
        self.orders, self.trace = [], []
        self.refused = Counter()
        self.ready = self.reset = self.calendar.entry_open
        self.previous, self.peak, self.halted = -inf, 0, False
        self.watermark = settings.opening
        self.drawdown = self.observed_marks = self.unknown_marks = 0

    def _record(self, side, key, q, decision, arrival, levels, fees, reason=None):
        self.orders.append(dict(side=side, key=key, token=q.token, packet=q.packet, recv=q.recv,
                                exch=q.exch, decision=decision, arrival=arrival, levels=levels, reason=reason,
                                premium=premium(levels), units=sum(n for _, n in levels), fees=fees,
                                cash=self.bank.cash, risk=self.bank.amounts()["used"]))

    def attempt(self, cue, *, matched_lots=None):
        intent, when = cue.intent, cue.clock
        anchor = when if intent.anchor is None else intent.anchor
        if not isfinite(when) or when < self.previous or not isfinite(anchor) or anchor > when:
            raise ValueError("Cue or anchor is out of causal order")
        self.previous = when
        if not self.calendar.entry_open <= when < self.calendar.entry_end:
            self.refused["ENTRY_WINDOW"] += 1
            return
        if when < self.ready or anchor < self.reset:
            self.refused["BUSY_COOLDOWN_OR_PRIOR_ANCHOR"] += 1
            return
        if (intent.token not in self.tape.options or type(intent.limit) is not int
                or intent.limit <= 0 or intent.limit % self.tape.spec.tick_paise or not intent.label):
            raise ValueError("Intent requires a registered option, tick-valid ceiling and label")
        q = self.tape.row(intent.token, cue.packet)
        if not usable(q) or not q.exch <= q.recv <= when or when - q.exch > 2:
            self.refused["NO_FRESH_DECISION_QUOTE"] += 1
            return
        amounts = self.bank.amounts()
        room = min(amounts["free"], self.settings.allowance - amounts["used"])
        lots = size(q, intent.limit, self.fee, room, self.settings.sizing)
        if matched_lots is not None:
            if type(matched_lots) is not int or not 0 < matched_lots <= lots:
                raise ValueError("Matched purchase exceeds visible or affordable lots")
            lots = matched_lots
        if not lots:
            self.refused["SIZE_CASH_DEPTH_OR_LIMIT"] += 1
            return

        key = str(len(self.trace) + 1)
        units = lots * self.fee.lot
        arrival = when + self.settings.delay
        ttl = min(arrival + self.settings.ttl, self.calendar.flat)
        if intent.entry_deadline is not None:
            ttl = min(ttl, intent.entry_deadline)
        if arrival > ttl or intent.entry_deadline is not None and when >= intent.entry_deadline:
            self.refused["NO_ENTRY_HEADROOM"] += 1
            return
        self.bank.record("buy_intent", "B" + key, key, lots, reserve(lots, intent.limit, self.fee))
        self.peak = max(self.peak, self.bank.amounts()["used"])
        recorded = asdict(cue)
        if intent.entry_deadline is None:
            del recorded["intent"]["entry_deadline"]
        row = dict(key=key, cue=recorded, decision=when, arrival=arrival, ttl=ttl,
                   lots=lots, limit=intent.limit, result="NONFILL")
        self.trace.append(row)
        for quote in self.tape.events(intent.token, arrival, nextafter(ttl, inf)):
            if quote.recv <= when or quote.packet <= cue.packet or not quote.ask:
                continue
            legs = self.buys.walk(quote, True, units, self.fee.lot, limit=intent.limit, commit=True)
            if legs:
                cost = premium(legs)
                fees = self.fee.all(cost, True)
                self.bank.record("buy_fill", "B" + key, lots, cost, fees)
                self._record("BUY", key, quote, when, arrival, legs, fees)
                position = Position(cue, quote, units, cost, fees, sell_value(quote, units, self.fee))
                row["result"] = "FUNDED"
                self._exit(key, position, row)
                return
            if self.settings.fill_mode == "first_packet":
                break
        self.bank.record("cancel", "B" + key)
        self.ready = self.reset = ttl
        self.refused["ENTRY_NONFILL"] += 1

    def _exit(self, key, position, row):
        entry, units = position.entry, position.units
        end = min(entry.recv + self.settings.hold, self.calendar.flat)
        if end < entry.recv:
            raise ValueError("Purchase after liquidation request clock")
        check = self.exit_policy(position) if self.exit_policy is not None else None
        reason = "FLAT" if end == self.calendar.flat else f"H{self.settings.hold:g}"
        marks = missing = 0
        for q in _packets(self.tape, (entry.token, *self.exit_tokens), nextafter(entry.recv, inf), end):
            view = View(self.tape, q.recv, q)
            option = q if q.token == entry.token else self.tape.at(
                entry.token, q.recv, strict=not self.settings.exit_same_receipt_batch)
            value = sell_value(option, units, self.fee)
            if q.token == entry.token:
                if value is None:
                    missing += 1
                else:
                    marks += 1
                    net = value - position.premium - position.fee
                    if 100 * net <= -self.settings.stop_percent * position.premium:
                        end, reason = q.recv, "NET_STOP"
                        break
                    target = self.settings.target_percent
                    if target is not None and 100 * net >= target * position.premium:
                        end, reason = q.recv, "NET_TARGET"
                        break
            if check is not None and (request := check(view, q, value)):
                end, reason = q.recv, request
                break

        row["exit"] = dict(decided=end, reason=reason, usable_marks=marks, missing_depth_marks=missing)
        arrival = end + self.settings.delay
        first_sale, cash = len(self.orders), self.bank.cash
        for q in self.tape.events(entry.token, arrival, nextafter(self.calendar.last_sale, inf)):
            if q.recv <= end:
                continue
            legs = self.sells.walk(q, False, units, self.fee.lot,
                                   partial=self.settings.sale_mode == "sliced", commit=True)
            if not legs:
                continue
            sold = sum(n for _, n in legs)
            sale = f"S{key}.{q.packet}"
            gross = premium(legs)
            variable = self.fee.variable(gross, False)
            self.bank.record("sell_intent", sale, key, sold // self.fee.lot)
            self.bank.record("sell_fill", sale, sold // self.fee.lot, gross, variable, self.fee.fixed)
            self._record("SELL", key, q, end, arrival, legs, variable + self.fee.fixed, reason)
            units -= sold
            if not units:
                self.reset, self.ready = q.recv, q.recv + self.settings.cooldown
                break
        if units:
            self.halted = True
            self.refused["UNRESOLVED_EXIT"] += 1
        self._mark_path(position, cash, self.orders[first_sale:], units)

    def _mark_path(self, position, cash, sales, residue):
        entry, units = position.entry, position.units
        last = self.calendar.last_sale if residue else sales[-1]["recv"]
        depth = Depth()
        sold_by_packet = {x["packet"]: x for x in sales}
        for q in self.tape.events(entry.token, entry.recv, nextafter(last, inf)):
            if q.packet < entry.packet:
                continue
            sold = sold_by_packet.get(q.packet)
            if sold is not None:
                cash += sold["premium"] - sold["fees"]
                units -= sold["units"]
                depth.walk(q, False, sold["units"], self.fee.lot, commit=True)
            legs = depth.walk(q, False, units, self.fee.lot) if units else []
            if not legs and units:
                self.unknown_marks += 1
                continue
            self.observed_marks += 1
            gross = premium(legs)
            equity = cash + (gross - self.fee.all(gross, False) if units else 0)
            self.watermark = max(self.watermark, equity)
            self.drawdown = max(self.drawdown, self.watermark - equity)

    def result(self):
        result = account_result(self.bank, self.orders, self.trace, self.refused, self.peak)
        return result | dict(drawdown=self.drawdown, observed_marks=self.observed_marks,
                             unknown_marks=self.unknown_marks)


def account_result(bank, orders, trace, refused, peak):
    campaigns = bank.campaigns.values()
    open_lots = sum(len(c.lots) for c in campaigns)
    realized = sum(c.realized for c in campaigns)
    sweep = max(realized, 0) // 2 if not open_lots else 0
    return dict(opening=bank.opening, cash=bank.cash, realized_net=realized,
                open_lots=open_lots, risk_peak=peak, trace=trace, orders=orders,
                gross_premium_flow=sum(x["premium"] * (1 if x["side"] in ("SELL", "SETTLE") else -1)
                                       for x in orders),
                total_fees=sum(x["fees"] for x in orders), final_risk=bank.amounts(),
                retained_cash=bank.cash - sweep, sweep=sweep, attempts=dict(refused),
                journal=bank.snapshot(), closed_campaigns=sum(not c.lots for c in campaigns))


def replay_cues(tape, cues, settings, *, exit_tokens=(), exit_policy=None):
    """Run precomputed dated cues. Use this only for audited/frozen sources."""
    book = Book(tape, settings, exit_tokens=exit_tokens, exit_policy=exit_policy)
    iterator = iter(cues)
    while not book.halted and len(book.trace) < settings.max_intents:
        cue = next(iterator, None)
        if cue is None:
            break
        book.attempt(cue)
    return book.result()


def decisions(tape, enter, *, tokens=(), period=None, phase=0, first=None):
    """Generate causal cues. No access to future quotes or the execution wallet."""
    calendar = tape.spec.calendar
    start = calendar.entry_open if first is None else first
    if type(start) is not int or not 0 <= start <= calendar.entry_open:
        raise ValueError("Decision warmup must begin on-session before or at entry open")
    if period is not None:
        if (tokens or type(period) is not int or period <= 0 or type(phase) is not int
                or not 0 <= phase < period):
            raise ValueError("Use positive integer polling with a valid phase, or named event tokens")
        clocks = ((t, None) for t in range(start + (phase - start) % period, calendar.entry_end, period))
    else:
        if not tokens or any(t not in tape.meta for t in tokens):
            raise ValueError("Declare registered event tokens")
        clocks = ((q.recv, q) for q in _packets(tape, tokens, start, calendar.entry_end))
    for clock, q in clocks:
        view = View(tape, clock, q)
        intent = enter(view)
        if intent is not None and clock >= calendar.entry_open:
            if not isinstance(intent, Intent) or intent.token not in tape.options:
                raise ValueError("Policy returned an invalid option intent")
            quote = view.quote(intent.token)
            yield Cue(clock, quote.packet if quote is not None else -1, intent)


def replay(tape, settings, enter, *, tokens=(), period=None, phase=0, first=None,
           exit_tokens=(), exit_policy=None):
    return replay_cues(tape, decisions(tape, enter, tokens=tokens, period=period, phase=phase, first=first),
                        settings, exit_tokens=exit_tokens, exit_policy=exit_policy)


PURCHASE_FIELDS = ("side", "token", "packet", "recv", "exch", "decision",
                   "arrival", "levels", "fees", "premium", "units")


def matched_purchase(tape, settings, attempt, paid, *, exit_tokens=(), exit_policy=None):
    """Replay one archived purchase in a fresh book and require the same actual buy."""
    trace = attempt["cue"]
    cue = Cue(trace["clock"], trace["packet"], Intent(**trace["intent"]))
    book = Book(tape, settings, exit_tokens=exit_tokens, exit_policy=exit_policy)
    book.attempt(cue, matched_lots=attempt["lots"])
    result = book.result()
    if not result["orders"]:
        raise ValueError("Frozen purchase has no supported fill in the reset book")
    buy = result["orders"][0]
    for field in PURCHASE_FIELDS:
        left, right = buy[field], paid[field]
        if field == "levels":
            left, right = list(map(tuple, left)), list(map(tuple, right))
        if left != right:
            raise ValueError(f"Matched purchase differs: {field}")
    return result
