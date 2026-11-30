# EN627 method: do SENSEX option prices cross a strike before the index?

Rules: EN625-plan C10 and C11 (binding) over its proposal. Exposed dates only: the
63 SENSEX expiries of the roster. Frozen before any money is computed.

## Signal

* Listed strikes: strikes with both a CE and a PE on the day's panel tape.
* At bar i, K0 = the listed strike nearest the index close (ties: lower).
  U_i = K0 + CE close - PE close at K0, both legs with volume > 0 in bar i.
  Otherwise U_i is missing. U_(i-1) uses bar i-1 and its own K0.
* Decisions at bar-end minutes 13:01 .. 14:59. A lead at bar i, side d (+1 up,
  -1 down), listed strike K needs all four:
  d(K - U_(i-1)) > 0, d(K - U_i) <= 0, d(K - index_i) > 0,
  d(K - index_(i-1)) > 0.
* Each (K, d) once an afternoon. If several qualify at one minute, take the K
  nearest the index close at i (ties: lower strike). Only the taken one is used up.
* Buy K: CE for d = +1, PE for d = -1. Opposite = same strike, other right.
  No threshold, smoothing, futures, premium or availability test.
* A bar where K0 changed from i-1 is kept and counted; nothing filters on it.
* Offset-removed count (reported only): offset_i = median of U - index over bars
  i-10 .. i-1 (all ten present); the same rule on U - offset. The registered cue
  uses raw U.

## Money

EN615's scorecard unchanged (`score615.score_list`, `summarize_list`,
`run_null`): each cue bought alone, prompt fill, standard management, 8% ceiling
judged at one tick, ticks 1, 10, 20 (mark) and 40. Direction edge =
mean over pairs of (chosen - opposite)/2; t on date sums. The contract is the
cue's strike and right (`money606.entry` CROSS profile, no ticket cap). Random-time
null: EN615's draw, 200 replicates, seed 615, verdict at 1 tick. Also reported, not
in the gate: one-account books at 20 ticks.

## Exploration gate (admits EN625 test (h) only)

| # | Condition (20 ticks unless stated) |
|---|---|
| G1 | at least 40 pairs on at least 20 dates |
| G2 | isolated chosen net > 0 |
| G3 | date-level edge t >= 1.5 |
| G4 | above EN615's random-time null at 1 tick (pooled net above the replicates' 95th percentile, and above the replicate median in 2025 and in 2026) |
| G5 | edge per pair > 0 in 2025 and in 2026 |
| G6 | if at least 20 added-only pairs, their edge > 0 (a veto, never a rescue) |

**Added-only** = cues with no CROSS13 cue of the same date, strike and side
(CROSS13 = the frozen 121 SENSEX cues). All six must hold. A miss closes the rule:
no smoothing, threshold, other strike or year cut. A pass is not evidence: these
dates are the ones CROSS was chosen on.

## Power, stated before scoring

A rule with CROSS's edge-to-noise (t 2.08 on 57 dates) passes G3 alone about
60-72% of the time on 40-57 dates, the whole gate less often; a null rule passes
G3 alone about 6.7% of the time (C11).

## Checks before the freeze (no outcome read)

1. Counts: cues, dates, added-only, K0-change cues, offset-removed cues, share of
   decision minutes with both legs traded, cues without a usable contract.
2. Causality from raw rows: at every cue second T, removing or randomising every
   raw row of bars starting at T or later leaves all cues up to T unchanged;
   randomising the signal bar changes cues somewhere (a control that can fail).
3. A planted rule that reads U at bar i+1 must be caught by check 2.
4. The contract picks pass EN615's cut and corrupt check on the money tape.

## Separate rebuild after the score

A second cue implementation from raw rows, and the standard-library replay of
EN615's checker for every purchase, horizon sale, null draw and edge figure.
