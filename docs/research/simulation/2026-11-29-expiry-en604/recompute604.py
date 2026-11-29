"""Second reconstruction of every EN606-609/614 order and summary from raw rows.

Standard library only. It imports no engine, picker or EN604-614 module. Prices,
fees and tradable-open rules come from recompute594.py, written for the previous
batch by a different developer session than the one that built EN604-614. This
file adds only the two source expressions, from the written rules.

    python -B recompute604.py <new-receipt.json>
"""
from copy import deepcopy
from hashlib import sha256
from math import floor
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
sys.path.insert(0, str(SIM / "2026-11-29-expiry-en594"))
from recompute594 import (ALLOWANCE, COOLDOWN, FIXED, FLAT, HOLD, LAST_SALE, MAX_ORDERS, OPENING, TTL,
                          buy_price, charge, load, sell_price, traded)

EN584 = SIM / "2026-11-29-expiry-en584"
OPEN, END = 780 * 60, 900 * 60


def rows_of(index, day):
    path = EN584 / "_local" / "benchmark-minute" / f"{index}-{day}.sqlite"
    expected = load(path.with_suffix(".json"))["database_sha256"]
    if sha256(path.read_bytes()).hexdigest() != expected:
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
        if kind != "option" or expiry != day:
            continue
        if not (all(p is not None and p > 0 for p in (opened, high, low, close))
                and low <= min(opened, close) <= max(opened, close) <= high):
            continue
        h, m, s = (int(v) for v in stamp[11:19].split(":"))
        start = h * 3600 + m * 60 + s
        key = (float(strike), opt)
        if start in series.setdefault(key, {}):
            raise ValueError("Duplicate raw bar")
        series[key][start] = (opened, close, volume)
    return series


def last_known(clock):
    """Start second of the newest minute bar that has ended at `clock` and is under 60 s old."""
    return clock // 60 * 60 - 60


def pick(series, event, kind, lot, tick, buy_rate, fixed):
    right = "CE" if event["side"] == 1 else "PE"
    best = None
    for key, bars in series.items():
        if key[1] != right:
            continue
        if kind == "CROSS":
            if key[0] != event["strike"]:
                continue
            distance = 0
        else:
            distance = event["side"] * (key[0] - event["spot"])
            if not 0 < distance <= 200:
                continue
        bar = bars.get(last_known(event["clock"]))
        if bar is None or bar[2] is None or bar[2] <= 0:
            continue
        limit = floor(bar[1] * 108 / tick + 1e-8) * tick
        if limit <= 0 or limit * lot + charge(limit * lot, buy_rate, fixed) + fixed > ALLOWANCE:
            continue
        if best is None or distance < best[0]:
            best = (distance, key, limit)
    return None if best is None else best[1:]


def day_book(series, events, kind, row, delay, ticks, fixed, no_better):
    lot, tick = row["lot"], row["tick_reference_paise"]
    buy_rate, sell_rate = row["tariff_component_proxy"]
    cash, lost, quarantined = OPENING, 0, 0
    ready, orders, sent, unresolved, realized, trades = OPEN, [], 0, 0, 0, []
    for event in sorted(events, key=lambda e: e["clock"]):
        clock = event["clock"]
        if not OPEN <= clock < END:
            continue
        choice = pick(series, event, kind, lot, tick, buy_rate, fixed)
        if choice is None:
            continue
        if sent == MAX_ORDERS:
            break
        if clock < ready:
            continue
        key, limit = choice
        arrival = clock + delay
        expiry = min(arrival + TTL, FLAT, END)
        if expiry < arrival:
            continue
        unit = limit * lot + charge(limit * lot, buy_rate, fixed)
        if unit + fixed > min(cash - quarantined, ALLOWANCE - lost):
            continue
        sent += 1
        floor_price = buy_price(series[key][last_known(clock)][1], tick, ticks) if no_better else 0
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
        decided = end
        for now in range(entered + 60, end, 60):
            mark = series[key].get(now - 60)
            if mark is None or now - 60 < entered:
                continue
            gross = sell_price(mark[1], tick, ticks) * lot
            net = gross - charge(gross, sell_rate, fixed) - paid - paid_fee
            if 100 * net <= -35 * paid or 100 * net >= 50 * paid:
                decided = now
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
            trades.append(dict(decision=clock, strike=key[0], right=key[1], net=proceeds - cost,
                               gross=gross - paid, fees=fee + paid_fee))
            orders.append(("SELL", key, start, decided, gross, fee))
            ready = start + COOLDOWN
            break
        else:
            unresolved += 1
            break
    return dict(orders=orders, cash=cash, realized=realized, unresolved=unresolved, trades=trades)


def stored_orders(book):
    out = []
    for o in book["orders"]:
        strike, right = o["contract"].split("-")[-2:]
        out.append((o["side"], (float(strike), right), o["proxy_open"], o["decision"], o["premium"], o["fees"]))
    return out


def same_book(mine, theirs):
    return (mine["orders"] == stored_orders(theirs) and mine["cash"] == theirs["cash"]
            and mine["realized"] == theirs["realized_net"] and mine["unresolved"] == theirs["open_lots"])


def totals(per_day):
    """{day: reconstructed book} -> the report fields, computed here rather than copied."""
    trades = [t for b in per_day.values() for t in b["trades"]]
    traded_days = {d: b for d, b in per_day.items() if b["orders"]}
    ranked = sorted((b["realized"] for b in traded_days.values()), reverse=True)
    net = sum(b["realized"] for b in per_day.values())
    years = {}
    for d, b in per_day.items():
        years[d[:4]] = years.get(d[:4], 0) + b["realized"]
    return dict(net=net, trades=len(trades), traded_dates=len(traded_days),
                wins=sum(t["net"] > 0 for t in trades), gross_before_fees=sum(t["gross"] for t in trades),
                fees=sum(t["fees"] for t in trades), net_without_two_best_dates=net - sum(ranked[:2]),
                net_by_year=dict(sorted(years.items())), unresolved=sum(b["unresolved"] for b in per_day.values()))


def sources():
    """{(index, day): {fee: {profile: (kind, events)}}} from the saved count files."""
    phase = load(HERE / "EN605-results.json")["sessions"]
    cross = load(HERE / "EN608-counts.json")["sessions"]
    follow = load(HERE / "EN614-counts.json")["sessions"]
    out = {}
    for key, s in phase.items():
        if s["index"] != "NIFTY":
            continue
        union = s["profiles"]["PHASE1"]
        profiles = {p: ("NIFTY", s["profiles"][p]) for p in ("PHASE0", "PHASE1", "PHASE2")}
        for delay in (10, 30):
            profiles[f"DELAY{delay}"] = ("NIFTY", [dict(e, clock=e["clock"] + delay) for e in union
                                                    if e["clock"] + delay < END])
        out[("NIFTY", s["day"])] = {"0": profiles, "500": profiles}
    for key, s in cross.items():
        row = {}
        for fee in ("0", "500"):
            dated = s["profiles_by_fee"][fee]
            flipped = [dict(e, side=-e["side"], right="PE" if e["right"] == "CE" else "CE")
                       for e in dated["CROSS_OPEN"]]
            row[fee] = {"CROSS1250": ("CROSS", dated["CROSS1250"]), "CROSS_OPEN": ("CROSS", dated["CROSS_OPEN"]),
                        "CROSS_OPPOSITE": ("CROSS", flipped)}
            for name in ("CROSS614_NET", "CROSS614_EACH"):
                row[fee][name] = ("CROSS", follow[key]["profiles"][name])
        out[("SENSEX", s["day"])] = row
    return out


def main(target):
    coverage = load(SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json")["days"]
    money = load(HERE / "money-results.json")
    extra = load(HERE / "EN614-results.json")
    table = sources()
    rebuilt, compared, mismatches, planted = {}, dict(en606_609=[0, 0], en614=[0, 0]), [], None
    for (index, day), by_fee in sorted(table.items()):
        series = rows_of(index, day)
        name = f"{index}-{day}.json"
        groups = [("en606_609", load(HERE / "_local" / "money-books" / name)["books"])]
        if index == "SENSEX":
            groups.append(("en614", load(HERE / "_local" / "en614-books" / name)["books"]))
        for group, books in groups:
            for label, stored in books.items():
                profile, delay, ticks, fee, no_better = label.split("|")
                kind, events = by_fee[fee][profile]
                mine = day_book(series, events, kind, coverage[index][day], float(delay), int(ticks),
                                FIXED + int(fee), bool(int(no_better)))
                compared[group][0] += 1
                compared[group][1] += len(mine["orders"])
                if not same_book(mine, stored):
                    mismatches.append([group, index, day, label])
                rebuilt.setdefault((group, index, label), {})[day] = mine
                if planted is None and stored["orders"]:
                    changed = deepcopy(stored)
                    changed["orders"][0]["premium"] += 1
                    planted = same_book(mine, stored) and not same_book(mine, changed)
    fields = ("net", "trades", "traded_dates", "wins", "gross_before_fees", "fees",
              "net_without_two_best_dates", "net_by_year", "unresolved")
    summary_checks, summary_mismatches = 0, []
    for (group, index, label), per_day in rebuilt.items():
        saved = money["summaries"][index][label] if group == "en606_609" else extra["summaries"][label]
        mine = totals(per_day)
        for field in fields:
            summary_checks += 1
            if mine[field] != saved[field]:
                summary_mismatches.append([group, label, field, mine[field], saved[field]])
    if len(rebuilt) != sum(len(v) for v in money["summaries"].values()) + len(extra["summaries"]):
        raise ValueError("A reported profile was not rebuilt")
    receipt = dict(scope="Standard-library reconstruction from sealed raw rows; second author relative to EN604-614",
                   books={k: v[0] for k, v in compared.items()}, orders={k: v[1] for k, v in compared.items()},
                   mismatching_books=mismatches, summary_fields_checked=summary_checks,
                   mismatching_summary_fields=summary_mismatches, planted_one_paisa_change_detected=planted,
                   not_covered="Cue generation (see check-cross.json and EN605 prefix checks) and the tariff proxy itself",
                   money_results_sha256=sha256((HERE / "money-results.json").read_bytes()).hexdigest(),
                   en614_results_sha256=sha256((HERE / "EN614-results.json").read_bytes()).hexdigest())
    Path(target).open("x", encoding="utf-8", newline="\n").write(
        __import__("json").dumps(receipt, indent=2, sort_keys=True) + "\n")
    print("books", receipt["books"], "orders", receipt["orders"])
    print("book mismatches", len(mismatches), mismatches[:4])
    print("summary fields", summary_checks, "mismatches", len(summary_mismatches), summary_mismatches[:4])
    print("planted change detected", planted)


if __name__ == "__main__":
    main(sys.argv[1])
