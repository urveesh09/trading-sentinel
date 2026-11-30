"""Pre-build checks of the plan's data facts (run 1). Reads rows of approved exposed dates only.

1. index minute bars are stamped at their start: every date has 375 bars 09:15..15:29, and the
   daily high / low / open equal the max high / min low / first open of those bars;
2. the stored `kind='daily'` close is the settlement value S. Deep in-the-money options (at least
   4 strikes in the money, last traded close in 15:25-15:29) must sit within 5 index points of S-K
   (call) or K-S (put). Reported two ways:
     as_written  - the plan: every deep option inside 5 points, else the date fails (run 1 of this
                   script, `verify636-run1-plan-as-written.json`);
     amended     - AMENDMENT A1: the date fails when MORE THAN HALF of its (at least 3) deep options
                   are outside 5 points. One or two stale prints are listed and the date is kept.
3. a daily close equal to the 15:29 bar's close to the paisa is a last tick, not the official close;
   the post-15:30 index rows (when stored) and the deep options are reported beside it.
Usage: python -B -I verify636.py <out.json>
"""
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common636 as C  # noqa: E402

TOL, DEEP_STEPS = 5.0, 4


def main(out):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    days = C.nifty_roster()
    rows = {}
    with sqlite3.connect(C.HISTORY.resolve().as_uri() + "?mode=ro", uri=True, timeout=5) as db:
        for day in days:
            idx = db.execute(
                "SELECT datetime, open, high, low, close FROM candles WHERE kind='index' AND underlying='NIFTY' "
                "AND expiry='' AND strike=0 AND opt='' AND interval='1minute' AND datetime BETWEEN ? AND ? "
                "ORDER BY datetime", (day + " 09:15:00", day + " 15:29:59")).fetchall()
            post = db.execute(
                "SELECT datetime, close FROM candles WHERE kind='index' AND underlying='NIFTY' "
                "AND expiry='' AND strike=0 AND opt='' AND interval='1minute' AND datetime BETWEEN ? AND ? "
                "ORDER BY datetime", (day + " 15:30:00", day + " 23:59:59")).fetchall()
            daily = db.execute(
                "SELECT open, high, low, close FROM candles WHERE kind='daily' AND underlying='NIFTY' "
                "AND interval='1day' AND substr(datetime,1,10)=?", (day,)).fetchall()
            if len(daily) != 1:
                rows[day] = dict(status="NO_UNIQUE_DAILY", daily_rows=len(daily))
                continue
            do, dh, dl, S = daily[0]
            row = dict(index_rows=len(idx), first=idx[0][0][11:16], last=idx[-1][0][11:16],
                       daily_open_minus_first_open=round(do - idx[0][1], 4),
                       daily_high_minus_max_high=round(dh - max(r[2] for r in idx), 4),
                       daily_low_minus_min_low=round(dl - min(r[3] for r in idx), 4),
                       settlement=S, close_1529=idx[-1][4],
                       daily_equals_1529_close=abs(S - idx[-1][4]) < 1e-9,
                       post_close_rows=len(post), final_post_close_row=post[-1][1] if post else None,
                       final_post_row_equals_daily=bool(post) and abs(post[-1][1] - S) < 1e-9)
            last = {}
            q = ("SELECT strike, opt, datetime, close FROM candles WHERE kind='option' AND underlying='NIFTY' "
                 "AND expiry=? AND interval='1minute' AND volume>0 AND datetime BETWEEN ? AND ? "
                 "ORDER BY strike, opt, datetime")
            for strike, opt, stamp, close in db.execute(q, (day, day + " 15:25:00", day + " 15:29:59")):
                last[(strike, opt)] = (stamp[11:16], close)
            margin = DEEP_STEPS * C.STEP["NIFTY"]
            deep = []
            for (strike, opt), (stamp, close) in sorted(last.items()):
                intrinsic = S - strike if opt == "CE" else strike - S
                if intrinsic >= margin:
                    deep.append(dict(strike=strike, opt=opt, at=stamp, close=close, diff=round(close - intrinsic, 2)))
            outside = sum(abs(x["diff"]) > TOL for x in deep)
            row.update(deep_checked=len(deep), deep_outside=outside,
                       worst_abs_diff=max((abs(x["diff"]) for x in deep), default=None),
                       as_written="NO_DEEP_OPTION" if not deep else "PASS" if not outside else "FAIL",
                       amended=("NO_DEEP_OPTION" if len(deep) < 3 else
                                "FAIL" if outside * 2 > len(deep) else "PASS"),
                       deep=deep)
            rows[day] = row
    ok = {d: r for d, r in rows.items() if "amended" in r}
    summary = dict(
        dates=len(rows),
        bars_0915_1529=sorted({r["index_rows"] for r in ok.values()}),
        daily_high_equals_max_high=sum(r["daily_high_minus_max_high"] == 0 for r in ok.values()),
        daily_low_equals_min_low=sum(r["daily_low_minus_min_low"] == 0 for r in ok.values()),
        daily_open_equals_first_open=sum(r["daily_open_minus_first_open"] == 0 for r in ok.values()),
        as_written={s: sum(r["as_written"] == s for r in ok.values()) for s in ("PASS", "FAIL", "NO_DEEP_OPTION")},
        amended={s: sum(r["amended"] == s for r in ok.values()) for s in ("PASS", "FAIL", "NO_DEEP_OPTION")},
        daily_equals_1529_close=sum(r["daily_equals_1529_close"] for r in ok.values()),
        final_post_row_equals_daily=sum(r["final_post_row_equals_daily"] for r in ok.values()),
        amended_fail_dates=sorted(d for d, r in ok.items() if r["amended"] == "FAIL"),
        kept_with_stale_prints=sorted(d for d, r in ok.items()
                                      if r["as_written"] == "FAIL" and r["amended"] == "PASS"))
    out.write_text(json.dumps(dict(tolerance=TOL, deep_steps=DEEP_STEPS, summary=summary, per_date=rows),
                              indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main(sys.argv[1])
