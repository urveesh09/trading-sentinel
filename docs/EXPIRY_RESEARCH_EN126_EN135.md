# EN126–EN135: preserve executable profit, then broaden the opportunity set

Proposal, not implemented or scored. Owner request: ten meaningful families of
variations, learning from round 10. Review and receipts:
`docs/research/simulation/2026-11-18-expiry-en126/REVIEW11.md`.

The objective is positive net expectancy with controlled loss and sustainable
wallet operation. It is not a guaranteed daily return. A flexible policy must
name the observed state, available actions and decision clock. Calling a rule
adaptive does not grant it information about the next candle.

## What changed in our understanding

- EN87 need not be discarded: its eight-minute sell-all control gains
  ₹4,409.49 adverse on the same history. It changes five dates, not hundreds.
- The twelve-minute sell-all gain of ₹7,338.60 against original EN87 includes
  a holding-time change. Compare exits at the same hold before attributing it
  all to the runner. The historical runner advantage/disadvantage is conditional.
- Calls-only OI improves all sixteen round-10 structural pairs. These reuse
  the same opportunities; they are not sixteen independent confirmations.
- Nearer options help NIFTY but hurt SENSEX in the tested books. Contract choice
  belongs in the policy, and transfers need separate evidence.
- A generic state model is unhelpful when EN87 entries already select its trend
  state. Learn incremental action value where actions actually differ.
- A one-minute entry stress is material, but does not measure actual live
  delay. Research must bind signal-bar end, quote receipt, decision and fill.

## Gate zero: research correctness before new P&L

Implement versioned research modules in a new folder. Preserve every old freeze,
ledger, registration and report. These fixes do not authorize runtime changes.

1. Delayed sales must remain pending until their actual fill time. Keep inventory,
   risk reservation and unavailable cash until then. Observe no future price or
   volume at an earlier event. Advance cooldown, runner state and wallet only on
   actual fills. Independent prefix tests must include execution stresses.
2. The controller receives the real book's flat/open/pending/rejected/fill state.
   Potential signals while open cannot change its selected profile or switching
   memory. Persist controller state across sessions, outer folds and restarts.
3. Nomination eligibility is distinct from a mechanism comparison. Require an
   explicit deployable comparator, a registered mechanism comparator and a cash
   comparison. Deduplicate before spending nomination slots. A preflight-inert
   model cannot qualify as a learned mechanism because its fallback makes money.
4. A verifier must assert nomination eligibility, unique policies, comparator
   identity and ranking; merely printing these fields cannot produce PASS.
5. OI dependencies remain typed. Distinguish unavailable OI from zero, and record
   update cadence. No actual fills are inferred from unchanged OI or a candle low.

Acceptance includes the synthetic reproductions in `defects11.py`, hooks-off
reference parity, whole-lot cost/reservation identities, crash/pending-fill
restart identity and causal prefixes for every new action, not just features.
Re-score corrected stresses/controllers as explicitly superseding research
results, never as another independent strategy win or a rewritten round 10.

## Shared research contract

One own-cash wallet of ₹30,000, no borrowing, no top-ups, no transfer from other
books, no opening short options. Full premium plus buy charges and worst allowed
sell-order charges must fit the parent's reserve. Sum of realised gross losses
and remaining worst-case commitments cannot exceed ₹2,500 per expiry day.
Profits do not replenish that day's loss allowance. A pending cancellation keeps
its reservation; a replacement cannot double-spend it. Max three lots, two buy
submissions and two admissions per day, one open parent. No adding unless a
family explicitly says so; no unregistered extra bets. Exit orders remain enabled
at an entry halt. No hard stop promises a fill at its trigger price.

Use the existing non-resetting drawdown schedule (₹1,500/3,000/4,000), dated
mandatory exits and the 50% positive-profit sweep. The suite must verify the
actual scale function rather than copying an informal description. Native
E03.2/EN55 replicas keep their historical contracts as labelled controls; their
independent-session totals are not deployable shared-wallet results.

Default entries use completed bars 13:00–14:29. A family declaring 14:59 is
explicitly identified below; dated compulsory exits still dominate. Next-bar
marketable fills, ordinary/adverse/catastrophe costs and capacity are inherited
and disclosed. Candle capacity is a proxy, not visible executable depth. Packet
families cannot be manufactured from minute bars. No acquisition is authorized
by this document; use the appropriate skill if separately requested.

Define fixed entry bases, each with the above common money contract:

- **B0:** EN87 clocks, original strike rule, eight-minute hold and original exits.
- **B1:** E03 envelope clocks without OI, original strike/exits.
- **B2:** E03 clocks until 14:59; calls require the original EN87 OI agreement,
  puts are ungated. Preserve the original 2× put preference only inside the
  same total/day/parent caps. Record when caps eliminate that preference.

SENSEX has no OI evidence in this archive: B0/B2 are unavailable there. B1 is
the no-OI transport control; never silently substitute it for B0/B2. Preflight
must establish B2 equivalence to the appropriate EN122 envelope cell or explain
the money-contract difference before freeze. No cells change existing live books.

## Family inventory: 140 cells before controls and deduplication

| Slot | Question | Cells |
|---|---|---:|
| EN126 | Does banking the complete trade transfer across books/contracts? | 24 |
| EN127 | Can a bounded runner retain net profit without unlimited waiting? | 24 |
| EN128 | Does observed progress justify extending the clock? | 16 |
| EN129 | Is asymmetric OI use better than gating every direction? | 12 |
| EN130 | Can contract choice reward net opportunity per committed rupee? | 12 |
| EN131 | Can arrival-aware aggressive entry control stale-signal losses? | 12 |
| EN132 | Can executable option-price expansion identify earlier opportunities? | 8 |
| EN133 | Can banking then conditionally re-entering outperform holding a runner? | 8 |
| EN134 | Does reserving capacity prevent early trades crowding out later ones? | 12 |
| EN135 | Can a small, book-aware policy switcher beat its fixed components? | 12 |

EN131 is packet-gated: 128 bar-policy cells and 12 packet-policy cells.
Any exact old-policy matches are controls with inherited lineage, not new tests.
All grids and preflight revisions must be frozen before new money is inspected.

## EN126 — Bank complete wins, test the transfer

**Grid:** base {B0,B1,B2} × contract {LEGACY,NEAREST_SAME_ROOM} × first target
{+100%,+150%} × hold {8,12}: **24**. Every cell sells ALL remaining lots at its
target; no runner. Keep initial stop, trailing protection and structural exits.
NEAREST_SAME_ROOM uses the existing eligible catalogue, affordability and at
most three lots, not arbitrary ATM options outside coverage. Report one-lot
and equal-reserve companions to separate contract from exposure.

Controls: the same four axes with native partial/runner exits, nearest one lot,
and native E03.2 replicas. Inherit exact round-10 matches without relabelling
them unseen. Report runner-only effect at each fixed hold, hold-only effect at
each fixed exit, and their interaction. Decompose by parent and subsequent
admission, gross proceeds, fees, reserved capital and actual continuous wallet.

**Lesson sought:** is bank-all broadly useful, or just five profitable spikes?
Require separate recent-period and SENSEX results where supported. A few changed
target-reaching parents remain a sparse mechanism finding, even if net is large.

## EN127 — Runner floor on whole-parent net profit

**Grid:** base {B0,B2} × retained fraction of peak net {0.50,0.70,0.85} × first
target {+100%,+150%} × maximum runner age after partial fill {4,8} minutes: **24**.
Use legacy multi-lot selection to give this mechanism a chance to act.

At the target sell the native half, then value the complete parent as realised
net plus liquidation of remaining lots at the current bid minus their sale fee.
Track the maximum of this net liquidation value after the partial fill. If it
falls to the retained fraction of a positive peak, queue exit of all remaining
lots. This is a trigger, not a guaranteed floor. Close at the runner-age cap
regardless of gain. Hard exits have priority. A one-lot parent sells all at
target; it cannot create a fractional runner. Missing bid never means zero
price or a fabricated sale; the time exit stays pending.

Controls: matched native runner, full sale at target and price-based 70% peak
trail. Attribute benefits to net accounting versus tighter trailing versus
shorter duration. Record target-reaching parent support separately from all
entries. More configurations on the same five runners do not increase evidence.

## EN128 — Earn additional holding time through observable progress

**Grid:** base {B0,B2} × checkpoint {8,12} × progress rule {FUTURES,OWN_OPTION} ×
evidence margin {0,1}: **16**. Use nearest one lot, sell all at +100%, and the
native initial protection. At checkpoint h, either queue the time exit or allow
exactly four more minutes; no second extension, no runner.

Freeze entry ATR A. FUTURES progress is d(F_t−F_t−3)/A. Its uncertainty scale is
the median absolute three-minute futures change divided by A, from the 30
completed pre-entry minutes. Require progress > margin × scale and current
whole-parent net liquidation >0. OWN_OPTION uses (bid_t−bid_t−3) per lot, and
requires it to exceed margin × the current full round-trip friction per lot,
again with net liquidation >0. The friction hurdle is a conservative operational
criterion, not a claim that the entry charge is an incremental holding cost.
Missing observations, zero scale or too little history choose the checkpoint
exit. Never extend a losing trade just to avoid recognising a loss.

Controls: fixed h, fixed h+4, the same progress condition with net-profit check
removed, and a seeded training-rate-matched assignment. Measure winners cut
and losers held, not only a better average. This differs from EN116 by asking
about progress in the actual held contract under a bank-all profile, with no
generic trend-state classifier. Deduplicate against EN101/EN112/EN116 lineage.

## EN129 — Asymmetric use of OI, with explicit direction and time controls

**Grid:** calls {NONE,VETO_STRONG_OPPOSITION,REQUIRE_AGREEMENT} × puts
{NONE,VETO_STRONG_OPPOSITION} × last admission {14:29,14:59}: **12**.
Use the original completed-minute S15 and prior-only q_REF, not a newly fitted
best percentile. Agreement means dS>q; opposition means dS<−q. A required source
that is missing refuses that direction's admission and is reported separately.

Use the common money contract, original strikes, sell-all +100% and fixed
12-minute hold. Puts retain 2× preference within the shared caps. Controls:
ungated directions, full two-sided agreement, original EN122 calls-only policy,
and each cell at one lot / no put preference. Record vetoed calls and puts,
their opportunity clocks, later displaced trades and wallet consequences.

**Lesson sought:** is the gain from removing weak calls, choosing a time window,
or changing sizing? Do not announce an OI causal edge from sixteen rearrangements
of the same removed calls. Report calls and puts separately, including 2026.

## EN130 — Economic contract selection rather than nearest by construction

**Grid:** selection score {NET_PER_RESERVE,NET_PER_RESERVE_AND_SCENARIO_LOSS,
NET_PER_FRICTION} × scenario horizon {3,6} minutes × allocation {ONE_LOT,
MAX_THREE_WITHIN_ROOM}: **12**. B2 entries; fixed sell-all +100%, hold 12.

For each eligible strike use the round-10 own-contract ridge response fit
(40-minute window, ridge10, at least15 valid changes), frozen at decision.
Its three-minute scenario premium changes are P(α+βd) for a favourable one-ATR
futures move and P(α−βd) for an adverse one. Six-minute scenarios use 2α and
the SAME one-ATR total move, not twice the directional move. Clamp scenario
prices at zero. Compute scenario net reward G after spread and round-trip fees,
scenario loss D=max(0,−scenario net), full reserve R and friction C.

Scores per lot are G/R, G/(R+D), and G/max(C,tick_value), respectively. Choose
the highest, even if all are negative: this tests selection, not a hidden entry
filter. Missing fits fall back to legacy selection, explicitly counted. Whole
lot allocation and fees are recomputed after the strike is chosen. Hard risk
always uses full premium, never scenario D. Tie-break lower reserve, then
distance, strike and stable instrument ID.

Controls: nearest, legacy, EN115 absolute-rupee response, minimum friction, all
at equal lots and matched reserve. Require rank diversity before P&L. If every
score chooses nearest, record DUPLICATE and stop claiming a response-model edge.
Historical fills always use observed data, never model scenario prices.

## EN131 — Arrival-aware aggressive entry (packet-gated)

**Grid:** admission deadline {2,5,10} seconds × maximum ask/decision-ask
{1.02,1.04} × revalidation {UNDERLYING,UNDERLYING_AND_OPTION}: **12**. Use B2
signals and nearest one lot, bank-all +100%, hold12. This is not another patient
bid strategy. On the first fresh executable packet after a decision, submit a
capped marketable buy; retry the unfilled remainder at most once before deadline.

Require futures to remain on the signal side of the decision futures level.
The stronger rule also requires current bid >= the decision bid. Price cap and
full reserve must hold on each walked-depth fill. Cancel/refusal is an outcome;
unfilled orders stay in the denominator. Consume visible depth once, preserve
time ordering and include simultaneous-cancel/late-fill races.

Minimum research support:20 synchronized expiry sessions with index, futures,
selected contracts, source/receipt timestamps and fresh depth over relevant
opportunities. Run actual packet lags plus 0/1/3/10-second companions. Report
immediate capped buys, cancel-all-on-stale and fixed-cap controls. Minute bars
cannot score this family. Paper depth walks remain modelled fills; passive
queue membership or real exchange fills are not established.

Before live-paper implementation, separately audit read-only Production timing:
signal bar end → computation → quote receipt → paper fill, p50/p95/max and gaps.
The existing entry+1 result justifies measurement, not an assumption of live loss.

## EN132 — Option-price-led expansion before E03's complete setup

**Grid:** lookback {3,5} minutes × friction hurdle {2,3} × all-out target
{+50%,+100%}: **8**. New setup, its own comparison book first; no OI requirement.
At each completed minute choose the nearest eligible one-lot call and put using
current affordability. Inspect each chosen contract's own unchanged instrument
through the lookback. Do not stitch changing ATM contracts into fake momentum.

A side fires when bid_now−ask_lookback exceeds hurdle × current round-trip
friction per share, all lookback prices are observed, and the futures change
has the same direction. If both fire, choose the larger excess divided by full
reserve, with stable tie-break. Enter next bar under the original chase cap;
native stop/structure, max8-minute hold, no runner. First eligible event per
side, five-minute cooldown, max two admissions, 13:00–14:29.

Controls: identical clocks with random/opposite direction, futures-only trigger
matched in training activity, and E03/EN87 clocks with the same contract/exits.
Require an opportunity/event overlap table before P&L. This tests an earlier
tradeable-premium signal, not simply loosening E03 trend strength. Costs and
wrong-way continuations may still defeat it. Investigate adverse-selection
markouts even for rejected or unfilled orders; preserve the full event universe.

## EN133 — Bank, then pay again only for a held continuation

**Grid:** underlying breakout tolerance {0,0.5} entry ATR × confirmation
{1,2} completed bars × second-parent target {+50%,+100%}: **8**. B0 primary,
legacy contracts, bank all at +100%, hold12. Only after a target sale ACTUALLY
fills may a second admission arm. This is a new parent/order, never a free runner.

Freeze the futures level at the target decision. Within four completed minutes
after the fill, require d(F_t−level)>tolerance for the specified consecutive
bars and d(F_t−F_t−1)>0 on the last bar. Then buy nearest one lot, subject to
remaining daily loss allowance, admission/submission limits and fresh full
premium reserve. It gets the native stop, chosen target and a four-minute hold.
No third ticket, no averaging, no reset of loss budget or wallet brake.

Controls: bank and stop, native runner, immediate re-entry with the same second
lot, EN65's archived extra-bet rule. Report additional fees, risk reuse, missed
other setups and the parent pair's net. Fewer than five actual re-entry parents
means activation-limited, not an invitation to reduce the confirmation rule.
This explicitly revisits EN65's losing extra bets with price acceptance and
actual post-fill sequencing; reject it if the same failure persists.

## EN134 — Reserve opportunity, not more total capital

**Grid:** early budget fraction {0.25,0.50,0.75} × release time {13:45,14:00} ×
early setup {B0,EN132_LITERAL}: **12**. EN132_LITERAL is fixed to lookback3,
friction3, target+100%, hold8; it is not the best EN132 cell selected afterward.
Before release, early admissions have only their fraction of the same ₹2,500
loss allowance. At release, the remaining uncommitted allowance opens to B2.
Unfilled early reservations are cancelled and released only on confirmation.

Use nearest one lot, bank-all +100%, hold12 for B0/B2. Early trades may finish
normally but cannot be closed just because a later setup is attractive. One
open parent, two admissions, no resetting exposure or realised-loss counters.
If an early fraction cannot afford a lot, record it as an affordability result.

Controls: greedy union with full shared budget, B2 alone, early setup alone,
the same time partition without reserved capital. Attribute separately to fewer
early tickets, lower early size and preserved later admissions. This addresses
EN09/EN120 crowding without knowing which later trades will win. There is no
assertion that reserving for an unseen opportunity improves expectancy.

## EN135 — Small controller with actual book feedback and shrinkage

**Grid:** shrinkage toward unconditional action value {0,0.5,1} × training
history {last60 covered expiries,all prior} × fit-instability penalty {0,1}: **12**.
No HMM, deep model or unrestricted search. Route only at actual flat, eligible
opportunities. Actions are fixed literal profiles: original B0; B0 nearest
one lot/sell-all100/hold12; B2 nearest/sell-all100/hold12; and cash. They do not
inherit the best grid result later. If actions have identical eligibility at a
clock, keep one event and evaluate available actions, not duplicate tickets.

Use a depth-one regression stump on {elapsed session fraction,current one-lot
friction/reserve}, with date-balanced training labels from standalone simulator
lifecycles under each action. Require20 prior funded dates for each action and
20 distinct dates in each leaf before splitting. Unsupported actions are
excluded. Model output is expected adverse net/₹2,500 minus half expected loss
and the grid's date-bootstrap fit-instability penalty (200 fixed-seed draws).
Shrink leaf scores toward that action's unconditional prior-date score. Choose
the largest score >0; ties choose the simpler fixed profile. If no action is
supported, fallback to B0 at its own clocks, otherwise cash.

Refit every20 completed expiries, label completion strictly before fit. Freeze
the admitted profile through its lifecycle. Update switching state only after
real accepted/admitted transitions, never signals ignored while open. Serialize
wallet, pending orders, model identity and controller state together. Controls:
all fixed components, unconditional chooser, fixed-priority union and corrected
EN120. Compare learning with its best fixed component using prior-only
selection. Choosing the fixed policy is a useful outcome; it is not a learned
edge. Sparse data may make the entire family support-limited.

## Evaluation, stopping rules and deliverables

All existing dates have been repeatedly studied. New scores on them are
development screens even with chronological folds and a pre-score commit.
Freezing today's rules does not restore an untouched historical holdout.
Use two distinct levels: controlled component contrasts at fixed geometry,
and complete shared-wallet policies including displacement, brakes and sweep.

Preflight reports units, source identity, activity, missingness, affordable whole
lots, state occupancy, distinct actions and exact duplicate lineage before
P&L. Do not repair inactive rules using winners/losers. One outcome-blind revision
is allowed only with original cells retained and the reason frozen. Existing
round-10 nominations are not edited. If a family is already exhausted or its
mechanism cannot be identified, document that and do not invent replacement
trials just to fill a table.

For learned-policy development use the existing chronological initial100 and
20-expiry outer blocks, with prior-only inner fitting and purge of unfinished
labels. Report sparse support and fallback explicitly. The complete controller
and wallet continue through boundaries. No threshold/feature/selection edits
after scoring starts. Record all trials including duplicates, unavailable and
zero-trade cells. No per-index cherry-picking disguised as universal success.

For every fixed/learned policy show ordinary/adverse/catastrophe independent
and continuous results, actual cash/swept balance, drawdown/halt, fees, slippage,
fill count, unresolved exposure, recent2026 results, per-year and per-index,
paired per-scheduled-expiry difference, parent-level gains AND opportunity
displacement, results without best1/2 days, and entry/exit stresses. Attribute
changed-parent support using mechanism-eligible parents, not all unchanged
entries. Same five runners through four families remain five observations.

Predeclare maximum two UNIQUE forward observations. A nomination must show a
positive absolute adverse continuous wallet, beat its deployable comparator in
the same money contract, avoid halts, retain nonnegative improvement without
its two best improvement days and show credible support for the actual changed
decision. A five-parent exit result can justify only a labelled exploratory
shadow, not qualification. Do not lower registered support/year criteria after
reading results. Compare with the best fixed component and cash as well.

Before any prospective run, compute expected changed-parent accrual and freeze
a feasible review duration. Forty expiries are not automatically enough for
EN87; its old rate implies roughly158 expiries for20 entries, and runner cases
are much rarer. Keep existing EN55 registration separate. No significance
claims from the known miscalibrated test; calibrate the entire new selection
procedure with skew, dependence and costs or keep inference descriptive.

Required handover: IMPL11, source/registry/data freeze, preflight and test
receipts, every trial and result, ANATOMY11, COMPONENTS11 (matched factorial
effects and interactions), README and status; source manifest and environment;
specific comparisons that failed and why. No strategy goes to Production from
this proposal. Normal F&O and other modules stay outside its implementation
scope. Primary-source research and transfer limits are in SOURCES11.md.
