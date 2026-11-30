# EN618 method: NIFTY CROSS with no price limit, priced once

Frozen before the score. Governing: the EN615 plan's resolution, C5, C7, C8, C9.

**Question.** Does the unmodified SENSEX CROSS rule pay on NIFTY at NIFTY's own
strikes? Prior, and adverse: EN166:0004, these settings with a Rs 1,250 ticket
and late fills, lost Rs 14,722 on 56 NIFTY trades (its random-strike control
lost Rs 6,366 on 54). EN617 found no direction from NIFTY strike crossing on
2021-22 (without the premium test).

## Cues

`cross608.events(tape, settings, spec, ceiling=None)` on the 76 exposed NIFTY
expiries, with the SENSEX settings (approach noise 0, two premium rises). Known
before scoring (counts only): **133 cues on 67 dates** (2024 10, 2025 39, 2026
84), equal to the plan's list. All 133 have a usable minute contract (C7).

## Account

Prompt-fill lane only: the buy may take the open of the minute that starts at
the decision, which can come before a real order arrives. The buy ceiling is 8%
over the signal close, judged at 1 tick; further ticks are paid. One lot at the
date's lot (25, 75, 65), Rs 30,000 own cash, Rs 10,000 all-in day allowance,
35% fee-net stop, +50% target, 480 s hold, exit request 15:12, last sale 15:14,
one position, 60 s cooldown, six attempts a day. **No Rs 1,250 or Rs 2,500
test.** Contract = the cue's strike and right; the opposite arm = the same
strike, other right. Each date is a separate account. Every cue is labelled
(bought, unfilled, position open, cooldown, six attempts, cash or day
allowance, no usable contract) and the labels must equal the engine's counters.

## What is read

* Accounts at 1, 6, 10, 20 and 40 ticks, both sides. **The mark is 6 ticks**
  (EN616). The other levels are reported beside it and cannot give a pass.
* Direction edge (C8): each cue alone in a fresh account, chosen and opposite;
  edge = mean over cues where both fill of (chosen − opposite)/2; t uses date
  sums.
* Random-time null (EN615 code unchanged): same date and half-hour, same strike
  offset, random side, 200 replicates, seed 615; verdict read at 1 tick, 6 also
  shown. "Above null" needs the pooled chosen net above the 95th percentile and
  above the replicate median in 2025 and in 2026. Description only.
* Horizon table (3, 8, 15, 30 minutes, 15:12) at 1 and 6 ticks: a hindsight
  diagnostic, never a choice of exit.
* **C9, report only:** how many cues the old Rs 1,250 ticket would have allowed,
  using cross608's own test at the date's lot (known before scoring: 9 of 133;
  6 at a fixed 65 lot), with their account trades and isolated results.

## PASS rule, on the chosen account at 6 ticks

All of: net > 0; 2025 > 0; 2026 > 0 (2024 is reported only); net > 0 without the
two best dates; at least 10 trades on at least 3 dates; direction edge per pair
> 0 at 6 ticks.

**If it fails, NIFTY does not use CROSS.** No year, hour, side or filter rescue,
no second score. A pass would be a lead on already-seen dates and permits
nothing live. EN629 (an older NIFTY option panel) opens only on a pass.
