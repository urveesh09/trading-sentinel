# Next fifteen expiry families — EN279–EN293

**Proposal, not an implemented or scored round.** 99 planned parameter cells plus separately
declared controls. The question is whether an executable improvement exists, not how to force
an attractive backtest. Preserve unsuccessful, unavailable and redundant cells.

Read [REVIEW27.md](REVIEW27.md) first. It verifies the prior artifacts and identifies admission,
quantity and inference effects missing from a simple "don't chase" explanation. Sources and
their limits are in [SOURCES27.md](SOURCES27.md). Machine-readable axes/central cells belong in
`family-grids27.json`; the equations and timing definitions in this file are authoritative.

## Common contract

**Reference L:** EN275:0005, NIFTY, trend gate 0.60, 1% limit, native inherited LEASE management,
no added lots. **Reference T:** the same 0.60 stream at the original 8% cap. **Reference P:**
unchanged P21, plus native E03.2 as a separately sized historical comparison. Keep L/T/P
source, parameters and archived outcomes immutable. Never substitute round24 B for L.

- Primary strategy grid uses L, initial premium/fee reservation <=2,500, opening cash 30,000,
  day worst-loss commitment <=10,000 and the inherited one-third-of-cash restriction where
  tighter. Long calls/puts only. Futures/index are observations, not funded positions.
- Preserve fee escrow, whole lots, pending-order reserves, own cash, original entry window,
  15:14 flat deadline and legacy equity controller. No weekly reset or silent brake removal.
  Controller PROTECTED22/0.25 is a separately matched capital diagnostic, never mixed into
  the primary strategy claim. Only EN293 explicitly changes the per-intent reservation cap.
- No unrealized or realized sale proceeds replenish the day's worst-loss authorization.
  Cash from sales is reconciled, but the cumulative loss-commitment counter is monotone.
- For every price-cap comparison, run **fixed one lot** and **common reservation/common
  quantity** controls alongside natural whole-lot sizing. A cap's ability to fit an extra
  lot must be attributed to quantity, not claimed as improved forecasting.
- Common opportunity IDs: instrument/index, expiry, stream, causal episode and first decision
  time. Record intent, limit, arrivals, all fills, partials, refusals, cancellations, exit
  producer and inventory. A different admission can change later opportunities: report
  fixed-opportunity diagnostics separately from full portfolio replays.
- For every new TREND episode in EN282/283/289, direction is the common nonzero sign of the
  last completed ten-minute index and futures changes. Opposite signs or missing endpoints
  mean UNAVAILABLE. Freeze that direction; an actual direction reversal closes the episode.
  This additional directional definition is explicit for these new families, not silently
  backported into L's existing direction-agnostic router.
- `X` is the observable index. `d` is +1 call / -1 put. `sigma` is the inherited RMS of the
  last 20 **completed one-minute changes strictly before the event**. Freeze it when an
  episode/intent is created; do not normalize the detected move by itself. Never backdate
  a trigger to the extreme subsequently used to confirm it.
- `P0(j,q)` is the decision's ask-depth VWAP for q whole lots when genuine fresh depth exists.
  Freeze the whole quantity curve, not a one-share ask. On minute data use the inherited
  close/ask proxy explicitly labeled BAR_PROXY. For all replacement contracts freeze their
  own decision-time reference at the original intent; no refreshing the anchor to pay up.
- At arrival, consume recorded prices/quantities once per packet across all orders. No fill
  before order arrival. No stale data or missing quote converted to a zero-price trade.
  No passive fill confirmed by touching a bar low or a paper fill acknowledgment.
- One exit owner; original initial-premium/structural hard safety always active. A soft
  warning cannot cancel an already-submitted sale or stop the session/lease clocks. No
  ledger event may sell more inventory than exists, even after restart or lost confirmation.

## Data and scope

All 197 NIFTY / 63 SENSEX minute sessions and Nov17/19/23 native sessions are exposed development.
The three native dates have **no inherited TL60 campaign**. Nov17 is the only overlapping depth
expiry currently exported. Consequently an empty quote test cannot confirm or reject L's
execution. New signal families may produce native opportunities, but that is a different test.

Use real one-second candles for supported sub-minute signal experiments, not as order books.
Use quote packets for actual depth walks. Minute analogues must have distinct configuration IDs;
2-second confirmation is UNAVAILABLE on minute bars, not rounded into a fictitious instant fill.
No new data download or Production export was performed for this proposal.

Keep normalized 65/20 contract units for parity. Add a separate dated lot-size/fee/calendar panel
only where authoritative historical metadata exists; otherwise label that panel UNAVAILABLE.
Never describe a normalized experiment as money actually tradable under the contracts of 2023.

## EN279 — Separate selection, execution and size

**Question:** how much of no-chase's improvement is skipped bad trades, cost padding, size, or
subsequent portfolio state? This is the first dependency, not another optimized alpha rule.

**Grid (9):** fill model `{LEGACY_PADDED, OPEN_ASK_PROXY, ARRIVAL_DEPTH}` × additional execution
stress `{0,1,2}` recorded/model spread units. Central ARRIVAL_DEPTH / 1.

- Reproduce L/T ordinary, adverse and catastrophe first. LEGACY_PADDED is exactly the archived
  admission path. OPEN_ASK_PROXY uses the next observable bar open plus one inherited half-spread,
  checks the limit and causal capacity; label it a proxy. ARRIVAL_DEPTH walks asks after arrival.
- Apply execution stress to the offered prices **before** the limit check. No fill above the
  limit and no clipping an above-limit synthetic price down to the limit. Stress legitimately
  changes eligibility; report that rather than pretending it is a fixed-sample price test.
- Also compute a non-executable common-trade cost attribution: keep matched archived trades
  and show the isolated hypothetical cost drag. It is a diagnostic, not a portfolio or promotion
  arm. Run fixed-lot, common-reservation and full natural-size replays separately.
- Attribute net difference to common campaigns, candidate-only, removed campaigns and later
  admission changes. Attribute quantity separately; split costs into spread, fees and price path.

**Controls:** archived L/T; ordinary eligibility; fixed one lot; identical reservation limits;
random refusals matched on time, side and refusal rate (100 fixed seeds).
**Pre-money check:** causal arrival, no duplicate depth consumption, cap monotonicity at a fixed
quantity and common opportunity, known partial fills, fixed price/quantity synthetic cases.
**Useful failure:** if the gain exists only when padding removes adverse trades, it is a
model-dependent hypothesis, not an executable no-chase discovery. Unsupported depth stays missing.

## EN280 — A bounded real order rather than a one-minute synthetic retry

**Question:** can a short-lived marketable limit capture L's price without the toxic minute-late
retries of EN276? This changes order lifetime, not the entry direction or stop.

**Grid (9):** cap `{0.5%,1%,2%}` × lifetime `{IOC,2s,5s}`. Central 1% / IOC.

- Freeze `L(j,q)=tick_down(P0(j,q)*(1+cap))`, additionally bounded by original affordability.
  Send only at/after decision. Fill against actual post-arrival asks <=L. Partial quantity
  remains part of the same campaign. At lifetime end cancel the remainder; keep its reserve
  until cancellation is acknowledged and late fills reconciled.
- Cancel new entry exposure on a fresh opposite trend state, hard entry cutoff or missing
  required quote freshness. Do not refresh P0 or move the limit upwards during its lifetime.
- IOC is a single arrival attempt. The 2s/5s variants use observed later marketable asks only;
  resting-price touches are not proof of exchange queue fills.

**Controls:** unchanged L, T, equal filled quantity and same total order/fee budget; no retry.
**Data:** quotes/depth required for financial claims; native candles may supply bounds only.
**Pre-money check:** partial -> cancel -> late fill; reject; lost acknowledgment; restart;
whole-lot allocation; no second position accidentally created by a late fill.
**Lesson:** distinguish a viable protected acquisition policy from passive adverse selection.

## EN281 — Detect the trend earlier, keep the no-chase price

**Question:** did the old CUSUM wait until the option had already repriced? Lowering only the
entry threshold previously overtraded; here test that effect explicitly with the price cap.

**Grid (6):** CUSUM boundary `h={1.5,2,3}` × persistent-trend gate `{0.55,0.60}`.
Central h2 / gate0.60. Keep the inherited drift k0.25 and 1% cap.

- Reuse `signals22.cusum` and router state code, including causal noise, reset and hysteresis.
  Change only h and the declared gate. Episode IDs must reflect first actual crossing.
- Preserve L's contract picker, entry window, cash and LEASE management. Do not add a new
  trend confirmation that makes h1.5/h2 collapse back to h3.

**Controls:** each h at an 8% cap; each gate's original h3; equally active random episode sampling.
**Pre-money check:** earlier intent times, added vs replaced episodes, strict/loose alias map.
**Lesson:** distinguish genuinely earlier cost-efficient entry from merely manufacturing activity.

## EN282 — Event-triggered entry inside the minute

**Question:** is completed-minute batching the source of the lethal delay?

**Grid (6):** within-minute displacement `{1,1.5,2}*sigma` × persistence `{0,2s}`.
Central 1.5 / 2s. At each minute start freeze X at its first received index observation and
freeze the most recent completed-minute gate0.60 state and sigma.

- While that context is TREND, trigger the first signed displacement from the frozen minute
  anchor crossing the threshold. For 2s require distinct fresh observations still beyond the
  boundary for at least 2s; a recovery resets confirmation. One trigger per minute and no
  second episode until the inherited rearm condition is satisfied.
- Check the last completed futures context, not future minute closes; no new futures veto.
  Use a current executable 1% limit from the actual decision-time option snapshot.
- Do not derive a partial-minute high/low from a completed one-second candle until that
  candle is actually available. Replay polling phase and receipt clocks explicitly.

**Controls:** same event checked at next minute close; unchanged L; 1s vs 5s poll cadence;
equal-trade random times. Clock controls are diagnostics, not identical strategy claims.
**Data:** native signal test possible on supplied seconds, depth acquisition not established.
**Pre-money check:** future-perturbation and packet-prefix invariance at every crossing.
**Lesson:** quantify whether lower decision latency preserves information before the ask moves.

## EN283 — Buy a held pullback, not a falling option

**Question:** can an active trend supply a cheaper *new* entry rather than rescuing an old chase?
Earlier second-push ideas failed at wider caps; the changed acquisition condition is the hypothesis.

**Grid (6):** index pullback depth `{0.25,0.5,1}*sigma` × recovery `{0.25,0.5}*sigma`.
Central 0.5 / 0.25.

- On entry to the gate0.60 TREND state freeze X0, d and sigma; track the favorable extreme.
  Arm a pullback after the declared retracement from that extreme. Track the adverse extreme
  after arming; confirm only after the declared recovery from it while the trend state survives.
- Boundary `d*(X-X0)>=-sigma` must hold throughout. Any violation, opposite state, stale gap
  or five-minute timeout cancels the episode. Confirmed time is the first causal recovery,
  never the trough. Take only the first completed pullback per trend episode.
- Use a new decision-time 1% limit and original picker; no order waiting at a historical low.

**Controls:** same pullback events at 8%; original trend events at 1%; EN14-style second-push
reference if exact source parity is available. Do not pool its earlier failed samples as proof.
**Pre-money check:** distinguish a genuine retracement from a flat stale series and show the
added events are not aliases of EN281. Report invalidation before fill.
**Lesson:** separate a structural retracement entry from toxic fills on premium decay.

## EN284 — A fresh setup after a refusal, not a retry

**Question:** EN276's refused chases were bad. Can a fully reset price episode be a different
opportunity? A refusal itself must never be a buy signal.

**Grid (9):** required index reset `{1,2,3}*sigma` × episode timeout `{2,5,10}min`.
Central 2 / 5min.

- After a capped trend intent is refused, track the favorable index extreme and require the
  declared reversal from it. Freeze that reset point only when observed. Require a **new**
  same-direction h3 CUSUM crossing whose accumulation starts after that reset; retain gate0.60.
- A fresh event gets its own P0 and ID because information has changed. It must satisfy its
  new 1% cap and the original session/campaign/day-risk limits. No averaging down or repeated
  reset attempts in one episode; at most one fresh event after a refusal.
- Timeout runs from the first refusal, not from each new quote. If opposing TREND is observed,
  terminate this same-direction episode; do not flip automatically.

**Controls:** unchanged no-retry L, EN276 same-limit retry and an equally delayed new event
without a structural reset. Keep submission counts, fees and opportunity ownership matched.
**Pre-money check:** prove reset events exist and differ from old retries before financial work.
**Lesson:** decide whether the missed winners are recoverable through new information at all.

## EN285 — Alternative strike only when the original becomes too expensive

**Question:** can the same directional opportunity be acquired without chasing a specific
contract? Earlier unconditional ATM/cheap-strike replacements often failed.

**Grid (6):** replacement `{ORIGINAL,ONE_NEARER,ONE_FURTHER}` × maximum indicated round-trip
friction/premium `{5%,8%}`. Central ONE_NEARER / 5%.

- At the original intent freeze fresh quantity-price curves and reference prices for the
  original and its immediately adjacent same-kind strikes. After an original-contract
  price refusal, permit one replacement intent, only if its own originally frozen 1% cap
  still permits an executable buy. The replacement decision uses quotes actually received
  by then; its fill must occur after its own send/arrival delay. A broker rejection is not
  known before its acknowledgment. No same-timestamp replacement after observing a failed fill.
- Friction includes depth-walk buy versus executable liquidation bid plus actual per-order
  fees for the planned quantity. Require full premium/fee reservation <=2,500. Apply the
  original picker distance/reach restrictions; do not silently widen the universe.
- If the original fills, no substitution/add. If a neighbor is unavailable or unaffordable,
  record a refusal. Do not reset the neighbor anchor after the original runs away.

**Controls:** never-substitute L; neighbors selected unconditionally at the original decision;
one-lot and equal-reserve comparisons. If a tighter friction cap changes size, separate it.
**Data:** minute cost proxy only a screen; live depth is necessary for executable substitution.
**Pre-money check:** simultaneous eligibility, actual whole-lot affordability and exposure change.
**Lesson:** determine whether contract-specific friction, rather than signal failure, loses the trade.

## EN286 — Are the index and option prices from the same market moment?

**Question:** a 1% signal-to-fill gap is meaningless if the decision option price was stale.

**Grid (6):** maximum option age `{1,2,5}s` × index/option timestamp skew `{0.5,1}s`.
Central age2 / skew1. Require both exchange-time and receipt-time evidence where available.

- On the same L master events, freeze the newest received index/option snapshots. Require the
  declared age and absolute timestamp-skew bounds before creating P0. No future interpolation,
  backfilled quote or held as-of copy counted as a new observation.
- If not synchronized, this event is DATA_UNAVAILABLE, not a profitable veto. A separate
  wait-for-fresh control can wait at most 2s, with a new actual decision time, while context
  survives. Recompute P0 only when forming that first valid intent, never for a refused order.

**Controls:** inherited freshness; activity-matched random missingness; unchanged input snapshots
with timestamp fields hidden. Report losses avoided and winners lost to data gaps separately.
**Data:** received quote packets, not Breeze trade-only seconds, for the primary test.
**Pre-money check:** exchange clock offsets, receipt order and asynchronous cross-instrument bursts.
**Lesson:** distinguish an economic price-displacement rule from stale-reference selection.

## EN287 — Is the expected move large enough for the actual acquisition cost?

**Question:** can a simple causal cost test improve L rather than another complex payoff model?

**Grid (6):** evaluation horizon `{1,2,3}min` × cost hurdle `{1,1.5}`.
Central 2min / 1.5. No neural model or return-trained parameter search.

- At each L event, use the chosen contract's last ten completed paired one-minute mid-price
  changes (at least eight valid, with positive index-change sum of squares). Let beta be its
  ordinary least-squares slope `sum(dx*dm)/sum(dx^2)` and require `d*beta>0`.
- Let `muX=(X_now-X_3min_ago)/3`; let the option residual drift be the median of `dm-beta*dx`
  over that window. A conservative local projection is
  `gross_per_unit=horizon*max(0,beta*muX+min(0,residual_drift))`.
- Require projected gross times quantity >= hurdle times the fresh round-trip spread/depth
  impact + fees. This is an explicit local-linear assumption, **not** theoretical option
  value, a guaranteed forecast, or an identified theta/IV decomposition.
- Use only observations available at the decision. If beta/sign/history/depth is unavailable,
  flag UNAVAILABLE; do not replace it with a favorable constant.

**Controls:** L; cost-only admission; projection with residual term zero; same-count random vetoes.
**Data:** minute mid proxies are labeled separately; executable cost panel requires quotes.
**Pre-money check:** range of projected gross/cost and rejection counts before any trade P&L.
**Lesson:** determine whether the extra information predicts payoff *after costs*, not just direction.

## EN288 — A sideways market becoming tradable, not trading every sideways wiggle

**Question:** earlier range/fade/straddle books lost after fees. Does a newly expanding range
offer a different cost-efficient directional opportunity?

**Grid (6):** compression quantile `{0.20,0.30}` × breakout distance `{1,1.5,2}*sigma`.
Central 0.20 / 1.5. New standalone stream; never borrow P21's slots to hide interference.

- Using completed minutes, require ER10<=0.30 and the last five-minute index range below the
  declared quantile of five-minute ranges in the preceding 60 minutes, excluding the current
  five-minute range. Need 60 valid prior ranges; otherwise unavailable.
- Freeze the compressed range high/low and sigma at detection. For the next five minutes
  accept the first observed breakout beyond either edge by the specified distance, only if
  the last completed three-minute index and futures moves agree with the breakout direction.
- Buy the corresponding option under a **1% cap**, no call-put pair. One opportunity per frozen
  range, rearm only after a new non-overlapping compression window. No future daily range label.
- Use the unchanged fixed entry template/LEASE exit for attribution; do not optimize an entirely
  new exit at the same time. No short-option income or extra margin.

**Controls:** same events at 8%; unchanged L; prior failed compression strategy if reproducible;
random side/time matched within compressed regimes. Separate new-stream P&L from portfolio P&L.
**Pre-money check:** overlap with EN09/EN19; feature availability, actionable events and latency.
**Lesson:** if costs still dominate, stop assuming that sideways price movement must be monetizable.

## EN289 — Trend maturity: initial opportunity versus exhausted continuation

**Question:** the 1% rule selects inexpensive fills, but can index path identify a late setup
before the option price races? Earlier ATR-extension limits were inert because their units
did not fit the actual entries; use episode-normalized index movement instead.

**Grid (6):** favorable displacement from TREND onset `{2,4,6}*sigma` × response
`{VETO_THIS_EVENT,WAIT_NEW_EPISODE}`. Central 4 / VETO_THIS_EVENT.

- Freeze X0, d and sigma on each transition into the gate0.60 TREND state. Before an L intent,
  measure `d*(X-X0)/sigma`. Above the threshold, either veto only that event or disable entries
  until the router actually leaves TREND and a new valid TREND episode starts.
- Do not reset X0 each time a candidate would be refused, and do not use future extrema or the
  final day's trend length. Missing sigma means no classified event, not zero maturity.
- Keep raw CUSUM generation running during vetoes so the policy is not secretly a different
  signal generator. Parent entries and additions remain untouched.

**Controls:** L; cap8 versions; episode-age cutoff with matched activity; random episode vetoes.
**Pre-money check:** print the entire maturity distribution and non-money changed-opportunity
map. If every event is on one side, report redundant geometry before scoring it.
**Lesson:** test late-stage exhaustion without blindly reversing a trend or tuning around 2026.

## EN290 — The index thesis works but the option does not respond

**Question:** can we cut premium decay/poor transmission without cutting recovering stops?
Earlier damage exits were often inert on a winning parent; this explicitly uses L's own entries.

**Grid (6):** checkpoint after entry `{2,4,6}min` × favorable index progress `{0.5,1}*sigma`.
Central 4min / 0.5.

- At the one declared checkpoint, only before the original profit arm, compare signed index
  progress from the actual initial fill with the frozen sigma and executable fee-inclusive
  liquidation P&L. If index progress passes the threshold yet option liquidation is <=0,
  submit one terminal exit at the next permitted execution event.
- Never infer a cheap fill from a last price. If there is no valid liquidation quote, log an
  unresolved evaluation and retain original hard protection; do not invent a successful sale.
- No new time stop for trades whose index has not progressed; this isolates transmission
  failure from a generic short-hold rule. Existing hard stop/lease can always exit earlier.

**Controls:** L; unconditional same-checkpoint time stop; option-nonresponse alone; matched-time
random exits. Include a fixed-entry diagnostic and full cash/admission replay separately.
**Pre-money check:** count genuine favorable-index/nonresponding-option campaigns, by age and fees.
**Lesson:** separate wrong direction, option decay and simple waiting time as loss mechanisms.

## EN291 — Keep the tail only when it adds value on this stream

**Question:** P21 needs runners; that does not establish that L needs the same terminal payoff.
Earlier sell-all successes reused a handful of old days, so test a small orthogonal grid.

**Grid (6):** profit policy `{NATIVE,SELL_ALL_AT_2X,SELL_HALF_AT_2X}` × absolute lease cap
`{24,40}min`. Central NATIVE / 40 (identity reference).

- Retain the native initial hard stop, original profit arm and peak protection. Native means
  native targets and lease renewals unchanged, with only the explicit absolute cap applied.
  Other policies replace the native first profit-taking action at a fresh executable bid >=
  2x actual initial buy VWAP. They cannot undo a prior native hard/trail exit.
- SELL_HALF uses whole lots, rounding the sold amount down. With one lot it sells none and
  keeps native protection; label that branch inert, rather than claiming partial banking.
- Remaining lots keep the original protection and absolute clock. No additions; entry cost
  and initial R remain frozen. Cap40 cannot extend beyond the original 15:14 flat deadline.

**Controls:** L; fixed one-lot and equal-entry/equal-quantity arms. Recompute actual exit-order
fees; never prorate a whole-order fee to manufacture profitable partial exits.
**Pre-money check:** producer/action graph: if native actions preempt the replacement, flag an
alias. Do not nominate a configuration that is identical to its comparator.
**Lesson:** quantify tail contribution versus giveback, without assuming one book's exit transfers.

## EN292 — Two strategies, one real wallet, explicit opportunity ownership

**Question:** can the useful L stream coexist with P21 without stealing its best entries?
Two independent 30,000 backtests are not one 30,000 account.

**Grid (6):** trend day-risk quota `{2,500,5,000,7,500}` × slots `{SHARED_TWO,OWNED_TWO_EACH}`.
Central quota2,500 / OWNED_TWO_EACH. The parent quota is 10,000 minus trend quota.

- One physical cash ledger, one aggregate day commitment counter, original parent/add rules,
  L with 1% cap. The two per-stream quotas apply to cumulative worst-loss commitment, not
  available cash recycled after profitable exits. Each buy must pass cash, aggregate and quota.
- SHARED_TWO preserves the old global two-campaign limit. OWNED_TWO_EACH explicitly changes
  the global limit to four but each stream remains at most two. Preserve the inherited global
  six submission ceiling; report separately when additions consume submission capacity.
- Reserve quotas through 14:30; afterward permit uncommitted quota borrowing, never refunds of
  already consumed quota. In simultaneous events process the unchanged parent first. No open
  position is evicted or forcibly exited to make room for the other stream.
- Keep the original aggregate controller primary; own sub-book P&L attribution cannot grant
  independent cash or separately reset an aggregate halt.

**Controls:** EN274 exact source; shared-no-quota; P21-only and L-only with the same total capital;
owned-slot/no-quota and quota/shared-slot ablations. Separate extra opportunity access from sizing.
**Pre-money check:** synthetic simultaneous orders/adds, partial fills, restart, quota borrowing,
and a complete map of displaced parent campaigns and unused trend allocations.
**Lesson:** is portfolio interference fixable within the authorized wallet, or are the books competing
for the same limited capital? Never attribute a capital/slot change to better forecasting.

## EN293 — Use risk where execution can support it; do not force deployment of the allowance

**Question:** after execution is credible, what is the risk/return frontier of L under the
owner's 10,000 ceiling? This is a capital experiment, not a qualification shortcut.

**Grid (6):** maximum initial reservation `{2,500,5,000,10,000}` × sizing
`{FIXED_CAP,FRICTION_SHRINK}`. Central 2,500 / FIXED_CAP (identity).

- Fixed cap is further bounded by inherited day remainder, cash/3, legacy controller and lot
  cap. Retain the lot cap; a nominal 10,000 limit that never binds is an alias, not an improvement.
- FRICTION_SHRINK uses contemporaneous round-trip impact + fees / paid premium at each possible
  whole-lot quantity. For quantity q require `reserve(q) <= cap*min(1,0.05/friction(q))`, with
  positive valid friction; choose the largest feasible q, bounded by visible depth and all
  original constraints. Do not assume cost is monotone in q when fixed order fees are present.
- Original 1% cap, no adds, no martingale, no risk increase because of a recent loss or an
  uncalibrated "confidence" reading. No profits/unrealized marks re-credit the day allowance.
- For the PROTECTED controller diagnostic replay every cap and comparator under the same
  controller. Never remove a permanent halt in only the candidate arm.

**Controls:** same cap fixed sizing, fixed one lot, old cap natural size, matched reserved
premium and normalized net/risk. Include venue/date-specific lot/fee panel where available.
**Data:** minute liquidity is a capacity assumption; quote-based maximum tradability is separate.
**Pre-money check:** actual feasible quantity range, no binding-axis illusion, full-premium loss,
multiple partial exit fees, pending cancel reserve, late fill and no-exit write-off tests.
**Lesson:** determine whether more return comes from scale and whether its extra drawdown is worth it.
All larger-size results are RISK_TRADEOFF until supported as a strategy improvement at matched risk.

## Order of work, acceptance and developer handover

1. **Mechanics before searching.** Implement source-isolated `engine27`, event registry,
   policies, independent audit and reports. Reuse frozen strategy functions. All-off parity
   must reproduce L/T/P and rounds25/26 exactly before testing changed rules. Do not edit old
   frozen files to accommodate a new interpretation.
2. **EN279 first, then EN280/286.** Establish what the cap means under each executable model.
   A new model changes the comparison for every policy/control consistently. Preserve old
   modeled results and call the new panel a separate execution version.
3. **Counts before money.** For all families count valid inputs, new events, aliases, rejected
   orders, quantities and changed campaigns. Inspect geometry for inertia. No output containing
   prices/P&L/fees/winners in the activation receipt. Prices may be inspected for non-financial
   input validation in a separate clearly labeled data audit, not to select profitable settings.
4. **Freeze the actual executable contract.** Commit source/configuration, grids, dependencies,
   causal calibration, input checksums and comparators before scoring. This proposal is not
   that freeze. Implementation defects may be fixed before scoring with preserved attempts;
   real post-score bugs need a new version and full matched rerun, not selective cell repair.
5. **Score each feasible version once, show every cell.** Include NIFTY and a prespecified
   SENSEX transfer check, never pool them to hide a losing venue. No restoring a holdout label
   to any exposed session. Native sub-minute claims and minute proxies stay in separate tables.
6. **Report total and incremental money.** Independent expiry results, continuous shared wallet,
   cash, vault, fees, marked drawdown, realized loss, worst day, longest loss run, no-trade days,
   best-one/best-two removal, 2026 absolute/incremental, side and year. Include spent risk vs
   allowed risk, refused-winner opportunity cost, common quantity and actual capital interaction.
7. **Make stress axes act.** Entry delay 0/1/2/5/10/15/30/60s on native/quotes; minute 0/1/2 bars
   separately. Both sell/entry delay jointly; 5 polling phases; depth half/quarter; cost and
   spread multipliers; stale/missing updates; late partial fills; no bids/no exits; cancel/restart.
   Require a non-money mutation receipt for every axis. An inert stress is NOT_TESTED, not robust.
8. **Calibrate uncertainty rather than rename it.** Whole-expiry paired/block resampling;
   100 fixed random-control seeds; equally searched null maximum across all 99 cells and their
   eligible dependent compositions. Keep family p-values descriptive unless symmetry and false
   alarm behavior survive skewed/tail simulations. All adaptive rounds remain in the search log.
   Retrospective chronological selection is useful but never fresh prospective validation.
9. **Avoid the thin-support trap.** Fewer than five meaningfully changed campaigns or fewer
   than three dates is INCONCLUSIVE for that mechanism, not rejection. These are debugging
   support floors, not a qualification standard. For L's approximately twenty total trades,
   show achievable detection power before demanding a statistical verdict. Do not lower a
   frozen promotion floor just because a family is inactive.
10. **Composition is conditional.** No giant cross-product of every winner. Only if an entry
    mechanism and an independent execution mechanism each have support and act under feasible
    data, register at most two minimal combined candidates with all four on/off ablations.
    Freeze that next registration before its score; its new exposure still is development.
11. **Forward path is evidence gathering.** Preserve EN275:0005 unchanged as a reference. At
    most two distinct new configurations can be registered prospectively; use unseen expiries
    and an explicit observation/trade stopping rule. Twenty changed campaigns is a first review,
    not proof of a repeatable edge. Paper fills remain modeled; sparse depth cannot establish
    passive queue execution. No live capital increase follows automatically.

## Deliverables when implemented

`PHASE0-27.md`, `freeze27.json`, all configuration/control manifests, `ledger-index27.json`,
`RESULTS27.md`, `YEAR27.md`, `ANATOMY27.md`, `COMPONENTS27.md`, `LESSONS27.md`, `VERIFICATION27.md`.
Each family must answer its question even when unsupported: what acts, what is affordable, what
is duplicated, what uncertainty remains and exactly which data could resolve it. Do not fill
missing family results with zero profit, and do not advertise a newly selected maximum as a
successor. Normal F&O, E03.2 main, P21 and Production remain unchanged by the research.
