# EN594–EN603: explain inactivity, then test additional entries

**PROPOSED, NOT IMPLEMENTED OR SCORED.** Base Dev `3455c994`.
Owner objective: recognize more useful expiry opportunities, without blindly
buying every session or sacrificing the existing parent trades. Entries and
their causal availability come first; exit optimization is deferred.

This is ten investigation/entry families, not ten promised profitable policies.
Seven mainly diagnose or constrain the problem. EN598/599 contain the principal
conditional entry experiments; EN600 may restore a real unexpressed thesis.
Do not replace blocked studies with unrelated ideas just to spend the slots.

## What the latest evidence actually establishes

The latest report was checked against source and saved receipts, not independently
replayed in this planning turn. Its self-verification is not an external verdict.

* EN584 normalized the sources on 76 exposed NIFTY dates: E03.2 ₹3,750.05,
  P21 ₹2,203.57. All 18 P21 purchases are among E03.2's 25. Seven additional
  E03.2 purchases explain ₹1,546.48. The old large P21/E03 headline compared
  different sizing and management; it was not proof of better source decisions.
* EN585 inspected **13:00–15:00**, not the whole expiry. No observed P21 thesis
  occurred on 60/76 NIFTY and 57/63 SENSEX dates. The NIFTY ordinary waterfall
  is 60 no thesis, one unexpressed, one nonfill, fourteen funded. These are
  native/archived P21 lifecycle counts; normalized EN584 has a different
  expression and funding population. Do not combine their denominators.
* EARLY-only improved normalized P21 to ₹3,826.00 and native ordinary to
  ₹2,228.33, but remained negative in 2026 and under concentration checks.
  This is a useful branch diagnosis, not a qualified successor or proof
  that EARLY is better than exact deployed E03.2.
* On 53/76 NIFTY dates, EARLY outputs were archived causal inputs; protected
  prior-OI history prevented full reconstruction. A known archived zero is
  not enough to infer which OI/calibration predicate failed.
* EN589 was **SOURCE_SEMANTICS_BLOCKED**, not a losing morning strategy.
  Moving only an outer window left E03_ENV and EN87's 13:00 gates intact.
* EN588/590–592 were data-blocked; EN587 had too few usable paths and no
  persistent trigger. These outcomes are not seven failed new trading edges.

The Production working copy is `55b5e942` as inspected read-only this turn.
Its pure `signal` still requires twelve consecutive completed minute bars,
13:00 <= end < 15:00, efficiency >= .70, extension <= 4 ATR, a prior pullback,
resumption and agreeing futures. The scheduler polls expiry every ten seconds;
ordinary decisions use completed minutes. This is source inspection, not a
new inspection of running container settings or a measured broker latency.

### Why the chart and the policy disagree

An expiry is the contract's final trading/settlement date, not just the last
hour. The legal trading window is a dated exchange/contract property. Our
13:00–15:00 source window is a strategy choice. NSE's official December 7,
2026 FAQ says expiring index derivatives cease at 15:30; do not transfer this
schedule backwards or to BSE without that date's authority. Preserve research
flat deadlines even when the exchange remains open later.

E03.2 is a trend-pullback-resumption specialist. A morning rally, a straight
surge without a pullback, a choppy premium spike and a post-15:00 move can
all occur while it correctly emits no signal under its written definition.
It does not scan all possible option profits and choose among them.

For directional close increments P up and N down in the trend direction,
ER=(P-N)/(P+N). ER >= .70 requires N/(P+N) <= .15. The same window must also
contain the prescribed two-interval pullback. That is deliberately selective;
it does not prove the pullback/efficiency conjunction is economically best.
The older 197-date first-refusal table was about 94% low-efficiency clocks,
but first refusals cannot measure independent gate effects. EN595 fixes that
diagnostic limitation rather than assuming the first failed gate is the cause.

Large hindsight gains establish possible movement. They do not establish a
causal entry rule with enough paid precision. More wallet allocation cannot
create a missing thesis, and more frequent buying pays more friction. Those
are reasons to trace and test the missing setups, not reasons to abandon the
question or repeat a generic low-efficiency grid.

## Shared experiment contract

1. **Keep parents immutable.** Bind exact source files, settings and archives
   for normalized E03.2, archived P21 and native P21-10K separately. Exact
   deployed book identity remains unavailable unless operational parity is
   newly demonstrated. No application/Production entry or exit changes.
2. **Budget.** ₹30,000 own cash, maximum ₹10,000 all-in session allowance,
   shared across pending buys, open premium/fees, additions and charged
   realized losses under the accepted FIFO contract. Profits are quarantined
   intraday; only confirmed principal releases. Preserve the registered
   50% flat-session profit sweep for continuous native controls. No top-ups,
   borrowing, short-option funding, normal F&O transfers or stop-based credit.
   One-lot S tests are evidence limitations, not a new owner risk clamp.
3. **Evidence.** Reuse EN584's 76 NIFTY / 63 SENSEX exposed minute roster;
   check affirmative eligibility separately for finer S and Q. C1, reserved
   Nov19/Nov23 and unknown-exposure outcomes remain closed, irrespective of
   archive availability. Existing received-depth evidence still supports at
   most one eligible expiry. No download/export/new recording is authorized.
4. **Lanes.** M supports original minute source and its declared native book.
   S means one physical lot, later-trade-bar proxy, not depth or scalable fills.
   Q means received-depth proxy, not actual exchange execution or queue proof.
   Real independent spot/futures are required when a rule uses them. Parity-U
   is not independent confirmation of the option used to construct it.
5. **Controlled entry economics.** Unless a family says native identity,
   use EN584's fixed normalization: dated one-lot nearest eligible OTM picker,
   <=200 NIFTY point reach, 8% decision-close ceiling and actual remaining
   all-in allowance; 35% fee-net stop, +50% fee-net target, 480-second hold,
   15:12 liquidation request / 15:14 latest supported sale or earlier dated
   boundary. S/NIFTY by default; SENSEX requires its own verified strike menu
   and declared reach. Reuse its existing control, never infer it from NIFTY.
   No add, target, stop or duration search in this round.
6. **Fills.** Reuse EN584's one/three outward ticks, normal versus no-better-
   than-decision buy stress and +₹5/order. Couple fee changes into decisions
   when affordability changes. Minute .25s and 3s can reach the same later
   open; never claim a subsecond benefit from them. Fine-bar arms additionally
   report one-full-minute late arrival as fragility stress, not a mandatory
   latency assumption. Use the inherited later-bar TTL; no invented fills.
7. **Causality and support.** Count exact actions/episodes before money. Raw
   bars, retrospective no-parent-day labels and future highs cannot route
   entries. New exploratory entry pilots require >=10 distinct additional
   episodes on >=3 already exposed dates with supported entry/exit evidence;
   this is a pilot floor, not statistical power. No concentration or
   significance claim from three dates. An exact alias reuses its old result.
8. **Storage/compute.** One compact event/predicate table per eligible date,
   reused across families. Avoid another dense learned-label/model bank.
   At most two new monetary profiles per family after count/alias review;
   fixed controls/stress scenarios are not new hypotheses. Work in fresh
   batches <=3 families and checkpoint before expensive jobs. Do not refit
   unsupported models or open a sealed date to make a gate pass.
9. **Actual integration identity.** Run normalized E03-parent plus auxiliary
   and normalized P21-parent plus auxiliary as separate experiments, not an
   invented wallet simultaneously owning two alternative reference books.
   The shared S engine has no paid additions or cross-date carry. Native
   P21-plus-auxiliary needs an explicit audited extension of its native
   dispatcher, or equivalent paid-add support with proved parity, before
   money. A mixed M/S adapter must not manufacture minute-internal fills.
   Until that exists, EN602/603 prove preservation only for the named
   normalized parent, not native/deployed P21 or operational E03.2.

### The preservation constraint

`if parent_signals_now: parent; else: auxiliary` is causal, but does not
guarantee that a later parent purchase remains possible. An auxiliary can
occupy the single campaign slot, lose part of the ₹10k allowance or consume
intent capacity before the parent appears. A past-data label "no parent
trade on this day" is not available at entry time.

Therefore separate: (a) unchanged parent signals; (b) unchanged historical
funded orders; (c) prospective worst-case noninterference. Only (a) follows
from leaving source code alone. Test (b); do not promise (c) without a real
causal funding/slot argument. If the parent can require the whole ₹10k,
guaranteeing it that whole allowance before its entry window closes leaves
no independent loss allowance for an auxiliary. EN602 is the safe narrow
fallback; EN603 makes broader interference visible.

## Ten families

### EN594 — Full-session inactivity map, not another afternoon total

**Question:** when can the market be observed, when can the policy legally
decide, and when does it actually act? Nearest: EN503/516/585 and EN589.
**New premise:** the previous 120-minute funnel cannot answer a whole-day
question. Reuse its existing rows; only add genuinely uncovered clocks.

**Contrasts:** dated market session versus policy window versus supported
input/option/execution window. Report 09:15–09:30, 09:30–12:00, 12:00–13:00,
13:00–14:30, 14:30–15:00 and 15:00 to dated contract close. Clip special
sessions, retain native warmup requirements, and separate marks from fills.

**Output:** date/index/clock/source table with independent fields for data
readability, warmup, declared source window, thesis, expression, attempt,
fill, slot/budget refusal and unresolved state. Classify zero, unknown,
outside-policy, outside-market and sealed distinctly; show denominators.
Full-day source counts outside 13:00–15:00 belong to a named counterfactual,
not a false claim that the original source should have traded there.

**Tests/stop:** a missing native index cannot become NO_SIGNAL; a minute
grid cannot become native seconds; a 15:30 legal close cannot become a
15:30 sale without later execution evidence. No new P&L. Deliver
`EN594-day-clock-map`, coverage atlas and a percentage waterfall by window.

### EN595 — Every source predicate, including simultaneous failures

**Question:** which conjunctions explain silence? Nearest: EN516 first
refusals and EN585's `EARLY_BASE_SIGNAL_ABSENT` aggregate.
**New premise:** diagnose inside that aggregate before changing thresholds.

**Contrasts:** reconstruct all available E03 predicates independently of
short-circuit order: warmup/consecutive/session/OHLC validity, source window,
nonzero move, signed efficiency, extension, pullback, resumption and futures.
Use PASS / FAIL / NOT_EVALUABLE, not forced booleans for missing inputs.
At valid clocks report complete failure masks and how many new dates pass
when one named soft predicate is removed, or a pair is removed. Never
remove data validity, exchange identity or funding safety. These ablations
are count-only, not permission to trade all resulting signals.

P21 traces add its actual EARLY OI support/side/magnitude, LATE option and
futures progress and SENSEX CROSS prerequisites where reconstructible.
Do not infer a missing OI reason from an archived zero.

**Tests/stop:** an all-PASS mask must equal the original pure signal at
every reconstructible clock; independent implementation matches numeric
ATR/ER and boundary comparisons. Permuting predicate reporting order must
not change masks. Report minimal observed failed-predicate sets, not causal
Shapley/P&L contributions. No money. Outcome is a ranked engineering/design
bottleneck, with co-failures explicit, not "lower ER until trades appear."

### EN596 — Hidden gates, archived zeros and adapter fidelity

**Question:** how much apparent inactivity is the actual source versus our
ability to reconstruct it? Nearest: EN476/584, EN589 and the EN421 exit/
source binding repairs. This is a fidelity audit, not a fresh strategy.

**Contrasts:** native pure E03 output, vectorized research output and
archived P21 outputs on their exact intersecting clocks; track every inner
and outer window, availability gate, symbol/dated lot and dispatcher field.
Reproduce all 23 fully rebuildable NIFTY P21 histories and the independent
E03 source over the supported 76, reusing existing verified artifacts when
their hashes and question are identical. The other 53 NIFTY OI histories
remain ARCHIVED_OUTPUT_ONLY. Record where the first previous session is
unknown and when 20 covered prior OI sessions really restore reconstruction.

**Tests/stop:** a missing calibration state may not silently set a zero
threshold or emit NO_SIGNAL; a source clone with an outer 09:30 start but
inner 13:00 gate must fail a synthetic dispatch test. Sealed lookbacks stay
sealed, including indirect caches. Any actual mismatch gets its own defect
receipt, correction freeze and parity check before downstream counts; do
not patch it to make results look favorable. No new pricing. Deliver the
effective source-contract map and reason provenance for EN595/598.

### EN597 — Is inactivity a feature-clock problem or a polling problem?

**Question:** are useful setups missed between minute boundaries, or is the
feature itself simply absent? Nearest: EN517/520/549/562 and EN584's identical
minute-arrival lanes. This does not retest fast stops.

**Contrasts:** (A) fixed completed-minute features under 1s versus 10s polls;
(B) the same twelve 60-second feature bars at fixed phase offsets 0,10,20,
30,40,50s, derived only from supported genuine native seconds. Durations,
ER/ATR formula and safety gates stay unchanged. Offset grids are sampling
sensitivity, not six independent confirmations; do not pick the richest
phase. Missing input rules are identical and documented.

**Output:** raw cue union/intersection, first causal availability, duplicated
intent suppression, source-to-arrival delay and missed/expired episodes.
Report same-feature polling separately from changed feature endpoints.

**Tests/stop:** prefix replay equals full-tape decisions up to every sampled
clock; no partial minute available early. Do not fill forward absent futures
trades to fabricate observed highs/lows. Native index/futures missing means
this phase comparison is blocked on that date. Identical actions reuse
archived EN517/549 results. Count-only initially; no phase-selected book or
new subsecond P&L claim. Output informs later feasibility, not automatic
relaxation of original completed-minute semantics.

### EN598 — Explicitly retime the source, not just its outer dispatcher

**Question:** how many genuinely same-pattern entries exist outside the
chosen afternoon window? Nearest: EN256/337/400/425/589. This is a declared
source-window amendment; it is not EN589's unchanged-source experiment.

**Contrasts:** unchanged 13:00–15:00 reference; cloned **E03 base pattern**
on 09:30–13:00; cloned base on 15:00 until the latest entry that leaves a
full 480s hold plus arrival/native execution headroom before 15:12. Amend
every relevant inner/outer gate in the clone, bind it under a new identity,
and retain the original predicate math. The late window may be tiny/empty;
report that rather than changing flat time or shortening holds to create it.
Do not assert P21 EARLY OI is portable to mornings: trace those gates in
EN596, leave its calibration/window untouched in the reference.

**Data/controls:** existing exposed morning index/futures/options with real
warmup and dated menu; intersect execution support. Reuse an old morning
profile if its exact effective decisions and contracts match. Same fixed
exit/expression on reference and new hours; no morning target optimization.

**Activation/money:** count first; open at most the two named new-hour
profiles if >=10 supported additional episodes / >=3 dates and nonalias.
Report all days, original-parent-no-thesis days retrospectively, original
parent-signal days and window missingness separately. Historical no-parent
labels never select trades. Source extension succeeds as an activity
mechanism only if additional fills exist, and as a development lead only
with positive incremental after-cost economics under both primary fills.
Otherwise retain the concrete lesson: time extension creates no paid edge.

### EN599 — Let a certified trend form a pullback; do not remember a weak signal

**Question:** does requiring strong trend efficiency on the very minute
after a pullback reject useful staged setups? Nearest: EN14/89/249/283,
EN306 uncertain-signal memory, EN523 no-pullback and EN595's interaction map.
**New premise:** certify strength before a pullback, then require the
original current entry pattern. This is not buying a surge immediately,
not retaining an uncertain impulse, and not retrying a refused parent buy.

**Gate:** open only if EN595 finds >=10 supported episodes / >=3 dates
whose current efficiency alone blocks an otherwise valid E03 pattern and
which had a qualifying strong-trend arm shortly before. If an archived
family already has these exact events, ALIAS_REUSE; no rescoring.

**Fixed state machine (base E03 auxiliary, not mutated P21):**
* At a completed minute inside 13:00–15:00, arm direction d only when the
  original valid 12-bar history, ER >=.70, extension <=4 current ATR and
  current futures agreement hold, and the original pullback test is false.
  Save arm time, direction, spot and ATR; no order is placed at arming.
* First arm wins until expiry/cancellation; do not refresh its lifetime
  using later highs. Cancel on missing required current history, reversal
  of current ER sign, or retracement from arm spot greater than one frozen
  arm ATR. These are fixed rules, not profit-selected settings.
* At a later completed minute, every original current E03 predicate except
  ER >=.70 must pass, including current extension, original two-interval
  pullback, next-minute resumption and current futures agreement. Current
  ER must still have arm direction. Then consume the arm and emit one cue.
* Two contrasts: certified efficiency valid for at most **one** versus
  **three** subsequent completed minutes. A one-minute grace can be inert;
  retain that activation result. Expire at the original source cutoff.

**Controls/economics:** original E03 with current ER; if available reuse
the exact archived low-ER/no-pullback controls. Same chosen physical
contract, one-lot management and stress panel; no add/size upgrade.
Compare both rescued losers and recovered winners, and show event overlap
with EN306/523. No signal may be retrospectively armed at the best prior
trend. Reject staged memory if additional cues lose net, duplicate a retired
policy, or exist only because data become visible earlier in the clone.

### EN600 — Does a real thesis fail to become an affordable executable option?

**Question:** among actual causal theses, which are lost to picker domain,
dated lots, the remaining allowance, absent quotes or price limits?
Nearest: EN421/422/476/502/547/548/585. This is a missed-entry expression
audit, not a claim that size can fix absent source signals.

**Contrasts:** existing picker under named legacy allowance; same picker
with remaining owner allowance; observed same-expiry nearest ATM/ITM1
counterfactual only where the original cannot express a valid thesis.
Enumerate actual instruments/expiries/ticks/lots and full-premium/fee
reserve, separate picker-excluded from physically unaffordable. No theoretical
contract/next-expiry fabrication. A listing alone is not an executable price.

**Activation:** reuse EN547 and EN588 evidence for identical cases. Only
incremental EN594/598/599-supported cues or newly reconstructed mistakes
can open new money; require the normal episode/date pilot floor. Monetary
stage is a fixed one-lot alternative route versus no fill on identical
theses, not an ATM scan of dates with no thesis. Multi-lot capacity needs Q.
One alternate route only, nearest ATM then ITM1 as a deterministic fallback
when ATM is unobserved, never the one with the best later gain.

**Stop:** zero new supported expressions means no monetary run. If the route
fills more but loses, this is expression improvement without entry quality.
Keep it distinct from new information, and do not reopen next-expiry data
work or a larger risk limit to rescue it.

### EN601 — Paid coverage and false-positive ledger for the extra entries

**Question:** do added entries capture opportunities often/large enough to
pay for the false positives? Nearest: EN503/585 opportunity matching,
EN71 required accuracy and EN366–380's expensive model-label failures.
**New premise:** evaluate the *new specific causal candidates*, not a random
afternoon forecast or another selected collection of profitable peaks.

**Contrasts/output:** original parent versus each supported EN598/599/600
route, on a common exposed date roster and fixed management. Every emitted
episode, including losers/nonfills/unresolved, appears. For each report
decision-known inputs, actual supported contract, first possible arrival,
whether the fixed target or stop came first, timed result and all costs.
Ambiguous intrabar ties use the registered conservative rule. Join existing
EN503/585 hindsight episodes only as descriptive coverage; never let them
choose the entry, strike, sale or label denominator.

Report net per *eligible date* and per funded episode, extra traded dates,
positive/negative/zero/unknown dates, incremental gain on previously inactive
dates, harm on parent-active dates, costs as a share of gross movement,
and results without best one/two dates. Group dependent episodes by date.
Show both winner-size and win-rate changes; classification accuracy is not
the objective. Native spot absence means no intrinsic/decay attribution.

**Economics/stop:** reuse the new frozen ledgers once; no second score,
learned selector or best-exit label bank. A profile with more activity but
negative incremental after-cost payoff is rejected even if hindsight recall
rises. Fewer than ten independent changed dates is an exploratory result,
not "no edge" and not qualification. A broad claim needs prospective evidence.

### EN602 — A narrow fallback after parents can no longer open a new trade

**Question:** can an auxiliary enter without stealing a later parent entry?
Nearest: EN238/563/573/593. Unlike an end-of-day no-parent label, the
parent's actual cutoff is causally known.

**Opening gate:** at least one supported nonalias entry source from EN598
or EN599 has positive development economics under both primary fill models
and +₹5/order, without being carried solely by its best two dates. This is
a development screen, not a profit guarantee. If neither qualifies, stop.
Use EN598 in preference to EN599 when both qualify; this ordering is frozen
here, not chosen from which earns the most.

**Policy:** auxiliary can act only after *both* exact parent-source new-buy
windows have closed, their positions/pending entries/adds/exits are flat
and settled, and enough time remains for the unchanged management/deadline.
Use only then-remaining session allowance, cash and intent capacity; no
fresh ₹10k, no count reset. One auxiliary attempt. Parent exits and leftover
positions always take priority. If P21 can still legally open an initial
trade, this gate is not satisfied even if E03.2 has stopped.

**Controls/stop:** baseline parents unchanged, independent same-clock
auxiliary and actual combined FIFO book. The safe clock intersection may
be empty, especially under 15:12 flat; then count-only INERT_BY_CONTRACT
is the answer. Do not loosen deadlines or force a new exit to make the slot
look useful. Zero changes to every parent order are required in this narrow
test; show the separate end-of-day auxiliary effect on retained cash/sweep.

### EN603 — Honest full-session coexistence and preservation boundary

**Question:** how much extra paid activity can fit without displacing
parent trades, and what preservation can actually be guaranteed?
Nearest: EN238's lost parent winners, EN573 early intent exhaustion,
EN593 no eligible auxiliary. This is not a free-capital portfolio sum.

**Contrasts:** (1) immutable parent reference and independent auxiliary
shadow, (2) causal shared FIFO book with parent priority at equal known
intent times, one open campaign and six shared buy intents, (3) strict
reservation of the maximum remaining admissible parent loss allowance
until its actual new-entry cutoff. Do not silently lower that reservation
to an arbitrary ₹2,500 or infer tomorrow's parent requirement from a replay.
Use the same single eligible auxiliary picked by EN602's fixed rule; if
none qualifies, only synthetic controller/preservation checks can run.

Every parent cue is still logged in a shadow when busy. Compare reference
and combined parent token/decision/fill/size/fees/exit, and record delays,
misses, size cuts, new auxiliary-only trades and all competition reasons.
An early losing auxiliary followed by a full-allowance parent is a required
synthetic counterexample, along with late signal, pending exit, nonfill,
partial sale, unavailable market and same-clock tie cases. No end-of-day
parent-empty filter, no unfilled-profit credit, no separate budget per source.

**Acceptance/stop:** distinguish unchanged signals, zero observed order
displacement and worst-case guarantees. A strict reservation may allow
no extra trade; that is a mathematical resource constraint, not a reason
to bypass accounting. A broad controller that harms a parent purchase
does not meet the owner's literal no-impact condition, even if total net
improves. Report the exact trade-off; never deploy it or silently reinterpret
the requirement. Empirical zero interference on past dates is not a future
guarantee. Keep all candidates offline and parent books unchanged.

## Execution order, deliverables and decision to stop

Batch A: EN594–596. Produce a source/data versus genuine setup-exclusion
answer before any new money. Batch B: EN597–599, count/alias first; resolve
all timing and source identity issues before executable freezes. Batch C:
EN600–602 where their precursors exist. EN603 is last and conditional.

For each family retain `ENxxx.md`, machine-readable outcome, exact manifest,
source/data hashes and a per-family result commit for actually executed work.
No-result dispositions must say NOT_OPENED / ALIAS_REUSE / DATA_BLOCKED /
SUPPORT_BLOCKED / INERT_BY_CONTRACT, not "strategy lost". Save `INACTIVITY.md`,
`PREDICATES`, `SOURCE_IDENTITY`, `ENTRY_CASES`, `PAID_COVERAGE`, `COLLISIONS`,
`REPORT`, `CHECKPOINT`, `verification` and a compact archive index. Reuse one
event table; do not commit another large raw data copy. Full causal decision
and financial reconstruction must be independent of the strategy writer
where a result is claimed. The current planning checks do none of that.

If source-window extension, the certified-trend state machine and expression
repair do not produce supported paid incremental activity, report that precise
failure and stop this branch. Do not turn the remaining slots into another
threshold grid or train a model on the same rescued handful of dates.
The existing forward freeze/zero-observation scoreboard remains unchanged.
The realistic target is more *positive-expectancy supported* entries, not a
promise to buy or profit on every expiry. No new strategy qualifies by plan.

External plan review is not invoked under the owner's continuing waiver.
This does not waive a later implementation's causal/financial verification.
