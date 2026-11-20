# Round13 implementation contract — before candidate scoring

Owner authorizes EN146–EN155 and up to five useful extras. Implement all ten
proposed grids124 cells plus EN156–EN16038 cells,162 nominal cells total.
Do not change the proposal, old frozen policies/results, Production, normal
F&O, E03.2/EN55 registrations or input data. All dates remain studied evidence.

## Extra slots, fixed before money

-EN156: base S/T ×net profit goal{.25,.5,.75,1.0} of initial full-premium/fee
 reserve =8 cells. Sell all only on current net liquidation value reaching
 that goal; native stops/target100/hold12 remain. Contrast premium targets and
 unchanged base; no guarantee fill remains profitable. Tests cost/whole-lot
 effects rather than asserting a fixed40% premium exit works.
-EN157: base S/T ×prior exit-capacity lookback{5,10} ×volume statistic{minimum,
 median}=8. Cap intended lots by20% of that past minute volume in shares,
 whole lots, at most native lots/3. No valid lookback means no entry. This is
 a liquidity-risk quantity policy, not a directional predictor. Show inert cases.
-EN158: base S/T ×maximum extra entry premium{0,.5,1} times the observed
 round-trip cost per share=6. Cap the native intent limit, never raise it or
 increase lots. Compare identical submission/arrival without the cap and
 report missed winners. M studies are next-bar price-cap tests, not measured
 latency or passive fill claims.
-EN159: base S/T ×second-admission rule{FIRST_ONLY,DENY_AFTER_PROFIT,
 STOP_RECLAIM}=6. FIRST_ONLY prohibits another funded parent; failed first
 submissions still follow the native two-submission budget. DENY_AFTER_PROFIT
 blocks a second entry after positive closed net. STOP_RECLAIM restricts a
 same-direction retry after STOP/STRUCTURE to a fresh native signal and signed
 futures reclaim above its original decision level by.5 entry noise units.
 Opposite directions/other exit reasons retain native rules. No third admission.
-EN160: price-only B1 ×profile{BANK12,THESIS,TRANSMISSION,STALL,COMBINED}
 ×lots{ONE,NATIVE}=10. All start from the B1 bank100/hold12 contract, retaining
 its own signals, fees and native parent room. Fixed overlays use EN155's
 central constants. Separately retain literal B1 native controls. This tests
 management transport without inventing missing SENSEX OI; no combined-book sum.

## Architecture and clarifications

round13/data13/families13/policies13/engine13/fine13/provisional13 plus
run13/test13/verify13/report13. Reuse shipped/pinned E03, selector, fee,
reserve, stop and target functions. A versioned bar engine delegates policy
decisions and entry/open/exit callbacks. Hooks-off S/T/B0/B1 must reproduce
archived daily cashflows/ordinary/adverse/catastrophe receipts and wallets.
New economic signatures omit parent wrappers, labels and exit-reason names.

M primary studies preserve matched bar-fill proxies; no sub-minute claim.
The common fine executor instead processes completed observations chronologically,
uses only post-arrival volume, carries fractional participation credit for at
most60seconds in a pending order and consumes it once. Missing samples add no
credit; credit is discarded at order completion/cancel/deadline. Same executor
for every fine candidate/control. Orders enforce limits and whole lots; state
is JSON-serializable. It remains a volume proxy, not exchange depth or queue.
Provisional shipped E03 evaluation rebuilds features from a true partial-prefix
tape, using last-completed-minute OI. Component/tape tests cannot establish
historical profit when the source/volume-unit gates are unavailable.

EN147/150 need20 source-qualified synchronized expiry sessions plus complete
candidate discovery and validated volume units. Existing archive supplies only
two funded NIFTY option-second days, so market scores stay SOURCE_GATED. EN154
requires dated weights/stock tapes absent here. Implement/test their causal
signal/order components and retain all cells as unavailable, not hypothetical P&L.
No data acquisition or recorder changes. Historical EN137/142 conclusions remain
blocked for pure timing attribution; this turn does not overwrite old scores.

M decisions read completed bar i; fills occur no earlier than bar i+1. Entry
futures/mid proxy uses actual fill-bar OPEN, not its future close. Entry noise
uses30 changes ending before the decision bar, median absolute/0.67449 times
sqrt12 for management; EN146 scales by minutes remaining to15:30 for this
matched pre-close horizon. This uses the prior archived verified pre15:30
session contract, never authorizes later sales. Missing/zero required features
produce declared fallback or source rejection, recorded independently of P&L.

EN146 scores affordable OTM contracts by normalized distance, then friction/
reserve/strike ties. All-negative forecasts are irrelevant: this is scale
selection, not prediction. Keep native room/lot caps and limit sizing.
EN148 tapers only from prior closed-wallet drawdown; original hard halt survives.
EN149 controls use the held option's own30-change scale, no put sign inversion.
EN151 carries signed supportive J observed after entry, requires nonzero actual
OI changes, and two successive valid deteriorations; missing resets its count.
EN152 ordinary least squares on20 prior changes with intercept and signed-delta
clipping, MAD residual floor one tick. Features never fit the evaluated hold.
EN153 strict efficiency threshold; zero path means efficiency0, as proposed.
EN155 seven nonempty masks with fixed central components, not result-selected.

## Data and scoring

Old197 NIFTY/63 SENSEX tapes are source/data-hash pinned. EN160 may additionally
use the24 strict transport dates already admitted in round12; deduplicate only
for a separately labelled extended SENSEX cohort, retaining old-only results.
No unseen/prospective claim. S/T/OI cells remain unavailable on SENSEX.
Price-only transport has explicit NaN OI fields. No silent replacement by B1.

Before score: all nominal/control bindings, source and activation preflight,
lot geometry under brakes, duplicate/inert diagnostics, predecessor parity,
cash/fee/partial/delay/restart/prefix and full-pipeline synthetic tests. Archive
any failed preparation with its correction. Commit immutable source/data/
procedure freeze before outcome scoring. Checkpoints make interrupted execution
recoverable without parameter tuning or deleted start markers. Score once per
frozen configuration/scenario. Verify events/fees/reserve/wallet arithmetic,
sample fresh reruns and independently derive proposal nomination gates.

Report ordinary/adverse/catastrophe independent results and ordinary/adverse
continuous wallets; corrected native E03.2/EN55 references; same-date paired
differences, best1/2 and best-improvement1/2 removed, recent40, source gaps,
changed economic decisions and capital/affordability effects. At most two
unique forward nominations; no Production promotion or pass-rule relaxation.

Maintain guide/plan/checklist per commit, atlas regeneration and immediate
commit consistency checks, preserving other agents' dirty tails. Rollback is
research commits only, no book migration. Deliver ANATOMY13/COMPONENTS13/LESSONS13,
all-cell ledgers, exact provenance and clear failures/inconclusive cases.
