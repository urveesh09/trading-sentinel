# EN617 and the direction lab (method, frozen before any 2019-22 price is read)

Governing: C1-C4, C11-C14, C18 and the proposal's lab section. EN619, EN620 and
EN621 consume these receipts; **no lab rule is coded or changed after the A
choice is committed.** Direction only: no option row and no money.

## Data and guard

NIFTY index and futures 1-minute rows of the committed
[roster](lab-roster.json), read by full key for one exact roster date at a time:
the index, and the roster's front future (earliest expiry on or after the date
with rows that day), from the mirrors the roster names. No option row, no 2023
row, no C1 or reserved date. Mirror file hashes must equal the roster's.
Duplicated rows must be identical (checked count-only in the roster, and again on
load). A row with non-positive or inconsistent OHLC is treated as missing, as in
the minute-tape builder. Only stamps 09:15-15:29 become bars.

**Stamp test (C3).** Which reading of "first and last session stamps" applies is
the owner's answer, recorded verbatim in `stamp-decision.json` and bound by the
freeze. The roster reports both. Index and futures one-minute log returns
(consecutive minutes within a date, pooled by year) must correlate most at lag 0,
against lags -1 and +1 (the future one minute earlier or later), in every year.
A is tested in the A run; 2021-22 in the B run before any signal. A failing year
is dropped whole and A >= 70, B >= 85 dates are rechecked; below that the lab is
SUPPORT_BLOCKED.

## Clock

A bar stamped s covers [s, s+60) and is usable at s+60. Slot i is the bar stamped
09:15+i; a decision after slot i happens at T = its end and uses bars up to i.
**Outcome:** side x (futures open of the bar stamped T+480 s - futures open of
the bar stamped T) / (sigma x sqrt 8). `sigma = data13.sigma(f_close[i-31:i], 30)`,
the trailing value that excludes the signal bar. L5: T = 14:30, exit the open
stamped 15:12, divided by sigma x sqrt 42. **One-bar skip:** both entry and exit
one minute later. A missing entry or exit bar drops that cue from that measure
(counted). Index-open outcomes with the same sigma are reported beside every
futures outcome (C18); they decide nothing.

## Rules (levels are multiples of 50)

* **L1** (CROSS13 geometry, no premium test). Anchor = index close at 13:00
  (bar stamped 12:59) rounded to 50 as Python does. Levels: anchor, +50, +100
  upward (side up) and anchor, -50, -100 downward (side down). Each (level, side)
  once. Decisions 13:01-14:59. A level qualifies when side x (level - previous
  close) > 0, side x (level - close) <= 0, and the basis-adjusted futures close
  has also reached it: side x (level - (f - median(f - spot over the 10 bars
  before))) <= 0. Sigma must be finite and positive. At most one cue a minute:
  the level nearest the close (then the lower level).
* **L2** (rolling lattice). Same test at any multiple of 50 crossed by the close
  in the bar's direction, decisions 13:01-14:59, each (level, side) once, one a
  minute (nearest the close, then lower). It must reproduce the plan's
  `lattice_count.py` scan without premium on the exposed dates.
* **L3** (half-step placebo, never a candidate). Two versions, so each strike
  rule is compared with its own geometry: **L3a** is L1 with every level moved
  25 away from the anchor (+25, +75, +125 and -25, -75, -125); **L3b** is L2 on
  levels at multiples of 50 plus 25 (the plan's evidence placebo). L1 - L3a is
  reported for A and B; L2 - L3b for A, and for B only if L2 is chosen. They
  decide nothing.
* **L4** (futures lead, C14). a_i = f_i - median(f - spot, bars i-10..i-1), and
  a_(i-1) with its own prior ten. A lead at bar i for side d and level K needs
  d(K - a_(i-1)) > 0, d(K - a_i) <= 0, d(K - spot_i) > 0 and
  d(K - spot_(i-1)) > 0. Decisions 13:01-14:59, each (K, d) once; if several,
  the K nearest spot_i. Bars i-11..i must be present and sigma positive.
  Reported with it: minutes until the index close reaches K; "through" if within
  5 minutes, else "resolved back" (both **hindsight**); and the 8-minute outcome
  of the through cases (**hindsight**, never a rule).
* **L5** (day direction). At 14:30: side = sign(index close of the bar stamped
  14:29 - index open of the bar stamped 09:15). Zero gives no cue. Dates need
  both bars (roster `l5_bars`).

Lab event code must reproduce, cue for cue, the real `cross608.events` with the
premium test and its option-data checks neutralised (a stand-in chain listing
every strike with equal option values, zero premium rises) on the 76 exposed
NIFTY dates, before 2019-22 is opened ([parity617.json](parity617.json), no
outcome read). The checks on the real chain (the level listed, nearby option bars
present) need option rows the lab does not have; the receipt counts how many
exposed cues they change.

## Statistics

A date is the unit: the mean of a date's cue values, then over dates with a cue.
Reported: dates, mean, standard deviation, t = mean / (sd / sqrt n), by year,
mean without the two largest date means, and the one-sided bootstrap p = share of
10,000 resampled means at or below zero (`default_rng(617)`, fresh for each
figure). L3 contrasts: per-date difference on dates where both have a cue, with a
two-sided 95% percentile bootstrap interval.

## A choice, then B once

L1 always goes to B. Of L2, L4 and L5, those with A mean > 0, mean > 0 under the
one-bar skip and at least 40 dates with a cue qualify; the two with the largest t
go. If none qualify, none goes. A rule with A mean > 0 that is not chosen is
**NOT_OPENED**, not falsified. The A receipt is committed before B is opened.

**B is opened once**: the run writes a create-only marker before reading any B
price and refuses if it exists. It scores L1, the chosen rules, L3a (and L3b if L2
is chosen) only. **SHOWN** needs p < .05/3, mean > 0 in 2021 and in 2022, mean
> 0 without the two largest dates, and mean > 0 under the one-bar skip. Anything
else is **NOT_SHOWN** (a miss means not shown). If L1 is not shown, the NIFTY
index-only direction claim is closed. A B pass supports a direction rule only;
it is not money. The A standard deviation is reported against the plan's power
assumption of 1.

"Not used by any EN expiry study; the non-expiry SN/N08 programme replayed these
years."

## Causal checks (inside the A and B runs)

For every cue of every scored rule: rebuild the date from raw rows cut to stamps
before T, and again with every row stamped T or later replaced by random valid
rows; the rule's cues up to T must be identical. Control: replacing the signal
bar must change that list for at least one cue of each rule.

## Exposed diagnostics (no selection)

L1 without premium and the real CROSS13 (with premium and option checks) on the
76 NIFTY and 63 SENSEX exposed minute tapes, 8-minute outcome with the skip. For
NIFTY the futures outcome is primary; for SENSEX the index outcome, because its
futures are thin. Both are shown. SENSEX is not decided by this NIFTY lab.

## Independent rebuild

`check617.py` reads the same rows with its own queries and rebuilds every cue,
outcome, summary, the A choice and every B check with separate code. It runs
after the single B scoring run, as reconstruction only: it chooses nothing.
