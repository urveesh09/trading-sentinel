"""EN650: do real asks fall a minute after an E03.2-style move? (rules: PROPOSAL.md section 4 of the EN650 plan, AMENDMENT.md)

    python -B en650.py recount bursts650.json          # step 1: index and future bars only, no quote record is opened
    python -B en650.py parity cue_parity650.json       # step 2: E03.2's signal() on the same bars against EN584's frozen clocks
    python -B en650.py score results650.json           # step 5, only after freeze650.json is committed: reads D1 and D2 options

Everything runs on the ten NIFTY expiry afternoons the owner named in sentence S650 and nothing else. The contract is E03.2's own
`plan()` and the signal is E03.2's own `signal()` (imported, never copied).
"""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import ast
import gzip
import json
import math
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent
SIM = HERE.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "python-engine"))
sys.path.insert(0, str(SIM / "2026-11-30-expiry-en643"))
import common643 as C  # noqa: E402
import en648 as X  # noqa: E402
import expiry_e02 as E  # noqa: E402
from docs.research.simulation.expiry_replay import protection  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
PLAN = SIM / "2026-11-30-expiry-en650-plan"
EVIDENCE = PLAN / "evidence" / "evidence650.json"
ECON43 = SIM / "2026-11-27-expiry-en476" / "economics43.py"
EXPORT_ROOT = (Path.home() / "sentinel-operations/fno-forward-panel-20261028/docs/research/fno/2026-10-28-forward-panel/_local/exports")
EXPORT_NAME = "20261130T103004Z"

DAYS = ("2026-09-15", "2026-09-22", "2026-09-29", "2026-10-06", "2026-10-13",
        "2026-10-19", "2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17")
BURST = dict(min_move_bp=3.0, min_efficiency=0.4, bars=12, spacing_min=3)
FIRST_T, LAST_T = 13 * 60, 14 * 60 + 57                 # decision minutes of the day, 13:00 .. 14:57
SIGNAL_LAST_T = 14 * 60 + 59                            # signal() itself allows 13:00 .. 14:59 (the parity scan)
DRAWS_PER_DAY, SEED = 30, 650
BOOT, BOOT_SEED = 10_000, 6501
THRESHOLD, ALPHA = 23.60, 0.05                          # one order's brokerage with GST, rupees a lot
MIN_BURSTS, MIN_DAYS = 30, 6
TICK = 0.05
TOUCH_TICKS = (5, 10, 20)
BUDGET = 30_000.0                                       # research wallet, no ticket limit
WINDOW = (13 * 3600, 15 * 3600 + 5 * 60)                # provider seconds of day the quote read may use
FRESH_LIMIT = 20                                        # seconds, only for the description of how old a book is


# ----------------------------------------------------------------------------- guards
def refuse_sealed(days):
    for day in days:
        if protection.protected("NIFTY", day):
            raise SystemExit(f"{day} is sealed; EN650 must not read it")


@lru_cache(maxsize=1)
def lot_rule():
    """economics43.lot_for and nifty_lot, run from their own source text (the module's imports would open other studies' data)."""
    parsed = ast.parse(ECON43.read_text(encoding="utf-8"))
    keep = [n for n in parsed.body if isinstance(n, ast.FunctionDef) and n.name in ("nifty_lot", "lot_for")]
    assert {n.name for n in keep} == {"nifty_lot", "lot_for"}
    scope = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(ECON43), "exec"), scope)
    return scope["lot_for"]


def lot_check(day, lot_size):
    """The contract's lot must equal economics43.lot_for; it is None after 2026-10-27 (outside its verified range), then E03.2's own 65."""
    expected = lot_rule()("NIFTY", day)
    if expected is None:
        expected = E.UNDERLYINGS["NIFTY"]["lot"]
        source = "e032_underlyings"
    else:
        source = "economics43.lot_for"
    if int(lot_size) != int(expected):
        raise ValueError(f"lot {lot_size} differs from {source} {expected} on {day}")
    return source


# ----------------------------------------------------------------------------- D2: index and future bars
def read_bars(conn, day):
    """({minute of day: (o, h, l, c)} for the NIFTY index, the same for the front future), bars stamped by start, 12:40 .. 15:05."""
    lo, hi = day + " 12:40", day + " 15:05:59"
    ix = {}
    for hm, o, h, l, c in conn.execute("SELECT substr(datetime,12,5), open, high, low, close FROM candles WHERE kind='index' AND underlying='NIFTY' "
                                       "AND interval='1minute' AND datetime BETWEEN ? AND ?", (lo, hi)):
        if None not in (o, h, l, c):
            ix[int(hm[:2]) * 60 + int(hm[3:])] = (o, h, l, c)
    expiry = conn.execute("SELECT MIN(expiry) FROM candles WHERE kind='future' AND underlying='NIFTY' AND interval='1minute' "
                          "AND expiry>=? AND datetime LIKE ?", (day, day + "%")).fetchone()[0]
    fu = {}
    for hm, o, h, l, c in conn.execute("SELECT substr(datetime,12,5), open, high, low, close FROM candles WHERE kind='future' AND underlying='NIFTY' "
                                       "AND interval='1minute' AND expiry=? AND datetime BETWEEN ? AND ?", (expiry, lo, hi)):
        if None not in (o, h, l, c):
            fu[int(hm[:2]) * 60 + int(hm[3:])] = (o, h, l, c)
    return ix, fu


def bar_dicts(day, ix, fu, t_min):
    """The twelve completed bars that end at T (minute of day) as signal() expects them, or None when a minute is missing."""
    out = []
    for s in range(t_min - 12, t_min):
        if s not in ix or s not in fu:
            return None
        end = s + 1
        out.append(dict(end=f"{day}T{end // 60:02d}:{end % 60:02d}:00", s=list(ix[s]), f=list(fu[s])))
    return out


def find_bursts(ix, fu):
    """BURST rule (PROPOSAL 4.2). T is the end of the last completed bar, so the last bar is the one stamped T-1 minute."""
    out, last = [], None
    for t in range(FIRST_T, LAST_T + 1):
        s = t - 1
        closes = [ix[s - BURST["bars"] + k][3] if (s - BURST["bars"] + k) in ix else None for k in range(BURST["bars"] + 1)]
        if None in closes or s not in fu or s - 1 not in fu:
            continue
        moves = [1e4 * math.log(closes[k + 1] / closes[k]) for k in range(BURST["bars"])]
        m, net, total = moves[-1], sum(moves), sum(abs(x) for x in moves)
        if m == 0 or abs(m) < BURST["min_move_bp"] or total == 0:
            continue
        d = 1 if m > 0 else -1
        if net * d <= 0 or abs(net) / total < BURST["min_efficiency"] or (fu[s][3] - fu[s - 1][3]) * d <= 0:
            continue
        if last is not None and t - last < BURST["spacing_min"]:
            continue
        last = t
        out.append(dict(t=t, side="CALL" if d > 0 else "PUT", direction=d, efficiency=abs(net) / total, last_move_bp=m))
    return out


def find_cues(day, ix, fu):
    """CUE set: every minute at which E03.2's own signal() passes on the twelve bars ending at T (the call EN584's clocks come from)."""
    out = []
    for t in range(FIRST_T, SIGNAL_LAST_T + 1):
        bars = bar_dicts(day, ix, fu, t)
        reading = E.signal(bars) if bars else None
        if reading is not None:
            out.append(dict(t=t, side="CALL" if reading.direction > 0 else "PUT", direction=reading.direction, efficiency=reading.efficiency))
    return out


def base_minutes(day):
    """30 distinct decision minutes T from 13:00 to 14:57 (default_rng([650, yyyymmdd]), choice without replacement, sorted)."""
    rng = np.random.default_rng([SEED, int(day.replace("-", ""))])
    return sorted(int(m) for m in rng.choice(np.arange(FIRST_T, LAST_T + 1), size=DRAWS_PER_DAY, replace=False))


# ----------------------------------------------------------------------------- D1: the quote export
def locate_export(root=EXPORT_ROOT, name=EXPORT_NAME, evidence=None):
    """The planned export, or a newer one only when each day file has the SHA-256 in evidence650.json; otherwise stop."""
    evidence = evidence or C.read_json(EVIDENCE)
    want = {d: evidence["per_day"][d]["archive"]["sha256"] for d in DAYS}
    candidates = [Path(root) / name] + sorted((p for p in Path(root).glob("*") if p.is_dir() and p.name > name), reverse=True)
    for folder in candidates:
        if not folder.is_dir():
            continue
        try:
            if all(sha256(next((folder / "quotes" / d).glob("*.jsonl.gz")).read_bytes()).hexdigest() == want[d] for d in DAYS):
                return folder
        except (StopIteration, FileNotFoundError):
            continue
    raise SystemExit("EN650: the export 20261130T103004Z is gone and no newer export has the day files in evidence650.json; stop and report")


def seconds_of(stamp, day):
    """Provider time of a record as seconds of the day, or None when it is not on the day."""
    if not isinstance(stamp, str) or len(stamp) < 19 or stamp[:10] != day:
        return None
    return int(stamp[11:13]) * 3600 + int(stamp[14:16]) * 60 + int(stamp[17:19])


def levels(raw):
    return [[float(x["price"]), int(x["quantity"])] for x in (raw or []) if x and x.get("price") and x.get("quantity")]


def quote_is_usable(r):
    return (r.get("depth_state") == "USABLE" and r.get("buy_depth") and r.get("sell_depth")
            and not r.get("crossed_depth") and not r.get("locked_depth"))


def read_day(path, day):
    """One day file, in place: NIFTY options that expire that day with a usable book and provider time 13:00:00 .. 15:05:00.

    Returns {(strike, type): sorted [(provider second, snapshot dict)]}, {(strike, type): contract} and counts. Nothing is copied out."""
    snaps, meta, counts = defaultdict(list), {}, Counter()
    with gzip.open(path, "rt", encoding="utf-8") as g:
        for order, line in enumerate(g):
            if '"NIFTY"' not in line:
                continue
            r = json.loads(line)
            c = r["contract"]
            if c["underlying"] != "NIFTY" or c["instrument_type"] not in ("CE", "PE") or c["expiry"] != day:
                continue
            sec = seconds_of(r.get("provider_timestamp_raw"), day)
            if sec is None or not WINDOW[0] <= sec <= WINDOW[1]:
                counts["outside_window_or_day"] += 1
                continue
            if not quote_is_usable(r):
                counts["unusable_" + str(r.get("depth_state"))] += 1
                continue
            bids, asks = levels(r["buy_depth"]), levels(r["sell_depth"])
            if not bids or not asks:
                counts["unusable_levels"] += 1
                continue
            if bids[0][0] != max(p for p, _ in bids) or asks[0][0] != min(p for p, _ in asks):
                counts["depth_not_best_first"] += 1
            key = (float(c["strike"]), c["instrument_type"])
            meta[key] = dict(tradingsymbol=c["tradingsymbol"], lot_size=int(c["lot_size"]), tick_size=float(c["tick_size"]),
                             strike=float(c["strike"]), instrument_type=c["instrument_type"], expiry=c["expiry"])
            snaps[key].append((sec, order, dict(sec=sec, bid=max(p for p, _ in bids), ask=min(p for p, _ in asks), bids=bids, asks=asks, ltp=float(r.get("ltp") or 0.0))))
            counts["usable"] += 1
    for key in snaps:
        snaps[key] = [(sec, snap) for sec, _, snap in sorted(snaps[key], key=lambda x: (x[0], x[1]))]
    return dict(snaps=dict(snaps), meta=meta, counts=dict(counts))


def first_in(rows, lo, hi):
    """The first usable snapshot whose provider second is in [lo, hi); never the snapshot's own minute label, never carried forward."""
    for sec, snap in rows:
        if lo <= sec < hi:
            return snap
        if sec >= hi:
            break
    return None


# ----------------------------------------------------------------------------- contract pick and measures
def book_of(meta):
    return SimpleNamespace(by_symbol={m["tradingsymbol"]: SimpleNamespace(name="NIFTY", expiry=date.fromisoformat(m["expiry"]), lot_size=m["lot_size"],
                                                                          instrument_type=m["instrument_type"], strike=m["strike"]) for m in meta.values()})


def pick(day, data, reading, t_sec, diagnostics=None):
    """E03.2's own plan() on the first usable book of each expiring option in [T, T+60). Every book is stamped at T (fresh by
    construction, as in EN648), because plan() refuses a quote stamped after its decision time. Returns the (strike, type) key."""
    now = datetime.combine(date.fromisoformat(day), datetime.min.time(), tzinfo=IST) + timedelta(seconds=t_sec)
    legs, names = {}, {}
    for key, rows in data["snaps"].items():
        snap = first_in(rows, t_sec, t_sec + 60)
        if snap is not None:
            symbol = data["meta"][key]["tradingsymbol"]
            legs[symbol], names[symbol] = dict(b=snap["bids"], a=snap["asks"], ltp=snap["ltp"], ts=now.isoformat()), key
    plan = E.plan(reading, legs, book_of(data["meta"]), now, BUDGET, BUDGET, E.E032, "NIFTY", diagnostics=diagnostics)
    return None if plan is None else names[plan["symbol"]]


def reading_for(day, ix, fu, t_min, direction):
    """spot and ATR exactly as signal() computes them (EN648's helper); the efficiency is not used by plan()."""
    bars = bar_dicts(day, ix, fu, t_min)
    if bars is None:
        return None
    spot, atr = X.reading_basics(bars)
    return E.Reading(direction, spot, atr, t_min, 0.0)


def measure(data, key, t_sec, bar_opens=None):
    """Asks at the first snapshot in [T, T+60), [T+60, T+120), [T+120, T+180) on the picked contract; rupees a lot."""
    rows, meta = data["snaps"][key], data["meta"][key]
    s0, s60, s120 = (first_in(rows, t_sec + k, t_sec + k + 60) for k in (0, 60, 120))
    lot = meta["lot_size"]
    out = dict(symbol=meta["tradingsymbol"], strike=key[0], type=key[1], lot=lot, snapshot_seconds=[None if s is None else s["sec"] - t_sec for s in (s0, s60, s120)],
               ask0=s0["ask"], bid0=s0["bid"], ltp0=s0["ltp"] or None, ask60=None if s60 is None else s60["ask"], ask120=None if s120 is None else s120["ask"])
    out["drop60"] = None if s60 is None else round((s0["ask"] - s60["ask"]) * lot, 6)
    out["drop120"] = None if s120 is None else round((s0["ask"] - s120["ask"]) * lot, 6)
    spread = s0["ask"] - s0["bid"]
    out["spread0_ticks"] = round(spread / TICK, 6)
    out["pos0"] = round((s0["ltp"] - s0["bid"]) / spread, 6) if spread > 0 and s0["ltp"] else None
    out["pos60"] = None
    out["ltp60"] = None
    if s60 is not None:
        spread60 = s60["ask"] - s60["bid"]
        out["ltp60"] = s60["ltp"] or None
        out["pos60"] = round((s60["ltp"] - s60["bid"]) / spread60, 6) if spread60 > 0 and s60["ltp"] else None
    out["ltp_drop60"] = None if s60 is None or not s0["ltp"] or not s60["ltp"] else round((s0["ltp"] - s60["ltp"]) * lot, 6)
    out["touch"] = {str(k): None if s60 is None else bool(s60["ask"] <= s0["ask"] - k * TICK + 1e-9) for k in TOUCH_TICKS}
    out["touch_mid"] = None if s60 is None else bool(s60["ask"] <= (s0["bid"] + s0["ask"]) / 2 + 1e-9)
    if bar_opens is not None:
        a, b = bar_opens.get(t_sec // 60), bar_opens.get(t_sec // 60 + 1)
        out["bar_drop60"] = None if a is None or b is None else round((a - b) * lot, 6)
    return out


def bar_opens_for(conn, day, key):
    """D2 opens of one expiring option, {minute of day: open} (bars stamped by start). Read only after the freeze."""
    strike, kind = key
    rows = conn.execute("SELECT substr(datetime,12,5), open FROM candles WHERE kind='option' AND underlying='NIFTY' AND expiry=? AND strike=? AND opt=? "
                        "AND interval='1minute' AND datetime BETWEEN ? AND ?", (day, strike, kind, day + " 12:40", day + " 15:05:59")).fetchall()
    return {int(hm[:2]) * 60 + int(hm[3:]): o for hm, o in rows if o is not None}


def evaluate(day, data, conn, ix, fu, t_min, direction, with_bars=True):
    """One event or draw: the reading, E03.2's pick and the measures; unpicked when plan() finds nothing."""
    reading = reading_for(day, ix, fu, t_min, direction)
    row = dict(day=day, t=t_min, side="CALL" if direction > 0 else "PUT")
    if reading is None:
        return dict(row, picked=False, reason="no_bars")
    diagnostics = {}
    key = pick(day, data, reading, t_min * 60, diagnostics)
    if key is None:
        return dict(row, picked=False, reason="no_eligible_contract", diagnostics=diagnostics)
    lot_check(day, data["meta"][key]["lot_size"])
    opens = bar_opens_for(conn, day, key) if with_bars and conn is not None else None
    return dict(row, picked=True, **measure(data, key, t_min * 60, opens))


# ----------------------------------------------------------------------------- the verdict
def excess_rows(bursts, base):
    """excess_i = drop60_i minus the mean BASE drop60 of the same day and the same side (never pooled)."""
    means = {k: float(np.mean(v)) for k, v in base.items() if v}
    rows = []
    for b in bursts:
        if b.get("drop60") is None or (b["day"], b["side"]) not in means:
            continue
        rows.append(dict(b, base_mean=means[(b["day"], b["side"])], excess=b["drop60"] - means[(b["day"], b["side"])]))
    return rows


def bootstrap(rows, days, seed=BOOT_SEED, resamples=BOOT):
    """Day-cluster bootstrap of the mean excess: each resample draws the days with replacement and takes each drawn day's bursts."""
    total = np.array([sum(r["excess"] for r in rows if r["day"] == d) for d in days])
    count = np.array([sum(r["day"] == d for r in rows) for d in days])
    rng = np.random.default_rng(seed)
    draw = rng.integers(0, len(days), size=(resamples, len(days)))
    n = count[draw].sum(axis=1)
    ok = n > 0
    return total[draw].sum(axis=1)[ok] / n[ok], int((~ok).sum())


def gate(bursts, base, days):
    """ASK_DIP / SMALL_ASK_DIP / NO_ASK_DIP / UNDERPOWERED (PROPOSAL 4.5). bursts: dicts with day, side, drop60; base: {(day, side): [drop60]}."""
    rows = excess_rows(bursts, base)
    have_days = sorted({r["day"] for r in rows})
    out = dict(measured_bursts=len(rows), days_with_a_burst=len(have_days), threshold=THRESHOLD, resamples=BOOT, seed=BOOT_SEED)
    if len(rows) < MIN_BURSTS or len(have_days) < MIN_DAYS:
        return dict(out, outcome="UNDERPOWERED", reason=f"needs {MIN_BURSTS} bursts on {MIN_DAYS} days", E=None, p=None, se=None,
                    E_naive=float(np.mean([r["excess"] for r in rows])) if rows else None)
    e = float(np.mean([r["excess"] for r in rows]))
    boot, empty = bootstrap(rows, list(days))
    p = float((boot <= 0).mean())
    outcome = "ASK_DIP" if (e >= THRESHOLD and p < ALPHA) else "SMALL_ASK_DIP" if (p < ALPHA and e < THRESHOLD) else "NO_ASK_DIP"
    return dict(out, outcome=outcome, E=e, p=p, se=float(boot.std(ddof=1)), lower_5pct=float(np.percentile(boot, 5)),
                upper_95pct=float(np.percentile(boot, 95)), resamples_without_a_burst=empty)


# ----------------------------------------------------------------------------- description and anatomy (never part of the verdict)
def _mean(v):
    v = [x for x in v if x is not None]
    return float(np.mean(v)) if v else None


def _median(v):
    v = [x for x in v if x is not None]
    return float(np.median(v)) if v else None


def _group(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    return {str(k): dict(n=len(v), mean_drop60=_mean([r["drop60"] for r in v]), mean_excess=_mean([r["excess"] for r in v]),
                         share_excess_at_least_fee=float(np.mean([r["excess"] >= THRESHOLD for r in v])),
                         share_excess_not_positive=float(np.mean([r["excess"] <= 0 for r in v]))) for k, v in sorted(groups.items(), key=lambda kv: str(kv[0]))}


def describe(bursts, cues, base_rows, base, days):
    rows = excess_rows(bursts, base)
    cue_rows = excess_rows(cues, base)
    unpicked = lambda xs: sum(not x["picked"] for x in xs)
    unmeasured = lambda xs: sum(x["picked"] and x.get("drop60") is None for x in xs)
    paired = [r for r in rows if r.get("ltp_drop60") is not None]
    barred = [r for r in rows if r.get("bar_drop60") is not None]
    base_picked = [b for b in base_rows if b["picked"] and b.get("drop60") is not None]
    by_day_total = {d: sum(r["excess"] for r in rows if r["day"] == d) for d in days}
    best_day = max(by_day_total, key=by_day_total.get) if by_day_total else None
    without_best = [r for r in rows if r["day"] != best_day]
    top3 = sorted((r["excess"] for r in rows), reverse=True)[:3]
    return dict(
        counts=dict(bursts=len(bursts), bursts_unpicked=unpicked(bursts), bursts_picked_unmeasured_at_60=unmeasured(bursts), bursts_measured_with_baseline=len(rows),
                    base_draws=len(base_rows), base_unpicked=unpicked(base_rows), base_unmeasured_at_60=unmeasured(base_rows), cues=len(cues), cues_unpicked=unpicked(cues),
                    cues_measured_with_baseline=len(cue_rows)),
        drop120=dict(bursts_mean=_mean([b["drop120"] for b in bursts if b["picked"]]), bursts_median=_median([b["drop120"] for b in bursts if b["picked"]]),
                     base_mean=_mean([b["drop120"] for b in base_picked]), base_median=_median([b["drop120"] for b in base_picked]),
                     bursts_n=sum(b["picked"] and b.get("drop120") is not None for b in bursts)),
        drop60=dict(bursts_median=_median([r["drop60"] for r in rows]), base_median=_median([b["drop60"] for b in base_picked]), base_mean=_mean([b["drop60"] for b in base_picked])),
        by_side=_group(rows, lambda r: r["side"]), by_day=_group(rows, lambda r: r["day"]),
        by_time=_group(rows, lambda r: "13:00-13:29" if r["t"] < 810 else "13:30-13:59" if r["t"] < 840 else "14:00-14:29" if r["t"] < 870 else "14:30-14:57"),
        by_spread=_group(rows, lambda r: "spread 1-2 ticks" if r["spread0_ticks"] <= 2 else "spread 3-4 ticks" if r["spread0_ticks"] <= 4 else "spread over 4 ticks"),
        cue_set=dict(rows=[dict(day=r["day"], t=r["t"], side=r["side"], drop60=r["drop60"], excess=r["excess"], spread0_ticks=r["spread0_ticks"]) for r in cue_rows],
                     mean_excess=_mean([r["excess"] for r in cue_rows])),
        concentration=dict(best_day=best_day, mean_excess_without_best_day=_mean([r["excess"] for r in without_best]), top3_bursts_excess=top3,
                           share_of_total_excess_in_top3=(sum(top3) / sum(r["excess"] for r in rows)) if rows and sum(r["excess"] for r in rows) else None),
        spread=dict(bursts_median_ticks=_median([r["spread0_ticks"] for r in rows]), base_median_ticks=_median([b["spread0_ticks"] for b in base_picked]),
                    engine_cost_ticks_round_trip=2, engine_cost_ticks_each_way=1,
                    half_spread_median_ticks=_median([r["spread0_ticks"] / 2 for r in rows])),
        position_in_spread=dict(bursts_pos0_median=_median([r["pos0"] for r in rows]), bursts_pos60_median=_median([r["pos60"] for r in rows]),
                                base_pos0_median=_median([b["pos0"] for b in base_picked]), base_pos60_median=_median([b["pos60"] for b in base_picked])),
        prints=dict(paired_n=len(paired), ask_drop60_mean=_mean([r["drop60"] for r in paired]), ltp_drop60_mean=_mean([r["ltp_drop60"] for r in paired]),
                    ask_drop60_median=_median([r["drop60"] for r in paired]), ltp_drop60_median=_median([r["ltp_drop60"] for r in paired]),
                    bar_paired_n=len(barred), bar_drop60_mean=_mean([r["bar_drop60"] for r in barred]), ask_drop60_mean_same_bursts=_mean([r["drop60"] for r in barred]),
                    base_ltp_drop60_mean=_mean([b["ltp_drop60"] for b in base_picked]), base_bar_drop60_mean=_mean([b.get("bar_drop60") for b in base_picked])),
        touches=dict(bursts={k: _mean([r["touch"][k] for r in rows]) for k in map(str, TOUCH_TICKS)}, bursts_mid=_mean([r["touch_mid"] for r in rows]),
                     base={k: _mean([b["touch"][k] for b in base_picked]) for k in map(str, TOUCH_TICKS)}, base_mid=_mean([b["touch_mid"] for b in base_picked])),
        book_age=dict(note="snapshot_seconds[0] is the first snapshot's offset after T; the book E03.2 would have read at T is that much older or newer",
                      bursts_median_offset=_median([r["snapshot_seconds"][0] for r in rows]),
                      bursts_share_offset_over_20s=_mean([r["snapshot_seconds"][0] > FRESH_LIMIT for r in rows])))


# ----------------------------------------------------------------------------- the runs
def recount():
    refuse_sealed(DAYS)
    evidence = C.read_json(EVIDENCE)
    out = {}
    with C.history() as conn:
        for day in DAYS:
            ix, fu = read_bars(conn, day)
            found = find_bursts(ix, fu)
            out[day] = dict(index_minutes=len(ix), future_minutes=len(fu), bursts=[dict(t=b["t"], side=b["side"]) for b in found])
    planned = {d: evidence["per_day"][d]["bursts"] for d in DAYS}
    sides = Counter(b["side"] for v in out.values() for b in v["bursts"])
    report = dict(days=out, total=sum(len(v["bursts"]) for v in out.values()), sides=dict(sides), planned_total=evidence["summary"]["bursts"],
                  planned_sides=evidence["summary"]["burst_sides"], planned_per_day=planned,
                  per_day_equal={d: len(out[d]["bursts"]) == planned[d] for d in DAYS})
    report["equal"] = report["total"] == report["planned_total"] and dict(sides) == report["planned_sides"] and all(report["per_day_equal"].values())
    return report


def parity():
    refuse_sealed(DAYS)
    counts = C.counts("NIFTY")
    out, ok = {}, True
    with C.history() as conn:
        for day in DAYS:
            ix, fu = read_bars(conn, day)
            mine = sorted((c["t"] * 60, 1 if c["side"] == "CALL" else -1) for c in find_cues(day, ix, fu))
            saved = counts.get(day)
            if saved is None:
                out[day] = dict(en584_day=False, clocks=[[c, s] for c, s in mine])
                continue
            theirs = sorted((int(c), int(s)) for c, s in saved["clocks"]["E03.2_RAW"])
            out[day] = dict(en584_day=True, rebuilt=[[c, s] for c, s in mine], en584=[[c, s] for c, s in theirs], equal=mine == theirs)
            ok &= mine == theirs
    return dict(days=out, equal_on_en584_days=ok, en584_days=sum(v["en584_day"] for v in out.values()),
                cues_on_en584_days=sum(len(v["rebuilt"]) for v in out.values() if v["en584_day"]))


def score_days(days, export, conn, want, planned=None):
    """The whole score for the given days: `want` is {day: SHA-256 of the day file}; `planned` is bursts650.json's day list (or None)."""
    bursts, cues, base_rows, files = [], [], [], {}
    for day in days:
        ix, fu = read_bars(conn, day)
        found = find_bursts(ix, fu)
        if planned is not None and [(b["t"], b["side"]) for b in found] != [(b["t"], b["side"]) for b in planned[day]["bursts"]]:
            raise SystemExit(f"EN650: the burst list for {day} differs from bursts650.json; stop")
        path = next((Path(export) / "quotes" / day).glob("*.jsonl.gz"))
        digest = sha256(path.read_bytes()).hexdigest()
        if digest != want[day]:
            raise SystemExit(f"EN650: {path.name} does not have the SHA-256 listed in evidence650.json")
        data = read_day(path, day)
        files[day] = dict(file=f"quotes/{day}/{path.name}", sha256=digest, contracts=len(data["meta"]), **data["counts"])
        for b in found:
            bursts.append(dict(evaluate(day, data, conn, ix, fu, b["t"], b["direction"]), kind="BURST", efficiency=b["efficiency"]))
        for c in find_cues(day, ix, fu):
            if c["t"] <= LAST_T:
                cues.append(dict(evaluate(day, data, conn, ix, fu, c["t"], c["direction"]), kind="CUE"))
        for t in base_minutes(day):
            for d in (1, -1):
                base_rows.append(dict(evaluate(day, data, conn, ix, fu, t, d), kind="BASE"))
    base = defaultdict(list)
    for r in base_rows:
        if r["picked"] and r.get("drop60") is not None:
            base[(r["day"], r["side"])].append(r["drop60"])
    return dict(day_files=files, verdict=gate(bursts, base, days), description=describe(bursts, cues, base_rows, base, days),
                bursts=bursts, cues=cues, base=base_rows)


def score(export=None, bursts_file=None):
    refuse_sealed(DAYS)
    evidence = C.read_json(EVIDENCE)
    export = Path(export) if export else locate_export(evidence=evidence)
    planned = C.read_json(bursts_file or HERE / "bursts650.json")["days"]
    want = {d: evidence["per_day"][d]["archive"]["sha256"] for d in DAYS}
    with C.history() as conn:
        return dict(export=export.name, **score_days(DAYS, export, conn, want, planned))


def main(argv):
    if argv[0] == "recount":
        report = recount()
        C.write_json(argv[1], report)
        print("bursts", report["total"], report["sides"], "equal to the plan:", report["equal"])
        if not report["equal"]:
            raise SystemExit("EN650: the burst count differs from the plan; stop and report")
    elif argv[0] == "parity":
        report = parity()
        C.write_json(argv[1], report)
        print("EN584 days", report["en584_days"], "cues there", report["cues_on_en584_days"], "equal", report["equal_on_en584_days"])
    elif argv[0] == "score":
        C.check_freeze(HERE / "freeze650.json")
        result = score(argv[2] if len(argv) > 2 else None)
        C.write_json(argv[1], result)
        v = result["verdict"]
        print(v["outcome"], "bursts", v["measured_bursts"], "days", v["days_with_a_burst"], "E", v["E"], "p", v["p"])
    else:
        raise ValueError(argv[0])


if __name__ == "__main__":
    main(sys.argv[1:])
