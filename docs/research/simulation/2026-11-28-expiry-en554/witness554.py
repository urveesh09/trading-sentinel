"""Second-path reconstruction of the written rules from raw arrays.

Reads the frozen ancestor decoder's raw arrays (quotes46.Tape.raw) and the
ancestor prefix witness (witness49.prefix). It does not call the source554
generator or the book554 decision, latch or fill logic; it only compares its
own results with theirs. Written by the same agent, so it is a separate check
and not an independent reviewer.
"""
from collections import Counter
from math import ceil, isfinite

import numpy as np

from quotes46 import Tape as AncestorTape
from witness49 import prefix

LOT, TICK, STEP = 65, 5, 50
OPEN, END, FLAT = 13 * 3600, 15 * 3600, 15 * 3600 + 13 * 60
_CACHE = {}


def anc():
    if "tape" not in _CACHE:
        _CACHE["tape"] = AncestorTape()
    return _CACHE["tape"]


def arrays(token):
    q = anc().raw[token]
    return q["recv"], q["exch"], q["valid"], q["ltp"]


def book(token, k):
    q = anc().raw[token]
    out = []
    for p, n, reverse in (("bp", "bq", True), ("ap", "aq", False)):
        levels = {}
        for price, qty in zip(q[p][k], q[n][k]):
            if isfinite(price) and price > 0 and qty > 0:
                paise = round(float(price) * 100)
                levels[paise] = levels.get(paise, 0) + int(qty)
        out.append(sorted(levels.items(), reverse=reverse))
    bids, asks = out
    if bids and asks and bids[0][0] > asks[0][0]:
        return None
    return bids, asks


def good(token, k):
    recv, _, valid, _ = arrays(token)
    if k < 0 or not valid[k]:
        return False
    return token not in anc().options or book(token, k) is not None


def last(token, clock, strict=False, fresh=True):
    recv, exch, _, _ = arrays(token)
    k = int(np.searchsorted(recv, clock, side="left" if strict else "right")) - 1
    if not good(token, k):
        return None
    if fresh and clock - int(exch[k]) > 2:
        return None
    return k


def span(token, first, end):
    recv = arrays(token)[0]
    lo, hi = np.searchsorted(recv, [first, end], side="left")
    return [int(k) for k in range(lo, hi) if good(token, k)]


def two_sided(token, k):
    if k is None:
        return None
    bids, asks = book(token, k)
    return (bids, asks) if bids and asks else None


def cap(ask):
    return (ask * 101 // 100) // TICK * TICK


def one_lot_reserve(limit, fee):
    premium = limit * LOT
    return premium + fee.fixed + round(premium * fee.buy_rate) + fee.fixed


def spot_values():
    return arrays(anc().spot)


def detect(fee):
    """Independent EN527 break, return, reclaim and band reconstruction."""
    spot = anc().spot
    recv, exch, _, ltp = spot_values()
    found = []
    resume = OPEN
    for now in range(OPEN, END, 60):
        if now < resume:
            continue
        try:
            bars = prefix(anc(), now, 11)
        except AssertionError:
            continue
        high, low = max(b[0] for b in bars[-5:]), min(b[1] for b in bars[-5:])
        if high <= low:
            continue
        atr = sum(max(hi, prior[2]) - min(lo, prior[2])
                  for prior, (hi, lo, _) in zip(bars, bars[1:])) / 10
        k_floor = max(.05, .25 * atr)
        previous = last(spot, now, strict=True)
        pick = {}
        if previous is not None and isfinite(ltp[previous]):
            atm = round(float(ltp[previous]) / STEP) * STEP
            for side, right in ((1, "CE"), (-1, "PE")):
                options = []
                for token, meta in anc().options.items():
                    offset = (meta["strike"] - atm) * side
                    if meta["type"] != right or not 0 < offset <= 200:
                        continue
                    quote = two_sided(token, last(token, now, strict=True))
                    if quote is None:
                        continue
                    limit = cap(quote[1][0][0])
                    if (sum(n for p, n in quote[1] if p <= limit) >= LOT
                            and one_lot_reserve(limit, fee) <= 1_000_000):
                        options.append((offset, token))
                if options:
                    pick[side] = min(options)[1]
        for k in span(spot, now, min(END, now + 60)):
            if (previous is None or recv[k] - recv[previous] > 5 or not isfinite(ltp[previous])
                    or not isfinite(ltp[k])):
                previous = k
                continue
            crossed = [(d, b) for d, b in ((1, high), (-1, low))
                       if d * (float(ltp[previous]) - b) < k_floor + 1e-9
                       and d * (float(ltp[k]) - b) > k_floor]
            previous = k
            if not crossed:
                continue
            side, edge = crossed[0]
            resume = float(recv[k]) + 120
            token = pick.get(side)
            quote = two_sided(token, last(token, float(recv[k]))) if token else None
            row = dict(side=side, selection_clock=now, token=token, high=high, low=low, edge=edge,
                       atr=atr, K=k_floor, break_k=k, break_clock=float(recv[k]),
                       break_price=float(ltp[k]), limit=None if quote is None else cap(quote[1][0][0]),
                       return_k=None, reclaim_k=None, band_k=None)
            found.append(row)
            if quote is None:
                break
            end = min(float(recv[k]) + 120, END)
            later = span(spot, float(recv[k]) + 1e-9, end)
            distinct = [j for j in later if exch[j] > exch[k] and ltp[j] != ltp[k]]
            row["return_k"] = next((j for j in distinct if side * (float(ltp[j]) - edge) <= 0), None)
            if row["return_k"] is not None:
                r = row["return_k"]
                row["reclaim_k"] = next(
                    (j for j in later if recv[j] > recv[r] and exch[j] > exch[r] and ltp[j] != ltp[r]
                     and side * (float(ltp[j]) - edge) > k_floor), None)
            seen_above = False
            for j in distinct:
                distance = side * (float(ltp[j]) - edge)
                if distance > k_floor:
                    seen_above = True
                elif distance >= 0 and seen_above:
                    row["band_k"] = j
                    break
            break
    return found


def sources(state, fee):
    """Compare serialized episodes with the independent reconstruction."""
    rows = detect(fee)
    episodes = state["episodes"]
    assert len(rows) == len(state["crosses"]), (len(rows), len(state["crosses"]))
    with_quote = [r for r in rows if r["limit"] is not None]
    assert len(with_quote) == len(episodes)
    recv, exch, _, ltp = spot_values()
    returns = reclaims = bands = 0
    for r, e in zip(with_quote, episodes, strict=True):
        assert e["episode"] == f"EN527:{r['side']}:{r['selection_clock']}:{r['break_k']}:{r['token']}"
        for mine, theirs in (("high", "range_high"), ("low", "range_low"), ("edge", "range_edge"),
                             ("atr", "atr_at_break"), ("K", "K"), ("break_price", "break_price"),
                             ("limit", "break_limit"), ("break_clock", "break_clock")):
            assert abs(r[mine] - e[theirs]) < 1e-9, (e["episode"], mine, r[mine], e[theirs])
        assert abs(e["realized_displacement"] - r["side"] * (r["break_price"] - r["edge"])) < 1e-9
        assert e["realized_displacement"] > e["K"]
        if r["return_k"] is None:
            assert e["return_clock"] is None
        else:
            returns += 1
            assert e["return_packet"] == r["return_k"] and e["return_price"] == float(ltp[r["return_k"]])
            assert abs(e["return_clock"] - float(recv[r["return_k"]])) < 1e-9
        reclaims += r["reclaim_k"] is not None
        bands += r["band_k"] is not None
    return dict(crosses=len(rows), episodes=len(episodes), returns=returns,
                reclaim_states=reclaims, band_states=bands)


def event_clocks(fee, which):
    """Independent (episode break receipt, cue clock) pairs for EN555-B / C."""
    recv = spot_values()[0]
    key = {"EN555-B": "reclaim_k", "EN555-C": "band_k"}[which]
    return {r["break_k"]: float(recv[r[key]]) for r in detect(fee)
            if r["limit"] is not None and r[key] is not None
            and two_sided(r["token"], last(r["token"], float(recv[r[key]]))) is not None}


def archived_retest_parity(rows, src):
    """Original cue and buy parity against the accepted EN527 books."""
    from study554 import PARENT, read
    archive = read(PARENT / "EN527-Q.json")
    checked = Counter()
    for key, old in archive.items():
        arm, profile, scenario, stress = key.split("|")
        if arm not in ("break", "retest"):
            continue
        new = rows[key]
        assert [t["cue"] for t in new["trace"]] == [t["cue"] for t in old["trace"]]
        keys = ("token", "packet", "units", "premium", "fees", "decision", "side")
        assert [[o[k] for k in keys] for o in new["orders"]] == [[o[k] for k in keys] for o in old["orders"]]
        for t in old["trace"]:
            ep = src[stress].episodes[t["episode"]]
            assert t["cue"]["token"] == ep.token and t["cue"]["limit"] == ep.break_limit
            assert t["cross"] == ep.break_clock
            if arm == "retest":
                assert t["decision"] == ep.return_clock and t["boundary"] == ep.return_price
            else:
                assert t["decision"] == ep.break_clock and t["boundary"] == ep.range_edge
            checked[arm + "_cues"] += 1
        checked[arm + "_buys"] += sum(o["side"] == "BUY" for o in old["orders"])
    return dict(checked)


# --- Excursions, limits and routes -------------------------------------------

def excursions(fee):
    recv, _, _, ltp = spot_values()
    anchors, labels = {}, {}
    for r in detect(fee):
        old = anchors.get(r["side"])
        closed = old is None
        if old is not None:
            for j in span(anc().spot, old["clock"] + 1e-9, r["break_clock"]):
                if isfinite(ltp[j]) and ltp[j] > 0 and r["side"] * (float(ltp[j]) - old["mid"]) <= 0:
                    closed = True
                    break
        if closed:
            anchors[r["side"]] = dict(id=f"X{r['side']:+d}:{r['break_k']}", clock=r["break_clock"],
                                      mid=(r["high"] + r["low"]) / 2)
        labels[r["break_k"]] = anchors[r["side"]]["id"]
    return labels


def tight_limits(fee):
    recv = spot_values()[0]
    out = {}
    for r in detect(fee):
        if r["return_k"] is None:
            continue
        quote = two_sided(r["token"], last(r["token"], float(recv[r["return_k"]])))
        if quote is not None:
            out[r["break_k"]] = (r["limit"], min(r["limit"], cap(quote[1][0][0])))
    return out


def route_cues(fee, offset):
    recv, _, _, ltp = spot_values()
    out = {}
    for r in detect(fee):
        if r["return_k"] is None or two_sided(r["token"], last(r["token"], float(recv[r["return_k"]]))) is None:
            continue
        k = last(anc().spot, r["selection_clock"], strict=True)
        atm = round(float(ltp[k]) / STEP) * STEP
        strike = atm + r["side"] * offset * STEP
        right = "CE" if r["side"] == 1 else "PE"
        token, = [t for t, m in anc().options.items() if m["type"] == right and m["strike"] == strike]
        quote = two_sided(token, last(token, r["selection_clock"], strict=True))
        if quote is None:
            continue
        limit = cap(quote[1][0][0])
        if sum(n for p, n in quote[1] if p <= limit) < LOT or one_lot_reserve(limit, fee) > 1_000_000:
            continue
        at_break = two_sided(token, last(token, r["break_clock"]))
        returned = float(recv[r["return_k"]])
        at_return = last(token, returned)
        if at_break is None or two_sided(token, at_return) is None:
            continue
        out[r["break_k"]] = (token, cap(at_break[1][0][0]), returned, at_return)
    return out


# --- Exit decisions -------------------------------------------------------------

def liquidation(token, k, units, fee):
    if k is None:
        return None
    quote = book(token, k)
    remaining, gross = units, 0
    for price, qty in quote[0]:
        take = min(remaining, qty)
        gross += take * price
        remaining -= take
        if not remaining:
            break
    # Whole-lot capacity: the displayed bid total must cover the position.
    if remaining or sum(q for _, q in quote[0]) // LOT * LOT < units:
        return None
    return gross - (fee.fixed + round(gross * fee.sell_rate))


def exit_decision(order, episode, fee, policy, boundary=None):
    """Independent decided clock and reason for one funded purchase."""
    token, entry_k = order["token"], order["packet"]
    recv, exch, _, _ = arrays(token)
    srecv, sexch, _, sltp = spot_values()
    spot = anc().spot
    entry = float(recv[entry_k])
    units, premium, buy_fee = order["units"], order["premium"], order["fees"]
    start_value = liquidation(token, entry_k, units, fee)
    end = min(entry + 480, FLAT)
    events = [(float(recv[k]), 0, k) for k in span(token, entry + 1e-9, end)]
    if policy in ("boundary_confirm", "adverse_confirm", "range_target"):
        events += [(float(srecv[k]), 1, k) for k in span(spot, entry + 1e-9, end)]
    events.sort(key=lambda z: z[:2])
    side = episode["side"]
    if policy == "adverse_confirm":
        pick = min if side == 1 else max
        boundary = pick(episode["range_edge"] - side * episode["K"], episode["return_price"])
    target = episode["range_edge"] + side * (episode["range_high"] - episode["range_low"])
    previous = None
    if policy == "range_target":
        before = [j for j in span(spot, entry - 600, entry + 1e-9) if isfinite(sltp[j]) and sltp[j] > 0]
        previous = float(sltp[before[-1]])
    deadline = None
    if policy.startswith("deadline"):
        check = episode["break_clock"] + 120
        deadline = check if check > entry else None

    def deadline_hit(check):
        after = span(spot, episode["return_clock"] + 1e-9, check + 1e-9)
        if any(sexch[j] > episode["return_exch"] and sltp[j] != episode["return_price"]
               and side * (float(sltp[j]) - episode["range_edge"]) > episode["K"] for j in after):
            return False
        stamps = [episode["return_clock"], *[float(srecv[j]) for j in after], check]
        if last(spot, check) is None or max(b - a for a, b in zip(stamps, stamps[1:])) > 5:
            return False
        if policy == "deadline_damaged":
            value = liquidation(token, last(token, check), units, fee)
            return value is not None and start_value is not None and value < start_value
        return True

    pending = None
    for when, kind, k in events:
        if deadline is not None and when > deadline:
            check, deadline = deadline, None
            if deadline_hit(check):
                return check, "DEADLINE_UNPROVEN"
        if kind == 1:
            price = float(sltp[k])
            if policy == "range_target":
                if isfinite(price) and price > 0:
                    if side * (previous - target) < 0 and side * (price - target) >= 0:
                        return when, "RANGE_TARGET"
                    previous = price
                continue
            if not isfinite(price) or side * (price - boundary) >= 0:
                pending = None
                continue
            value = liquidation(token, last(token, when), units, fee)
            if value is None:
                pending = None
                continue
            if (pending is not None and when - float(srecv[pending]) >= 1 and sexch[k] > sexch[pending]
                    and price != float(sltp[pending]) and start_value is not None and value < start_value):
                return when, "CONFIRMED_BOUNDARY"
            if pending is None:
                pending = k
            continue
        value = liquidation(token, k, units, fee)
        if value is None:
            pending = None
            continue
        net = value - premium - buy_fee
        if net * 100 <= -35 * premium:
            return when, "NET_STOP"
        if policy not in ("range_target", "no_target") and net * 2 >= premium:
            return when, "NET_TARGET"
    if deadline is not None and deadline < end:
        if deadline_hit(deadline):
            return deadline, "DEADLINE_UNPROVEN"
    return end, "FLAT" if end == FLAT else "H480"


def check_exits(row, episodes, fee, policy):
    """episodes: serialized dictionaries keyed by episode ID."""
    checked = 0
    buys = {o["key"]: o for o in row["orders"] if o["side"] == "BUY"}
    for t in row["trace"]:
        if t["key"] not in buys or "exit" not in t:
            continue
        clock, reason = exit_decision(buys[t["key"]], episodes[t["episode"]], fee, policy, t["boundary"])
        assert reason == t["exit"]["reason"] and abs(clock - t["exit"]["decided"]) < 1e-6, (
            policy, t["episode"], (clock, reason), (t["exit"]["decided"], t["exit"]["reason"]))
        checked += 1
    return checked


# --- Retained-state schedule ------------------------------------------------------

def check_schedule(row, cues, fee, period, phase):
    """cues: [(episode, token, clock, anchor, limit)] from the source reference."""
    admitted = list(row["trace"])
    ready = reset = OPEN
    index = count = 0
    pending = None
    statuses = []
    halted = False

    def resolve():
        nonlocal index, ready, reset, count, halted
        episode, token, clock, anchor, limit, check = pending
        if check >= END:
            statuses.append("AFTER_ENTRY_WINDOW")
        elif check >= anchor + 120:
            statuses.append("EXPIRED_AT_CHECK")
        else:
            k = last(token, check)
            quote = two_sided(token, k)
            if quote is None:
                statuses.append("STALE_AT_CHECK")
            elif index < len(admitted) and admitted[index]["episode"] == episode:
                intent = admitted[index]
                assert abs(intent["decision"] - check) < 1e-9 and intent["cue"]["packet"] == k
                assert intent["source_clock"] == clock and intent["limit"] == limit
                assert quote[1][0][0] <= limit
                index += 1
                count += 1
                sales = [o for o in row["orders"] if o["side"] == "SELL" and o["key"] == intent["key"]]
                if intent["result"] == "NONFILL":
                    ready = reset = intent["ttl"]
                    statuses.append("NONFILL")
                elif sales:
                    reset = sales[-1]["recv"]
                    ready = reset + 60
                    statuses.append("FUNDED")
                else:
                    halted = True
                    statuses.append("UNRESOLVED")
            else:
                statuses.append("ABOVE_CEILING_AT_CHECK" if quote[1][0][0] > limit else "SIZE_CASH_OR_DEPTH")

    for episode, token, clock, anchor, limit in cues:
        if pending is not None and pending[-1] < clock:
            resolve()
            pending = None
        if halted:
            statuses.append("BOOK_HALTED")
        elif pending is not None:
            statuses.append("SHADOWED_BY_LATCH")
        elif clock < ready or anchor < reset:
            statuses.append("BUSY_COOLDOWN_OR_PRIOR_ANCHOR")
        elif count == 6:
            statuses.append("SIX_INTENT_CAP")
        else:
            pending = (episode, token, clock, anchor, limit, phase + period * ceil((clock - phase) / period))
    if pending is not None:
        resolve()
    assert index == len(admitted)
    log = [x["status"] for x in row["schedule"]["log"]]
    assert Counter(statuses) == Counter(log), (Counter(statuses), Counter(log))
    return len(statuses)


def check_dedup(row, labels_by_episode):
    used = [labels_by_episode[t["episode"]] for t in row["trace"]]
    assert len(used) == len(set(used))
    return len(used)
