"""Independent rebuild of the direction lab. Reconstruction only; it chooses nothing.

    python -B check617.py a <new-receipt.json>        # after the A run, before B
    python -B check617.py b <new-receipt.json>        # after the single B run
    python -B check617.py exposed <new-receipt.json>

Own SQL, own arrays, own sigma, own rules, own outcomes and statistics. It
imports no lab module. numpy is used only to repeat the seeded bootstrap draw
and for percentiles.
"""
from math import ceil, floor, isclose, sqrt
from pathlib import Path
import json
import sqlite3
import statistics
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
RESEARCH = SIM.parent
SLOTS = 375


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def good(bar):
    o, h, l, c = bar
    return all(v is not None and v > 0 and v == v and v != float("inf") for v in bar) and l <= min(o, c) <= max(o, c) <= h


def slot(stamp):
    return int(stamp[0:2]) * 60 + int(stamp[3:5]) - 555


def series(rows):
    """(open list, close list) from {slot: (o, h, l, c)}; invalid or absent rows are None."""
    opens, closes = [None] * SLOTS, [None] * SLOTS
    for at, bar in rows.items():
        if 0 <= at < SLOTS and good(bar):
            opens[at], closes[at] = bar[0], bar[3]
    return opens, closes


def lab_day(row, day):
    if not ("2019-01-01" <= day <= "2022-12-31"):
        raise PermissionError(day)
    out = {}
    for kind, expiry, names in (("index", "", row["index_mirrors"]),
                                ("future", row["front_expiry"], row["future_mirrors"])):
        merged = {}
        for name in names:
            conn = sqlite3.connect((RESEARCH / name).resolve().as_uri() + "?mode=ro", uri=True)
            try:
                found = conn.execute(
                    "select substr(datetime,12,8), open, high, low, close from candles where kind=? and"
                    " underlying='NIFTY' and expiry=? and strike=0 and opt='' and interval='1minute'"
                    " and datetime between ? and ?", (kind, expiry, day + " 00:00:00", day + " 23:59:59")).fetchall()
            finally:
                conn.close()
            for stamp, *bar in found:
                if merged.setdefault(slot(stamp), tuple(bar)) != tuple(bar):
                    raise AssertionError("Mirrors disagree " + day)
        out[kind] = series(merged)
    return out


def arrays(data):
    (io, ic), (fo, fc) = data["index"], data["future"]
    sig = [None] * SLOTS
    for i in range(31, SLOTS):
        window = fc[i - 31:i]
        if all(v is not None for v in window):
            sig[i] = statistics.median(abs(b - a) for a, b in zip(window, window[1:])) / .67449
    return io, ic, fo, fc, sig


def present(*values):
    return all(v is not None for v in values)


def around(a, b, offset):
    return [k * 50.0 + offset for k in range(floor(min(a, b) / 50) - 3, ceil(max(a, b) / 50) + 4)]


def rule_cues(name, a, step=50):
    """[(slot, side, level)] for one date."""
    io, ic, fo, fc, sig = a
    if name == "L5":
        if not present(io[0], ic[314]) or ic[314] == io[0]:
            return []
        return [(314, 1 if ic[314] > io[0] else -1, None)]
    out, used = [], set()
    half = step / 2 if name in ("L3a", "L3b") else 0.0
    fixed = None
    if name in ("L1", "L3a"):
        if ic[224] is None:
            return []
        anchor = round(ic[224] / step) * step
        fixed = [(float(anchor + s * (z * step + half)), s) for s in (1, -1) for z in (0, 1, 2)]
    for i in range(225, 344):          # decisions 13:01 .. 14:59
        if not sig[i] or sig[i] <= 0:
            continue
        window = range(i - (11 if name == "L4" else 10), i)
        if not all(present(ic[k], fc[k]) for k in window) or not present(ic[i], fc[i], ic[i - 1], fc[i - 1]):
            continue
        gap = statistics.median(fc[k] - ic[k] for k in range(i - 10, i))
        found = []
        if name == "L4":
            now = fc[i] - gap
            before = fc[i - 1] - statistics.median(fc[k] - ic[k] for k in range(i - 11, i - 1))
            if now == before:
                continue
            side = 1 if now > before else -1
            for level in around(now, before, 0.0):
                if (side * (level - before) > 0 >= side * (level - now) and side * (level - ic[i]) > 0
                        and side * (level - ic[i - 1]) > 0 and (level, side) not in used):
                    found.append((abs(level - ic[i]), level, side))
        else:
            if fixed is None:
                if ic[i] == ic[i - 1]:
                    continue
                direction = 1 if ic[i] > ic[i - 1] else -1
                pool = [(level, direction) for level in around(ic[i], ic[i - 1], half)]
            else:
                pool = fixed
            for level, side in pool:
                if (side * (level - ic[i - 1]) > 0 >= side * (level - ic[i])
                        and side * (level - (fc[i] - gap)) <= 0 and (level, side) not in used):
                    found.append((abs(level - ic[i]), level, side))
        if found:
            _, level, side = min(found)
            used.add((level, side))
            out.append((i, side, level))
    return out


def move(a, i, side, hold, skip, source):
    io, _, fo, _, sig = a
    prices = fo if source == "future" else io
    start, stop = i + 1 + skip, i + 1 + hold + skip
    if stop >= SLOTS or not sig[i] or not present(prices[start], prices[stop]):
        return None
    points = side * (prices[stop] - prices[start])
    return points / (sig[i] * sqrt(hold)), points


def near(a, b, tolerance=1e-9):
    if a is None or b is None:
        return a is None and b is None
    return isclose(a, b, rel_tol=tolerance, abs_tol=tolerance)


def need(label, mine, theirs):
    if isinstance(mine, float) or isinstance(theirs, float) or mine is None or theirs is None:
        same = near(mine, theirs)
    else:
        same = mine == theirs
    if not same:
        raise AssertionError(f"{label}: rebuilt {mine} stored {theirs}")
    return 1


def t_of(values):
    if len(values) < 2 or statistics.stdev(values) == 0:
        return None
    return statistics.mean(values) / (statistics.stdev(values) / sqrt(len(values)))


def draws(values):
    rng = np.random.default_rng(617)
    picks = rng.integers(0, len(values), (10000, len(values)))
    return np.asarray(values, float)[picks].mean(axis=1)


def figures(values_by_day):
    means = {d: sum(v) / len(v) for d, v in sorted(values_by_day.items()) if v}
    values = list(means.values())
    years = {}
    for day, value in means.items():
        years.setdefault(day[:4], []).append(value)
    ordered = sorted(values)
    return dict(cues=sum(len(v) for v in values_by_day.values()), dates=len(values),
                mean=sum(values) / len(values) if values else None,
                sd=statistics.stdev(values) if len(values) > 1 else None, t=t_of(values),
                years={y: sum(v) / len(v) for y, v in years.items()},
                without_two=sum(ordered[:-2]) / (len(ordered) - 2) if len(ordered) > 2 else None,
                p=float((draws(values) <= 0).mean()) if values else None, means=means)


def check_summary(label, mine, stored):
    count = 0
    for key, theirs in (("cues", "cues"), ("dates", "dates"), ("mean", "mean"), ("sd", "sd"), ("t", "t"),
                        ("without_two", "mean_without_best_two"), ("p", "p_bootstrap")):
        count += need(f"{label} {key}", mine[key], stored[theirs])
    if set(mine["years"]) != set(stored["by_year"]):
        raise AssertionError(label + " years differ")
    for year, value in mine["years"].items():
        count += need(f"{label} {year}", value, stored["by_year"][year]["mean"])
    return count


MEASURES = (("primary", 0, "future"), ("skip", 1, "future"), ("index", 0, "index"), ("index_skip", 1, "index"))


def check_rules(scores, days_arrays, l5_days):
    """Compare every stored cue, outcome and summary with a fresh rebuild."""
    counted = dict(cues=0, outcomes=0, figures=0)
    rebuilt = {}
    planted = False
    for name, part in scores.items():
        hold = 42 if name == "L5" else 8
        mine = []
        for day in sorted(days_arrays):
            if name == "L5" and day not in l5_days:
                continue
            for i, side, level in rule_cues(name, days_arrays[day]):
                mine.append((day, i, side, level))
        stored = [(r["day"], r["i"], r["side"], r["level"]) for r in part["records"]]
        if mine != stored:
            extra = sorted(set(mine) ^ set(stored), key=str)[:5]
            raise AssertionError(f"Cue lists differ {name}: {extra}")
        values = {m: {} for m, *_ in MEASURES}
        for record in part["records"]:
            a = days_arrays[record["day"]]
            counted["outcomes"] += need(f"{name} clock", (556 + record["i"]) * 60, record["clock"])
            counted["outcomes"] += need(f"{name} sigma", a[4][record["i"]], record["noise"])
            for measure, skip, source in MEASURES:
                found = move(a, record["i"], record["side"], hold, skip, source)
                theirs = record[measure]
                counted["outcomes"] += need(f"{name} {record['day']} {record['i']} {measure}",
                                            None if found is None else found[0],
                                            None if theirs is None else theirs["value"])
                if found is not None:
                    values[measure].setdefault(record["day"], []).append(found[0])
                    if not planted:
                        planted = not near(found[0], theirs["value"] + 1e-6)
            if "hindsight" in record:
                arrival = next((j - record["i"] for j in range(record["i"] + 1, SLOTS)
                                if a[1][j] is not None and record["side"] * (record["level"] - a[1][j]) <= 0), None)
                counted["outcomes"] += need(f"{name} arrival", arrival, record["hindsight"]["minutes_to_spot"])
            counted["cues"] += 1
        rebuilt[name] = {m: figures(values[m]) for m, *_ in MEASURES}
        for measure, *_ in MEASURES:
            counted["figures"] += check_summary(f"{name} {measure}", rebuilt[name][measure], part["summary"][measure])
    return counted, rebuilt, planted


def check_contrast(label, a, b, stored):
    diffs = {d: a["means"][d] - b["means"][d] for d in sorted(set(a["means"]) & set(b["means"]))}
    values = list(diffs.values())
    count = need(label + " dates", len(values), stored["dates"])
    count += need(label + " mean", sum(values) / len(values) if values else None, stored["mean_difference"])
    count += need(label + " t", t_of(values), stored["t"])
    interval = [float(x) for x in np.percentile(draws(values), [2.5, 97.5])]
    count += need(label + " low", interval[0], stored["interval_95"][0])
    count += need(label + " high", interval[1], stored["interval_95"][1])
    return count


def pearson(pairs):
    xs, ys = [p[0] for p in pairs], [p[1] for p in pairs]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    top = sum((x - mx) * (y - my) for x, y in pairs)
    return top / sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))


def check_stamp_correlation(gate, raw_days):
    count = 0
    for year, stored in gate["correlation_by_year"].items():
        pairs = {-1: [], 0: [], 1: []}
        for day, data in raw_days.items():
            if day[:4] != year:
                continue
            index, future = data["index"][1], data["future"][1]
            def step(prices, t):
                if not 1 <= t < SLOTS or prices[t] is None or prices[t - 1] is None:
                    return None
                return float(np.log(prices[t]) - np.log(prices[t - 1]))
            for t in range(1, SLOTS):
                own = step(index, t)
                if own is None:
                    continue
                for lag in (-1, 0, 1):
                    other = step(future, t + lag)
                    if other is not None:
                        pairs[lag].append((own, other))
        for lag, key in ((-1, "lag_minus_1"), (0, "lag_0"), (1, "lag_plus_1")):
            value = pearson(pairs[lag])
            if not isclose(value, stored[key], abs_tol=1e-9):
                raise AssertionError(f"Correlation differs {year} {lag}: {value} {stored[key]}")
            count += 1
    return count


def lab(stage):
    roster = read(HERE / "lab-roster.json")
    results = read(HERE / f"{stage}-results.json")
    rows = {r["day"]: r for r in roster["dates"]}
    loaded = results["gate"]["dates_read"]
    wanted_half = stage.upper()
    reading = results["stamp_reading"]
    expected = [r["day"] for r in roster["dates"] if r["admitted"] and r["half"] == wanted_half
                and r["day"][:4] in roster["stamp_test"][reading]["years_passing"]]
    if sorted(loaded) != sorted(expected):
        raise AssertionError("The dates read differ from the roster half")
    raw_days = {d: lab_day(rows[d], d) for d in loaded}
    correlations = check_stamp_correlation(results["gate"], raw_days)
    kept = {d: arrays(v) for d, v in raw_days.items() if d[:4] in results["gate"]["years_kept"]}
    counted, rebuilt, planted = check_rules(results["rules"], kept, {d for d in kept if rows[d]["l5_bars"]})
    counted["figures"] += correlations
    pairs = dict(L1_minus_L3a=("L1", "L3a"), L2_minus_L3b=("L2", "L3b"))
    for label, stored in results["contrasts"].items():
        a, b = pairs[label]
        counted["figures"] += check_contrast(label, rebuilt[a]["primary"], rebuilt[b]["primary"], stored)
    if stage == "a":
        eligible = []
        for name in ("L2", "L4", "L5"):
            p, s = rebuilt[name]["primary"], rebuilt[name]["skip"]
            if p["mean"] is not None and p["mean"] > 0 and s["mean"] is not None and s["mean"] > 0 and p["dates"] >= 40:
                eligible.append((-p["t"], name))
        chosen = [n for _, n in sorted(eligible)[:2]]
        counted["figures"] += need("choice", ["L1"] + chosen, results["choice"]["goes_to_b"])
    else:
        first = read(HERE / "a-results.json")
        counted["figures"] += need("B rules", results["rules_opened"][:len(first["choice"]["goes_to_b"])],
                                   first["choice"]["goes_to_b"])
        for name, stored in results["confirm"].items():
            p, s = rebuilt[name]["primary"], rebuilt[name]["skip"]
            shown = (p["p"] < .05 / 3 and p["years"].get("2021", 0) > 0 and p["years"].get("2022", 0) > 0
                     and p["without_two"] > 0 and s["mean"] > 0)
            counted["figures"] += need(f"{name} verdict", "SHOWN" if shown else "NOT_SHOWN", stored["verdict"])
    return counted, planted


def exposed_day(index, day):
    """Index and futures minutes from the raw exposed sources behind the minute tapes."""
    data = SIM / "2026-11-03-expiry-e02" / "_local"
    local = index == "NIFTY" and day[:4] in ("2024", "2025")
    path = data / f"{day[:4]}.sqlite" if local else SIM / "2026-11-17-expiry-en" / "_local" / "exam2026.sqlite"
    clause = "" if local else " and underlying=?"
    args = [day + " 09:15:00", day + " 15:29:00"] + ([] if local else [index])
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        found = conn.execute("select kind, substr(datetime,12,8), open, high, low, close from candles where"
                             " kind in ('index','future') and datetime between ? and ?" + clause, args).fetchall()
    finally:
        conn.close()
    rows = dict(index={}, future={})
    for kind, stamp, *bar in found:
        if rows[kind].setdefault(slot(stamp), tuple(bar)) != tuple(bar):
            raise AssertionError("Two different rows for one minute " + day)
    return {k: series(v) for k, v in rows.items()}


def exposed():
    results = read(HERE / "exposed617.json")
    plan_cues = read(SIM / "2026-11-29-expiry-en615-plan" / "evidence" / "cross-cues.json")
    counted = dict(cues=0, outcomes=0, figures=0)
    planted = False
    for index, part in results["indices"].items():
        step = dict(NIFTY=50, SENSEX=100)[index]
        mine = sorted((c["day"], c["clock"], c["side"], float(c["strike"])) for c in plan_cues if c["index"] == index)
        stored = sorted((r["day"], r["clock"], r["side"], r["level"])
                        for r in part["rules"]["CROSS13_with_premium"]["records"])
        counted["figures"] += need(index + " CROSS13 cues", mine, stored)
        cache = {}
        for name, rule in part["rules"].items():
            values = {m: {} for m, *_ in MEASURES}
            for record in rule["records"]:
                day = record["day"]
                if day not in cache:
                    cache[day] = arrays(exposed_day(index, day))
                a = cache[day]
                for measure, skip, source in MEASURES:
                    found = move(a, record["i"], record["side"], 8, skip, source)
                    theirs = record[measure]
                    counted["outcomes"] += need(f"{index} {name} {day} {measure}",
                                                None if found is None else found[0],
                                                None if theirs is None else theirs["value"])
                    if found is not None:
                        values[measure].setdefault(day, []).append(found[0])
                        if not planted:
                            planted = not near(found[0], theirs["value"] + 1e-6)
                counted["cues"] += 1
            for measure, *_ in MEASURES:
                counted["figures"] += check_summary(f"{index} {name} {measure}", figures(values[measure]),
                                                    rule["summary"][measure])
        # L1 cue lists, date by date, on every date with an L1 or CROSS13 cue
        by_day = {}
        for r in part["rules"]["L1_without_premium"]["records"]:
            by_day.setdefault(r["day"], []).append((r["i"], r["side"], r["level"]))
        for day in sorted(cache):
            counted["figures"] += need(f"{index} L1 {day}", rule_cues_step(cache[day], step), by_day.get(day, []))
    return counted, planted


def rule_cues_step(a, step):
    """L1 at the index's strike step (the lab's own rules are NIFTY 50)."""
    io, ic, fo, fc, sig = a
    if ic[224] is None:
        return []
    anchor = round(ic[224] / step) * step
    fixed = [(float(anchor + s * z * step), s) for s in (1, -1) for z in (0, 1, 2)]
    out, used = [], set()
    for i in range(225, 344):
        if not sig[i] or sig[i] <= 0:
            continue
        if not all(present(ic[k], fc[k]) for k in range(i - 10, i)) or not present(ic[i], fc[i], ic[i - 1], fc[i - 1]):
            continue
        gap = statistics.median(fc[k] - ic[k] for k in range(i - 10, i))
        found = [(abs(level - ic[i]), level, side) for level, side in fixed
                 if side * (level - ic[i - 1]) > 0 >= side * (level - ic[i])
                 and side * (level - (fc[i] - gap)) <= 0 and (level, side) not in used]
        if found:
            _, level, side = min(found)
            used.add((level, side))
            out.append((i, side, level))
    return out


def main(stage, target):
    counted, planted = exposed() if stage == "exposed" else lab(stage)
    if not planted or not all(counted.values()):
        raise AssertionError("Nothing compared, or a planted change was missed")
    receipt = dict(check="Independent lab rebuild", stage=stage, mismatches=0, planted_change_detected=planted,
                   **counted)
    path = HERE / target
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(receipt)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
