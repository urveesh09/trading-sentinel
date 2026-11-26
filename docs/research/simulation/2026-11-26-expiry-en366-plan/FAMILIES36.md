# Fifteen families, EN366–EN380

Use CONTRACT36 and PROTOCOL36 for every family. The grid is finite:82 settings,
including12 diagnostic comparisons and70 strategy/model settings. Controls,
contexts, capital controllers and common stress arms are additional and must
not be counted as independent discoveries. No unrestricted parameter search.

The fixed V0 reference is EN368:H8/target0.5R/stop0.25R. Later families may not
silently substitute whichever EN367–EN371 cell earns most on this same panel.
If V0 is unusable, report it; preserve the independent existing-entry controls.

## EN366 — Where forecast opportunity becomes an actual loss

**Question.** Is error already present before entry, introduced while waiting
for a fill, caused by costs, or caused by holding/exit execution?

**Six diagnostic variants:**horizon2/4/8minutes ×population EC2 episodes or the
fixed broad three-minute clock. Use both eligible rights but evaluate selected
actions and dependent pairs correctly. No hypothetical perfect exit becomes
a strategy.

For each source/action, retain source-ready time, features' last observations,
selected contract, raw forecast, initial bid/ask proxy, later fill/nonfill,
post-fill path, native exit request/fill, fees, unresolved status and cash-block
reason. Decompose predicted move→observed pre-fill move→post-fill move→spread/
fees→management. Record maximum favorable/adverse excursions for explanation
only, and whether favorable movement preceded or followed a stop. Show all
missing opportunities and all zero-trade dates.

**Controls:**zero future move, prior-date base rates, the original velocity
forecast, fixed-side and date-clustered random-side actions, plus original EC2
and B book identities. Check call/put joins, source_i versus fill_i, cents versus
rupees, lots versus shares and hard-exit clipping.

**Lesson required:**an error budget identifying which part could realistically
be recovered. If the profitable interval is over before data becomes available,
label it unreachable; do not nominate a faster but impossible candle strategy.

## EN367 — Forecast the underlying, then translate to the option

**Question.** Does estimating future movement work better than assuming recent
velocity continues?

**Six variants:**horizon2/4/8minutes ×ridge or robust Huber regression. Penalty1,
Huber transition1.5 training residual scales. No tuning these constants.

Stage1 predicts the future index move and squared move from causal index/futures
state, using earlier dated labels. It produces one unsigned physical forecast
per index/clock, using the unadjusted versions of base features1–4 plus time
remaining; do not train contradictory call/put index forecasts or multiply a
put's sign twice. Stage2 predicts same-contract bid change
from those predicted moments and the lagged option response/decay state. Use
empirical sensitivity/curvature estimated from earlier labeled observations;
do not claim measured Greeks or a risk-neutral formula forecasts physical
returns. No option premium target derived from the future index endpoint at
decision time.

The source trades only a supported positive conservative net forecast. Use a
fixed horizon exit, original safety and no additions; contract/cost/campaign
rules match V0. Train and test the exact model without selecting its best year.

**Controls:**recent-velocity extrapolation under identical exits, zero index
forecast, historical unconditional index forecast and direct premium regression.
Report index forecast skill separately from option/net-payoff skill.

**Lesson required:**whether failure is direction prediction, the option transfer
function, price decay or monetary calibration. A better underlying RMSE with
negative option net is a failed trading strategy.

## EN368 — Will the profit arrive before the damage?

**Question.** Can path probabilities and payoff severity identify trades that
actually pay, rather than options that eventually touch a favorable level?

**Six variants:**horizon4/8/12minutes ×net barriers
(target0.25R,stop0.20R) or(target0.50R,stop0.25R). V0 is fixed in advance.

Use the five-outcome, conditional-magnitude model in CONTRACT36. Targets/stops are
net of actual fees; decisions and fills happen on different observations.
Include nonfills, timeout P&L and full unresolved exposure. A high probability
of a tiny win can still have negative expected money. Select between eligible
call/put actions using conservative expected net per reserve, never eventual
maximum return. Five-minute cooldown and two-campaign cap are fixed.

**Controls:**Dirichlet-smoothed unconditional class probabilities/magnitudes,
cash, uncushioned model, fixed-clock/side controls and EN61's documented
better-log-loss/worse-payoff failure as a required comparison pattern. If the
older EN61 implementation can be reproduced on the same action set, retain that
arm; otherwise mark historical reference only, not assumed identical.

**Lesson required:**both calibration and realized top-ranked net payoff. Beating
Brier/log loss while the selected decile loses is an explicit monetary failure,
not a green light for larger size.

## EN369 — Model the ordinary payoff and rare runner separately

**Question.** Are rare large moves distinguishable before buying, without
pretending every trend becomes a multi-bagger?

**Six variants:**horizon8/12/20minutes ×tail threshold+100%/+200% premium before
the fixed0.25R net stop. Use the same action population and fees. The recorded
tail event is not a license to hold through an earlier stop.

Fit a separate tail-event probability and conditional residual payoff head on
earlier dates. Keep a modest-payoff head for the remainder. Use a fixed
one-lot/no-add source to isolate selection before sizing. Require at least ten
distinct prior dates with the tail event to fit the tail head; otherwise use
the prior-rate control and label model support inadequate. No artificial
oversampling without restoring real event probabilities.

**Controls:**unconditional tail frequency, V0, identical entries sold at the
fixed target, and leave-best-one/two/five-date analyses. Report how often the
model ranked a tail highly before the move, and the losses on false alarms.

**Lesson required:**whether the tail is forecastable or merely an occasional
payoff from exposure. This slot can fail honestly even when its hindsight
opportunity map contains many2×/10× moves.

## EN370 — Option repricing beyond what the index already explains

**Question.** Is the option's own premium movement informative after accounting
for the index, common volatility pressure, price quality and cost?

**Four variants:**lagged response window5/10minutes ×confirmation2/3 complete
one-minute observations. Extend V0 by at most four features, with fixed penalty.

At each original source contract, use the nearest available same-strike
call/put pair and two neighboring same-side contracts. Construct a common
premium-change component and a directional residual after the index response.
Exclude the traded contract from cross-strike consensus. Require common
observation times; sparse/asynchronous quotes produce UNKNOWN. Confirmations
only use observations already available, not a later revised chain.

**Controls:**V0 without new features, traded-contract-only momentum,
common-component-only and stable, seeded date-block-shuffled residuals. Do not
call OI increases seller flow or dealer gamma; this family uses price changes,
not unavailable signed order flow or SENSEX OI.

**Lesson required:**incremental forecast/net information, not another correlated
trend filter. The research motivating transient option-price pressure comes
from other markets and horizons; its sign is not assumed to transfer here.

## EN371 — Learn whether a shock persists or reverses

**Question.** Can a causal state distinguish continuation from temporary impact,
without hindsight labels such as "2026 is a reversal year"?

**Four variants:**prior-state window20/40expiry dates ×switch hysteresis0/0.15.
Retain the shared training/calibration minimum; the window controls the state
head's most recent fit dates inside the older fitting block, not future dates.

Learn the probability that the next two-minute index move continues the last
one-minute shock. Inputs are lagged return autocorrelation, signed efficiency
and observed premium-residual decay; no news, order flow or weights are invented.
Fit continuation/reversal payoff experts on prior-date labels with that known
outcome, then mix their predicted net values by the ex-ante state probability.
The actual future state is never an inference input. Each specialist needs
100 rows/five represented fit dates or falls back to the pooled value model.
Continuation permits the current shock side; reversal permits its opposite.
Switch the admission state when its probability crosses0.5 plus/minus the
registered margin; otherwise retain the previous state, initially CASH.
The mixed value must still pay after costs. Existing-position safety is never
held open merely to preserve an admission state.

**Controls:**each fixed expert, a pooled single V0 model, shuffled state and cash.
This is not EN79's selection from past book P&L or EN116's unconstrained HMM.

**Lesson required:**out-of-time state separation and incremental realized net.
If the mixture adds complexity while a fixed expert is as good, reject it.

## EN372 — Can the data support a genuinely earlier signal?

**Six native diagnostic variants:**micro-event service every5/15/30seconds
×declared receipt lag2/5seconds. Use raw observations, not a minute high spread
over sixty invented ticks. These are not six trading candidates.

Hold the existing30-second micro-event definition fixed. Record, at each first
causal event, index/futures/contract ages, common cross-strike observation
availability, the last complete minute V0 context, executable cap status and
future2/4-minute bid labels. Compare with the first later macro evaluation at
the identical contract. Separate true earlier information from merely faster
delivery of the same stale forecast. No lookahead to the next completed minute.

**Controls:**macro-only source, exact original MG events, delayed copies and
coherent1/5/15-second management. Report affordable events lost solely to
latency versus data absence or adverse movement; do not report their future
best price as a fill.

**Lesson required:**a feasibility/error-budget report. With fewer than30 prior
native expiry dates per index, do not fit and validate a sub-minute learner on
the same two dates. Preserve a fixed feature/recording contract for future
evidence; return INSUFFICIENT_NATIVE_TRAINING rather than fabricated success.

## EN373 — Select the contract by payoff, not cheapness

**Four variants:**ranking conservative expected net or expected net/reserve
×initial cap2,500/5,000. Candidate pool:original strike, one nearer strike, ATM.

Use an action-specific V0 forecast for each affordable contract, with identical
entry clock and management. Seal the chosen contract and price cap at decision.
Revalue actual whole lots, fees and liquidity; a5,000 cap may buy a different
contract, not magically more of an unaffordable ATM. Reject unknown predictions.
Do not change direction to whichever contract looks best after the move.

**Controls:**original and one-nearer pick at each identical cap; one-lot and
matched full-premium-reserve comparisons. Report price, contract, quantity,
admission and cash effects separately. Native SENSEX evidence remains partial.

**Lesson required:**whether better contract economics survives equal-risk
comparison. A higher wallet caused only by larger spend is a sizing trade-off,
not an entry successor. Prior nearer-strike gains were not universal across
indices; retain the losing counterparts.

## EN374 — Pay only a price the forecast can afford

**Six variants:**fixed1% cap or conservative-value cap ×validity5/15/30seconds.
Native execution only for these exact TTLs; a distinct minute analogue, if
implemented, cannot claim the same fill timing.

For the value cap, solve for the maximum purchase price at which the frozen
policy's conservative expected net after exact fees remains positive. Freeze
the source prediction/contract before arrival. Allow only marketable execution
within that cap on a later observed proxy ask. No passive bid-touch fill,
unlimited repricing, blind rescue retry or sliding limit after a losing cue.
An unfilled order expires; a new episode requires a new independent source.

**Controls:**same source at fixed1%/2% limits, uncapped marketable proxy,
one-lot versions and original parent-specific pricing. Run delayed arrival and
adverse fill-selection sensitivities. Preserve nofill0 and opportunity cost;
estimate both payoff conditional on fill and unconditional action value.

**Lesson required:**whether a value cap avoids costly false entries while still
admitting worthwhile runaways. If only the optimistic fill model improves,
record EXECUTION_DEPENDENT, not a winner.

## EN375 — Bank a moderate winner when continuation no longer pays

**Six variants:**net arming0.25R/0.50R ×exit trigger STALL, VALUE_NEGATIVE, BOTH.
Use15-second native reviews and two fresh consecutive observations. The stall
definition stays the existing four-minute direction-adjusted stagnation check.

The continuation head predicts the current held contract's additional bid
change over two minutes from prior-date data. Evaluate holding versus selling
now with correct remaining-order fees; the entry fee is sunk and cannot be
charged again. VALUE_NEGATIVE requires a negative conservative incremental
holding value, not simply profit below a past peak. BOTH needs both facts.
Native safety/pending exits retain priority; a profit lock cannot guarantee fill.

**Contexts/controls:**B and MG entries fixed; current S15/net0.5R controls,
unarmed model exits and fixed hold. Native results and a complete-minute
analogue are separate. Do not obtain a new parent entry by changing its global
read cadence; reproduce its matched read schedule first.

**Lesson required:**same-purchase exit attribution, banked profit, giveback and
large winners cut. This explicitly revisits the stall lead with incremental
economic predictions rather than another arbitrary tighter trailing stop.

## EN376 — Keep a runner only when its remaining payoff justifies it

**Eight variants:**profit checkpoint+50%/+100% ×runner fraction25%/50%
×retain criterion tail-head mean value>0 or value after the empirical cushion>0.

Use the fixed EN369 H12/+100% tail head, not its best scored variant. Conditional
remaining value must be trained on the same held-action state and checkpoint;
do not reuse entry probabilities unchanged after price/time has moved. Compare
sale now with future receipts/fees; enforce the original stop and15:14 exit.

Whole lots only. With one lot, the action is explicitly SELL_ALL or HOLD_ONE,
never "sell half". With multiple lots use floor(fraction*open_lots). If that
remainder is zero, sell all; do not round it up. Report fraction aliases.
Do not add new premium just to create a runner. Use B and V0 fixed-entry contexts.

**Controls:**sell all at the checkpoint, native runner and always retain the
same whole-lot remainder. Keep every missed tail and every rescued loser.

**Lesson required:**does conditional retention improve the trade-off, rather
than preserving the known March2024 example? Require enough distinct tail dates;
otherwise report support failure and leave the native book unchanged.

## EN377 — Separate entry invalidation from a noisy premium dip

**Four variants:**direction-adjusted underlying damage0.5/1.0 entry-noise units
×persistence2/3 management reviews. Original hard premium safety is unchanged.

An earlier exit requires all three:the structural damage threshold, a negative
incremental held-contract forecast, and net marked loss at least0.10R0. Freeze
noise at entry so rising volatility cannot silently widen the rule. Use15-second
fresh native reviews, or a separate completed-minute arm. Never cancel an
existing stop/exit because the model hopes for recovery.

**Controls:**unchanged safety, structure-only and model-only exits. Report how
many earlier exits avoid a larger loss and how many destroy a recovery, with
same entries and actual later fill prices. Calls and bought puts share correct
long-premium P&L signs; test a winning and losing put explicitly.

**Lesson required:**false-stop cost versus loss saved, not just a faster average
exit. EN11 already showed that speed by itself can cut winners more than losers.

## EN378 — Add only when the extra lot has an edge

**Four variants:**gain trigger0.125R/0.25R ×additional action mean expected net>0
or conservative expected net>0. Gain is permission to assess, not proof.

Evaluate one additional whole lot of the same sealed contract using a forecast
for its actual remaining policy, current price, fees and deadline. Do not use
the initial forecast unchanged. No averaging down, no extension of the original
campaign deadline and no recycled day risk. At most one added lot; require
post-purchase cash, quota and full-premium reserve. If no lot fits, record an
unaffordable action rather than counting a smaller-risk success.

**Contexts/controls:**B and V0 entries fixed; no adds, gain-only at the same
triggers and matched-reserve initial size. Reproduce earlier EN202/EN212 gain
leads as historical references before claiming an incremental forecast benefit.

**Lesson required:**marginal addition payoff and added drawdown, including bad
2026 dates, rather than just a larger rare winner. No valid monetary forecast
means no confident addition and no sizing nomination.

## EN379 — Confidence sizing inside the10,000 ceiling

**Four variants:**fractional expected-log allocation1/8 or1/4 ×campaign cap
2,500/5,000. This is a capital experiment, conditional on a monetary source.

Choose among discrete affordable spends0/1,250/2,500/5,000, rounded to whole
lots, maximizing the conservative forecast of log spendable wealth after the
action. Revalue the price-outcome distribution and fees for actual quantity;
do not scale one-lot net linearly. Use complete prior-date residual distributions
and include a full-premium-loss/failed-exit stress. No "risk-free confidence"
or theoretical drawdown guarantee is claimed from estimated probabilities.

**Controls:**fixed2,500, identical entry selection/constant quantity, and flat
spend matched to each cell's average capital. Run PROTECTED22 and LEGACY plus
the explicit AUTHORIZED10 controller with20,000 floor. Maximum initial campaign
reserve5,000; all entries/additions together remain within actual day headroom
and10,000. Keep50% sweep and no top-up rules.

**Lesson required:**risk-adjusted capital efficiency, conditional losses and
survival. A bigger terminal wallet with proportionally larger drawdown is a
trade-off, not proof that the forecast is smarter. Unsupported/no-edge models
must return zero allocation, not forced full-risk wagers.

## EN380 — A fixed combination with one real wallet

**Eight variants:**bundle B+V0 or S15+early-MG+V0 ×quota PARENT_RESERVED or
EQUAL_SLEEVES ×risk fixed2,500 or the fixed EN379 quarter/cap5,000 policy.
The second bundle is native-only; do not manufacture a minute S15/MG analogue.

PARENT_RESERVED holds up to5,000 of actual day headroom for the parent until
14:30; auxiliaries share the remainder. EQUAL_SLEEVES divides opening usable
headroom equally between the bundle's streams. At14:30 unspent quota may join
the shared pool; consumed risk never returns. No quota grants cash absent from
the wallet. Priority is exits, then already pending orders, then fixed parent/
auxiliary order with stable tie-breaks. Shadow evaluation cannot consume live
paper risk or increase real source capacity.

Use V0, MG net0.5R and S15 exactly as fixed in advance. Do not plug in the best
contract/runner/model from this wave after scoring. Labels/forecasts for
additions must match their own management, not another stream's exit policy.

**Controls:**each constituent alone, bundle without V0, idle reserved sleeve,
and an equal-funded separate-book diagnostic clearly not summed into a shared
wallet. All three controllers, both indices separately, then one chronological
account where coverage genuinely supports it; no splicing native partial days
into a historical yearly portfolio.

**Lesson required:**new profitable dates versus displaced parent winners,
shared-capital scarcity, realized/marked loss, concentration and operational
feasibility. A combination can be worse even when each piece looked good in
isolation. No combination qualifies on two native dates.
