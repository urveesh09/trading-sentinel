# Are we going in circles?

**Partly, yes.** Mechanics and measurement improved, but the number of family names has grown faster than the number of independent information sources or economically exercised policies. I designed some of those dependencies. Treating a blocked descendant as another failed trading experiment exaggerated the breadth of the search.

Reviewed baseline: Dev `8fcef4e5`, 2026-11-27. Sources: [accepted predecessor](../2026-11-27-expiry-en446/REPORT.md), its source and both immutable archives. This is historical research review, not a Production-performance audit.

## What was independently checked here

[review42.json](review42.json) verifies all 79 delivery-file hashes and both archive hashes. All 216 unique members decoded, covering 257 named files. A separately written cash traversal checked 144,288 order cash steps, 349,558 daily cash records and 8,934 path sums. These deduplicate/revisit different saved structures from the original audit; counts are not an attempt to repeat its price reconstruction. The 23 existing mechanics tests passed again, including 19,515 independently reconstructed transitions over 1,200 seeded capital sequences.

No new candidate was scored. This review did not independently refit every model, reconstruct every signal or price every order. Prior disclosed missing controls remain missing. See [commands and limits](COMMANDS42.md).

## What the 88-cell headline means

| Stage | Registered cells | Interpretation |
|---|---:|---|
| Quote-data blocked | 12 | No economic verdict on those strategies |
| Parent economic gate blocked | 12 | Contract/menu/quantity feasibility, not funded payoff tests |
| Comparator repair | 6 | Necessary validation work, not six new information sources |
| Hindsight ceilings | 6 | Diagnostic bounds, never predictive strategies |
| Other supported stages | 52 | A mixture of funded replay, calibration failures, sparse states and aliases |

Thus at least 36 cells were not independent new trading-policy tests. The remaining 52 are not automatically 52 independent effective policies either. Exact duplication and related features reduce the effective diversity further. This does **not** make failed forecasts profitable; it changes what we should learn from their failure.

## The SENSEX finding is a narrow hypothesis, not nothing

The 40-minute direct-net policy earned ₹6,850.66 ordinary / ₹10,640.57 adverse on eleven funded dates. Ordinary net without the best two dates is −₹1,592.87. Thirty ordinary campaigns paid ₹1,647.34 in charges; their fill-to-fill gain after modeled spread was ₹8,498. Most of the result is not simply a fee-accounting problem. Calls totaled −₹1,068.79 ordinary / −₹1,888.34 adverse; puts totaled +₹7,919.45 / +₹12,528.91. Those are descriptive side outcomes on exposed dates, not a license to disable calls or double puts.

The 20-minute direct-net policy earned ₹1,505.21 / ₹6,476.08 on four dates. Both horizons' **admitted** complete wallets exactly match their two-head EN450 counterparts, including both protected floors. The 40-minute ungated paths also match; the 20-minute ungated paths do not. [Independent alias receipt](component-checks42.json). Extra model interpretation did not demonstrate extra paid information.

The 40-minute ordinary model lost ₹3,853.67 on July 9 alone. Four of thirty ordinary campaigns and seven of twenty-two adverse campaigns had favorable underlying movement but nonpositive option net. A correct direction is insufficient, but it is also wrong to attribute every loss to theta or fees. Entry path, reversal and exposure matter.

## Model assumptions we should correct or challenge

**Shared linear heads are not independent information.** Ridge is linear in its response. With identical rows, weights, features and penalty, fitting two components and summing predictions is equivalent to fitting their sum. The review numerically verifies that identity. EN450 additionally subtracts a fill-weighted cost estimate, so universal equality to the direct-net forecast is not asserted. Separate heads may be useful for interpretation without expanding the predictive function class.

**The cost target has an extra spread cushion.** `learn41.component` defines gross from actual modeled buy-to-sell fill prices, so modeled spread is already paid. The two heads sum to that fill-to-fill gain. The forecasting branch then subtracts decision-time `action.cost`, which includes spread plus fees. A fixture shows the extra spread charge before calibration. This is a prediction-target mismatch or deliberate conservatism that must be named; it is not a cash-ledger double charge. Calibration offsets can absorb its mean, and the accepted books still need no numerical correction based on this fixture alone. Prefer direct-net targets; keep any extra cushion explicit and separate from the expected-net forecast.

**Side normalization imposes a useful but untested symmetry.** The DECOMPOSITION features contain signed moneyness and side-normalized index/futures moves but no explicit call/put indicator. A rising-call path and falling-put path can therefore look similar. Actual premiums may partly identify the side, but that is not the same as explicitly modeling physical direction or skew. EN464 tests this assumption chronologically, without hard-coding the retrospectively winning put side.

**The flat stress exposes deadline fragility.** A flat decision at 15:14 with a first possible delayed arrival at 15:15 cannot fill under a last-permitted-arrival limit of 15:14. That is an honestly reported unresolved case, not evidence that the signal has disappeared. Schedule deadline-aware liquidation earlier, then retest all gates and money. Missing bids can still prevent a sale, and earlier liquidation can reduce winners.

## What we should retain and retire

Retain the simplest direct-net 20/40-minute SENSEX policies as unproven reference hypotheses; exact B/L; full-premium/cash accounting; ordinary/adverse population attribution; one-lot research before sizing; complete losses/abstentions and causal clocks. Retain the historical persistent-trend/no-chase ancestry as a separate convex source, not something to overwrite with an ITM income policy.

Retire complexity that produced no distinct decisions: equivalent decompositions, unexercised priority aliases and repeated downstream grids behind a known failed parent. Keep their evidence, but do not spend another scoring budget on them without a distinct counterfactual and actual activation. Do not merge retrospective winning pieces simply because their historical totals look complementary.

## What changes next

The next plan has fifteen families but **only sixty primary variants**, with no automatic full rollout. It separates mechanism research from economic admission so a changed exit or contract can be evaluated even when the old parent was not a nominee. Positive research curves remain exposed counterfactuals; they cannot bypass admission for forward use.

It also introduces independent information questions—physical-direction asymmetry, diffusion versus jump state, component/sector innovations, received option quotes and timestamped events—rather than indefinitely optimizing the same side-normalized returns. Missing data block those specific questions before implementation expense. We do not call them trading failures.

Three successive well-specified candle information families that fail earlier-only ranked economics trigger a stop on further candle feature permutations. No automatic next round of fifteen is implied. At most two frozen prospective candidates can be nominated, and neither is guaranteed. A ₹10,000 risk allowance changes loss capacity, not the probability that a signal is right.
