"""EN650 separate rebuild. Imports nothing from the study (no en650, en648, common643, expiry_e02): its own bar reader, burst rule, draws,
quote reader, contract picker and bootstrap, written from PROPOSAL section 4 and AMENDMENT.md.

    python -B check650.py <results650.json> <check_results650.json> <history.sqlite> <export folder>

It rebuilds the burst list, the BASE minutes, E03.2's pick for every burst and BASE draw (the rules of plan(): out-of-the-money within
min(200 points, ATR x sqrt(930 - minute)), a spread within 10% of the ask, an ask in the Rs 5-20 band, one lot of visible depth), ask0 / ask60 /
ask120 for every measured burst and 50 BASE draws, and E, its bootstrap p and standard error. Any difference is written down, never hidden.
"""
from collections import defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import gzip
import json
import math
import sqlite3
import sys

import numpy as np

TICK, LOT = 0.05, 65
DAYS = ("2026-09-15", "2026-09-22", "2026-09-29", "2026-10-06", "2026-10-13", "2026-10-19", "2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17")


def bars(conn, day):
    def read(sql, args):
        out = {}
        for hm, o, h, l, c in conn.execute(sql, args):
            if None not in (o, h, l, c):
                out[int(hm[:2]) * 60 + int(hm[3:])] = (o, h, l, c)
        return out
    lo, hi = day + " 12:40", day + " 15:05:59"
    ix = read("SELECT substr(datetime,12,5),open,high,low,close FROM candles WHERE kind='index' AND underlying='NIFTY' AND interval='1minute' "
              "AND datetime BETWEEN ? AND ?", (lo, hi))
    front = min(r[0] for r in conn.execute("SELECT DISTINCT expiry FROM candles WHERE kind='future' AND underlying='NIFTY' AND interval='1minute' "
                                           "AND datetime LIKE ?", (day + "%",)) if r[0] >= day)
    fu = read("SELECT substr(datetime,12,5),open,high,low,close FROM candles WHERE kind='future' AND underlying='NIFTY' AND interval='1minute' "
              "AND expiry=? AND datetime BETWEEN ? AND ?", (front, lo, hi))
    return ix, fu


def bursts_of(ix, fu):
    """Decision minute t (the end of the bar stamped t-1): the last 12 index moves, the last one at least 3 bp, the 12-move sum the same way
    with efficiency at least 0.4, the future's last close moved the same way, at least 3 minutes after the previous counted burst."""
    out, counted = [], None
    for t in range(780, 898):
        last = t - 1
        window = [ix.get(m) for m in range(last - 12, last + 1)]
        if any(w is None for w in window) or last not in fu or (last - 1) not in fu:
            continue
        closes = [w[3] for w in window]
        moves = [10000.0 * math.log(b / a) for a, b in zip(closes, closes[1:])]
        sign = 1 if moves[-1] > 0 else -1 if moves[-1] < 0 else 0
        if sign == 0 or abs(moves[-1]) < 3.0:
            continue
        net, path = sum(moves), sum(abs(x) for x in moves)
        if path == 0 or net * sign <= 0 or abs(net) / path < 0.4:
            continue
        if (fu[last][3] - fu[last - 1][3]) * sign <= 0:
            continue
        if counted is not None and t - counted < 3:
            continue
        counted = t
        out.append((t, "CALL" if sign > 0 else "PUT"))
    return out


def draws(day):
    rng = np.random.default_rng([650, int(day.replace("-", ""))])
    return sorted(int(x) for x in rng.choice(np.arange(780, 898), size=30, replace=False))


def spot_atr(ix, t):
    last = t - 1
    window = [ix[m] for m in range(last - 11, last + 1)]                       # the twelve bars ending at T
    closes = [w[3] for w in window]
    trs = [max(w[1] - w[2], abs(w[1] - p), abs(w[2] - p)) for w, p in zip(window[-11:-1], closes[-12:-2])]
    return closes[-1], sum(trs) / 10.0


def quotes(path, day):
    """{(strike, type): [(second, bid, ask, bid levels, ask levels, ltp)]} of the usable books of NIFTY options expiring on `day`, 13:00:00 .. 15:05:00."""
    out = defaultdict(list)
    lots = {}
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if '"NIFTY"' not in line:
                continue
            r = json.loads(line)
            c = r["contract"]
            if c["underlying"] != "NIFTY" or c["instrument_type"] not in ("CE", "PE") or c["expiry"] != day:
                continue
            stamp = r.get("provider_timestamp_raw") or ""
            if stamp[:10] != day:
                continue
            sec = int(stamp[11:13]) * 3600 + int(stamp[14:16]) * 60 + int(stamp[17:19])
            if not 13 * 3600 <= sec <= 15 * 3600 + 300:
                continue
            bids = [(x["price"], x["quantity"]) for x in r["buy_depth"] if x.get("price") and x.get("quantity")]
            asks = [(x["price"], x["quantity"]) for x in r["sell_depth"] if x.get("price") and x.get("quantity")]
            if r.get("depth_state") != "USABLE" or not bids or not asks or r.get("crossed_depth") or r.get("locked_depth"):
                continue
            key = (float(c["strike"]), c["instrument_type"])
            lots[key] = int(c["lot_size"])
            out[key].append((sec, max(p for p, _ in bids), min(p for p, _ in asks), bids, asks, float(r.get("ltp") or 0.0)))
    for rows in out.values():
        rows.sort(key=lambda x: x[0])                                           # stable: ties keep file order
    return out, lots


def first(rows, lo, hi):
    for r in rows:
        if lo <= r[0] < hi:
            return r
    return None


def pick(day_quotes, direction, spot, atr, minute, t_sec):
    """E03.2's contract rules, written out: nearest out-of-the-money strike of the right type inside the allowance, with a sane book."""
    allowance = min(200.0, atr * math.sqrt(max(1, 930 - minute)))
    best = None
    for (strike, kind), rows in day_quotes.items():
        if kind != ("CE" if direction > 0 else "PE"):
            continue
        distance = direction * (strike - spot)
        if not 0 < distance <= allowance:
            continue
        snap = first(rows, t_sec, t_sec + 60)
        if snap is None:
            continue
        _, bid, _, bids, asks, _ = snap
        ask = asks[0][0]
        if not (asks[0][0] >= bids[0][0] and ask - bids[0][0] <= 0.10 * ask):
            continue
        if not 5.0 <= ask <= 20.0:
            continue
        if sum(q for _, q in asks) < LOT:
            continue
        need, value = LOT, 0.0
        for price, qty in asks:
            take = min(qty, need)
            value += take * price
            need -= take
            if need == 0:
                break
        average = round(value / LOT, 4)
        if math.floor(round(average * 1.08 / TICK, 6)) * TICK < average:
            continue
        if best is None or distance < best[0]:
            best = (distance, strike, kind)
    return None if best is None else (best[1], best[2])


def measures(day_quotes, key, t_sec):
    rows = day_quotes[key]
    s0, s60, s120 = (first(rows, t_sec + k, t_sec + k + 60) for k in (0, 60, 120))
    return dict(ask0=s0[2], ask60=None if s60 is None else s60[2], ask120=None if s120 is None else s120[2],
                drop60=None if s60 is None else (s0[2] - s60[2]) * LOT, drop120=None if s120 is None else (s0[2] - s120[2]) * LOT)


def boot(rows, days, seed=6501, resamples=10_000):
    total = np.array([sum(r[1] for r in rows if r[0] == d) for d in days], float)
    count = np.array([sum(r[0] == d for r in rows) for d in days], float)
    rng = np.random.default_rng(seed)
    pick_days = rng.integers(0, len(days), size=(resamples, len(days)))
    n = count[pick_days].sum(axis=1)
    keep = n > 0
    return total[pick_days].sum(axis=1)[keep] / n[keep]


def check(results, conn, export, days, files=None):
    problems, compared = [], 0

    def same(label, mine, theirs, tolerance=1e-6):
        nonlocal compared
        compared += 1
        if (mine is None) != (theirs is None) or (mine is not None and abs(mine - theirs) > tolerance if isinstance(mine, (int, float)) else mine != theirs):
            problems.append(dict(what=label, rebuilt=mine, study=theirs))

    claimed = defaultdict(list)
    for kind in ("bursts", "cues", "base"):
        for r in results[kind]:
            claimed[(kind, r["day"])].append(r)
    base_values, burst_rows, measured_checked, base_seen = defaultdict(list), [], 0, 0
    for day in days:
        ix, fu = bars(conn, day)
        day_quotes, lots = quotes(next((Path(export) / "quotes" / day).glob("*.jsonl.gz")), day)
        if files is not None:
            same(f"{day} file sha256", sha256(next((Path(export) / "quotes" / day).glob("*.jsonl.gz")).read_bytes()).hexdigest(), files[day]["sha256"])
        mine = bursts_of(ix, fu)
        theirs = [(r["t"], r["side"]) for r in claimed[("bursts", day)]]
        same(f"{day} burst list", [list(x) for x in mine], [list(x) for x in theirs])
        same(f"{day} base minutes", sorted({r["t"] for r in claimed[("base", day)]}), draws(day))
        events = [("bursts", t, 1 if side == "CALL" else -1) for t, side in mine] + [("base", t, d) for t in draws(day) for d in (1, -1)]
        study = {(kind, r["t"], r["side"]): r for kind in ("bursts", "base") for r in claimed[(kind, day)]}
        for kind, t, direction in events:
            side = "CALL" if direction > 0 else "PUT"
            claimed_row = study.get((kind, t, side))
            if claimed_row is None:
                problems.append(dict(what=f"{day} {kind} {t} {side} missing in the study"))
                continue
            spot, atr = spot_atr(ix, t)
            key = pick(day_quotes, direction, spot, atr, t, t * 60)
            same(f"{day} {kind} {t} {side} picked", key is not None, claimed_row["picked"])
            if key is None or not claimed_row["picked"]:
                continue
            same(f"{day} {kind} {t} {side} strike", key[0], claimed_row["strike"])
            same(f"{day} {kind} {t} {side} type", key[1], claimed_row["type"])
            same(f"{day} {kind} {t} {side} lot", lots[key], claimed_row["lot"])
            m = measures(day_quotes, key, t * 60)
            base_seen += kind == "base"
            full = kind == "bursts" or (base_seen - 1) % 12 == 0                 # every burst and every twelfth draw (50 of the 600)
            if full:
                measured_checked += kind == "base"
                for name in ("ask0", "ask60", "ask120", "drop60", "drop120"):
                    same(f"{day} {kind} {t} {side} {name}", m[name], claimed_row[name])
            else:
                same(f"{day} {kind} {t} {side} drop60", m["drop60"], claimed_row["drop60"])
            if kind == "base" and m["drop60"] is not None:
                base_values[(day, side)].append(m["drop60"])
            if kind == "bursts":
                burst_rows.append((day, side, m["drop60"]))
    means = {k: float(np.mean(v)) for k, v in base_values.items() if v}
    excess = [(d, dp - means[(d, s)]) for d, s, dp in burst_rows if dp is not None and (d, s) in means]
    verdict = results["verdict"]
    same("measured bursts", len(excess), verdict["measured_bursts"])
    same("underpowered", len(excess) < 30 or len({d for d, _ in excess}) < 6, verdict["outcome"] == "UNDERPOWERED")
    if excess:
        e = float(np.mean([x for _, x in excess]))
        same("E (naive mean of the excess)", e, verdict["E"] if verdict["E"] is not None else verdict["E_naive"])
        if verdict["E"] is not None:
            resampled = boot(excess, list(days))
            same("bootstrap p", float((resampled <= 0).mean()), verdict["p"], 1e-9)
            same("bootstrap se", float(resampled.std(ddof=1)), verdict["se"], 1e-9)
            same("outcome", "ASK_DIP" if e >= 23.60 and (resampled <= 0).mean() < .05 else "SMALL_ASK_DIP" if (resampled <= 0).mean() < .05 else "NO_ASK_DIP",
                 verdict["outcome"])
    return dict(compared=compared, mismatches=len(problems), problems=problems[:50], base_measures_fully_checked=measured_checked, days=len(list(days)))


def main(argv):
    results = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    conn = sqlite3.connect(Path(argv[2]).resolve().as_uri() + "?mode=ro", uri=True)
    conn.execute("PRAGMA query_only=1")
    out = check(results, conn, argv[3], DAYS, results.get("day_files"))
    Path(argv[1]).write_bytes((json.dumps(out, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    print("compared", out["compared"], "mismatches", out["mismatches"])


if __name__ == "__main__":
    main(sys.argv[1:])
