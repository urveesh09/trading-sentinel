# EN625 method: one opening of 42 older SENSEX expiries

Rules: EN630-plan review resolution and C1-C3, C7, C8, C14 over the EN625-plan
resolution and C1-C6, C15, C16, C18. Authority: the owner's sentence 1'
(PLAN.md, D3). **One opening.** This file, the code, the date list and every
setting are committed before the opening marker exists.

## Data

* The 42 dates of `exposure625.json` (SHA256 `6730c66d...561b5b`): 2024-10-04
  to 2025-07-22. **Partly exposed:** G1 17 dates never scored by an EN option
  rule; G2 25 dates scored by other programmes (24 transport controls and
  2024-11-14). Not untouched dates.
* `loader625.py` reads, for exactly those dates: SENSEX one-minute index,
  front-future (nearest expiry on or after the date) and same-day option rows
  from 12:00:00 to 15:29:59. No NIFTY row, no one-second row, no other date.
  Neither `allow_session` nor any exposure label or coverage file changes.
* No date is dropped for coverage and no bar is filled. Before pricing, the run
  writes `coverage625.json`: per date the row counts, and every index crossing of a
  watched strike that a missing futures bar, option bar, listed contract or
  availability strike stopped from being judged.
* **Lot and fees:** NORMALIZED_LOT_20 and EN615's fee function (Rs 23.60 an
  order, buy rate 0.00041468, sale rate 0.00138468, the rate in force on every
  one of these dates). No exchange circular with the dated 2024-25 lot is
  committed, so there is no dated-lot variant.

## Signals and money

* `cross608.events(tape, settings, spec, ceiling=None)` with approach noise 0 and
  premium confirmation 2: the unmodified SENSEX CROSS rule.
* Isolated buys, prompt fill, standard management, 8% ceiling judged at one tick,
  chosen and opposite (same strike, other right); ticks 1, 10, 20, 40.
* **Mark M = 20 with UNMEASURED_DELAY** (EN626 is DATA_BLOCKED); 40 is reported
  beside it.

## Primary (alpha .05, one-sided)

Edge = mean over pairs of (chosen - opposite)/2. p = share of 10,000 resampled
date-sum means <= 0, seed 625. Support: at least 30 pairs on 15 dates, else
**SUPPORT_BLOCKED**. **REJECTED** if edge <= 0. **PASS**
(CONFIRMED_ON_NEW_DATES, partly exposed) needs p < .05, isolated chosen net > 0
at 20, and > 0 without its two best dates. Otherwise **NOT_CONFIRMED**. No year,
side, hour, strike, group or threshold rescue.

## Conditional tests (fixed now; none can be added later)

| Test | State |
|---|---|
| (g) EN619's list | NOT_OPENED: not a lead |
| (h) EN627's U-lead | NOT_OPENED: EN627 failed its gate |
| **(i) EN630 in the money** | **Opened at one-sided .025** (.025 because (j) does not open; EN630-plan C3) |
| (j) EN633 cheap straddle; EN633 | NOT_OPENED: EN623 failed |

**(i)** uses METHOD630 unchanged: D = 3, in-the-money mark 23 against 20. PASS
needs at least 30 paired signals on 15 dates, one-sided t **and** bootstrap (seed
630) p < .025 on date sums of d, d > 0 without the two best dates, in-the-money
chosen net > 0 at 23, and a per-premium difference > 0. REJECTED if total d <= 0.
A pass is a candidate only if the primary passes; otherwise **LEAD_ONLY**.

## EN634 (description, no alpha)

Sales by time only at 3, 8, 15 and 30 minutes and 15:12 (100% stop), the same
buys as the standard isolated book, ticks 1 and 20, both sides: paired total,
per-date t, share of dates better, total without the two best, by year. A
combined view adds the 57 selected dates, labelled **57 selected + 42 new**, and
activates nothing (C8). Forward arm S-C is switched on only if the older-date
15-minute chosen total at 20 ticks is above zero **and** the primary passes;
the switch passes about half the time with no effect and is not evidence.

## Reported, none can pass

Random-time null (EN615's draw, 200 replicates, seed 625), read only as the share
of replicates at or above the chosen net and the 95th percentile; G1, G2, 2024 and
2025; 8-minute index points for CROSS and for the same grid without the premium
test, and their per-date difference with a 95% bootstrap interval (seed 625); the
share of signals whose front-future bar at the decision had no volume; a
one-account book at 20 ticks with the share of afternoons that traded and ended
positive (activity, not the owner's goal: it uses a trade-bar price, C16).
Planning for this test read option open interest on SENSEX 2025-03-18 (whether
above zero; no price), a planning slip that stays disclosed; the date stays in.

## Power, stated before opening

From the EN625 plan, if CROSS's measured edge is real, at 38 dates: the p
condition holds about 52% of the time and all three conditions about 35-40%; at
half the edge about 10-15%; with none about 2-4%. At the 15-date floor the p
condition holds about 28% of the time. For (i), EN630 stage 1 puts the t
condition at half its exposed effect at about 11% (the full test is harder). **A
miss with edge > 0 is weak evidence. Edge <= 0 would be evidence against a useful
edge, not proof.**

## Run order and the stop rule

1. `opening625.json` is created exclusively, naming this freeze, before any row of
   the 42 dates is read. A second run refuses.
2. Every date is loaded; `coverage625.json` is written before anything is priced.
3. Everything is priced; `results625.json` is written once.
4. If the run stops on a code or data-format defect **before results625.json
   exists**, the stop is disclosed, only the defect is fixed in a separately
   versioned runner, and the run resumes under the same rules. No rule, setting,
   threshold or definition changes. After results625.json exists there is no rerun.

## Before the freeze

* **Rehearsal** (`rehearsal625.json`): the opening's own code on all 63 exposed
  SENSEX dates repeats: lot, tick, fees and calendar; all 121 CROSS signals; every
  single buy, timed sale, summary figure and the random-time null of EN615 (with
  EN615's seed); EN630 stage 1's 119 in-the-money buys; 12,600 EN623 straddle
  returns; and the planner's hold-table arithmetic. The first rehearsal used the
  pre-April-2026 sale rate on every date, so it differed on the 25 exposed dates
  from April 2026; the loader now takes each date's rate. The 42 older dates all
  use the earlier rate.
* **The separate rebuild was rehearsed too:** the study's full result file built
  from the exposed dates, rebuilt by `check625.py` with its own row reader,
  session 2's CROSS rule and the standard-library replay: 0 mismatches.
* Loader doors are tested against an empty fake database (`test_625.py`).
