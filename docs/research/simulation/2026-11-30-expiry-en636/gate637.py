"""EN637 gate on the evaluation dates (NIFTY 2025-26) with the frozen fit, plus the plan's descriptions.

    python -B gate637.py <out.json>

The gate is the primary TIME estimator only. FUT_VWAP (the known part weighted by the front future's minute
volume) is a reported-only contrast: it is refitted on the same fit dates and shown beside, never used to open
or close anything.
"""
from pathlib import Path
import json
import sqlite3
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common636 as C  # noqa: E402
import data636 as D  # noqa: E402
import est636 as E  # noqa: E402


class FutDay(E.Day):
    """Same index bars; the known part is weighted by the front future's volume in each minute."""

    def __init__(self, date, bars, official, weights):
        super().__init__(date, bars, official)
        self.w = weights

    def _mean(self, js):
        w = [self.w.get(E.OPEN + j, 0.0) for j in js]
        total = sum(w)
        if total <= 0:
            return sum(self.p(E.OPEN + j) for j in js) / len(js)
        return sum(wi * self.p(E.OPEN + j) for wi, j in zip(w, js)) / total

    def a_full(self):
        return self._mean(range(30))

    def state(self, t):
        st = super().state(t)
        st["A"] = self._mean(range(t))
        return st


def future_weights(db, date):
    expiries = [r[0] for r in db.execute(
        "SELECT DISTINCT expiry FROM candles WHERE kind='future' AND underlying='NIFTY' AND interval='1minute' "
        "AND substr(datetime,1,10)=? AND expiry>=? ORDER BY expiry", (date, date))]
    if not expiries:
        return None
    w = {}
    for stamp, vol in db.execute(
            "SELECT datetime, volume FROM candles WHERE kind='future' AND underlying='NIFTY' AND expiry=? "
            "AND interval='1minute' AND substr(datetime,1,10)=? AND datetime BETWEEN ? AND ?",
            (expiries[0], date, date + " 15:00:00", date + " 15:29:59")):
        w[int(stamp[11:13]) * 60 + int(stamp[14:16])] = float(vol or 0)
    return w


def describe(model, days):
    last_gap = np.array([abs(d.official - d.close(E.OPEN + 29)) for d in days])
    flips = []
    for d in days:
        i = d.close(E.OPEN + 24)                       # the live index at the 15:25 decision
        k = round(i / 50) * 50
        flips.append((i - k) * (d.official - k) < 0)
    sd = {f"15:{t:02d}": round(float(np.mean([model.mean_sd(d.state(t))[1] for d in days])), 3) for t in range(15, 29)}
    return dict(abs_settlement_minus_last_bar_close=dict(
        median=round(float(np.median(last_gap)), 2), p90=round(float(np.percentile(last_gap, 90)), 2),
        max=round(float(last_gap.max()), 2), mean=round(float(last_gap.mean()), 2)),
        strike_flip_share_at_1525=dict(share=round(float(np.mean(flips)), 3), dates=int(sum(flips)), of=len(flips)),
        mean_sd_by_clock=sd)


def main(out):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    fit = json.loads((HERE / "fit636.json").read_text(encoding="utf-8"))
    model = E.Model(**fit["model"])
    kept = D.kept()
    ev = [D.load_day(d) for d in kept if d[:4] in ("2025", "2026")]
    result = dict(model=fit["model"], evaluation_dates=len(ev), gate=E.gate(model, ev), description=describe(model, ev))
    # reported-only contrast
    with sqlite3.connect(C.HISTORY.resolve().as_uri() + "?mode=ro", uri=True, timeout=5) as db:
        weights = {d: future_weights(db, d) for d in kept}
    fit_days = [FutDay(d, D.load_day(d).bars, D.load_day(d).official, weights[d]) for d in kept
                if d.startswith("2024") and weights[d]]
    eval_days = [FutDay(d, D.load_day(d).bars, D.load_day(d).official, weights[d]) for d in kept
                 if d[:4] in ("2025", "2026") and weights[d]]
    alt, _ = E.fit(fit_days)
    result["fut_vwap_report_only"] = dict(fit_dates=len(fit_days), evaluation_dates=len(eval_days),
                                          model=alt.as_dict() | dict(floors="as fitted"), gate=E.gate(alt, eval_days))
    out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    g = result["gate"]
    print("EN637 gate", "PASS" if g["pass_"] else "FAIL",
          {k: (round(v["mean_z"], 3), round(v["sd_z"], 3), round(v["cover90"], 3)) for k, v in g["clocks"].items()})


if __name__ == "__main__":
    main(sys.argv[1])
