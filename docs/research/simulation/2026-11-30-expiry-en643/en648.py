"""EN648: forward record of E03.2's cue from the TR01 recorder alone (registration code, tested on a synthetic day).

    python -B en648.py day <export_day_folder> <out.json>     # one NIFTY expiry day, after the day is exported
    python -B en648.py judge <out.json> <day.json> [<day.json> ...]   # once, at 20 cues

Rules: EN648.md (registered before any forward date is read). Cues are E03.2's own `signal()` run on one-minute bars built
from the recorder's index and front-future ticks; the contract is E03.2's own `plan()` run on the recorder's depth at the cue;
the asks are the recorder's best asks. Nothing here uses Production, a provider, or any date before 2026-12-08.
"""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
import json
import lzma
import math
import re
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent
sys.path.insert(0, str(REPO / "python-engine"))
sys.path.insert(0, str(HERE))
import common643 as C  # noqa: E402
import expiry_e02 as E  # noqa: E402
import tick_recorder as TR  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
START_DATE = "2026-12-08"
INDEX_TOKEN = TR.INDEX_TOKENS["NIFTY 50"][0]
FIRST_MINUTE, LAST_MINUTE = 13 * 3600, 14 * 3600 + 57 * 60        # decision minutes: 13:00:00 .. 14:57:00 (T)
FLAT = 15 * 3600 + 14 * 60                                          # 15:14, E03.2's flat
CADENCE = 8 * 60                                                    # a cue counts 8 minutes after the previous counted cue
DRAWS, SEED, BOOT_SEED, BOOT = 5, 648, 6481, 10_000
JUDGE_CUES, FEE_RUPEES, ALPHA = 20, 23.60, 0.05
FRESH_SECONDS = 20                                                   # amendment 2: description only, live E03.2's freshness check
TOUCH_TICKS = (5, 10, 20)
BUDGET = 30_000.0                                                    # research wallet; no ticket limit (owner rule)
GAP_BEFORE, GAP_AFTER = 12 * 60, 30 * 60


# ----------------------------------------------------------------------------- reading a day
def check_day_name(name):
    """A recorder day folder is named YYYY-MM-DD and is on or after the registration start; anything else is refused."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(name)) or str(name) < START_DATE:
        raise ValueError(f"EN648 reads only day folders named YYYY-MM-DD from {START_DATE}: {name!r}")
    date.fromisoformat(name)
    return name


def seconds_of_day(recv_ns):
    t = datetime.fromtimestamp(recv_ns / 1e9, IST)
    return t.hour * 3600 + t.minute * 60 + t.second + t.microsecond / 1e6


def read_rows(path, wanted):
    """The chunk's decoded records for the wanted tokens only (TR01's own REC layout and decode_packet)."""
    raw = lzma.decompress(Path(path).read_bytes())
    rows, pos = [], 0
    while pos < len(raw):
        recv_ns, length = TR.REC.unpack_from(raw, pos)
        pos += TR.REC.size
        packet = raw[pos:pos + length]
        pos += length
        if TR.packet_token(packet) in wanted:
            row = TR.decode_packet(packet)
            row["recv_ns"] = recv_ns
            rows.append(row)
    return rows


def load_instruments(folder):
    metas = {}
    for line in (Path(folder) / "instruments.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            m = json.loads(line)
            metas[int(m["token"])] = m
    return metas


def pick_tokens(metas, day):
    """NIFTY 50 index, the nearest NIFTY future on or after the day, and the NIFTY options expiring that day."""
    futures = sorted((m["expiry"], t) for t, m in metas.items() if m["underlying"] == "NIFTY" and m["type"] == "FUT" and m["expiry"] >= day)
    options = {t: m for t, m in metas.items() if m["underlying"] == "NIFTY" and m["type"] in ("CE", "PE") and m["expiry"] == day}
    return INDEX_TOKEN, (futures[0][1] if futures else None), options


def load_day(folder, day):
    folder = Path(folder)
    metas = load_instruments(folder)
    index, future, options = pick_tokens(metas, day)
    if future is None:
        raise ValueError("No NIFTY future in the day's instruments")
    wanted = {index, future, *options} - {None}
    series = {t: [] for t in wanted}
    for chunk in sorted(folder.glob("chunk-*.bin.xz")):
        for row in read_rows(chunk, wanted):
            series[row["token"]].append(row)
    for rows in series.values():
        rows.sort(key=lambda r: r["recv_ns"])
    for t, rows in series.items():
        for r in rows:
            r["sec"] = seconds_of_day(r["recv_ns"])
    return dict(day=day, metas=metas, index=index, future=future, options=options, series=series, events=read_events(folder))


def read_events(folder):
    path = Path(folder) / "events.jsonl"
    out = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                e = json.loads(line)
                at = datetime.fromisoformat(e["at"])
                at = at.astimezone(IST) if at.tzinfo else at
                out.append(dict(event=e["event"], sec=at.hour * 3600 + at.minute * 60 + at.second, code=e.get("code")))
    return out


def down_intervals(events, end_of_day=16 * 3600):
    """Recorder gaps: from each `down` or `disconnected` event to the next `connected` (or the end)."""
    out, start = [], None
    for e in sorted(events, key=lambda x: x["sec"]):
        if e["event"] in ("down", "disconnected", "refused") and start is None:
            start = e["sec"]
        elif e["event"] == "connected" and start is not None:
            out.append((start, e["sec"]))
            start = None
    if start is not None:
        out.append((start, end_of_day))
    return out


def in_gap(gaps, first, last):
    return any(a < last and b > first for a, b in gaps)


# ----------------------------------------------------------------------------- bars and cues
def minute_bars(rows, first_minute, last_minute):
    """{start second: (open, high, low, close, ticks)} for completed minutes [start, start+60), by receipt time.

    Bar rule: open = first tick of the minute, high and low over its ticks, close = last tick before the minute ends; a minute
    without a tick carries the previous close flat with ticks = 0. Receipt time is the clock the system knew the price by.
    """
    bars, prev, i = {}, None, 0
    ticks = [(r["sec"], r["ltp"]) for r in rows if r.get("ltp") and r["ltp"] > 0]
    for start in range(first_minute, last_minute + 1, 60):
        px = []
        while i < len(ticks) and ticks[i][0] < start + 60:
            if ticks[i][0] >= start:
                px.append(ticks[i][1])
            else:
                prev = ticks[i][1]
            i += 1
        if px:
            bars[start] = (px[0], max(px), min(px), px[-1], len(px))
            prev = px[-1]
        elif prev is not None:
            bars[start] = (prev, prev, prev, prev, 0)
    return bars


def bar_dicts(index_bars, future_bars, end):
    """The twelve completed minutes ending at `end` (seconds of day) as E03.2's signal() expects, or None."""
    out = []
    for start in range(end - 12 * 60, end, 60):
        if start not in index_bars or start not in future_bars:
            return None
        s, f = index_bars[start], future_bars[start]
        stamp = datetime(2000, 1, 1) + timedelta(seconds=start + 60)
        out.append(dict(end=stamp.isoformat(), s=list(s[:4]), f=list(f[:4])))
    return out


def reading_basics(bars):
    """spot and ATR exactly as signal() computes them (used for the random-minute baseline only)."""
    closes = [x["s"][3] for x in bars]
    tr = [max(x["s"][1] - x["s"][2], abs(x["s"][1] - prev), abs(x["s"][2] - prev)) for x, prev in zip(bars[-11:-1], closes[-12:-2])]
    return closes[-1], sum(tr) / 10.0


def find_cues(index_bars, future_bars):
    """Every minute T whose last twelve bars make E03.2's signal(), then the book-like cadence (8 minutes apart)."""
    cues, last_counted = [], None
    for end in range(FIRST_MINUTE, LAST_MINUTE + 1, 60):
        bars = bar_dicts(index_bars, future_bars, end)
        if bars is None:
            continue
        reading = E.signal(bars)
        if reading is None:
            continue
        no_index_tick = any(index_bars[s][4] == 0 for s in range(end - 12 * 60, end, 60))
        cue = dict(clock=end, reading=reading, bars=bars, no_index_tick=no_index_tick)
        cue["counted"] = last_counted is None or end - last_counted >= CADENCE
        if cue["counted"]:
            last_counted = end
        cues.append(cue)
    return cues


# ----------------------------------------------------------------------------- the contract and the asks
def last_at(rows, clock):
    """The last packet received at or before `clock` (seconds of day), or None."""
    lo, hi = 0, len(rows)
    while lo < hi:
        mid = (lo + hi) // 2
        if rows[mid]["sec"] <= clock:
            lo = mid + 1
        else:
            hi = mid
    return rows[lo - 1] if lo else None


def best_ask(row):
    asks = [a["price"] for a in row.get("asks", []) if a["qty"] > 0 and a["price"] > 0]
    return min(asks) if asks else None


def legs_at(day, clock):
    out = {}
    for token, meta in day["options"].items():
        row = last_at(day["series"][token], clock)
        if row is None or "bids" not in row:
            continue
        out[meta["tradingsymbol"]] = dict(
            b=[[l["price"], l["qty"]] for l in row["bids"] if l["qty"] > 0 and l["price"] > 0],
            a=[[l["price"], l["qty"]] for l in row["asks"] if l["qty"] > 0 and l["price"] > 0],
            ltp=row["ltp"], ts=None)
    return out


def book_of(day):
    contracts = {m["tradingsymbol"]: SimpleNamespace(name=m["underlying"], expiry=date.fromisoformat(m["expiry"]), lot_size=int(m["lot_size"]),
                                                     instrument_type=m["type"], strike=float(m["strike"]))
                 for m in day["options"].values()}
    return SimpleNamespace(by_symbol=contracts)


def pick_contract(day, reading, clock, diagnostics=None):
    """E03.2's own plan() on the recorder's depth at the cue; the book at T is the last packet (the recorder keeps every change)."""
    now = datetime.combine(date.fromisoformat(day["day"]), datetime.min.time(), tzinfo=IST) + timedelta(seconds=clock)
    legs = {k: dict(v, ts=now.isoformat()) for k, v in legs_at(day, clock).items()}
    plan = E.plan(reading, legs, book_of(day), now, BUDGET, BUDGET, E.E032, "NIFTY", diagnostics=diagnostics)
    return None if plan is None else plan["symbol"]


def measure(day, symbol, direction, clock):
    """Asks at the cue, +60 s and +120 s, touches within 60 s, and the index after the cue. Rupees; lot from the recorder."""
    token = next(t for t, m in day["options"].items() if m["tradingsymbol"] == symbol)
    meta, rows = day["options"][token], day["series"][token]
    book0 = last_at(rows, clock)
    ask0 = best_ask(book0 or {})
    book_age = None if book0 is None else clock - book0["sec"]           # amendment 2: age of the picked book at T (description only)
    a60, a120 = (best_ask(last_at(rows, clock + s) or {}) for s in (60, 120))
    tick, lot = float(meta["tick_size"]), int(meta["lot_size"])
    window = [best_ask(r) for r in rows if clock < r["sec"] <= clock + 60]
    window = [a for a in window if a is not None]
    idx = day["series"][day["index"]]
    px = lambda s: (lambda r: None if r is None else r["ltp"])(last_at(idx, s))
    i1 = px(clock + 60)
    def move(h):
        end = px(min(clock + 60 + h, FLAT))
        return None if i1 is None or end is None else direction * (end - i1) / i1 * 1e4
    out = dict(symbol=symbol, lot=lot, ask0=ask0, ask60=a60, ask120=a120,
               drop60_rupees_per_lot=None if ask0 is None or a60 is None else (ask0 - a60) * lot,
               drop120_rupees_per_lot=None if ask0 is None or a120 is None else (ask0 - a120) * lot,
               touched={str(k): (None if ask0 is None else bool(window) and min(window) <= ask0 - k * tick + 1e-9) for k in TOUCH_TICKS},
               index_plus_1m=i1, index_plus_8m=px(clock + 480), index_plus_30m=px(clock + 1800),
               c8=move(480), c30=move(1800), book_age_s=book_age)
    return out


# ----------------------------------------------------------------------------- one day
def baseline_clocks(day_str, n=DRAWS):
    rng = np.random.default_rng([SEED, int(day_str.replace("-", ""))])
    clocks = [int(c) for c in rng.choice(np.arange(FIRST_MINUTE, LAST_MINUTE + 1, 60), size=n, replace=False)]
    return clocks, int(rng.choice([-1, 1]))


def process_day(day):
    day_str = day["day"]
    index_bars = minute_bars(day["series"][day["index"]], FIRST_MINUTE - 13 * 60, LAST_MINUTE)
    future_bars = minute_bars(day["series"][day["future"]], FIRST_MINUTE - 13 * 60, LAST_MINUTE)
    gaps = down_intervals(day["events"])
    diagnostics = {}
    cues, excluded = [], Counter()
    for c in find_cues(index_bars, future_bars):
        if not c["counted"]:
            excluded["inside_8_minutes_of_previous_cue"] += 1
            continue
        if c["no_index_tick"]:
            excluded["index_minute_without_tick"] += 1
            continue
        if in_gap(gaps, c["clock"] - GAP_BEFORE, c["clock"] + GAP_AFTER):
            excluded["recorder_gap"] += 1
            continue
        r = c["reading"]
        symbol = pick_contract(day, r, c["clock"], diagnostics)
        row = dict(clock=c["clock"], direction=r.direction, spot=r.spot, atr=r.atr, efficiency=r.efficiency, symbol=symbol)
        if symbol is None:
            excluded["no_eligible_contract"] += 1
            row.update(measured=False)
        else:
            row.update(measure(day, symbol, r.direction, c["clock"]), measured=True)
        cues.append(row)
    clocks, random_side = baseline_clocks(day_str)
    side = cues[0]["direction"] if cues else random_side
    draws = []
    for clock in clocks:
        bars = bar_dicts(index_bars, future_bars, clock)
        if bars is None or in_gap(gaps, clock - GAP_BEFORE, clock + GAP_AFTER):
            draws.append(dict(clock=clock, side=side, measured=False, reason="no_bars_or_gap"))
            continue
        spot, atr = reading_basics(bars)
        reading = E.Reading(side, spot, atr, clock // 60, 0.0)
        symbol = pick_contract(day, reading, clock)
        draws.append(dict(clock=clock, side=side, measured=symbol is not None, **(measure(day, symbol, side, clock) if symbol else dict(reason="no_eligible_contract"))))
    return dict(day=day_str, cues=cues, excluded=dict(excluded), baseline=draws, recorder_gaps=gaps, diagnostics=diagnostics)


# ----------------------------------------------------------------------------- the one judgement
def bootstrap_difference(cue_values, base_values, seed=BOOT_SEED, resamples=BOOT):
    rng = np.random.default_rng(seed)
    c, b = np.asarray(cue_values, float), np.asarray(base_values, float)
    ci = rng.integers(0, len(c), size=(resamples, len(c)))
    bi = rng.integers(0, len(b), size=(resamples, len(b)))
    return c[ci].mean(axis=1) - b[bi].mean(axis=1)


def figures(cues, base):
    """The judgement's own figures for a set of measured cues and baseline draws (used for the amendment 2 description only)."""
    out = dict(cues=len(cues), baseline_draws=len(base))
    if not cues or not base:
        return dict(out, mean_cue_drop60=None, mean_baseline_drop60=None, difference=None, p_one_sided=None)
    values = [c["drop60_rupees_per_lot"] for c in cues]
    other = [b["drop60_rupees_per_lot"] for b in base]
    boot = bootstrap_difference(values, other)
    both = [c for c in cues if c.get("drop120_rupees_per_lot") is not None]
    return dict(out, mean_cue_drop60=float(np.mean(values)), mean_baseline_drop60=float(np.mean(other)),
                difference=float(np.mean(values) - np.mean(other)), p_one_sided=float((boot <= FEE_RUPEES).mean()),
                drop120_mean=float(np.mean([c["drop120_rupees_per_lot"] for c in both])) if both else None,
                touched={k: dict(cues=float(np.mean([bool(c["touched"][k]) for c in cues])),
                                 baseline=float(np.mean([bool(b["touched"][k]) for b in base])))
                         for k in map(str, TOUCH_TICKS)})


def fresh_description(cues, base):
    """Amendment 2: the same figures with picked books older than 20 s at T left out, beside the full set. Never part of the verdict."""
    age = lambda r: r.get("book_age_s")
    fresh_cues = [c for c in cues if age(c) is not None and age(c) <= FRESH_SECONDS]
    fresh_base = [b for b in base if age(b) is not None and age(b) <= FRESH_SECONDS]
    ages = lambda rows: sorted(age(r) for r in rows if age(r) is not None)
    median = lambda v: None if not v else float(np.median(v))
    return dict(note="description only, not part of the verdict", max_age_seconds=FRESH_SECONDS,
                cue_ages=dict(n=len(ages(cues)), median=median(ages(cues)), older_than_max=sum(a > FRESH_SECONDS for a in ages(cues))),
                baseline_ages=dict(n=len(ages(base)), median=median(ages(base)), older_than_max=sum(a > FRESH_SECONDS for a in ages(base))),
                all_books=figures(cues, base), fresh_books_only=figures(fresh_cues, fresh_base))


def judge(day_records):
    """FORWARD_DIP / NO_FORWARD_DIP at the first 20 measured cues in date order; NOT_YET before that."""
    for d in day_records:
        check_day_name(d["day"])
    cues = [dict(c, day=d["day"]) for d in sorted(day_records, key=lambda d: d["day"]) for c in d["cues"]
            if c["measured"] and c.get("drop60_rupees_per_lot") is not None]
    if len(cues) < JUDGE_CUES:
        return dict(verdict="NOT_YET", cues=len(cues), needed=JUDGE_CUES)
    cues = cues[:JUDGE_CUES]
    last_day = cues[-1]["day"]
    base = [b["drop60_rupees_per_lot"] for d in day_records if d["day"] <= last_day for b in d["baseline"]
            if b.get("measured") and b.get("drop60_rupees_per_lot") is not None]
    if not base:
        return dict(verdict="NOT_YET", cues=len(cues), reason="no baseline draws measured")
    measured_base = [b for d in day_records if d["day"] <= last_day for b in d["baseline"]
                     if b.get("measured") and b.get("drop60_rupees_per_lot") is not None]
    values = [c["drop60_rupees_per_lot"] for c in cues]
    diff = float(np.mean(values) - np.mean(base))
    boot = bootstrap_difference(values, base)
    p = float((boot <= FEE_RUPEES).mean())
    verdict = "FORWARD_DIP" if diff >= FEE_RUPEES and p < ALPHA else "NO_FORWARD_DIP"
    both = [c for c in cues if c.get("drop120_rupees_per_lot") is not None]
    c8 = [c["c8"] for c in cues if c.get("c8") is not None]
    c30 = [c["c30"] for c in cues if c.get("c30") is not None]
    return dict(verdict=verdict, cues=len(cues), baseline_draws=len(base), mean_cue_drop60=float(np.mean(values)),
                mean_baseline_drop60=float(np.mean(base)), difference=diff, p_one_sided=p, threshold=FEE_RUPEES,
                bootstrap=dict(resamples=BOOT, seed=BOOT_SEED, lower_5pct=float(np.percentile(boot, 5))),
                drop120=dict(n=len(both), mean=float(np.mean([c["drop120_rupees_per_lot"] for c in both])) if both else None),
                touched={k: dict(cues=float(np.mean([bool(c["touched"][k]) for c in cues])),
                                 baseline=float(np.mean([bool(b["touched"][k]) for b in measured_base])) if measured_base else None)
                         for k in map(str, TOUCH_TICKS)},
                c8=dict(n=len(c8), mean=float(np.mean(c8)) if c8 else None), c30=dict(n=len(c30), mean=float(np.mean(c30)) if c30 else None),
                last_day=last_day, amendment2_book_age=fresh_description(cues, measured_base))


def main(argv):
    if argv[0] == "day":
        folder = Path(argv[1])
        day = check_day_name(folder.name)
        record = process_day(load_day(folder, day))
        C.write_json(argv[2], record)
        print(day, "cues", len(record["cues"]), "measured", sum(c["measured"] for c in record["cues"]), "excluded", record["excluded"])
    elif argv[0] == "judge":
        records = [C.read_json(p) for p in argv[2:]]
        out = judge(records)
        C.write_json(argv[1], out)
        print(out["verdict"], out.get("cues"))
    else:
        raise ValueError(argv[0])


if __name__ == "__main__":
    main(sys.argv[1:])
