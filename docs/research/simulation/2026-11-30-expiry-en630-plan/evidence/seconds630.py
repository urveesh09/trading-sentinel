"""EN630-EN635 planning evidence: one-second coverage on the 139 exposed expiry
afternoons (76 NIFTY, 63 SENSEX; the EN618 counts roster), 13:00-15:00.
Row and contract counts only; no price, volume or OI value is read. Sealed dates
are never queried (only the exposed roster is). Read-only SQLite URI.

Run: python seconds630.py <out.json>
"""
import json
import pathlib
import sqlite3
import sys
from collections import Counter

HOME = pathlib.Path.home()
DB = HOME / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
SIM = pathlib.Path(__file__).resolve().parents[2]
ROSTER = SIM / "2026-11-30-expiry-en618" / "counts618.json"


def bucket(k):
    return "0" if k == 0 else "2-3" if k <= 3 else "4-9" if k < 10 else "10-19" if k < 20 else "20+"


def main(out):
    roster = json.loads(ROSTER.read_text(encoding="utf-8"))["cues"]
    c = sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)
    res = {}
    for index, days in roster.items():
        rows, opt_b, idx = [], Counter(), Counter()
        for d in sorted(days):
            k = c.execute("SELECT count(DISTINCT strike||opt) FROM candles WHERE kind='option' AND underlying=? "
                          "AND expiry=? AND interval='1second' AND datetime BETWEEN ? AND ?",
                          (index, d, d + " 13:00:00", d + " 15:00:59")).fetchone()[0]
            ten = c.execute("SELECT count(DISTINCT strike||opt) FROM expiry_ten_second_v2 WHERE underlying=? "
                            "AND expiry=? AND datetime BETWEEN ? AND ?",
                            (index, d, d + " 13:00:00", d + " 15:00:59")).fetchone()[0]
            n = c.execute("SELECT count(*) FROM candles WHERE kind='index' AND underlying=? AND interval='1second' "
                          "AND datetime BETWEEN ? AND ?", (index, d + " 13:00:00", d + " 14:59:59")).fetchone()[0]
            opt_b[bucket(k)] += 1
            idx["full (>=7,000 of 7,200 s)" if n >= 7000 else "partial" if n else "none"] += 1
            rows.append(dict(day=d, option_1s_contracts=k, option_10s_contracts=ten, index_1s_rows=n))
        res[index] = dict(dates=len(days), option_1s_contract_buckets=dict(opt_b), index_1s_1300_1459=dict(idx),
                          dates_with_10s_options=sum(r["option_10s_contracts"] > 0 for r in rows), rows=rows)
    pathlib.Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    for index, v in res.items():
        print(index, v["dates"], v["option_1s_contract_buckets"], v["index_1s_1300_1459"], v["dates_with_10s_options"])


if __name__ == "__main__":
    main(sys.argv[1])
