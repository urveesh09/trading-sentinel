"""Second reconstruction of every prompt-fill order from raw minute rows.

Standard library only: no engine, picker or study module is imported. Cues come
from the frozen EN608/EN584 lists; contract choice, cash, fills, exits and fees
are written again here from PLAN.md.

    python -B recompute_pf.py <new-receipt.json>
"""
from copy import deepcopy
from hashlib import sha256
from math import ceil, floor
from pathlib import Path
import json
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
EN584 = SIM / "2026-11-29-expiry-en584"
SNAPSHOTS = EN584 / "_local" / "benchmark-minute"
OPENING, ALLOWANCE, FIXED = 3_000_000, 1_000_000, 2360
OPEN, END, FLAT, LAST_SALE = 780 * 60, 900 * 60, 912 * 60, 914 * 60
HOLD, TTL, COOLDOWN, MAX_INTENTS = 480, 60, 60, 6
TICKS = (1, 10, 20, 40)
REACH = dict(NIFTY=200, SENSEX=400)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def rows_of(path, index, day, digest):
    """{'index' or (strike, right): {start second: (open, close, volume)}} after checking the seal."""
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Snapshot differs from its seal " + path.name)
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        found = conn.execute(
            "select kind, expiry, strike, opt, datetime, open, high, low, close, volume from candles"
            " where underlying=? and interval='1minute' and substr(datetime,1,10)=?", (index, day)).fetchall()
    finally:
        conn.close()
    series = {}
    for kind, expiry, strike, opt, stamp, opened, high, low, close, volume in found:
        if kind == "index" and not expiry:
            key = "index"
        elif kind == "option" and expiry == day:
            key = (float(strike), opt)
        else:
            continue
        prices = (opened, high, low, close)
        if not (all(p is not None and p > 0 for p in prices)
                and low <= min(opened, close) <= max(opened, close) <= high):
            continue
        start = int(stamp[11:13]) * 3600 + int(stamp[14:16]) * 60 + int(stamp[17:19])
        if start in series.setdefault(key, {}):
            raise ValueError("Duplicate raw bar")
        series[key][start] = (opened, close, volume)
    return series


def buy_price(rupees, tick, ticks):
    return (ceil(rupees * 100 / tick - 1e-8) + ticks) * tick


def sell_price(rupees, tick, ticks):
    return max((floor(rupees * 100 / tick + 1e-8) - ticks) * tick, 0)


def charge(premium, rate):
    return FIXED + round(premium * rate)


def pick(series, cue, kind, reach, lot, tick, buy_rate):
    """The contract and its 8% buy ceiling, from bars that ended at the cue second."""
    clock = cue["clock"]
    right = "CE" if cue["side"] == 1 else "PE"
    spot = series.get("index", {}).get(clock - 60)
    if kind != "CROSS" and spot is None:
        return None
    best = None
    for key, bars in series.items():
        if key == "index" or key[1] != right:
            continue
        if kind == "CROSS":
            if key[0] != cue["strike"]:
                continue
            distance = 0
        else:
            distance = cue["side"] * (key[0] - spot[1])
            if not 0 < distance <= reach:
                continue
        bar = bars.get(clock - 60)
        if bar is None or bar[2] is None or bar[2] <= 0:
            continue
        limit = floor(bar[1] * 108 / tick + 1e-8) * tick
        if limit <= 0 or limit * lot + charge(limit * lot, buy_rate) > ALLOWANCE:
            continue
        if best is None or distance < best[0]:
            best = (distance, key, limit)
    return None if best is None else best[1:]


def from_decision(bars, decided, last, include_decision):
    for start in sorted(bars):
        if start > last:
            return
        later = start >= decided if include_decision else start > decided
        if later and bars[start][2] is not None and bars[start][2] > 0:
            yield start, bars[start]


def day_book(series, cues, kind, reach, lot, tick, buy_rate, sell_rate, ticks, widen, include_decision=True):
    cash, lost, kept_back, realized = OPENING, 0, 0, 0
    ready, sent, orders = 0, 0, []
    for cue in sorted(cues, key=lambda c: c["clock"]):
        clock = cue["clock"]
        if not OPEN <= clock < END:
            continue
        choice = pick(series, cue, kind, reach, lot, tick, buy_rate)
        if choice is None:
            continue
        if sent == MAX_INTENTS:
            break
        if clock < ready:
            continue
        key, limit = choice
        limit += (ticks - 1) * tick if widen else 0
        expiry = min(clock + TTL, FLAT, END)
        if limit * lot + charge(limit * lot, buy_rate) + FIXED > min(cash - kept_back, ALLOWANCE - lost):
            continue
        sent += 1
        fill = None
        for start, bar in from_decision(series[key], clock, expiry, include_decision):
            price = buy_price(bar[0], tick, ticks)
            if price <= limit:
                fill = start, price
                break
        if fill is None:
            ready = expiry
            continue
        entered, price = fill
        paid = price * lot
        paid_fee = charge(paid, buy_rate)
        cash -= paid + paid_fee
        contract = f"{key[0]:g}-{key[1]}"
        orders.append(["BUY", contract, entered, clock, paid, paid_fee])
        end = min(entered + HOLD, FLAT)
        decided = end
        for now in range(entered + 60, end, 60):
            mark = series[key].get(now - 60)
            if mark is None or now - 60 < entered:
                continue
            gross = sell_price(mark[1], tick, ticks) * lot
            net = gross - charge(gross, sell_rate) - paid - paid_fee
            if 100 * net <= -35 * paid or 100 * net >= 50 * paid:
                decided = now
                break
        for start, bar in from_decision(series[key], decided, LAST_SALE, include_decision):
            price = sell_price(bar[0], tick, ticks)
            if price <= 0:
                continue
            gross = price * lot
            fee = charge(gross, sell_rate)
            gain = gross - fee - paid - paid_fee
            cash += gross - fee
            lost += max(0, -gain)
            kept_back += max(0, gain)
            realized += gain
            orders.append(["SELL", contract, start, decided, gross, fee])
            ready = start + COOLDOWN
            break
        else:
            realized -= paid + paid_fee
            break
    return dict(orders=orders, net=realized)


def cue_lists(index, day, cross, counts):
    """{(arm, side): cues} for one date."""
    out = {}
    if index == "SENSEX":
        events = cross["SENSEX-" + day]["profiles_by_fee"]["0"]["CROSS_OPEN"]
        out["CROSS", "CHOSEN"] = events
        out["CROSS", "OPPOSITE"] = [dict(e, side=-e["side"]) for e in events]
    clocks = counts[index]["sessions"][day]["clocks"]
    for arm, source in (("E032", "E03.2_RAW"), ("P21", "P21_ARCHIVED_THESIS")):
        for side, sign in (("CHOSEN", 1), ("OPPOSITE", -1)):
            out[arm, side] = [dict(clock=c, side=sign * d) for c, d in clocks[source]]
    return out


def as_rows(book):
    return [[o["side"], o["contract"], o["proxy_open"], o["decision"], o["premium"], o["fees"]]
            for o in book["orders"]]


def main(target):
    frozen = load(HERE / "freeze.json")
    cross = load(SIM / "2026-11-29-expiry-en604" / "EN608-counts.json")["sessions"]
    counts = load(EN584 / "benchmark-counts.json")
    coverage = load(SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json")["days"]
    books_checked = orders_checked = 0
    daily, mismatches, planted = {}, [], None
    for index, arms in frozen["arms"].items():
        for day, row in sorted(counts[index]["sessions"].items()):
            stored = load(HERE / "_local" / "books" / f"{index}-{day}.json")["books"]
            series = rows_of(SNAPSHOTS / f"{index}-{day}.sqlite", index, day, row["database_sha256"])
            info = coverage[index][day]
            lot, tick = info["lot"], info["tick_reference_paise"]
            buy_rate, sell_rate = info["tariff_component_proxy"]
            cues = cue_lists(index, day, cross, counts)
            for arm in arms:
                for side in frozen["sides"]:
                    for lane in frozen["lanes"]:
                        for ticks in TICKS:
                            name = f"{arm}|{side}|{lane}|{ticks}"
                            mine = day_book(series, cues[arm, side], "CROSS" if arm == "CROSS" else "NEAREST",
                                            REACH[index], lot, tick, buy_rate, sell_rate, ticks, lane == "PROMPT")
                            theirs = as_rows(stored[name])
                            sold = {o["key"] for o in stored[name]["orders"] if o["side"] == "SELL"}
                            net = stored[name]["realized_net"] - sum(
                                o["premium"] + o["fees"] for o in stored[name]["orders"]
                                if o["side"] == "BUY" and o["key"] not in sold)
                            if mine["orders"] != theirs or mine["net"] != net:
                                mismatches.append([index, day, name])
                            if planted is None and theirs:
                                altered = deepcopy(theirs)
                                altered[0][4] += 1
                                planted = mine["orders"] != altered
                            books_checked += 1
                            orders_checked += len(theirs)
                            daily.setdefault(f"{arm}|{index}|{side}|{lane}|{ticks}", {})[day] = mine["net"]
    if mismatches:
        raise AssertionError(f"{len(mismatches)} books differ, first {mismatches[:5]}")
    if not planted or not orders_checked:
        raise AssertionError("The one-paisa control did not fail or nothing was compared")
    totals = {}
    for name, nets in daily.items():
        years = sorted({d[:4] for d in nets})
        totals[name] = dict(net=sum(nets.values()),
                            by_year={y: sum(v for d, v in nets.items() if d[:4] == y) for y in years},
                            net_without_best_two=sum(nets.values()) - sum(sorted(nets.values())[-2:]))
    results = load(HERE / "results.json")["summaries"]
    fields = 0
    for name, value in totals.items():
        theirs = results[name]
        pairs = [(value["net"], theirs["net"]), (value["net_without_best_two"], theirs["net_without_best_two"])]
        pairs += [(value["by_year"][y], theirs["by_year"][y]["net"]) for y in value["by_year"]]
        if any(a != b for a, b in pairs):
            raise AssertionError("Summary differs " + name)
        fields += len(pairs)
    receipt = dict(check="Separate standard-library rebuild", books=books_checked, orders=orders_checked,
                   summary_fields=fields, mismatches=0, one_paisa_change_detected=planted)
    path = HERE / target
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(receipt)


if __name__ == "__main__":
    main(sys.argv[1])
