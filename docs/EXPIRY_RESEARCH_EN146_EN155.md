# EN146–EN155 — capturing executable expiry moves, not chasing hindsight

Proposed November20,2026. **Not implemented, frozen, scored or promoted.**
Ten families,124 nominal variations before controls, aliases and source gates.
Each slot contains a bounded mechanism study; no unregistered extra families.
Review and fresh verification:
docs/research/simulation/2026-11-20-expiry-en146/REVIEW13.md and review13.json.
Research references:SOURCES13.md in that folder.

## Why this round is different

Round12's money reproduces. OI innovation improves the continuous wallet while
removing net winning trades against its own baseline; that is a capital-path
lead, not proven entry alpha. Runners and controllers mostly rearrange a few
old outcomes. Two funded fine-time trades cannot settle execution questions.

New source review also reproduces a minute/second execution mismatch:20%
participation accumulates over a minute for ordinary exits, but resets every
second for fine exits. Equal price/total volume can therefore fill one control
and no candidate. Fix the comparison engine before interpreting speed gains.

The next questions are narrower: choose affordable convexity using time/price
scale; evaluate E03 causally before a minute is over; decline an entry whose
opportunity has already moved; distinguish a right-direction trade with poor
option transmission from a profitable trade that is stalling; and test risk
allocation directly. Flexibility means observable state-dependent actions with
bounded risk, not a larger indicator stack or an unrestricted model.

We cannot promise to profit in every expiry or avoid every loss. A large move
after the fact is not the same as an option profit available after a causal
decision, paid spread, delay and charges. These are falsifiable hypotheses.

## 1. Mandatory research contracts, outside the ten slots

### Same tape and execution for a timing comparison

Implement a VERSIONED successor; preserve all old source, receipts and markers.
Every fine-time candidate and close-only control must use the SAME ordered raw
tape, arrival model, fees, whole-lot rule, liquidity accounting and gap policy.
Both wait until information is actually observable. A completed1-second candle
is not known at its opening; no order fills retrospectively at that opening.

For packet data, walk fresh post-arrival displayed depth once and persist
consumption/cancellation reservations across restart. No passive queue proof.
For candle-only tests, declare a cumulative-participation proxy: liquidity
credit can accrue only from observed post-arrival volume, persists across
seconds within the pending order and is consumed once. No use of the future
minute's total volume at its start. Fix credit lifetime/caps before scoring;
do not accumulate liquidity indefinitely or call it displayed depth. Check
whether provider volume units are shares, lots or cumulative counters first.

Acceptance includes the execution-probe13 example, alternate equivalent tape
partitionings, partial fills, gaps, future-prefix perturbation after rebuilding
features from scratch, and JSON restart with pending orders/remaining credit.
Do not require corrected fills to reproduce a known flawed execution result.
Keep original and corrected matched replay names separate. Minute-only studies
can retain their matched bar proxy, labelled as such; no sub-minute speed claim.

### Money and comparison policy

-30,000 own-cash wallet; total daily worst-case premium plus reserved charges
 ≤2,500; one open parent,≤3 lots,≤2 buy submissions and≤2 funded parents/day.
 No margin, opening shorts, borrowing, top-ups, extra baskets or funded retries.
 Existing non-resetting1,500/3,000/4,000 drawdown brakes and50% profit sweep stay.
-A bearish intent buys a put. Exits close owned lots. Missing quotes, an entry
 halt or a drawdown brake must not disable exits. Pending fills retain cash/risk.
 Both long calls and long puts profit from a rising option premium. Apply the
 trade-direction sign to underlying/stock moves, never invert a put's own P&L.
-S=literal EN126:0002, T=literal EN129:0011 from round11. Pin their rule/source
 identities, not just names. They are research benchmarks, not qualified live
 recommendations. Normal F&O and E03.2/EN55 registrations remain unchanged.
-Native E03.2/EN55 reference wallets MUST use the corrected archived wallet
 contract; round12's four raw native wallet columns are invalid. Tests must show
 zero new trades when their scaled entry budget is zero. No reference repair
 may change candidate rules or silently replace old results.
-Per-family comparator is its literal S/T with identical funding, dates, source
 and stress. Show E03.2/EN55/EN87 too, without using an artificially weak one-lot
 control to manufacture success. For a new entry family, compare a standalone
 identical wallet; don't add independently funded book profits together.
-Except EN148's explicit down-only taper, no risk-contract change. Always show
 reset-each-day results separately from one chronological wallet, risk used,
 affordability refusals, no-trade days, halted days and swept capital.
-Contract/master/fee normalization must be explicit. Current-policy lot sizes
 on old dates are a matched research scenario, not historical broker feasibility.
 No sales beyond the verified contract close; no assumed settlement called a fill.

### Source, exposure and identification

M=minute candles with declared execution proxy; S1=genuine observed seconds;
P=receive/source-timestamped quotes/depth. S1 is not P. Required sources missing
means unavailable, never a simulated zero day. S/T require valid OI; zero SENSEX
OI remains unavailable. A separately named price-only B1 control is not S/T.

Old197 NIFTY/63 SENSEX sessions and inspected additions are development data.
No new downloads, recorder change or Production export is authorized by this
proposal. Inventory existing evidence first. Keep future outcomes sealed after
candidate registration; source enrichment does not make a seen date unseen.
Freeze the common intended-date/contract source mask before inspecting outcomes.
Do not drop only a candidate's losing unsupported parents. Future data gaps
cannot cancel an already-owned position retrospectively: retain pending risk,
unresolved values and full-intent bounds/exclusions. Missing quote history is
not proof that an instrument wasn't tradable, or a simulated zero-trade day.

Preflight must count actual independent dates, altered economic decisions,
affordable lots and source windows BEFORE candidate profits. A parent wrapper,
different exit reason string, duplicate filter or unsupported fallback is not
a changed trade. Match by economic instrument/direction/order clocks/quantity/
cashflows; preserve unmatched, missed and displaced parents. Include original
decision metadata separately. Disable inert axes rather than rescaling them
after money is visible; report their original IDs/aliases.

## 2. The ten families

### EN146 — time-scaled, affordable moneyness

**Question:** Fixed rupee premiums and always-nearest contracts may pay for
different convexity at13:00 versus14:25. Can a time/market-move scale select a
better contract at the same entry clocks without increasing reserve?

**12 cells:** base={S,T}; target normalized OTM distance z={0.25,0.5,1.0};
move scale={REALIZED_NOISE,ATM_PAIR_PROXY}. Entries/exits stay the literal base.

At the decision, F is the verified front-future mark. For REALIZED_NOISE use
median absolute one-minute futures changes over the30 bars ending BEFORE the
decision bar, divided by0.67449, times sqrt(minutes to verified expiry close).
This is a scale proxy, not a normality or direction forecast. ATM_PAIR_PROXY
uses same-expiry synchronized call/put mids at the strike nearest F, times
sqrt(pi/2). It is an approximate priced-move proxy, not a fitted implied vol.
Record the ATM-forward mismatch and fallback-free source requirement. Missing
either scale input blocks that cell; no later/day-high data or future quote.

For affordable options of the intended side with nonnegative OTM distance,
choose the contract minimizing abs(OTM_distance/scale−z); tie lower round-trip
friction, then lower reserve, then strike. Use the old parent room and3-lot cap;
all entry and risk checks still apply. Do not roll after buying. At recorded
quotes, use mids only for state/scale and asks/bids/depth for fills; M proxies
must be named. Intrinsic/OTM classification is a proxy when F has index basis.

**Controls:** literal legacy, nearest affordable, all1-lot, and same-room legacy
allocation. Separate strike choice from quantity/risk. **Preflight:** distinct
contract choices by year/time, affordability at every brake, valid pair timestamps
and move-scale units. If all z cells choose the same option, that is an alias,
not independent evidence. **Sources:**M; S1/P refinement only when covered.

### EN147 — causal provisional E03, not a shifted final signal

**Question:** Existing entry value decays sharply with a minute of delay.
Can the shipped evaluator recognize a durable signal before the minute ends?

**12 cells:** base={S,T}; observation cadence={5,10,20} seconds;
confirmation={1,2} successive qualifying observations. Same13:00–14:29 window.

Rebuild the current minute from only observations already received; completed
older bars remain fixed. Call the shipped E03 entry functions on that prefix,
including its actual feature calculations. Never compute the final minute's
signal and move it backwards. OI gates use the last COMPLETED minute unless a
genuinely earlier timestamped OI update is present. Prior-date quantiles are
frozen; a partial future minute does not update training. A failed/missing
observation resets confirmation. A qualifying direction cannot count a stale
repeated quote as a new confirmation. Contract choice uses the current visible
universe and current affordability, not the later final-signal strike.

Only one initial intent per qualifying episode; no repeated attempts every
cadence tick. Native caps/cooldown apply, and the actual fill starts holding
time. Revalidate at arrival and obey the native limit; don't chase a missed fill.
Use the common fine executor for all arms after the prerequisite repair.

**Controls:** final-minute native S/T; final-minute decision with the SAME OI
age/information rule as the provisional arm; identical cadence without repeated
confirmation; and1/2/5-second arrival stresses. Count early false signals AND
final signals missed. **Preflight:** full partial-bar reconstruction, complete
candidate contract discovery, OI availability clocks, false/confirmed episode
counts and causal prefix equivalence. The present two funded S1 trades cannot
qualify this family. **Sources:**S1 with enough underlying/options coverage or P;
require≥20 covered expiry dates to screen,≥20 changed funded parents to nominate.

### EN148 — smooth the loss-brake cliff without forgiving losses

**Question:** EN139's apparent edge is mostly a funding-path effect. Can we
obtain useful resilience directly with a transparent risk allocator?

**12 cells:** base={S,T}; taper power={0.5,1,2}; daily ceiling={1250,2500}.
At session start let D be the SAME closed-book peak-to-current drawdown used by
the existing wallet, before any current-date result. Set scale to
min(old_step_scale(D),max(0,1−D/4000)^power). Available risk=min(cash,ceiling*scale).
Keep the old hard halt at4000, charges/full-premium reserve and loss allowance.
No weekly reset, stop forgiveness, minimum forced lot, or risk above the old
allowance at the same state. No new sizing decision from the future day's P&L.

**Controls:** original steps and predeclared static risk fractions25/50/75/100%
with the same hard halt/sweep. Compare funded-trade counts, total reserve used,
unaffordable dates, time underwater and ordinary/adverse stress. **Preflight:**
lot-rounding states and whether tapering creates permanent inactivity before a
formal halt. A flat inactive wallet is not a profitable survivor. Attribute any
benefit to allocation, not signal accuracy. **Sources:**M; no new predictor.

### EN149 — bank when the underlying trade thesis has been delivered

**Question:** Waiting for a premium to double can outlive the move we entered
to capture. Is a profitable completed underlying move a better banking event?

**12 cells:** base={S,T}; underlying progress={0.5,1,1.5} noise units;
required net profit={0,0.25R}, with R the actual initial full-premium/fee reserve.
Freeze noise at decision using EN146's30-bar pre-decision estimate times sqrt12.
F_entry is the first contemporaneous future observation at actual option fill,
not the entry minute's later close. At each completed decision bar, if signed
F−F_entry exceeds the chosen threshold AND current net liquidation profit meets
the required floor, request sale of all lots. Otherwise keep base management.
Original stops, target, flat time and hold12 remain active; no extra runner or
rebuy. A requested profitable exit can fill at a loss; do not floor its fill.

**Controls:** replace underlying progress with rising long-option premium
progress, normalized by that contract's own30-bar pre-decision noise times
sqrt12 (same0.5/1/1.5 multiples and net-profit floor, no put sign inversion);
literal bank100/hold12; fixed8-minute exit; and no-reentry versions to isolate
whether earlier banking merely enables a second admission. **Preflight:**
achievable progress since F_entry, net-profit states, actual trigger times and
invalid/zero noise. This differs from EN10's fixed early premium percentage:
the price thesis and costs, not only the option's percentage gain, decide exit.
**Sources:**M; matched S1/P if available and after execution repair.

### EN150 — cancel a delayed buy when its move is already consumed

**Question:** Fast execution is useful only while an entry opportunity remains.
Can we avoid paying for the last part of a move after queue/network delay?

**18 cells:** base={S,T}; maximum order age={2,10,30} seconds;
consumed-move allowance={0.25,0.5,0.75} of the frozen12-minute entry noise scale.
At intent freeze F0, time, noise scale, instrument and native price limit. At
actual arrival, cancel if the deadline elapsed, any native invalidation occurred,
or signed(F_arrival−F0) exceeds the consumed allowance. Otherwise send the
original capped aggressive intent against fresh offers. Do not intentionally
wait, retarget a cheaper strike after a runaway, or invent an earlier fill.
An adverse move isn't permission to buy cheaply if the native thesis is broken.

Pending exchange/cancellation acknowledgements retain reserve; a late accepted
fill is managed as owned inventory. Rejected submissions still consume the
declared attempt budget; no uncounted retry loop. **Controls:** native order at
the SAME arrival, fixed deadline-only, consumed-move-only, and fixed cap-only.
Measure missed winners and avoided losers, not just cheaper filled orders.
**Preflight:** actual source/receive clocks, intent-to-arrival moves, feasible
deadlines, gaps and cap consumption. Use measured delays where present,1/2/5s
as separately labelled stress, not as a fitted latency distribution. **Sources:**P
preferred; S1 can support a labelled arrival/volume proxy, not depth truth.

### EN151 — use new OI deterioration for management, not another entry filter

**Question:** OI level exits were inert. Does a loss of genuinely NEW OI support
identify a deteriorating held trade before the old premium stop?

**8 cells:** base={S,T}; innovation window={3,5} completed minutes;
deterioration={REVERSAL,HALF_FADE}. Use EN139's frozen12:45 basket and weighted
innovation J, with its raw change denominator retained. Missing endpoints or
zero total OI change is uninformative, never opposing evidence. No resampling
of stale observations into multiple confirmations.

Arm only after observing positive signed J AFTER the actual entry. Let J_arm
be that first supportive value. REVERSAL requires signed J<0; HALF_FADE requires
signed J<0.5*J_arm, with genuine nonzero contract OI changes in both cases.
Require two valid successive completed observations plus no signed futures
progress over the last3 minutes. Then request a full exit; all native exits
stay active. Never reject an entry retroactively based on J later in the hold.

**Controls:** unchanged base; old level-only exit; J deterioration without the
futures condition; and matched-frequency date-seeded exits. **Preflight:** arming,
stale/change counts, reversals/fades and triggered held parents. If no useful
events occur, record INERT; don't soften J to force a result. Distinguish exit
timing from subsequent re-entry funding. **Sources:**M with valid original OI;
unavailable on the existing SENSEX archive.

### EN152 — exit when correct underlying direction fails to pay the option

**Question:** A call/put can lose despite correct direction. Can we recognize
unusually poor option transmission instead of waiting for a larger premium loss?

**12 cells:** base={S,T}; residual threshold={1,2,3} pre-entry noise units;
confirmation={1,2} successive completed minutes. Fit the held option's
delta-price regression ΔP=a+delta*ΔF on20 valid PRE-DECISION minute changes;
clip delta to[0,1] for calls or[−1,0] for puts. Estimate residual noise with
median absolute deviation/0.67449, floored at one option tick. No identifiable
slope, absent bars or invalid noise means native fallback, explicitly counted.

At age≥3, compute cumulative price residual from the observable mid/proxy at
actual entry, subtracting a*age+delta*(F−F_entry). Do not treat the initial paid
spread as fresh adverse information. If the future moved in the intended
direction, the parent is net losing after costs, and residual is below
−threshold*noise*sqrt(age), request full exit after the chosen confirmation.
Keep every native stop/target/flat exit; never average down.

This detects a price relationship, not a unique theta/IV explanation: delta
and gamma can change, and the simple model can be wrong. **Controls:** premium
loss-only, residual-only, underlying invalidation-only and matched-frequency
random exit; same entry/quantity/arrival. **Preflight:** fit validity, residual
threshold variation and actual affected parents versus native stop. **Sources:**M;
S1/P confirmation on identical data/execution when available.

### EN153 — bank a paid profit when directional efficiency collapses

**Question:** Can we bank ordinary profitable trades when their momentum has
stalled, without imposing the same small target on strong trends?

**12 cells:** base={S,T}; minimum net profit={0.25R,0.5R};
efficiency floor={0,0.25,0.5}. Over the last3 completed futures changes,
efficiency=signed net change/sum absolute changes. A zero denominator is an
uninformative stall, recorded explicitly; treat its efficiency as0 under this
registered definition. If net liquidation profit exceeds the floor, efficiency
falls strictly below the chosen floor for two consecutive observations, and
no new favourable futures extreme occurred in the last2 bars, exit all lots.
Below the profit floor keep native management. Do not tighten a losing stop
or keep a winner past the native12-minute/flat limit.

**Controls:** same net-profit floor as a fixed target, efficiency-only, literal
base and old runner-only stall policy. **Preflight:** count all profitable
parents eligible BEFORE a doubling event, actual two-observation collapses and
overlap with native exits. This extends EN29's sparse post-doubling runner idea
to the whole paid position; it isn't evidence the old idea already worked.
Measure runners cut as well as giveback avoided. **Sources:**M, matched S1/P optional.

### EN154 — constituent shock with a measured executable lead

**Question:** Is there genuinely new direction information in concentrated
stock repricing before index-option quotes absorb it? Broad15-minute breadth
and contemporaneous futures agreement did not provide such a lead.

**12 cells, NIFTY only:** observation window={1,3,5} seconds;
minimum agreeing names={2,3} out of the dated top10 constituents;
shock threshold={1,2} normalized-noise units. This is a new standalone entry
policy on the SAME30,000/2500 book contract, not extra allocated money.

Use point-in-time constituent identities/weights and corporate-action-adjusted
quotes. At time t calculate each stock's return from fresh received mids over
the window, normalized by that stock's prior30-minute same-window noise.
Weighted stock returns give signed index shock; normalize by the prior
30-minute noise of that same weighted series. Trigger only beyond the chosen
threshold with the required same-direction names and no stale/missing required
weights/quotes. Use13:00–14:29, one first event per direction, native cooldown,
≤2 admissions and the existing affordable legacy contract/stop/bank100/hold12.
Noise uses median absolute same-window returns/0.67449 from nonoverlapping
windows ending before the current observation window. A full30-minute warm-up
must be observed;13:00 eligibility therefore needs stock recording by12:30.
Missing warm-up means wait, never substitute later observations or daily bars.

Before money, demonstrate lead AFTER controlling for already-observed futures
and index returns and receive-time age. A stale index or option quote cannot
be traded retrospectively. Fill at the actual later option ask/depth, with
arrival stress. **Controls:** futures-known-only, index-known-only, date-block
permuted stock shock and same-timestamp random direction; the controls preserve
the candidate's clocks and source mask, unlike EN145's confirmation mismatch.
Report merging with S/T only as a separately frozen later study, never sum
standalone profits or pretend blocked native opportunities cost nothing.

**Preflight:** verify clock alignment, source ages, dated weights, actual
lead after the futures-known controls and affordable post-arrival orders.
**Source gate:**≥20 fully timestamped expiry sessions with dated weights,
stock/index/future/option coverage and≥80% qualifying decision-second freshness;
date/contract gaps retained. Current archive does not establish these sources.
No P&L from15-minute stock bars or assumed present-day weights. Missing data
means UNAVAILABLE. No recorder/production change is authorized here.

### EN155 — complementary management components, fixed before scoring

**Question:** Can managing distinct trade states work better than any component
alone, without another sparsely trained strategy picker?

**14 cells:** base={S,T}; every NONEMPTY binary combination of three fixed
components (7 masks). All-off S/T are controls, not candidate cells.

Components are specified now, NOT chosen by round13 profit:

1. EN149 thesis completion at1.0 noise unit with net profit≥0.25R.
2. EN152 negative-payoff transmission failure at2 residual units,2 confirmations.
3. EN153 profit≥0.25R, efficiency<0.25,2 confirmations/no favourable extreme.

First honour a pending/native mandatory exit; otherwise earliest qualifying
overlay requests a full exit. For identical observation clocks, fixed tie
priority is native hard protection, transmission failure, thesis completion,
profit stall. Negative-payoff and paid-profit states are deliberately disjoint.
No contradictory orders, double consumption, loosened stop or restarted hold.

**Controls:** all-off, each literal fixed component, and explicit pairwise/
three-way factorial contrasts on the same funded dates. Explain synergy only
after removing component main effects and keeping displaced admissions. To
nominate, the compound policy must beat the strongest of its OWN fixed
components in adverse continuous P and paired net, not just S/T. **Preflight:**
actual component activations, overlaps, economic duplicates and independent
state/date support. If a component never acts, identify the alias rather than
claiming a three-part system. **Sources:**M; identical-executor fine refinement
only after the prerequisite. No learned controller or post-score profile choice.

## 3. Preflight, freeze, acceptance and verdicts

Recommended order: fix execution comparability; EN146/149/152/153 for minute
evidence; EN148 to separate capital-path effects; EN151 if genuine OI changes
activate; EN155 fixed interactions; EN147/150/154 only with their source gates.

Before candidate scoring, bind every nominal cell/control, data/metadata source,
same-date comparator, current-policy versus historical feasibility scenario,
no-trade/missing distinction, support schedule, economic signature, execution
stress, startup/restart and cancellation contract. Rehearse full pipelines
BEFORE the freeze, printing only mechanics/source/support counts. Recompute
prefix features from raw data in fresh objects; a cached signal surviving a
future-data mutation is not a valid causality test.

Use a committed implementation/source/data/evaluation freeze and checkpointed
execution. Interrupted runs retain markers and partial checkpoints; recover
without tuning or suppressing failed cells. A later bug fix is a named
successor, with the original outcome and impact assessment retained.

For every policy show independent ordinary/adverse/catastrophe days, continuous
ordinary/adverse wallets, realized-model/assumed writeoff splits, daily/quarterly
net, fees, open reserve, marked drawdown, halts, zero days and missed/displaced
trades. Also report best1/2 profit days removed AND best1/2 improvement days
removed. Fixed-price/cashflow-equal wrappers are aliases, not changed parents.

All old data is screening only. An exploratory forward candidate needs:

-Sources/mechanics/causal timing pass;≥20 independent changed funded parents
 and≥5 ACTUAL changed economic mechanism decisions. Fewer cases are sparse/
 inconclusive, not an excuse to lower support or claim failure of all economics.
-Positive adverse continuous net; no ordinary/adverse halt; improvement over
 its exact deployable baseline in both continuous P and paired independent net,
 with nonnegative paired improvement after its best2 improvement days removed.
-Nonnegative improvement in the last40 covered development dates with≥5 altered
 decisions there; report negative and insufficient recent evidence distinctly.
 Do not move the recent cutoff to hide2026 deterioration.
-Positive improvement in≥3 feasible calendar years for full-history policies.
 A future or late-start validation cohort instead needs≥3 predeclared20-date
 blocks; no impossible three-year requirement in a shorter sample. All are
 descriptive screens, not statistical proof from overlapping family searches.
-No higher marked drawdown than its own baseline for the primary risk-mitigating
 track. A higher-return/higher-loss variant is explicitly a risk trade-off.
 EN148 must beat meaningful static-risk controls as well as show how risk used
 and whole-lot inactivity change; mere survival from not trading is insufficient.
-Positive same-source/same-executor causal-delay improvement versus the same
 delayed base; for M only, limit the claim to bar resolution. For P/S1 evaluate
1/2/5-second arrival stresses, gaps and stale quotes. No fine-time nomination
 from the known mixed minute/second engine.
-EN155 beats its best fixed component. No blanket cross-index claim where OI or
 constituent data is unavailable. A separately valid index-specific conclusion
 is permitted; never manufacture SENSEX OI from zeros.

At most TWO distinct candidates, ranked by adverse paired improvement after
removing best2 improvement days, tie lower marked drawdown then stableID. Use
economic order/cashflow hashes, not a parent wrapper/reason string. Freeze
selected candidates before opening any truly new outcomes. No production
promotion from this development screen. Forward registration must count funded
trades and source gaps;20 sessions alone may be far too few for these setups.

## 4. Developer deliverables and boundaries

PLAN13,IMPL13,STATUS13,README,ANATOMY13,COMPONENTS13,all-cell/alias tables,
source/exposure manifests, per-fit/support/activation diagnostics, failed
preparation and source cases, all independent/continuous parent/order ledgers,
cost/fee/reserve identities, exact sampled reruns and independent nomination
rederivation. Explain what every family changed, winners it cut, losses it
avoided, capital it withheld, source it lacked and what remains unidentified.

Preserve prior archives. No normal F&O, Production, runtime scheduler, broker,
downloader, recorder or E03.2/EN55 registration change is authorized by this
proposal. No opening shorts/margin. Update the shared guide and active plan
with each implementation commit and verify documentation immediately afterward.
Regenerate the atlas when its runtime source/declaration scope changes.
