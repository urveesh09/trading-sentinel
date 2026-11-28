# Authoritative candidate amendment, 2026-11-28

Read this before the [EN516–545 specification](../2026-11-27-expiry-en516-plan/FAMILIES46.md).
The owner's latest instruction takes precedence over the older candidate
caps and floors. Earlier manifests, scores and exact controls remain intact.

## Capital contract

* Start with 30,000 own cash. The shared all-in loss allowance is at most
  10,000 per session, further limited by actual spendable cash.
* No fixed 2,500 maximum for an initial P21 purchase or addition. A qualifying
  initial purchase may reserve almost the entire remaining allowance, leaving
  no room for an add. Or it may deliberately reserve a fraction for later
  entries/additions. The allocation is part of the frozen candidate policy.
* Remove inherited candidate one-/three-lot sizing clamps, one-third-free-cash
  and per-sleeve fixed ticket clamps, including the late-branch one-lot clamp.
  Actual whole lots, quote/declared capacity, available
  cash and the session reservation still limit quantity. One-lot mechanics
  controls remain explicitly labeled controls, not default limits.
* No static 22,000 or 20,000 lifetime cash floor in the revised candidate.
  If opening spendable cash is 30,000 and allowance 10,000, the session's
  full-loss boundary is 20,000. If a later session opens at 27,000 it is 17,000,
  not a hidden 22,000 admission brake. No borrowing or automatic top-up.
* Confirmed losses, open full-premium/fee exposure and pending reservations
  consume the shared allowance. Unfilled targets and assumed stop fills do
  not replenish it. Keep FIFO confirmed-principal release and the defined
  realized-profit quarantine; losses are not forgiven by subsequent wins.
* Preserve the 50% realized profit sweep at session boundaries. The retained
  half may grow the next session's wallet, but does not automatically increase
  the 10,000 session ceiling. Avoid double-counting a profit already segregated
  by the ledger. Record actual wallet, available cash and sweep separately.

The maximum is full option premium plus all permitted costs under the declared
tariff. Spending 30,000 on options with a planned 10,000 stop does not establish
a hard 10,000 loss limit. Missing or gapped exits can lose the premium. A reserve
based on an unverified tariff remains a modeled bound, not certified broker cash.

## Changes to the existing thirty families

The amendment applies to every new-candidate path in EN516–545, including C0,
P21 expression, selection labels, initial sizing, additions, portfolio cash,
stress arms and reached-position labels. Do not change only a display field.

| Existing instruction | Revised effective candidate instruction |
|---|---|
| C0 initial reserve <=2,500 | <= allocation from remaining shared session risk/cash |
| C0 defaults to one initial lot | Whole-lot quantity from the registered allocator; one lot is a diagnostic control |
| Primary permanent 22,000 floor | Session opening cash less that session's funded loss allowance |
| Optional permanent 20,000 floor | No permanent floor; 20,000 is only the initial 30,000-minus-10,000 arithmetic boundary |
| Old P21 initial_cap/add_cap=2,500 | Effective per-intent allowance from the shared ledger, initial and add consume the same pool |
| Inherited one-/three-lot or one-third-cash clamp | Remove in revised candidate; retain physical and shared-risk limits |
| One-second work only if Q exists | S supports causal signal/decision and declared trade-bar execution bounds; Q supports separate depth execution |

Keep source logic fixed for the capital-only contrast. If changing affordability
changes contract or source-dependent economic gates, report this selection
effect, not just unit scaling. Preserve the original OI, directional, late
own-option/futures and warmup dependencies unless a separate family changes
them. The outer plan-map cap is ignored by some ancestor reference branches;
prove the original picker and quantity allocator received the revised allowance.

The existing six-attempt/one-active-campaign mechanics, TTL, calendar, mandatory
flat and no-margin rules remain unless a separately registered family changes
them. No requirement to use all risk or trade every expiry. Every new source
in one simulated account shares the same allowance, not 10,000 each.

## Study profiles, not outcome-selected risk

EN546 registers three allocation profiles: full remaining allowance upfront;
half remaining allowance initially with the rest available for supported adds;
and a calibrated bounded fraction only if earlier independent evidence supports
it. The latter stays unopened without calibration. A 50% fraction can equal
5,000 on day one; that is a policy fraction, not another universal ticket cap.

Legacy 2,500/fixed-floor P21 is retained solely as an exact comparison. Equal
quantity, equal reserve, changed-expression and full-wallet comparisons answer
different questions. More profit caused by more exposure is not new information.
No new profitability is asserted by this amendment.

Known consumer traps include `data18.plans`' literal 2,500 room calculation,
its one-/three-lot replacement, `intent44.CAP`, original per-rule day budgets
and slot fractions, the delegated reference map, and engine initial/add sizing.
The late one-lot policy and daily source loss switches must be audited too.
These files are unchanged historical evidence; the new adapter must expose
and replace their effective economic contracts without silently editing them.

## One-second evidence

The retained November 24 and 25 Dev snapshots contain genuine `1second`
history. Use it directly for supported causal observations and faster decision
experiments; do not require a fully populated trade every second before any
experiment can start. Completed requests, returned seconds, last-trade age,
fresh quote age and missing windows are separate evidence fields.

Some earlier native research already used these second bars. The new work is
not their first use. The important correction is that scarce received Q does
not prohibit every S-based timing/decision study. Use the appropriate fidelity
and limits rather than either excluding S entirely or mislabeling it as Q.

An absent historical second may have no reported trade; it does not prove the
last observed price remains executable. For S replays use explicit as-of age
limits, interval availability, strictly later observed fill candidates and
conservative/alternative intrabar bounds. One-second OHLC has no bid/ask depth,
order receipt time, queue priority or guaranteed subsecond executable path.
Do not synthesize Q or claim measured broker latency from S.

Earlier loaders kept NIFTY November 23 and SENSEX November 19 reserved. This
change inspects their metadata/counts only. Before later scoring, record the
owner's authorization, exposure ledger, strategy freeze and exact scoring
scope. An old reserved flag alone does not establish that no prior report has
ever exposed those dates; default historical status is development evidence.

No new Breeze calls, source-download edits or Production recorder export is
needed for the inspected Dev snapshots. Follow the appropriate download skill
only if a later task actually acquires missing candles.
