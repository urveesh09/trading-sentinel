"""EN642: who guesses the official closing value better at 15:15-15:28, the option market or us? (description only)

    python -B en642.py <out.json>

Rule frozen in EN642.md before any figure. No trading rule, no money figure, no engine run, no download.

Clock t (15, 20, 25, 28) is a decision at 15:t:00. It sees the minute bars that started before 15:t.
  index I_t : close of the index bar that started 15:(t-1)                (same as EN637)
  market    : K + C - P at the 50-point strike nearest I_t (ties to the lower strike); each leg's price is the
              close of its latest stored bar among the two bars that started 15:(t-2) and 15:(t-1). A stored bar
              exists only for a minute with trades, so "no bar in those two minutes" = "did not trade": skip the clock.
  market3   : median of K + C - P over the 3 strikes nearest I_t that qualify; needs at least 2 to qualify.
  market1   : like market, but both legs must have traded in the last minute (15:(t-1)) only (reported only).
  frozen    : the EN637 model's mean m_t with the fit of fit636.json (no refit).
  blend     : w A_t + (1 - w) I_t with w = t/30 (the same model with beta = 0).
miss = official value - estimate, in index points. Dates: the 56 kept NIFTY 2025-26 expiries.
"""
from pathlib import Path
import json
import sqlite3
import sys
from contextlib import closing
from math import sqrt

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data636 as D  # noqa: E402
import est636 as E  # noqa: E402

CLOCKS = (15, 20, 25, 28)
DECISION_CLOCKS = (20, 25)
STEP = 50
WINDOW = 2                  # minutes: a leg must have traded in the last two minutes
MIN_DATES = 30              # the decision needs at least this many common dates at both decision clocks
LEAD_POINTS = 1.0
BOOT = dict(resamples=10000, seed=642001)
ESTIMATORS = ("market", "market3", "market1", "frozen", "blend")


def strikes_near(index, count):
    """The `count` strikes of the 50-point grid nearest `index`, nearest first, ties to the lower strike."""
    base = int(index // STEP) * STEP
    grid = [base + STEP * j for j in range(-count - 1, count + 3)]
    return sorted(grid, key=lambda k: (abs(k - index), k))[:count]


def last_close(prices, last_minute, window):
    """Close of the latest bar among the `window` bars ending at minute `last_minute`, or None."""
    for m in range(last_minute, last_minute - window, -1):
        if m in prices:
            return prices[m]
    return None


def parity(book, strike, last_minute, window):
    """K + C - P from the two legs, or None when either leg has no bar in the window."""
    c = last_close(book.get((strike, "CE"), {}), last_minute, window)
    p = last_close(book.get((strike, "PE"), {}), last_minute, window)
    return None if c is None or p is None else strike + c - p


def market_estimates(book, index, t):
    """{'market','market3','market1'} for the decision at 15:t; values are index points or None.

    book = {(strike, 'CE'|'PE'): {start minute of day: close}}, index = I_t."""
    last = E.OPEN + t - 1
    near = strikes_near(index, 3)
    values = [v for v in (parity(book, k, last, WINDOW) for k in near) if v is not None]
    return dict(
        market=parity(book, near[0], last, WINDOW),
        market3=float(np.median(values)) if len(values) >= 2 else None,
        market1=parity(book, near[0], last, 1),
        strike=near[0], qualifying=len(values))


def blend_mean(st):
    w = st["t"] / 30
    return w * st["A"] + (1 - w) * st["I"]


def load_book(date):
    """The expiring options' minute closes from the date's sealed snapshot: {(strike, right): {minute: close}}."""
    spec = D.session(date)
    book = {}
    with closing(sqlite3.connect(spec.database.path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        for strike, right, stamp, close in db.execute(
                "SELECT strike, opt, datetime, close FROM candles WHERE kind='option' AND underlying='NIFTY' "
                "AND interval='1minute' AND expiry=? AND substr(datetime,1,10)=? AND datetime BETWEEN ? AND ?",
                (date, date, date + " 14:55:00", date + " 15:29:59")):
            book.setdefault((int(round(strike)), right), {})[int(stamp[11:13]) * 60 + int(stamp[14:16])] = float(close)
    return book


def rows_for(model, days, books):
    """One row per date and clock with the official value and every estimate (None where unavailable)."""
    out = []
    for d in days:
        for t in CLOCKS:
            st = d.state(t)
            m, _ = model.mean_sd(st)
            est = market_estimates(books[d.date], st["I"], t)
            out.append(dict(date=d.date, year=d.date[:4], clock=t, official=d.official, index=st["I"], strike=est["strike"],
                            qualifying=est["qualifying"], market=est["market"], market3=est["market3"], market1=est["market1"],
                            frozen=m, blend=blend_mean(st)))
    return out


def misses(rows, clock, name, only=None):
    """Signed misses (official - estimate) for the rows of a clock where the estimator exists (and `only` dates)."""
    return {r["date"]: r["official"] - r[name] for r in rows
            if r["clock"] == clock and r[name] is not None and (only is None or r["date"] in only)}


def summary(values):
    v = np.array(list(values))
    return dict(n=int(len(v)), mean=round(float(v.mean()), 3), rms=round(float(np.sqrt((v ** 2).mean())), 3)) if len(v) \
        else dict(n=0, mean=None, rms=None)


def rms_of(values):
    v = np.array(list(values))
    return float(np.sqrt((v ** 2).mean()))


def decide(rows):
    """The fixed decision on the common dates (market available) at 15:20 and 15:25."""
    rms, common = {}, {}
    for c in DECISION_CLOCKS:
        common[c] = sorted(misses(rows, c, "market"))
        only = set(common[c])
        for name in ("market", "frozen", "blend"):
            rms.setdefault(name, {})[c] = rms_of(misses(rows, c, name, only).values()) if only else None
    if any(len(common[c]) < MIN_DATES for c in DECISION_CLOCKS):
        return dict(verdict="UNCLEAR", reason=f"fewer than {MIN_DATES} common dates at 15:20 or 15:25", rms=rms,
                    common_dates={c: len(v) for c, v in common.items()})
    close = all(rms["market"][c] <= rms[name][c] for c in DECISION_CLOCKS for name in ("frozen", "blend"))
    lead_by = [name for name in ("frozen", "blend")
               if all(rms["market"][c] - rms[name][c] >= LEAD_POINTS for c in DECISION_CLOCKS)]
    verdict = "CLOSE" if close else "LEAD" if lead_by else "UNCLEAR"
    return dict(verdict=verdict, lead_by=lead_by, rms={n: {c: round(v, 3) for c, v in d.items()} for n, d in rms.items()},
                common_dates={c: len(v) for c, v in common.items()})


def bootstrap(rows, name):
    """Description only: date-level 90% range of rms(market) - rms(name) on the common dates."""
    rng = np.random.default_rng(BOOT["seed"])
    out = {}
    for c in DECISION_CLOCKS:
        mk = misses(rows, c, "market")
        other = misses(rows, c, name, set(mk))
        dates = sorted(mk)
        a = np.array([mk[d] for d in dates])
        b = np.array([other[d] for d in dates])
        idx = rng.integers(0, len(dates), size=(BOOT["resamples"], len(dates)))
        diff = np.sqrt((a[idx] ** 2).mean(axis=1)) - np.sqrt((b[idx] ** 2).mean(axis=1))
        out[f"15:{c:02d}"] = dict(point=round(rms_of(a) - rms_of(b), 3), p05=round(float(np.percentile(diff, 5)), 3),
                                  p95=round(float(np.percentile(diff, 95)), 3))
    return out


def report(rows):
    out = dict(per_clock={}, by_year={}, decision=decide(rows), bootstrap_market_minus_ours={})
    for c in CLOCKS:
        common = set(misses(rows, c, "market"))
        key = f"15:{c:02d}"
        out["per_clock"][key] = dict(
            all_dates={n: summary(misses(rows, c, n).values()) for n in ESTIMATORS},
            common_dates_with_market={n: summary(misses(rows, c, n, common).values()) for n in ("market", "frozen", "blend")},
            market_dates=len(common), skipped=len({r["date"] for r in rows if r["clock"] == c}) - len(common),
            skipped_dates=sorted({r["date"] for r in rows if r["clock"] == c} - common))
        for y in ("2025", "2026"):
            ydates = {r["date"] for r in rows if r["clock"] == c and r["year"] == y}
            out["by_year"].setdefault(key, {})[y] = {
                n: summary(v for dd, v in misses(rows, c, n, common & ydates).items())
                for n in ("market", "frozen", "blend")}
    for name in ("frozen", "blend"):
        out["bootstrap_market_minus_ours"][name] = bootstrap(rows, name)
    return out


def main(out_path):
    out_path = Path(out_path)
    if out_path.exists():
        raise FileExistsError(out_path)
    fit = json.loads((HERE / "fit636.json").read_text(encoding="utf-8"))
    model = E.Model(**fit["model"])
    kept = [d for d in D.kept() if d[:4] in ("2025", "2026")]
    days = [D.load_day(d) for d in kept]
    books = {d: load_book(d) for d in kept}
    rows = rows_for(model, days, books)
    result = dict(dates=kept, n_dates=len(kept), clocks=[f"15:{c:02d}" for c in CLOCKS], rows=rows, **report(rows))
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("EN642", result["decision"]["verdict"], result["decision"]["rms"])


if __name__ == "__main__":
    main(sys.argv[1])
