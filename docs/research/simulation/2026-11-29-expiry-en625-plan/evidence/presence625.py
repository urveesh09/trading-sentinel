"""EN625-EN629 planning evidence: row counts and presence only.

No price column is selected. The one value read is futures `volume` on the 63
already-exposed SENSEX dates (staleness count) and whether option `oi` is above
zero on five already-exposed dates. The request-12 older SENSEX panel is counted
by rows and contracts only. Read-only SQLite URI. Run from any directory:

    python presence625.py <out.json>
"""
import json
import pathlib
import sqlite3
import sys

HOME = pathlib.Path.home()
DB = HOME / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
SIM = pathlib.Path(__file__).resolve().parents[2]
REQ12 = HOME / "sentinel-operations/breeze-history-20261029/data/request12-20261119/manifest.json"


def connect():
    return sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)


def older_sensex(c):
    exps = [r[0] for r in c.execute(
        "SELECT DISTINCT expiry FROM candles WHERE kind='option' AND underlying='SENSEX' "
        "AND expiry BETWEEN '2024-05-01' AND '2025-07-28' ORDER BY expiry")]
    out = {}
    for e in exps:
        same = c.execute(
            "SELECT interval, count(*), count(DISTINCT strike||opt) FROM candles WHERE kind='option' "
            "AND underlying='SENSEX' AND expiry=? AND datetime BETWEEN ? AND ? GROUP BY interval",
            (e, e + " 12:00:00", e + " 15:30:59")).fetchall()
        idx = c.execute(
            "SELECT count(*) FROM candles WHERE kind='index' AND underlying='SENSEX' AND interval='1minute' "
            "AND datetime BETWEEN ? AND ?", (e + " 12:00:00", e + " 15:29:59")).fetchone()[0]
        front = c.execute(
            "SELECT min(expiry) FROM candles WHERE kind='future' AND underlying='SENSEX' AND expiry>=? "
            "AND interval='1minute' AND datetime BETWEEN ? AND ?",
            (e, e + " 12:00:00", e + " 15:29:59")).fetchone()[0]
        frows = c.execute(
            "SELECT count(*) FROM candles WHERE kind='future' AND underlying='SENSEX' AND expiry=? "
            "AND interval='1minute' AND datetime BETWEEN ? AND ?",
            (front, e + " 12:00:00", e + " 15:29:59")).fetchone()[0] if front else 0
        out[e] = {
            "option_1minute_rows_1200_1530": next((n for i, n, k in same if i == "1minute"), 0),
            "option_1minute_contracts": next((k for i, n, k in same if i == "1minute"), 0),
            "option_1second_contracts": next((k for i, n, k in same if i == "1second"), 0),
            "index_1minute_rows_1200_1529_of_210": idx,
            "front_future": front,
            "front_future_rows_1200_1529_of_210": frows,
        }
    return out


def request12_b():
    m = json.loads(REQ12.read_text(encoding="utf-8"))
    days = sorted({j["start"][:10] for j in m["jobs"] if j["priority"] == "B"})
    return {"jobs": sum(1 for j in m["jobs"] if j["priority"] == "B"), "dates": days,
            "exposure_note": m.get("exposure")}


def nifty_2019_22(c):
    exps = [r[0] for r in c.execute(
        "SELECT DISTINCT expiry FROM candles WHERE kind='option' AND underlying='NIFTY' "
        "AND expiry BETWEEN '2019-01-01' AND '2022-12-31' ORDER BY expiry")]
    same_day = 0
    days_before = []
    for e in exps:
        n = c.execute(
            "SELECT count(*) FROM candles WHERE kind='option' AND underlying='NIFTY' AND expiry=? "
            "AND datetime BETWEEN ? AND ?", (e, e + " 00:00:00", e + " 23:59:59")).fetchone()[0]
        same_day += n > 0
        days_before.append(c.execute(
            "SELECT count(DISTINCT substr(datetime,1,10)) FROM candles WHERE kind='option' "
            "AND underlying='NIFTY' AND expiry=?", (e,)).fetchone()[0])
    return {"expiries_with_option_rows": len(exps), "expiries_with_expiry_day_option_rows": same_day,
            "trading_days_with_rows_per_expiry_min_max": [min(days_before), max(days_before)]}


def sensex_futures_staleness(c):
    days = sorted(json.loads((SIM / "2026-11-27-expiry-en476/economics-coverage43.json")
                             .read_text(encoding="utf-8"))["days"]["SENSEX"])
    slots = rows = zero = 0
    for d in days:
        fe = c.execute(
            "SELECT min(expiry) FROM candles WHERE kind='future' AND underlying='SENSEX' AND expiry>=? "
            "AND datetime BETWEEN ? AND ?", (d, d + " 13:00:00", d + " 14:59:59")).fetchone()[0]
        r, z = c.execute(
            "SELECT count(*), sum(CASE WHEN volume<=0 THEN 1 ELSE 0 END) FROM candles WHERE kind='future' "
            "AND underlying='SENSEX' AND expiry=? AND interval='1minute' AND datetime BETWEEN ? AND ?",
            (fe, d + " 13:00:00", d + " 14:59:59")).fetchone()
        slots += 120
        rows += r
        zero += z or 0
    return {"dates": len(days), "minute_slots_1300_1459": slots, "rows": rows,
            "zero_volume_rows": zero, "stale_share": round((slots - rows + zero) / slots, 4)}


def oi_presence(c):
    out = {}
    for u, e in [("NIFTY", "2025-06-26"), ("NIFTY", "2026-03-10"), ("NIFTY", "2026-10-27"),
                 ("SENSEX", "2026-03-05"), ("SENSEX", "2025-03-18")]:
        r = c.execute(
            "SELECT count(*), sum(CASE WHEN oi>0 THEN 1 ELSE 0 END) FROM candles WHERE kind='option' "
            "AND underlying=? AND expiry=? AND interval='1minute'", (u, e)).fetchone()
        out[f"{u} {e}"] = {"rows": r[0], "oi_above_zero": r[1]}
    return out


def main(path):
    with connect() as c:
        result = {
            "note": "counts and presence only; no price column selected",
            "older_sensex": older_sensex(c),
            "request12_priority_B": request12_b(),
            "nifty_2019_22_options": nifty_2019_22(c),
            "sensex_exposed_futures_staleness": sensex_futures_staleness(c),
            "option_oi_presence": oi_presence(c),
        }
    pathlib.Path(path).write_text(json.dumps(result, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
