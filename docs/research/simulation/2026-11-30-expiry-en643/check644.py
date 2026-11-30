"""Separate rebuild of EN644 from the raw history rows. Imports nothing from the study or the replay engine.

    python -B check644.py <results644.json> <out.json>

It re-derives, with its own code: the index and future moves after each cue, the contract E03.2's picker chooses, each
lane's fill (first qualifying bar after the order arrives, one tick worse, under the 8% ceiling), the matched dips, the
random-minute baseline and the routing and useful-size numbers. Orders the study did not place although the rebuild
predicts a fill must be explained by an earlier trade the same day (the engine allows one position at a time).
"""
from math import ceil, floor
from pathlib import Path
from statistics import median
import json
import sqlite3
import sys

import numpy as np

SIM = Path(__file__).resolve().parent.parent
HIST = Path.home() / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
COUNTS = json.loads((SIM / "2026-11-29-expiry-en584/benchmark-counts.json").read_text(encoding="utf-8"))["NIFTY"]["sessions"]
COVERAGE = json.loads((SIM / "2026-11-27-expiry-en476/economics-coverage43.json").read_text(encoding="utf-8"))["days"]["NIFTY"]
conn = sqlite3.connect(HIST.resolve().as_uri() + "?mode=ro", uri=True)
conn.execute("PRAGMA query_only=1")
ENTRY_END = 15 * 3600


def sec(stamp):
    return int(stamp[11:13]) * 3600 + int(stamp[14:16]) * 60


def series(kind, day, expiry=None):
    q = "SELECT datetime, close FROM candles WHERE kind=? AND underlying='NIFTY' AND interval='1minute' AND substr(datetime,1,10)=?"
    args = [kind, day]
    if expiry is not None:
        q += " AND expiry=?"
        args.append(expiry)
    return {sec(r[0]): r[1] for r in conn.execute(q, args)}


def front(day):
    r = conn.execute("SELECT MIN(expiry) FROM candles WHERE kind='future' AND underlying='NIFTY' AND interval='1minute' "
                     "AND substr(datetime,1,10)=? AND expiry>=?", (day, day)).fetchone()[0]
    return {} if r is None else {k: v for k, v in series("future", day, r).items() if v and v > 0}


def option_rows(day):
    out = {}
    for strike, opt, dt, o, c, v in conn.execute(
            "SELECT strike, opt, datetime, open, close, volume FROM candles WHERE kind='option' AND underlying='NIFTY' "
            "AND interval='1minute' AND expiry=? AND substr(datetime,1,10)=?", (day, day)):
        out.setdefault((strike, opt), {})[sec(dt)] = (o, c, v)
    return out


def moves(d, closes, clock):
    c0, c1, c2 = closes.get(clock - 60), closes.get(clock), closes.get(clock + 60)
    if None in (c0, c1, c2):
        return None
    return dict(d1=d * (c1 - c0) / c0 * 1e4, d2=d * (c2 - c0) / c0 * 1e4)


def pick(opts, idx, clock, d):
    """Nearest out-of-the-money contract within 200 points that traded in the minute that just ended."""
    spot = idx.get(clock - 60)
    if spot is None:
        return None
    best = None
    for (strike, opt), bars in opts.items():
        if opt != ("CE" if d == 1 else "PE"):
            continue
        dist = d * (strike - spot)
        bar = bars.get(clock - 60)
        if not 0 < dist <= 200 or bar is None or not bar[2] or bar[2] <= 0:
            continue
        if best is None or dist < best[0]:
            best = (dist, (strike, opt))
    return None if best is None else best[1]


def limit_of(bars, end_start, tick):
    bar = bars.get(end_start)
    if bar is None or not bar[2] or bar[2] <= 0:
        return None
    return floor(bar[1] * 108 / tick + 1e-8) * tick


def fill(bars, lane, clock, tick, limit):
    """Fill per unit in paise for the lane, or None. A: order arrives at the cue; B1 0.25 s later; B2 at T+60.25."""
    if lane == "A":
        arrival, last, decision = clock, min(clock + 60, ENTRY_END), clock
    elif lane == "B1":
        arrival, last, decision = clock + .25, min(clock + 60.25, ENTRY_END), clock
    else:
        arrival, last, decision = clock + 60.25, min(clock + 120.25, ENTRY_END), clock + 60
    if decision >= ENTRY_END or limit is None:
        return None
    for start in sorted(s for s in bars if arrival <= s <= last):
        o, c, v = bars[start]
        if not v or v <= 0:
            continue
        price = (ceil(o * 100 / tick - 1e-8) + 1) * tick
        if price <= limit:
            return price, start
    return None


def lane_fills(opts, idx, day, clock, d, tick):
    token = pick(opts, idx, clock, d)
    if token is None:
        return None, {}
    bars = opts[token]
    out = {"A": fill(bars, "A", clock, tick, limit_of(bars, clock - 60, tick)),
           "B1": fill(bars, "B1", clock, tick, limit_of(bars, clock - 60, tick))}
    later = None
    if (clock) in idx and clock in bars and bars[clock][2] and bars[clock][2] > 0:
        later = limit_of(bars, clock, tick)                        # fresh quote: the bar that ended at T+60
    out["B2"] = fill(bars, "B2", clock, tick, later)
    return token, out


def diff(out, x, y, tick, lot):
    if out.get(x) is None or out.get(y) is None:
        return None
    paise = out[x][0] - out[y][0]
    return dict(ticks=paise / tick, rupees_per_lot=paise * lot / 100)


def main(results, out_path):
    mine = json.loads(Path(results).read_text(encoding="utf-8"))
    mismatches, unexplained, compared, explained = [], [], 0, 0
    rng = np.random.default_rng(644)
    cue_rows = {(r["day"], r["clock"]): r for r in mine["cues"]}
    base_rows = {}
    for r in mine["baseline"]:
        base_rows.setdefault(r["day"], []).append(r)
    mine_d1, mine_pts, mine_y, mine_units, mine_closes = [], [], [], [], []
    for day in sorted(COUNTS):
        tick, lot = COVERAGE[day]["tick_reference_paise"], COVERAGE[day]["lot"]
        idx, fut, opts = series("index", day), front(day), option_rows(day)
        cues = [tuple(c) for c in COUNTS[day]["clocks"]["E03.2_RAW"]]
        prior = {"A": [], "B1": [], "B2": []}
        for clock, d in cues:
            row = cue_rows[(day, clock)]
            token, fills = lane_fills(opts, idx, day, clock, d, tick)
            for name, series_ in (("index", idx), ("future", fut)):
                m = moves(d, series_, clock)
                compared += 1
                theirs = row[name]
                if (m is None) != (theirs is None) or (m and (abs(m["d1"] - theirs["d1"]) > 1e-9 or abs(m["d2"] - theirs["d2"]) > 1e-9)):
                    mismatches.append((day, clock, name))
            for lane in ("A", "B1", "B2"):
                compared += 1
                predicted = fills.get(lane) is not None
                if predicted != row["bought"][lane]:
                    busy = any(0 <= clock - c <= 900 for c in prior[lane])
                    if predicted and not row["bought"][lane] and busy:
                        explained += 1
                    else:
                        unexplained.append((day, clock, lane, predicted, row["bought"][lane]))
                if row["bought"][lane]:
                    prior[lane].append(clock)
            for name, x, y in (("opt1", "A", "B1"), ("opt2", "A", "B2")):
                compared += 1
                m, theirs = diff(fills, x, y, tick, lot), row[name]
                if m is not None and row["bought"][x] and row["bought"][y]:
                    if theirs is None or abs(m["ticks"] - theirs["ticks"]) > 1e-9 or abs(m["rupees_per_lot"] - theirs["rupees_per_lot"]) > 1e-9:
                        mismatches.append((day, clock, name, m, theirs))
            if row["opt1"] and idx.get(clock) and idx.get(clock - 60):
                mine_d1.append(moves(d, idx, clock)["d1"])
                mine_pts.append(-d * (idx[clock] - idx[clock - 60]))
                mine_y.append(row["opt1"]["rupees_per_lot"])
                mine_units.append(lot)
                mine_closes.append(idx[clock - 60])
        clocks = [int(c) for c in rng.choice(np.arange(13 * 3600, 14 * 3600 + 57 * 60 + 1, 60), size=20, replace=False)]
        side = cues[0][1] if cues else int(rng.choice([-1, 1]))
        for clock, theirs in zip(clocks, base_rows[day]):
            compared += 1
            if theirs["clock"] != clock or theirs["side"] != side:
                mismatches.append((day, clock, "baseline draw"))
                continue
            token, fills = lane_fills(opts, idx, day, clock, side, tick)
            for name, x, y in (("opt1", "A", "B1"), ("opt2", "A", "B2")):
                m = diff(fills, x, y, tick, lot)
                t = theirs[name]
                if (m is None) != (t is None) or (m and (abs(m["ticks"] - t["ticks"]) > 1e-9 or abs(m["rupees_per_lot"] - t["rupees_per_lot"]) > 1e-9)):
                    mismatches.append((day, clock, "baseline " + name, m, t))
    d1_all = [r["index"]["d1"] for r in mine["cues"] if r["index"]]
    share = sum(v < 0 for v in d1_all) / len(d1_all)
    verdict = "INDEX_DIP" if share >= .6 and median(d1_all) < 0 else ("OPTION_ONLY" if share < .55 else "MIXED")
    s = mine["summary"]
    fit = np.polyfit([p * u for p, u in zip(mine_pts, mine_units)], mine_y, 1) if len(mine_pts) > 2 else None
    size_bp = None
    if fit is not None and fit[0] > 0:
        size_bp = max(23.6 / (fit[0] * median(mine_units)) / median(mine_closes) * 1e4, 0.5)
    elif fit is not None:
        size_bp = 0.5
    ok_route = verdict == s["routing"]["verdict"] and abs(share - s["routing"]["share_negative"]) < 1e-12
    ok_size = size_bp is not None and abs(size_bp - s["useful_size"]["bp"]) < 1e-6 * max(1.0, size_bp)
    out = dict(compared=compared, mismatches=mismatches, unexplained_bought_flags=unexplained, bought_flags_explained_by_open_trade=explained,
               routing_rebuilt=dict(verdict=verdict, share_negative=share), routing_matches=ok_route,
               useful_size_bp_rebuilt=size_bp, useful_size_matches=ok_size)
    Path(out_path).write_bytes((json.dumps(out, indent=1, default=str) + "\n").encode("utf-8"))
    print("compared", compared, "mismatches", len(mismatches), "unexplained", len(unexplained), "explained", explained,
          "routing", ok_route, "size", ok_size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
