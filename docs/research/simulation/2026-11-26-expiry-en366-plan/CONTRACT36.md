# Shared data, forecast, execution and capital contracts

These are proposal contracts. The developer must resolve implementation
ambiguities with count-only/mechanics evidence, record corrections, and freeze
the complete executable contract before reading any new performance total.
Do not silently turn an unsupported experiment into another version.

## Evidence and opportunity population

Reuse immutable audited Dev inputs from rounds34/35. Old minute cohorts are197
NIFTY and63 SENSEX dates; all are already studied. Native core is November3/9
NIFTY. October27 NIFTY and November5/12 SENSEX remain partial, separately labeled.
No new archive, provider, Production store or recorder export is accessed here.
No native P21 substitution, fictitious SENSEX OI or synthetic one-second history.

Create a dated opportunity population independent of whether another order
filled. The broad population is every three minutes from13:00 through14:57,
both long-call and long-put actions where a causal contract can be selected.
Also retain fixed EC2 episodes and B/MG/EN275 sources as named diagnostic or
matched-entry controls. No source episode is created or removed by a later fill.
Unselected, unaffordable, unknown, unfilled and abstained actions stay counted.

Initial contract selection reuses the actual original picker at a2,500 room
with contemporaneously available prices. Build and label the original,
one-strike-nearer and ATM candidate pool upfront at both2,500/5,000 caps;
deduplicate identical actions. Base V0 selects only the original2,500 action;
EN373 is where the alternative contracts become selectable. Training labels
for a nearer contract must come from that contract's own raw path, not a
rescaled result of the original strike. Seal contract, side,
decision clock and entry limit before execution. No looking ahead to the
cheapest strike or the option that later rallies. No short options or margin.

Call/put outcomes on the same index/clock are dependent alternatives, not two
independent directional predictions. Give each expiry equal total training
weight and each eligible action within that date equal share. Report accuracy
on the selected action or underlying forecast, not paired signs that equal50%
by construction. Cluster uncertainty/resampling by complete expiry date.

## Causal feature vector and fixed model V0

Use at most eight base features, with scales estimated on training dates only:

1. Direction-adjusted one-minute index change / lagged20-minute noise.
2. Direction-adjusted three-minute index change / lagged noise times sqrt(3).
3. Signed10-minute efficiency:direction times net move / sum absolute moves.
4. Direction-adjusted futures-minus-index three-minute change / lagged noise.
5. Option's one-minute bid change less its lagged empirical index response,
   divided by the per-unit round-trip cost.
6. Signed strike distance / lagged noise times sqrt(minutes to hard exit).
7. Minutes remaining to the inherited15:14 hard exit, divided by134.
8. Exact one-lot round-trip cost / one-lot full-premium-plus-fee reserve.

Lagged noise uses only the20 index increments ending before the decision bar;
require at least16 known increments and no missing current/end anchor. The
empirical option response uses20 strictly prior paired increments, at least16
valid pairs, with no future endpoint in its fit. Preserve actual call/put signs.
It is an empirical sensitivity, not a verified Greek or implied volatility.
Missing required futures/features are UNKNOWN, not zero. Scaling:training-only
median/MAD with a fixed epsilon; clip standardized predictors to±5, never clip
realized financial payoffs to hide a rare large win/loss.

V0 is a fixed EN368 reference, not the winner of a later grid search:

* Eight-minute action horizon, +0.5R0 net target / −0.25R0 net stop; R0 is actual
  original full-premium/fee reserve. Hard exit and full loss remain possible.
* Five mutually exclusive outcomes:NOT_FILLED, TARGET_FIRST, STOP_FIRST,
  FILLED_TIMEOUT and FUNDED_UNRESOLVED. The last has full unresolved premium
  debit plus actual fees in the conservative monetary label, separately
  identified as a bound, not a fabricated stop fill or official settlement.
  An action that cannot be evaluated at all remains an availability status.
* L2 multinomial logistic model, standardized penalty1, Dirichlet-one
  base-rate control. Conditional payoff magnitude is predicted separately
  by ridge penalty1; classes with fewer than100 rows or5 represented dates
  shrink to the training class mean. No future side/strike choice or best
  retrospective model is inserted.
* Expected net is the probability-weighted payoff, including timeout severity,
  unresolved debit and nonfill0. Better Brier/log score alone cannot enable trading.
* Entry requires expected net after costs minus a calibration overprediction
  cushion >0. Among simultaneously eligible alternatives choose highest such
  value per required reserve; ties use lower reserve, then a stable contract ID.
* No additions in the base. One active campaign, at most two new campaigns per
  session, five-minute cooldown after closure. Dynamic quota variants are only
  EN380. After the first two campaigns, record further opportunities as blocked.

Overprediction cushion:use ten prior calibration dates. For each date average
`predicted_net - realized_net` on that day's fixed, predicted top-quintile
opportunities, not on the later winners. Take the positive part of the90th
percentile of1,000 complete-date bootstrap mean errors, fixed seed366380.
Call this an empirical cushion, not a guaranteed90% conditional confidence
bound. Fewer than six represented calibration dates/100 usable labels means
UNKNOWN and no confidence-based admission. Also report uncushioned V0 as a
named negative control; do not tune away the cushion after seeing inactivity.

## Chronological training and target construction

For each test date fit at most the previous60 expiry dates of that index:
oldest50 for model fitting and most recent10 for calibration. At least30 fit
dates and10 calibration dates are needed for the first model. Refit only before
the session. Require at least300 usable fit actions and both positive and
negative funded outcomes represented on at least five fit dates each; otherwise
use the base-rate diagnostic and no learned monetary admission. Keep all
preceding no-trade dates in the date window. Hold the
model fitted on the older block fixed while predicting the ten calibration
dates. Every calibration prediction must have fit_end < calibration_date;
feature scales and coefficients cannot use calibration outcomes. This is an
out-of-time block, not in-sample fitted predictions disguised as calibration.

If a calibration action lacks sufficient earlier fit evidence, record that
action unavailable. The common evaluation calendar starts at the
first date at which40 earlier expiries exist, not at whichever date a model
happens to earn. Unready calibration remains an abstention on that fixed
calendar. The matched baseline starts with the same30,000 wallet on that same
calendar. Separately reproduce the full197/63-date references; never compare
a shortened model wallet with a baseline carrying losses from earlier years.

Train only on complete earlier dates, never randomly interleaved minutes.
Purge overlapping target intervals at any internal boundary; the basic
whole-date split already separates intraday overlapping labels. Normalizers,
contract universe, feature selection, hyperparameters, calibration and
thresholds cannot inspect the test date. All histories remain exposed research
even when the code fits strictly chronologically.

Labels are action-policy outcomes, not maximum future high. For every action,
run the frozen one-lot entry/exit policy from actual subsequent observations:
one-minute actions fill at the next eligible bar; native actions use declared
receipt/arrival clocks. Profit/stop decisions use available marks, request an
exit and fill only later executable observations. A high touching a target
before an unknown low is not a known winner; stop wins ambiguous OHLC ties.
Nothing fills twice from the same capacity. Missing exit evidence stays pending
and ultimately unresolved at full possible loss, never a made-up bid.
Never select the eligible entry population using later outcome availability.
Report unknown evaluation actions in the denominator and a worst-case monetary
bound for any funded unknown. A learner trained only on the subset with clean
future exits cannot claim unconditional profitability without that bound.

If the horizon would pass15:14, truncate the policy at that known hard exit and
record effective horizon. No labels use later auction/settlement bars to score
an earlier exit. Report original/effective horizon and unknown reasons. Models
that predict a different target/stop/horizon need labels for that exact action;
do not borrow V0 probabilities for a different payoff policy.

## Conditional holding and addition heads

EN375–EN378 cannot reuse an entry forecast unchanged. Generate reachable
held states by replaying the frozen parent/V0 policies on raw earlier paths,
not by taking only the historically successful saved trades. Weight dates and
campaigns so a long winner does not dominate by contributing many more states.

The incremental two-minute head targets future receipts from HOLD minus those
from requesting SELL now, with native safety and the hard exit enforced in
both counterfactual arms. Both sides use later executable observations; SELL
now is not a guaranteed fill at the current mark. Account for remaining-order
fees; the already paid entry fee is sunk. Inputs are the eight causal base
features plus elapsed holding time, current net/R0, observed peak net/R0 and
time since that observed peak, maximum12 features. Nothing uses future MFE.

The checkpoint tail head uses the same reachable state method and the fixed
EN369:H12/+100% horizon/magnitude specification, referenced as EN369:0003.
The additional100% threshold is measured from the checkpoint bid; otherwise
an original+100% checkpoint would already have hit its own tail label. Keep
the original campaign safety. Fit a separate held-state head, never reuse the
entry weights unchanged. Its monetary target is remaining receipts relative
to selling now, not the return from the original entry. Add
actions have their own labels at the proposed quantity/current purchase price,
remaining parent deadline and safety rules. If this extra conditional label
contract cannot be implemented and independently checked, label the head
NOT_ADAPTED rather than substituting the entry probability.

For native evaluation, use complete-minute predictor context plus explicitly
available current position state; do not smuggle an unfinished minute's final
feature into a15-second review. This resolution transfer is a declared proxy,
not evidence that minute-trained probabilities calibrate on sub-minute ticks.

## Live-like execution and clocks

Reuse coherent due-time management from35:service a due review at the next
eligible observed poll, without replaying nonexistent intervening quotes.
Default one-second finances must preserve the appropriate reference. Funded
phase tests must exercise inner native safety, additions and fast exits, not
only the outer loop. Empty wallets do not prove management works.

The native archive has OHLC/volume proxies, not verified bid/ask depth, actual
receipt time, queue position or dated broker lot master. Preserve normalized
lots65/20 and inherited cost functions for comparability; label them explicitly.
An entry limit is a cap on later observed modeled executable asks, not a claim
that a passive bid joined or filled at an exchange. Model fill probability and
post-fill loss together. Keep ordinary/adverse/catastrophe arms separate;
their aggregate ordering need not be monotonic because admissions differ.

Minute-only data cannot support 5/15-second management. Use the declared
minute analogue as a separate arm, or mark native-only. Do not rename it an
exact high-speed replay. Source-specific caps remain source-specific:do not
apply trend-stream no-chase restrictions wholesale to P21 or its additions.

## Own-cash risk and growth

Starting spendable wallet30,000; cumulative day-risk ceiling10,000 including
full premium and worst applicable entry/partial-exit fees, not just a planned
stop. All buys and paid additions consume that day's allowance. Sales do not
recycle already consumed day risk. Cancellation frees only an unspent pending
reservation. Whole lots, one global cash/capacity ledger, no funding from other
divisions, top-ups, borrowing, short options or use of swept profit.

Preserve the inherited50% profit sweep convention and show spendable wallet,
vault, total equity and mark-to-liquidate drawdown separately. Reprice fees and
whole lots at each sizing decision. Do not multiply one-lot net P&L by quantity
when brokerage, order count or net-R barriers change. Revalue the predicted
price outcomes and actual action-policy labels for the proposed quantity.

Controllers:

* PROTECTED22 matched inherited control:22,000 permanent spendable cash floor,
  so opening usable headroom is8,000 despite the10,000 permission.
* LEGACY matched inherited permanent drawdown brake; report its actual halt,
  skipped dates and missed opportunities. Never reset it weekly to hide losses.
* AUTHORIZED10, research-only for EN379/380:20,000 permanent spendable floor,
  daily reserved-risk cap10,000. This explicitly tests the full user-authorized
  envelope. It widens capital headroom; it is not a new entry edge. No automatic
  floor reduction/reset, no release of prior consumed risk, no Production change.

Confidence may reduce or allocate risk; it cannot override affordability,
daily loss, full-premium reserve, valid data or the model's economic gate.
Initial campaign risk is at most5,000; a further paid addition may use the
remaining allowance. No10,000 blind initial bet. If no positive, supported
forecast exists, risk is zero even though10,000 is allowed. Exits keep running
when cash, data or entry-risk gates halt new positions.
