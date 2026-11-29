# EN616: what the spread really is (method, frozen before any quote is read)

Governing: C5, C10 and the resolution's amendment to C10. A measurement, not a
strategy. Label: **RETAINED_DERIVED_QUOTES**.

## Data (fixed list, no globbing)

The 19 day files `2026-11-17-expiry-en/_local/quotes-20261117/quotes-<date>.pkl`
built earlier from export `20261117T103003Z` through its hash-checked loader:
NIFTY Sep 15, 22, 29, Oct 6, 13, 19, 27, Nov 3, 9; SENSEX Sep 10, 17, 24, Oct 1,
8, 15, 22, 29, Nov 5, 12 (all 2026). Read with `pickle.load` on exactly these
paths. Neither export folder is opened. Each file's SHA256 is in the freeze. The
export is gone, so the original hash check cannot be repeated.

Each file stores, per contract and minute, the **last snapshot inside that
minute**: best bid, best ask, their quantities, last price and the depth
`usable` flag. The time inside the minute is not kept.

## Rule (C10)

* Minutes 13:00-14:59.
* Future: the nearest futures expiry on or after the date; its last price.
* Strike nearest the future (tie: lower strike). Spot = that strike + call mid -
  put mid, same minute. Both legs must be usable and two-sided, else the minute is
  skipped and counted.
* Contracts: the three listed strikes nearest spot (tie: lower), call and put.
* A snapshot counts when it has bid > 0, ask > bid, the depth flag usable, and at
  least one dated lot at both best prices. Every other selected snapshot is
  excluded and counted by reason: missing, one-sided, crossed or locked, not
  usable, under one lot.
* Half-spread = (ask - bid) / 2, in rupees.

## Figures

* **H50, H75, H90:** percentiles (linear interpolation) over dates of each date's
  median half-spread. The same percentiles over all pooled snapshots are shown
  beside them.
* By premium band on the mid price: under 20, 20-50, 50-100, 100-200, 200 and up.
* Half-spread as a share of mid; depth at best in lots on usable two-sided
  snapshots, before the one-lot filter.
* Near-cue: for each CROSS cue in the plan's `cross-cues.json` that falls on one
  of these dates, the cue contract's stored snapshot for the minute starting at
  the cue. Listed separately. They are too few to conclude and come after the
  cue by an unknown part of that minute.

## Gate and mark

* Gate, per index: at least 200 counted snapshots on at least 5 dates.
* **Mark = max(ceil(H75 / 0.05) + 1, floor)** in ticks of Rs 0.05; floor 20
  SENSEX, 6 NIFTY. If the gate fails, or a file lacks best bid, ask or quantity,
  the mark is the floor.
* The mark applies only to EN618, EN619 and conditional EN620/EN621 money. It
  never reopens the closed SENSEX CROSS 20-tick verdict, and no book holding
  CROSS13 cues may be called a pass of SENSEX CROSS (C5).

## Limits

A displayed spread is not a fill at the cue second. It excludes delay, queue,
order size beyond one lot and anything that changes between the minute's
snapshot and an order's arrival.
