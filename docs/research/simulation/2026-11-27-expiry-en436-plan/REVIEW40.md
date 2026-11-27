# What EN421–EN435 established, and what it did not

Reviewed 2026-11-27 against Dev fd416b6c. This is a review of historical research,
not an assessment of current Production performance. No new candidate was scored.

## Checks performed in this review

- Independently hashed all **68 delivery-listed files** and every one of the
  **648 archive members**, and decoded every archived gzip JSON object.
- Reconstructed cash after every **93,414 order events**, all **281,546 daily
  records**, and aggregate net on **2,106 paths / 182 accepted books**, without
  importing the prior engine. Counts agree with the delivery receipt. The selected
  report figures for the NIFTY ₹10,000 control and SENSEX ITM book agree exactly.
- Independently checked fit < calibration < evaluation chronology for all **1,162
  recorded fit vintages**, and counted the **76 registered structural cells**.
- Reran `python -B -m unittest test_capital39 test_action39` in the old research
  folder: **8 tests passed**, including **19,515 transitions / 1,200 seeded
  capital histories**. The process exited 0 in 24.072 seconds.
- Read the source for action binding, explicit exit correction, structural clocks,
  first-passage labels, models, integration admission and the existing verifier.

Receipts: [review40.json](review40.json), [wallet-review40.json](wallet-review40.json).
The inherited checks on prices/marks are recorded in the old verification receipt;
this review independently rechecked money, not all of those price-generation rules.
It did not independently reconstruct every signal or refit every model. Thus
"the reported arithmetic and archive check out" is supported; "every strategy
decision is independently proved correct" is not.

The two disclosed implementation errors were real: the inherited afternoon clock
blocked morning entries, and an inherited B post-decision overlay could change
custom exits. Accepted indexes select the corrected versions. Old files are
retained. Any future parity run must bind those corrected indexes explicitly.

## Why there is still no successor

**Capital was not the binding constraint in the tested sources.** EN421 passed a
conditional full-premium loss proof but added no campaigns. Releasing confirmed
principal is useful infrastructure for a genuinely active source; it does not
supply one. Do not spend another family loosening the same capital rule.

**Better instruments do not fix a bad entry.** SENSEX's active ITM lane added four
positive and five negative dates against its matched one-lot OTM ordinary lane.
Its ₹5,914.91 / ₹4,637.14 result becomes −₹1,716.01 / −₹2,978.23 without its best
two dates. Its independent delayed-entry stress is negative. That is a useful
change in monetization, not a forecast proven to work broadly. The ordinary
NIFTY ₹91,890.60 control has ₹19,750.31 marked drawdown and only ₹326.15 left
without the best two dates. Its extra rupees primarily demonstrate exposure.

**The "small-move" target was often large for an ITM option.** A new descriptive
count of the existing EN423:0003 labels (0.5 premium-reserve R target, 35% premium
stop, 20 minutes) finds:

| NIFTY one-lot instrument | Ordinary fills | Target exits | Loss exits | Time exits | Median full reserve |
|---|---:|---:|---:|---:|---:|
| Original OTM | 9,050 | 1,696 | 5,036 | 2,318 | ₹817.81 |
| One strike ITM | 13,337 | 910 | 2,454 | 9,973 | ₹5,434.89 |

About **74.8%** of these ITM fills time out; only **6.8%** reach the target first.
The typical ITM ticket requires roughly ₹2,700 net for a 0.5R target, compared with
roughly ₹400 on the OTM ticket. These are overlapping, already-exposed grid labels,
not independent funded trades or results of a new strategy. Targets also change
path survival and the entry-price distribution. They do not show that reducing
the target will improve net; a frequent small win can still lose to larger stops.
They do show why premium percentage is an unsuitable universal definition of a
"small move" across different instruments.

The ITM TIME outcomes average **+₹37.00 ordinary / −₹55.66 adverse**, with medians
**−₹47.71 / −₹129.70**. Merely waiting longer or ignoring timeouts has no established
edge. The next step must couple attainable net reward, adverse path and timing.

**One planned model could not train by construction on its source.** In every
eligible rolling window EN431 had at most **26 NIFTY nonempty source dates**, versus
40 required fit-plus-calibration dates. The maximum training-action count in the
same check was **130**, versus 300 required. SENSEX maxima were 13 dates / 30 actions.
This is a support/design limitation, not a failed trained path forecast. The prior
plan should have identified that before allocating the family. Dense training may
test a different hypothesis; it cannot be called a successful refit of EN431 or
turn correlated actions into independent dates.

**The economic model discards some useful distinctions.** `forecast39.py` computes
value as class probability times a fit-window mean rupee payoff for each class.
Those class means do not themselves vary with the current ticket, displacement,
remaining time or expected execution. Predicting TARGET/LOSS/TIME a little better
need not rank their conditional rupee payoffs correctly. This is an explicit model
assumption, not evidence of a coding bug. EN439 tests it against direct conditional
net values and the original model, with the same action outcomes.

**The integration result was a fallback, not a tested smart controller.** EN435
needed at least 20 funded dates and 10 newly positive dates within 60 prior dates,
plus 20% outperformance of its source control. No parent passed. The six proposed
controllers were therefore not compared as functioning integrated policies. Sparse
support should be checked before allocation; a portfolio auxiliary also need not
beat an entire rare-tail book to have incremental value beside it.

**Coverage and verification still limit conclusions.** Four families were blocked
by absent next-expiry, received-depth, constituent or official-news inputs. Morning
studies cover 151 NIFTY dates through 2025, not NIFTY 2026 or SENSEX mornings. Full
independent forecast refits and named old-source/shuffled controls remain open.
Neither count these as tested economic failures nor silently close them.

## What to preserve

1. Exact B as a separate rare-tail reference; do not impose small targets on it.
2. The full-premium EN421 capital invariant, actual-cash checks and quarantined
   same-day profit, with its stated fee/credit/execution assumptions.
3. ITM affordability and source-specific behavior; NIFTY and SENSEX are not one
   interchangeable market. Normalize for research, then validate dated contracts.
4. Cost-aware entry, no-chase controls and genuinely later fills. There is no proof
   that paying any price quickly is better than declining a bad trade.
5. Correct explicit clocks/exits, immutable superseded attempts and source parity.
6. Separate moderate-move and convex-tail objectives, and evaluate their shared
   cash account rather than summing independently reset books.

The central design change is to ask **which feasible action has positive net value
from this state, before the adverse path or costs consume it?** Neither more risk,
more signal counts, nor hindsight multipliers answers that question.
