"""EN616: displayed half-spread on the 19 retained quote day files. Method: METHOD616.md.

    python -B spread616.py freeze        # commit freeze616.json before run
    python -B spread616.py run <new.json>
"""
from collections import Counter
from math import ceil
import json
import pickle
import platform
import sys

import numpy as np

from common615 import GOVERNING, HERE, PLAN_DIR, SIM
from docs.research.simulation.expiry_replay.protection import protected
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

QUOTES = SIM / "2026-11-17-expiry-en" / "_local" / "quotes-20261117"
DAYS = dict(
    NIFTY=("2026-09-15", "2026-09-22", "2026-09-29", "2026-10-06", "2026-10-13", "2026-10-19",
           "2026-10-27", "2026-11-03", "2026-11-09"),
    SENSEX=("2026-09-10", "2026-09-17", "2026-09-24", "2026-10-01", "2026-10-08", "2026-10-15",
            "2026-10-22", "2026-10-29", "2026-11-05", "2026-11-12"))
TICK = .05
FLOOR = dict(NIFTY=6, SENSEX=20)
GATE_SNAPSHOTS, GATE_DATES = 200, 5
OPEN_MINUTE = 9 * 60 + 15
MINUTES = range(780 - OPEN_MINUTE, 900 - OPEN_MINUTE)   # 13:00 .. 14:59
NEAR_STRIKES = 3
BANDS = ((0, 20), (20, 50), (50, 100), (100, 200), (200, None))
FIELDS = ("bid", "ask", "bq", "aq", "ltp", "usable")
CUES = PLAN_DIR / "evidence" / "cross-cues.json"
FREEZE = HERE / "freeze616.json"
LABEL = "RETAINED_DERIVED_QUOTES"


def quote_path(day):
    return QUOTES / f"quotes-{day}.pkl"


def load_day(day):
    with open(quote_path(day), "rb") as handle:
        return pickle.load(handle)


def structure_problem(book, index, day):
    """None when the day file gives best bid, ask and quantity for the expiring chain."""
    if not all(k in book for k in ("fut", "opt", "lot")) or index not in book["lot"]:
        return "missing top-level keys"
    chain = [r for (u, e, _, _), r in book["opt"].items() if u == index and e == day]
    if not chain:
        return "no expiring chain"
    if any(f not in r or len(r[f]) <= max(MINUTES) for r in chain for f in FIELDS):
        return "contract record lacks best bid, ask or quantity"
    if not any(u == index and e >= day for u, e in book["fut"]):
        return "no future on or after the date"
    return None


def state(record, minute, lot):
    """Why a snapshot is or is not counted."""
    if record is None:
        return "missing"
    bid, ask, last = (float(record[k][minute]) for k in ("bid", "ask", "ltp"))
    if not any(np.isfinite(x) for x in (bid, ask, last)):
        return "missing"
    if not (np.isfinite(bid) and np.isfinite(ask) and bid > 0 and ask > 0):
        return "one_sided"
    if ask <= bid:
        return "crossed_or_locked"
    if not record["usable"][minute]:
        return "not_usable"
    sizes = float(record["bq"][minute]), float(record["aq"][minute])
    if not all(np.isfinite(s) and s >= lot for s in sizes):
        return "under_one_lot"
    return "counted"


def two_sided_usable(record, minute):
    """A usable two-sided quote of any size, for the synthetic forward."""
    return state(record, minute, 0) == "counted"


def mid(record, minute):
    return (float(record["bid"][minute]) + float(record["ask"][minute])) / 2


def day_snapshots(book, index, day):
    """(counted rows, depth rows, counts) for one expiry date."""
    lot = book["lot"][index]
    future = book["fut"][(index, min(e for u, e in book["fut"] if u == index and e >= day))]
    options = {(k, t): r for (u, e, k, t), r in book["opt"].items() if u == index and e == day}
    strikes = sorted({k for k, _ in options})
    counts, rows, depth = Counter(), [], []
    for minute in MINUTES:
        price = float(future["ltp"][minute])
        if not (np.isfinite(price) and price > 0):
            counts["minute_without_future_price"] += 1
            continue
        nearest = min(strikes, key=lambda k: (abs(k - price), k))
        legs = [options.get((nearest, t)) for t in ("CE", "PE")]
        if not all(two_sided_usable(leg, minute) for leg in legs):
            counts["minute_without_synthetic_forward"] += 1
            continue
        spot = nearest + mid(legs[0], minute) - mid(legs[1], minute)
        counts["minutes_used"] += 1
        for strike in sorted(strikes, key=lambda k: (abs(k - spot), k))[:NEAR_STRIKES]:
            for kind in ("CE", "PE"):
                record = options.get((strike, kind))
                found = state(record, minute, lot)
                counts["selected"] += 1
                counts[found] += 1
                if found in ("counted", "under_one_lot"):
                    depth.append((float(record["bq"][minute]) / lot, float(record["aq"][minute]) / lot))
                if found != "counted":
                    continue
                rows.append(dict(day=day, minute=int(minute), strike=int(strike), type=kind,
                                 half=(float(record["ask"][minute]) - float(record["bid"][minute])) / 2,
                                 mid=mid(record, minute)))
    return rows, depth, counts


def percentiles(values):
    if not len(values):
        return None
    return {f"H{q}": float(np.percentile(values, q)) for q in (50, 75, 90)}


def ticks_of(rupees):
    return rupees / TICK


def band_name(low, high):
    return f"{low}+" if high is None else f"{low}-{high}"


def mark_of(index, high_75, passed):
    if not passed:
        return dict(mark=FLOOR[index], from_measurement=None, floor=FLOOR[index], basis="FLOOR_GATE_FAILED")
    measured = int(ceil(ticks_of(high_75) - 1e-9)) + 1
    return dict(mark=max(measured, FLOOR[index]), from_measurement=measured, floor=FLOOR[index],
                basis="MEASUREMENT" if measured > FLOOR[index] else "FLOOR")


def index_summary(index, rows, depth, counts, per_date, problems):
    halves = np.array([r["half"] for r in rows])
    medians = {d: float(np.median([r["half"] for r in rows if r["day"] == d]))
               for d in sorted({r["day"] for r in rows})}
    passed = not problems and len(rows) >= GATE_SNAPSHOTS and len(medians) >= GATE_DATES
    by_dates = percentiles(list(medians.values()))
    bands = {}
    for low, high in BANDS:
        inside = [r for r in rows if r["mid"] >= low and (high is None or r["mid"] < high)]
        bands[band_name(low, high)] = dict(
            snapshots=len(inside), half=percentiles([r["half"] for r in inside]),
            median_half_over_mid=float(np.median([r["half"] / r["mid"] for r in inside])) if inside else None)
    return dict(
        gate=dict(counted_snapshots=len(rows), dates=len(medians), passed=passed,
                  need=dict(snapshots=GATE_SNAPSHOTS, dates=GATE_DATES), structure_problems=problems),
        half_rupees_over_date_medians=by_dates,
        half_ticks_over_date_medians=None if by_dates is None else {k: ticks_of(v) for k, v in by_dates.items()},
        half_rupees_pooled=percentiles(halves),
        median_half_over_mid=float(np.median([r["half"] / r["mid"] for r in rows])) if rows else None,
        median_mid=float(np.median([r["mid"] for r in rows])) if rows else None,
        date_median_half=medians, by_premium_band=bands,
        depth_lots=None if not depth else dict(
            snapshots=len(depth), median_bid=float(np.median([d[0] for d in depth])),
            median_ask=float(np.median([d[1] for d in depth])),
            share_with_one_lot_both_sides=float(np.mean([min(d) >= 1 for d in depth]))),
        counts=dict(counts),
        excluded_share_of_selected=1 - len(rows) / counts["selected"] if counts["selected"] else None,
        by_date=per_date, mark=mark_of(index, None if by_dates is None else by_dates["H75"], passed))


def near_cue(books):
    out = []
    for cue in json.loads(CUES.read_text(encoding="utf-8")):
        key = cue["index"], cue["day"]
        if key not in books:
            continue
        book = books[key]
        minute = cue["clock"] // 60 - OPEN_MINUTE
        record = book["opt"].get((cue["index"], cue["day"], int(round(cue["strike"])), cue["right"]))
        found = state(record, minute, book["lot"][cue["index"]])
        row = dict(index=cue["index"], day=cue["day"], clock=cue["clock"],
                   contract=f"{cue['strike']:g}-{cue['right']}", state=found, half=None, mid=None)
        if found in ("counted", "under_one_lot", "not_usable"):
            row.update(half=(float(record["ask"][minute]) - float(record["bid"][minute])) / 2,
                       mid=mid(record, minute))
        out.append(row)
    return out


def near_summary(rows, index):
    chosen = [r for r in rows if r["index"] == index]
    counted = [r for r in chosen if r["state"] == "counted"]
    return dict(cues_on_quote_dates=len(chosen), counted=len(counted),
                states=dict(Counter(r["state"] for r in chosen)),
                half=percentiles([r["half"] for r in counted]),
                median_mid=float(np.median([r["mid"] for r in counted])) if counted else None)


def measure(loader=load_day, days=DAYS):
    result, kept = {}, {}
    for index, wanted in days.items():
        rows, depth, counts, per_date, problems = [], [], Counter(), {}, {}
        for day in wanted:
            if protected(index, day):
                raise PermissionError("Protected date " + day)
            book = loader(day)
            problem = structure_problem(book, index, day)
            if problem:
                problems[day] = problem
                continue
            kept[index, day] = book
            found, sizes, tally = day_snapshots(book, index, day)
            rows += found
            depth += sizes
            counts.update(tally)
            per_date[day] = dict(tally, lot=book["lot"][index])
        result[index] = index_summary(index, rows, depth, counts, per_date, problems)
    cues = near_cue(kept)
    for index in result:
        result[index]["near_cue"] = near_summary(cues, index)
    return result, cues


def inputs():
    files = [HERE / n for n in ("METHOD616.md", "spread616.py", "test_spread616.py", "check616.py",
                                "common615.py", "PLAN.md")]
    return files + list(GOVERNING) + [CUES]


def binding():
    return dict(
        family="EN616", label=LABEL,
        files={p.relative_to(SIM).as_posix(): digest(p) for p in inputs()},
        quote_files={quote_path(d).relative_to(SIM).as_posix(): digest(quote_path(d))
                     for wanted in DAYS.values() for d in wanted},
        rule=dict(minutes=[min(MINUTES), max(MINUTES)], strikes=NEAR_STRIKES, tick=TICK, floor=FLOOR,
                  gate=[GATE_SNAPSHOTS, GATE_DATES], bands=[list(b) for b in BANDS]),
        python=platform.python_version(), numpy=np.__version__)


def run(target):
    committed(FREEZE)
    if read(FREEZE) != binding():
        raise ValueError("Frozen inputs or method differ")
    result, cues = measure()
    value = dict(family="EN616", label=LABEL, freeze_sha256=digest(FREEZE), indices=result,
                 near_cue_rows=cues, marks={i: r["mark"]["mark"] for i, r in result.items()},
                 note="Displayed spread at one stored snapshot a minute. Not a fill at the cue second.")
    write_new(HERE / target, value)
    for index, row in result.items():
        print(index, "gate", row["gate"]["passed"], row["gate"]["counted_snapshots"], "H ticks",
              row["half_ticks_over_date_medians"], "mark", row["mark"])


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        write_new(FREEZE, binding())
    elif sys.argv[1] == "run":
        run(sys.argv[2])
    else:
        raise ValueError(sys.argv[1])
