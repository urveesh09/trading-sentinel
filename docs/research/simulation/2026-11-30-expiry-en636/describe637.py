"""Post-gate description of EN637's miss (description only: the frozen model is not refitted, nothing is reopened).

    python -B describe637.py <out.json>

For each gate clock: z by year, the share of dates outside the 90% band and on which side, the three worst dates,
and what the typical miss means in index points and in rupees for one lot of an at-the-money option.
"""
from pathlib import Path
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data636 as D  # noqa: E402
import est636 as E  # noqa: E402


def main(out):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    model = E.Model(**json.loads((HERE / "fit636.json").read_text(encoding="utf-8"))["model"])
    days = [D.load_day(d) for d in D.kept() if d[:4] in ("2025", "2026")]
    lots = {d.date: D.session(d.date).lot_units for d in days}
    res = {}
    for t in E.CLOCKS_GATE:
        z, miss = [], []
        for d in days:
            m, sd = model.mean_sd(d.state(t))
            z.append((d.official - m) / sd)
            miss.append(d.official - m)
        z, miss = np.array(z), np.array(miss)
        by_year = {}
        for y in ("2025", "2026"):
            sel = np.array([d.date.startswith(y) for d in days])
            by_year[y] = dict(n=int(sel.sum()), mean_z=round(float(z[sel].mean()), 3), sd_z=round(float(z[sel].std(ddof=1)), 3),
                              mean_miss_points=round(float(miss[sel].mean()), 2))
        order = np.argsort(-abs(z))[:3]
        res[f"15:{t:02d}"] = dict(
            mean_miss_points=round(float(miss.mean()), 2), rms_miss_points=round(float(np.sqrt((miss ** 2).mean())), 2),
            outside_90pct_band=int((abs(z) > 1.645).sum()), above_band=int((z > 1.645).sum()), below_band=int((z < -1.645).sum()),
            by_year=by_year,
            worst_dates=[dict(date=days[i].date, z=round(float(z[i]), 2), miss_points=round(float(miss[i]), 2)) for i in order],
            rms_miss_in_rupees_for_one_atm_lot_at_half_delta=round(float(np.sqrt((miss ** 2).mean()) * 0.5 * np.mean(list(lots.values()))), 0))
    out.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print({k: (v["mean_miss_points"], v["rms_miss_points"], v["outside_90pct_band"]) for k, v in res.items()})


if __name__ == "__main__":
    main(sys.argv[1])
