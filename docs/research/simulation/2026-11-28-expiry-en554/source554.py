"""EN527 source port with immutable serialized episode state, plus cue variants.

The control flow of sources49.structural for EN527 is unchanged. The old
`boundary` field keeps its meaning (for the plain retest it is the return
price). Episode records add the distinct fields EN555-EN561 need. Every
function reads only receipts at or before the clock it decides on, except the
bounded forward scans that define a later cue.
"""
from collections import Counter
from dataclasses import asdict, dataclass, replace
from math import isfinite

from adapter554 import ceiling, usable
from dispatch46 import Cue

ROOM = 1_000_000
ARMS = ("break", "retest", "retest_bid")
WINDOW = 120


@dataclass(frozen=True)
class Thesis:
    cue: Cue
    episode: str
    side: int
    boundary: float | None = None
    midpoint: float | None = None
    cross: float | None = None
    opposite: Cue | None = None


@dataclass(frozen=True)
class Cross:
    """Every break the registered generator emits, with or without a quote."""
    side: int
    packet: int
    clock: float
    price: float
    high: float
    low: float


@dataclass(frozen=True)
class Episode:
    episode: str
    side: int
    selection_clock: int
    selection_spot_packet: int
    token: int
    selection_quote_packet: int
    range_high: float
    range_low: float
    range_edge: float
    atr_at_break: float
    K: float
    prior_packet: int
    prior_price: float
    break_packet: int
    break_clock: float
    break_exch: int
    break_price: float
    realized_displacement: float
    break_limit: int
    break_quote_packet: int
    window_end: float
    expiry_clock: float
    return_packet: int | None = None
    return_clock: float | None = None
    return_exch: int | None = None
    return_price: float | None = None
    return_quote_packet: int | None = None


@dataclass
class Source:
    arms: dict
    episodes: dict
    crosses: list
    stats: Counter


def friction(q, fee):
    bid, ask = q.bid[0][0], q.ask[0][0]
    costs = fee.all(ask * fee.lot, True) + fee.all(bid * fee.lot, False)
    return ask - bid + (costs + fee.lot - 1) // fee.lot


def make(tape, q, clock, anchor, reason, limit=None):
    return Cue(q.token, clock, q.packet, anchor, reason,
               ceiling(q, tape.spec.tick_paise) if limit is None else limit)


def menu(tape, clock, spot, fee, width=1, room=ROOM):
    increment = tape.spec.strike_increment
    span = tape.spec.otm_strikes * increment
    atm = round(spot / increment) * increment
    out = {}
    for side, right in ((1, "CE"), (-1, "PE")):
        available = []
        for token, meta in tape.options.items():
            offset = (meta["strike"] - atm) * side
            if meta["type"] != right or not 0 < offset <= span:
                continue
            q = tape.at(token, clock, strict=True)
            if not usable(q):
                continue
            limit = ceiling(q, tape.spec.tick_paise)
            if (sum(size for price, size in q.ask if price <= limit) >= tape.spec.lot_units
                    and fee.reserve(limit) <= room):
                available.append((offset, token, q))
        out[side] = [q for _, _, q in sorted(available)[:width]]
    return out


def opposite_at(tape, other, now, anchor, reason):
    if other is None:
        return None
    q = tape.at(other.token, now)
    return make(tape, q, now, anchor, reason) if usable(q) else None


def warmup(tape, start, size):
    bars = tape.completed_bars(tape.spot)
    keys = range(start // 60 - size + 1, start // 60 + 1)
    if not all(k in bars for k in keys):
        return None
    return [bars[k] for k in keys]


def generate(tape, fee):
    """Port of sources49.structural(..., "EN527", ...) with episode capture."""
    calendar = tape.spec.calendar
    stats = Counter()
    output = {name: [] for name in ARMS}
    episodes, crosses = {}, []
    start, stop = calendar.entry_open, calendar.entry_end
    next_episode = start
    for now in range(start, stop, 60):
        if now < next_episode:
            continue
        window = warmup(tape, now, 5)
        atr_rows = warmup(tape, now, 11)
        if window is None or atr_rows is None:
            stats["incomplete_prefix_minutes"] += 1
            continue
        high, low = max(r[1] for r in window), min(r[2] for r in window)
        if high <= low:
            continue
        atr = sum(max(row[1], prior[3]) - min(row[2], prior[3])
                  for prior, row in zip(atr_rows, atr_rows[1:])) / 10
        threshold = max(.05, .25 * atr)
        previous = tape.at(tape.spot, now, strict=True)
        selection_spot = previous
        pair = (menu(tape, now, previous.trade, fee) if previous and isfinite(previous.trade)
                else {1: [], -1: []})
        pick = {d: (rows[0] if rows else None) for d, rows in pair.items()}
        stats["ready_minutes"] += 1
        stats["no_pair_minutes"] += not all(pick.values())
        for x in tape.events(tape.spot, now, min(stop, now + 60)):
            if previous is None or x.recv - previous.recv > 5 or not isfinite(previous.trade) or not isfinite(x.trade):
                previous = x
                continue
            sides = [(d, b) for d, b in ((1, high), (-1, low))
                     if d * (previous.trade - b) < threshold + 1e-9 and d * (x.trade - b) > threshold]
            prior = previous
            previous = x
            if not sides:
                continue
            side, boundary = sides[0]
            next_episode = x.recv + WINDOW
            watch = pick[side]
            other = pick[-side]
            stats["crosses"] += 1
            crosses.append(Cross(side, x.packet, x.recv, x.trade, high, low))
            q0 = tape.at(watch.token, x.recv) if watch else None
            if not usable(q0):
                stats["no_cross_quote"] += 1
                break
            cross_limit = ceiling(q0, tape.spec.tick_paise)
            event = f"EN527:{side}:{now}:{x.packet}:{watch.token}"

            def append(arm, clock, quote, invalidation, hold_limit=None):
                if not usable(quote):
                    stats["no_action_quote"] += 1
                    return
                cue = make(tape, quote, clock, x.recv, arm, hold_limit)
                control = opposite_at(tape, other, clock, x.recv, arm + "_opposite")
                output[arm].append(Thesis(cue, event, side, invalidation, None, x.recv, control))

            append("break", x.recv, q0, boundary, cross_limit)
            later = min(next_episode, stop)
            accepted = None
            bid_threshold = friction(q0, fee)
            for y in tape.events(tape.spot, x.recv + 1e-9, later):
                if y.exch <= x.exch or y.trade == x.trade:
                    continue
                if side * (y.trade - boundary) <= 0:
                    accepted = y
                    break
            qa = tape.at(watch.token, accepted.recv) if accepted is not None else None
            episodes[event] = Episode(
                episode=event, side=side, selection_clock=now,
                selection_spot_packet=selection_spot.packet, token=watch.token,
                selection_quote_packet=watch.packet, range_high=high, range_low=low,
                range_edge=boundary, atr_at_break=atr, K=threshold, prior_packet=prior.packet,
                prior_price=prior.trade, break_packet=x.packet, break_clock=x.recv,
                break_exch=x.exch, break_price=x.trade,
                realized_displacement=side * (x.trade - boundary), break_limit=cross_limit,
                break_quote_packet=q0.packet, window_end=later, expiry_clock=x.recv + WINDOW,
                return_packet=None if accepted is None else accepted.packet,
                return_clock=None if accepted is None else accepted.recv,
                return_exch=None if accepted is None else accepted.exch,
                return_price=None if accepted is None else accepted.trade,
                return_quote_packet=None if not usable(qa) else qa.packet)
            if accepted is None:
                break
            invalidation = accepted.trade
            append("retest", accepted.recv, qa, invalidation, cross_limit)
            last_bid = qa.bid[0][0] if usable(qa) else None
            holding = last_bid is not None and last_bid >= q0.bid[0][0] - bid_threshold
            for quote in tape.events(watch.token, accepted.recv + 1e-9, later):
                if not usable(quote) or quote.exch <= q0.exch:
                    continue
                spot = tape.at(tape.spot, quote.recv)
                if spot is None:
                    continue
                bid = quote.bid[0][0]
                holding = holding and bid >= q0.bid[0][0] - bid_threshold
                good = holding and last_bid is not None and bid > last_bid
                last_bid = bid
                if good:
                    observed = [z.trade for z in tape.events(tape.spot, accepted.recv, quote.recv + 1e-9)]
                    invalidation = side * min(side * z for z in observed)
                    append("retest_bid", quote.recv, quote, invalidation, cross_limit)
                    break
            break
    return Source(output, episodes, crosses, stats)


def opposites(theses):
    """The exact simultaneous opposite-side control used by study49."""
    return [replace(t, cue=t.opposite, side=-t.side, boundary=None, midpoint=None)
            for t in theses if t.opposite is not None]


# --- EN555 -----------------------------------------------------------------

def reclaim_state(tape, ep, through=None):
    """First receipt after the return with a new state and distance > K."""
    if ep.return_packet is None:
        return None
    end = ep.window_end if through is None else through
    for y in tape.events(tape.spot, ep.return_clock + 1e-9, end):
        if (y.exch > ep.return_exch and y.trade != ep.return_price
                and ep.side * (y.trade - ep.range_edge) > ep.K):
            return y
    return None


def band_state(tape, ep):
    """First distinct receipt in [0, K] that has an earlier distinct receipt > K."""
    above = first_band = None
    for y in tape.events(tape.spot, ep.break_clock + 1e-9, ep.window_end):
        if y.exch <= ep.break_exch or y.trade == ep.break_price:
            continue
        distance = ep.side * (y.trade - ep.range_edge)
        if distance > ep.K:
            above = above or y
        elif distance >= 0:
            first_band = first_band or y
            if above is not None:
                return y, above, first_band
    return None, above, first_band


def state_thesis(tape, ep, state, reason, stats):
    q = tape.at(ep.token, state.recv)
    if not usable(q):
        stats["no_action_quote"] += 1
        return None
    cue = make(tape, q, state.recv, ep.break_clock, reason, ep.break_limit)
    return Thesis(cue, ep.episode, ep.side, None, None, ep.break_clock, None)


def reclaim_arm(tape, src):
    stats, out = Counter(), []
    for ep in src.episodes.values():
        state = reclaim_state(tape, ep)
        if state is not None and (t := state_thesis(tape, ep, state, "retest_reclaim", stats)):
            out.append(t)
    return out, stats


def band_arm(tape, src):
    stats, out = Counter(), []
    for ep in src.episodes.values():
        state, _, _ = band_state(tape, ep)
        if state is not None and (t := state_thesis(tape, ep, state, "band_touch", stats)):
            out.append(t)
    return out, stats


# --- EN557 -----------------------------------------------------------------

def tight_arm(tape, src):
    """Limit = min(break ceiling, then-known ceiling at the return receipt)."""
    out = []
    for t in src.arms["retest"]:
        ep = src.episodes[t.episode]
        q = tape.at(ep.token, ep.return_clock)
        limit = min(ep.break_limit, ceiling(q, tape.spec.tick_paise))
        out.append(replace(t, cue=replace(t.cue, limit=limit, reason="retest_tight"), opposite=None))
    return out


# --- EN558 -----------------------------------------------------------------

ROUTES = {"ATM": 0, "ITM1": -1}


def route_selection(tape, fee, ep, offset):
    """Pre-setup strict selection at the original minute start."""
    spot = tape.at(tape.spot, ep.selection_clock, strict=True)
    increment = tape.spec.strike_increment
    atm = round(spot.trade / increment) * increment
    strike = atm + ep.side * offset * increment
    right = "CE" if ep.side == 1 else "PE"
    matches = [t for t, m in tape.options.items() if m["type"] == right and float(m["strike"]) == strike]
    if len(matches) != 1:
        return dict(status="NOT_REGISTERED", strike=strike, atm=atm, spot=spot.trade)
    token = matches[0]
    q = tape.at(token, ep.selection_clock, strict=True)
    result = dict(strike=strike, atm=atm, spot=spot.trade, token=token)
    if not usable(q):
        return result | dict(status="NO_STRICT_QUOTE")
    limit = ceiling(q, tape.spec.tick_paise)
    depth = sum(size for price, size in q.ask if price <= limit)
    result |= dict(selection_packet=q.packet, selection_limit=limit, selection_ask=q.ask[0][0],
                   selection_reserve=fee.reserve(limit), selection_depth=depth)
    if depth < tape.spec.lot_units:
        return result | dict(status="NO_ONE_LOT_DEPTH")
    if fee.reserve(limit) > ROOM:
        return result | dict(status="NOT_AFFORDABLE")
    return result | dict(status="SELECTED")


def route_arm(tape, fee, src, name):
    """Same episodes and retest clocks as the original, on a fixed route."""
    offset = ROUTES[name]
    out, witness = [], []
    originals = {t.episode: t for t in src.arms["retest"]}
    for ep in src.episodes.values():
        if ep.episode not in originals:
            continue
        row = dict(episode=ep.episode, side=ep.side, original_token=ep.token)
        row |= route_selection(tape, fee, ep, offset)
        witness.append(row)
        if row["status"] != "SELECTED":
            continue
        at_break = tape.at(row["token"], ep.break_clock)
        if not usable(at_break):
            row["status"] = "NO_BREAK_QUOTE"
            continue
        limit = ceiling(at_break, tape.spec.tick_paise)
        at_return = tape.at(row["token"], ep.return_clock)
        row |= dict(break_limit=limit, break_quote_packet=at_break.packet, break_ask=at_break.ask[0][0])
        if not usable(at_return):
            row["status"] = "NO_RETURN_QUOTE"
            continue
        row |= dict(return_quote_packet=at_return.packet, return_ask=at_return.ask[0][0],
                    headroom_paise=limit - at_return.ask[0][0])
        original = originals[ep.episode]
        cue = make(tape, at_return, ep.return_clock, ep.break_clock, "retest_" + name.lower(), limit)
        out.append(Thesis(cue, ep.episode, ep.side, original.boundary, None, ep.break_clock, None))
    return out, witness


# --- EN556 -----------------------------------------------------------------

class ExcursionTracker:
    """Streaming canonical excursion identity with a midpoint reset per side."""

    def __init__(self, anchors=None):
        self.anchors = {int(k): dict(v) for k, v in (anchors or {}).items()}

    def observe(self, clock, price, exclude=None):
        for side, anchor in self.anchors.items():
            if side == exclude or anchor["closed_clock"] is not None or clock <= anchor["break_clock"]:
                continue
            if side * (price - anchor["midpoint"]) <= 0:
                anchor["closed_clock"] = clock
                anchor["closed_price"] = price

    def on_break(self, cross):
        anchor = self.anchors.get(cross.side)
        if anchor is None or anchor["closed_clock"] is not None:
            anchor = dict(id=f"X{cross.side:+d}:{cross.packet}", break_clock=cross.clock,
                          high=cross.high, low=cross.low, midpoint=(cross.high + cross.low) / 2,
                          closed_clock=None, closed_price=None)
            self.anchors[cross.side] = anchor
        return anchor["id"]

    def snapshot(self):
        return {str(k): dict(v) for k, v in self.anchors.items()}


def excursion_labels(tape, crosses, split=None):
    """Label emitted breaks in received order. split restarts from a snapshot."""
    calendar = tape.spec.calendar
    by_packet = {c.packet: c for c in crosses}
    tracker = ExcursionTracker()
    labels, anchors = {}, {}
    for n, y in enumerate(tape.events(tape.spot, calendar.entry_open, calendar.entry_end)):
        if split is not None and n == split:
            import json
            tracker = ExcursionTracker(json.loads(json.dumps(tracker.snapshot())))
        if not (isfinite(y.trade) and y.trade > 0):
            continue
        cross = by_packet.get(y.packet)
        if cross is None:
            tracker.observe(y.recv, y.trade)
            continue
        tracker.observe(y.recv, y.trade, exclude=cross.side)
        labels[cross.packet] = tracker.on_break(cross)
        anchors[labels[cross.packet]] = dict(tracker.anchors[cross.side], closed_clock=None,
                                             closed_price=None)
    if len(labels) != len(crosses):
        raise ValueError("An emitted break was not visited in received order")
    return labels, anchors


def episode_excursions(src, labels):
    return {e.episode: labels[e.break_packet] for e in src.episodes.values()}


# --- Direction diagnostic ----------------------------------------------------

def index_at(tape, clock):
    row = tape.at(tape.spot, clock)
    return None if row is None or not isfinite(row.trade) else row.trade


def signed_move(tape, side, start, end):
    a, b = index_at(tape, start), index_at(tape, end)
    return None if a is None or b is None else round(side * (b - a), 4)


def serialized(src):
    return dict(episodes=[asdict(e) for e in src.episodes.values()],
                crosses=[asdict(c) for c in src.crosses], stats=dict(src.stats))
