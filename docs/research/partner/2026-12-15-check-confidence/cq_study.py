"""CQ01 study (read-only): first-passage times on NIFTY's front future, with the runtime definitions (5-min bars,
Wilder ATR 14 over the contract's own bars, EMA 21/50 of 5-min closes). Decision at each 5-min bar close
09:45-15:00; the window is the next 60 minutes or to 15:29, whichever is first. For levels L ATR up and down, the
first 1-minute bar reaching it (high >= px + L*atr / low <= px - L*atr); 999 when not within the window.
Output: a pickle with per-point features and the T_up/T_dn arrays."""
import sqlite3
import sys

import numpy as np
import pandas as pd

DB = "file:C:/Users/Urveesh/sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite?mode=ro"
LEVELS = np.array([0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0])
NONE = 999


def run(name):
    c = sqlite3.connect(DB, uri=True)
    m = pd.read_sql("select expiry, datetime, open, high, low, close from candles where kind='future' and "
                    f"underlying='{name}' and interval='1minute' order by expiry, datetime", c,
                    parse_dates=["datetime"])
    m["expiry"] = pd.to_datetime(m["expiry"]).dt.date
    m = m[(m.datetime.dt.time >= pd.Timestamp("09:15").time()) & (m.datetime.dt.time <= pd.Timestamp("15:29").time())]
    exps = sorted(m.expiry.unique())
    feats, tup, tdn = [], [], []
    for exp, g in m.groupby("expiry"):
        g = g.drop_duplicates("datetime").set_index("datetime")
        b5 = g.resample("5min", label="left", closed="left").agg(
            {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        prev = b5.close.shift(1)
        tr = pd.concat([b5.high - b5.low, (b5.high - prev).abs(), (b5.low - prev).abs()], axis=1).max(axis=1)
        b5["atr"] = tr.ewm(alpha=1 / 14, adjust=False).mean()
        b5["ema_f"] = b5.close.ewm(span=21, adjust=False).mean()
        b5["ema_s"] = b5.close.ewm(span=50, adjust=False).mean()
        b5["run15"] = b5.close - b5.low.rolling(3).min()        # rise over the last 15 min (calls' view)
        b5["drop15"] = b5.high.rolling(3).max() - b5.close
        b5["n"] = np.arange(len(b5))
        b5["day"] = b5.index.date
        prior = [e for e in exps if e < exp]
        lo_day = prior[-1] if prior else None
        for day, gd in b5.groupby("day"):
            if (lo_day is not None and day <= lo_day) or day > exp:
                continue
            mins = g.loc[str(day)]
            if len(gd) < 60 or len(mins) < 300:
                continue
            opening = gd.between_time("09:15", "09:44")
            or_lo, or_hi = opening.low.min(), opening.high.max()
            hi_all, lo_all, idx = mins.high.values, mins.low.values, mins.index
            for ts, r in gd.between_time("09:45", "15:00").iterrows():
                if r.n < 60:
                    continue
                t0 = ts + pd.Timedelta(minutes=5)
                end = min(t0 + pd.Timedelta(minutes=60), pd.Timestamp.combine(day, pd.Timestamp("15:30").time()))
                sel = (idx >= t0) & (idx < end)
                hi, lo = hi_all[sel], lo_all[sel]
                win = int((end - t0).total_seconds() // 60)
                if len(hi) < 0.9 * win or win < 10:
                    continue
                atr, px = r.atr, r.close
                up = np.maximum.accumulate(hi) - px
                dn = px - np.minimum.accumulate(lo)
                tu = [int(np.argmax(up >= L * atr)) if up[-1] >= L * atr else NONE for L in LEVELS]
                td = [int(np.argmax(dn >= L * atr)) if dn[-1] >= L * atr else NONE for L in LEVELS]
                feats.append((name, day, ts.year, ts.hour * 60 + ts.minute + 5, win, atr, px,
                              1 if r.ema_f > r.ema_s else -1, r.run15 / atr, r.drop15 / atr,
                              (px - or_lo) / atr, (or_hi - px) / atr, day == exp))
                tup.append(tu)
                tdn.append(td)
    f = pd.DataFrame(feats, columns=["name", "day", "year", "tmin", "win", "atr", "px", "ema", "run15", "drop15",
                                     "above_or_lo", "below_or_hi", "fut_expiry"])
    return f, np.array(tup, dtype=np.int16), np.array(tdn, dtype=np.int16)


f, tu, td = run(sys.argv[2] if len(sys.argv) > 2 else "NIFTY")
pd.to_pickle(dict(f=f, tu=tu, td=td, levels=LEVELS), sys.argv[1])
print("points", len(f), "days", f.day.nunique(), f.year.min(), f.year.max())
