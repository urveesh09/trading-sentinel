# Research contract for EN329–EN338

## Status and objective

This folder contains a **plan and counts-only data audit**, not implementation or
strategy scores. All prior197 NIFTY sessions and previously examined SENSEX dates
remain development data. The November25 ZIP is a new artifact, not automatically
a new holdout:some dates were examined earlier at coarser resolution. Record an
exposure ledger per date,artifact and result before scoring. Prior prices,plans
or outcomes known to any of these research rounds prevent an untouched claim.

The target is positive net payoff with lower or tolerable losses,not guaranteed
profit every expiry. The next families must distinguish entry selection,prices,
management,size,controller and portfolio effects. A wallet or daily risk allowance
is not an expected return. No algorithm can promise to recover the best trade
visible only after the day ends.

## Baselines and fair comparisons

Bind frozen sources/settings/data of native E03.2,P21,L,C+A protected, B,EN325:0003
and EN327:0009. Reproduce archived complete records before extension. Separate
names and indices;do not equate B with the deployed system. Primary alpha/management
comparisons use B's2500 initial cap and conditional single-lot2500 add cap. New
entry sources run independently first,initial2500,no adds,with native exits and
paired named management controls. A5000 reference is a separate capital contrast.

Ordinary,adverse and catastrophic models must run as complete stateful books.
Different limit fills can admit different trades;adverse totals may therefore
exceed ordinary totals without an arithmetic error. Disclose this rather than
select whichever model looks better. Preserve source contracts,slots,cutoffs,
detector states,rounding,fees and missing-data policy of each reference.

Report exact LEGACY and PROTECTED chronological wallets for every size/add/portfolio
contrast. A protected candidate cannot be compared only with a halted legacy
reference. Include independent fresh-session results separately;never compound them
as a continuous wallet. Unresolved carry can prevent new entries;do not invent
settlement cash or silently reset it to restore activity.

## Cash and risk

- Start with30000 own cash. Aggregate authorization never exceeds10000 per day,
  and must also fit current cash,one-third cash and the frozen controller.
- PROTECTED uses the exact nondecreasing22000 floor with25% profit-peak ratchet;
  initial available authorization is8000,not an automatic10000 spend.
- Keep the existing50% cumulative-profit-peak vault sweep. Report spendable wallet,
  vault,combined profit and marked drawdown separately.
- Reserve full premium plus entry fees and maximum exit-order fees at the order's
  capped price. Whole lots only. Pending orders reserve cash and slots. Exits,
  cancellations,partial fills,fees and risk consumption persist across restart.
- No borrowing,naked/hedged short options,top-ups,averaging into losers,unfunded
  additions or recycling realized sale proceeds into the day's consumed risk.
- Entry halts never halt exits. Stops are instructions,not guaranteed prices.
  Preserve15:14 flattening requests or any tighter dated contract rule;no invented
  after-close sale. Separate actual modeled fills,assumed valuation and unresolved loss.

## Supplied evidence and eligibility

The archive audit binds17 ZIP members,3,806,684 native rows and220 independently
recounted instrument masks. Sessions:Nov9 NIFTY,Nov12 SENSEX,Nov3 NIFTY,Nov5 SENSEX,
Oct27 NIFTY. Three sessions have complete request windows,none has a complete
second grid. Oct27 lacks requests for40 of42 options;Nov12 has an unfinished
option request interval. Missing grids are not zero-volume fills.

The owner-supplied SQLite snapshot is immutable/read only in Dev. Do not point
adapters at the downloader's live database. Compare revisions and overlapping
keys with full-seconds-20261124.zip before any union;do not silently prefer the
newer price. Keep both archives and their hashes. Source expiry/strike metadata
does not independently verify dated lot/tick/exchange-calendar identity. Bind
dated exchange/master evidence before claiming historical broker tradability.

**Two evidence lanes:**

1. Native-second OHLC: suitable for causal path and bar-execution sensitivity.
   No actual bid/ask depth,receipt time,queue position or proof of a resting fill.
   Verify whether volume is per-bar or cumulative and its lot/share units before
   applying participation rules. Otherwise execution capacity is UNAVAILABLE.
2. Already authorized received-depth exports: actual quote receipt/age/liquidity
   observations,still counterfactual modeled orders,not broker fills. Do not
   acquire/export more Production data under this planning task.

One-second OHLC cannot determine high/low order within that second. Decisions see
only complete candles. No same-candle-open fill after observing its close. A
marketable bar proxy uses an actual later eligible open inside the fixed limit;
low-touch alone does not prove a passive fill. Ambiguous intrabar stop/profit ties
favor the adverse path;report unresolved cases. Quote fills instead walk eligible
post-arrival depth exactly once,including partial lots and fees under their contract.

EN329 preserves parent's minute policy inputs and changes execution only. Other
new fast families use their specified two-second age bound. Sparse futures candles
mean no observed trades,not proof the live feed froze. With this bound,pre-exit
SENSEX futures observation coverage is5.7% onNov12 and15.8% onNov5;NIFTY is84.1–90.4%.
Do not loosen freshness after looking at profits. Every event needs valid inputs;
full-day classification/qualification needs at least80% input-clock coverage plus
complete required request windows and scored-contract evidence. Below that,report
covered intervals as PARTIAL and do not compare the partial total to full-day P&L.
Calendar,opening carries,quote depth and dated master limitations are separate.

## Before any financial score

1. Implement in a new Dev research folder,not by editing any frozen parent.
2. Build62 primary cells plus named controls from grids32.json. Verify identities
   and all effective settings. No hidden auto-selection from this plan's cells.
3. Reproduce archived references with complete trades,fees,marks and wallet paths.
   Reproduce new-data baseline intent clocks before candidates. If it is a new
   adapter rather than a true parity target,label that boundary explicitly.
4. Counts only:episodes,eligible inputs,raw/routable events,contracts,affordability,
   intents,fills,exits,adds,changed actions,aliases and gaps. Zero/unavailable is
   not an invitation to alter the grid. Check algebraic limits and time units.
5. Mechanics:future perturbation,missing/gap inputs,both directions,empty/funded
   days,reduced cash,each fill/delay/controller arm,one/multiple lots,hard exit,
   pending failure,restart at each transition and actual archive-worker roundtrip.
6. Freeze source,inputs,dependency versions,coverage,calendar,masters,fees,settings,
   controls,all statuses,stress panel and decision rules in Git before money.
   Preserve count-only receipts and declare any preliminary price/P&L exposure.
   A later bug correction is versioned;old attempts remain. Reuse completed valid
   evidence by full hashes,never selective financial retention.

The owner explicitly requests family variation screens,so the earlier general
two-candidate limit is not the size of this development grid. Its protection still
applies to prospective selection:register **at most two fixed candidates** for
genuinely future evidence. More development variants do not create fresh trials.

## Scoring, inference and acceptance

Evaluate each available cell once on the declared cohorts. Keep NIFTY/SENSEX and
full/partial data separate. Earlier years without seconds or morning chains are
UNAVAILABLE for those hypotheses;do not synthesize seconds from minute candles.
Minute-compatible components still receive the entire exposed multi-year panel.
Any chronological model calibration uses strictly earlier expiry days,not random
bars from the same future day. Purge overlapping outcome windows across splits.

Required reports:per-date/year/index results,zero-trade and missing days,signal-to-
fill funnel,gross/all charges/net,worst committed premium,fees per order,marked
and realized drawdown,wallet/vault/halts,campaigns/winning dates,age/latency and
new winners/losers/saved losers/lost winners/changed size/changed exits. Show common
trades and exclusive fills;concurrency can alter the whole book. Preserve all
tails;remove best one/two **dates** only as concentration diagnostics.

For each cell compare against the matched reference,one-lot and native-size views,
and named random/time/fixed-exit controls where applicable. Whole expiry dates are
the resampling unit;trade-level bars are not independent samples. Exact aliases
count once for inference. Use deterministic seeds,at least10000 date-block bootstrap
replicates and max-statistic randomization across the complete declared family
grid where exchangeability is supportable. Record raw and adjusted comparisons.
Calibrate false-alarm rates on independent skewed/null simulations first. If null
assumptions fail,use descriptive intervals only;do not label significance.

Fewer than10 distinct changed expiry episodes is insufficient support for a robust
improvement label. Do not lower that floor. A development lead must improve both
ordinary/adverse continuous net at matched exposure and remain positive without
its two best dates. For a year with at least10 funded dates in the union of its
candidate/control books,require candidate net≥0 and candidate-minus-control net
≥−max(500,10% of absolute control net). Years below that support are explicitly
inconclusive,not green passes;their losses are still fully reported. Marked
drawdown must be≤max(1.25times comparator drawdown,500). Also show
1/3/10/60second arrival stress,joint buy/sell delay,spread/participation stress,
no-exit/full-premium loss and restart behavior for all supported primary cells.
These screening conditions cannot qualify already-exposed history as prospective.
No strategy can be called better in all years when those years are unavailable.

Independently rebuild every cash/fee/inventory/reservation/mark/wallet path and
all actual packet fills. Recheck source event maps separately,run fresh-process
samples across every family/index/scenario,and restore/hash every archived ledger.
Do not call shared helper use fully independent;state reused boundaries. Publish
component and changed-campaign anatomy plus actual failures. Full runtime tests
are required if runtime sources change;research-only work needs the scoped tests
and financial reconstruction. Tests passing never establishes profits.

## Completion and promotion boundary

This planning task finishes after the archive audit,ten-family specification,
source notes,grids,validation receipt and guide/plan/handover updates are committed.
No strategy has been scored here. Implementation/scoring belongs to a new immutable
run using this specification. No Production,normal F&O,shipped E03.2/EN55,configuration,
migration,API allowance,push or deployment changes are authorized by these artifacts.
