"""Causal received-depth sources for the ten-family study."""
from collections import Counter
from dataclasses import dataclass
from heapq import merge
from math import isfinite

from distinct46 import changed_book, confirmed
from dispatch46 import Cue
from quotes46 import END, LOT, OPEN, ceiling
from reactive46 import friction, ready_pair

MORNING = 9*3600 + 30*60
MORNING_END = 10*3600
ROOM = 1_000_000

@dataclass(frozen=True)
class Thesis:
    cue: Cue
    episode: str
    side: int
    boundary: float | None = None
    midpoint: float | None = None
    cross: float | None = None
    opposite: Cue | None = None

def make(q, clock, anchor, reason, limit=None):
    return Cue(q.token, clock, q.packet, anchor, reason, ceiling(q) if limit is None else limit)

def usable(q):
    return q is not None and bool(q.bid and q.ask)

def menu(tape, clock, spot, fee, width=1, room=ROOM):
    atm = round(spot/50)*50
    out = {}
    for side, right in ((1, "CE"), (-1, "PE")):
        available = []
        for token, meta in tape.options.items():
            offset = (meta["strike"]-atm)*side
            if meta["type"] != right or not 0 < offset <= 200:
                continue
            q = tape.at(token, clock, strict=True)
            if not usable(q):
                continue
            limit = ceiling(q)
            if sum(size for price, size in q.ask if price <= limit) >= LOT and fee.reserve(limit) <= room:
                available.append((offset, token, q))
        out[side] = [q for _, _, q in sorted(available)[:width]]
    return out

def opposite_at(tape, other, now, anchor, reason):
    if other is None:
        return None
    q = tape.at(other.token, now)
    return make(q, now, anchor, reason) if usable(q) else None

def fixed(tape, fee):
    start, pair = ready_pair(tape, fee)
    cues, repeated = confirmed(tape, start, pair, fee)
    side = {q.token:s for s,q in pair.items()}
    return [Thesis(c, f"fixed:{i}", side[c.token]) for i,c in enumerate(cues)], repeated

@dataclass
class BidState:
    previous: object = None
    trough: object = None
    first: object = None
    active: bool = False

    def observe(self, q, fee):
        if not usable(q) or q.bid[0][1] < LOT:
            self.previous = self.trough = self.first = None
            self.active = False
            return None
        if self.previous and q.recv-self.previous.recv > 5:
            self.trough = self.first = None
            self.active = False
        self.previous = q
        if self.trough is None or q.bid[0][0] < self.trough.bid[0][0]:
            self.trough, self.first, self.active = q, None, False
        if q.bid[0][0]-self.trough.bid[0][0] < 2*friction(q, fee):
            self.active, self.first = False, None
            return None
        if self.active:
            return None
        if self.first is None:
            self.first = q
        if q.recv-self.first.recv >= 1 and q.exch > self.first.exch and changed_book(self.first, q):
            anchor = self.trough.recv
            self.trough, self.first, self.active = q, None, True
            return anchor
        return None

def rolling(tape, fee, width, ready, stats):
    states = {}
    for now in range(OPEN, END, 60):
        room = ready(now)
        if room is not None:
            spot = tape.at(tape.spot, now, strict=True)
            pair = menu(tape, now, spot.trade, fee, width, room) if spot and isfinite(spot.trade) else {}
            sides = {q.token:s for s, rows in pair.items() for q in rows}
            states = {t:(s, states[t][1] if t in states else BidState()) for t,s in sides.items()}
            stats["refreshes"] += 1
            stats["empty_side_minutes"] += 2-sum(bool(rows) for rows in pair.values())
        streams = [tape.events(token, now, now+60) for token in states]
        for q in merge(*streams, key=lambda z:(z.recv,z.token,z.packet)):
            side, state = states[q.token]
            anchor = state.observe(q, fee)
            if anchor is not None:
                cue = make(q, q.recv, anchor, "rolling_distinct")
                yield Thesis(cue, f"rolling:{q.token}:{anchor}", side)

def warmup(tape, start, size):
    bars = tape.completed_bars(tape.spot)
    keys = range(start//60-size+1, start//60+1)
    if not all(k in bars for k in keys):
        return None
    return [bars[k] for k in keys]

def structural(tape, fee, family, stats):
    arms = {
        "EN522":("cross", "accepted", "accepted_bid"),
        "EN524":("fade", "reentry", "reentry_bid"),
        "EN525":("touch", "reject", "reject_bid"),
        "EN527":("break", "retest", "retest_bid"),
    }[family]
    output = {k:[] for k in arms}
    morning = family == "EN522"
    start, stop = (MORNING,MORNING_END) if morning else (OPEN,END)
    length = 15 if morning else 20 if family=="EN525" else 5
    expiry = 120 if family=="EN527" else 180
    fixed_range = warmup(tape,start,length) if morning else None
    if morning and fixed_range is None:
        stats["incomplete_opening_range"] += 1
        return output
    next_episode = start
    for now in range(start,stop,60):
        if now < next_episode:
            continue
        window = fixed_range if morning else warmup(tape,now,length)
        atr_rows = warmup(tape,now,11) if family in ("EN524","EN527") else None
        if window is None or (family in ("EN524","EN527") and atr_rows is None):
            stats["incomplete_prefix_minutes"] += 1
            continue
        high, low = max(r[1] for r in window), min(r[2] for r in window)
        if high <= low:
            continue
        atr = (sum(max(row[1],prior[3])-min(row[2],prior[3])
                   for prior,row in zip(atr_rows,atr_rows[1:]))/10 if atr_rows else 0)
        threshold = max(.05, .25*atr) if atr_rows else 0
        previous = tape.at(tape.spot,now,strict=True)
        pair = menu(tape,now,previous.trade,fee) if previous and isfinite(previous.trade) else {1:[],-1:[]}
        pick = {d:(rows[0] if rows else None) for d,rows in pair.items()}
        stats["ready_minutes"] += 1
        stats["no_pair_minutes"] += not all(pick.values())
        for x in tape.events(tape.spot,now,min(stop,now+60)):
            if previous is None or x.recv-previous.recv>5 or not isfinite(previous.trade) or not isfinite(x.trade):
                previous = x
                continue
            sides = [(d,b) for d,b in ((1,high),(-1,low))
                     if d*(previous.trade-b) < (threshold if family=="EN525" else threshold+1e-9)
                     and (d*(x.trade-b)>=threshold if family=="EN525" else d*(x.trade-b)>threshold)]
            previous = x
            if not sides:
                continue
            side,boundary = sides[0]
            next_episode = x.recv+expiry
            chosen = side if family in ("EN522","EN527") else -side
            watch = pick[chosen]
            other = pick[-chosen]
            stats["crosses"] += 1
            q0 = tape.at(watch.token,x.recv) if watch else None
            if not usable(q0):
                stats["no_cross_quote"] += 1
                break
            cross_limit = ceiling(q0)
            event = f"{family}:{side}:{now}:{x.packet}:{watch.token}"
            mid = (high+low)/2 if family=="EN525" else None
            future = tape.at(tape.future,x.recv)
            def append(arm, clock, quote, invalidation, hold_limit=None):
                if not usable(quote):
                    stats["no_action_quote"] += 1
                    return
                cue = make(quote,clock,x.recv,arm,hold_limit)
                control = opposite_at(tape,other,clock,x.recv,arm+"_opposite")
                output[arm].append(Thesis(cue,event,chosen,invalidation,mid,x.recv,control))
            append(arms[0],x.recv,q0,boundary,cross_limit)
            later = min(next_episode,stop)
            accepted = None
            bid_threshold = friction(q0,fee)
            for y in tape.events(tape.spot,x.recv+1e-9,later):
                if y.exch <= x.exch or y.trade == x.trade:
                    continue
                distance = side*(y.trade-boundary)
                if morning:
                    if distance <= 0:
                        break
                    f = tape.at(tape.future,y.recv)
                    if y.recv-x.recv>=1 and f and future and side*(f.trade-future.trade)>0:
                        accepted = y
                        break
                elif distance <= 0 if family=="EN527" else distance < 0:
                    accepted = y
                    break
            if accepted is None:
                break
            qa = tape.at(watch.token,accepted.recv)
            retest = family == "EN527"
            invalidation = accepted.trade if retest else boundary
            hold_limit = cross_limit if retest else None
            append(arms[1],accepted.recv,qa,invalidation,hold_limit)
            last_bid = qa.bid[0][0] if usable(qa) else None
            holding = not retest or (last_bid is not None and last_bid>=q0.bid[0][0]-bid_threshold)
            for quote in tape.events(watch.token,accepted.recv+1e-9,later):
                if not usable(quote) or quote.exch<=q0.exch:
                    continue
                spot = tape.at(tape.spot,quote.recv)
                if spot is None:
                    continue
                distance = side*(spot.trade-boundary)
                if (morning and distance<=0) or (not morning and not retest and distance>0):
                    break
                bid = quote.bid[0][0]
                if retest:
                    holding = holding and bid>=q0.bid[0][0]-bid_threshold
                    good = holding and last_bid is not None and bid>last_bid
                    last_bid = bid
                else:
                    good = bid-q0.bid[0][0]>=(1 if morning else 2)*bid_threshold
                if good:
                    # Retest invalidation is the adverse extreme observed by entry.
                    if retest:
                        observed = [z.trade for z in tape.events(tape.spot,accepted.recv,quote.recv+1e-9)]
                        invalidation = side*min(side*z for z in observed)
                    append(arms[2],quote.recv,quote,invalidation,hold_limit)
                    break
            break
    return output
