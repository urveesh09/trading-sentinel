"""EN630-EN644 planning evidence: paired exit arithmetic from SAVED EN615 rows.

Reads only results615.json (already scored, exposed SENSEX and NIFTY dates). Prices
nothing new, opens no data. For each list and mark, per cue where both the standard
isolated buy and the horizon sale exist: difference = horizon net - standard net
(chosen side). Date sums give the t. Run: python exits630.py <out.json>
"""
import json
import math
import pathlib
import statistics as st
import sys
from collections import defaultdict

SIM = pathlib.Path(__file__).resolve().parents[2]
RES = SIM / "2026-11-29-expiry-en615" / "results615.json"
MARK = {"SENSEX": "20", "NIFTY": "6"}


def tstat(xs):
    if len(xs) < 2:
        return None
    sd = st.stdev(xs)
    return None if sd == 0 else st.mean(xs) / sd * math.sqrt(len(xs))


def main(out):
    d = json.loads(RES.read_text(encoding="utf-8"))
    report = {}
    for name, rows in d["cue_rows"].items():
        index = name.split("|")[1]
        mark = MARK[index]
        res = {}
        for h in ("3m", "8m", "15m", "30m", "1512"):
            by_date = defaultdict(float)
            per_cue = []
            by_year = defaultdict(list)
            for r in rows:
                iso = r.get("isolated", {}).get(mark, {}).get("CHOSEN", {})
                hz = r.get("horizons", {}).get(f"CHOSEN|{mark}", {}).get(h)
                if not iso.get("filled") or hz is None:
                    continue
                diff = (hz["net"] - iso["net"]) / 100.0
                by_date[r["day"]] += diff
                per_cue.append(diff)
            for day, v in by_date.items():
                by_year[day[:4]].append(v)
            ds = list(by_date.values())
            res[h] = dict(cues=len(per_cue), dates=len(ds), total=round(sum(per_cue)),
                          per_cue=round(st.mean(per_cue), 1) if per_cue else None,
                          date_mean=round(st.mean(ds), 1) if ds else None,
                          date_sd=round(st.stdev(ds), 1) if len(ds) > 1 else None,
                          t_dates=round(tstat(ds), 2) if tstat(ds) is not None else None,
                          by_year={y: dict(dates=len(v), total=round(sum(v)), t=round(tstat(v), 2) if tstat(v) else None)
                                   for y, v in sorted(by_year.items())},
                          share_dates_better=round(sum(v > 0 for v in ds) / len(ds), 3) if ds else None,
                          without_best_two_dates=round(sum(sorted(ds)[:-2])) if len(ds) > 2 else None)
        report[name] = dict(mark_ticks=int(mark), horizon_minus_standard=res)
    pathlib.Path(out).write_text(json.dumps(report, indent=1), encoding="utf-8")
    for name, v in report.items():
        for h, x in v["horizon_minus_standard"].items():
            print(name, h, x["cues"], x["dates"], x["total"], x["per_cue"], x["date_sd"], x["t_dates"],
                  x["share_dates_better"], x["without_best_two_dates"], x["by_year"])


if __name__ == "__main__":
    main(sys.argv[1])
