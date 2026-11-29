"""EN582 second calculation, from raw sqlite rows, under both tie readings.

Imports no scorer, estimand, probe-source or engine code. From recompute575.py
(standard library only, written the same way for EN575) it reuses the raw row
reader, the IEEE parity series and the one-minute move. The exact-paise series,
probe source, per-date values, pullback control, placebo, year split, labels,
count gate and both stamp tests are written here. Same author as the scorer, so
it catches coding errors, not a shared misreading of the rules.

    python -B recompute582.py d0 <out.json>                 against d0-582.json
    python -B recompute582.py sx <out.json> <score.json>    only after the one score exists
"""
from contextlib import closing
from hashlib import sha256
from math import sqrt
from pathlib import Path
from random import Random
from statistics import mean, stdev
import json
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
EN574 = HERE.parent / "2026-11-28-expiry-en574"
EN564 = HERE.parent / "2026-11-28-expiry-en564"
sys.path.insert(0, str(EN574))

from recompute575 import CLOCK_COUNT, OPEN_START, T_FIRST, T_LAST, change, raw_date, underlying  # noqa: E402

READINGS = {"ieee_double": dict(floor=0.05, per_rupee=1), "exact_paise": dict(floor=5, per_rupee=100)}
STAMP_STARTS = range(13 * 3600, 15 * 3600 + 7 * 60 + 1, 60)
COHORTS = {"d0": ("D0", "NIFTY", ("2026",)), "sx": ("SX", "SENSEX", ("2025", "2026"))}
DRAWS = 10000


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def paise_underlying(strike, legs):
    """K + CE - PE in whole paise, each leg's close from the bar ending at e, else e-1."""
    calls, puts, base = legs[strike, "CE"], legs[strike, "PE"], round(strike * 100)
    series = {}
    for e in range(OPEN_START, 16 * 3600):
        c = calls[e] if e in calls else calls.get(e - 1)
        p = puts[e] if e in puts else puts.get(e - 1)
        if c is not None and p is not None:
            series[e] = base + round(c * 100) - round(p * 100)
    return series


def probes_of(u, opening, floor):
    """Section 4.3. floor is the 0.05 rupee minimum buffer in the unit of u."""
    box = live = last = None          # box = (selected_at, high, low, atr)
    locked_until, found = 0, []
    for t in range(T_FIRST, T_LAST + 1):
        if live and t - live["at"] > 120:
            live = None
        if live is None and t >= locked_until and (t - T_FIRST) % 60 == 0:
            parts = [[u[e] for e in range(t - 660 + 60 * j, t - 600 + 60 * j) if e in u] for j in range(11)]
            box = None
            if min(map(len, parts)) >= 48:
                total = 0
                for j in range(1, 11):
                    top, bottom, before = max(parts[j]), min(parts[j]), parts[j - 1][-1]
                    total += max(top - bottom, abs(top - before), abs(bottom - before))
                recent = [v for part in parts[6:] for v in part]
                if max(recent) > min(recent):
                    box = (t, max(recent), min(recent), total / 10)
        if t - 1 not in u:
            continue
        price, earlier, last = u[t - 1], last, (t, u[t - 1])
        if live:
            if t - earlier[0] > 5:
                live = None
            elif (price <= live["edge"] if live["side"] > 0 else price >= live["edge"]) and price != earlier[1]:
                live["ret"] = t
                live["day"] = 1 if price > opening else -1
                live = None
            continue
        if not box or not earlier or t < locked_until or earlier[0] < box[0] or t - earlier[0] > 5:
            continue
        reach = max(floor, 0.25 * box[3])
        for side, edge in ((1, box[1]), (-1, box[2])):
            if side * (earlier[1] - edge) <= reach < side * (price - edge):
                live = dict(at=t, side=side, edge=edge, atr=box[3], ret=None, day=None)
                found.append(live)
                locked_until, box = t + 120, None
                break
    return found


def one_date(opening, closes, u, floor, per_rupee):
    found = probes_of(u, opening, floor)
    back = [p for p in found if p["ret"]]
    ranked = sorted(p["atr"] / per_rupee for p in back)
    scale = ranked[len(ranked) // 2] if ranked else None

    def side_at(t):
        return None if t - 1 not in u else (1 if u[t - 1] > opening else -1)

    signed = {}
    for t in range(T_FIRST, T_LAST + 1):
        side, delta = side_at(t), change(closes, t)
        if side is not None and delta is not None:
            signed[t] = side * delta
    base = [signed[t] for t in range(T_FIRST, T_LAST + 1, 60) if t in signed]
    null = mean(base) if base else None
    cues = [(p["ret"], p["day"]) for p in back if p["day"] != p["side"]]
    moves = [side * change(closes, t) for t, side in cues if change(closes, t) is not None]
    pool = {t: (side_at(t) * (u[t - 1] - u[t - 121]), signed[t]) for t in signed if t - 121 in u}
    order = sorted(r for r, _ in pool.values())
    cuts = [order[len(order) * q // 5] for q in (1, 2, 3, 4)] if order else []
    group = {t: sum(r >= cut for cut in cuts) for t, (r, _) in pool.items()}
    differences = []
    for t, _ in cues:
        if t in pool:
            others = [pool[x][1] for x in pool if group[x] == group[t] and abs(x - t) > 60]
            if others:
                differences.append(pool[t][1] - mean(others))
    return dict(
        probes=[[p["at"], p["side"], p["ret"], p["day"], None if not p["ret"] else p["day"] != p["side"]]
                for p in found],
        x=(mean(moves) - null) / scale if moves else None, moved=len(moves),
        pullback_x=mean(differences) / scale if differences else None, pullback_moved=len(differences),
        offsets=[t - T_FIRST for t, _ in cues], signed=signed, null=null, scale=scale)


def summary(values):
    n = len(values)
    if not n:
        return dict(dates=0, mean=None, t=None, without_top2=None, positive=0)
    spread = stdev(values) if n > 1 else None
    return dict(dates=n, mean=mean(values), positive=sum(v > 0 for v in values),
                t=mean(values) / (spread / sqrt(n)) if spread else None,
                without_top2=mean(sorted(values)[:-2]) if n > 2 else None)


def split(dates):
    """T and T_pb summaries with their cue counts for one set of dates."""
    ordered = [dates[d] for d in sorted(dates)]
    return dict(
        primary=summary([d["x"] for d in ordered if d["x"] is not None]),
        primary_cues=sum(d["moved"] for d in ordered if d["x"] is not None),
        pullback=summary([d["pullback_x"] for d in ordered if d["pullback_x"] is not None]),
        pullback_cues=sum(d["pullback_moved"] for d in ordered if d["pullback_x"] is not None))


def placebo_p(dates, observed, draws=DRAWS):
    """One randrange per date with a counter-day cue, dates ascending."""
    rng, beat = Random(20261128), 0
    ready = [dates[d] for d in sorted(dates) if dates[d]["offsets"]]
    for _ in range(draws):
        values = []
        for row in ready:
            move_by = rng.randrange(CLOCK_COUNT)
            ys = [row["signed"][c] for o in row["offsets"]
                  if (c := T_FIRST + (o + move_by) % CLOCK_COUNT) in row["signed"]]
            if ys:
                values.append((sum(ys) / len(ys) - row["null"]) / row["scale"])
        beat += sum(values) / len(values) >= observed - 1e-12
    return (1 + beat) / (draws + 1)


def label_of(v):
    if v["T"] <= 0:
        return "FALSIFIED"
    if v["T_pb"] <= 0:
        return "PULLBACK_ONLY"
    passes = v["p_one_sided"] <= 0.05 and v["T_without_top2"] > 0
    return "TRANSFERRED" if passes else "SIGN_ONLY"


def combine(first, second):
    passes = [first == "TRANSFERRED", second == "TRANSFERRED"]
    return "SENSEX_PASS" if all(passes) else "ARITHMETIC_DISAGREEMENT" if any(passes) else first


def pearson(pairs):
    n = len(pairs)
    sx = sum(x for x, _ in pairs)
    sy = sum(y for _, y in pairs)
    sxx = sum(x * x for x, _ in pairs)
    syy = sum(y * y for _, y in pairs)
    sxy = sum(x * y for x, y in pairs)
    return (n * sxy - sx * sy) / sqrt((n * sxx - sx * sx) * (n * syy - sy * sy))


def stamp_b(rows):
    """rows yields (date, minute closes, IEEE U by bar end)."""
    pooled = {}
    for date, closes, u in rows:
        start, end = pooled.setdefault(date[:4], ([], []))
        for s in STAMP_STARTS:
            if s in closes and s - 60 in closes:
                delta = closes[s] - closes[s - 60]
                if s in u and s + 60 in u:
                    start.append((delta, u[s + 60] - u[s]))
                if s in u and s - 60 in u:
                    end.append((delta, u[s] - u[s - 60]))
    return {year: dict(start=(pearson(a), len(a)), end=(pearson(b), len(b)))
            for year, (a, b) in sorted(pooled.items())}


def clock_of(stamp):
    return int(stamp[11:13]) * 3600 + int(stamp[14:16]) * 60 + int(stamp[17:19])


def index_ohlc(path, underlying_name, interval):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        return {clock_of(stamp): tuple(values) for stamp, *values in db.execute(
            "SELECT datetime, open, high, low, close FROM candles WHERE kind='index' AND underlying=?"
            " AND interval=?", (underlying_name, interval))}


def stamp_a(keys, underlying_name):
    pooled = {"stamp_is_start": [0, 0], "stamp_is_end": [0, 0]}
    found = []
    for key in keys:
        old = EN564 / "_local" / "sessions" / f"{key}.sqlite"
        if sha256(old.read_bytes()).hexdigest() != load_json(old.with_suffix(".json"))["database"]["sha256"]:
            raise ValueError(f"Sealed snapshot changed: {key}")
        seconds = index_ohlc(old, underlying_name, "1second")
        if not seconds:
            continue
        found.append(key)
        minutes = index_ohlc(EN574 / "_local" / "mixed" / f"{key}.sqlite", underlying_name, "1minute")
        for s, bar in minutes.items():
            for name, first in (("stamp_is_start", s), ("stamp_is_end", s - 60)):
                part = [seconds.get(first + i) for i in range(60)]
                if None not in part:
                    ohlc = (part[0][0], max(r[1] for r in part), min(r[2] for r in part), part[59][3])
                    pooled[name][0] += 1
                    pooled[name][1] += max(abs(a - b) for a, b in zip(ohlc, bar)) < 1e-9
    return dict(dates=len(found), pooled=pooled)


def recompute(which):
    cohort, name, years = COHORTS[which]
    register = load_json(EN574 / "session-register.json")["sessions"]
    keys = sorted((k for k, row in register.items() if row["cohort"] == cohort), key=lambda k: k.split("-", 1)[1])
    dates = {reading: {} for reading in READINGS}
    strikes, stamp_rows = {}, []
    for key in keys:
        date = key.split("-", 1)[1]
        opening, closes, legs, early = raw_date(key, register[key]["database_sha256"])
        strike, u = underlying(opening, legs, early)
        strikes[date] = strike
        stamp_rows.append((date, closes, u))
        inputs = {"ieee_double": (opening, u),
                  "exact_paise": (round(opening * 100), paise_underlying(strike, legs))}
        for reading, (start, series) in inputs.items():
            dates[reading][date] = one_date(start, closes, series, **READINGS[reading])
    out = dict(cohort=cohort, strikes=strikes, readings={}, by_year={}, counts={}, labels={})
    for reading, rows in dates.items():
        whole = split(rows)
        values = dict(T=whole["primary"]["mean"], T_without_top2=whole["primary"]["without_top2"],
                      T_pb=whole["pullback"]["mean"], dates=whole["primary"]["dates"],
                      cues=whole["primary_cues"], t=whole["primary"]["t"],
                      dates_positive=whole["primary"]["positive"])
        values["p_one_sided"] = placebo_p(rows, values["T"])
        out["readings"][reading] = values
        out["labels"][reading] = label_of(values)
        out["by_year"][reading] = {y: split({d: r for d, r in rows.items() if d.startswith(y)}) for y in years}
        out["counts"][reading] = dict(
            dates_with_counter_day_cue=sum(bool(r["offsets"]) for r in rows.values()),
            totals=dict(probes=sum(len(r["probes"]) for r in rows.values()),
                        returns=sum(bool(p[2]) for r in rows.values() for p in r["probes"]),
                        counter_day=sum(p[4] is True for r in rows.values() for p in r["probes"])))
    out["verdict"] = combine(out["labels"]["ieee_double"], out["labels"]["exact_paise"])
    out["stamp_b"] = stamp_b(stamp_rows)
    if which == "sx":
        out["stamp_a"] = stamp_a(keys, name)
    return out, dates


def compare(mine, dates, score, count, gate_b, gate_a):
    bad = []

    def same(field, ours, theirs, tolerance=1e-9):
        if ours is None or theirs is None:
            if ours is not theirs:
                bad.append(dict(field=field, recompute=ours, scorer=theirs))
        elif isinstance(ours, str) or isinstance(theirs, str):
            if ours != theirs:
                bad.append(dict(field=field, recompute=ours, scorer=theirs))
        elif abs(ours - theirs) > tolerance:
            bad.append(dict(field=field, recompute=ours, scorer=theirs))

    ieee, exact = dates["ieee_double"], dates["exact_paise"]
    if sorted(score["dates"]) != sorted(ieee):
        bad.append(dict(field="date roster"))
    for date in ieee:
        theirs = score["dates"][date]
        same(f"strike {date}", mine["strikes"][date], theirs["strike"])
        for field, rows in (("probes", ieee), ("probes_exact_paise", exact)):
            if rows[date]["probes"] != theirs[field]:
                bad.append(dict(field=f"{field} {date}"))
    tables = {"ieee_double": score["contrasts"]["per_date"], "exact_paise": score["exact_paise"]["per_date"]}
    for reading, rows in dates.items():
        table = tables[reading]
        if sorted(table) != sorted(d for d, r in rows.items() if r["x"] is not None):
            bad.append(dict(field=f"{reading} dates with a value"))
        for date, row in table.items():
            same(f"{reading} x {date}", rows[date]["x"], row["atr"])
            same(f"{reading} pullback x {date}", rows[date]["pullback_x"], row["pullback_atr"])
        for key, value in mine["readings"][reading].items():
            same(f"{reading} {key}", value, score["readings"][reading][key],
                 1e-12 if key == "p_one_sided" else 1e-9)
        same(f"{reading} label", mine["labels"][reading], score["labels"][reading])
        for year, block in mine["by_year"][reading].items():
            theirs = score["by_year"][reading][year]
            for part in ("primary", "pullback"):
                same(f"{reading} {year} {part} cues", block[f"{part}_cues"], theirs[part]["cues"], 0)
                same(f"{reading} {year} {part} dates", block[part]["dates"], theirs[part]["atr"]["dates"], 0)
                for key in ("mean", "t", "without_top2"):
                    same(f"{reading} {year} {part} {key}", block[part][key], theirs[part]["atr"].get(key))
    same("verdict", mine["verdict"], score["verdict"])
    for reading, theirs in (("ieee_double", count), ("exact_paise", count["exact_paise"])):
        ours = mine["counts"][reading]
        same(f"count {reading} dates", ours["dates_with_counter_day_cue"], theirs["dates_with_counter_day_cue"], 0)
        for key, value in ours["totals"].items():
            same(f"count {reading} {key}", value, theirs["totals"][key], 0)
    if sorted(mine["stamp_b"]) != sorted(gate_b["years"]):
        bad.append(dict(field="stamp (b) years"))
    for year, row in mine["stamp_b"].items():
        for ours, theirs in (("start", "stamp_is_start"), ("end", "stamp_is_end")):
            same(f"stamp b {year} {ours}", row[ours][0], gate_b["years"][year][theirs]["correlation"])
            same(f"stamp b {year} {ours} minutes", row[ours][1], gate_b["years"][year][theirs]["minutes"], 0)
    if gate_a is not None:
        same("stamp a dates", mine["stamp_a"]["dates"], gate_a["dates_with_one_second_index"], 0)
        for name, (compared, equal) in mine["stamp_a"]["pooled"].items():
            same(f"stamp a {name} compared", compared, gate_a["pooled"][name]["compared"], 0)
            same(f"stamp a {name} equal", equal, gate_a["pooled"][name]["all_four_equal"], 0)
    return bad


if __name__ == "__main__":
    which, target = sys.argv[1], Path(sys.argv[2]).resolve()
    if which not in COHORTS or target.exists():
        raise SystemExit("d0 or sx only, and the output must be new")
    if which == "d0":
        source = HERE / "d0-582.json"
        score = load_json(source)
        count, gate_b, gate_a = score["count"], score["stamp_b"], None
    else:
        source = Path(sys.argv[3]).resolve()
        score = load_json(source)            # fails unless the one score already exists
        count, gate_b = load_json(HERE / "count582.json"), load_json(HERE / "stamp-b-582.json")
        gate_a = load_json(HERE / "stamp-a-582.json")
    mine, dates = recompute(which)
    bad = compare(mine, dates, score, count, gate_b, gate_a)
    result = mine | dict(
        compared_with=source.name, compared_sha256=sha256(source.read_bytes()).hexdigest(), mismatches=bad,
        per_date={d: {reading: dict(x=rows[d]["x"], pullback_x=rows[d]["pullback_x"], cues=len(rows[d]["offsets"]))
                      for reading, rows in dates.items()} for d in sorted(mine["strikes"])})
    with target.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(mine["cohort"], "verdict", mine["verdict"], mine["labels"])
    for reading, values in mine["readings"].items():
        print(" ", reading, {k: round(v, 4) if isinstance(v, float) else v for k, v in values.items()})
    print("mismatches against", source.name, len(bad), bad[:8])
