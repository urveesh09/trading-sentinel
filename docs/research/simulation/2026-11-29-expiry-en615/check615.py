"""Second implementation of EN615 from raw minute rows.

    python -B check615.py <results615.json> <new-receipt.json>

Uses the prompt-fill study's standard-library replay (recompute_pf: contract
pick, cash, fills, exits, fees); no engine, picker or EN615 module. numpy is used
only to repeat the seeded draw.
"""
from copy import deepcopy
from math import floor, isclose, sqrt
from pathlib import Path
import json
import statistics
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
sys.path.insert(0, str(SIM / "2026-11-29-expiry-sensex-open"))
import recompute_pf as R  # noqa: E402

STEP = dict(NIFTY=50, SENSEX=100)
HORIZONS = (("3m", 180), ("8m", 480), ("15m", 900), ("30m", 1800), ("1512", 10 ** 6))
SIDES = ("CHOSEN", "OPPOSITE")


class Raw:
    def __init__(self):
        self.counts = R.load(R.EN584 / "benchmark-counts.json")
        self.coverage = R.load(SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json")["days"]
        self.cross = R.load(SIM / "2026-11-29-expiry-en604" / "EN608-counts.json")["sessions"]
        self.cache = {}

    def day(self, index, day):
        if (index, day) not in self.cache:
            row = self.counts[index]["sessions"][day]
            info = self.coverage[index][day]
            self.cache[index, day] = dict(
                series=R.rows_of(R.SNAPSHOTS / f"{index}-{day}.sqlite", index, day, row["database_sha256"]),
                lot=info["lot"], tick=info["tick_reference_paise"], buy=info["tariff_component_proxy"][0],
                sell=info["tariff_component_proxy"][1], cues=R.cue_lists(index, day, self.cross, self.counts))
        return self.cache[index, day]


def one(data, cue, kind, index, ticks):
    """One cue alone: the standard-library replay, reduced to the stored fields."""
    book = R.day_book(data["series"], [cue], kind, R.REACH[index], data["lot"], data["tick"], data["buy"],
                      data["sell"], ticks, True)
    orders = book["orders"]
    picked = (R.OPEN <= cue["clock"] < R.END and R.pick(
        data["series"], cue, kind, R.REACH[index], data["lot"], data["tick"], data["buy"]) is not None)
    if not orders:
        return dict(attempted=picked, filled=False, net=None)
    return dict(attempted=True, filled=True, net=book["net"], premium=orders[0][4], entry=orders[0][2],
                exit=orders[1][2] if len(orders) > 1 else None, contract=orders[0][1])


def horizon(data, contract, entry, premium, ticks, seconds):
    strike, right = contract.split("-")
    bars = data["series"][(float(strike), right)]
    paid_fee = R.charge(premium, data["buy"])
    for _, bar in R.from_decision(bars, min(entry + seconds, R.FLAT), R.LAST_SALE, True):
        price = R.sell_price(bar[0], data["tick"], ticks)
        if price > 0:
            gross = price * data["lot"]
            return gross - R.charge(gross, data["sell"]) - premium - paid_fee
    return -premium - paid_fee


def null_pick(data, index, clock, side, offset):
    """The strike the null would buy at this minute, or None."""
    spot = data["series"].get("index", {}).get(clock - 60)
    if spot is None:
        return None
    step = STEP[index]
    strike = round(spot[1] / step) * step + side * offset * step
    bars = data["series"].get((float(strike), "CE" if side == 1 else "PE"))
    bar = None if bars is None else bars.get(clock - 60)
    if bar is None or bar[2] is None or bar[2] <= 0:
        return None
    limit = floor(bar[1] * 108 / data["tick"] + 1e-8) * data["tick"]
    if limit <= 0 or limit * data["lot"] + R.charge(limit * data["lot"], data["buy"]) > R.ALLOWANCE:
        return None
    return strike


def t_value(values):
    if len(values) < 2 or statistics.stdev(values) == 0:
        return None
    return statistics.mean(values) / (statistics.stdev(values) / sqrt(len(values)))


def edge_of(pairs):
    if not pairs:
        return 0, None, None
    dates = {}
    for day, c, o in pairs:
        dates[day] = dates.get(day, 0) + (c - o) / 2
    return len(pairs), statistics.mean((c - o) / 2 for _, c, o in pairs), t_value(list(dates.values()))


def same(a, b):
    if a is None or b is None:
        return a is None and b is None
    return isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)


def compare(label, mine, theirs):
    if not same(mine, theirs):
        raise AssertionError(f"{label}: rebuilt {mine} stored {theirs}")
    return 1


def main(results_name, target):
    results = R.load(HERE / results_name)
    marks = R.load(HERE / "results616.json")["marks"]
    raw = Raw()
    counted = dict(isolated=0, horizons=0, null_purchases=0, null_replicates=0, figures=0)
    planted = False
    for name, cue_rows in results["cue_rows"].items():
        arm, index = name.split("|")
        kind = "CROSS" if arm == "CROSS" else "NEAREST"
        levels = sorted({1, 10, 20, 40, marks[index]})
        stored = results["lists"][name]
        days = sorted(raw.counts[index]["sessions"])
        expected = [(d, c["clock"], c["side"]) for d in days
                    for c in sorted(raw.day(index, d)["cues"][arm, "CHOSEN"], key=lambda c: c["clock"])]
        if expected != [(r["day"], r["clock"], r["side"]) for r in cue_rows]:
            raise AssertionError("Cue list differs " + name)
        mine = {}
        for number, row in enumerate(cue_rows):
            data = raw.day(index, row["day"])
            cues = {s: next(c for c in data["cues"][arm, s] if c["clock"] == row["clock"]) for s in SIDES}
            for ticks in levels:
                for s in SIDES:
                    found = one(data, cues[s], kind, index, ticks)
                    theirs = row["isolated"][str(ticks)][s]
                    keys = ("attempted", "filled", "net") + (("premium", "entry", "exit") if found["filled"] else ())
                    if any(found[k] != theirs[k] for k in keys) or (
                            found["filled"] and found["contract"] != row["contracts"][s]):
                        raise AssertionError(f"Isolated purchase differs {name} {row['day']} {row['clock']} {s} {ticks}")
                    if not planted and found["filled"]:
                        altered = deepcopy(theirs)
                        altered["net"] += 1
                        planted = found["net"] != altered["net"]
                    counted["isolated"] += 1
                    mine[number, ticks, s] = found
            for ticks in sorted({1, marks[index]}):
                for s in SIDES:
                    base = mine[number, ticks, s]
                    for label, seconds in HORIZONS:
                        theirs = row["horizons"][f"{s}|{ticks}"][label]
                        value = None if not base["filled"] else horizon(
                            data, base["contract"], base["entry"], base["premium"], ticks, seconds)
                        if value != (None if theirs is None else theirs["net"]):
                            raise AssertionError(f"Horizon differs {name} {row['day']} {row['clock']} {s} {label}")
                        counted["horizons"] += 1
        for ticks in levels:
            level = stored["levels"][str(ticks)]
            for s in SIDES:
                filled = [(cue_rows[n]["day"], mine[n, ticks, s]["net"]) for n in range(len(cue_rows))
                          if mine[n, ticks, s]["filled"]]
                counted["figures"] += compare(f"{name} {ticks} {s} net", sum(v for _, v in filled),
                                              level["sides"][s]["net"])
                counted["figures"] += compare(f"{name} {ticks} {s} fills", len(filled), level["sides"][s]["fills"])
                for year, value in level["sides"][s]["by_year"].items():
                    counted["figures"] += compare("year", sum(v for d, v in filled if d[:4] == year), value)
            pairs = [(cue_rows[n]["day"], mine[n, ticks, "CHOSEN"]["net"], mine[n, ticks, "OPPOSITE"]["net"])
                     for n in range(len(cue_rows)) if all(mine[n, ticks, s]["filled"] for s in SIDES)]
            for label, chosen, theirs in [("all", pairs, level["edge"])] + [
                    (y, [p for p in pairs if p[0][:4] == y], v) for y, v in level["edge"]["by_year"].items()]:
                count, value, t = edge_of(chosen)
                counted["figures"] += compare(f"{name} {ticks} {label} pairs", count, theirs["pairs"])
                counted["figures"] += compare(f"{name} {ticks} {label} edge", value, theirs["edge_per_pair"])
                counted["figures"] += compare(f"{name} {ticks} {label} t", t, theirs["t"])
        for ticks in sorted({1, marks[index]}):
            for label, seconds in HORIZONS:
                theirs = stored["horizons"][str(ticks)][label]
                pairs, nets = [], {s: 0 for s in SIDES}
                for number, row in enumerate(cue_rows):
                    values = {}
                    for s in SIDES:
                        base = mine[number, ticks, s]
                        if base["filled"]:
                            values[s] = horizon(raw.day(index, row["day"]), base["contract"], base["entry"],
                                                base["premium"], ticks, seconds)
                            nets[s] += values[s]
                    if len(values) == 2:
                        pairs.append((row["day"], values["CHOSEN"], values["OPPOSITE"]))
                count, value, t = edge_of(pairs)
                for field, a, b in (("chosen", nets["CHOSEN"], theirs["chosen_net"]),
                                    ("opposite", nets["OPPOSITE"], theirs["opposite_net"]),
                                    ("pairs", count, theirs["edge"]["pairs"]),
                                    ("edge", value, theirs["edge"]["edge_per_pair"]), ("t", t, theirs["edge"]["t"])):
                    counted["figures"] += compare(f"{name} horizon {label} {ticks} {field}", a, b)
        # ---------------- the null: own eligibility, same seeded draw, own replay
        null_cues = []
        for number, row in enumerate(cue_rows):
            base = mine[number, 1, "CHOSEN"]
            if not base["attempted"]:
                continue
            data = raw.day(index, row["day"])
            cue = next(c for c in data["cues"][arm, "CHOSEN"] if c["clock"] == row["clock"])
            strike = R.pick(data["series"], cue, kind, R.REACH[index], data["lot"], data["tick"], data["buy"])[0][0]
            spot = data["series"]["index"][row["clock"] - 60][1]
            offset = int(round(row["side"] * (strike - round(spot / STEP[index]) * STEP[index]) / STEP[index]))
            if offset != row["moneyness"] or null_pick(data, index, row["clock"], row["side"], offset) != strike:
                raise AssertionError("Moneyness differs " + name)
            null_cues.append((number, row["day"], row["clock"], offset))
        eligible = []
        for _, day, clock, offset in null_cues:
            start = R.OPEN + (clock - R.OPEN) // 1800 * 1800
            eligible.append({side: [t for t in range(start, min(start + 1800, R.END), 60)
                                    if null_pick(raw.day(index, day), index, t, side, offset) is not None]
                             for side in (1, -1)})
        if [{"UP": len(e[1]), "DOWN": len(e[-1])} for e in eligible] != stored["null"]["eligible_minutes"]:
            raise AssertionError("Eligible minutes differ " + name)
        rng = np.random.default_rng(615)
        picks = []
        for _ in range(200):
            replicate = []
            for by_side in eligible:
                side = 1 if rng.integers(2) == 1 else -1
                minutes = by_side[side]
                replicate.append((side, minutes[rng.integers(len(minutes))]) if minutes else None)
            picks.append(replicate)
        cache = {}
        for ticks in sorted({1, marks[index]}):
            theirs = stored["null"][str(ticks)]
            pooled, years = [], []
            for replicate in picks:
                total, by_year = 0, {}
                for (number, day, _, offset), pick in zip(null_cues, replicate):
                    if pick is None:
                        continue
                    side, minute = pick
                    key = day, minute, side, offset, ticks
                    if key not in cache:
                        data = raw.day(index, day)
                        cue = dict(clock=minute, side=side, strike=null_pick(data, index, minute, side, offset))
                        cache[key] = one(data, cue, "CROSS", index, ticks)
                        counted["null_purchases"] += 1
                    if cache[key]["filled"]:
                        total += cache[key]["net"]
                        by_year[day[:4]] = by_year.get(day[:4], 0) + cache[key]["net"]
                pooled.append(total)
                years.append(by_year)
                counted["null_replicates"] += 1
            if pooled != theirs["replicate_nets"] or years != theirs["replicate_nets_by_year"]:
                raise AssertionError(f"Null replicates differ {name} {ticks}")
            chosen = [(row_day, mine[n, ticks, "CHOSEN"]) for n, row_day, _, _ in null_cues]
            chosen_net = sum(r["net"] for _, r in chosen if r["filled"])
            chosen_years = {y: sum(r["net"] for d, r in chosen if r["filled"] and d[:4] == y)
                            for y in sorted({d[:4] for d, _ in chosen})}
            above = chosen_net > float(np.percentile(pooled, 95)) and all(
                y in chosen_years and chosen_years[y] > statistics.median([r.get(y, 0) for r in years])
                for y in ("2025", "2026"))
            if (chosen_net, chosen_years, "ABOVE_NULL" if above else "NOT_ABOVE_NULL") != (
                    theirs["chosen_net"], theirs["chosen_by_year"], theirs["verdict"]):
                raise AssertionError(f"Null verdict differs {name} {ticks}")
            counted["figures"] += 3
        print("rebuilt", name, flush=True)
    # ---------------- (a) the plan's table, aggregated again from the saved books
    for key, row in results["saved_book_table_rupees"].items():
        arm, index, ticks = key.split("|")
        daily, sides, trades = [], {s: 0 for s in SIDES}, {s: 0 for s in SIDES}
        for day in sorted(raw.counts[index]["sessions"]):
            books = R.load(SIM / "2026-11-29-expiry-sensex-open" / "_local" / "books" / f"{index}-{day}.json")["books"]
            nets = {}
            for s in SIDES:
                book = books[f"{arm}|{s}|PROMPT|{ticks}"]
                nets[s] = book["realized_net"] / 100
                sides[s] += nets[s]
                trades[s] += sum(o["side"] == "BUY" for o in book["orders"])
            if nets["CHOSEN"] or nets["OPPOSITE"]:
                daily.append(nets["CHOSEN"] - nets["OPPOSITE"])
        for field, value in (("chosen", sides["CHOSEN"]), ("opposite", sides["OPPOSITE"]),
                             ("edge_per_trade", sum(daily) / 2 / trades["CHOSEN"]), ("t", t_value(daily)),
                             ("random_buyer_per_trade",
                              (sides["CHOSEN"] + sides["OPPOSITE"]) / (trades["CHOSEN"] + trades["OPPOSITE"]))):
            counted["figures"] += compare(f"table {key} {field}", value, row[field])
    if not planted or not all(counted.values()):
        raise AssertionError("A planted change was missed or nothing was compared")
    receipt = dict(check="Second EN615 implementation from raw rows", mismatches=0,
                   planted_one_paisa_detected=planted, **counted)
    path = HERE / target
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(receipt)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
