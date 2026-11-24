# Shared implementation and evaluation contract

This is a proposal, not a source freeze for execution. The later developer must implement,
test, bind effective settings/dependencies/data and commit an executable freeze before any
new financial scoring. New scoring is not authorized or reported by this proposal itself.

## Keep the useful parts and identify what changes

L means frozen EN275:0005, h3 impulse, 0.60 trend-state gate, 1% initial buy cap and native
LEASE exits. P means P21. C means EN287:0004, the two-minute local-response cost gate with
1.5 round-trip-cost hurdle. A means EN298:0005, one paid same-contract lot at 0.5R0.
The original R0 is actual initial premium plus reserved fees, frozen for the campaign.
Use the exact archived functions/settings; these descriptions are not replacements for them.

Do not replace this parent with native E03.2 when showing an improvement. Report native
E03.2 and P21 as secondary references, with their actual allocations and controllers disclosed.
The old h2 replacement and EN292 EARLY outputs remain immutable. Corrected LEASE_V2 is the
integration control. A raw detector event, routed plan, order intent, campaign and funded day
are different units. Give each a stable ID and show their links.

The code targets are research modules alongside round27/28, not runtime engine.py, scheduler,
live books, broker methods or normal F&O. Reuse the frozen signal/fee/lease primitives and
introduce explicit hooks for the new hypotheses. No monkey-patch may change a reference arm.
List every overridden function and effective setting in the executable manifest.

## Money and risk

- Starting wallet is 30,000 rupees. Aggregate day authorization is at most 10,000, using own
  cash, fully paid long options and whole lots. Reserve full premium, buy charges and the
  maximum possible exit-order charges for every live or pending buy. A stop is not the reserve.
- Preserve cash/3 and the comparator's existing day-budget controller unless a family explicitly
  studies a matched controller. The owner's 10,000 permission is a ceiling, not a required bet.
- Cumulative day authorization cannot be recycled after a sale, including a profitable sale.
  Pending order reservations release only after a confirmed cancellation or reconciliation.
  No short options, financing, top-ups, vault withdrawals or separate hidden index wallets.
- Marked profit is not cash. Any order that increases exposure needs paid premium plus charges.
  Maintain original campaign R0, per-tranche cost basis and peaks; additions never reset loss
  history, hard stops, time age or day accounting.
- Fixed order brokerage is once per order ID, including partial fills of that order. A new sell
  order costs again. Aggregate same-order fills correctly. Serialize order IDs, consumed quote
  quantities, charges, pending exits and outbox state across restart. Do not multiply whole-order
  brokerage by lots merely because the reserve conservatively allows one exit order per lot.
- Preserve the existing 50% cumulative-profit-peak sweep and its nondecreasing protected vault.
  Do not describe that as withdrawing half of each winner. Report wallet, vault and combined net.
- A 10,000 daily cap can coexist with drawdown greater than 10,000 over several expiries. The
  PROTECTED cash floor is a capital contract under complete reserves, not a probabilistic
  guarantee of profitable or uninterrupted trading.

## Clocks, opportunity ownership and safety

Use completed candles only. Minute decisions fill no earlier than the next bar under the
declared proxy. Native one-second data retains source and availability times; second counts
are not quote freshness or exchange queue evidence. For a quote replay, apply arrival latency,
freshness, lot/depth capacity and unfilled cancellation behavior explicitly. No high/low touch
establishes a resting-order fill. Missing depth is UNAVAILABLE, never free liquidity.

Original P0 remains fixed for a buy limit. Repricing is allowed only when the spec creates a
new causal decision, and must have its own ID/time/reason. A signal refused on price is not
automatically the same as a signal blocked by another held position. No future outcome may
choose which one to retain. No use of an arrival candle's close to cancel a fill at its open.

Hard stops and pending terminal exits take priority over adds/promotions. Preserve the inherited
15:14 flat request, tighter dated session cutoffs, expiry identity and unavailable-price handling.
An entry halt never disables exits. Missing exits stay pending; report assumed settlement
separately and reserve the full unresolved loss. No expiry/auction fill is invented after close.

For EN299 and dependent multi-campaign families, deterministic processing is exits, reconciled
cancellations, initial P21, initial L/auxiliary, then additions. Each stream keeps independent
detector/refractory state. One stream's rejected signal cannot reset another's detector.
Same-contract campaigns share one market's depth; position ownership cannot double its capacity.
Two concurrent campaigns is the maximum in this proposal. Daily attempts/filled campaigns are
counted explicitly; an add is not a free new campaign and a queued intent reserves a pending slot.

## References and comparator corrections before scoring

1. All extensions OFF must reproduce frozen L/P/C/A financial events, groups, exit reasons,
   marks and wallet paths in every model, not just total P&L. Corrected EN292 must match LEASE_V2.
2. Keep ordinary, adverse and catastrophic anchors/limits/fees explicit and consistent across
   arms. A more adverse fill model can improve a tight-limit strategy by refusing losing orders;
   label that selection effect, not better execution. Analyze common funded and exclusive cases.
3. The old UPFRONT_PLUS1 comparator can trim the extra lot back to the initial 2,500 cap.
   Build a new, separately named V2: calculate base affordable quantity q, grant enough room for
   q+1 lots under the common fill limit and charges, at most 5,000 and the actual remaining day
   budget. Revalidate q+1 at send/fill. If it cannot fit, call it infeasible; do not quietly run q
   and claim equal deployed risk. Never overwrite the old control or its ledger hashes.
4. The adverse-only headline in LESSONS28 does not describe ordinary continuity for A. Include
   the FINDINGS29.md disclosure in new reports. Do not rewrite old frozen source/results.

## Phase zero: distinguish a usable idea from an inert cell

Before financial results, test rule geometry on synthetic paths and count real trigger opportunities,
whole-lot affordability, unavailable data, changed actions and exact aliases. Keep activation-only
receipts free of P&L fields. For dependency-heavy rules, show each necessary stage: cue, gate,
capacity, intent, partial fill, confirmation, exit. If no actual cases exist, report INERT or
UNAVAILABLE; do not enlarge thresholds after observing profits. Declare any pre-score support-only
amendment, its reason and both old/new grids before creating the executable freeze.

Mechanics acceptance includes no future-data influence (truncate and perturb future tape), fee
pooling, gap through stop, no sellers/bids, one-lot banks, concurrent same-contract depth, cancel/fill
races, two indices sharing risk, pending-exit priority, restart at every new state transition and
no duplicate event/quote consumption. Verify cash and risk invariants after every event.

## Required score and diagnostic panel

All existing 197 NIFTY sessions and the prior SENSEX cohort are already exposed. Three native expiry
days are also development data. OI availability is separately declared. Minute contracts use the
prior normalized-lot research convention unless an independently verified dated master is supplied;
never call those prices/quantities a historical broker-tradability proof. No new data is acquired here.

For every family/control publish all cells, unavailable/inert cells and failures. Every supported
cell gets ordinary/adverse/catastrophic, initial-only/add-only/joint delays, sell delay, spread and
no-exit stresses. Quote-only cells without qualifying packets remain unsupported. Do not substitute
unrelated Nov17 packets for a signal that was absent that day.

Report per-index/year: sessions including zero days, raw events, plans, funded campaigns and dates,
winners/losers, gross/fees/net, best-two-expiry-day removal, concentration, maximum committed risk,
cash/vault, continuous marked and closed drawdown, first halt and zero-budget dates. Show both
fresh 30,000 independent sessions and one chronological wallet from the original cohort start.
**Continuous 2026 per fill model is mandatory**; fresh-session 2026 cannot conceal earlier depletion.
Do not pool SENSEX and NIFTY independent profits as a shared account. BOTH needs the actual joint
scheduler/cash/risk replay, including ties and overlap.

Changed-campaign attribution splits saved losers, removed winners, resized common trades, new trades,
delayed trades and displaced trades. Every new-entry family also gets activity/time/capital-matched
random-side or random-veto controls, with seeds fixed before money. These are diagnostics on exposed
history, not fresh p-values. More permutations do not create an untouched sample.

Independently rebuild every financial ledger from fills, fees and risk events, including controller,
sweep and floor arithmetic without reusing their production functions. Restore/hash every archive;
sample complete fresh-process reruns across families and boundary cases. Run the full stress panel,
not only the new cells' unit tests. A verifier defect gets a versioned repair, failure log and exact
scope; no silent replacement of a frozen verifier. Passing verifies mechanics, not profitability.

## Selection and work order

First implement EN299's multi-position mechanics with exact one-position parity; it enables only
the families that need overlap. Financially prioritize EN302 and EN308, then EN312 and the fixed
EN313 ablation: small mechanisms with known parents and a newly exposed wallet-path weakness.
Next investigate EN301/306/307 opportunity timing, then EN303/304/305 and 311. EN300/309/310 require
particular capacity/arrival/banked-profit support; their activation/data findings remain useful if
not financially testable. Do not add a model selector trained on this round's winners.

Retain prior research-method gates, including positive untouched net, best-winner removal and DD
limits before any future promising designation. These dates cannot satisfy the untouched gate.
Screening should prefer improvements across both ordinary/adverse continuous paths, including 2026,
over improvement confined to one model's extra refusals. Reject false equal-risk comparisons and
dominated configurations. Catastrophic loss/no-exit behavior remains visible even for a promising
screen; it cannot be described as robust profit if it is negative.

At most two distinct mechanisms may later be prospectively registered, with exact hashes, dates,
data/fill evidence and unchanged rules. Registration/support requirements must be fixed before the
first new expiry, and underpowered outcomes remain inconclusive. No automatic live promotion,
size increase or deployment. A proposal can honestly fail to yield any candidate.

## Rollout / rollback

This proposal changes research documentation and attribution helpers only. No configuration,
database migration or runtime behavior changes. Future implementation stays isolated in Dev,
with new manifests and ledgers. Rollback is to disable the new research configurations or revert
only their commits through normal Git; do not reset shared uncommitted work. Production and
normal F&O stay untouched. A separate request and GitHub path are required for any deployment.
