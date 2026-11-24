# Next expiry families: EN261–EN270, with conditional EN271–EN273

Status: developer-ready research proposal, not implemented or financially scored. The proposal
uses the learning through round24, including its preserved errors. Actual executable rules,
source, controls, data, clocks and selection must be frozen and committed before the next score.

Ten primary families contain **77 parameter cells**. Three conditional families add **16 cells**.
Controls, exact aliases, controller views and execution stresses are additional reported arms,
not independent discoveries. EN274/EN275 remain unallocated for findings during implementation.
Do not spend them merely because a registered variant loses.

## 1. What we are trying to improve

The new development reference is **B = EN251:0002**, index-only inputs with5s source-age cap,
original contract picker, original causal master opportunities and the inherited lease management.
It made modeled+1750.36 on three exposed expiries. Most of that comes from one SENSEX trade.
It is a research reference, not a nominated or deployed successor.

The key questions are:

1. Does executable-price evidence support the apparent gains?
2. Can profit protection distinguish a temporary retracement from genuine damage, without a small
   entry-price difference deciding whether the whole move is captured?
3. Can information policies distinguish unavailable measurements from valid opposition?
4. Can we retain the existing strict stream's good entries, rather than broadly relaxing it?
5. Do improvements persist in a continuous account and execution neighborhood, rather than only
   in independently reset days or one large recovery?

Do not turn this into “hold every loser until it recovers”. Initial hard loss safety, existing hard
structural stops, expiry deadlines and worst-premium capital protection stay in every primary arm.

## 2. Fixed common contract

### Capital and strategy scope

- Offline research in Dev only. Normal F&O, Production, scheduler, broker and alert delivery are
  untouched. No provider acquisition or new Production export is implied by this plan.
- Inventory remains bought calls/puts. Futures supply observations,not leveraged futures positions;
  no variant may write an option or create negative option inventory.
- Start30000. Daily worst-loss commitment at most10000 and actual available cash, including pending
  orders and fixed exit escrow. No margin, borrowing, top-ups, sale-proceeds recycling or credit
  from unrealized profits. Variable sale charges are funded from sale proceeds, as in risk17.
- B initial ticket cap2500; no additions except EN273. Preserve B's two-campaign/six-submission
  limits except the explicitly declared counter semantics in EN268. Whole lots and real fixed
  costs; a one-lot position never sells “half a lot”. Retain the50% high-water profit sweep.
- Preserve the legacy controller in the primary arm. The protected22000/0.25 controller is a
  separate matched diagnostic, never a reset or a quiet relaxation of drawdown protection.
- Preserve entries13:00 to before15:00 and the inherited15:14 flat decision, bounded by verified
  dated exchange/session restrictions. A pre-cutoff intent cannot fill after the entry cutoff.
- Compare P21, P21-without-adds, original strict EN243:0006 and native E03.2 as references. Clearly
  retain native E03.2's different one-lot/2500-day contract. Add same-quantity comparisons where
  sizing changes. Larger rupee profit alone is not evidence of a better forecast.

Cash/depth trimming must re-walk the quantity actually reserved or bought and recalculate its
fees. Do not retain a larger order's VWAP after reducing its lots. Where a decision reference depends
on quantity,freeze the indicated whole-lot cost curve at decision;use that curve for the reconciled
filled quantity. Never replace the decision anchor with a later favorable quote.

### State, risk units and safety priority

`R0` is initial executed premium plus buy charges and fixed exit escrow, settled when the initial
order is terminal. Freeze it for subsequent risk-normalized arms; adding inventory must not raise
an old profit threshold and thereby undo a protection. Hard safety operates from the first fill;
profit arming/additions wait for entry reconciliation. Record partial-entry handling explicitly.

Separate the inherited overloaded stop into serialized fields for initial hard safety and soft
profit protection. Do not let a profit-lock experiment silently disable the initial premium stop
or initial structural stop. Keep the original peak-retention trail unchanged in EN262; EN263/264
explicitly vary the soft-protection response. Requested protection is not a guaranteed fill.

Record the producer of each level: INITIAL_PREMIUM, INITIAL_STRUCTURE, PEAK_RETENTION, ENTRY_LOCK
or LEASE_FLOOR. The old reason string STOP versus TRAIL depends on whether the level is above entry;
it does not uniquely identify which mechanism raised it. A raised peak trail can still be below
entry and labelled STOP. Classify safety by its producer,not that label. There must be one owner
of the exit intent. Appending a warning after an old immediate exit has already been queued does
not implement EN263. Off must preserve the exact baseline record; enabled hooks must intercept
only their declared soft level before submission,while hard and lease rules keep their priority.

Priority: dated flat/expiry boundary and pending exits; hard initial/structural loss exit; declared
soft-profit action; lease checkpoint; additions; new entries. A halt on entries never disables exits.
Missing bids remain pending/unresolved under the inherited conservative accounting, not fake sales.
WARNING does not pause elapsed hold,lease-renewal or absolute age clocks. A failed due checkpoint
can still exit during WARNING. Freezing a clock would be a different unregistered intervention.

```mermaid
stateDiagram-v2
    [*] --> ENTRY_PENDING
    ENTRY_PENDING --> OPEN: entry terminal with inventory
    ENTRY_PENDING --> ENTRY_UNKNOWN: acknowledgement missing
    ENTRY_UNKNOWN --> OPEN: reconciled fill
    ENTRY_UNKNOWN --> CANCELLED: confirmed no fill
    OPEN --> LOCK_ARMED: registered gain reached
    LOCK_ARMED --> WARNING: soft level breached
    WARNING --> LOCK_ARMED: fresh recovery
    WARNING --> EXIT_PENDING: confirmation or damage or timeout
    OPEN --> EXIT_PENDING: hard loss or flat boundary
    LOCK_ARMED --> EXIT_PENDING: hard loss or flat boundary
    WARNING --> EXIT_PENDING: hard loss or flat boundary
    EXIT_PENDING --> EXIT_PENDING: partial fill or retry
    EXIT_PENDING --> CLOSED: inventory fully sold
    EXIT_PENDING --> UNRESOLVED: expiry boundary without exit evidence
```

Missing acknowledgement is not confirmed cancellation. UNRESOLVED has a separate conservative
valuation/accounting record,not a sale. The diagram is shared ownership;each family's predicates
decide its transitions. In particular it does not give every family permission to delay soft exits.

### Shared clocks and noise

- Retain the native candle baseline's conservative completion/receipt/arrival clock. Use actual
  receipt time for recorded quotes. No interpolation from minute bars into second observations.
- Confirmation requires elapsed wall-clock time and distinct eligible source observations. A held
  as-of value is not repeated new evidence. A stale/missing reading resets soft confirmation.
- For option-price bands use causal5s return noise from the preceding5min, at least40 usable
  non-overlapping return pairs; robust MAD scaling is one predeclared estimator. Convert to price
  units at decision, with a tick-size floor. Persist the frozen estimator/signature.
- For structural index damage use causal60s index-difference noise from the preceding20min, with
  at least15 valid pairs. Do not transplant a5s-efficiency threshold to completed-minute data.
- Exact lookbacks, age conventions, valid-pair counts and zero-noise fallback must be registered
  in effective settings. A missing adaptive input disables only that adaptive soft action; it does
  not manufacture zero volatility or prevent inherited hard/flat exits.

### Opportunity identity and two kinds of comparison

Generate each opportunity from raw market inputs using actual strategy functions. Never use the
historical executed trade list as the counterfactual opportunity stream. Record immutable event
IDs: underlying, expiry date, feature-ready time, source-clock version, direction and episode.

For exit families, an entry-fixed single-campaign comparison isolates management on the same
initial exposure. It is a diagnostic. Separately run the full policy: changed exits may change
later admissions, available cash, campaign slots and halts. Recompute all of those. Label the two
results separately and attribute differences to matched, added and removed campaigns.

For information families generate a common index-only master stream first. Apply policies to its
same event IDs; do not reset or rebuild the master CUSUM after a veto. Keep the original independently
generated futures stream as a separate comparator. Its different signal times are part of its result.

B itself has only the native three-date evidence here. A management analogue on old minute data
must explicitly use its own declared legacy entries,such as TREND_LEASE60 or P21-without-adds;it
is not a197-session backtest of B. Sub-minute confirmations cannot be evaluated from those bars.
EN269 alone directly targets the existing exact-minute strict portfolio. Data-unavailable variants
remain unavailable rather than inheriting an invented higher-resolution history.

## 3. The ten primary families

### EN261 — Executable-trigger and arrival audit (9 cells)

**Question:** are outcomes sensitive to the trigger/fill model rather than predictive skill?

**Grid:** trigger/fill mode `{original candle, quote trigger + original bar fill, quote trigger +
depth fill}` × additional entry arrival `{0,1,5}s` =9. The middle arm is explicitly HYBRID. All use B's
unchanged opportunities, capital rules and management. No passive orders in this family.

Quote triggers use the depth-walk price for the currently owned whole-lot quantity where available,
not a single displayed share or last-trade print. Quotes must be known by the trigger time. Arrival
uses the first eligible received book at/after that order's own arrival within a fixed2s bound,
with2s exchange-age cap. No exact-integer packet equality; all arms use the same lookup semantics.
Record feature-ready, trigger, submission, arrival, receipt, first fill and terminal times separately.

Walk five levels and debit shared liquidity by packet/instrument/side. Test pessimistic versus
fresh-snapshot replenishment as bounds; a new timestamp does not prove our counterfactual impact
was replenished. Partial fills charge each actual order correctly and keep unresolved inventory.

**Controls:** one lot; fixed desired quantity versus limit-resized quantity; original model at equal
arrival; unavailable quote windows retained in coverage. **Tests:** source timestamp regression,
one-share depth, same packet consumed twice, partial exits, cancellation/late-fill and restart.

**Data:** Nov17 existing export is the known quote overlap. Other native days can run BAR arms but
cannot acquire quote fidelity by analogy. Require coverage audits of held-contract/decision/exit
windows:at least90% of held-window seconds must have a valid quote within2s,and every claimed entry
or exit fill must have its required post-arrival packet. Below that,report PARTIAL/UNAVAILABLE or
explicit conservative bounds,never a qualified full quote replay. Missing required evidence is
not a manufactured zero-P&L day or a dropped losing day. Distinguish a demonstrably complete feed
with no new quote from an incompletely recorded feed;they are not the same information state.

**Learning if it fails:** tell whether signal, trigger, spread, quantity or arrival causes the loss.
Do not promote a profitable bar model whose comparable quote question remains unresolved.

### EN262 — Entry-reference stability of profit locks (6 cells)

**Question:** does anchoring a profit floor to the accidental fill price create avoidable sensitivity?

**Grid:** lock anchor `{actual fill, decision reference}` × uplift `{0%,5%,10%}` =6.
The decision reference is the eligible ask/VWAP frozen when the intent is created; BAR arms use the
declared decision ask proxy. Never substitute a later low. Actual-fill/10% reproduces B's lock arm.

Keep the inherited+50%-peak lock arming rule and all other safety/lease rules fixed. After arming,
the requested lock is `max(previous soft floor, anchor*(1+uplift))`. Preserve the initial hard stop
and original peak-retention trail. A decision-anchored floor below a bad actual fill is not a
guaranteed profit floor; report its fee-inclusive realizable net and possible loss explicitly.

**Controls:** B; lock disabled with all other safety retained; same quantities and initial intents.
Stress every admitted fill neighborhood up to its original price cap, including adverse costs.
Do not only replay the low/high prices that happen to save Nov19.

**Data:** native BAR development and quote evidence where present; an independently labeled
minute-compatible management analogue may use old history. Do not pool them.

**Learning:** separate entry cost from the geometry of the protection. If decision anchors increase
losses elsewhere, reject them despite rescuing the SENSEX recovery.

### EN263 — Warning state for soft-profit breaches (9 cells)

**Question:** can brief noise be tolerated without delaying a genuine initial loss stop?

**Grid:** soft-breach persistence `{0,2,5}s` × buffer `{0,0.5,1.0}` option-noise units =9.
On an armed profit-floor breach, enter WARNING; confirm only while executable marked price remains
below `floor-buffer*sigma_option`. Clear the warning if it recovers; reset on missing/new-source gaps.
Freeze sigma at that warning's start;do not widen it during the drawdown to postpone confirmation.
Buffer0/persistence0 is the unchanged immediate soft-exit reference.

Hard initial/structural exits remain immediate. Also request immediate exit if marked price breaches
`max(initial hard stop, soft floor-2*sigma_option)`; this is a fixed emergency guard, not another
optimized axis. Flat time overrides warnings. Do not cancel an exit already submitted because the
next price recovers; order reconciliation must finish first.

**Controls:** immediate exit, fixed delay without recovery cancellation, identical elapsed-time
sampling and unchanged safety. **Tests:** one stale quote repeated, warning-reset-rebreach,
gap through both floors, pending-exit recovery, no-seller exit and process restart.

**Data:** genuine seconds/quotes;2/5s semantics cannot be claimed from minute candles.
**Learning:** measure false soft exits saved versus additional loss from waiting, not just best gain.

### EN264 — Thesis damage on the new entry stream (6 cells)

**Question:** can the system distinguish an option-profit pullback from loss of the underlying thesis?

**Grid:** adverse index displacement `{0.5,1.0,1.5}` index60s-noise units × persistence `{0,5}s` =6.
Apply to B's opportunities, explicitly including its index-only admissions. The reference is B,
not only the P21 parent used by round24's primary EN253 experiment.

At entry freeze the directional boundary from the previous60s observed range (low for calls,
high for puts). After a new favorable extreme, a candidate60s trailing support/resistance may
ratchet only after30s of observed acceptance, using information available then; never backdate a
confirmed pivot to its earlier extreme. Log the exact boundary and acceptance start.
For calls the candidate is the preceding60s low;for puts it is the high. Freeze a candidate when
it first improves the existing boundary;new extremes do not restart its timer every tick. Discard
on a crossing back through it or a stale observation gap. After30s acceptance,ratchet once and allow
a new candidate. Freeze the noise scale at each accepted boundary. Pre-money geometry checks must
flag damage levels already dominated by an inherited hard stop as redundant,not new risk control.

An unarmed losing position may exit earlier when it breaches that boundary by the registered
noise amount for the registered persistence. On an armed soft-profit breach, request exit on
the same confirmed damage; otherwise allow at most10s in WARNING before exiting. Initial hard
safety remains immediate throughout. These fixed rules test one unified thesis-damage policy.

**Controls:** B, premium-only response at matched delay, structure-only response, fixed10s wait,
LOSS_ONLY and SOFT_PROFIT_ONLY ablations of this same rule.
Attribute earlier-loss exits and soft-profit rescues separately. **Data:** native seconds/quotes;
old minute results are a separately registered analogue only if the elapsed predicates survive.
**Learning:** test the Nov23-type losing entry that the previous parent-only exit experiment never
contained, while checking how many eventual winners the rule removes.

### EN265 — Evidence-renewed holding leases (6 cells)

**Question:** after a position qualifies to run, when is continuing to pay option decay justified?

**Grid:** renewal length `{2,4,8}min` × checkpoint progress hurdle `{0,0.5}` index60s-noise units =6.
Keep original pre-lease arming and the inherited24min base hold unchanged. At each renewal boundary,
measure signed underlying progress since the previous checkpoint and current fee-inclusive marked
campaign net versus its previous checkpoint. Renew only when underlying progress exceeds the
hurdle and net has not deteriorated. All measurements are causal and source-valid.

Use the same entry-information requirements for checkpoint availability; do not accidentally make
an index-only entry require an unavailable futures series to continue. Original JOINT proof is a
separate control. Missing checkpoint evidence cannot grant a free renewal: hard/flat handling stays
active, and absent executable prices produce a pending exit rather than a fictitious sale.

Retain original40min absolute lease cap and15:14 flat boundary. No renewal extends the contract close.
**Controls:** exact B lease, unconditional holds at matching horizons, original JOINT proof and
fixed-time exits. **Learning:** isolate the value of evidence versus simply holding longer, the
confound behind several prior “smart hold” gains.

### EN266 — Pay only for an executable,robust entry (9 cells)

**Question:** can avoiding overpayment protect the exit path without losing every runaway?

**Grid:** allowed option-noise displacement `{0.25,0.5,1.0}` × fractional chase cap `{2%,4%,8%}` =9.
At the intent freeze `limit=min(P0*(1+cap), P0+c_entry+k*sigma_option)`, with P0 the eligible ask
reference. QUOTE uses the full-quantity indicated ask walk and c_entry=0;BAR declares the inherited
extra acquisition-cost proxy `c_entry=max(0.05,0.01*P0)`. Do not double-charge an ask spread or turn
this cost band into extra capital. Round the limit down to the instrument tick.
Reserve at that limit, including costs. Execute only available whole lots within the same limit.
The original8% rule without the noise cap is a control, not silently replaced by one of these cells.

No special catch-up at a price selected after seeing a recovery. Keep B's order lifetime/attempt
semantics in this family; EN268 changes those separately. Track non-fills, missed subsequent gains,
and adverse selection on filled orders. Fixed-lot controls distinguish price savings from resizing.

**Data:** native bars for declared modeled bounds; quote-depth for execution claims.
**Learning:** a less profitable but more stable acquisition policy may be useful, but a cheap
fill selected mainly on falling options is not an improvement. Reject apparent gains from absent
orders or unaffordable lots masquerading as better risk control.

### EN267 — Separate unknown futures evidence from valid opposition (12 cells)

**Question:** can we avoid vetoing a good index event because a derivative cannot be measured,
while still refusing genuine short-horizon opposition?

Generate one B master opportunity stream first. **Grid:** short future horizon `{5,15,30}s` ×
opposition band `{0,0.25}` registered horizon-noise units × unknown fallback `{INDEX_ONLY,INDEX_OPTIONS}` =12.
Use the inherited causal futures5s RMS noise,excluding the current change,and the fixed assumption
`sigma_F,W=sigma_F,5*sqrt(W/5)`. Label this scaling assumption; do not replace the estimator after
seeing returns. Missing/zero noise makes the standardized derivative unavailable.

With `z=direction*(F_now-F_previous_W)` and band `b`, z> b*sigma is AGREES,z< -b*sigma is OPPOSES,
and the inclusive band is NEUTRAL. Classify every same master event. UNAVAILABLE includes
stale endpoints, missing derivatives and insufficient valid noise history. Fresh small changes
inside the band are NEUTRAL, not unavailable or opposing. Require fresh endpoints and a fixed
preceding60s input-coverage check of80%; repeated as-of copies are not new observations.

AGREES passes; OPPOSES vetoes. NEUTRAL/UNAVAILABLE use the registered fallback. INDEX_OPTIONS uses
the already frozen option-response predicate; it is not a newly tuned confirmation. Log the two
fallback reason classes separately. Retain strong index context and executable option-price gates.

**Controls:** B; master events with unavailable/neutral vetoed; master events requiring agreement;
old independently generated futures stream; activity-matched random vetoes. Keep generation,
veto,order and cash effects separate. These observed days are fixtures:zero band happens to reject
the small Nov23 opposition,which is precisely why a noise-band neighborhood and new days are needed.

**Learning:** evaluate whether a market-aware fallback helps,not whether missing data means “buy”.

### EN268 — Order failure,filled campaigns and bounded retry (6 cells)

**Question:** are opportunities lost because unfilled order intentions exhaust the campaign quota?

**Grid:** same-episode retry life `{5,15,30}s` × repricing `{ORIGINAL_PRICE,WITHIN_ORIGINAL_CAP}` =6.
This is an explicit semantic change: count filled campaigns separately from accepted intentions,
failed requests and submissions. It is not labelled an old engine bug. Preserve at most2 filled
campaigns and6 total submissions for the day; retry failures consume submissions,never free attempts.

Keep the intent's original reference and8% ceiling. A retry must still have valid same-direction
context, fresh inputs and cash/reserves, and must arrive before the original entry cutoff. Do not
retry a stopped position under an old episode ID. A new price cannot widen the original cap.

Partial fill counts as a campaign; reserve any remaining live order. Cancellation requests do not
release funds until modeled acknowledgement. A late old fill is processed before any replacement;
unknown order state stays reserved. Never submit a duplicate full quantity against a partly filled
order. Use bounded marketable orders,not an assumed passive fill.

**Controls:** unchanged B attempt semantics; new counter semantics without retries; same episode
with fixed waiting and one submission; fixed quantity versus resizing. Stress acknowledgements at
1/5/30s, rejection, partial fill, lost confirmation, restart and expiry cutoff.
**Learning:** quantify recovered opportunity versus extra adverse trades and messaging/order costs.

### EN269 — Put the state fix inside the existing strict portfolio (6 cells)

**Question:** does EN246 help the actual prior strict-stream combination, rather than just its
standalone trend book?

**Grid:** alignment policy `{CURRENT_MATCH,STORED_MATCH,EXPLICIT_SWITCH}` × state TTL `{60,180}s` =6.
Apply the already defined EN246 state behavior only to EN243:0006's strict stream. Retain its exact
router threshold/hysteresis,original entries,leases,parent P21,slot reservation,release time,
capital and submission limits. Do not substitute the looser EN247/EN255 stream or a different
efficiency representation. Old state,strict-stream-only and parent-only are controls.

Recompute all admissions and wallet effects. The parent rules are unchanged,but changing a stream
can change which parent orders can be funded;report that opportunity cost rather than claiming
the parent's realized trades are necessarily preserved. Normal F&O remains entirely untouched.

**Data:** exact compatible old minute tapes,then correctly labelled native bridge tests. Component
parity must reproduce old EN243 before enabling state changes. **Learning:** does removing four
poor standalone campaigns survive the portfolio interactions that previously defeated combinations?

### EN270 — Minimal composition with ablations (8 cells,conditional)

**Question:** do independent improvements combine or merely fit the same recovery?

**Grid:** three binary components,all off/on =8: (A) EN262 decision-reference anchor with10% uplift;
(B) EN2632s/0.5-noise soft warning; (C) EN2675s/0.25-band INDEX_OPTIONS fallback. These central
choices are fixed before scoring,not selected as each family's retrospective maximum.

Off reproduces B exactly. A/B compose by changing the floor reference then applying one warning
state,not installing two independent exit engines. C gates the common master stream; it does not
create a second portfolio book. Orders,cash and all state retain one owner.

Eligibility: each component must show actual changed behavior,at least5 changed campaigns across
3 development expiries and no unresolved correctness defect. This is a support floor for trying
a combination,not qualification. If unmet,record INELIGIBLE and explain the absent mechanism;
synthetic integration/parity still runs. Do not substitute a different central component to make
the combination eligible after reading P&L.

**Controls:** every component alone,every two-way pair and full B. Require component-attributed
benefit after fees;report interactions and additional/removed entries. **Learning:** prevent a
new “best combination” from being eight aliases or a single-day amplification.

## 4. Three conditional extra families

### EN271 — Net-cash profit floors,with and without thesis damage (6 cells)

Prior cash floors hurt the big runners. Test why,not simply another tighter floor.
**Grid:** retained fraction of positive peak fee-inclusive campaign net `{0.25,0.5,0.75}` ×
eligibility `{ALWAYS_AFTER_ARM,ONLY_AFTER_CONFIRMED_DAMAGE}` =6. Arm at the same baseline profit-lock
event. Use B without additions;freeze initial R0. Peak and current net require a valid whole-position
liquidation mark and modeled costs; missing marks do not become zero-net sell signals.

The damage predicate is fixed EN264 central1.0-noise/5s confirmation,not another optimization.
Compare original price lock,unconditional cash floor and conditional cash floor. Always retain hard
safety and flat time. Never treat the floor as banked cash or new buying headroom.
**Learning:** determine whether the bad part of earlier floors was their unconditional application
while the underlying thesis was intact. Conditional branch must act or be labelled inert.

### EN272 — Common-premium deterioration as an exit diagnostic (6 cells)

**Question:** is an option giving back profit while the directional move remains intact?
**Grid:** return window `{30,60}s` × adverse common-component threshold `{1,2,3}` causal noise units =6.
At entry freeze a near-ATM paired call/put basket,at least2 complete pairs,excluding the traded
strike. Use only fresh positive prices at both endpoints. Define `D=(median(call returns)-median(put
returns))/2` and `V=(median(call returns)+median(put returns))/2` on the fixed basket. Use a predeclared
past-only5min robust scale of V with valid-pair counts; no forward fitting or dynamic basket survivors.

Request an exit when V is sufficiently negative while signed D is nonnegative. Missing basket
evidence is unavailable monitoring,not proof of deterioration. Hard/flat exits stay active.
**Controls:** unchanged B,directional-only exit,common-only exit and matched-time random exits.
**Learning:** this statistical decomposition may distinguish a directional failure from common
option repricing. It does NOT identify theta,implied volatility or fair value. Previous entry-side
option confirmation added little;this deliberately tests a different post-entry question.

### EN273 — One paid addition to a proven move in the new stream (4 cells)

**Grid:** first positive campaign-net arm `{0.25R0,0.5R0}` × confirmation `{GAIN_ONLY,INDEX_PROGRESS}` =4.
Add at most one whole lot,maximum premium-plus-risk-cost reserve2500,while within the remaining
10000 daily commitment and actual cash. INDEX_PROGRESS requires signed3min underlying progress;
GAIN_ONLY is essential because earlier confirmation filters removed winners. No “confidence”
probability is inferred from three days.

Do not add during soft warning,pending entry/exit,missing price,or after the inherited add cutoff.
Use the parent's existing strike. Freeze original R0/lock/lease thresholds;an addition cannot make
an old protection harder to arm or reduce its floor. The added lot has its own hard initial safety;
the original parent's terminal exit closes both through one owned order state.

**Controls:** no addition;one additional lot upfront when affordable; matched total premium/risk;
both joint and separate entry/add delays. Pre-money phase must prove at least one whole lot fits
at the arm;never call an unaffordable unexecuted add safer. **Learning:** test whether the earlier
gain-only addition component transfers to the new entry stream without magnifying false positives.
Run only after the underlying entry/exit mechanics and source fidelity pass.

## 5. Scoring and selection: the lesson counts even when money does not improve

### Before money

Freeze baseline identities,77 core cells,16 optional cells,all controls,and exact eligible cohorts.
For every variant count raw opportunities,valid inputs,veto classes,intentions,admissions,funded
campaigns,changed management events,unaffordable quantities,aliases and coverage gaps. Expose
algebraic aliases before ranking. A counts-only adaptation must be recorded before any financial
reading;never lower support or change a rule after seeing which day it saves.

Every claimed primary/controller/cohort/scenario must have its exact matched control. Fail closed
on missing controls,not silently omit them as happened in some combined-wallet reporting. Preserve
round24's original screens;do not rewrite its nomination files to promote a new favorite.

Verify all-off whole-record parity,causal prefix/future perturbation,source-age boundaries,partial
fees and quantities,immutable initial risk,late fill/cancel/acknowledgement accounting,hard exits
during entry halts and restarts in pending/open/pending-exit states. New code should be isolated
versioned adapters with declared dependency hashes;do not edit prior frozen engine/verifier files.

For a newly named configuration,all-off parity may normalize only a prospectively enumerated set
of configuration/provenance labels. Every order/decision timestamp,price,quantity,fee,cash amount,
inventory transition,mark and exit reason must match. Do not delete decision-relevant state to make
parity pass. Carried-forward unchanged references should match the archived full record directly.
Fresh-process and restart comparisons of the same configuration require canonical byte equality.

### Comparisons and stresses

Keep separate: exact minute studies;minute analogues;native BAR;HYBRID;QUOTE execution models;
independent sessions;continuous same-wallet runs;legacy versus protected controller;fixed-entry
management diagnostics versus full admission replay. Do not splice3 new sessions onto an old
different-fidelity account as though all intervening sessions had run.

Common native stress: added entry/exit delays0/1/2/5/10/15/30/60s;all five offsets of the5s decision
grid;original versus halved/quartered participation;additional spread0.5/1/2;missing/stale bursts;
missed/capped orders;hard gaps;no-exit observations;partial fills and the acknowledgement races.
This is a fixed robustness panel,not extra chances to choose a lucky delay. Evaluate candidate and
control under the same scenario and report changed exposure when worse prices prevent an order.

Report by index/year/expiry-day,including no-trade zero days where data is actually complete.
Missing/unscoreable dates remain missing,not zero profit. Publish normal/adverse results,absolute
and incremental2026 results,fee burden,worst-day/worst-decile,drawdown,cash/vault,total equity,
halting/retention,unresolved inventory,best-day/top-two dependence and whole-campaign opportunity cost.

Two evaluation tracks: (1) recompute unchanged same-risk round24 screens for continuity;
(2) prospectively report a risk/return frontier. A higher-return/higher-drawdown result is labelled
RISK_TRADEOFF,not automatically a failure or a successor. No controller/brake or capital protection
changes are licensed by this second descriptive track. Rare-tail dependence is disclosed,not
“fixed” by cutting every large winner. It requires more independent paths to judge reliability.

### Selection and new data

All old minute history and the three native dates are exposed development. The SENSEX recovery and
NIFTY loss are test fixtures,not holdouts. Family maxima on them are not forward nominations.
Register one central representative per independently acting mechanism before new expiry outcomes.
Keep an online appendix of every tested version and parameter choice,including abandoned variants.

Use complete expiry-session folds and day-level paired resampling,not trades as independent units.
Precommit100 random-side/activity-control seeds and run the same family selection on them;report
the distribution of selected maxima. Calibrate false alarms/power on known-null/skewed fixtures;
if inference is underpowered or miscalibrated,state INCONCLUSIVE instead of inventing confidence.
Chronological development selection must use past sessions only;it cannot make already-seen
history unseen. Never reset the live comparison wallet at each evaluation fold.

At most two distinct development mechanisms should survive for separate prospective registration.
At least20 funded,meaningfully changed campaigns across20 distinct expiries per index is a first
review floor,not proof;actual required evidence depends on effect size and tail dependence. A
prospective successor needs profitable adverse-fill results,credible execution evidence,acceptable
continuous-wallet risk and independently repeated benefit. Three sessions cannot establish that.

## 6. Suggested implementation order and artifacts

1. Lock B/reference manifests and master event IDs; implement EN261 and safety-state separation.
2. Implement EN262/263/264/265/266/267/268 as isolated components with controls; EN269 on its exact
   prior strict-stream baseline. Do not run money until availability and parity pass.
3. Freeze the full proposal's executable settings and selectors. Score each frozen question once;
   preserve invalid attempts and use versioned corrections if a real model defect is found.
4. EN270 only if its mechanism-support floor passes. EN271/272/273 are conditional on usable inputs
   and distinct actions;do not spend the remaining two slots before the new findings justify them.
5. Independently rebuild raw cash,fees,inventory,marks,commitment and controller progression. Rerun
   representative configurations in fresh processes;physically restore and hash all local archives.
6. Publish ANATOMY25,COMPONENTS25,LESSONS25,per-day tables,all configurations/fidelity/control flags,
   quote/clock coverage,errors/corrections and exact Dev/push/deployment status. Update shared guide,
   active plan and handover without incorporating another agent's unsaved work.

Suggested new isolated files: engine25.py for serialized ownership/safety/order state;policies25.py
for component hooks;signals25.py for canonical opportunities and information classes;data25.py for
explicit clocks/fidelity;families25.py for the registry;run25.py for guards/freeze/scoring;verify25.py
and stress25.py for independent acceptance;report25.py for complete controls and attribution.
These names are an implementation map,not a claim that this proposal already created the code.

Source inspirations and their limits are in SOURCES25.md. No recommendation guarantees a profit,
removes risk,or changes the shipped F&O/expiry books. The purpose is to retain useful economic
components while making execution,protection and attribution reliable enough to judge them.
