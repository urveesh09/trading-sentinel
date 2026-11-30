"""Second EN623 implementation from raw rows. No study or engine module.

    python -B check623.py fit <fit623.json>                       # before the freeze
    python -B check623.py results <results623.json> <new>         # after the score

Ratios come from the panel's raw source rows read here; prices from the sealed
pricing snapshots through the standard-library reader. numpy only repeats the
seeded bootstrap.
"""
from contextlib import closing
from math import floor, sqrt
from pathlib import Path
import json
import sqlite3
import statistics
import sys

import numpy as np

import replay630 as P

R = P.R
HERE = Path(__file__).resolve().parent
SIM = HERE.parent
PANEL = SIM / "2026-11-03-expiry-e02" / "_local"
EXPORT = SIM / "2026-11-17-expiry-en" / "_local" / "exam2026.sqlite"
MARK = dict(NIFTY=6, SENSEX=20)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def raw_panel(index, day):
    local = index == "NIFTY" and day[:4] in ("2024", "2025")
    path = PANEL / f"{day[:4]}.sqlite" if local else EXPORT
    where = "" if local else f"underlying='{index}' and "
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        rows = conn.execute("select kind, strike, opt, datetime, open, high, low, close, volume from candles"
                            f" where {where}datetime between ? and ?",
                            (day + " 09:15:00", day + " 15:29:00")).fetchall()
    spot, options, listed = {}, {}, set()
    for kind, strike, opt, stamp, o, h, low, c, volume in rows:
        slot = (int(stamp[11:13]) - 9) * 60 + int(stamp[14:16]) - 15
        if kind == "option":
            listed.add((float(strike), opt))
        if not (0 <= slot < 375 and all(v is not None and v > 0 for v in (o, h, low, c))
                and low <= min(o, c) <= max(o, c) <= h):
            continue
        if kind == "index":
            spot[slot] = c
        elif kind == "option" and volume is not None and volume >= 0:
            options.setdefault((float(strike), opt), {})[slot] = (c, volume)
    return spot, options, listed


def ratios(index, day):
    spot, options, listed = raw_panel(index, day)
    strikes = sorted(k for k, r in listed if r == "CE" and (k, "PE") in listed)
    out = []
    for minute in range(780, 880):
        slot = minute - 556
        if slot not in spot:
            continue
        best = sorted(strikes, key=lambda k: (abs(k - spot[slot]), k))[0]
        legs = [options.get((best, r), {}).get(slot) for r in ("CE", "PE")]
        if any(leg is None or leg[1] <= 0 for leg in legs):
            continue
        window = [spot.get(s) for s in range(slot - 30, slot + 1)]
        if any(v is None for v in window):
            continue
        sigma = statistics.median(abs(b - a) for a, b in zip(window, window[1:])) / .67449
        if sigma <= 0:
            continue
        out.append(dict(minute=minute, strike=best, ratio=(legs[0][0] + legs[1][0]) / (sigma * sqrt(930 - minute))))
    return out


def quantile(values, q):
    v = sorted(values)
    h = (len(v) - 1) * q
    low = floor(h)
    return v[low] + (h - low) * (v[min(low + 1, len(v) - 1)] - v[low])


def cell(minute):
    return 0 if minute < 810 else 1 if minute < 840 else 2 if minute < 870 else 3


def check_fit(fit, counted):
    cuts = {}
    for index, part in fit["indices"].items():
        cells = [[], [], [], []]
        for day, theirs in sorted(part["minute_ratios"].items()):
            mine = ratios(index, day)
            P.same([(m["minute"], m["strike"]) for m in mine],
                   [(m["minute"], m["strike"]) for m in theirs], f"fit minutes {index} {day}")
            for a, b in zip(mine, theirs):
                counted["fit_ratios"] = counted.get("fit_ratios", 0) + P.same(a["ratio"], b["ratio"], "ratio")
            for m in mine:
                cells[cell(m["minute"])].append(m["ratio"])
        cuts[index] = [[quantile(c, 1 / 3), quantile(c, 2 / 3)] for c in cells]
        for n in range(4):
            for q in range(2):
                P.same(cuts[index][n][q], part["cuts"][n][q], f"cut {index} {n} {q}")
    return cuts


def pricing(index, day, counts, coverage):
    row, info = counts[index]["sessions"][day], coverage[index][day]
    return dict(series=R.rows_of(R.SNAPSHOTS / f"{index}-{day}.sqlite", index, day, row["database_sha256"]),
                lot=info["lot"], tick=info["tick_reference_paise"], buy=info["tariff_component_proxy"][0],
                sell=info["tariff_component_proxy"][1])


def straddle(data, strike, minute, hold, ticks):
    paid_total = net_total = 0
    for right in ("CE", "PE"):
        bars = data["series"].get((strike, right), {})
        entry, leave = bars.get(minute * 60), bars.get((minute + hold) * 60)
        if entry is None or leave is None or not entry[2] or not leave[2] or entry[2] <= 0 or leave[2] <= 0:
            return None
        paid = R.buy_price(entry[0], data["tick"], ticks) * data["lot"]
        fee = R.charge(paid, data["buy"])
        price = R.sell_price(leave[0], data["tick"], ticks)
        gross = price * data["lot"]
        net = gross - R.charge(gross, data["sell"]) - paid - fee if price > 0 else -paid - fee
        paid_total += paid
        net_total += net
    return net_total / paid_total


def boot_p(values, seed=623, draws=10_000):
    values = np.asarray(values, float)
    rng = np.random.default_rng(seed)
    return float((values[rng.integers(0, len(values), (draws, len(values)))].mean(axis=1) <= 0).mean())


def check_results(results_name, target):
    results = load(HERE / results_name)
    fit = load(HERE / "fit623.json")
    counted = dict(figures=0)
    cuts = check_fit(fit, counted)
    counts = load(R.EN584 / "benchmark-counts.json")
    coverage = load(SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json")["days"]
    planted = False
    tests = {}
    for index, part in results["indices"].items():
        diffs = {}
        for day, row in sorted(part["days"].items()):
            data = pricing(index, day, counts, coverage)
            mine = ratios(index, day)
            P.same([(m["minute"], m["strike"]) for m in mine],
                   [(m["minute"], m["strike"]) for m in row["minutes"]], f"minutes {index} {day}")
            for a, b in zip(mine, row["minutes"]):
                P.same(a["ratio"], b["ratio"], "ratio")
                cheap = a["ratio"] <= cuts[index][cell(a["minute"])][0]
                P.same(cheap, b["cheap"], f"tercile {index} {day} {a['minute']}")
                for hold in (8, 30):
                    value = straddle(data, a["strike"], a["minute"], hold, MARK[index])
                    theirs = b["returns"][str(hold)]
                    if value is None or theirs is None:
                        P.same(value, theirs, f"return {index} {day} {a['minute']} {hold}")
                    else:
                        P.same(float(value), float(theirs), f"return {index} {day} {a['minute']} {hold}")
                        if not planted:
                            planted = abs(value - (theirs + 1e-4)) > 1e-6
                    counted["returns"] = counted.get("returns", 0) + 1
                    a.setdefault("returns", {})[hold] = value
                a["cheap"] = cheap
            diffs[day] = mine
        for key, stored in part["parts"].items():
            label, hold = key.split("|")
            hold = int(hold[:-1])
            years = ("2026",) if label == "test_2026" else ("2024", "2025")
            found = {}
            for day, minutes in sorted(diffs.items()):
                if day[:4] not in years:
                    continue
                low = [m["returns"][hold] for m in minutes if m["cheap"] and m["returns"][hold] is not None]
                high = [m["returns"][hold] for m in minutes if not m["cheap"] and m["returns"][hold] is not None]
                if len(low) >= 5 and len(high) >= 5:
                    found[day] = (statistics.fmean(low) - statistics.fmean(high), statistics.fmean(low),
                                  statistics.fmean(high))
            P.same(sorted(found), sorted(stored["by_date"]), "qualifying dates " + key)
            for day, values in found.items():
                for a, b in zip(values, stored["by_date"][day]):
                    counted["figures"] += P.same(float(a), float(b), f"date difference {key} {day}")
            summary = stored["summary"]
            d = [v[0] for v in found.values()]
            cheap = [v[1] for v in found.values()]
            counted["figures"] += P.same(len(d), summary["dates"], "date count " + key)
            counted["figures"] += P.same(statistics.fmean(d), summary["mean_difference"], "mean " + key)
            counted["figures"] += P.same(statistics.fmean(cheap), summary["cheap_mean_return"], "cheap " + key)
            counted["figures"] += P.same(boot_p(d), summary["p_one_sided"], "p " + key)
            counted["figures"] += P.same(statistics.fmean(d) / (statistics.stdev(d) / sqrt(len(d))),
                                         summary["t"], "t " + key)
            counted["figures"] += P.same(statistics.fmean(sorted(d)[:-2]), summary["mean_without_best_two"],
                                         "without best two " + key)
            if label == "test_2026" and hold == 8:
                tests[index] = dict(p=boot_p(d), mean=statistics.fmean(d), dates=len(d),
                                    wo2=statistics.fmean(sorted(d)[:-2]), cheap=statistics.fmean(cheap))
    passed = all(t["p"] < .025 and t["mean"] > 0 and t["dates"] >= 20 and t["wo2"] > 0 for t in tests.values())
    P.same("PASS" if passed else "FAIL", results["result"]["verdict"], "verdict")
    P.same(bool(passed and tests["SENSEX"]["cheap"] > 0), results["result"]["en633_test_j_opens"], "(j) rule")
    if not planted:
        raise P.Mismatch("The planted change was not detected")
    receipt = dict(check="Second EN623 implementation from raw rows", mismatches=0,
                   planted_change_detected=True, **counted)
    P.write_new(HERE / target, receipt)
    print(receipt)


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        counted = {}
        check_fit(load(HERE / sys.argv[2]), counted)
        print("second implementation: fit ratios and cuts, mismatches 0", counted)
    else:
        check_results(sys.argv[2], sys.argv[3])
