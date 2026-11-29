# EN584–EN593: repair the comparison, dissect P21, then earn the right to add a source

Planning only, 2026-11-29. Dev base **c491ed90**. No new strategy has been
implemented or scored here. External review is **not requested**, following the
owner's latest instruction; this document has no independent approval verdict.

## 1. What the evidence actually says

The information/entry research has stalled. The engineering and measurement
have improved substantially. Those are different kinds of progress.

EN582 is a valid **SIGN_ONLY** direction result, not a losing money simulation
and not proof that no weak effect exists. Its validator independently rebuilt
the gate-deciding figures. S1's excess move fell from +0.453 ATR on the mined
NIFTY sample to +0.205 on the other NIFTY dates and +0.047 on SENSEX. The latter
two results are near zero without their two strongest dates. Accept the
registered closure: EN576–581, EN582 money and EN583 stay unrun. Do not reverse
the SENSEX side split, alter its horizon or price a rescue variant.

The phrase “chance of seeing this by luck” needs care: these are probabilities
under particular placebo procedures, not posterior probabilities that the idea
is false. The mined 0.7% is especially unsuitable as evidence after selection.

P21 survives as an **unproven research reference**, not an exact deployed
E03.2 successor. The old 197-date table contrasts native E03.2's one-lot,
₹2,500-day-cap control with P21's different admissions, exits and paid adds.
It is a book comparison, not a controlled measurement of entry intelligence.
The later 109-date dated-cost comparison also changes the calendar and cost
basis. Do not subtract its ₹4,858 from the old ₹58,691 and attribute the whole
difference to lots or fees.

Important saved, exposed-history facts:

| Reference | What it tells us |
|---|---|
| P21, ordinary common NIFTY, 109 dates | 84 dates no thesis; five unexpressed; two nonfills; 18 funded. Most inactivity begins before orders. |
| Dated-cost legacy P21, NIFTY | ₹4,858.48 ordinary / ₹4,686.89 adverse; without best date −₹761.24 / −₹726.73. NIFTY 2026 is negative. |
| Amended full-room P21, NIFTY | ₹14,308.65 / ₹14,047.14; same ordinary 18 funded dates. 2026 falls to −₹22,359.21 / −₹23,282.50. More risk did not fix entries. |
| Amended full-room P21, SENSEX | ₹43,235.78 / ₹53,230.97 on six dates; without best two ₹12,428.57 / ₹13,265.30. A source worth observing separately, still only four remaining funded dates and proxy economics. |
| Broad retest, EN565 | −₹16,674.91 / −₹13,491.32 on 42 NIFTY dates, despite its one-date Q gain. A received-depth mechanism did not become a general bar strategy. |

Actual historical tariffs and some volume units remain unverified. “Adverse”
can make more than “ordinary” because it changes which orders fill and hence
the population. It is a scenario name, not an ordered worst-case bound.

Why earlier rounds failed:

1. Many “good opportunities” were selected using a later profitable sale.
   Our causal rules also encounter unsuccessful lookalikes; peak availability
   is not a usable forecast.
2. Entry, contract choice, fill population, exit and size were repeatedly
   changed together. A bigger tail payoff can look like a smarter source.
3. P21 is a narrow setup. An orderly move without its pullback, a morning
   opportunity and a sideways swing can all lie outside its thesis.
4. Loosening that thesis usually admitted negative-expectancy attempts.
   Fast trading still pays spread, fees and adverse selection.
5. Calendar/lot changes and corrected accounting weakened apparent profits.
   Actual bugs mattered; recent negative results do not all arise from bugs.
6. Hundreds of related configurations reused a small set of independent
   expiry dates. EN IDs and overlapping events are not independent evidence.
7. Supposed new information was often a transformation of the same price:
   U=K+CE−PE is not an independent confirmation of CE/PE direction. OI does not
   reveal whether dealers are short gamma, and quote volume is not signed flow.

The target is a system that **assesses every supported expiry**, captures
positive-expectancy opportunities when available and limits funded downside.
Trading every expiry and winning most expiries are separate, unestablished
claims. Increasing the activity counter alone is not an improvement.

## 2. Binding research and capital contract

* ₹30,000 own cash; at most ₹10,000 all-in session commitment, including pending
  orders, full possible premium loss, realized gross losses and fee reserves.
  Stops or unrealized profit cannot fund additional risk. Confirmed principal
  may be released under the audited FIFO contract; profitable receipts remain
  quarantined intraday. No loans, top-ups or funding from normal F&O.
* No new ₹2,500 ticket clamp, three-lot clamp or permanent ₹20k/₹22k floor.
  Exact historical controls retain their settings only under LEGACY names.
  The budget is a ceiling, not a target spend. Repeated losing sessions can
  deplete the account; no top-up is assumed. The 50% flat-session profit sweep
  stays explicit and separate from trading cash.
* **Q / RECEIVED_DEPTH_PROXY:** later received depth, dated whole lots/ticks,
  quote consumption, fees and .25s/3s assumed arrival. Q alone supports modeled
  size/capacity claims; paper replay cannot confirm exchange queue priority.
* **S / TRADE_BAR_PROXY:** completed native 1s bars, lagged availability, later
  eligible open, outward tick/slippage, one physical lot. No depth, receipt
  latency or large-quantity claim. A one-lot scope is an evidence restriction,
  not an owner-imposed risk limit. Use no-better-than-decision-price entry
  stress as well as the ordinary next-open proxy.
* **M:** retained dated-minute P21 engine for exact historical source/add parity.
  Its fees and volume assumptions stay labeled. Do not represent its adds or
  compounded account as supported by the shared S engine, which lacks adds
  and cross-date carry. Preserve the old engine, use new wrappers/adapters.
* Use the shared `expiry_replay` executor wherever its contract fits. A matched
  exit test must bind actual purchases and the intended exit callback; inherited
  target/time rules must not silently override the new policy.
* Existing **affirmatively EXPOSED** data only for development. Never inspect
  C1, reserved Nov19/Nov23 cohorts or UNKNOWN_EXPOSURE rows because a new family
  needs more support. Enforce protection by date/index and immutable source
  identity/hash, not the caller's chosen label. No acquisition or Production
  export is authorized by this plan.
* Underlying windows must use actual completed observations. Native-index and
  parity-U inputs are different estimands. No invented OHLC for U, forward-filled
  ticks, hindsight strike menus, trade-side labels from unsynchronized quotes,
  future constituent weights or assumed news-receipt times.
* New Q source pilots EN590–592 have admission 09:30–15:00, at most six intents,
  at least60s between completed campaigns, last entry before15:00, request
  flat at15:13 and last modeled sale by15:14 (or earlier if the dated exchange
  calendar requires it). C0 means the EN554 RULES.md fee-net −35% stop,
  +50% target and480s limit, preserved as a named test exit, not presumed
  optimal. Entry limit is tick-rounded down at101% of the fresh decision ask,
  2s TTL after arrival, and every fill needs later fresh depth. Same-session
  source limits/cooldowns apply to both sides of controls. Do not silently
  import the EN527 four-OTM-strike picker into a newly named ATM source.

## 3. The ten work slots

### EN584 — One honest comparison and a protected forward scoreboard

**First stage: infrastructure, not a new signal.** Nearest priors: EN476,
EN502, EN546–547, EN554, EN574 and EN582's unbuilt G6 safeguard.

Create an identity table for exact E03.2, P21-LEGACY and P21-10K. It must expose
source hash/settings, original minute/sample construction, early/late/CROSS
branch, chooser, physical lot, tariff, ceiling, sizing/add consumers, stops,
targets, hard-flat clocks, realized funding and continuous/session wallet basis.
Do not call the old NATIVE reference exact deployed E03.2 without full parity.

Three named comparisons:
1. Archived identity/parity controls: replay already saved results only where
   files, dependencies and manifests differ. Otherwise reuse verified hashes.
2. Equal-expression **one-lot, no-add, matched-calendar** source comparison.
   This is a normalized research policy, explicitly not exact P21/E03.2.
3. Separate owner-budget book comparison, preserving each book's genuine
   management. Explain source/quantity/population changes, not just totals.

Build the protected-date guard before a source loader/snapshot can traverse
old C1. Test direct queries, renamed cohort labels, copied snapshots, date-range
queries, cache restores and wrong-index requests. A banned request must fail
before returning prices. The guard must not open the protected data to test
itself: use synthetic fixtures and existing register metadata.

Register an offline forward scoreboard for exact supported references plus
EN527 Q as separate books, not one fictitious account. It starts only on
expiries strictly after the committed executable freeze. First ten completed
eligible expiries are a **mechanics/coverage checkpoint**, not qualification.
One fixed economic review at 20 **pooled P21 funded expiry sessions**, split by index,
with no-trade complete days zero and missing days unknown. No release of C1.
No live scheduler change, downloading or automatic Production export.

**Stop:** unsupported exact identity stays UNAVAILABLE; do not rename a proxy
until parity “passes.” This slot succeeds by making comparisons honest, not by
producing profit. All later money requires its applicable bindings/guard.

### EN585 — Explain the missed opportunities without selecting winners afterward

**Stage: one reusable diagnostic.** Nearest priors: EN503 and EN516. The change
is the denominator and joint attribution, not another hindsight peak map.

On the common exposed calendar, save the complete funnel for every supported
minute and native source event: data available → thesis → branch → original
contract → reserve → intent → fill → exit. Record *all simultaneous gate
failures*, not only the first refusal. Join using stable event IDs; count both
unique dates and non-overlapping episodes. Preserve the archive's source
logic; a second pass cannot secretly relax it.

Three outputs, no new strategy search:
* Coverage: all complete supported clocks, including unsuccessful and no-entry
  clocks. Distinguish no thesis from missing data and no affordable instrument.
* Loss mechanism: actual funded net split into underlying/intrinsic movement,
  extrinsic-price change, entry/exit friction and charges where synchronized
  native inputs support it; otherwise UNKNOWN. For one long option use
  `intrinsic=max(d*(spot-K),0)` and `extrinsic=option-intrinsic`. These are
  descriptive price identities, not separately tradable P&Ls or Greeks.
* Reachability: for the old hindsight episodes, show missed thesis, wrong side,
  menu mismatch, late arrival, sizing and actual early exit separately. Do not
  compare another route's peak with P21's filled contract and blame its exit.

Use every common date; no selecting 2026 losing entries to create a new rule.
Use existing raw records where sufficient. Native failure attribution requires
independent observed spot, not U reconstructed from that same option pair.

**Stop:** if “wrong entries” dominates, close management work without proposing
more stops. If “missing thesis” dominates, prioritize genuinely new sources;
do not spend another sizing round. This extends old diagnostics once, then is
reused by every later family.

### EN586 — Separate P21's specialists before trying to combine them

**Stage: count/identity, then a small dated-cost source ablation.** Nearest
priors: EN57, EN87, EN106, EN201–217, EN489 and EN502. Old no-add comparisons
exist: reuse them where effective orders/economics are identical. The reopening
premise is corrected units/budget plus explicit source attribution, not a new
OI threshold.

NIFTY arms: original combined thesis, EARLY-only, LATE-only. Copy the actual
frozen sleeve IDs and source dispatch; do not infer them merely from entry
hour. SENSEX CROSS is a separate source/index and is never assigned NIFTY OI.
For the source comparison use identical one-lot, no-add execution and the same
chosen exit contract. Run the original source-specific management in a second
named decomposition only if the standardized comparison changes actions on
multiple dates. No 2026-dependent rule and no hindsight best-sleeve router.

Report same-source/same-episode pairs, branch-exclusive entries, slot competition,
fees, net, 2026, worst loss, and removal of one/two strongest dates. Recompute
portfolio effects through a real shared wallet; never sum independently funded
sleeves. The $58k-style book and the normalized source test are different rows.

**Decision:** a source can be retired from future candidacy if its exposed
standalone economics fail; a positive subgroup is only an exploratory lead.
Do not automatically switch to whichever branch won the old history. If the
new wrappers reproduce an existing contrast, label ALIAS_REUSE and stop.

### EN587 — Cut an economically decaying P21 position, not every price dip

**Stage: witness count, then identical-purchase exit pilot.** Nearest priors:
EN11/22, EN214/221, EN304/305, EN450, EN512, EN540 and EN571. Simple stops,
stall exits and early banking have often cut recoveries. This family tests one
specific *cause* on finer independent inputs, not a universal tighter trail.

Open only if EN585 identifies supported cases of favorable intrinsic movement
but negative fee-net option value. For each already funded one-lot P21 purchase,
freeze entry spot, strike/right, paid cost and fee break-even. Observe independent
native spot and option closes, each available with the declared lag.

The new exit requests a sale if: (a) intrinsic value has increased from entry
by at least one round-trip fee amount per unit; (b) the position's current
liquidation estimate is at/below fee-net breakeven; (c) extrinsic value has fallen
from entry; and (d) all three conditions persist for **30 completed seconds**.
A **60-second** persistence arm tests noise sensitivity. Any missing/stale
observation resets persistence. Both are predeclared, not selected by profit.
Original safety stops and the earlier liquidation deadline remain active.

Matched controls: unchanged P21 no-add purchase/exit, and its existing premium
stop. If the candidate merely triggers the same premium stop, record the alias
before pricing it. Do not use an instantaneous calculated intrinsic value as a
fillable option bid. After requesting exit, use the next supported sale and
keep unresolved exposure if no bid/open is available.

**Falsification:** smaller losses purchased by cutting larger subsequent
recoveries, negative matched net under either primary arrival stress, or no
new exit witnesses. Report the recovery cost, not just prevented losses. This
slot may end INACTIVE/SUPPORT_BLOCKED; it must not generate another stop grid.

### EN588 — Test whether P21's idea belongs in the next expiry instead

**Stage: existing-data menu census; money conditional.** Nearest priors: EN16,
EN34 and EN429. EN34's ₹8.9k–11.9k one-lot premium exceeded old ticket caps.
The owner now permits up to ₹10k inclusive of charges. This reopens some
affordability cases, not a claim that next-expiry options have better signals.

At each unchanged original P21 thesis, compare its original same-expiry route
with the nearest-ATM **next listed expiry** at that time. Fix expiry and token
from the then-observed catalogue, not the next currently available series.
Only use actually stored synchronized chains and valid calendar identity.
Quote/book the instruments; do not synthesize Greeks or option prices.

Use one actual lot per supported route and at most the remaining ₹10k session
reservation. Retain original clock/time horizon and named source management;
also show common-entry-date pairs so a smaller fill population cannot masquerade
as better prediction. Premium-relative target changes are expression effects,
not “the same risk.” No two-leg sale, borrowing, short option or margin trade.
No overnight hold. The route is refused if even one lot plus fees does not fit.

**Learning:** quantify whether reduced expiry decay is worth the larger premium
and weaker percentage convexity. If the archive has no next-expiry chain, this
is DATA_BLOCKED after metadata/menu inspection. Do not download it or replace
it with theoretical prices. If the old EN429 test already covers the exact
same budget/menu/exit, reuse it and close this slot.

### EN589 — Give P21 more hours, without making its pattern looser

**Stage: counts first; conditional multi-date one-lot replay.** Nearest priors:
EN44, EN522, EN573 and the EN516 inactivity diagnosis. These studied opening
breaks or all-day retests, not a verified unchanged P21 source in earlier hours.

Freeze the actual P21 EARLY source with only its outer admission window changed:
09:30–12:00 and 12:00–13:00 are two separate arms, with original afternoon P21
the control. Every original lookback, OI/futures condition, price-band rule and
chooser remains. Warmup may delay the first possible entry. The source must
not consume a range or anchor that becomes available only at 13:00; if its
actual contract cannot be extended without redefining those semantics, stop
and report that incompatibility rather than silently inventing a new source.

Use original minute inputs for source identity. One-second observations support
execution/timing only; never interpolate minute OI into second-level information.
Require morning native option/futures menu and warmup for supported money.
The market-thesis function and thresholds are inherited; expression uses the
owner's remaining10k allowance, with no hidden2500 cap. Keep the archived
chooser's other constraints and report how its changed cap alters the menu.
This is an explicit expression amendment, not an exact legacy identity claim.

Only after a standalone arm has useful economics, test one full-day shared
wallet: at most **one pre-13:00 admitted intent**, then up to five afternoon
intents; shared risk losses remain spent. This quota is a fixed anti-exhaustion
control learned from EN573, not a guarantee afternoon capital will be intact.
Compare with the identical full-day wallet with that early intent disabled.
If no new thesis exists, more hours are not a solution. If earlier attempts
consume capital and reduce later net, close the integration.

### EN590 — Dynamic order-flow events, not a still picture of imbalance

**Stage now: data availability; conditional Q-only source pilot.** This is a
bounded reopening of EN41/42, EN64, EN483 and EN506, not a claim they were never
tried. Static depth pressure and minute futures-volume proxies did not establish
an edge. Only actual bid/ask *changes* justify this distinct test.

On received futures top-of-book updates compute Cont-style OFI in displayed
units:
`e = 1[b>=b_prev]*qb - 1[b<=b_prev]*qb_prev
     - 1[a<=a_prev]*qa + 1[a>=a_prev]*qa_prev`.
Drop identical price/size books; reset on a receive gap >2 seconds. In the last
10 seconds require at least five changed books and compute
`pressure=sum(e)/sum(abs(e))`. A fresh crossing above +.60 or below −.60 forms
a side. Two arms: flow-only; flow with same-direction independently received
futures mid-price progress over that window. Freeze those values before pricing;
do not find a profitable threshold sweep. Rearm only after |pressure|<.20.

Use the then-observed original option menu; absent a P21 chooser thesis, use a
separately named nearest-observed-ATM one-lot expression with original C0 exits,
not “P21 entries.” Control the exact same clocks with opposite side and
price-only events; later option depth decides fills. Protect against crossed
books, stale prices, mixed units and message replication. No claim about
hidden aggressor trades, full exchange book or replenishment beyond packets.

At least five exposed Q expiries and 30 non-overlapping supported events are
needed for the comparative pilot; this is a pragmatic pilot floor, not power
to prove profit. Currently the retained usable Q evidence is one expiry: **money
stays DATA_BLOCKED** unless existing authorized exports establish more. No new
export or recorder code is authorized here.

### EN591 — A constituent innovation that has not reached the index option

**Stage: source inventory; conditional independent-information test.** Resume
the unresolved EN15/74/392/468/497/508/531 mechanism. Ordinary breadth already
failed and is not new. This slot is a dated, received-time lead test.

Need the contemporaneous ten largest NIFTY constituent weights, synchronized
stock quotes, index/futures quotes and option depth. Freeze the stock list from
dated weights; do not apply today's composition retrospectively. Require at
least eight valid constituents covering at least 50% of index weight, with
stock/index/futures age ≤1 second. Do not normalize a tiny observed subset into
a supposedly complete index. If this joint coverage is missing, stop.

At received clock t, let `B=sum(w_i*r_i)` over **six-second simple returns**,
`W=sum(w_i)`, and `R=B-W*r_index`, using fractions for the dated index weights.
This is component outperformance relative to the observed index; the remaining
unobserved basket is explicitly unknown. It is not B minus the full index
return, and the component must not be normalized to weight one. Trigger a new
sign only when its
absolute residual exceeds twice its preceding completed five-minute residual
standard deviation; at least90% valid one-second residual observations,
positive variance and valid joint coverage are mandatory. Use only observations
before the candidate event to estimate that standard deviation.
This is a residual alarm, not a certified fair index price or delta hedge.

Contrast immediate one-lot option expression, the same event delayed three
seconds, and an otherwise matched index-price-only control. A lead that vanishes
when receipt timestamps are aligned, or is gone by the first available ask, is
not paid information. Use no earnings/news hindsight and no fifteen-minute bar
claim about second-scale causality. No model training on overlapping ticks.

**Opening gate:** at least five supported exposed expiry dates and 30 joint
events. Existing evidence does not establish this dataset. Money is DATA_BLOCKED
until a real inventory meets it; the owner would separately authorize acquisition.

### EN592 — A received official catalyst, not news attached to a candle afterward

**Stage: archive inventory/registration only unless receipts already exist.**
Resume EN48/77/434/533. A postdated article and known event date cannot support
this strategy. It is not another RSI/breakout variant under a news label.

Use only official scheduled RBI policy releases with immutable first-received
text/hash and local receive time. Do not infer a monetary surprise without a
historically timestamped consensus. This proposal instead fixes a **reaction**
contract: ten completed seconds after actual first receipt, measure futures
movement from its last fresh pre-receipt mid. If its magnitude exceeds twice
the root-sum-squared one-second mid changes over the preceding five minutes,
the corresponding long option is an intent under the same observed menu,
one-lot funding and later-depth rules as EN590. Freeze direction and ceiling
at that reaction clock. No first-tick or theoretical pre-news fill.

Controls: unchanged P21 on that date, the exact reaction with a further three
seconds of delay, and predeclared matched non-announcement clock/date strata.
Never pick a news source, subject or release after observing a profitable jump.
Minimum ten independent releases with joint Q support for a comparative pilot;
below that, count/describe only. This rare-catalyst family cannot make the
system active every expiry. Without receipt archives it remains DATA_BLOCKED,
not an invitation to repeat an expensive run or change recording in Production.

### EN593 — A conditional expiry policy, not a forced “successor” combination

**Stage: only after a component survives; otherwise forward references only.**
Nearest priors: EN238/299/409–410/460/475/493/514/563. Independent profits cannot
be added together when slots, cash and information overlap.

No trained selector or invented confidence score. A component can enter this
integration only if it changes supported actions across at least ten exposed
dates, has positive fee-net economics in both declared primary fills, survives
+₹5/order and absence of its two strongest dates, and has no unresolved
causal/financial defect. These are development screens, not significance or
prospective qualification. A legitimate convex source failing top-two removal
may remain a tail reference, but cannot claim routine income through this gate.

Freeze one eligible auxiliary using the deterministic priority: independent
paid-information source (EN590, then591, then592), then time-extension EN589;
ties use the listed order, not the largest historical gain. If none qualifies,
no integration money run. EN586/587/588 can modify a baseline only with their
source/expression/exit effects explicitly identified; do not combine several
post-hoc winners into a new untested baseline.

For one eligible auxiliary, compare reference, auxiliary and their real shared
account. Use FIFO by **observable intent clock**, P21 first on an exact tie;
one simultaneous campaign, six intents, common ₹10k session allowance. No
retrospective capital reservation to “save room for” a later winning P21 entry.
Measure genuine collisions and opportunity costs; if none occurs, state that
the account-priority mechanism remains untested. No portfolio sums.

Forward observation is offline-only under EN584's separately committed freeze.
Do not trade a winner into existence by increasing size. If nothing survives,
the outcome is NO_INTEGRATION and the existing reference scoreboard continues.

## 4. Execution order, budget and stopping

This is a queue of ten **questions**, not ten promised alpha discoveries.

1. First batch: EN584 and585. Both can improve the truth of the research without
   pricing a new strategy. Reuse controls instead of regenerating hundreds of
   duplicated ledgers. Freeze source/data identities before any new outcomes.
2. Second batch: EN586 plus the count/alias stages of587 and589. If the original
   code/coverage cannot support a contrast, record that and stop it. Unfunded
   cues must not be fed to a fitted management model.
3. EN588 and590–592 start with **metadata/joint-coverage inventory only**. Reuse
   old inventory if it already answers the same question. Do not occupy a
   long-lived tester session waiting for data and do not build four harnesses
   for known-absent datasets.
4. Only reached policies are registered for money. Maximum **two non-control
   monetary variants per family** in this tranche, except EN586's two source
   ablations and its one combined reference. Any extension needs a new written
   evidence-based registration, not a quiet sweep.
5. Use count/alias checks before money. Default S pilot support: at least three
   exposed dates and ten actionable non-overlapping episodes. Matched exit
   overlay needs at least five changed purchases on three dates. These are
   pilot floors, not statistical validation. Negative diagnostics may be
   reported with fewer observations, explicitly underpowered; no money-based
   gate relaxation to get a family to run.
6. For S money, use declared .25s/3s arrivals, one/three outward ticks, and base
   versus +₹5/order fee stress. Where costs change decisions, regenerate the
   rule as well as reporting a fixed-order stress. Never call these actual
   fills, actual latency or a complete tariff bound. M's ordinary/adverse lane
   is different and must not be relabeled as S scenarios.
7. Every chronological prefix must yield the same decisions as a full replay
   up to that prefix. Test stale/missing observations, midnight/timezone,
   minute boundaries, put direction, fee break-even, integer lots, pending
   reservations, repeated books, inherited exit overrides and the real score
   dispatch for every opened arm, including delays.
8. New policy money uses a committed executable freeze, one score, independent
   causal and financial checks and per-family outcome commits. Planning review
   was waived; correctness checks during implementation were not. Fresh tester
   sessions at most three families each; bounded result validation. Do not
   resume an oversized lost session merely to avoid a checkpoint.
9. Stop a new entry branch if supported sampled orders cannot beat its matched
   alternative after costs, if all apparent improvement is execution-population
   substitution, or if it requires impossible data. Record what was falsified
   and the one new premise necessary to reopen it. No same-history rescue cut.

## 5. Reports and the forward clock

One common output schema: expected/covered/missing dates, no-thesis dates,
signals, expressed/affordable/reserved/filled/closed/unresolved campaigns,
fees, gross/net, worst session, intraday marked drawdown, funded-date win rate,
calendar-date win rate including zeros, yearly/index results and without best
one/two dates. Show same-episode pairs and exclusive populations. Do not select
the most favorable scenario for a headline.

Per family: written rules/source hashes, predecessor comparison, supported
stage, counterfactual orders/actions, economic attribution, activation/inert
counts, stress, validator scope, command/exit status and recovery checkpoint.
Blocked work is blocked, not a failed strategy. Exposed-history screening is
not prospective evidence. Update the registry after actual result commits;
do not turn planned slots into “tested failures.”

Twenty funded P21 expiry sessions pooled across indices would take approximately
1.5 years **if** 18/109 and6/63 funded frequencies persist and each index has
about52 expiries/year. Twenty per index instead implies roughly2.3 years for
NIFTY and4.0 for SENSEX. The original planner's year-and-a-half estimate is
plausible for a pooled review, not20 each. Funded sessions, rather than multiple
campaigns on a date, are the independence unit for this new review. Counts are uncertain, calendars change,
and no elapsed-time estimate proves an edge. Use scheduled interim mechanics
reports without retuning. The next ten expiries mean ten completed supported
sessions after the future executable freeze, not guessed weekday dates.

## 6. What I would actually prioritize

**EN584–586 first; EN587 and589 only when their witnesses exist.** SENSEX P21 is
the more interesting preserved source to replicate under dated economics;
NIFTY full allocation is an exposure increase with poor2026 evidence. EN588
and590–592 are conditional routes to a changed instrument or genuinely different
information, not orders to collect every possible dataset.

I agree with closing S1. I disagree with presenting only its closure, or an
unmatched E03.2/P21 table, as the complete diagnosis. I also will not promise
that ten more families create a profitable successor: the new information
must be observed and pay after costs. If the immediately supported work finds
no such component, the correct next step is the fixed prospective scoreboard,
not another grid on these same dates.
