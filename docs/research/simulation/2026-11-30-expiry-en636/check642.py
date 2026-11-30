"""EN642 independent check: rebuild every estimate from the raw history rows with no study, estimator or engine code.

    python -B check642.py <results642.json> <out.json>

Reads only: fit636.json (beta), sessions636.json (kept dates, settlement), the raw history database (read-only) for
the 56 evaluation dates. Re-derives the official value from the stored daily close and compares with the study's rows.
"""
from pathlib import Path
import json
import sqlite3
import sys
from statistics import median

HERE = Path(__file__).resolve().parent
HISTORY = Path.home() / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
WINDOW = 2


def minute(stamp):
    return int(stamp[11:13]) * 60 + int(stamp[14:16])


def nearest(index, count):
    grid = range(int(index) - 400 - int(index) % 50, int(index) + 451, 50)
    return sorted(grid, key=lambda k: (abs(k - index), k))[:count]


def last_trade(bars, last, window):
    seen = [m for m in bars if m <= last]
    if not seen:
        return None
    m = max(seen)
    return bars[m] if last - m < window else None


def main(results, out):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    study = json.loads(Path(results).read_text(encoding="utf-8"))
    beta = json.loads((HERE / "fit636.json").read_text(encoding="utf-8"))["model"]["beta"]
    sess = json.loads((HERE / "sessions636.json").read_text(encoding="utf-8"))["dates"]
    mine, worst, mismatches = {}, 0.0, []
    with sqlite3.connect(HISTORY.resolve().as_uri() + "?mode=ro", uri=True, timeout=5) as db:
        for date in study["dates"]:
            idx = {minute(s): (h, l, c) for s, h, l, c in db.execute(
                "SELECT datetime, high, low, close FROM candles WHERE kind='index' AND underlying='NIFTY' AND expiry='' "
                "AND strike=0 AND opt='' AND interval='1minute' AND datetime BETWEEN ? AND ?",
                (date + " 13:59:00", date + " 15:29:59"))}
            daily = db.execute("SELECT close FROM candles WHERE kind='daily' AND underlying='NIFTY' AND interval='1day' "
                               "AND substr(datetime,1,10)=?", (date,)).fetchall()
            assert len(daily) == 1 and abs(daily[0][0] * 100 - sess[date]["settlement_paise"]) < 0.5, date
            legs = {}
            for strike, right, stamp, close in db.execute(
                    "SELECT strike, opt, datetime, close FROM candles WHERE kind='option' AND underlying='NIFTY' "
                    "AND expiry=? AND interval='1minute' AND substr(datetime,1,10)=?", (date, date)):
                legs.setdefault((round(strike), right), {})[minute(stamp)] = close
            for t in (15, 20, 25, 28):
                last = 900 + t - 1
                known = [sum(idx[900 + j]) / 3 for j in range(t)]
                A, I, w = sum(known) / t, idx[last][2], t / 30
                est = dict(frozen=w * (A + beta) + (1 - w) * I, blend=w * A + (1 - w) * I)

                def value(k, window):
                    c = last_trade(legs.get((k, "CE"), {}), last, window)
                    p = last_trade(legs.get((k, "PE"), {}), last, window)
                    return None if c is None or p is None else k + c - p
                near = nearest(I, 3)
                got = [v for v in (value(k, WINDOW) for k in near) if v is not None]
                est["market"] = value(near[0], WINDOW)
                est["market1"] = value(near[0], 1)
                est["market3"] = median(got) if len(got) >= 2 else None
                mine[(date, t)] = dict(official=daily[0][0], strike=near[0], qualifying=len(got), index=I, **est)
    rows = {(r["date"], r["clock"]): r for r in study["rows"]}
    assert set(rows) == set(mine), "row sets differ"
    for key, r in rows.items():
        m = mine[key]
        for name in ("official", "index", "frozen", "blend", "market", "market3", "market1"):
            a, b = r[name], m[name]
            if (a is None) != (b is None):
                mismatches.append((key, name, a, b))
            elif a is not None:
                worst = max(worst, abs(a - b))
                if abs(a - b) > 1e-6:
                    mismatches.append((key, name, a, b))
        for name in ("strike", "qualifying"):
            if r[name] != m[name]:
                mismatches.append((key, name, r[name], m[name]))
    result = dict(rows_compared=len(rows), mismatches=len(mismatches), first_mismatches=mismatches[:10], worst_abs_difference=worst,
                  note="rebuilt from raw history rows with expiry = the date, nothing imported from the study")
    out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(result)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
