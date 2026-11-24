# Next expiry families: EN246–EN260

**Design only. Nothing below has been implemented, scored or nominated.**
Ten core families EN246–EN255 (66 cells), plus five optional families EN256–EN260 (34 cells):
**100 declared variations plus controls**. A family is a falsifiable mechanism with a small grid,
component controls and a useful failure diagnosis. Do not add a further unregistered search after scoring.

Read REVIEW24.md, context24.json and archive24.json first. These designs use exposed prior results;
they are not independent discoveries or promises of profit. In particular, the observed losing
counter-trend admissions motivate EN246, but do not establish the profitability of removing them.

## Shared implementation contract

### Preserve the reference and distinguish experiments

- Reuse engine22's financial/inventory/fee contracts through a new, versioned research adapter. Do not
  edit any frozen round. Keep native E03.2, P21, NO_ADD, EN241:0003/0005/0006 and EN243:0006 as controls.
- Reproduce complete prior records, not just headline P&L, with all new features off. For native-interval
  changes, reproduce decisions on identical completed observations before changing clock frequency.
- Old NIFTY197, SENSEX63 and shared BOTH260 remain **exposed development cohorts**, not fresh tests.
  The supplied archive has three completed-request expiry sessions, one partial expiry, and one
  non-expiry SENSEX session. Never pool all five as five expiry replications.
- Preserve the old normalized 65/20-lot comparison separately from a dated-contract/fee replay.
  Missing official lot/tick/expiry/cost metadata makes that fidelity arm unavailable, not normalized
  by guess. Import no current contract master as historical truth.
- Entry-only studies use a fixed Rs2,500 initial premium-plus-fee reservation, original premium-band
  picker and no additions. Compare the same entry/contract/exposure under both the fixed EARLY exit
  and the existing LATE lease runner, with their actual settings stored. The runner version is the
  primary entry-only book here; EARLY is a control. This directly addresses the prior entry/exit mismatch.
- For the parent's own entries, preserve its original sleeve/exits. Never silently convert its EARLY
  admissions to LATE or change its runner merely because a new stream uses a different exit.

### Capital is a constraint, not evidence of confidence

- Initial total equity Rs30,000; **aggregate day commitment at most Rs10,000**, additionally limited by
  spendable cash and the selected unchanged reference controller. Rs10,000 is the owner's permitted
  disaster ceiling, approximately one third of initial equity; it is not an instruction to spend it.
- Preserve full premium, buy charges and worst-case remaining sell-charge escrow for filled and pending
  purchases. No margin, short options, borrowing, top-ups, unrealized gains financing adds, or reset of
  the day allowance after a sale. Keep the 50% new-high profit sweep and make swept cash unavailable.
- Default maximum two funded campaigns, six buy submissions and two adds per day. EN255 explicitly
  varies campaign count under the same money/submission caps. Rejected/partial/cancel-pending orders
  consume the appropriate submission/reservation state; exits remain operational during entry halts.
- Default legacy lifetime brake remains a control. EN254/260 cannot silently disable it. Capital-only
  comparisons must label a higher return with larger drawdown as a risk trade-off.
- To avoid learning only that every more-active stream reaches the same lifetime halt, replay a
  separately labelled **matched-controller diagnostic** for both the candidate and its reference:
  the already defined PROTECTED floor F0=22000, ratchet0.25, with the same Rs10000 aggregate day
  ceiling and fees. Keep the legacy controller's result primary and unchanged. The floor arm is a
  declared control, not another parameter search or permission to replace the operational brake;
  any additional lifetime drawdown remains a capital-risk trade-off needing a separate decision.
- Record cumulative net, free wallet cash, vault, total equity, marked drawdown, worst day, worst decile,
  commitment and remaining entry capacity separately. Never label cumulative profit as account balance.

### Clock, prices and missing observations

- Minute decisions use fully completed native minutes; second studies use fully completed native
  one-second candles and a fixed **five-second decision grid** unless EN259 varies it. Retain the
  provider's timestamp convention and make availability at least candle-end plus receipt delay. No
  interpolation of minute bars, use of current-bin high/low before its end, or retrospective signal time.
- Before scoring, resolve/document candle-start versus candle-end labels using retained provider
  provenance. If uncertain, add a whole native interval of information delay and report the bound.
- X = index; F = the dated front future. At feature time, a last observation may be used only with an
  explicit age tag and threshold; it does not become an observed unchanged candle or an executable
  quote. Baseline observation-age cap is five seconds for second studies; EN251 varies it explicitly.
- Actual bid/ask packets and candle price proxies are different fidelity arms. A one-second close is
  neither an ask nor a bid. For candle arms retain the inherited adverse/catastrophe cost assumptions,
  plus 0.5/1/2-times additional modeled spread stress; report that these are assumptions. Do not claim
  true liquidity from a fraction of candle volume. Depth-dependent execution is unavailable without depth.
- Fill only after decision/arrival on a genuinely observed later candle or valid depth packet. Do not
  reuse liquidity. Missing bids keep sales pending; no early favorable settlement credit. Same-bin
  target/stop ambiguity uses adverse ordering and a separate upper/lower-bound diagnostic.
- Default admissions 13:00 <= time < 15:00; hard-exit decision by 15:14 or an earlier verified dated
  contract close. EN256 explicitly varies the opening window. No invented auction-window fills.
- Common minute noise: RMS of 20 completed one-minute X changes ending strictly before the decision.
  Second noise: RMS of 60 completed five-second X changes ending strictly before the decision. A
  window needs at least 90% actual bins and no missing run >10 seconds; it never fills absent bins.
  Denote these sigma60 and sigma5; no square-root conversion of one into the other.
- ER_W = absolute net X move / sum of absolute native observed X changes over W minutes. Require
  complete time span and the same coverage rule. Compare only identical sampling resolutions.
- Reset new-signal accumulators after unsupported gaps. Store pending orders, state direction, state
  evidence time, running extrema and commitment across restarts. An unchanged quote cannot count as
  a new confirmation; confirmations require elapsed time and fresh observations.

### Registration, controls and acceptance

1. Save source/data/configuration hashes, universe, native interval and all controls before P&L. Run
   truncation and future-data perturbation tests, cutoff boundaries, stale/missing/depth tests, fee/cash
   identities, partials, cancel races, restart equality and days with no observations.
2. Phase zero reports each component's opportunities, missing-input rejections, direction/state cases,
   picker affordability, intents, fills, adds, exits, aliases and changed sessions **without money**.
   An inert or unsupported cell is labelled then; it is not proof that its mechanism loses.
3. First compare one-lot / cap-matched entry payoffs, then continuous wallets. Report separate effects
   of direction, timing, strike, size, fill, management, brake and ticket collision. Same-time opposite
   and at least 100 deterministic day-cluster random-side controls are diagnostics, not independent days.
4. Re-run the original screens unchanged for comparability. Also publish a Pareto table of net versus
   drawdown/expected shortfall at matched exposure: beating profit but losing risk screens is a trade-off,
   not 'no improvement', and does not authorize more operational risk.
5. A development lead needs >=30 funded campaigns on >=20 distinct expiries across >=2 years; positive
   adverse paired increment and continuous net; no worse worst-decile loss and marked drawdown than
   its stated matched reference; nonnegative last-40 and covered-2026 paired increment; positive increment
   without the two best improvement days; >=2/3 adjacent settings positive; >=90% campaign retention;
   resolved inventory; no cap/fidelity violation. Report absolute 2026 profit separately from improvement.
   Preserve the original family-specific control checks. Cash-only or lower-trade variants must disclose
   foregone tail gains and activity, not claim better timing solely because they abstained.
6. Restore the missing stress panel: initial-only, add-only, joint-entry and exit delay separately;
   spread/capacity stress, gaps, partial exits, cancel/late-fill races and crash recovery. Use actual seconds
   for 1/5/15/30/60-second delays. A minute-bar arm cannot test a one-second execution claim.
7. All old history remains development. Nov17 is a sensible engine rehearsal (already studied in other
   forms). Keep Nov19/Nov23 outcome prices unopened until an implementation/configuration freeze;
   check prior human/study exposure before calling them fresh. Score one preselected central mechanism
   and reference once on each reserved date, then mark it exposed. Two new days cannot qualify a strategy.
   Do not evaluate 100 cells on these dates and later call the chosen one out of sample.
8. Report every requested date and unavailable arm, with per-setup payoff/exit-reason distributions,
   zero days, source gaps, paired daily increments and minimum support. Confidence intervals must
   cluster by whole expiry, include the whole search family and disclose earlier human exposure.
   Do not claim significance using an uncalibrated skew-sensitive test or infer proof from a hash.

## EN246 — Give the trend state a direction and an evidence expiry (6)

**Question.** Is the apparent persistent trend an old state label, a current directional opportunity, or
an opposing impulse? Four existing EN243:0006 NIFTY stream campaigns oppose the current ten-minute
direction (one win, three losses; net -Rs1,129.53). Tightening ER alone would also remove winners.

**Grid:** direction policy {CURRENT_MATCH, STORED_MATCH, EXPLICIT_SWITCH} x state-evidence TTL {60,180}s.
Central: STORED_MATCH,180s. This family is minute-compatible, with 60s evidence on the old cohort.

- Keep the central CUSUM events and b=0.60/w=0.10 router as controls. When a raw TREND confirmation
  occurs, store its signed ten-minute X/F direction and evidence time, not just the word TREND.
- CURRENT_MATCH admits only if the impulse side matches both current ten-minute signed changes.
  STORED_MATCH uses the stored direction until TTL, refreshing time only on actual same-direction raw
  evidence. It blocks opposite impulses; a mere missing/uncertain reading never silently refreshes it.
- EXPLICIT_SWITCH also permits changing direction only after two new raw TREND confirmations of that
  opposite direction; it never flips merely because a CUSUM burst was opposite. A missing input blocks
  admission. TTL expiry enters UNCERTAIN; it does not force an existing holding to close.
- Preserve the runner and EARLY controls, parent-only book, original non-directional router, fresh-raw-ER
  gate, unconditional same-duration waiting, and deterministic matched-number exclusions.

**Learning:** isolate direction mismatch from stale-state persistence and from blanket selectivity.
Show each admission's current raw state, stored side, side agreement, age and lost profitable episodes.
This may change too few campaigns to qualify; that is an explicit support finding, not permission to tune.

## EN247 — Enter a trend's birth instead of its exhausted burst (9)

**Question.** Does a persistent trend pay only before the impulse has already consumed its useful move?

**Grid:** context span {5,10,20}min x maximum age of trend evidence {120,300,unlimited}s.
Central:10min,300s. Native second arm; a separate 60s decision-grid analogue may use old minute history.

- A signed context is established when ER_W first exceeds 0.55 and its signed X displacement agrees
  with F where F is required. Store the onset when this becomes known, not the earlier trough/peak.
- Within the allowed age, admit the first same-direction five-second CUSUM crossing: z uses sigma5,
  h=3,k=0.25, reset after an admission or unsupported gap, 60s refractory. Do not require waiting for
  a minute close. A new context episode needs a sign change or ER below 0.35 for 30 observed seconds.
- No entry is backdated to onset. Later episodes are new opportunities, not retries of the same signal.
  Keep the original picker, full-premium cap and fixed comparison exits.
- Controls: the old minute CUSUM at its true arrival, same second CUSUM without context, same context
  without age limit, and equal waiting independent of context. Keep age and extension as diagnostics,
  not an additional fitted exclusion.

**Learning:** separate context, trend maturity and resolution. Measure opportunity capture versus chase
cost at 1/5/15/30/60s delays, and continuation versus reversal at fixed 3/6/12-minute horizons.

## EN248 — Compression followed by accepted expansion (6)

**Question.** Can entry occur near a move's origin without buying every isolated one-minute spike?

**Grid:** recent/prior noise ratio {0.50,0.75} x outside acceptance {5,15,30}s.
Central:0.75,15s. Requires genuine seconds; not a resampled-minute replication of failed EN09.

- Arm when RMS five-second changes in the preceding two minutes / preceding ten minutes is below
  the ratio; both windows end before the breakout. Freeze the two-minute X high/low, sigma5 and
  the selected context direction. Arm duration120s; reset after failure, 60s cooldown.
- First completed close beyond the frozen boundary starts acceptance. Enter only after fresh observed
  closes remain outside for the chosen duration and net displacement beyond the boundary is at least
  0.5*sigma5, no more than 2*sigma5. A return inside cancels the episode. Require available F to break
  its own frozen range in the same direction in the baseline information policy.
- Controls: identical expansion without compression, first crossing, same delay without acceptance,
  and an information-matched alternative from EN251. Do not optimize the opening range retrospectively.

**Learning:** does contraction increase post-entry payoff, or merely reduce opportunities? Decompose
false-break avoidance, delay missed winners, full fees and missing-input losses of coverage.

## EN249 — A held pullback with prompt resumption (6)

**Question.** Earlier second-push ideas beat chasing but still lost. Does their timing improve on actual
second observations when the original level is held, rather than waiting another full minute?

**Grid:** maximum retracement {0.25,0.50,0.75} of the initial excursion x reclaim {BREAK_LEVEL,LOCAL_PIVOT}.
Central:0.50,LOCAL_PIVOT.

- After EN247's central onset, observe a first extension of 2*sigma5 beyond its known onset level.
  Only then arm the pullback. Its running extremum is updated causally; no hindsight swing labels.
- A pullback must be at least 0.5*sigma5, last >=5s, never cross the frozen onset boundary, and stay
  within the registered fraction of the excursion. It expires after180s.
- BREAK_LEVEL admits at the first later close back beyond the frozen 2*sigma5 extension level.
  LOCAL_PIVOT admits above the high/below the low of the last15s before the resumption observation.
  Require the known context direction to survive; do not require a future full recovery.
- Controls: same first impulse, unconditional 15/60s wait, pullback without the held-level condition,
  and count-matched random delays. Trade only one event per underlying episode.

**Learning:** distinguish cheaper entry from missing the fast winner. Reject a gain that comes solely
from disappearing unfilled losers. Report conditional fill and subsequent option returns separately.

## EN250 — Trade a demonstrated reversal, not a blind fade (6)

**Question.** Is the 2026 opposite-side result a tradeable transition rather than a year-specific sign flip?

**Grid:** reversal distance {0.5,1.0,1.5}*sigma60 x acceptance {5,15}s.
Central:1.0,15s. Always evaluate both directions and every covered year, never hard-code 'reverse in 2026'.

- A known EN247 central trend episode first moves >=2*sigma60 from its onset. Freeze its onset level
  and update its running extremum only on observed closes. A move back by the grid distance starts a
  reversal candidate only after X crosses its trailing two-minute midrange in the opposite direction.
- Require opposite signed X and F changes over the last30s, and fresh closes on the opposite side of
  that midrange for the acceptance duration. Freeze the midrange at candidate formation; do not let a
  moving level manufacture acceptance. Expire after60s or a new original-direction extremum.
- This is an independent long-option entry, not automatic flipping of a holding. Apply all capital and
  campaign limits. Controls: continuation at identical moments, immediate opposite at the old impulse,
  the old minute EN229, random side, and no-confirmation reversal.

**Learning:** measure reversal information separately from paid confirmation delay. Missing/too-few
events is a meaningful verdict. Losing in both directions points back to costs or timing, not size.

## EN251 — Use information that actually arrives on each index (9)

**Question.** Is futures confirmation supplying information or mainly making SENSEX untradeable?
The new Nov19 SENSEX history has a futures observation within5s on only14.9% of the pre-exit grid;
this is observation coverage, not proof of live quote age or liquidity.

**Grid:** information policy {INDEX_ONLY,INDEX_OPTIONS,INDEX_FUTURES} x feature-age cap {2,5,20}s.
Central:INDEX_OPTIONS,5s. Test central EN247 admissions; do not alter exits on missing F.

- INDEX_ONLY uses actual X direction/context and no fabricated future. INDEX_FUTURES requires F's
  own same-signed context and five-second impulse with its observation age recorded. INDEX_OPTIONS
  requires directional paired-premium confirmation from EN252's fixed60s measurement and multiplier1.
- Any changed information policy is a new strategy, not a silent weakening of E03.2. Existing positions
  retain executable option-price stops/hard-flat handling during missing external inputs.
- Feature ages apply only to declared as-of features. A sale or purchase still needs a genuinely later
  executable packet or declared candle fill; an old LTP cannot fill it.
- Controls: identical opportunities restricted to the common valid-input intersection, plus an
  availability-matched random thinning of INDEX_ONLY. Report missing inputs, agreement, conditional
  incremental payoff and forgone good opportunities for each index separately.

**Learning:** distinguish signal information from data availability. Never use five seconds of forward
fill to pretend a missing future tick arrived. Do not pool sparse SENSEX evidence into NIFTY confidence.

## EN252 — Require directional option repricing, not just a moving index (6)

**Question.** Does the option itself show broad directional response after costs, rather than common
call-and-put repricing or a single stale last trade?

**Grid:** return window {30,60,120}s x directional/cost hurdle {1,2}.
Central:60s,1. Use the EN247 central episodes, not a new search through every option spike.

- At episode formation freeze the nearest three available paired strikes around the current ATM.
  Require at least two complete CE/PE pairs with positive observed prices within the feature-age cap at
  both endpoints. Use the same contracts at both times, not rolling-ATM prices.
- Let C and P be cross-strike median log returns; D=(C-P)/2 is a directional price-response proxy,
  V=(C+P)/2 is the common repricing proxy. These are not actual order flow, IV or dealer gamma.
- The known entry direction must agree with D. Require abs(D) > hurdle*modeled round-trip fractional
  cost for the original selected option. The cost uses actual bid/ask when present, otherwise a labelled
  inherited spread assumption. No future option return enters D or the hurdle.
- Controls: the same X signal alone, selected-contract-only return, common V alone, same-delay X-only,
  and pairs excluding the traded strike. Keep later execution strictly after the feature is available.

**Learning:** whether option prices add information or merely lag/duplicate X. Report adverse selection,
lead lag, isolated bad prints and whether the edge survives spread stress. No complete pairs -> unavailable.

## EN253 — Manage thesis failure at seconds resolution while retaining the runner (6)

**Question.** Can losers be identified sooner without the earlier EN11 mistake of cutting recoveries and
the earlier profit floors' mistake of selling the rare tail?

**Grid:** failure-confirmation duration {5,15,30}s x evidence {JOINT,PREMIUM_ONLY}.
Central:15s,JOINT. Run separately on P21 and fixed EN247 central entries, with no adds first.

- Preserve all existing catastrophic/premium safety exits, fee model and hard-flat rules. At entry freeze
  the preceding two-minute X high/low. For a winning move, update a new protected underlying pivot
  only when a fresh favorable extreme has been followed by30s of closes holding beyond the old pivot.
- JOINT failure requires a close through the protected pivot by >=0.5*sigma60 AND whole-core
  modeled liquidation net <= -0.25*initial full reserve for the registered duration. PREMIUM_ONLY uses
  the identical loss condition/duration without the X condition. Every confirmation needs fresh data.
- Do not add an arbitrary profit cap. The existing runner continues while no safety/failure exit acts.
  Add a separate ablation that removes only this new failure rule. Stops queue a sale; they do not
  guarantee a fill at the threshold. No using session-high price as a possible sale.
- Controls: original bar exit on identical second inputs, instantaneous premium stop, matching-duration
  unconditional time exit, and both fixed/lease runner exits under identical entries.

**Learning:** pair savings on wrong entries with the opportunity cost on recovering winners; require
both to be shown. A higher win rate alone is not success if rare gains are lost.

## EN254 — Size additions against an explicit stress scenario (6)

**Question.** Can the good early-add rule avoid increasing exposure just before a reversal, while
respecting the owner's full-premium Rs10,000 ceiling?

**Grid:** first add arm {0.125R,0.25R} x maximum modeled incremental stress loss {Rs500,Rs1000,Rs2000}.
Central:0.25R,Rs1000. Core cap2500; at most two adds, each at most2500; immutable original core R.

- At an otherwise valid add moment, fit a causal local option-price response to X using the preceding
  60 completed five-second bins, >=40 actual paired changes, full-rank regression and a correctly signed
  coefficient. Do not label it delta/IV or claim it forecasts returns. Require fresh prices and supported
  data; missing/unstable response means no added risk, with a recorded reason.
- Scenario: X moves one sigma60 adversely from its current level; option liquidation is projected from
  the local response, floored at zero, then reduced by the adverse spread and actual fee schedule.
  Choose the largest integer add quantity whose **incremental** modeled loss under that scenario fits
  the stress allowance, subject to the unchanged cap, cash, escrow and total commitment. The scenario
  is an additional size constraint, never a replacement for full-premium reservation.
- Cancel an unfilled add if the known directional context invalidates before its arrival. Do not cancel
  an already filled core merely because an add was refused. Store model window/coefficient/scenario.
- Controls: flat2500 adds, no adds, equal-average-spend fixed smaller adds, and random moment-to-size
  assignment within prior training distributions. Report index shock model errors separately.

**Learning:** distinguish actual exposure selection from just spending less. Apply 2*sigma60 and
  zero-premium jump stress too; passing the one-sigma hypothetical is not a real loss guarantee.

## EN255 — More opportunities without stealing the parent's ticket (6)

**Question.** Is the second stream bad, or are its earlier losses consuming the original winner's space?

**Grid:** maximum funded campaigns {2,3,4} x new-stream total commitment {Rs1250,Rs2500}.
Central:3,Rs1250. The Rs10,000 aggregate day limit and six buy submissions remain unchanged.

- Use unchanged P21 plus fixed EN247 central signals. Parent always has first priority at identical
  timestamps and reserved2500 day commitment until14:30. Reserve one campaign slot for the parent
  until14:30; remaining slots can serve the new stream. Keep these rules prospective, not based on
  whether the parent later happens to trade. No concurrent holdings in the first version.
- A later new-stream entry must belong to a distinct context episode or demonstrate a new favorable
  extremum after the last exit and30s of new evidence; the same cached signal cannot retry repeatedly.
- Parent/new-stream budgets, exhausted reservations, opportunity queue expiry and late cancellations
  are journalled in the same chronological account. Rejecting an opportunity does not create a virtual
  profitable holding. Do not add independent-wallet profits and call it portfolio profit.
- Controls: EN243:0006, parent alone, new stream alone, first-arrival without reservations, and isolated
  sleeves with the same total exposure explicitly labelled as a collision diagnostic.

**Learning:** attribute changes to new-entry payoff, fees, cap, slot collision and later reduced sizing.
More traded expiries only counts as progress if adverse net and downside also improve.

## Optional EN256 — Expand the session, not the risk (6)

**Grid:** admission start {10:00,11:00,13:00} x end {14:30,15:00}; central11:00–15:00.
Apply central EN247 with no new thresholds. No entry before enough same-session warm-up exists.
Hard-flat15:14, same total day cap/submission limits. Controls:13:00 start, exposure-matched random
morning episodes and same mechanism on full-session actual recorded contracts. Old afternoon-only
chains cannot score a morning book; an opening-ATM-only archive cannot pretend the OTM universe exists.
**Learning:** whether afternoon-only research missed economically useful moves, or the morning merely
adds turnover and consumes capital before a later winner. Do not repeat a hindsight opening-range pick.

## Optional EN257 — Check incremental OI information in a defined context (6)

**Grid:** affected side {CALLS,PUTS,BOTH} x OI representation {LEVEL,CHANGE}; centralCALLS,CHANGE.
NIFTY only. Use the exact frozen EN87 coding/pair universe/sign convention as a baseline, additionally
bind it explicitly in this implementation. On central EN247 episodes compute the signal on a fixed
three-minute past window, exclude the traded strike, require complete paired contracts and dated OI
availability. Calls-only is motivated by prior studies, not a license to relabel short-side OI as sellers.
Controls: no OI, original frozen coding, opposite coding, matched-number removal and time/state-matched
conditional comparison. Total OI identifies neither net dealer gamma nor buyer-initiated opening volume.
**Learning:** does OI supply information after direction/maturity/cost controls, rather than rediscovering
the price trend? Missing SENSEX OI is UNAVAILABLE. No all-year median or retrospectively picked signs.

## Optional EN258 — Re-entry after a genuine new thesis (6)

**Grid:** minimum post-exit cooldown {30,60,120}s x new proof {NEW_EXTREMUM,OPPOSITE_ACCEPTANCE}.
Central60s,NEW_EXTREMUM. A first entry must be central EN247; this is a campaign-level extension.
NEW_EXTREMUM requires a favorable new X extremum beyond the whole earlier campaign's extreme,
with the original direction/context restored and five fresh seconds holding it. OPPOSITE_ACCEPTANCE
requires central EN250's full opposite-thesis evidence and prior exposure completely sold first.
At most one retry, initial1250, same money/submission caps, no loss-size escalation. If campaign limits
block it, report that rather than bypassing them. Controls: no retry, blind same-side retry and blind
flip at the identical eligible time. **Learning:** distinguish new information from revenge trading and
measure whether retries take later parent tickets. No hypothetical opposite fills before a real exit.

## Optional EN259 — Is the lead executable at an achievable observation rate? (8)

**Grid:** decision/poll interval {1,5,10,30}s x entry style {CAPPED_MARKETABLE,REST_THEN_CROSS}.
Central5s,CAPPED_MARKETABLE. Fixed central EN247 entries and EN253 exits; no parameter changes by day.
CAPPED_MARKETABLE uses original8% entry-price limit and size reserved at that limit. REST_THEN_CROSS
rests at the then-current bid for5s, cancels, waits for acknowledgement, then crosses only within that
same limit and remaining reserved cash. Late old-order fills consume cash before any replacement.
Full depth is required for entry-style P&L; the supplied candle ZIP alone cannot score this grid.
Candle data may support only the observation-rate/delay diagnostic with explicit fill bounds.
Controls: marketable fixed1lot, fixed quantity versus price-limit-based resizing, and pessimistic
passive fill scenarios including adverse selection. No assumption that a print at the bid fills our queue.
Timestamp feature-ready, decision, submission, arrival, eligible depth and fill separately. Do not add
REST calls beyond provider limits; a future live design would use a bounded stream, without changing
Production in this study. **Learning:** separate signal latency from limit rejection, quantity change and
execution selection. Publish the break-even cost/delay, not just the best zero-delay curve.

## Optional EN260 — Minimal successor with component ablations (8)

**Grid:** extra entries {OFF,EN247 central} x failure exit {OFF,EN253 central} x adds {P21,EN254 central}.
All eight cells registered now, not a combination of later best parameters. P21 core entries remain.
New stream uses EN255's central3-campaign/1250 budget/reserved parent setup, but the OFF cell retains
the exact original P21 controller/campaign behavior. That allocation change is part of the entry-stream
component, explicitly disclosed. New-stream adds remain disabled; add sizing affects only P21.
The failure exit applies to both streams and closes whole campaigns; its signal uses immutable core
features while the actual ledger includes every filled tranche and sell fee. All-off must reproduce P21
fully. Each added component must improve paired net and continuous risk-adjusted behavior relative to
its immediate off cell, with no worse worst-decile loss and no concealed missing-data abstention.
**Learning:** whether the parts cooperate under one cash/ticket/execution controller. If only one part
helps, keep the simpler mechanism. No need to force an elaborate 'AI-like' successor out of weak parts.

## Work order and deliverables

1. Audit the new adapter and dated data first; preserve archive metadata and gaps. Implement EN246
   and the native minute controls before opening any reserved outcome data.
2. Develop EN247–EN252 on already-exposed data at honest native intervals. Unsupported native-second
   arms remain unavailable until enough data exists; do not interpolate or substitute one-minute fills.
3. Implement EN253–EN255 only with entry/exit ablations, whole-lot activity checks and the full stress
   panel. Optional families proceed only if their mechanism/data needs justify the slot.
4. Freeze one simple central prospective test and references before reserved dates. After a single
   scoring, archive complete successes/failures and stop calling that date fresh. Continue forward
   collection; use information counts to plan sample size, not a claim that three dates prove edge.
5. Save PLAN, effective registry and controls, phase-zero, source/data manifests, complete local
   hash-indexed ledgers, a recoverable archive or deterministic reconstruction receipt, finance and
   separately written signal checks, fresh reruns, stress results, COMPONENTS, ANATOMY and LESSONS.
   Explicitly distinguish model net, real fills, sampled settlement, unresolved risk and unavailable cases.
6. Leave Production, normal F&O, E03.2 and EN55 untouched. No promotion, forward registration,
   provider acquisition or capital change is implicit in this proposal.
