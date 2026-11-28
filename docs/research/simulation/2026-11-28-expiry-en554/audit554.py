"""Order, depth, sizing, fee, cash and risk audit from independently decoded arrays.

Does not use adapter554 decoding or book554 accounting. The journal oracle is
the ancestor's independent reconstruction in test_capital39.
"""
from collections import Counter
from datetime import datetime
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path
import json
import sys

import numpy as np

_LEDGER = str(Path(__file__).resolve().parent.with_name("2026-11-26-expiry-en421"))
if _LEDGER not in sys.path:
    sys.path.append(_LEDGER)
from test_capital39 import oracle  # noqa: E402  independent journal reconstruction

OPENING = 3_000_000
ALLOWANCE = 1_000_000


class RawDay:
    def __init__(self, spec):
        added = {}
        for line in Path(spec.instruments).read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                stamp = datetime.fromisoformat(row["added_at"])
                added[int(row["token"])] = (stamp.hour * 3600 + stamp.minute * 60 + stamp.second
                                            + stamp.microsecond / 1e6)
        self.added = added
        self.store = np.load(spec.packet, allow_pickle=False)
        self.cache = {}

    def arrays(self, token):
        if token not in self.cache:
            recv = self.store[f"{token}_recv"].astype(np.int64)
            recv = ((recv + 19800 * 10**9) % (86400 * 10**9)) / 1e9
            exch = self.store[f"{token}_exch"].astype(np.int64)
            positive = exch > 0
            exch = (exch + 19800) % 86400
            book = {k: self.store[f"{token}_{k}"] for k in ("bp", "bq", "ap", "aq")
                    if f"{token}_{k}" in self.store}
            age = recv - exch
            valid = positive & (age >= 0) & (age <= 2) & (recv >= self.added[token])
            self.cache[token] = (recv, exch, valid, book, self.store[f"{token}_ltp"])
        return self.cache[token]

    def quote(self, token, k):
        recv, exch, valid, book, ltp = self.arrays(token)
        if k < 0 or not valid[k]:
            return None
        sides = []
        for p, q in (("bp", "bq"), ("ap", "aq")):
            levels = {}
            if p in book:
                for price, size in zip(book[p][k], book[q][k]):
                    if np.isfinite(price) and price > 0 and size > 0:
                        paise = round(float(price) * 100)
                        levels[paise] = levels.get(paise, 0) + int(size)
            sides.append(levels)
        bids, asks = sides
        if bids and asks and max(bids) > min(asks):
            return None
        return dict(k=int(k), recv=float(recv[k]), exch=int(exch[k]), bids=bids, asks=asks,
                    ltp=float(ltp[k]))

    def at(self, token, clock):
        recv = self.arrays(token)[0]
        k = int(np.searchsorted(recv, clock, side="right")) - 1
        row = self.quote(token, k)
        return row if row is not None and clock - row["exch"] <= 2 else None

    def span(self, token, first, last):
        recv = self.arrays(token)[0]
        lo, hi = np.searchsorted(recv, [first, last], side="left")
        for k in range(lo, hi):
            row = self.quote(token, k)
            if row is not None:
                yield row


class Debit:
    """Displayed quantity already consumed while a level's size is unchanged."""

    def __init__(self):
        self.state = {}

    def observe(self, token, side, row):
        levels = row["asks"] if side == "BUY" else row["bids"]
        old = self.state.get((token, side), {})
        now = {p: [n, old[p][1] if p in old and old[p][0] == n else 0] for p, n in levels.items()}
        self.state[(token, side)] = now
        return now

    def walk(self, token, side, row, units, limit=None):
        levels = self.observe(token, side, row)
        taken, need = [], units
        for price in sorted(levels, reverse=side == "SELL"):
            if side == "BUY" and limit is not None and price > limit:
                break
            size, used = levels[price]
            n = min(need, size - used)
            if n:
                taken.append((price, n))
                need -= n
            if not need:
                for p, x in taken:
                    levels[p][1] += x
                return taken
        return []


def charge(premium, buy, tariff):
    rate = Decimal(str(tariff["buy_rate"] if buy else tariff["sell_rate"]))
    return tariff["fixed"] + int((Decimal(premium) * rate).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))


def per_lot_reserve(lots, limit, lot, tariff):
    premium = limit * lot * lots
    total = premium + charge(premium, True, tariff)
    return -(-total // lots)


def expected_lots(row, limit, room, lot, tariff, one):
    depth = sum(n for p, n in row["asks"].items() if p <= limit) // lot
    best = 0
    for lots in range(1, depth + 1):
        if lots * (per_lot_reserve(lots, limit, lot, tariff) + tariff["fixed"]) <= room:
            best = lots
    return min(best, 1) if one else best


def audit(raw, row, tariff, *, lot, tick, delay, last_sale, flat, profile,
          fill_mode="ttl", sizing=True, frozen=False):
    """Recompute one account book. Returns the number of order rows checked."""
    journal = row["journal"]
    events = [list(e) for e in journal["journal"]]
    config = journal["config"]
    assert config[0] == OPENING == row["opening"] and config[1] == ALLOWANCE and config[2] == "FIFO_LOT"
    assert config[3] == 1 and config[4] == tariff["fixed"]
    prefixes = [tuple(oracle(config, events[:i])) for i in range(1, len(events) + 1)]
    assert all(p[2] <= ALLOWANCE and p[1] >= 0 for p in prefixes)
    assert row["risk_peak"] == max((p[2] for p in prefixes), default=0)
    if prefixes:
        end_cash, free, used, loss, _ = prefixes[-1]
        assert end_cash == row["cash"]
        assert (free, used, loss) == tuple(row["final_risk"][k] for k in ("free", "used", "loss"))
    admitted = [t for t in row["trace"] if t["result"] != "REFUSED_HIGHER_RESERVE"]
    assert len(row["trace"]) <= 6
    buys = {o["key"]: o for o in row["orders"] if o["side"] == "BUY"}
    sells = {}
    for o in row["orders"]:
        if o["side"] == "SELL":
            sells.setdefault(o["key"], []).append(o)
    buy_depth, sell_depth = Debit(), Debit()
    cash, realized, open_units, used_packets = OPENING, 0, 0, set()
    campaigns = []
    ready = reset = 13 * 3600
    for intent in admitted:
        key, cue, lots, limit = intent["key"], intent["cue"], intent["lots"], intent["limit"]
        decision = intent["decision"]
        assert decision == cue["clock"] and 13 * 3600 <= decision < 15 * 3600
        assert decision >= ready and cue["anchor"] >= reset
        assert abs(intent["arrival"] - (decision + delay)) < 1e-9
        assert abs(intent["ttl"] - (decision + delay + 2)) < 1e-9
        assert limit == cue["limit"] and limit % tick == 0
        position = next(i for i, e in enumerate(events) if e[0] == "buy_intent" and e[2] == key)
        before = prefixes[position - 1] if position else (OPENING, OPENING, 0, 0, 0)
        room = min(before[1], ALLOWANCE - before[2])
        assert events[position][3] == lots
        reserve = events[position][4]
        assert reserve == per_lot_reserve(lots, limit, lot, tariff)
        assert lots * (reserve + tariff["fixed"]) <= room
        quote = raw.at(cue["token"], decision)
        assert quote and quote["asks"] and quote["bids"] and min(quote["asks"]) <= limit
        if sizing and not frozen:
            # No ticket cap or lot clamp: decision depth and the shared room alone.
            assert lots == expected_lots(quote, limit, room, lot, tariff, profile == "one")
        arrival = decision + delay
        filled = None
        if not frozen:
            for q in raw.span(cue["token"], arrival, min(arrival + 2, last_sale) + 1e-9):
                if q["recv"] <= decision or q["k"] <= cue["packet"]:
                    continue
                if fill_mode == "first_packet" and not q["asks"]:
                    continue
                legs = buy_depth.walk(cue["token"], "BUY", q, lots * lot, limit)
                if legs:
                    filled = (q, legs)
                    break
                if fill_mode == "first_packet":
                    break
        order = buys.get(key)
        if not frozen:
            assert (order is None) == (filled is None), (key, "fill population")
        if order is None:
            assert intent["result"] == "NONFILL" and key not in sells
            ready = reset = intent["ttl"]
            campaigns.append(dict(key=key, episode=intent["episode"], funded=False, pnl=0))
            continue
        q = raw.quote(order["token"], order["packet"])
        if not frozen:
            assert filled[0]["k"] == order["packet"] and filled[1] == [tuple(x) for x in order["levels"]]
        assert q and abs(q["recv"] - order["recv"]) < 1e-9 and q["exch"] == order["exch"]
        assert 0 <= q["recv"] - q["exch"] <= 2
        assert order["token"] == cue["token"] and order["packet"] > cue["packet"]
        assert decision < order["recv"] and order["arrival"] <= order["recv"] <= intent["ttl"] + 1e-9
        assert order["recv"] <= last_sale and order["decision"] == decision
        prices = [p for p, _ in order["levels"]]
        assert prices == sorted(set(prices)) and max(prices) <= limit
        premium = sum(p * n for p, n in order["levels"])
        units = sum(n for _, n in order["levels"])
        assert all(p % tick == 0 and 0 < n <= q["asks"][p] for p, n in order["levels"])
        assert premium == order["premium"] and units == order["units"] == lots * lot
        assert charge(premium, True, tariff) == order["fees"]
        assert (order["token"], order["packet"], "BUY") not in used_packets
        used_packets.add((order["token"], order["packet"], "BUY"))
        cash -= premium + order["fees"]
        assert cash == order["cash"]
        cost = premium + order["fees"]
        unit_costs = [cost // lots + (i < cost % lots) for i in range(lots)]
        decided = intent["exit"]["decided"]
        assert order["recv"] <= decided <= min(order["recv"] + 480, flat) + 1e-6
        remaining = units
        pnl = 0
        found = []
        for sale in sells.get(key, []):
            s = raw.quote(sale["token"], sale["packet"])
            assert s and abs(s["recv"] - sale["recv"]) < 1e-9 and s["exch"] == sale["exch"]
            assert sale["token"] == order["token"] and sale["decision"] == decided
            assert sale["reason"] == intent["exit"]["reason"]
            assert decided < sale["recv"] <= last_sale and sale["arrival"] <= sale["recv"]
            assert abs(sale["arrival"] - (decided + delay)) < 1e-9
            sprices = [p for p, _ in sale["levels"]]
            assert sprices == sorted(set(sprices), reverse=True)
            gross = sum(p * n for p, n in sale["levels"])
            sold = sum(n for _, n in sale["levels"])
            assert all(p % tick == 0 and 0 < n <= s["bids"][p] for p, n in sale["levels"])
            assert gross == sale["premium"] and sold == sale["units"] and sold == remaining
            assert charge(gross, False, tariff) == sale["fees"]
            assert (sale["token"], sale["packet"], "SELL") not in used_packets
            used_packets.add((sale["token"], sale["packet"], "SELL"))
            count = sold // lot
            net = gross - sale["fees"]
            parts = [net // count + (i < net % count) for i in range(count)]
            for received in parts:
                pnl += received - unit_costs.pop(0)
            cash += net
            assert cash == sale["cash"]
            remaining -= sold
            found.append(sale)
        if not frozen:
            expected = None
            for s in raw.span(order["token"], decided + delay, last_sale + 1e-9):
                if s["recv"] <= decided or s["recv"] > last_sale:
                    continue
                legs = sell_depth.walk(order["token"], "SELL", s, units)
                if legs:
                    expected = (s, legs)
                    break
            if expected is None:
                assert not found
            else:
                assert found and found[0]["packet"] == expected[0]["k"]
                assert [tuple(x) for x in found[0]["levels"]] == expected[1]
        if remaining:
            assert not found
            open_units += remaining
            campaigns.append(dict(key=key, episode=intent["episode"], funded=True, pnl=None))
            assert intent is admitted[-1]
        else:
            realized += pnl
            reset = found[-1]["recv"]
            ready = reset + 60
            campaigns.append(dict(key=key, episode=intent["episode"], funded=True, pnl=pnl))
    assert set(buys) <= {t["key"] for t in admitted} and set(sells) <= set(buys)
    assert row["realized_net"] == realized and row["cash"] == cash
    assert row["open_lots"] * lot == open_units
    flow = sum(o["premium"] * (1 if o["side"] == "SELL" else -1) for o in row["orders"])
    fees = sum(o["fees"] for o in row["orders"])
    assert flow == row["gross_premium_flow"] and fees == row["total_fees"]
    assert OPENING + flow - fees == cash
    sweep = max(realized, 0) // 2 if not open_units else 0
    assert row["sweep"] == sweep and row["retained_cash"] == cash - sweep
    if not open_units:
        assert cash == OPENING + realized
    return len(row["orders"])


def delays():
    return {"ordinary": .25, "adverse": 3.0}


def verify_rows(spec, rows, arms):
    """Audit EN527 parity rows keyed arm|profile|scenario|fee."""
    from dataclasses import asdict
    raw = RawDay(spec)
    total = 0
    for key, row in rows.items():
        _, profile, scenario, stress = key.split("|")
        total += audit(raw, row, asdict(arms[stress]), lot=spec.lot_units, tick=spec.tick_paise,
                       delay=delays()[scenario], last_sale=spec.calendar.last_sale,
                       flat=spec.calendar.flat, profile=profile)
    return total
