# EN314 to EN323 ten proposed research families

Status: **proposal only**. Ten families, **66 primary cells**, plus explicit controls and supported stress arms. No cell is implemented, financially scored, nominated or qualified here. The developer must translate these contracts into a new executable freeze before scoring. The grid is in [family-grids30.json](family-grids30.json).

## Why these questions now

Round 29 improved management of the same two 2026 winners; it did not find new winners. It also showed that an attractive cross-stream trade can be absent from a halted chronological account. The next round must separate four things: new causal event timing, executable purchase, winner management and capital access. Recombining old filters is not a new source of information.

Four families below explicitly generate new events. They are not asserted edges: each has a direct falsification control and a comparison with its earlier failed relatives. The quote and dated-contract families test whether a modeled improvement can be traded at all. The final integrations are fixed now, rather than assembled from whichever cells look best after scoring.

## Common contract

- Read [INHERITANCE](INHERITANCE.md), [DEVELOPMENT](DEVELOPMENT.md), [REVIEW29](REVIEW29.md) and the original [round-29 protocol](../2026-11-24-expiry-en299-proposal/PROTOCOL29.md). Preserve the original source, quota and controller behavior in reference rows.
- Use ₹30,000 initial cash, maximum ₹10,000 daily full-premium-and-fee authorization, own cash only, no shorts, no daily risk recycling, whole lots and the existing 50% cumulative-peak profit sweep. Primary new-entry books use PROTECTED at α=1, initial cap ₹2,500, no adds; run matched LEGACY controls. Never compare a protected candidate only to a halted legacy reference.
- New minute events in EN314–317 can occur from 13:00 through 15:00 inclusive, only after complete required warmup. Reuse the same contract picker, 1% initial limit and native LEASE management as L, with all non-signal cash/expiry/liquidity/safety rules retained. Do not require a canonical L/CUSUM event: that would defeat the new-entry question. Keep two filled campaigns/day, one live or pending campaign and five-minute post-close cooldown for each standalone book. Count refused intents separately; preserve the inherited absolute submission ceiling and disclose it. Entry price anchor is that decision's observed ask proxy; no retry/rebase.
- All observations use completed bars. Let X be index close, F be the relevant futures close, r be successive X changes. `sigma20(t)` is RMS of the 20 contiguous one-minute changes ending at t−1, finite and positive. `ER_W(t)=abs(X_t-X_(t-W))/sum(abs(r_(t-W+1:t)))`; zero denominator is UNKNOWN. Gaps invalidate the affected window. Trade direction must agree with the latest three-minute future change unless the family explicitly replaces that condition. No price-carry beyond the frozen adapter contract.
- Each new family first runs alone, then only the explicitly defined integration. SENSEX gets its own eligibility/result, never borrowed NIFTY OI or invented futures coverage. Minute prices are MINUTE_PROXY; quote evidence is separately declared. Missing input means UNKNOWN/UNAVAILABLE and a reported count, not zero evidence or an automatic pass.
- Ordinary/adverse/catastrophic, controller continuity, best-two-date sensitivity and all registered execution stresses apply. Every primary cell must have a stage/activation record and identity signature before money. With fewer than ten distinct changed episodes, label support insufficient for a robust improvement claim; do not exclude the result or lower the floor. All current history is development, including 2026.

## EN314 Persistent trend level rather than a new impulse

**Question.** Is L missing sustained, economically useful trends because it waits for a fresh CUSUM event after trend evidence already exists?

**Six cells:** ER window W ∈ {5,10,15} minutes × entry level a ∈ {0.45,0.60}.

**Mechanism.** Maintain an independent state machine, not L's CUSUM state. A direction d is eligible when ER_W≥a, sign(X_t−X_(t−W))=d and d(F_t−F_(t−3))>0. Require two successive eligible completed bars with the same d. Emit one event on confirmation. Remain in that trend episode until ER_W<a−0.15 for two bars, or the W-minute direction reverses; an episode cannot repeatedly emit because the previous order was refused. A reversal resets confirmation and does not emit until its own two observations. Trade at the confirmation time, never the beginning of the W-minute move.

**Controls.** L; standalone archived trend stream with 8% cap; a matched CUSUM-only plan source under the same controller/limit; fixed seeded random side at the same level-confirmation clocks; one-lot and native-size views. No new profit filter or add.

**Before money.** Count episodes, new clocks versus L, repeated suppressed events, resets, warmup gaps, intents and affordable contracts. Compare exact event IDs to the old EN241/243 trend streams: if a cell is identical, retain it as an alias/reference and do not call it a new discovery.

**Lesson if it loses.** A persistent state can be identified yet be too late to pay expiry-option costs. Distinguish no new opportunity clocks from new clocks with negative economics; do not respond by blindly lowering the level.

## EN315 Directional change at its confirmation time

**Question.** Can a price-distance event clock identify a new continuing move more usefully than the previous minute impulse or second-push clocks?

**Six cells:** reversal distance k ∈ {1,1.5,2} sigma20 × post-confirmation extension e ∈ {0,0.5} sigma20.

**Mechanism.** Initialize at the first eligible warm bar and update only observed running extremes. The initial direction is established by moving kσ from that initialization. In an up leg, a decline of kσ from the running high confirms a down directional change; reverse symmetrically from a running low. Freeze σ at the start of each leg so later volatility does not retrospectively move the old barrier. The earlier high/low is metadata, **not** an entry timestamp. For e=0, evaluate at confirmation. For e=0.5, require a further same-direction 0.5 frozen σ beyond the confirmation price within five minutes; otherwise expire the event. ER10≥0.45 and the common futures condition must hold at the actual decision. One decision per confirmed leg; no lookback entry at the ideal trough.

**Controls.** Same-clock random side; EN14/30 second-push and EN19 release relatives at their original identities; immediate confirmation e=0 is the matched timing control. Record a retrospective ideal-extremum diagnostic only if explicitly NON_CAUSAL and excluded from every selection table.

**Before money.** Prove on toy V/W paths that confirmation is later than the extreme and future perturbation cannot change previous decisions. Count confirmation-to-entry distances, duplicate/expired events and actual new clocks versus EN314/L.

**Lesson if it loses.** A confirmed reversal may consume most of the affordable option move before entry. The directional-change literature concerns event representation; it does not establish a profitable Indian expiry signal.

## EN316 Option response residual after the observed index move

**Question.** Does the option basket contain incremental information after removing the mechanical index response, rather than simply repeating the synthetic-forward/OI signals that failed before?

**Six cells:** residual horizon H ∈ {1,2,3} minutes × standardized residual hurdle z ∈ {1,2}.

**Mechanism.** At each eligible completed minute choose ATM and the one adjacent strike on each side, from current X and the actual chain. For each call and put fit a slope of its price changes on index changes using the previous ten completed aligned changes ending t−1, with at least eight valid changes and nonzero X variance. Compute each H-minute actual option change minus its fitted index response. Divide by that series' RMS one-minute residual from the past fit times sqrt(H); zero scale is UNKNOWN. Basket score is the median of (call standardized residual minus put standardized residual)/2 across at least three valid strike pairs. Positive predicts call direction; negative predicts put. Require abs(score)≥z on two successive observations, the same sign, and three-minute index direction agreement. Emit once per threshold episode; rearm only after abs(score)<0.5 for two bars.

After provisional direction selects the trade contract through L's picker, remove **that entire strike pair** and recompute. Require at least two other valid pairs and the same qualifying side, otherwise no signal. Positive price without eligible volume is not a usable observation. This is a price-response proxy, **not** identification of option buyers/sellers, IV/theta or causal informed order flow. Minute asynchronous-close limitations must accompany the result.

**Controls.** Raw call-minus-put change at the same clocks; underlying-only direction; fixed-seed random side; leave-traded-pair-out versus full basket; original EN75/83 and EN88 interpretations as historical references, not substitute fresh trials. Primary sign is fixed, not selected after seeing P&L.

**Before money.** Count complete pair coverage, residual fit validity, leave-out failures and genuinely distinct events. If the score algebraically collapses to the old parity/synthetic-forward function or aliases it, record that identity and stop its new financial claim.

**Lesson if it loses.** Non-index repricing can be stale/asynchronous noise or a common volatility response whose information does not pay spread/decay. A direction signal better than chance can still lose money.

## EN317 Confirmed regime reversal independent of a previous stop

**Question.** Can the system enter a new accepted opposite trend without simply reversing a stopped trade or fading every impulse?

**Six cells:** confirmation n ∈ {2,3} completed bars × adverse excursion k ∈ {1,2,3} frozen sigma20.

**Mechanism.** Establish a prior trend d0 only after three successive bars with ER10≥0.60 and matching ten-minute index and three-minute futures directions. Freeze σ when this prior trend is established and update its running X extreme. The reversal candidate starts when X retreats by at least kσ from that extreme and closes on the opposite side of a causal EMA10 of X (initialized from ten earlier closes). Confirm −d0 for n consecutive bars on that opposite side, with −d0(F_t−F_(t−3))>0 throughout confirmation. Emit once at the final confirmation, then clear the old trend and wait for a new established trend before rearming. Candidate expires after five minutes without confirmation. A held trade's stop, realized loss or future recovery is not an input.

**Controls.** Immediate opposite-side purchase at the first damage observation; continuation side at the same clocks; random side; EN31's stopped-book flip and EN244's unconditional fade are the failed relatives. Give this stream its own standalone account first, not the parent's scarce slots.

**Before money.** Count established trends, reversals, confirmations, lag, new clocks and overlap with EN315. Show both 2026 reversals and earlier years; do not define regime from the final close. If it is an exact event alias, report the alias.

**Lesson if it loses.** Evidence sufficient to recognize a reversal may arrive after its premium has repriced. That is a timing/cost limitation, not evidence that a blind opposite-side entry would solve it.

## EN318 Executable no-chase entry on received packets

**Question.** Does a fixed new event source actually admit useful orders on recorded quotes, and what is the latency/limit trade-off without pretending passive fills?

**Six cells:** assumed send-to-arrival delay ∈ {0.25,1,3} seconds × original-ask limit ∈ {1%,2%}.

Use **EN314 W=10, a=0.60**, fixed now regardless of its result. Form its decision from completed minutes; choose its contract and original ask from evidence available at decision. After assumed arrival, wait at most two seconds for a received packet; require exchange age≤2 seconds at receipt and valid ask depth. Walk the five actual ask levels inside the original cap, whole lots, size/reserve paid, single shared consumption. Unsupported timestamps/levels are UNAVAILABLE. No passive order is assumed to fill and no original cap is rebased at arrival. Exit through actually received bids with pending retries and the native safety intentions; no fictional after-close fill. The daily loss cap remains enforced if exits never fill.

**Controls.** Same events under the minute proxy, quote bid/ask timing with one-lot size, and the prior arrival-depth diagnostic as a historical mechanics reference. Never pair an absent L event with another date's quote packets. Minute and packet results are not pooled into one P&L.

**Before money.** Inventory existing authorized exports and actual event/contract coverage. No qualifying days means financial UNAVAILABLE, not a new export or a synthetic quote. One recorded expiry means descriptive execution lessons only. Record intended arrival, actual receipt, quote age, order price, depth, accepted quantity and never-fill counts.

**Lesson if it cannot run.** Specify exactly which received quote/contract/time fields are needed for the fixed source. A strategy's modeled one-minute sensitivity cannot justify a production claim of profitable one-second trading.

## EN319 Interactions between the two useful exit mechanisms

**Question.** Are EN304 and EN305 complementary, or do they bank the same rare winners and harm each other, especially with a paid addition?

**Eight cells:** parent ∈ {L_PROTECTED, EN313:0008} × exit ∈ {STALL4, HOLD2, FIRST_TRUE, BOTH_NOW}.

Use exact frozen EN304:0004 and EN305:0001 predicates. STALL4 banks all eligible open inventory; HOLD2 applies the incremental future-proceeds test. FIRST_TRUE takes whichever qualifying intent is first. BOTH_NOW requires both predicates true on the same completed decision bar; it never retains a stale true signal from an earlier bar. Their original arming/age/quote-validity rules remain distinct. Hard/structural exits and already pending terminal orders win all ties. No entry, cap, add trigger, original R0 or lease is reset. Incremental proceeds use actual open tranches and remaining sale fees; entry fees are sunk. Do not extend the native hard flat time.

**Controls.** Native exit for each protected parent; the exact old EN304/305 rows under legacy control; fixed-time contrasts from round29; no-add versus paid-add exposure. Exact single-rule reproduction is mandatory before interaction scoring.

**Before money.** Count independent activation/changed campaigns, overlap, first-only versus both-true, one-lot cases and any conflict with pending adds/exits. If all gains are still the two published 2026 winners, say so prominently.

**Lesson if it loses.** Two useful exit rules can express the same information or cut a recovering tail. Do not assume their individual historical gains add together.

## EN320 Controller and concurrency separated factorially

**Question.** Was EN299's missed opportunity a capital-policy barrier, a capacity barrier, or both?

**Eight cells:** controller ∈ {LEGACY,PROTECTED} × concurrent campaigns ∈ {1,2} × quota ∈ {INHERITED_RELEASE_1430,FIXED_ALL_DAY}.

Use P21 plus L with **fixed ₹5,000 trend-stream quota**, the other ₹5,000 owned by P21 before release. Reuse corrected LEASE_V2 and EN299 ownership/depth mechanics, two campaigns per stream/day and maximum one active/pending per stream. In FIXED_ALL_DAY, no stream borrows the other's authorization at or after 14:30; confirmed cancellation can release a pending reservation, but sold premium does not replenish spent quota. INHERITED retains the exact old release. Aggregate cash/full-premium/fees/day cap always bind. Fixed deterministic order: exits, cancellations, P21, L, additions. No signal is changed.

**Controls.** All corresponding archived one/two-active legacy rows; P21 alone and L alone under each controller; fresh versus continuous paths. The protected and fixed-quota rows must not be compared only against an already-halted legacy account.

**Before money.** Count capacity-blocked opportunities, controller-zero days, quota refusals and 14:30 differences without financial totals. Inspect March 28 only after the freeze, as one member of the full cohort, not a specially rescued date.

**Lesson if it wins or loses.** Any extra earnings are capital access/interaction, not new forecasting skill. Show concentration, additional risk and whether 2026 still loses. This is the justified revisit of EN299; it is not another retained-signal TTL search.

## EN321 Dated whole-lot affordability and execution feasibility

**Question.** Which attractive normalized-contract conclusions survive actual contract sizing and costs on their historical dates?

**Four cells:** contract basis ∈ {NORMALIZED,DATED_VERIFIED} × initial premium/fee cap ∈ {₹2,500,₹5,000}.

Use L_PROTECTED, native exits, no adds. NORMALIZED preserves the exact research lot/fee convention. DATED_VERIFIED requires independently sourced dated contract master/expiry/lot/tick and applicable fee specification; bind every source and effective date. Buy only actual whole lots, with the same original 1% price cap, reserve, own cash and bar participation assumption. No fractional lot, guessed historical lot schedule or replacement contract merely to retain the favorable old trade. Missing verified metadata makes that session's DATED result UNAVAILABLE, not zero and not an extrapolated profitable fill. Report full and common-coverage cohorts separately; never select dates by outcome.

**Controls.** Exact `REF29:PROT2500` / `PROT5000` normalized references, fixed-one-lot feasibility view and a parity check of signal clocks before size differences. Data acquisition is outside this proposal; inventory available evidence first and use the designated skill if later authorized.

**Before money.** Give date/strike/expiry metadata coverage, real affordable lot counts, normalized-only trades and sessions where reserve or tick rules change admission. Finite normalization differences must be disclosed before discussing larger wallet returns.

**Lesson if unavailable.** Precisely separate a signal study from historically deployable earning power. This family can invalidate inflated size interpretations without finding a new entry edge.

## EN322 New source as a protected auxiliary stream

**Question.** Does a new causal source add valuable independent opportunities, rather than merely steal L's existing winners or multiply its risk?

**Eight cells:** fixed auxiliary source ∈ {LEVEL10_060, DC15_050, RESIDUAL2_Z2, REVERSAL2_K2} × auxiliary exit ∈ {NATIVE,STALL4}.

These refer to exact cells frozen above: EN314 W10/a0.60; EN315 k1.5/e0.5; EN316 H2/z2; EN317 n2/k2. Do not replace them with within-family winners after scoring. L retains its original source/exit/no-add logic, own two campaign slots/day and priority. One additional auxiliary campaign can be active, maximum two total; auxiliary maximum two/day with ₹2,500 non-recyclable quota. Protect at least ₹2,500 **unspent** day authorization for a not-yet-admitted L campaign when calculating an auxiliary order. The remainder, own cash and actual controller budget may reduce auxiliary allowance to zero. Log this reservation explicitly; it is not free capital or a guaranteed future L fill. No quota release at 14:30 in these new rows.

**Controls.** Each frozen auxiliary alone, L alone, a shared-one-campaign integration, and the same reserve policy with the auxiliary disabled. Every arm uses the same PROTECTED controller; add LEGACY as a separate sensitivity. Report L campaigns changed/displaced, including those lost to cash even with reserved slots.

**Before money.** Count new source clocks, overlap, L reservation blockage, concurrent depth conflicts and funded opportunity eligibility. A source alias or unavailable residual basket stays labelled rather than replaced by another source.

**Lesson if it loses.** A standalone positive source need not diversify a real account. Distinguish negative auxiliary expectation from harmful resource allocation.

## EN323 Fixed state-dependent continuation/reversal composition

**Question.** Can a small explicit state machine use different causal entry mechanisms, without an overfit strategy picker or hindsight regime label?

**Eight cells:** deployment mode ∈ {REPLACE_L,AUXILIARY_TO_L} × cost gate C ∈ {OFF,ON} × exit ∈ {NATIVE,FIRST_TRUE_319}.

Fix the source parameters now: continuation=EN314 W10/a0.60 and reversal=EN317 n2/k2. On an established continuation episode emit the EN314 decision; after its confirmed opposite-regime event, reversal has priority at that confirmation. If both emit on the same bar with contradictory sides, trade neither; if they agree, emit one event. No result-trained picker, daily realized-P&L switch, weekly reset or reused uncertain impulse. New-source episode state is independent of L. C is exactly EN287:0004 applied at the new decision. FIRST_TRUE is the frozen EN319 definition, regardless of that family's score.

REPLACE_L is a standalone new-source book under PROTECTED, cap ₹2,500, no adds. AUXILIARY_TO_L uses EN322's fixed quota/priority/reservation rules, and the exit choice affects auxiliary inventory only. L remains an unchanged comparator and its own stream in the integration. Never claim REPLACE qualifies simply because its in-sample total is larger.

**Controls.** Continuation-only and reversal-only components, same state machine with its state labels deterministically permuted by whole expiry for a diagnostic, L and native E03.2/P21 at their actual envelopes. Comparison of composition to the sum of two independent wallets is descriptive only.

**Before money.** Prove on synthetic continuation, chop and reversal paths that state transitions are causal, no terminal day label is used, and conflicting events do not double-submit. Count real state transitions, overlaps, rule aliases and missing input. No extra component may be selected from EN314–322 results.

**Lesson if it loses.** Flexibility must earn its cost out of sample. A more complicated controller with too few independent transitions is not smarter merely because it contains more rules.

## Work order and stopping rules

First reproduce round29 all-off and references; inventory packets and dated masters for EN318/321 before attempting their financial branches. Implement the new sources EN314–317 and count-only alias/activation checks. In parallel only in the ordinary implementation sense, not by spawning agents without authorization, prepare the small exact-exit factorial EN319 and the controller factorial EN320. Freeze the complete registry, then score supported scopes once. EN322/323 use the fixed components above, not whichever ones won the score.

If a family aliases an old source, cannot activate, lacks evidence or has too little support, publish that result and its precise reason. Do not use the spare apparent capacity to insert an unregistered after-the-fact strategy. Success for this round can be a demonstrated new entry edge **or** a decisive explanation of an opportunity/execution/capital limit; inventing positive returns is never success.
