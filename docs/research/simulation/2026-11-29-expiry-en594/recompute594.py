"""Second reconstruction of every entry-money order from raw rows. Standard library only.

Imports no engine, picker or study module: the contract choice, the fills, the
fees, the exits and the session wallet are written again from the frozen rules.
Same author as the replay.

    python -B recompute594.py <new-receipt.json>
"""
from hashlib import sha256
import json
from math import ceil, floor
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
EN584 = SIM / "2026-11-29-expiry-en584"
OPENING, ALLOWANCE, FIXED = 3_000_000, 1_000_000, 2360
FLAT, LAST_SALE, HOLD, TTL, COOLDOWN, REACH, MAX_ORDERS = 912 * 60, 914 * 60, 480, 60, 60, 200, 6


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def rows_of(path, day, digest):
    """{'index': {start second: bar}, (strike, side): {...}} with the sealed snapshot checked first."""
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Snapshot differs from the freeze: {path.name}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        found = conn.execute(
            "select kind, expiry, strike, opt, datetime, open, high, low, close, volume from candles"
            " where underlying='NIFTY' and interval='1minute' and substr(datetime,1,10)=?", (day,)).fetchall()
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
        if not (all(p is not None and p > 0 for p in prices) and low <= min(opened, close) <= max(opened, close) <= high):
            continue
        h, m, s = (int(v) for v in stamp[11:19].split(":"))
        start = h * 3600 + m * 60 + s
        if start in series.setdefault(key, {}):
            raise ValueError("Duplicate raw bar")
        series[key][start] = (opened, close, volume)
    return series


def buy_price(rupees, tick, ticks):
    return (ceil(rupees * 100 / tick - 1e-8) + ticks) * tick


def sell_price(rupees, tick, ticks):
    return max((floor(rupees * 100 / tick + 1e-8) - ticks) * tick, 0)


def charge(premium, rate, fixed):
    return fixed + round(premium * rate)


def pick(series, clock, side, lot, tick, buy_rate, fixed):
    spot = series["index"].get(clock - 60)
    if spot is None:
        return None
    best = None
    for key, bars in series.items():
        if key == "index" or key[1] != ("CE" if side == 1 else "PE"):
            continue
        distance = side * (key[0] - spot[1])
        bar = bars.get(clock - 60)
        if not 0 < distance <= REACH or bar is None or bar[2] is None or bar[2] <= 0:
            continue
        limit = floor(bar[1] * 108 / tick + 1e-8) * tick
        if limit <= 0 or limit * lot + charge(limit * lot, buy_rate, fixed) > ALLOWANCE:
            continue
        if best is None or distance < best[0]:
            best = (distance, key, limit)
    return None if best is None else best[1:]


def traded(bars, low, high, after):
    for start in sorted(bars):
        if low <= start <= high and start > after and bars[start][2] is not None and bars[start][2] > 0:
            yield start, bars[start]


def day_book(series, events, window, lot, tick, buy_rate, sell_rate, delay, ticks, fixed, no_better):
    cash, lost, quarantined = OPENING, 0, 0
    ready, orders, sent, unresolved, realized = window[0] * 60, [], 0, 0, 0
    wanted = {m * 60: d for m, d in events}
    for clock in range(window[0] * 60, window[1] * 60, 60):
        if clock not in wanted:
            continue
        choice = pick(series, clock, wanted[clock], lot, tick, buy_rate, fixed)
        if choice is None:
            continue
        if sent == MAX_ORDERS:
            break
        if clock < ready:
            continue
        key, limit = choice
        arrival = clock + delay
        expiry = min(arrival + TTL, FLAT, window[1] * 60)
        if expiry < arrival:
            continue
        unit = limit * lot + charge(limit * lot, buy_rate, fixed)
        if unit + fixed > min(cash - quarantined, ALLOWANCE - lost):
            continue
        sent += 1
        floor_price = buy_price(series[key][clock - 60][1], tick, ticks) if no_better else 0
        fill = None
        for start, bar in traded(series[key], arrival, expiry, clock):
            price = max(buy_price(bar[0], tick, ticks), floor_price)
            if price <= limit:
                fill = start, price
                break
        if fill is None:
            ready = expiry
            continue
        entered, price = fill
        paid = price * lot
        paid_fee = charge(paid, buy_rate, fixed)
        cash -= paid + paid_fee
        orders.append(("BUY", key, entered, clock, paid, paid_fee))
        end = min(entered + HOLD, FLAT)
        decided, reason = end, "FLAT" if end == FLAT else "H480"
        for now in range(entered + 60, end, 60):
            mark = series[key].get(now - 60)
            if mark is None or now - 60 < entered:
                continue
            gross = sell_price(mark[1], tick, ticks) * lot
            net = gross - charge(gross, sell_rate, fixed) - paid - paid_fee
            if 100 * net <= -35 * paid:
                decided, reason = now, "NET_STOP"
                break
            if 100 * net >= 50 * paid:
                decided, reason = now, "NET_TARGET"
                break
        for start, bar in traded(series[key], decided + delay, LAST_SALE, decided):
            price = sell_price(bar[0], tick, ticks)
            if price <= 0:
                continue
            gross = price * lot
            fee = charge(gross, sell_rate, fixed)
            proceeds, cost = gross - fee, paid + paid_fee
            cash += proceeds
            lost += max(0, cost - proceeds)
            quarantined += max(0, proceeds - cost)
            realized += proceeds - cost
            orders.append(("SELL", key, start, decided, gross, fee))
            ready = start + COOLDOWN
            break
        else:
            unresolved += 1
            break
    return dict(orders=orders, cash=cash, realized=realized, unresolved=unresolved)


def engine_orders(book, day):
    out = []
    for o in book["orders"]:
        strike, side = o["contract"].split("-")[-2:]
        out.append((o["side"], (float(strike), side), o["proxy_open"], o["decision"], o["premium"], o["fees"]))
    return out


def check(books_by_date, events_by_date, window, sessions, coverage, scenarios, snapshot):
    compared = dict(books=0, orders=0, net=0)
    mismatches = []
    totals = {}
    for day, digest in sessions.items():
        series = rows_of(snapshot(day), day, digest)
        row = coverage[day]
        buy_rate, sell_rate = row["tariff_component_proxy"]
        for delay, ticks, fee_add, no_better in scenarios:
            key = f"{delay}|{ticks}|{fee_add}|{int(no_better)}"
            mine = day_book(series, events_by_date.get(day, []), window, row["lot"], row["tick_reference_paise"],
                            buy_rate, sell_rate, delay, ticks, FIXED + fee_add, no_better)
            theirs = books_by_date(day, key)
            compared["books"] += 1
            compared["orders"] += len(mine["orders"])
            compared["net"] += mine["realized"]
            totals[key] = totals.get(key, 0) + mine["realized"]
            if (mine["orders"] != engine_orders(theirs, day) or mine["cash"] != theirs["cash"]
                    or mine["realized"] != theirs["realized_net"] or mine["unresolved"] != theirs["open_lots"]):
                mismatches.append([day, key])
    return compared, mismatches, totals


def main(target):
    freeze = load(HERE / "entries-freeze.json")
    results = load(HERE / "EN598-599-results.json")
    coverage = load(SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json")["days"]["NIFTY"]
    snapshot = lambda day: EN584 / "_local" / "benchmark-minute" / f"NIFTY-{day}.sqlite"
    receipt = dict(scope="Standard-library reconstruction from raw rows; same author as the replay",
                   profiles={})
    for name, profile in freeze["profiles"].items():
        stored = {day: load(HERE / "_local" / "entry-books" / f"{name}-NIFTY-{day}.json")["books"]
                  for day in freeze["sessions"]}
        compared, mismatches, totals = check(lambda d, k: stored[d][k], profile["events"], profile["window"],
                                             freeze["sessions"], coverage, freeze["scenarios"], snapshot)
        reported = {k: v["net"] for k, v in results["profiles"][name]["scenarios"].items()}
        receipt["profiles"][name] = dict(books=compared["books"], orders=compared["orders"],
                                         mismatching_books=mismatches,
                                         scenario_totals_equal_report=totals == reported)
        print(name, compared, "mismatches", len(mismatches), "totals equal", totals == reported, flush=True)
    # The same code against EN584's retained E03.2 books, which another script produced.
    counts = load(EN584 / "benchmark-counts.json")["NIFTY"]["sessions"]
    old = {day: load(EN584 / "_local" / "benchmark-books" / f"NIFTY-{day}.json")["books"] for day in freeze["sessions"]}

    def reference(day, key):
        book = old[day][f"E03.2_RAW|{key}"]
        tokens = {}
        for o in book["orders"]:
            tokens.setdefault(o["token"], None)
        return dict(book, orders=[dict(o, contract=names[day][o["token"]]) for o in book["orders"]])

    names = {day: token_names(snapshot(day), day) for day in freeze["sessions"]}
    events = {day: [(c // 60, d) for c, d in counts[day]["clocks"]["E03.2_RAW"]] for day in freeze["sessions"]}
    compared, mismatches, totals = check(reference, events, (780, 900), freeze["sessions"], coverage,
                                         freeze["scenarios"], snapshot)
    receipt["en584_reference"] = dict(books=compared["books"], orders=compared["orders"],
                                      mismatching_books=mismatches, net_paise_primary_a=totals["0.25|1|0|0"])
    print("EN584 reference", compared, "mismatches", len(mismatches), "A net", totals["0.25|1|0|0"] / 100)
    # The comparison must notice a change of one paisa in a stored order.
    name, profile = next(iter(freeze["profiles"].items()))
    stored = {day: load(HERE / "_local" / "entry-books" / f"{name}-NIFTY-{day}.json")["books"]
              for day in freeze["sessions"]}
    day, key = next((d, k) for d in stored for k, b in stored[d].items() if b["orders"])
    stored[day][key]["orders"][0]["premium"] += 1
    _, planted, _ = check(lambda d, k: stored[d][k], profile["events"], profile["window"], freeze["sessions"],
                          coverage, freeze["scenarios"], snapshot)
    receipt["planted_one_paisa_change_detected"] = planted == [[day, key]]
    Path(target).open("x", encoding="utf-8", newline="\n").write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print("planted change detected", receipt["planted_one_paisa_change_detected"])


def token_names(path, day):
    """The engine numbers series in sorted (kind, expiry, strike, side) order; rebuilt here to name EN584's tokens."""
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        found = conn.execute(
            "select distinct kind, expiry, strike, opt from candles where underlying='NIFTY' and interval='1minute'"
            " and substr(datetime,1,10)=? and open>0 and high>0 and low>0 and close>0"
            " and low<=min(open,close) and max(open,close)<=high", (day,)).fetchall()
    finally:
        conn.close()
    keys = sorted((k, e, s, o) for k, e, s, o in found
                  if (k == "index" and not e) or (k == "option" and e == day))
    return {t: f"NIFTY-{day}-{s:g}-{o}" for t, (k, e, s, o) in enumerate(keys, start=1) if k == "option"}


if __name__ == "__main__":
    main(sys.argv[1])
