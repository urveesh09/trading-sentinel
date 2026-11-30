# EN630 method: buy CROSS one strike in the money

Rules: EN630-plan C1, C2, C3 and C14 (binding) over its proposal. Stage 1 here:
the 121 exposed SENSEX CROSS signals on 57 dates, **report only**. It cannot pass
and cannot change the rule. Stage 2 is test (i) inside EN625's one opening.

## Contracts (C2)

* **In the money:** the signal's side and right at strike **K - 100 (up, CE)** or
  **K + 100 (down, PE)**. The bought strike and right are checked on every order.
* **Mirrored opposite:** PE at **K + 100** for an up signal, CE at **K - 100** for
  a down signal.
* Both go through `money606.entry` under names starting CROSS, which forces the
  strike: prompt fill, 8% ceiling from that contract's signal-minute close,
  standard management.
* A signal is **excluded and counted** unless both contracts are usable at the
  decision second from bars ended by then (a signal-minute bar with volume, and
  the ceiling affordable within Rs 10,000). Rows after the decision never decide
  exclusion.

## D, the extra spread allowance (fixed before the freeze, quotes only)

* The 10 SENSEX days of EN616's list (retained derived quote files, each checked
  against the SHA256 in `freeze616.json`; no export folder is opened).
* Each minute 13:00-14:59: spot is EN616's synthetic forward; the **cue strike**
  is the listed strike nearest spot (ties: lower), which is what a CROSS signal
  buys; in the money is one strike (100) further in. For CE and PE, the minute
  counts when both contracts have a usable two-sided quote with at least one lot
  on each side (EN616's `state`).
* Per minute and right: (ITM ask - bid) - (cue ask - bid), in ticks of Rs 0.05.
  Per date: the median. **D = ceil(median over dates of the date medians)**, floor
  0, cap 20. With fewer than 5 days that have such minutes, D = 10 and that is
  reported. The pooled median is reported beside it.
* **ITM mark = M + D** ticks on each side (M = 20, since EN626 measured no delay).
  The ITM levels are 1 + D, 20 + D (mark) and 40 + D; ITM without D at 1, 20 and
  40 is reported beside them. The cue contract is at 1, 20 (mark) and 40.

## Paired comparison (C1)

* Each signal alone, in its own account (EN615 C8). **Paired** = signals where the
  chosen ITM buy and the chosen cue-contract buy both filled.
* d = ITM net - cue-contract net, at ITM 20 + D and cue 20. Dates are the unit:
  sum of d per date; mean, sd, one-sided t-test, 10,000-draw date bootstrap (seed
  630), total without the two best date sums.
* **Per premium:** (ITM net / ITM premium) - (cue net / cue premium) per signal,
  within-date mean, then mean over dates.
* Reported: both contracts' mean premium and mean reserved amount (engine reserve
  at the widened ceiling), fills, d with unfilled counted as zero, the ITM edge
  and cost against the mirrored opposite, by year.
* d in rupees alone is never called efficiency.

## Test (i), for EN625's freeze

At alpha fixed there. **PASS** needs all of: at least 30 paired signals on 15
dates; one-sided t p < alpha **and** bootstrap p < alpha on date sums of d; d > 0
without the two best dates; ITM chosen net > 0 at 20 + D; per-premium difference >
0. **REJECTED** if the total d <= 0. Otherwise NOT_SHOWN. Below the support floor:
SUPPORT_BLOCKED. A pass is a candidate only if EN625's primary passes; otherwise
LEAD_ONLY (C3).

## Power note (stage 1)

Power of the t condition alone at half the exposed mean date-sum d, using the
exposed date sd, for 38 new dates, at one-sided .025 and .0125 (noncentral t).
The whole test is harder to pass.

## Checks

The cue-contract single buys must equal EN615's stored rows exactly. After the
score, a separate standard-library rebuild of every ITM, mirrored and cue buy, D
from the quote files with separate code, and every figure.
