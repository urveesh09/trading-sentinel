"""Second implementation of EN616: matrices per date and its own percentile.

    python -B check616.py <results616.json> <new-receipt.json>

It imports nothing from spread616. The fixed file list and hashes come from the
committed freeze.
"""
from hashlib import sha256
from math import ceil, floor, isclose
from pathlib import Path
import json
import pickle
import statistics
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
CUES = SIM / "2026-11-29-expiry-en615-plan" / "evidence" / "cross-cues.json"
FLOOR = dict(NIFTY=6, SENSEX=20)
START, STOP = 225, 345


def percentile(values, q):
    values = sorted(values)
    at = (len(values) - 1) * q / 100
    low = floor(at)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (at - low)


def cube(book, index, day):
    keys = [(k, t) for (u, e, k, t) in book["opt"] if u == index and e == day]
    strikes = np.array(sorted({k for k, _ in keys}))
    out = {}
    for side in ("CE", "PE"):
        fields = {}
        for field in ("bid", "ask", "bq", "aq", "ltp", "usable"):
            grid = np.full((len(strikes), STOP - START), np.nan)
            for row, strike in enumerate(strikes):
                record = book["opt"].get((index, day, int(strike), side))
                if record is not None:
                    grid[row] = np.asarray(record[field], float)[START:STOP]
            fields[field] = grid
        fields["two"] = ((np.nan_to_num(fields["bid"]) > 0) & (np.nan_to_num(fields["ask"]) >
                         np.nan_to_num(fields["bid"])) & (np.nan_to_num(fields["usable"]) == 1))
        out[side] = fields
    return strikes, out


def one_day(book, index, day, tamper=0.0):
    lot = book["lot"][index]
    front = sorted(e for u, e in book["fut"] if u == index and e >= day)[0]
    future = np.asarray(book["fut"][(index, front)]["ltp"], float)[START:STOP]
    strikes, grid = cube(book, index, day)
    halves, selected, minutes = [], 0, 0
    for column in range(STOP - START):
        price = future[column]
        if not price > 0:
            continue
        near = int(np.argmin(np.abs(strikes - price)))
        legs = [grid[s] for s in ("CE", "PE")]
        sized = all(leg["two"][near, column] and np.isfinite(leg["bq"][near, column]) and
                    np.isfinite(leg["aq"][near, column]) for leg in legs)
        if not sized:
            continue
        mids = [(leg["bid"][near, column] + leg["ask"][near, column]) / 2 for leg in legs]
        spot = strikes[near] + mids[0] - mids[1]
        minutes += 1
        for row in np.argsort(np.abs(strikes - spot), kind="stable")[:3]:
            for side in ("CE", "PE"):
                selected += 1
                g = grid[side]
                if g["two"][row, column] and g["bq"][row, column] >= lot and g["aq"][row, column] >= lot:
                    halves.append((g["ask"][row, column] + tamper - g["bid"][row, column]) / 2)
    return halves, selected, minutes


def close(a, b):
    return isclose(a, b, rel_tol=0, abs_tol=1e-9)


def main(results_name, target):
    results = json.loads((HERE / results_name).read_text(encoding="utf-8"))
    freeze = json.loads((HERE / "freeze616.json").read_text(encoding="utf-8"))
    books, compared = {}, 0
    for name, expected in freeze["quote_files"].items():
        path = SIM / name
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("Quote file differs from the freeze " + name)
        books[path.stem.replace("quotes-", "")] = path
    cache = {}
    planted = False
    for index, row in results["indices"].items():
        medians, pooled, chosen_total = {}, [], 0
        for day in sorted(row["by_date"]):
            with open(books[day], "rb") as handle:
                book = pickle.load(handle)
            cache[index, day] = book
            halves, selected, minutes = one_day(book, index, day)
            stored = row["by_date"][day]
            if (selected, minutes, len(halves)) != (stored["selected"], stored["minutes_used"], stored["counted"]):
                raise AssertionError(f"Counts differ {index} {day}")
            chosen_total += selected
            medians[day] = statistics.median(halves)
            pooled += halves
            if not close(medians[day], row["date_median_half"][day]):
                raise AssertionError(f"Median differs {index} {day}")
            if not planted:
                moved = statistics.median(one_day(book, index, day, tamper=.1)[0])
                planted = not close(moved, row["date_median_half"][day])
                if not planted:
                    raise AssertionError("A planted ten-paise ask change was not detected")
            compared += 4
        if chosen_total != row["counts"]["selected"] or len(pooled) != row["gate"]["counted_snapshots"]:
            raise AssertionError("Totals differ " + index)
        for q in (50, 75, 90):
            if not close(percentile(list(medians.values()), q), row["half_rupees_over_date_medians"][f"H{q}"]):
                raise AssertionError(f"H{q} differs {index}")
            if not close(percentile(pooled, q), row["half_rupees_pooled"][f"H{q}"]):
                raise AssertionError(f"Pooled H{q} differs {index}")
            compared += 2
        passed = len(pooled) >= 200 and len(medians) >= 5
        mark = max(ceil(percentile(list(medians.values()), 75) / .05 - 1e-9) + 1, FLOOR[index]) if passed else FLOOR[index]
        if mark != row["mark"]["mark"] or passed != row["gate"]["passed"] or mark != results["marks"][index]:
            raise AssertionError("Mark differs " + index)
        compared += 2
    near = 0
    for cue in json.loads(CUES.read_text(encoding="utf-8")):
        key = cue["index"], cue["day"]
        if key not in cache:
            continue
        minute = (cue["clock"] - (9 * 3600 + 15 * 60)) // 60
        stored = results["near_cue_rows"][near]
        if (stored["index"], stored["day"], stored["clock"]) != (cue["index"], cue["day"], cue["clock"]):
            raise AssertionError("Near-cue order differs")
        record = cache[key]["opt"].get((cue["index"], cue["day"], int(cue["strike"]), cue["right"]))
        if stored["half"] is not None and not close((record["ask"][minute] - record["bid"][minute]) / 2, stored["half"]):
            raise AssertionError("Near-cue spread differs")
        near += 1
    if near != len(results["near_cue_rows"]) or not planted or not compared:
        raise AssertionError("Nothing compared or rows missing")
    receipt = dict(check="Second EN616 implementation", dates=sum(len(r["by_date"]) for r in results["indices"].values()),
                   figures=compared, near_cue_rows=near, mismatches=0, planted_change_detected=planted)
    path = HERE / target
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(receipt)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
