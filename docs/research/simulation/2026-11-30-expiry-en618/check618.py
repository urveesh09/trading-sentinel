"""Second implementation of EN618 and EN619 from raw minute rows.

    python -B check618.py cues <new-receipt.json>                   # no outcome read
    python -B check618.py results <results61x.json> <new-receipt.json>

Own code for both cue rules, the classes, the added list, each cue's label, the
account totals, the report tables and the verdicts. Contract pick, cash, fills,
exits and fees come from the earlier standard-library replay (recompute_pf and
check615/check615_v2); the account here repeats it with labels and must agree
with it order for order. No engine, cue, money or study module of this session
is imported. numpy only repeats the seeded null draw. Not rebuilt: exit-reason
counts, fill-lag counts and peak risk (the engine's own audit covers those).
"""
from contextlib import closing
from copy import deepcopy
from hashlib import sha256
from math import ceil, floor, isclose
from pathlib import Path
import json
import sqlite3
import statistics
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
sys.path[:0] = [str(SIM / "2026-11-29-expiry-en615"), str(SIM / "2026-11-29-expiry-sensex-open")]
import check615 as C615          # noqa: E402
import check615_v2 as V2         # noqa: E402
import recompute_pf as R         # noqa: E402

STEP = dict(NIFTY=50, SENSEX=100)
COVER = dict(NIFTY=200, SENSEX=400)
LEVELS = dict(NIFTY=(1, 6, 10, 20, 40), SENSEX=(1, 10, 20, 40))
MARK = dict(NIFTY=6, SENSEX=20)
SIDES = ("CHOSEN", "OPPOSITE")
ARMS = ("CROSS13", "LATTICE", "INCR")
GATE = dict(SENSEX=(40, 20), NIFTY=(20, 1))
# cross608's Rs 1,250 test uses these NIFTY fee constants (rupees); used for the report-only C9 row.
NIFTY_ORDER, NIFTY_BUY_RATE = 23.6, 0.0004504351799999995


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def file_hash(path):
    return sha256(Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------- raw panel rows
class Panel:
    def __init__(self):
        dataset = read(SIM / "2026-11-03-expiry-e02" / "dataset.json")["years"]
        self.years = {y: SIM / "2026-11-03-expiry-e02" / "_local" / f"{y}.sqlite" for y in ("2024", "2025")}
        self.export = SIM / "2026-11-17-expiry-en" / "_local" / "exam2026.sqlite"
        wanted = {self.years[y]: dataset[y]["sha256"] for y in self.years}
        wanted[self.export] = read(SIM / "2026-11-17-expiry-en" / "data-binding4.json")["export_sha256"]
        for path, value in wanted.items():
            if file_hash(path) != value:
                raise AssertionError("A raw source differs from its seal " + path.name)

    def day(self, index, day):
        """Index and future closes and option bars by minute slot 0..374 (slot k starts 09:15 + k)."""
        local = index == "NIFTY" and day[:4] in self.years
        path = self.years[day[:4]] if local else self.export
        where = "" if local else f"underlying='{index}' and "
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
            rows = conn.execute(
                "select kind, expiry, strike, opt, datetime, open, high, low, close, volume from candles"
                f" where {where}datetime between ? and ?", (day + " 09:15:00", day + " 15:29:00")).fetchall()
        index_close, future, options, chain = {}, {}, {}, set()
        for kind, expiry, strike, opt, stamp, o, h, low, c, volume in rows:
            if kind == "option":
                chain.add((float(strike), opt))
            slot = (int(stamp[11:13]) - 9) * 60 + int(stamp[14:16]) - 15
            if not 0 <= slot < 375:
                continue
            if not (all(v is not None and v > 0 for v in (o, h, low, c)) and low <= min(o, c) <= max(o, c) <= h):
                continue
            if kind in ("index", "future"):
                target = index_close if kind == "index" else future
                if target.get(slot, c) != c:
                    raise AssertionError(f"Two different {kind} rows in one minute {index} {day} {slot}")
                target[slot] = c
            elif kind == "option":
                if expiry != day:
                    raise AssertionError("An option row of another expiry")
                if volume is None or volume < 0:
                    continue
                options.setdefault((float(strike), opt), {})[slot] = c
        return dict(x=index_close, f=future, q=options, chain=chain)


# ---------------------------------------------------------------- cue rules
def half(x):
    return .025 if x < 10 else .05 if x < 50 else .1 if x < 100 else .525


def down(x):
    return round(floor(round(x / .05, 6)) * .05, 2)


def up(x):
    return round(ceil(round(x / .05, 6)) * .05, 2)


def noise(d, k):
    window = [d["f"].get(s) for s in range(k - 31, k)]
    if k < 31 or any(v is None for v in window):
        return None
    return statistics.median(abs(b - a) for a, b in zip(window, window[1:])) / .67449


def basis_median(d, k):
    pairs = [(d["f"].get(s), d["x"].get(s)) for s in range(k - 10, k)]
    if any(f is None or x is None for f, x in pairs):
        return None
    return statistics.median(f - x for f, x in pairs)


def two_rises(d, strike, right, k):
    bars = d["q"].get((strike, right), {})
    closes = [bars.get(s) for s in (k - 2, k - 1, k)]
    if any(v is None for v in closes):
        return False
    bids = [down(v - half(v)) for v in closes]
    return bids[0] < bids[1] < bids[2]


def strikes_present(d, index, k, side):
    spot, step, cover = d["x"][k], STEP[index], COVER[index]
    first = floor(spot / step) * step + step if side > 0 else ceil(spot / step) * step - step
    needed = [first + side * step * n for n in range(cover // step + 1)
              if 0 < side * (first + side * step * n - spot) <= cover]
    right = "CE" if side > 0 else "PE"
    return all(k in d["q"].get((float(s), right), {}) for s in needed)


def passes(d, index, k, side, strike):
    """The bar tests shared by both rules, for one strike at slot k. Returns the distance or None."""
    now, before, future = d["x"].get(k), d["x"].get(k - 1), d["f"].get(k)
    vol, mid = noise(d, k), basis_median(d, k)
    if None in (now, before, future, vol, mid) or d["f"].get(k - 1) is None or not vol > 0:
        return None
    if not (side * (strike - before) > 0 and side * (strike - now) <= 0 and side * (strike - (future - mid)) <= 0):
        return None
    right = "CE" if side > 0 else "PE"
    if (strike, right) not in d["chain"] or not two_rises(d, strike, right, k):
        return None
    if not strikes_present(d, index, k, side):
        return None
    return abs(now - strike)


def rule_cues(d, index, watched):
    """One cue a minute, the nearest passing strike, each (strike, side) once.

    `watched` is the fixed list of (strike, side) pairs, or None for every listed strike."""
    seen, out = set(), []
    pairs = watched if watched is not None else sorted({(s, 1 if o == "CE" else -1) for s, o in d["chain"]})
    for k in range(31, 375):
        end_minute = 556 + k
        if not 780 < end_minute < 900:
            continue
        found = []
        for strike, side in pairs:
            if (strike, side) in seen:
                continue
            distance = passes(d, index, k, side, strike)
            if distance is not None:
                found.append((distance, strike, side))
        if found:
            _, strike, side = min(found)
            seen.add((strike, side))
            right = "CE" if side > 0 else "PE"
            out.append(dict(clock=end_minute * 60, side=side, strike=strike, right=right, spot=d["x"][k],
                            mark=d["q"][strike, right][k], source_index=k))
    return out


def six_watched(d, index):
    if 224 not in d["x"]:                                    # the 13:00 anchor bar ends at minute 780
        return []
    step = STEP[index]
    anchor = round(d["x"][224] / step) * step
    return [(float(anchor + side * n * step), side) for side in (1, -1) for n in range(3)]


def crossed(a, b, step):
    if b > a:
        return {float(n * step) for n in range(floor(a / step) + 1, floor(b / step) + 1)}
    return {float(n * step) for n in range(ceil(b / step), ceil(a / step))}


def label_class(d, index, cue):
    history = []
    for k in range(1, cue["source_index"]):
        a, b = d["x"].get(k - 1), d["x"].get(k)
        if a is None or b is None or a == b:
            continue
        levels = crossed(a, b, STEP[index])
        if levels:
            history.append((k, 1 if b > a else -1, levels))
    if any(way == -cue["side"] and cue["strike"] in levels for _, way, levels in history):
        return "RECROSS"
    if history and history[-1][1] == cue["side"] and cue["source_index"] - history[-1][0] <= 30:
        return "CASCADE"
    return "FIRST"


def day_cues(d, index):
    base = rule_cues(d, index, six_watched(d, index))
    wide = [dict(c, **{"class": label_class(d, index, c)}) for c in rule_cues(d, index, None)]
    taken = {(c["clock"], c["strike"], c["right"]) for c in base}
    return dict(CROSS13=base, LATTICE=wide,
                INCR=[c for c in wide if (c["clock"], c["strike"], c["right"]) not in taken])


FIELDS = ("clock", "side", "strike", "right", "spot", "mark", "source_index", "class")


def trimmed(events):
    return [{k: e[k] for k in FIELDS if k in e} for e in events]


def check_cues(counts):
    panel, cues, compared = Panel(), {}, 0
    for index in ("NIFTY", "SENSEX"):
        cues[index] = {}
        for day, theirs in sorted(counts["cues"][index].items()):
            mine = day_cues(panel.day(index, day), index)
            for arm in ARMS:
                if trimmed(mine[arm]) != trimmed(theirs[arm]):
                    raise AssertionError(f"Cues differ {index} {day} {arm}")
                compared += len(mine[arm])
            cues[index][day] = mine
        print("cues rebuilt", index, flush=True)
    return cues, compared


# ---------------------------------------------------------------- accounts
class Money:
    def __init__(self):
        self.counts = R.load(R.EN584 / "benchmark-counts.json")
        self.coverage = R.load(SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json")["days"]
        self.cache = {}

    def day(self, index, day):
        if (index, day) not in self.cache:
            row, info = self.counts[index]["sessions"][day], self.coverage[index][day]
            self.cache[index, day] = dict(
                series=R.rows_of(R.SNAPSHOTS / f"{index}-{day}.sqlite", index, day, row["database_sha256"]),
                lot=info["lot"], tick=info["tick_reference_paise"], buy=info["tariff_component_proxy"][0],
                sell=info["tariff_component_proxy"][1])
        return self.cache[index, day]


def side_cues(events, side):
    sign = 1 if side == "CHOSEN" else -1
    return [dict(clock=e["clock"], side=sign * e["side"], strike=e["strike"]) for e in events]


def pick(data, index, cue):
    return R.pick(data["series"], cue, "CROSS", R.REACH[index], data["lot"], data["tick"], data["buy"])


def book_of(data, index, cues, ticks):
    return R.day_book(data["series"], cues, "CROSS", R.REACH[index], data["lot"], data["tick"], data["buy"],
                      data["sell"], ticks, True)


def labels_of(data, index, cues, ticks):
    """The same account walked cue by cue, saying what happened to each."""
    lot, tick, buy_rate = data["lot"], data["tick"], data["buy"]
    cash, lost, kept, sent = R.OPENING, 0, 0, 0
    open_until = ready = 0
    unsold = False
    out, orders = {}, []
    for cue in sorted(cues, key=lambda c: c["clock"]):
        clock = cue["clock"]
        if not R.OPEN <= clock < R.END:
            out[clock] = "OUTSIDE_WINDOW"
            continue
        if unsold:
            out[clock] = "AFTER_UNSOLD_LOT"
            continue
        choice = pick(data, index, cue)
        if choice is None:
            out[clock] = "NO_USABLE_CONTRACT"
            continue
        if sent == R.MAX_INTENTS:
            out[clock] = "SIX_ATTEMPTS"
            continue
        if clock < open_until:
            out[clock] = "POSITION_OPEN"
            continue
        if clock < ready:
            out[clock] = "COOLDOWN" if open_until else "UNFILLED_BUY_WAIT"
            continue
        key, limit = choice
        limit += (ticks - 1) * tick
        if limit * lot + R.charge(limit * lot, buy_rate) + R.FIXED > min(cash - kept, R.ALLOWANCE - lost):
            out[clock] = "CASH_OR_DAY_ALLOWANCE"
            continue
        sent += 1
        expiry = min(clock + R.TTL, R.FLAT, R.END)
        fill = next(((start, R.buy_price(bar[0], tick, ticks)) for start, bar in
                     R.from_decision(data["series"][key], clock, expiry, True)
                     if R.buy_price(bar[0], tick, ticks) <= limit), None)
        if fill is None:
            ready, open_until = expiry, 0
            out[clock] = "UNFILLED"
            continue
        out[clock] = "BOUGHT"
        entered, price = fill
        paid = price * lot
        paid_fee = R.charge(paid, buy_rate)
        cash -= paid + paid_fee
        orders.append((clock, f"{key[0]:g}-{key[1]}", paid, paid_fee))
        decided = min(entered + R.HOLD, R.FLAT)
        for now in range(entered + 60, decided, 60):
            mark = data["series"][key].get(now - 60)
            if mark is None or now - 60 < entered:
                continue
            gross = R.sell_price(mark[1], tick, ticks) * lot
            net = gross - R.charge(gross, data["sell"]) - paid - paid_fee
            if 100 * net <= -35 * paid or 100 * net >= 50 * paid:
                decided = now
                break
        for start, bar in R.from_decision(data["series"][key], decided, R.LAST_SALE, True):
            gross = R.sell_price(bar[0], tick, ticks) * lot
            if gross <= 0:
                continue
            gain = gross - R.charge(gross, data["sell"]) - paid - paid_fee
            cash += paid + paid_fee + gain
            lost += max(0, -gain)
            kept += max(0, gain)
            open_until, ready = start, start + R.COOLDOWN
            break
        else:
            unsold = True
    return out, orders


def lots_of(orders):
    """[(buy order, sell order or None)] from the replay's flat order rows."""
    out = []
    for row in orders:
        if row[0] == "BUY":
            out.append([row, None])
        else:
            out[-1][1] = row
    return out


def drawdown(values):
    running = peak = worst = 0
    for value in values:
        running += value
        peak = max(peak, running)
        worst = max(worst, peak - running)
    return worst


def totals_of(daily, trades, labels):
    nets = {d: daily[d] for d in sorted(daily)}
    flat = [t for d in nets for t in trades[d]]
    gross = sum((s[4] if s else 0) - b[4] for b, s in flat)
    fees = sum(b[5] + (s[5] if s else 0) for b, s in flat)
    each = [(s[4] - s[5] if s else 0) - b[4] - b[5] for b, s in flat]
    counted = {}
    for day in labels.values():
        for value in day.values():
            counted[value] = counted.get(value, 0) + 1
    return dict(trades=len(flat), funded_dates=sum(bool(trades[d]) for d in nets), winners=sum(v > 0 for v in each),
                gross=gross, fees=fees, net=sum(nets.values()), unsold=sum(s is None for _, s in flat),
                by_year={y: dict(trades=sum(len(trades[d]) for d in nets if d[:4] == y),
                                 net=sum(v for d, v in nets.items() if d[:4] == y))
                         for y in sorted({d[:4] for d in nets})},
                net_without_best_two=sum(nets.values()) - sum(sorted(nets.values())[-2:]),
                worst_day=min(nets.values()), positive_dates=sum(v > 0 for v in nets.values()),
                negative_dates=sum(v < 0 for v in nets.values()), max_drawdown=drawdown(nets.values()),
                cue_dispositions=dict(sorted(counted.items())))


def same(mine, theirs, label):
    if isinstance(mine, float) or isinstance(theirs, float):
        if mine is None or theirs is None or not isclose(mine, theirs, rel_tol=1e-9, abs_tol=1e-6):
            raise AssertionError(f"{label}: rebuilt {mine} stored {theirs}")
    elif mine != theirs:
        raise AssertionError(f"{label}: rebuilt {mine} stored {theirs}")
    return 1


def rule_checks(row, edge):
    years = {y: row["by_year"].get(y, {}).get("net", 0) for y in ("2025", "2026")}
    return dict(net_positive=row["net"] > 0, positive_2025=years["2025"] > 0, positive_2026=years["2026"] > 0,
                without_best_two_positive=row["net_without_best_two"] > 0,
                ten_trades_on_three_dates=row["trades"] >= 10 and row["funded_dates"] >= 3,
                direction_edge_positive=edge is not None and edge > 0)


# ---------------------------------------------------------------- the results
def check_books(results, family, cues, money, counted):
    arms = ("CROSS13",) if family == "EN618" else ARMS
    indices = ("NIFTY",) if family == "EN618" else ("NIFTY", "SENSEX")
    figures, rows, planted = {}, {}, False
    for index in indices:
        days = sorted(cues[index])
        stored = {}
        for day in days:
            path = HERE / "_local" / f"books{family[2:]}" / f"{index}-{day}.json"
            if file_hash(path) != results["book_hashes"][f"books{family[2:]}/{path.name}"]:
                raise AssertionError("A stored book differs from its receipt " + path.name)
            stored[day] = read(path)["books"]
        for arm in arms:
            for side in SIDES:
                for ticks in LEVELS[index]:
                    daily, trades, labels = {}, {}, {}
                    for day in days:
                        data = money.day(index, day)
                        wanted = side_cues(cues[index][day][arm], side)
                        mine = book_of(data, index, wanted, ticks)
                        theirs = stored[day][f"{arm}|{side}|{ticks}"]
                        book = theirs["book"]
                        flat = [[o["side"], o["contract"], o["proxy_open"], o["decision"], o["premium"], o["fees"]]
                                for o in book["orders"]]
                        sold = {o["key"] for o in book["orders"] if o["side"] == "SELL"}
                        net = book["realized_net"] - sum(o["premium"] + o["fees"] for o in book["orders"]
                                                         if o["side"] == "BUY" and o["key"] not in sold)
                        if mine["orders"] != flat or mine["net"] != net:
                            raise AssertionError(f"Book differs {index} {day} {arm} {side} {ticks}")
                        if not planted and flat:
                            altered = deepcopy(flat)
                            altered[0][4] += 1
                            planted = mine["orders"] != altered
                        walked, bought = labels_of(data, index, wanted, ticks)
                        if bought != [(o[3], o[1], o[4], o[5]) for o in mine["orders"] if o[0] == "BUY"]:
                            raise AssertionError(f"The labelled walk differs from the replay {index} {day}")
                        if {str(k): v for k, v in walked.items()} != theirs["labels"]:
                            raise AssertionError(f"Cue labels differ {index} {day} {arm} {side} {ticks}")
                        daily[day], trades[day], labels[day] = mine["net"], lots_of(mine["orders"]), walked
                        counted["books"] += 1
                        counted["orders"] += len(flat)
                        counted["cue_labels"] += len(walked)
                    name = f"{arm}|{index}|{side}|{ticks}"
                    figures[name] = totals_of(daily, trades, labels)
                    for field, value in figures[name].items():
                        counted["figures"] += same(value, results["books"][name][field], f"{name} {field}")
                    if side == "CHOSEN" and ticks == MARK[index]:
                        out = []
                        for day in days:
                            by_clock = {c["clock"]: c for c in cues[index][day][arm]}
                            for buy, sale in trades[day]:
                                cue = by_clock[buy[3]]
                                out.append(dict(day=day, clock=buy[3], contract=buy[1], cue_strike=cue["strike"],
                                                cue_right=cue["right"], net=(sale[4] - sale[5] if sale else 0)
                                                - buy[4] - buy[5], premium=buy[4],
                                                **({"class": cue["class"]} if "class" in cue else {})))
                        theirs = results["trades_at_mark"][index][arm]
                        if out != [{k: v for k, v in r.items() if k != "exit"} for r in theirs]:
                            raise AssertionError("Trade rows at the mark differ " + name)
                        rows[arm, index] = (out, labels)
        print("books rebuilt", index, flush=True)
    return figures, rows, planted


def check_yardstick(results, family, cues, money, counted):
    """Isolated pairs, horizons, the seeded null and the edges, with check615's replay."""
    arm = results["yardstick_list"]
    edges = {}
    for index in results["yardstick"]:
        stored, cue_rows = results["yardstick"][index], results["cue_rows"][index]
        levels, mark = LEVELS[index], MARK[index]
        wanted = [(day, c["clock"], c["side"]) for day in sorted(cues[index])
                  for c in sorted(cues[index][day][arm], key=lambda c: c["clock"])]
        if wanted != [(r["day"], r["clock"], r["side"]) for r in cue_rows]:
            raise AssertionError("Yardstick cue list differs " + index)
        mine = {}
        for number, row in enumerate(cue_rows):
            data = money.day(index, row["day"])
            cue = next(c for c in cues[index][row["day"]][arm] if c["clock"] == row["clock"])
            both = {s: side_cues([cue], s)[0] for s in SIDES}
            for ticks in levels:
                for s in SIDES:
                    found = C615.one(data, both[s], "CROSS", index, ticks)
                    theirs = row["isolated"][str(ticks)][s]
                    keys = ("attempted", "filled", "net") + (("premium", "entry", "exit") if found["filled"] else ())
                    if any(found[k] != theirs[k] for k in keys) or (
                            found["filled"] and found["contract"] != row["contracts"][s]):
                        raise AssertionError(f"Isolated purchase differs {index} {row['day']} {s} {ticks}")
                    mine[number, ticks, s] = found
                    counted["isolated"] += 1
            for ticks in sorted({1, mark}):
                for s in SIDES:
                    base = mine[number, ticks, s]
                    for label, seconds in C615.HORIZONS:
                        theirs = row["horizons"][f"{s}|{ticks}"][label]
                        value = None if not base["filled"] else V2.horizon(
                            data, base["contract"], base["entry"], base["premium"], ticks, seconds)
                        if value != (None if theirs is None else theirs["net"]):
                            raise AssertionError(f"Horizon differs {index} {row['day']} {s} {label}")
                        counted["horizons"] += 1
        for ticks in levels:
            level = stored["levels"][str(ticks)]
            pairs = [(cue_rows[n]["day"], mine[n, ticks, "CHOSEN"]["net"], mine[n, ticks, "OPPOSITE"]["net"])
                     for n in range(len(cue_rows)) if all(mine[n, ticks, s]["filled"] for s in SIDES)]
            for label, chosen, theirs in [("all", pairs, level["edge"])] + [
                    (y, [p for p in pairs if p[0][:4] == y], v) for y, v in level["edge"]["by_year"].items()]:
                count, value, t = C615.edge_of(chosen)
                counted["figures"] += C615.compare(f"{index} {ticks} {label} pairs", count, theirs["pairs"])
                counted["figures"] += C615.compare(f"{index} {ticks} {label} edge", value, theirs["edge_per_pair"])
                counted["figures"] += C615.compare(f"{index} {ticks} {label} t", t, theirs["t"])
            for s in SIDES:
                filled = [mine[n, ticks, s]["net"] for n in range(len(cue_rows)) if mine[n, ticks, s]["filled"]]
                counted["figures"] += C615.compare("isolated net", sum(filled), level["sides"][s]["net"])
                counted["figures"] += C615.compare("isolated fills", len(filled), level["sides"][s]["fills"])
            if ticks == mark:
                edges[index] = C615.edge_of(pairs)[1]
        for ticks in sorted({1, mark}):
            for label, seconds in C615.HORIZONS:
                theirs = stored["horizons"][str(ticks)][label]
                pairs, nets = [], {s: 0 for s in SIDES}
                for number, row in enumerate(cue_rows):
                    values = {}
                    for s in SIDES:
                        base = mine[number, ticks, s]
                        if base["filled"]:
                            values[s] = V2.horizon(money.day(index, row["day"]), base["contract"], base["entry"],
                                                   base["premium"], ticks, seconds)
                            nets[s] += values[s]
                    if len(values) == 2:
                        pairs.append((row["day"], values["CHOSEN"], values["OPPOSITE"]))
                count, value, t = C615.edge_of(pairs)
                for field, a, b in (("chosen", nets["CHOSEN"], theirs["chosen_net"]),
                                    ("opposite", nets["OPPOSITE"], theirs["opposite_net"]),
                                    ("pairs", count, theirs["edge"]["pairs"]),
                                    ("edge", value, theirs["edge"]["edge_per_pair"]), ("t", t, theirs["edge"]["t"])):
                    counted["figures"] += C615.compare(f"{index} horizon {label} {ticks} {field}", a, b)
        check_null(index, arm, cues, cue_rows, mine, stored["null"], money, counted)
    return edges


def check_null(index, arm, cues, cue_rows, mine, stored, money, counted):
    step, mark = STEP[index], MARK[index]
    null_cues = []
    for number, row in enumerate(cue_rows):
        if not mine[number, 1, "CHOSEN"]["attempted"]:
            continue
        data = money.day(index, row["day"])
        cue = next(c for c in cues[index][row["day"]][arm] if c["clock"] == row["clock"])
        spot = data["series"]["index"][row["clock"] - 60][1]
        offset = int(round(row["side"] * (cue["strike"] - round(spot / step) * step) / step))
        if offset != row["moneyness"] or C615.null_pick(data, index, row["clock"], row["side"], offset) != cue["strike"]:
            raise AssertionError("Moneyness differs " + index)
        null_cues.append((number, row["day"], row["clock"], offset))
    eligible = []
    for _, day, clock, offset in null_cues:
        start = R.OPEN + (clock - R.OPEN) // 1800 * 1800
        eligible.append({side: [t for t in range(start, min(start + 1800, R.END), 60)
                                if C615.null_pick(money.day(index, day), index, t, side, offset) is not None]
                         for side in (1, -1)})
    if [{"UP": len(e[1]), "DOWN": len(e[-1])} for e in eligible] != stored["eligible_minutes"]:
        raise AssertionError("Eligible minutes differ " + index)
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
    for ticks in sorted({1, mark}):
        theirs = stored[str(ticks)]
        pooled, years = [], []
        for replicate in picks:
            total, by_year = 0, {}
            for (_, day, _, offset), choice in zip(null_cues, replicate):
                if choice is None:
                    continue
                side, minute = choice
                key = day, minute, side, offset, ticks
                if key not in cache:
                    data = money.day(index, day)
                    cue = dict(clock=minute, side=side, strike=C615.null_pick(data, index, minute, side, offset))
                    cache[key] = C615.one(data, cue, "CROSS", index, ticks)
                    counted["null_purchases"] += 1
                if cache[key]["filled"]:
                    total += cache[key]["net"]
                    by_year[day[:4]] = by_year.get(day[:4], 0) + cache[key]["net"]
            pooled.append(total)
            years.append(by_year)
            counted["null_replicates"] += 1
        if pooled != theirs["replicate_nets"] or years != theirs["replicate_nets_by_year"]:
            raise AssertionError(f"Null replicates differ {index} {ticks}")
        chosen = [(day, mine[n, ticks, "CHOSEN"]) for n, day, _, _ in null_cues]
        chosen_net = sum(r["net"] for _, r in chosen if r["filled"])
        chosen_years = {y: sum(r["net"] for d, r in chosen if r["filled"] and d[:4] == y)
                        for y in sorted({d[:4] for d, _ in chosen})}
        above = chosen_net > float(np.percentile(pooled, 95)) and all(
            y in chosen_years and chosen_years[y] > statistics.median([r.get(y, 0) for r in years])
            for y in ("2025", "2026"))
        share = sum(v >= chosen_net for v in pooled) / len(pooled)
        for field, a in (("chosen_net", chosen_net), ("chosen_by_year", chosen_years),
                         ("verdict", "ABOVE_NULL" if above else "NOT_ABOVE_NULL"),
                         ("share_of_replicates_at_or_above_chosen", share),
                         ("replicate_p50", float(statistics.median(pooled)))):
            counted["figures"] += same(a, theirs[field], f"null {index} {ticks} {field}")


def check_en618(results, counts, figures, rows, edges, counted):
    checks = rule_checks(figures["CROSS13|NIFTY|CHOSEN|6"], edges["NIFTY"])
    verdict = dict(verdict="PASS" if all(checks.values()) else "FAIL", checks=checks)
    counted["figures"] += same(verdict, results["verdict"], "EN618 verdict")
    trades, _ = rows["CROSS13", "NIFTY"]
    isolated = {(r["day"], r["clock"]): r["isolated"]["6"]["CHOSEN"] for r in results["cue_rows"]["NIFTY"]}
    for label, fixed in (("at_dated_lot", None), ("at_lot_65", 65)):
        inside = set()
        for row in counts["c9_within_old_reserve"]:
            lot = fixed or row["dated_lot"]
            ask = up(row["mark"] + half(row["mark"]))
            fee = round(NIFTY_ORDER + ask * lot * NIFTY_BUY_RATE, 2)
            if ask * lot + fee + NIFTY_ORDER <= 1250:
                inside.add((row["day"], row["clock"]))
        mine_trades = [t for t in trades if (t["day"], t["clock"]) in inside]
        alone = [isolated[k] for k in inside if isolated[k]["filled"]]
        mine = dict(cues=len(inside), account_trades=len(mine_trades),
                    account_net=sum(t["net"] for t in mine_trades), isolated_fills=len(alone),
                    isolated_net=sum(r["net"] for r in alone))
        counted["figures"] += same(mine, results["c9_report_only"][label], "C9 " + label)


def check_en619(results, cues, figures, rows, edges, counted):
    for index in ("NIFTY", "SENSEX"):
        mark = MARK[index]
        added = figures[f"INCR|{index}|CHOSEN|{mark}"]
        wide, base = (figures[f"{a}|{index}|CHOSEN|{mark}"]["net"] for a in ("LATTICE", "CROSS13"))
        checks = rule_checks(added, edges[index])
        gate = added["trades"] >= GATE[index][0] and added["funded_dates"] >= GATE[index][1]
        verdict = ("GATE_NOT_MET" if not gate else
                   "LEAD" if all(checks.values()) and wide > base else "NOT_A_LEAD")
        theirs = results["verdicts"][index]
        for field, value in (("verdict", verdict), ("gate_met", gate), ("lattice_net", wide), ("cross13_net", base),
                             ("lattice_beats_cross13", wide > base),
                             ("falsified_added_net_not_positive", added["net"] <= 0)):
            counted["figures"] += same(value, theirs[field], f"EN619 {index} {field}")
        counted["figures"] += same(checks, theirs["pass_rule"]["checks"], f"EN619 {index} checks")
        report = results["contrasts"][index]
        (base_rows, _), (wide_rows, wide_labels), (added_rows, _) = (rows[a, index] for a in ARMS)
        held = {(r["day"], r["clock"], r["cue_strike"], r["cue_right"]) for r in wide_rows}
        displaced = []
        for r in base_rows:
            if (r["day"], r["clock"], r["cue_strike"], r["cue_right"]) in held:
                continue
            listed = any((c["clock"], c["strike"], c["right"]) == (r["clock"], r["cue_strike"], r["cue_right"])
                         for c in cues[index][r["day"]]["LATTICE"])
            displaced.append(dict(day=r["day"], clock=r["clock"], contract=r["contract"], cross13_net=r["net"],
                                  in_lattice_account=wide_labels[r["day"]][r["clock"]] if listed
                                  else "NOT_A_LATTICE_CUE"))
        counted["figures"] += same(displaced, report["displaced"], f"{index} displaced")
        for arm, mine_rows in (("LATTICE", wide_rows), ("INCR", added_rows)):
            for name in ("FIRST", "CASCADE", "RECROSS"):
                part = [r for r in mine_rows if r["class"] == name]
                mine = dict(cues=sum(c["class"] == name for v in cues[index].values() for c in v[arm]),
                            trades=len(part), net=sum(r["net"] for r in part),
                            winners=sum(r["net"] > 0 for r in part))
                counted["figures"] += same(mine, report["classes"][f"{arm}|{name}"], f"{index} {arm} {name}")
        dates = [{r["day"] for r in v} for v in (base_rows, wide_rows, added_rows)]
        counted["figures"] += same(dict(zip(ARMS, map(len, dates))), report["funded_dates"], f"{index} dates")
        counted["figures"] += same(sorted(dates[1] - dates[0]), report["dates_added_by_lattice"], "added dates")
        counted["figures"] += same(sorted(dates[0] - dates[1]), report["dates_lost_by_lattice"], "lost dates")
    a = read(SIM / "2026-11-29-expiry-en615" / "a-results.json")
    mean = a["rules"]["L2"]["summary"]["primary"]["mean"]
    if "L2" in a["choice"]["chosen"]:
        raise AssertionError("L2 was chosen; the A mean is the wrong panel")
    counted["figures"] += same(dict(panel="A", l2_mean=mean, nifty_pass_is_flagged=mean <= 0),
                               results["verdicts"]["NIFTY"]["lab_flag"], "C12 flag")
    # The NIFTY CROSS13 accounts are the same ones EN618 scored.
    earlier = read(HERE / "results618.json")["books"]
    for name, row in earlier.items():
        counted["figures"] += same(row, results["books"][name], "EN618 and EN619 " + name)


def write_new(target, value):
    path = HERE / target
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(value)


def main():
    counts = read(HERE / "counts618.json")
    cues, compared = check_cues(counts)
    if sys.argv[1] == "cues":
        broken = deepcopy(counts)
        day = next(d for d, v in sorted(broken["cues"]["NIFTY"].items()) if v["LATTICE"])
        broken["cues"]["NIFTY"][day]["LATTICE"][0]["strike"] += 50
        caught = trimmed(cues["NIFTY"][day]["LATTICE"]) != trimmed(broken["cues"]["NIFTY"][day]["LATTICE"])
        if not caught or not compared:
            raise AssertionError("A planted strike change was missed or nothing was compared")
        write_new(sys.argv[2], dict(check="Second cue implementation from raw rows", cue_rows_compared=compared,
                                    planted_strike_change_detected=caught, mismatches=0, outcomes_read=False))
        return
    results = read(HERE / sys.argv[2])
    family = results["family"]
    money = Money()
    counted = dict(books=0, orders=0, cue_labels=0, isolated=0, horizons=0, null_purchases=0, null_replicates=0,
                   figures=0)
    figures, rows, planted = check_books(results, family, cues, money, counted)
    edges = check_yardstick(results, family, cues, money, counted)
    if family == "EN618":
        check_en618(results, counts, figures, rows, edges, counted)
    else:
        check_en619(results, cues, figures, rows, edges, counted)
    if not planted or not all(counted.values()):
        raise AssertionError(f"A planted change was missed or nothing was compared {counted}")
    write_new(sys.argv[3], dict(check=f"Second {family} implementation from raw rows",
                                results_sha256=file_hash(HERE / sys.argv[2]), cue_rows_compared=compared,
                                planted_one_paisa_detected=planted, mismatches=0, **counted))


if __name__ == "__main__":
    main()
