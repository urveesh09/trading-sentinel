# EN136–EN145: ten research families after round 11

Status: proposed November18,2026; **not implemented, frozen, scored or deployed**.
Developer handoff. Each family is a bounded set of variations and controls, not
one lucky attempt. 124 nominal candidate cells before controls, source gates
and semantic deduplication. Do not add an unregistered five extra families.

## 1. What changes in our reasoning

Round11's reference evidence is reproducible, but the best rows are not durable
dominance. NIFTY adverse continuous P was4,948 for EN87;12,309 for the simple
banker;12,043 for asymmetric OI;12,902 for the strongest bounded runner. Their
liquidation drawdowns were2,058/2,613/2,565/3,319 respectively. The runner has
only7 changed parents against its base. All four lose in2026. Source:
docs/research/simulation/2026-11-18-expiry-en126/LESSONS11.md and frozen ledgers.

Keep three leads: bank more of the gain, distinguish calls/puts empirically,
and preserve convex upside only when its whole-lot economics justify it.
Remove three habits: chasing premiums to create activity, automatically buying
again after banking, and calling a fallback controller intelligent adaptation.
EN132 loses even before fees; EN133's two extra bets lost1,357.28. Speed alone
does not supply a directional or timing advantage.

The strongest historical banker/OI policies were still **losing recently**.
That is a central test condition, not a footnote to tune away. Expiry offers
large ex-post moves, but buying an option requires paying for magnitude and
timing before that move is known. We are testing specific decisions that might
improve expectancy, not targeting a predetermined spectacular profit figure.

Read the complete data shopping list in
docs/research/simulation/2026-11-18-expiry-en136/DATA_REQUEST12.md.
Tomorrow means November19,2026. No acquisition or live promotion is done here.

## 2. Shared money, clocks and comparators

Reuse round11's corrected pending-order engine in a versioned successor; never
modify its frozen files. Preserve actual fill-clock transitions, capacity
consumption, retained reservations, partial exits and restart serialization.

- Cash30,000; daily worst-case full-premium-plus-order-fees allowance≤2,500;
  no margin, short opening legs, borrowing or top-ups. A sell closes owned lots.
- One open parent, at most3 lots total, two buy submissions and at most two
  funded parents per day. A two-contract basket uses BOTH buy submissions and
  cannot re-enter later. No hidden extra retries/legs. Exits remain operational.
- Preserve round11's non-resetting1,500/3,000/4,000 drawdown brakes and50%
  positive cumulative-profit sweep. No refilling/resetting wallets per year.
  Independent-day results remain a separate diagnostic.
- Keep actual historical contracts/fees in a separately labelled historical
  feasibility scenario. Retain round11's current-policy lot normalization for
  matched comparisons; never quietly combine the two results.
- Main **S** = literal EN126:0002 (B0/EN87 entries, legacy contract, bank every
  lot at+100%, hold12). Main **T** = literal EN129:0011 (call OI agreement,
  put strong-opposition veto, end14:29, bank100/hold12, original size preference).
  Pin the exact round11 rule objects and hashes; prose does not override code.
- Also reproduce REF:B0, native E03.2 and EN55 unchanged. Use the exact funded
  base for a mechanism contrast and S/T/EN87 for deployable comparisons on
  identical dates. A weak one-lot comparator must not create a nomination.
- T/OI policies are unavailable when required OI is missing, including the old
  SENSEX archive. S has the same source constraint inherited from EN87. Do not
  claim universal SENSEX coverage or silently replace either with B1. A separately
  labelled B1 banker is a price-only transport control, not S or T.
- Source kinds: M=observed minute bars with inherited fill proxies;
  S1=genuine seconds with conservative next-observation fills;
  P=recorded post-arrival quotes/depth, still a paper execution model.
  No candle result is a verified bid/ask fill, and no paper order proves a
  resting exchange queue fill. Never sell at a candle's high because it touched.
- Use date-aware exchange/expiry closes. No past-close paper sales. Unfilled
  positions retain risk and become explicitly assumed/unresolved values.

All adaptive features must be observable by the decision; all trained labels
must have matured on prior dates. An OI increase is not an identified seller's
direction: every open contract has a long and a short. Test empirical relations.

## 3. Families and binding variations

### EN136 — combine banking with asymmetric OI, then isolate the interaction

**Question:** Do the two strongest components help together, or merely collect
the same few good days? This is a focused interaction study, not a new indicator.

**16 cells:** calls={AGREE,VETO}; puts={NONE,VETO}; hold={8,12};
profit management={BANK_ALL_100,BOUNDED_RUNNER_100}. All entry windows end14:29;
use T's unchanged legacy chooser/size rules and original E03 envelope. AGREE
and VETO are the literal round11 gates/quantiles; no threshold retuning.
Runner uses the literal EN12785%-net-peak rule with4-minute age cap after the
first target sale; existing hard protection/flat exits always take precedence.

**Controls:** same entries/no OI, calls-only gate, puts-only gate; same exits
on B0; literal S/T; bank-all at the same hold versus runner at that same hold.
Report the factorial interaction
P(bank+gate)−P(bank only)−P(gate only)+P(neither), including displacement and
wallet effects, rather than attributing their sum entirely to OI.

**Preflight:** tag cells already identical to round11, and one-lot runner cases
that cannot split. Count changed call/put admissions and target reaches by year.
**Retain only if:** combined benefit survives removing its best two improvement
days and does not worsen the recent-period loss under the shared acceptance
rules. Otherwise keep the simpler component. Sources:M; OI-dependent.

### EN137 — fast profit-taking while retaining the completed-minute stop

**Question:** Did fleeting profitable spikes disappear before the slow target
check? EN11's instant stops cut recovering winners; fast exits need not apply
symmetrically to profit and loss.

**12 cells:** base={S,T}; target={+100%,+150%}; profit observation={minute close,
completed10-second close,completed1-second close}. Bank all whole lots at a
qualifying observation. Keep the base stop's completed-minute semantics,
hold12 and entry time/contract/quantity unchanged.

No high/low touch fill. Emit an exit intent only after the specified observation
completes; fill at the first later valid observation under ordinary/adverse
spread/capacity assumptions or actual post-arrival depth where available.
No same-second favourable fill or target-price guarantee. If both boundaries
could cross within one source bin, apply the conservative ordering and report
the opposite ordering as a bound, never choose the winner retrospectively.

**Controls:** base close-only, fast-stop-only, both-fast (isolates EN11 noise),
fixed+1/2/5-second order delays on the same underlying tick source.
**Preflight:** exact held-contract S1 coverage and path agreement between minute
and reaggregated seconds, plus altered targets versus missing observations.
**Lesson even on failure:** quantify how much profit giveback is actually
recoverable after costs and arrival, instead of quoting the day's best mark.
Sources:M/S1; report identical-source close-only comparisons separately.

### EN138 — preserve a runner only after whole-lot banking pays for it

**Question:** Can a runner keep useful convexity without making a small winner
resemble an all-or-nothing bet? This revisits EN12's weakly supported idea using
the corrected full-parent fee/risk contract, not a claim it previously passed.

**12 cells:** base={S,T}; first premium target={100%,150%}; required realized
net floor after banking={0,0.25R,0.5R}, where R is this parent's initial full
premium-plus-fee reserve. At the first target observation, calculate the minimum
whole-lot sale whose proceeds cover the WHOLE original buy outlay, its buy fee,
actual sale fees and remaining sell-order reserve, plus the requested floor.
If fewer than one runner lot can remain, sell all; never round a half lot.

On actual bank fills, recompute remaining coverage; do not arm protection from
intended proceeds. A retained runner has the literal85%-net-peak protection,
maximum4-minute runner age and hard flat exits. No add-back, roll or rebuy.
The floor is an accounting objective at observed prices, never a guaranteed stop
fill. Missing exits can still lose the reserved premium.

**Controls:** bank-all with identical target/hold, old half-sale, EN127 fixed
runner, and minimum-return-of-capital without the extra floor. Same inventory,
entry and funding; report fee/quantity effects separately from runner selection.
**Preflight:** count actual two/three-lot target states and distinct sale choices.
If fewer than5 changed runner states, label rare-event/inconclusive and stop
parameter expansion. Sources:M; S1 validation when exact contracts are covered.

### EN139 — test new OI information, not the same persistent OI level

**Question:** Does a change in OI add anything after the inherited OI state and
price trend? Prior OI exits were inert because the level stayed positive.

**12 cells:** increment window={3,5} completed minutes;
condition={level_AND_increment,increment_only}; scope={calls_only,
both_directions,calls_agree_put_veto}. Keep T's14:29 end, banking/hold12,
chooser/quantity. Eligible clocks are the original E03 envelope; no premium chase.

Freeze a basket at12:45: nearest index strike K0, K0±0..4 strike steps, both
rights, weights 1/(1+absolute step distance). Define I(t) as weighted put OI
minus weighted call OI on those SAME18 contracts. Innovation
J(t)=[I(t)−I(t−w)]/max(weighted sum of absolute contract OI changes,1).
No basket remapping between the two endpoints. Zero denominator is uninformative,
not maximal conviction. Use only genuine observed OI endpoints; repeated/stale
updates remain recorded as such. The direction of J is an empirical feature.
Level agreement uses the old literal gate. Innovation agreement means d*J>0;
innovation veto means d*J<0 blocks. No fitted threshold chosen on P&L.
For CALLS_ONLY, puts retain the ungated original E03 decision. BOTH applies
agreement to each direction. CALL_AGREE_PUT_VETO applies agreement to calls
and veto to puts. With level_AND_increment an agreement needs both tests to
agree and a veto rejects if either test opposes; increment_only omits the old
level test. Missing required endpoints always block the affected direction.

**Controls:** old level-only, price-only at identical clocks, level+lagged-J,
date-block direction permutations, and leave-the-traded-strike-out J.
**Preflight:** raw endpoint availability, sign changes, level/J disagreements,
and altered admissions; count independent dates, not minute rows.
**Retain only if:** the innovation contributes beyond level at the same clocks
and survives transaction costs/latency and the common validation requirements.
Sources:M with observed OI; a receipt timestamp is not proof of exchange release.

### EN140 — budget a near/far long-option basket instead of choosing one extreme

**Question:** Is the trade-off between nearer contracts and far-option jackpots
partly an indivisible-lot allocation problem? Test a small basket, not another
economic score that produces the same nearest-strike ranking twelve times.

**12 cells:** base={S,T}; allocation={LEGACY_ONLY,NEAR_ONLY,MIXED};
parent reserve ceiling={1250,2500}. Signals remain the base's own. In MIXED,
reserve half for the legacy contract and half for the nearest affordable
same-direction contract within that half. If they are the same instrument,
collapse to one child/order. Each distinct child requires at least one whole
lot; if either cannot fit, classify basket-infeasible and take no mixed entry.
Do not reassign unused half after seeing a favourable move. Total lots≤3.

Execute opening children in deterministic near-then-legacy order, each with a
bounded aggressive limit and its own buy fee/reserve. Keep a failed second
child as a disclosed partial basket managed under the same parent; no unsafe
undo fill or uncounted retry. First-child admission reserves the whole approved
basket until the second is filled/cancelled conclusively. Two distinct buy
submissions consume the daily two-buy maximum, so no later re-entry.

Bank all children when aggregate net liquidation profit reaches the initial
premium outlay (net100% of premium); hold12 and retain each child's native hard
premium protection. An exit intent for one child cannot reuse another's depth.
Compare ALL allocations with this same parent-level target/management; also
report literal base references. Liquidate children sequentially, never assume
atomic pair sales. Premium/fees, not delta scenarios, define worst-case loss.
The parent's age starts at its first actual child fill and never resets for
the second child. Child-specific buy and worst-case sell charges all count
inside the parent's reserve ceiling; the3-lot cap applies to the whole basket.

**Controls:** equal-reserve single-contract allocations and each basket child
alone, plus no-reentry single-contract controls. Separate convexity allocation
from the fact that a basket uses the second buy slot. **Preflight:** at least5
actually feasible distinct baskets before scoring its interaction; otherwise
inconclusive. Source:M; a new multi-child research state machine needs rigorous
restart/partial-order tests and must not alter production book schemas.

### EN141 — ask whether one more short hold pays, across all open-parent states

**Question:** Can a small model distinguish profitable continuation from pure
waiting cost? EN128's hard progress check and EN50's sparse changes didn't
establish this; sparse doubled winners cannot train a flexible exit model.

**12 cells:** base={S,T}; continuation horizon={1,2,4} minutes;
decision margin={0,one prior-date residual MAD}. At actual age8, with no exit
pending, compare liquidating now with holding until min(age8+h,age12,flat time).
All normal stops/targets remain active. Extend at most once; the three distinct
maximum liquidation ages are9,10 and12. Do not add nominal horizons that all
collapse to the same age12 cap.

Training labels are the incremental **net liquidation** cashflow of that exact
same parent/inventory, with intervening hard exits, against selling now. Use
all eligible historical open states, not just profitable/doubled states. Train
one fixed ridge model (lambda10 after training-only feature scaling): features
current net/R, signed three-minute futures move/entry ATR, and parent net/R
change over the last three completed minutes. Missing required features gives
the fixed8-minute liquidation fallback. Shrink predictions50% to the prior
unconditional incremental mean. Each date has total weight1, regardless of how
many states; fit only matured PRIOR dates; refit every20 covered dates.

At least20 distinct funded prior dates per action/horizon, plus10 prior dates
with eligible age8 states, before activation. No adaptive tree, no leaf support
relaxation, no same-day refit. Choose continuation only if shrunk expectation
exceeds the registered margin. This is a test of a modest model, not a promise
of reliable conditional expectations from a small archive.

**Controls:** always-exit8, always-hold12, prior unconditional continuation,
matched-frequency date-random continuation and original EN128. **Preflight:**
rolling support at EVERY fit, identical horizons, first actual fit date and
post-fit distinct decision support. If support never arrives, no money-based
ranking or claim that the learner failed. Sources:M, exact-contract S1 audit.

### EN142 — react fast to durable damage, slowly to a transient stop touch

**Question:** Can persistence distinguish EN11's recovering stop touches from
genuine failure? This tests a conditional exit, not simply a tighter stop.

**12 cells:** base={S,T}; below-stop persistence={5,15,30} seconds;
confirmation={PREMIUM_ONLY,PREMIUM_AND_FUTURE}. Existing completed-minute stop
and all mandatory exits are always active; the new rule may only exit earlier,
never hold through the old stop. Keep banking/hold12 unchanged.

Start/reset a timer from completed second closes of the exact held contract
below/above its native stop. Missing seconds invalidate continuity and reset
the timer, not prove continued damage. Futures confirmation requires an adverse
signed change over that SAME interval greater than the median absolute
same-length change from the preceding20 valid non-overlapping intervals that
completed before the timer began. Missing training/future observations means no
fast overlay; it never disables the ordinary stop. Use next-observation fills.

**Controls:** instant stop, native minute stop, same lag/persistence with no
futures confirmation, and random matched-frequency early liquidation. Compare
loss avoided with recovering winners cut; list both individually. **Preflight:**
second coverage and count stop episodes/timers that actually differ from the
native stop. Seconds gaps cannot be interpolated. Sources:S1; M for native
reference only, not a substitute high-frequency tape.

### EN143 — execute an exit against fresh depth with a bounded urgency policy

**Question:** How much of a paper target is saleable once an exit order exists?
EN131 tested admission; this family concerns profit and stop liquidation.

**12 cells:** base={S,T}; target-order deadline={1,2,5} seconds;
initial bid-walk limit={one tick,1% below arrival best bid}. Walk fresh displayed
depth in whole lots with a marketable limit; consume it once. Any target residual
at the deadline becomes a more urgent capped liquidation, constrained by the
same position/risk ledger. A stop/flat exit preempts the target's waiting period
and uses the existing urgent close policy immediately. No waiting for a better
price during a stop or beyond the exchange close.

Freeze the urgent cap and its retry cadence from the current paper execution
contract before scoring; never choose it per observed outcome. If there is no
valid bid within that contract, remain pending and report assumed/unresolved
valuation separately. Do not guarantee that liquidation always fills.

**Controls:** immediate same-arrival aggressive liquidation, original exit
policy, and deadline-only changes; retain rejected/partial exits. Report latency,
slippage, fees, incomplete exits and missed target receipts, including outages.
**Preflight:** source gate of20 qualifying synchronized packet expiries per claimed index,
with timestamp/age and executable held-strike depth coverage≥80% of required
decision seconds plus gap masks. The existing one exported NIFTY expiry is
insufficient; no SENSEX packet coverage is implied. Breeze candles do NOT unlock
this family. Synthetic state-machine work may proceed; market P&L stays gated.

### EN144 — a feasible controller choosing among two actual funded policies

**Question:** Can adaptation beat simply leaving the banker or OI policy on?
Repair the EN135 experiment-design defects instead of just loosening support.

**16 cells:** prior window={expanding,last120 covered expiries};
utility={net/R,(net−0.5*absolute negative net)/R};
uncertainty penalty={0,one bootstrap standard deviation}; fallback={S,T}.
Actions are S,T,cash. Choose ONCE before the first entry window using only prior
completed-date independent policy labels, then lock the selected whole policy
for the day. No intra-day profile switching after ignored/unfilled opportunities.
This intentionally simpler controller tests adaptivity with enough observable
outcomes, not an unidentifiable intraday action-value tree.

For every fit/window, require60 prior covered date labels, at least10 distinct
funded dates for EACH policy, and20 distinct funded dates in their union. Both
policies must satisfy support before the controller activates; otherwise use
the literal fallback and record that fact. This10-per-policy threshold is a
new proposal for a two-action daily model with no leaves, not a post-score
relaxation of EN135's20-date rule or evidence that10 is statistically adequate.
The developer must reject an infeasible rolling schedule before scoring and
report wide uncertainty; never reduce this floor after results.

Each prior covered date contributes a standalone2500-allowance net label,
including no-trade days as zero; missing dates are excluded explicitly. Here
R=2500 per date, rather than each action's varying spent premium. Funded-date
support is counted separately from the number of zero/overlapping labels.
The fixed prior is that policy's expanding-history utility mean before this fit;
if it doesn't meet support it isn't a fitted action. Shrink window means50% to
their fixed prior (expanding-window shrinkage is intentionally identical to its
unshrunk mean, not another candidate axis). Bootstrap500 prior DATE draws with a pinned
seed; negative estimated value may select cash. Fallback applies only when no
action has support, never as a secret third fitted model. Once supported,
cash=0 and unsupported policies are excluded; tie selects the fixed fallback
only if supported, otherwise S then T among supported actions. Exits and
reservations use actual fills. Recompute standalone labels on prior dates only;
the evaluated continuous wallet's current cash/brakes still constrain funding.

**Controls:** always-S, always-T, cash, and fixed prior-only selector; evaluate
each over the EXACT same post-warm-up dates and persistent30,000 wallet. Show
fallback-only performance separately. Fit windows with zero supported actions
are a feasibility result, not a learned win. **Preflight:** count support at
every fit before any policy P&L is opened, determine the first supported fit,
and freeze comparable evaluation-date blocks. Require at least3 post-fit blocks
of20 covered expiries; don't demand three calendar years in a two-year sample.
No pooled SENSEX training when its OI sources are absent. Source:M.

### EN145 — when OI vetoes the original side, test whether the opposite side pays

**Question:** Does an OI veto identify a bad direction or simply a bad time to
buy either option? Removing calls helped, but that is not evidence to buy puts.

**8 cells:** opposition threshold={1x,1.5x the frozen level quantile};
scope={original calls only,both directions}; entry action={opposite NOW,
opposite after futures confirmation within2 completed minutes}.
Start with T's original ungated E03 opportunity clocks before14:30. Where there
is no strong opposition, retain exactly T's admission decisions (including its
rejection of calls without positive agreement), direction and management. On
strong opposition, the registered action
may replace the original intent; never open both sides. Confirmation requires
the futures close to move in the replacement direction beyond the original
decision close within2 minutes, with OI still supporting that direction. Abort
if not, or if any base late-entry/cooldown/source rule blocks admission.

Pick the replacement side's own affordable legacy contract with the exact same
remaining worst-case allowance; no naked shorts or extra ticket. Manage it with
bank100/hold12 and the ordinary hard stop. No flip after a loss or exit and no
chasing already-open adverse positions. An unfilled aborted intent counts as a
buy submission if it was actually sent; don't refund it retrospectively.

**Controls:** cash on veto (literal T where equivalent), original direction,
unconditional opposite side and date-seeded random side at the same candidate
clocks; a same-delay original-side control for the confirmation arm. Separate
direction contribution from timing and contract affordability. **Preflight:**
threshold nesting, actual opposite-side availability and ≥5 altered independent
dates to screen; ≥20 changed parents still needed for a forward nomination.
If both sides lose on veto clocks, the lesson is cash, not a higher-confidence
indicator. Source:M with OI; requires frozen quantile and source timestamps.

## 4. Implementation sequence and outcome-blind preflight

1. Read the archived rules and round11's verifier, implement a VERSIONED engine
   successor. Preserve every old source/result/registration and score marker.
2. Register exactly these axes, controls, source manifests and IDs. Resolve any
   ambiguity in a written IMPL12 before results. Nominal cells are124; inert
   aliases/old duplicates remain visible but are not separate confirmations.
3. Free preflight: per-index date/contract/OI/second/packet coverage, feasible
   basket geometry, whole-lot affordability under each brake, per-fit rolling
   support, nonidentical actions, target/stop state support and exposure history.
   Count opportunities/funded geometries without printing financial outcomes.
   Unsupported families stop at INCONCLUSIVE/UNAVAILABLE; no substitute strategy.
4. Before money: full hooks-off parity, source-prefix/future perturbation,
   pending-order/partial-fill and crash-restart tests, fees/reserve identities,
   one-lot and basket cases, truncated whole-pipeline rehearsal with no P&L.
   Complete the rehearsal BEFORE freeze this time. A basket/profit model is a
   new contract, not automatically covered by round11's31 passing tests.
5. Freeze source/code/data hashes, all grids including known aliases, comparators,
   date exposure/splits, bootstrap seed, budgets, cutoffs and selection rules;
   commit before scoring. Freeze the candidate before opening newly sealed data.
6. Score each frozen development configuration once, independently verify sampled
   reruns including full stressed receipts, reconcile all ledgers and report
   every unavailable/failed/inert cell. Never erase start markers for a rerun.

Suggested priority: EN136 first; EN137/142 when seconds are verified; EN138
only if whole-lot support exists; EN139/145 entry information; EN140 baskets
after geometry; EN141/144 only after rolling feasibility; EN143 packet-gated.
This is a question-priority list, not permission to omit failed results.

## 5. Evaluation that is demanding AND possible

This document is a proposal. The developer must freeze the implementation
resolutions and exposure-aware evaluation contract before any new scoring.

**Separate four verdicts:** mechanically correct; historical component useful;
eligible for a new forward experiment; qualified for production. Only the
first two can be established by reworking the existing studied archive.

For development reports, show ordinary/adverse/catastrophe independent sessions,
ordinary/adverse continuous wallet, all covered and no-trade dates, fees, marked
drawdown, halt date, swept profits, time underwater, affordability rejects,
maximum open reserve and filled-model versus assumed P&L. Report one-best and
two-best profit days removed, and separately best improvement days removed.
Use exact same-date/same-source entry+1 minute and second-based1/2/5-second
delay controls. More observations within a date do not increase its sample size.

**Exploratory forward-registration gate, not statistical proof:**

- Source/mechanics checks pass. At least20 changed independent parents versus
  the declared comparator and5 actual changed mechanism decisions; otherwise
  label promising/sparse, not a failed economic hypothesis or a nominee.
- Positive absolute adverse continuous wallet; no ordinary/adverse halt.
- Positive paired adverse total and nonnegative paired total after removing
  its best2 improvement days versus both its exact comparator and S, on the
  same dates. Also report EN87/nativeE03/EN55, without substituting them as weak
  primary comparators. For an S-based overlay, unchanged S is the correct null.
- No negative aggregate improvement in the most recent40 covered development
  dates, with ≥5 altered decisions there; otherwise recent evidence is negative
  or too sparse. Never redefine the recent period after inspecting results.
- Historical full-calendar policies: improvement in≥3 eligible calendar years;
  a year with no possible altered decisions is not a positive year. Feasibility
  is checked before scoring. Unsupported years yield an incomplete screen.
- Trained/delayed-start policies: use≥3 post-fit20-expiry blocks, nonnegative
  in≥2 and positive aggregate improvement; always compare fixed components
  on those exact dates. EN144 must beat both S and T, not fallback alone.
- No larger adverse liquidation drawdown than the deployable comparator in
  the primary nomination track. A profitable higher-drawdown variant is a
  disclosed trade-off track, never a claim to meet the owner's mitigation goal.
- Positive paired improvement in the supported causal-delay stress versus the
  same-delay comparator. If a fine-time source is missing, don't claim latency
  robustness from minute bars; limit the eligibility claim accordingly.
- Index-specific qualification is allowed and named. No requirement to fake
  unavailable SENSEX OI or count a NIFTY-only rule as a joint-index success.

Rank distinct eligible policy hashes by adverse paired improvement without
their best2 improvement days; tie-break smaller marked drawdown, then stableID.
At most TWO new unique forward registrations in this round, selected BEFORE
opening sealed validation dates. Keep all failed cells/selection counts.
Do not declare significance from repeated searches on already-studied dates.
Any inferential analysis must respect date clusters, skewness, all searched
families and its own calibration limits. A better p-value cannot create fresh data.

On any genuinely new, never-exposed history: locked candidates only, literal
comparators, no retuning. Mark the cohort historically unseen/transfer versus
prospective according to actual exposure/calendar. Do not treat retroactively
chosen old dates as chronological future data. If the preflight exposure check
finds none fresh, state that plainly. Future sessions need separate immutable
registration, coverage monitoring and an adequate funded-trade count/power
assessment; don't promise20 sessions can prove sparse policies.

## 6. Anatomy and developer deliverables

Keep PLAN12, IMPL12, STATUS12, README, ANATOMY12, COMPONENTS12 and all-cell
tables; source/data/exposure manifests; preflight and rolling-support grids;
every nominal trial/alias/control; independent and continuous per-day/parent
cashflows; missing-source and affordability ledgers; and verification receipts.

For each family answer: how often it could act; what actually changed; exact
money/fees it saved or lost; which winners it cut; whether it changed funding
of later trades; best-day dependence; recent-period behaviour; and what remains
unidentified. Record counterfactual missed opportunities including zero days,
not only filled trades. A useful negative result closes a question with those
facts; it is not an excuse to add another hidden grid.

Update shared docs with actual implemented/scored/deployed status per commit,
regenerate atlas only if its source scope changes, and immediately check commit
consistency. No normal F&O, E03.2/EN55 forward-registration, live recorder,
Production or margin change is authorized by this proposal. No promised profit.

Primary references and their limited relevance:
docs/research/simulation/2026-11-18-expiry-en136/SOURCES12.md.
