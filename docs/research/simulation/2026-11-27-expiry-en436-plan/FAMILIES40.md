# EN436–EN445: ten mechanism families

**56 finite primary variations**, plus named matched controls. This is a proposal,
not a scored improvement. Read REVIEW40.md and PROTOCOL40.md first. Every family
must produce a mechanism verdict even if it produces no viable trading policy.
Do not expand the grid after reading results.

The intended architecture has two distinct jobs: B keeps its rare convex moves;
a separately evaluated engine tries to earn attainable rupees from smaller moves.
Their eventual combination must survive one real capital ledger. Neither job is
served by forcing every expiry to trade.

## Common definitions

- **M:** the already-sealed minute lifecycle panel, 197 NIFTY / 63 SENSEX dates.
  These dates are exposed. Native seconds and received depth are different tiers.
  Current proposal needs no new provider download. Missing required evidence is
  a counted coverage outcome, not an invented observation.
- **C(t,j):** known estimated one-lot round-trip friction in rupees: current ask
  minus bid times lot size, buy and estimated liquidation charges. Freeze this
  value at admission; later actual fees/fills still determine realized net.
  Use the same specified synthetic-spread convention in the M lane.
- **σ20 / ATR20:** lagged one-minute RMS movement / true range, excluding the
  triggering bar, with complete twenty-minute warmup. Do not multiply ATR units
  by a premium fraction or call a regression sensitivity a verified Greek.
- **ACTIVE:** the exact registered persistent-trend impulses before the cheap-OTM
  economic gate. **B:** the exact complete corrected archived policy. They are
  different sources. Fixed three-minute 13:00–14:45 actions supply dense labels,
  not an instruction to trade every three minutes.
- New primary directional actions use one lot, maximum all-in reserve ₹10,000,
  no additions initially. Paid additions and higher quantity are later controls,
  not mixed into signal discovery. Every new contract/policy has explicit keys.
- Historical hard-flat stays 15:14 in matched M studies. Stop requests use later
  attainable fills. Stop/target ambiguous within a bar is conservatively stop-first.
  Safety reserves cover the full premium plus bounded charges, never the assumed
  stop price. Current controls keep their own frozen policy.

## EN436 — An economically sized moderate-move engine

**Hypothesis.** A small underlying move needs an attainable net-rupee target and
thesis invalidation, not a 50% return on an expensive ITM ticket. This tests an
economic scale change; it does not assume that taking smaller profits is better.

**Six variations:** net target `{3C, 6C, 12C}` × invalidation
`{INDEX_NOISE, EPISODE_DAMAGE}`. Use one-strike ITM and exact ACTIVE decision clocks;
20-minute maximum. INDEX_NOISE freezes the entry index and stops after one lagged
ATR20 adverse. EPISODE_DAMAGE freezes the adverse index extreme over the three
completed bars ending at the signal, padded by 0.25 ATR20. An already-passed stop
is invalid. Net target is checked against actual paid debit plus current modeled
liquidation net, with sales later. No zero-loss or guaranteed-profit floor.

**Controls.** Same clocks and one-lot ITM with EN423's 0.5R/35%/20-minute exit;
same clocks with the EN422 index-barrier exit; original OTM under every new policy.
Keep NIFTY and SENSEX separate. Do not use the new target to veto original B.

**Learn.** Does the problem lie in target scale, the wrong directional entry, or
the adverse path before the target? Report target/stop/time frequencies, realized
target overshoot/giveback, average win/loss, gross/net and actual break-even win
rate. Decompose common fills and fill-exclusive actions. Reject a high-hit-rate
policy whose larger losses still dominate. The central unselected profile is
`6C + INDEX_NOISE`; this is fixed before results for later factorials.

**Why this is different.** EN422 tested a fixed index barrier, and EN423 defined
R as full premium reserve. This family deliberately separates economic reward
from catastrophe exposure while keeping the same source and same full-loss bound.

## EN437 — Intrinsic-event entries with explicit state transitions

**Hypothesis.** Fixed-time impulses can chase the end of a move. An online
directional-change episode may identify a new leg without a retrospective pivot.

**Six variations:** threshold multiplier `{1,2,3}` × entry event
`{CONFIRMED_CHANGE, OVERSHOOT_RESUMPTION}`. At the start of an episode freeze
`theta = max(k * σ20 * sqrt(3), 3C/(beta * lot))` in index points, where beta is
the available lagged signed option sensitivity estimate. Unknown or unstable
sensitivity means unavailable, not beta=1. Track running completed-close extrema.
Freeze separate up/down thresholds from their then-known representative ITM
contracts when the episode begins; a later selected contract may be refused for
cost/availability, but cannot retrospectively move the event threshold.
A change is confirmed only when price reverses theta from the extreme known at
that time. CONFIRMED_CHANGE enters the newly confirmed direction on a later bar.
OVERSHOOT_RESUMPTION waits for another theta beyond its confirmation price before
an opposite change; it never buys at the old extreme. Restart the threshold only
on a new episode, not opportunistically on each price update.

Use EN436's central exit and one-lot ITM, 1% order cap and two arrival opportunities.
No learned selection is required to run this deterministic primary diagnostic.
Maintain a 20-minute episode lifetime, no same-episode repeated entries, and the
registered daily campaign cap. The central profile is `k=2, CONFIRMED_CHANGE`.

**Controls.** Original h3 impulses; exact ACTIVE source; identical number/time-bin
random-side retention; confirmed-event side reversed. Cost threshold on/off is a
named ablation. Separate new-event timing from changing the chosen contract.

**Learn.** Does event time find more independent positive dates, or merely trade
noise more often? Report confirmation delay, remaining post-entry move, reversals
before reward, unreachable orders, and cost versus noise threshold dominance.
No constant expected-overshoot assumption from FX research is permitted.

## EN438 — Option-demand recovery rather than buying expanding premium

**Hypothesis.** An option can become temporarily expensive or cheap relative to
its underlying move. Buying after premium cheapening is a different question from
chasing index momentum or buying an unconditional straddle.

**Four variations:** lookback `{10,30 minutes}` × expression
`{ALIGNED_SINGLE_ITM, JOINT_ATM_PAIR}`. Fit a small robust regression of completed
option changes on signed index changes, squared changes and minutes-to-hard-flat
using earlier dates only, with time/moneyness strata. Estimate current cumulative
residual on a *fixed contract*, never by splicing rolling ATM prices. An event is
a residual below its prior-date 10th percentile followed by the first positive
one-minute residual while the underlying has not broken the frozen thesis.

For a single option, direction must agree with EN437's current confirmed episode.
For the pair, use the actual call and put at one common nearest ATM strike and
predict recovery of the *whole paid pair*. Fixed lots are not claimed delta-neutral.
Both contracts plus fees must fit the actual combined reserve. At most one pair
per residual episode, twenty-minute maximum, joint target 3C(pair), loss decision
at 0.25 of initial pair reserve, non-atomic leg exits and orphan-leg unwind.
Single uses EN436 central exit. Pair orders never become an intrabar arbitrage.

**Controls.** Time/moneyness-only residual, same underlying signal without option
residual, buying positive rather than negative residual, and the old EN428 pair
at matched eligible clocks. Record volume and synchronization coverage; M data
can support a slow feature study, not confirm tradable quote mispricing.

**Learn.** Is any recovery option-specific, or simply the next index bounce?
Require incremental after-cost value under both fills. Stops at action economics
if premium compression does not subsequently repay spread, two fees and decay.
No private inventory, seller identity or dealer-gamma inference is allowed.

## EN439 — Conditional rupee values, with direction and trade quality separated

**Hypothesis.** The class TARGET/LOSS/TIME does not have a constant rupee value
across ticket sizes and market states. Improving class probabilities alone may
leave the economic ranking wrong.

**Six variations:** value model `{DIRECT_NET_RIDGE, CONDITIONAL_CLASS_VALUE}` ×
feature set `{TIME_COST, INDEX_PATH, INDEX_OPTION_RESPONSE}`. Reuse the exact dense
grid plus registered event clocks, one-lot feasible actions and EN436 central
exit, with original EN423 labels as a separate reference target. Include both
call/put outcomes at a clock; neither is treated as an independent direction vote.

DIRECT_NET_RIDGE predicts actual net rupees per lot with fixed regularization and
day weighting. CONDITIONAL_CLASS_VALUE retains the old class model but estimates
net conditional on class *and current state*, with shrinkage to its old class mean
when class support is weak. Both include known reserve/cost. TIME_COST has time,
moneyness, reserve and cost fraction; INDEX_PATH adds signed 3/15-minute index and
5-minute futures displacement plus lagged variation; INDEX_OPTION_RESPONSE adds
lagged option sensitivity, time-value fraction and residual response. Freeze the
exact feature list and scalers before fitting. Maximum twelve columns.

At each clock predict CE net, PE net, and their difference. Direction chooses the
better side; quality separately requires its calibrated net to exceed zero and
the time/contract control under both fill lanes. A good side comparison cannot
authorize a trade when both sides lose. No artificial positive tail clipping.

**Controls.** Old probability × unconditional-class-mean model, constant values,
time/contract baseline, and whole-date shuffled side information. Pairwise
difference, signed calibration and actual selected net must all be reported.

**Learn.** Is there useful information in the feature set that the old economic
mapping discarded? If selected net remains negative, do not build a selector or
increase size. Dense action support does not increase independent expiry count.

## EN440 — Payoff-aware contract routing across intrinsic exposure

**Hypothesis.** The original cheap OTM, ATM and ITM contracts express different
trades. Neither the cheapest premium nor the largest delta should always win.

**Six variations:** source `{exact B events, ACTIVE}` × picker
`{MINIMUM_FRICTION_PER_SENSITIVITY, CONDITIONAL_NET, DOWNSIDE_ADJUSTED_NET}`.
Candidate set is original OTM, nearest ATM, one and two full strike intervals ITM,
all known and affordable at decision, one lot each. Do not apply the old OTM
premium-band cap to ITM candidates. Routing changes the action, not the source.

The first picker minimizes C/(positive lagged sensitivity × lot), breaking ties
by lower full reserve. The second uses EN439's predeclared DIRECT_NET_RIDGE /
INDEX_OPTION_RESPONSE value. The third subtracts 0.5 times its calibrated mean
loss in the worst 20% of earlier-date net outcomes from expected net. These are
fixed objectives, not tuned weights. Model pickers can choose cash. Missing or
unsupported value is unavailable, not the best estimated contract.

Use EN436 central exit; B itself retains its original policy in the comparator.
**Controls:** fixed OTM/ATM/ITM1/ITM2, minimum premium, matched quantity, matched
full reserve and initial-delta exposure summaries. Exact complete B and a B-event
no-add control are both needed; do not call the latter B.

**Learn.** Can routing capture ordinary movement without losing rare convexity?
Report intrinsic/extrinsic debit, chosen-candidate coverage, common-entry tranche
P&L, best-date concentration and actual opportunity cost of blocked contracts.
No theoretical option price becomes a historical fill.

## EN441 — Marginal hold value, trained on supported states

**Hypothesis.** An owned position should be kept only if its *remaining* expected
net payoff exceeds liquidation now, after exit friction and adverse-path risk.
The initial entry cost is sunk; charging it again biases every decision to sell.

**Six variations:** estimator `{SHRUNK_STATE_MEAN, CONDITIONAL_NET_RIDGE,
CONDITIONAL_CLASS_VALUE}` × extra horizon `{10,20 minutes}`. Construct held-state
labels at ages 3/6/10/15 from the dense causal action panel. Compare selling at
the next attainable price with keeping under the original safety stop and selling
after the extra horizon or hard-flat. This must be a counterfactual engine path,
not future MFE or an assumed exit at a touched level.

State has age, time left, current executable net, net peak, index displacement,
distance to frozen invalidation, lagged variation, cost-to-liquidate and option
time-value fraction. Fit on earlier dates with per-date/episode weighting and
separate calibration on source-reachable states. Review only target/time/stall
exits; mandatory invalidation, unresolved exits and hard-flat cannot be suppressed.
Preserve the full original safety reserve while keeping. The controller can
sell or keep one lot; it cannot invent a half-lot profit booking.

**Controls.** Unmodified EN436 policy, unconditional hold, fixed 20/40-minute holds,
and exact old EN304/305 stall rules where their policy domain is compatible.
Apply to ITM stream first. A separate B overlay is an ablation, not a replacement
of B's successful runner without evidence.

**Learn.** Do costly timeouts differ predictably from slow winners? Compare
selected keep-minus-sell net, loss-tail changes, winner giveback, continuation
calibration and delay stress. If source-reachable support fails, report it before
training. Unlike EN431, preflight uses dense states but retains independent-date
floors; thousands of checkpoints are not thousands of campaigns.

## EN442 — Convert earned directional movement into bounded convex exposure

**Hypothesis.** A sensitive starter may earn the early ordinary move, after which
a smaller-premium contract may express continued acceleration more efficiently.
This changes the *instrument path*, rather than blindly adding to a rising option.

**Six variations:** roll `{ITM1→ATM, ITM1→original OTM, ATM→original OTM}` × milestone
`{one, two frozen ATR20 favorable index movement}`. Start from EN437 central
events. At the first milestone with positive executable net after current sale
cost, submit the sale. Only after a confirmed full sale may a fresh later buy be
considered. New contract choice uses current known strikes/prices; it cannot be
selected using its subsequent return. One roll maximum per campaign.

Returned principal is reusable only under the proven EN421 FIFO lane; same-day
profit stays quarantined. The new buy has a full premium-plus-fee reservation,
1% cap, two arrival opportunities and ten-minute maximum or original hard-flat,
whichever is sooner. Original OTM uses an explicitly bound B-style no-add exit;
ATM uses EN436 central exit. No retained quantity is falsely marked free.

**Controls.** Keep the starter, close without replacement, buy the destination
directly at the original entry, and buy it at the milestone from a fresh cash
control. Count every extra sell/buy fee, latency gap and missed replacement.
Old EN65's six stopped extra bets are an explicit negative reference.

**Learn.** Is any improvement real exposure routing or merely risking recovered
principal on the same lucky tails? Reject if the roll reduces net under either
fill, worsens downside without matched reward, or only renames a paid lottery.
Full-premium failure after every roll must remain inside the same daily bound.

## EN443 — Transfer the old option-information lead into the new payoff domain

**Hypothesis.** Earlier option-implied-level/OI features showed limited directional
information but could not repay the old instrument's costs. Test that information
on modern feasible actions, rather than repeating an OI yes/no veto on E03.

**Six variations:** information `{old option-implied-level feature, old broad OI
change feature, both}` × use `{SIDE_VALUE, QUALITY_ONLY}`. NIFTY only where the
original point-in-time source is available. Reuse the exact causal feature
definitions from rounds 7–9 (`signals8.py`, `signals9.py`) and reproduce their
stored fixtures first; do not invent a new meaning of OI or use future ranks.

Use EN437 central event clocks and EN439's fixed direct-net architecture with
EN436 central ITM policy. SIDE_VALUE adds the information to both CE/PE value
heads and may change the selected side. QUALITY_ONLY retains the event direction
and changes only its estimated net value. Model thresholds are calibrated on
earlier dates; old q80 cutoffs are controls, not silently imported global ranks.

**Controls.** Same prices/costs/events/model without information; exact EN87 OTM
policy; time-bin matched random veto; missing-feature mask; broad OI with its own
selected strike removed. Option-implied values from trade candles remain M
features, not evidence of synchronous executable put-call arbitrage.

**Learn.** Can any of the old lead's information reduce *paid* wrong entries in
this new domain? Require incremental selected net beyond the price/option-response
head, not 56% direction accuracy or improved probability score alone. Absent or
zero-filled SENSEX OI is unavailable; no SENSEX OI backtest is fabricated.

## EN444 — Chronological learning with enough relevant history

**Hypothesis.** The sixty-date, sparse-source restriction repeatedly starved models.
Using broader relevant earlier evidence and explicit index differences may improve
estimation without loosening the economic admission rule.

**Four variations:** history `{EXPANDING, LAST_120_ELIGIBLE_DATES}` × estimator
`{SEPARATE_INDEX, SHARED_WITH_INDEX_INTERACTIONS}`. Fix the EN439 direct-net,
INDEX_OPTION_RESPONSE specification and EN436 action policy. Train on dense
decision clocks, calibrate on ten later but still prior eligible dates, and
evaluate the next five dates. Minimum thirty independent fit dates per target
index plus ten calibration dates; counts-only preflight must prove which windows
can fit. No relaxing support after a bad result.

Shared mode uses dimensionless signed move, moneyness, time, reserve-normalized
cost and option response; preserve actual index-specific net/fees and add a fixed
index intercept plus move/cost interactions. Normalize the regression target by
known full reserve and restore actual rupees for decisions. Compare the same
normalization in a named separate-index control, isolating pooling from scaling.
All records on a calendar date stay in one fold. SENSEX's future never trains an
earlier NIFTY decision. No all-years-fit regime labels or full-sample scalers.

**Controls.** Exact original last-sixty-date model, dense versus source-only
training at identical support where feasible, and history-matched unconditional
values. Record eligibility and error on target-source states, not only the grid.

**Learn.** Did prior failures mean no useful conditional signal, or an unsupported
estimator/domain shift? No fit is a support verdict. More data is not treated as
new independent validation; a weak selected economic return remains a failure.

## EN445 — A dual-purpose book with measured opportunity cost

**Hypothesis.** A modest-move stream may help beside B without independently
outperforming B's entire rare-tail return. Integration should be tested for its
incremental wallet value, while explicitly protecting or pricing B's opportunity.

**Six variations:** reserved daily B headroom `{₹2,500, ₹5,000}` × allocation
`{B_FIRST, RELEASE_AFTER_IDLE, MARGINAL_NET_RANK}`. Use the proven FIFO ledger,
two maximum concurrent campaigns, same full ₹10,000 day ceiling and real cash.
Reserve is an allocation restriction, not cash created or a synthetic trade.
RELEASE_AFTER_IDLE can release unused B headroom after five observed minutes
without a B pending/active campaign; later displacement is charged to this policy.
MARGINAL_NET_RANK ranks supported current actions after actual quantity and fees,
not standalone independent-book totals or future B entries.

Predeclare auxiliary central profiles: EN436 6C/index-noise on ACTIVE; EN437 k2
confirmed-change with the same exit; EN443 OI quality-only where available. Use
earlier-date own-net evidence to admit an auxiliary: positive after costs under
both fills, supported independent dates and no unresolved exposures. Do not
require each auxiliary to beat all of B by 20% before even studying integration.
The final *portfolio* must beat matched B. The eligibility recipe and support
counts must be frozen before score; unsupported means cash/B fallback and no
claim that an integrated solver was economically tested.

**Controls.** Exact B, B with the same headroom/caps but no auxiliary, isolated
auxiliary under the same continuous controller, fixed separate virtual sub-books
sharing actual cash/capacity, and the prior EN435 fallback. Record canceled B
entries, enlarged costs, time of risk usage, new wins and new losses. Attribution
must include winners lost to another stream; do not add two independent totals.

**Learn.** Is the result diversification, leverage, or cannibalization? At most
two complete policies can be registered for genuinely fresh forward comparison.
No auxiliary passes its own economic gate means no new integrated candidate,
not permission to force activity or declare a renamed B to be a successor.

## Implementation order

1. Correctness/support gates and frozen cost/geometry labels; EN436 and EN437.
2. EN439 conditional-value comparison, then EN438 and EN440 on that common panel.
3. EN441/442/443, with exact policy domains and no management-support fiction.
4. EN444 isolates history/pooling; EN445 only after actual parent economics exist.

Register all controls before results, deduplicate identical effective actions,
and stop expensive downstream work when the economic premise fails. Complete
means an honest measured answer at the supported stage, not a forced winning row.
