"""Exposed diagnostics in index points (after the run): SENSEX volatility scaling is unusable.

    python -B points617.py <new.json>

The thin SENSEX futures give a trailing sigma near zero on some cues, so the
sigma-scaled SENSEX figures in exposed617.json are dominated by a few cues. This
restates both indices from the stored cue records as 8-minute index points,
date means first. Description only; nothing is selected and nothing rescored.
"""
import sys

import numpy as np

from common615 import HERE, date_means, tstat
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new


def points(records, measure):
    by_day = {}
    for r in records:
        if r[measure] is not None:
            by_day.setdefault(r["day"], []).append(r[measure]["points"])
    means = date_means(by_day)
    years = {}
    for day, value in means.items():
        years.setdefault(day[:4], []).append(value)
    values = list(means.values())
    return dict(cues=sum(map(len, by_day.values())), dates=len(values), mean_points=float(np.mean(values)),
                t=tstat(values), by_year={y: dict(dates=len(v), mean_points=float(np.mean(v)), t=tstat(v))
                                          for y, v in sorted(years.items())},
                share_of_cues_positive=float(np.mean([p > 0 for v in by_day.values() for p in v])))


def main(target):
    source = read(HERE / "exposed617.json")
    out = dict(source_sha256=digest(HERE / "exposed617.json"), indices={})
    for index, part in source["indices"].items():
        sigma = {n: [r["noise"] for r in rule["records"]] for n, rule in part["rules"].items()}
        out["indices"][index] = dict(
            rules={n: {m: points(rule["records"], m) for m in ("index", "index_skip", "primary")}
                   for n, rule in part["rules"].items()},
            trailing_sigma_points={n: dict(percentile_1=float(np.percentile(v, 1)), median=float(np.median(v)),
                                           cues_below_1_point=int(sum(x < 1 for x in v))) for n, v in sigma.items()})
    write_new(HERE / target, out)
    for index, part in out["indices"].items():
        for name, rows in part["rules"].items():
            for m, row in rows.items():
                print(index, name, m, round(row["mean_points"], 2), "t", round(row["t"], 2),
                      {y: round(v["mean_points"], 2) for y, v in row["by_year"].items()},
                      "share+", round(row["share_of_cues_positive"], 3))


if __name__ == "__main__":
    main(sys.argv[1])
