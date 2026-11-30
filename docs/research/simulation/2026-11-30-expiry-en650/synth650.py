"""An invented NIFTY expiry afternoon for EN650's tests: a history database and a quote export in the real layouts, no real date.

Index levels (flat 24000, bars stamped by start minute s, decision T = s + 1):
  s=790 +2, s=791 -2          a 0.8 bp wiggle: never a burst
  s=819 +10  (T=820 13:40)    BURST, call
  s=821 +10  (T=822)          a burst candidate two minutes after the last: dropped by the 3-minute spacing
  s=823 +10  (T=824)          BURST, call
  s=849 -12  (T=850 14:10)    BURST, put
  s=870 +12, 871 -12, ...     alternating +-12 to s=885: the first bar is a BURST, call (T=871); then the signs cancel
                              (T=872: the net sign is wrong, T=873: efficiency 0.33), so no more bursts
  s=890 +10 with the future -5  (T=891): the future disagrees, never a burst
Expected bursts: T = 820 CALL, 824 CALL, 850 PUT, 871 CALL.
"""
from datetime import datetime, timezone
from pathlib import Path
import gzip
import hashlib
import json
import sqlite3

DAY = "2030-01-08"
LOT = 65
BASE = 24000.0
INDEX_DELTAS = {790: 2.0, 791: -2.0, 819: 10.0, 821: 10.0, 823: 10.0, 849: -12.0, 890: 10.0}
for _k, _s in enumerate(range(870, 886)):
    INDEX_DELTAS[_s] = 12.0 if _k % 2 == 0 else -12.0
FUTURE_DELTAS = {890: -5.0}
FUTURE_OFFSET = 30.0
EXPECTED_BURSTS = [(820, "CALL"), (824, "CALL"), (850, "PUT"), (871, "CALL")]
CALLS = {24050: 14.0, 24100: 9.0, 24150: 6.0, 24200: 3.0}
PUTS = {23950: 14.0, 23900: 9.0, 23850: 6.0, 23800: 3.0}
# ask at the snapshot of minute m for one contract, (type, strike) -> {minute: ask}; everything else stays at the default ask
ASK_PATH = {("CE", 24050): {820: 14.0, 821: 13.0, 822: 13.25, 823: 14.0, 824: 14.0, 825: 13.5, 826: 13.5},
            ("PE", 23950): {850: 14.0, 851: 14.0, 852: 13.0}}
LTP_PATH = {("CE", 24050): {821: 12.0}}                    # an LTP that fell further than the ask
SPREAD = 0.5


def index_closes():
    close, out = BASE, {}
    for s in range(12 * 60 + 40, 15 * 60 + 6):
        close += INDEX_DELTAS.get(s, 0.0)
        out[s] = close
    return out


def future_closes():
    close, out = BASE + FUTURE_OFFSET, {}
    for s in range(12 * 60 + 40, 15 * 60 + 6):
        close += FUTURE_DELTAS.get(s, INDEX_DELTAS.get(s, 0.0))
        out[s] = close
    return out


def ohlc(closes):
    prev, out = None, {}
    for s in sorted(closes):
        c = closes[s]
        o = c if prev is None else prev
        out[s] = (o, max(o, c) + 6.0, min(o, c) - 6.0, c)
        prev = c
    return out


def ask_at(kind, strike, minute):
    default = (CALLS if kind == "CE" else PUTS)[strike]
    return ASK_PATH.get((kind, strike), {}).get(minute, default)


def ltp_at(kind, strike, minute):
    return LTP_PATH.get((kind, strike), {}).get(minute, round(ask_at(kind, strike, minute) - 0.2, 2))


def option_open(kind, strike, minute):
    """D2 option bar open: the ask path's value less a quarter (so a bar's open is not the ask)."""
    return round(ask_at(kind, strike, minute) - 0.25, 2)


def build_db(path, day=DAY):
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE candles (kind TEXT, underlying TEXT, expiry TEXT, strike REAL, opt TEXT, interval TEXT, datetime TEXT, "
                 "open REAL, high REAL, low REAL, close REAL, volume REAL, oi REAL)")
    rows = []
    stamp = lambda s: f"{day} {s // 60:02d}:{s % 60:02d}:00"
    for kind, closes, expiry in (("index", index_closes(), None), ("future", future_closes(), "2030-01-29")):
        for s, (o, h, l, c) in ohlc(closes).items():
            rows.append((kind, "NIFTY", expiry, None, None, "1minute", stamp(s), o, h, l, c, 100.0, None))
    rows.append(("future", "NIFTY", "2030-02-26", None, None, "1minute", stamp(13 * 60), 1.0, 1.0, 1.0, 1.0, 1.0, None))      # a later future: never the front
    for kind, table in (("CE", CALLS), ("PE", PUTS)):
        for strike in table:
            for s in range(12 * 60 + 40, 15 * 60 + 6):
                o = option_open(kind, strike, s)
                rows.append(("option", "NIFTY", day, float(strike), kind, "1minute", stamp(s), o, o + 1, o - 1, o, 10.0, 1000.0))
    conn.executemany("INSERT INTO candles VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    conn.commit()
    conn.close()
    return Path(path)


def levels(price, side):
    step = -0.05 if side == "bid" else 0.05
    return [dict(price=round(price + k * step, 2), quantity=650 - 50 * k, orders=3) for k in range(5)]


def record(day, kind, strike, sec, ask, bid, ltp, state="USABLE", crossed=False, locked=False, underlying="NIFTY", expiry=None,
           instrument_type=None, buy=None, sell=None):
    stamp = f"{day}T{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}+05:30"
    return dict(source="KITE", mode="KITE_WEBSOCKET", provider_timestamp_raw=stamp,
                contract=dict(exchange="NFO", underlying=underlying, tradingsymbol=f"{underlying}{day}{strike}{kind}", instrument_token="1",
                              expiry=expiry or day, strike=float(strike), instrument_type=instrument_type or kind, lot_size=LOT, tick_size=0.05),
                ltp=ltp, depth_state=state, crossed_depth=crossed, locked_depth=locked,
                buy_depth=buy if buy is not None else levels(bid, "bid"), sell_depth=sell if sell is not None else levels(ask, "ask"))


def day_records(day=DAY, extras=True):
    out = []
    contracts = [("CE", k) for k in CALLS] + [("PE", k) for k in PUTS]
    for i, (kind, strike) in enumerate(contracts):
        offset = 20 + 3 * i                                                       # seconds into the minute: 20 .. 41
        for m in range(13 * 60, 15 * 60 + 5):
            ask = ask_at(kind, strike, m)
            out.append(record(day, kind, strike, m * 60 + offset, ask, ask - SPREAD, ltp_at(kind, strike, m)))
    if extras:
        a = ask_at("CE", 24050, 820)
        out += [
            record(day, "CE", 24050, 820 * 60 + 5, a, a + 1, a, crossed=True, state="CROSSED"),                        # crossed: skipped
            record(day, "CE", 24050, 820 * 60 + 6, a, a, a, locked=True, state="LOCKED"),                              # locked: skipped
            record(day, "CE", 24050, 820 * 60 + 7, a, a - SPREAD, a, state="MISSING_OR_UNUSABLE", sell=[]),            # no asks: skipped
            record(day, "CE", 24050, 12 * 3600 + 59 * 60 + 59, 99.0, 98.0, 99.0),                                      # before 13:00: never used
            record(day, "CE", 24050, 15 * 3600 + 5 * 60 + 1, 99.0, 98.0, 99.0),                                        # after 15:05:00: never used
            record(day, "CE", 24050, 820 * 60 + 50, 99.0, 98.0, 99.0, expiry="2030-01-15"),                            # another expiry: ignored
            record(day, "CE", 24050, 820 * 60 + 51, 99.0, 98.0, 99.0, underlying="BANKNIFTY"),                          # another index: ignored
            record(day, "FUT", 0, 820 * 60 + 52, 99.0, 98.0, 99.0, expiry="2030-01-29", instrument_type="FUT"),         # the future: ignored
            record("2030-01-07", "CE", 24050, 820 * 60 + 53, 99.0, 98.0, 99.0, expiry=day),                             # provider time on another day
            record(day, "CE", 24050, 820 * 60 + 58, 5.0, 4.5, 5.0),                                                    # a later snapshot in the same window: the first is kept
        ]
    return out


def build_export(root, day=DAY, extras=True, records=None):
    """<root>/quotes/<day>/quotes-x.jsonl.gz (the real layout); returns (export folder, SHA-256 of the day file)."""
    folder = Path(root) / "quotes" / day
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "quotes-synthetic.jsonl.gz"
    lines = "".join(json.dumps(r, sort_keys=True) + "\n" for r in (records if records is not None else day_records(day, extras)))
    with gzip.open(path, "wb") as g:
        g.write(lines.encode("utf-8"))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    (Path(root) / "manifest.json").write_text(json.dumps(dict(exported_at_utc=datetime.now(timezone.utc).isoformat(),
                                                              files_sha256={f"quotes/{day}/{path.name}": digest})), encoding="utf-8")
    return Path(root), digest
