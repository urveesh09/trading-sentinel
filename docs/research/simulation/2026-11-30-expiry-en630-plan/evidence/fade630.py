"""EN630 planning evidence: the re-cross subset of EN617's SAVED L2 rows on A (2019-20).

Reads only a-results.json (already scored, 2019-20 index/futures direction rows).
No price is read, nothing is opened. A cue is an afternoon re-cross here when an
earlier L2 cue on the same date crossed the same level the other way (13:01-14:59
only; morning crossings are not in the saved rows, so this undercounts EN619's
RECROSS class). Value = the lab's primary outcome (8-minute futures move, side
signed, in trailing-sigma units). Date = unit. Run: python fade630.py <out.json>
"""
import json
import math
import pathlib
import statistics as st
import sys
from collections import defaultdict

SIM = pathlib.Path(__file__).resolve().parents[2]
A = SIM / "2026-11-29-expiry-en615" / "a-results.json"


def summary(by_date):
    ds = [st.mean(v) for v in by_date.values() if v]
    if len(ds) < 2:
        return dict(dates=len(ds))
    m, sd = st.mean(ds), st.stdev(ds)
    yrs = defaultdict(list)
    for d, v in by_date.items():
        if v:
            yrs[d[:4]].append(st.mean(v))
    return dict(dates=len(ds), cues=sum(len(v) for v in by_date.values()), mean=round(m, 4), sd=round(sd, 4),
                t=round(m / sd * math.sqrt(len(ds)), 2),
                by_year={y: dict(dates=len(v), mean=round(st.mean(v), 4)) for y, v in sorted(yrs.items())},
                without_two_largest=round(st.mean(sorted(ds)[:-2]), 4) if len(ds) > 3 else None)


def main(out):
    a = json.loads(A.read_text(encoding="utf-8"))
    rows = a["rules"]["L2"]["records"]
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["day"]].append(r)
    allc, rec, first = defaultdict(list), defaultdict(list), defaultdict(list)
    for day, rs in by_day.items():
        rs.sort(key=lambda r: r["clock"])
        for k, r in enumerate(rs):
            v = r["primary"]["value"]
            if v is None or not math.isfinite(v):
                continue
            allc[day].append(v)
            earlier = rs[:k]
            if any(e["level"] == r["level"] and e["side"] == -r["side"] for e in earlier):
                rec[day].append(v)
            else:
                first[day].append(v)
    res = dict(source=str(A.name), rule="L2 (EN617 rolling lattice, index-only, futures basis check)",
               all_L2=summary(allc), afternoon_recross=summary(rec), not_recross=summary(first),
               note="Sign: a negative mean means the index moved against the crossing, i.e. a fade would gain.")
    pathlib.Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
