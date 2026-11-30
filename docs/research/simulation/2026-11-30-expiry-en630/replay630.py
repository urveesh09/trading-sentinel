"""Separate rebuild of single-cue money for this session's checks.

Uses only the earlier standard-library replay (`recompute_pf`: contract pick,
cash, fills, exits, fees; `check615.one`, `check615_v2.horizon`, edge figures).
No engine, picker or study module. "attempted" means a buy order was sent, as
the study counts it (check618_v2). numpy only repeats the seeded draws.
"""
from copy import deepcopy
from math import isclose
from pathlib import Path
import statistics
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
sys.path[:0] = [str(SIM / "2026-11-29-expiry-en615"), str(SIM / "2026-11-29-expiry-sensex-open")]
import check615 as C615          # noqa: E402
import check615_v2 as V2         # noqa: E402
import recompute_pf as R         # noqa: E402

SIDES = ("CHOSEN", "OPPOSITE")
HORIZONS = C615.HORIZONS


class Mismatch(AssertionError):
    pass


def same(mine, theirs, label):
    if isinstance(mine, float) or isinstance(theirs, float):
        ok = mine is not None and theirs is not None and isclose(mine, theirs, rel_tol=1e-9, abs_tol=1e-6)
    else:
        ok = mine == theirs
    if not ok:
        raise Mismatch(f"{label}: rebuilt {mine} stored {theirs}")
    return 1


def order_sent(data, cue, index, ticks):
    """A pick exists and the widened ceiling plus both fees fits the day allowance."""
    if not R.OPEN <= cue["clock"] < R.END:
        return False, False
    choice = R.pick(data["series"], cue, "CROSS", R.REACH[index], data["lot"], data["tick"], data["buy"])
    if choice is None:
        return False, False
    limit = choice[1] + (ticks - 1) * data["tick"]
    need = limit * data["lot"] + R.charge(limit * data["lot"], data["buy"]) + R.FIXED
    return True, need <= min(R.OPENING, R.ALLOWANCE)


def single(data, cue, index, ticks):
    out = C615.one(data, cue, "CROSS", index, ticks)
    picked, sent = order_sent(data, cue, index, ticks)
    return dict(out, picked=picked, attempted=sent)


def check_rows(data_of, cue_rows, cue_of, index, levels, counted):
    """Every stored single purchase, rebuilt. Returns {(row number, ticks, side): result}."""
    mine, planted = {}, False
    for number, row in enumerate(cue_rows):
        data = data_of(row["day"])
        for ticks in levels:
            for side in SIDES:
                cue = cue_of(row, side)
                found = single(data, cue, index, ticks)
                theirs = row["isolated"][str(ticks)][side]
                keys = ("attempted", "filled", "net") + (("premium", "entry", "exit") if found["filled"] else ())
                for key in keys:
                    same(found[key], theirs[key], f"{row['day']} {row['clock']} {side} {ticks} {key}")
                if found["filled"] and found["contract"] != row["contracts"][side]:
                    raise Mismatch(f"Contract differs {row['day']} {row['clock']} {side}")
                if not planted and found["filled"]:
                    altered = deepcopy(theirs)
                    altered["net"] += 1
                    planted = found["net"] != altered["net"]
                counted["single_purchases"] = counted.get("single_purchases", 0) + 1
                mine[number, ticks, side] = found
    if not planted:
        raise Mismatch("The planted one-paisa change was not detected")
    return mine


def edge_figures(pairs, theirs, label, counted):
    count, value, t = C615.edge_of(pairs)
    counted["figures"] = counted.get("figures", 0) + same(count, theirs["pairs"], label + " pairs")
    counted["figures"] += same(value, theirs["edge_per_pair"], label + " edge")
    counted["figures"] += same(t, theirs["t"], label + " t")


def pairs_of(cue_rows, mine, ticks, keep=None):
    return [(cue_rows[n]["day"], mine[n, ticks, "CHOSEN"]["net"], mine[n, ticks, "OPPOSITE"]["net"])
            for n in range(len(cue_rows)) if (keep is None or n in keep)
            and all(mine[n, ticks, s]["filled"] for s in SIDES)]


def check_levels(cue_rows, mine, stored, levels, counted, keep=None, label=""):
    """stored = summary["levels"] from score615.summarize_list."""
    rows = range(len(cue_rows)) if keep is None else sorted(keep)
    for ticks in levels:
        level = stored[str(ticks)]
        for side in SIDES:
            filled = [(cue_rows[n]["day"], mine[n, ticks, side]["net"]) for n in rows
                      if mine[n, ticks, side]["filled"]]
            counted["figures"] = counted.get("figures", 0) + same(
                sum(v for _, v in filled), level["sides"][side]["net"], f"{label}{ticks} {side} net")
            counted["figures"] += same(len(filled), level["sides"][side]["fills"], f"{label}{ticks} {side} fills")
            for year, value in level["sides"][side]["by_year"].items():
                counted["figures"] += same(sum(v for d, v in filled if d[:4] == year), value,
                                           f"{label}{ticks} {side} {year}")
        pairs = pairs_of(cue_rows, mine, ticks, None if keep is None else set(rows))
        edge_figures(pairs, level["edge"], f"{label}{ticks} all", counted)
        for year, theirs in level["edge"]["by_year"].items():
            edge_figures([p for p in pairs if p[0][:4] == year], theirs, f"{label}{ticks} {year}", counted)


def horizon_net(data, found, ticks, seconds):
    return V2.horizon(data, found["contract"], found["entry"], found["premium"], ticks, seconds)


def check_horizons(data_of, cue_rows, mine, stored, ticks_list, counted):
    """Row-level horizon sales and the stored horizon table."""
    for ticks in ticks_list:
        values = {}
        for number, row in enumerate(cue_rows):
            data = data_of(row["day"])
            for side in SIDES:
                found = mine[number, ticks, side]
                for label, seconds in HORIZONS:
                    theirs = row["horizons"][f"{side}|{ticks}"][label]
                    value = horizon_net(data, found, ticks, seconds) if found["filled"] else None
                    same(value, None if theirs is None else theirs["net"],
                         f"horizon {row['day']} {row['clock']} {side} {label} {ticks}")
                    counted["horizon_sales"] = counted.get("horizon_sales", 0) + 1
                    values[number, side, label] = value
        for label, _ in HORIZONS:
            theirs = stored[str(ticks)][label]
            for side, field in (("CHOSEN", "chosen_net"), ("OPPOSITE", "opposite_net")):
                counted["figures"] = counted.get("figures", 0) + same(
                    sum(values[n, side, label] for n in range(len(cue_rows)) if values[n, side, label] is not None),
                    theirs[field], f"horizon table {label} {ticks} {side}")
            pairs = [(row["day"], values[n, "CHOSEN", label], values[n, "OPPOSITE", label])
                     for n, row in enumerate(cue_rows)
                     if values[n, "CHOSEN", label] is not None and values[n, "OPPOSITE", label] is not None]
            edge_figures(pairs, theirs["edge"], f"horizon edge {label} {ticks}", counted)


def check_null(data_of, cue_rows, mine, stored, index, ticks_list, seed, counted, verdict_years=None):
    """The random-time null: own eligibility, the same seeded draw, own replay."""
    step = C615.STEP[index]
    null_cues = []
    for number, row in enumerate(cue_rows):
        if not mine[number, 1, "CHOSEN"]["picked"]:
            continue
        data = data_of(row["day"])
        strike = float(row["contracts"]["CHOSEN"].split("-")[0])
        spot = data["series"]["index"][row["clock"] - 60][1]
        offset = int(round(row["side"] * (strike - round(spot / step) * step) / step))
        same(offset, row["moneyness"], f"moneyness {row['day']} {row['clock']}")
        same(C615.null_pick(data, index, row["clock"], row["side"], offset), strike,
             f"null reproduces cue {row['day']} {row['clock']}")
        null_cues.append((number, row["day"], row["clock"], offset))
    eligible = []
    for _, day, clock, offset in null_cues:
        start = R.OPEN + (clock - R.OPEN) // 1800 * 1800
        eligible.append({side: [t for t in range(start, min(start + 1800, R.END), 60)
                                if C615.null_pick(data_of(day), index, t, side, offset) is not None]
                         for side in (1, -1)})
    same([{"UP": len(e[1]), "DOWN": len(e[-1])} for e in eligible], stored["eligible_minutes"],
         "eligible minutes")
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(200):
        replicate = []
        for by_side in eligible:
            side = 1 if rng.integers(2) == 1 else -1
            minutes = by_side[side]
            replicate.append((side, minutes[rng.integers(len(minutes))]) if minutes else None)
        draws.append(replicate)
    cache = {}
    for ticks in ticks_list:
        theirs = stored[str(ticks)]
        pooled, years = [], []
        for replicate in draws:
            total, by_year = 0, {}
            for (_, day, _, offset), pick in zip(null_cues, replicate):
                if pick is None:
                    continue
                side, minute = pick
                key = day, minute, side, offset, ticks
                if key not in cache:
                    data = data_of(day)
                    cue = dict(clock=minute, side=side,
                               strike=C615.null_pick(data, index, minute, side, offset))
                    cache[key] = C615.one(data, cue, "CROSS", index, ticks)
                    counted["null_purchases"] = counted.get("null_purchases", 0) + 1
                if cache[key]["filled"]:
                    total += cache[key]["net"]
                    by_year[day[:4]] = by_year.get(day[:4], 0) + cache[key]["net"]
            pooled.append(total)
            years.append(by_year)
        same(pooled, theirs["replicate_nets"], f"null nets {ticks}")
        same(years, theirs["replicate_nets_by_year"], f"null years {ticks}")
        chosen = [(day, mine[n, ticks, "CHOSEN"]) for n, day, _, _ in null_cues]
        net = sum(r["net"] for _, r in chosen if r["filled"])
        share = float(np.mean(np.array(pooled) >= net))
        counted["figures"] = counted.get("figures", 0) + same(net, theirs["chosen_net"], f"null chosen {ticks}")
        counted["figures"] += same(share, theirs["share_of_replicates_at_or_above_chosen"], f"null share {ticks}")
        counted["figures"] += same(float(np.percentile(pooled, 95)), theirs["replicate_p95"], f"null p95 {ticks}")
        if verdict_years is not None:
            by_year = {y: sum(r["net"] for d, r in chosen if r["filled"] and d[:4] == y)
                       for y in sorted({d[:4] for d, _ in chosen})}
            above = net > float(np.percentile(pooled, 95)) and all(
                y in by_year and by_year[y] > statistics.median([r.get(y, 0) for r in years])
                for y in verdict_years)
            counted["figures"] += same("ABOVE_NULL" if above else "NOT_ABOVE_NULL", theirs["verdict"],
                                       f"null verdict {ticks}")
    counted["null_replicate_sets"] = counted.get("null_replicate_sets", 0) + len(ticks_list)


def write_new(path, value):
    import json
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")
