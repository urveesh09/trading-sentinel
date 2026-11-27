# Fifteen families, EN446–EN460

Every family addresses a specific failure. Variants are alternative hypotheses, not an instruction to combine the best-looking retrospective pieces. Primary counts exclude fixed controls, execution stresses and verification replays. There are **88 primary variants**: fourteen families of six and EN456 of four. No automatic cross-product across families is authorized by this proposal.

## Common contracts and notation

Use actual dated option instruments and recorded trades/quotes. Keep exact B and L as independent controls. `C` is the known one-lot round-trip fee plus spread estimate at decision, frozen for that attempt. ATR20 uses only the preceding twenty completed index bars. `u` denotes a lagged twenty-minute RMS index move, in index points. Compute from consecutive minutes; missing bars do not become zero moves. Session and exchange time is Asia/Kolkata.

For candle research, decisions use completed bars; orders arrive later and consume only evidence available at arrival. Base entry limit is 1% above the decision ask, valid for two later minute arrivals; no-fill remains no-fill. Base expression is one ITM1 lot, target 6C, episode-damage stop and twenty-minute hold, matching the explicit EN436 policy; using it does not imply it is profitable. No additions. Full premium plus worst-case permitted fees is reserved inside the current allowance. Risk-reduction sales remain active during entry halts.

Unless a family explicitly changes them, entry clocks are 13:00–14:45 and the research hard-flat decision is 15:14. A hard-flat decision does not invent a bid or a sale. Every change of clock, exit policy, quantity and tariff must be an explicit field, not an inherited hidden default. Longer clock experiments in EN459 have a separate research mandate. Directions select a bought call or bought put; no short sale or futures position is permitted.

The implementation first binds the exact central-profile IDs and settings from round 40 and archives them. Do not reconstruct a central policy from prose when the committed source disagrees. If a spec ambiguity exists, resolve and record it before a money-bearing run.

### EN446 — Repair the comparison and measure the admission bottleneck (6)

**Question:** did the model fail the economic test, or did a sparse source fail a short calibration schedule?

**Variants:** the archived EN439:0003 full-feature direct model and EN444:0004 shared-history model, each with **10 / 20 / 30 prior calibration expiries**. Use expanding earlier fit history, at least thirty fit dates; keep the existing ten funded campaigns and five funded-date requirements initially. No calibration date may enter the fit. Window length is the experiment, not a post-score threshold relaxation.

**Mandatory repair for every lane:** construct the time/contract baseline with its own positive-versus-cash rule. Candidate selection may compare its predicted value with that baseline prediction. Baseline trades do not need to beat themselves. Add tests with positive predictions, all-negative predictions, asymmetric fill arms, ties and a baseline that actually outperforms a candidate. Emit a vector of gate reasons rather than one ECONOMIC_CALIBRATION label.

Also replay the exact old ten-date candidate as a frozen defect-isolation control. Candidate selection, calibration offsets and old fitted coefficients stay unchanged in that control; only its baseline is corrected. Keep the old all-cash baseline for attribution, clearly labeled defective comparator.

**Controls:** cash; corrected time-only sequential book; complete old candidate and gate; gross-versus-net rankings. Measure independent funded dates and effective date weights, not row count. Longer schedules must report lost recentness and first eligible date. No test-year profit can select the schedule.

**Learning/stop:** classify every window as unsupported, predicted-negative, selected-but-negative, positive-but-sparse, or economically admitted. This family can repair a claim or reveal a viable test schedule; it cannot announce a new alpha merely by permitting more trades. If longer calibration does not support paid decisions, stop extending that same model.

### EN447 — Separate missed entries, wrong sides and bad exits (6 diagnostics)

**Question:** which part of the opportunity remains attainable under the actual mandate, cash and costs?

**Variants:** three sources—complete B clocks, central ACTIVE clocks, central EN437 clocks—under **fixed original entries with hindsight-best legal exit / fixed clocks with hindsight-best legal side and exit**. An exit search may only sell at actual later modeled executable prices within the declared stop/hold/hard-flat contract; it cannot sell at the candle high or ignore an earlier mandatory stop. Record the alternative unconstrained-exit bound separately if useful.

Match funded eligibility, dated contracts, volume, order arrival, fees and ₹10,000 ceiling. Preserve failed order attempts. Run the true sequential wallet, not a sum of overlapping perfect trades. A separate explicitly labeled full-clock hindsight map may describe missed opportunity but is not a seventh strategy or a predictive feature.

**Controls:** actual policy, same source with random side and fixed exits, no-fee attribution, full common-entry population. Split missed opportunities into outside mandate, unavailable instrument, unaffordable premium, price-limit nonfill, wrong direction, premature exit, later reversal and capital/slot displacement.

**Learning/stop:** if even the source's optimistic legal-exit bound is weak, exit tinkering cannot rescue that source. If the exit bound is large but depends on unknown future paths, it motivates a held-state forecast, not a free profit claim. Oracle output never enters model features, tuning data presented as fresh, or successor rankings.

### EN448 — Ordered paths instead of aggregate momentum (6)

**Question:** do identical net returns hide different sequences—persistent repricing versus oscillation—that have different paid follow-through?

**Variants:** history **6 / 12 / 24 minutes**, each with **ordered path features / the same features with temporal order removed**. Use the dense three-minute clocks and the central event clocks as named populations, not separate optimized variants. History excludes future trigger tails. One shallow, fixed-capacity classifier estimates a positive after-cost campaign; conditional gain/loss estimates turn that into rupee value. Bind its fixed settings in PROTOCOL41.

Ordered features: lag-normalized returns in four chronological blocks, cumulative signed displacement, total variation, distance from running high/low, age of most recent known extremum, and the last completed change of direction. At most sixteen features. Order-removed control retains the same return distribution, sum and variation but removes block order. No retrospective zigzag pivots.

**Controls:** archived EN439 aggregates, new linear model on the identical features, permuted order within earlier fit-date blocks, and time/contract baseline. Use the same exit and one-lot price limits everywhere. Match the same starting dates so a longer warm-up does not appear to improve profit by deleting difficult days.

**Learning/stop:** the ordered representation must improve earlier-only ranked net value and funded net under both fills over the order-removed and linear controls. Otherwise stop claiming the market needs a more elaborate sequence model on these candles. A higher direction score alone does not pass.

### EN449 — Acceptance versus rejection of a traded-value level (6)

**Question:** can a causal transition distinguish an accepted move from a failed excursion better than buying a generic burst or fading every breakout?

**Variants:** **follow acceptance / buy rejection**, with episode expiry **5 / 10 / 20 minutes**. Anchor is a futures volume-weighted typical-price proxy computed from completed session bars; zero/missing volume is unavailable. Freeze the anchor, ATR and direction at the first completed close more than one ATR from it. Do not use the index's nonexistent traded volume.

Acceptance requires two subsequent completed closes beyond that frozen boundary; follow that side. Rejection requires a subsequent close back inside the frozen boundary and an opposite signed return on that bar; buy the opposite option. Only the first qualifying action per episode is eligible, then the state resets at expiry or a fresh excursion. The two hypotheses use the same excursion population and frozen anchor. Neither can retrospectively select which transition eventually paid.

**Controls:** immediate first excursion, old second-push EN14/30 definitions, old VWAP-fade EN45 where inputs match, reversed side and clock-matched random events. Base ITM management and full costs are identical.

**Learning/stop:** report whether a transition predicts a larger remaining move or merely enters later at a worse premium. If both acceptance and rejection lose after costs, do not combine them into a supposed all-regime trader. This is a bounded revisit with new state and matched controls, not a claim that a failed VWAP rule is now proven.

### EN450 — Forecast direction capture and premium erosion separately (6)

**Question:** is an otherwise correct directional entry defeated by time-value loss or by paying for an option demand shock?

**Variants:** forecasts at **10 / 20 / 40 minutes**, using **index-move component only / index plus residual-premium component**. At each decision bind a fixed observed ATM or ITM1 contract; primary is ITM1, ATM is a fixed control. Estimate local sensitivity from past data only. Decompose observed changes into lagged sensitivity times signed index change and the remaining premium change. This is a statistical decomposition, not proof that the residual is volatility or dealer inventory.

Train the two components on earlier dates and combine their predicted rupee gain minus actual known costs. The residual head uses prior same-contract residual changes, time to flat, intrinsic/time-value fraction and contemporaneous cross-strike residual median. Maximum twelve total inputs. No future implied volatility or theoretical option price becomes a fill.

**Controls:** total-net model on exactly the same inputs, residual head set to its earlier mean, exact EN438 residual-recovery policy, constant/time-contract model. The forty-minute horizon is truncated by the known flat boundary with an explicit clock feature; missing tails are not valid truncations.

**Learning/stop:** isolate whether a more accurate decomposition changes paid rankings. Old OI direction evidence and the old EN69 decomposition do not prove a profitable residual forecast. If the new head adds no economic value over the identical-input net model, retire this decomposition as a selector.

### EN451 — Fresh underlying move versus executable option quote (6; quote data only)

**Question:** does genuine underlying-to-option repricing lag leave a buyable edge, rather than a stale last-trade illusion?

**Variants:** maximum received quote age **1 / 2 / 5 seconds** × predicted repricing cushion **1C / 2C**. From a frozen fresh option mid and lagged sensitivity, update fair-value change using subsequent received futures/index innovations. Buy only when that estimated change exceeds the current executable ask adjustment plus the full declared round-trip cushion. This estimate is a feature; actual later depth determines the fill.

Quotes must have exchange and receipt timestamps, bid/ask sizes and the dated instrument. Requests travel through a modeled measured latency; the quote that generated the decision cannot fill an order before arrival. If the underlying or option observation is stale, omit the decision with a reason. Do not carry forward a stale ask and present it as an arbitrage.

**Controls:** freshest-mid/no-lag rule, price-change-only rule, deliberately delayed underlying, last-trade proxy, synthetic candle reproduction on the same dates. The last two are diagnostics, not eligible execution evidence. Freeze a simple exit: close when gap falls below zero or after sixty seconds, always with later quotes; full premium reserve remains mandatory.

**Learning/stop:** first measure lifetime, attainable depth and after-fee gap; only replay a book if those are meaningful. A one-day packet result is inconclusive. This family is motivated by execution-timing research [S1], not a permission to assert retail latency can capture an institutional edge.

### EN452 — Executed pressure and replenishment, not static imbalance (6; quote data only)

**Question:** did earlier order-book studies fail because displayed imbalance is different from traded pressure and replenishment?

**Variants:** completed observation window **5 / 15 / 30 seconds** × **depletion-follow / absorption-fade**. A depletion event requires same-side best-quote price progress and a fall in displayed opposing quantity not immediately replenished. Absorption requires observed same-direction executed flow with little price progress and replenishment. Freeze exact progress/quantity thresholds using earlier-date quantiles only, before scoring.

Use actual trade events with independently justified aggressor classification when available. A fall in displayed quantity alone may be a cancellation: it cannot be labeled an aggressive trade. If only snapshot depth is present, the absorption lane is DATA_BLOCKED and the other lane is labeled a depletion proxy. Never invent exchange queue positions or confirmed paper fills.

**Controls:** old EN41 static imbalance, EN42 pressure-without-movement, price progress alone, within-date timestamp-shifted flow, receipt-age mask. Express all directions as bought options; use an independently frozen sixty-second exit and a 1% marketable price cap with later depth.

**Learning/stop:** require incremental net over the price-only rule, not correlation with the contemporaneous move. One-second quote snapshots may still be too coarse. Report that as a resolution limit rather than claiming no order-flow information exists anywhere.

### EN453 — Nonlinear payoff classifier with explicit gain/loss economics (6)

**Question:** did linear average-payoff models miss conditional regions, or is there no usable information in the available state?

**Variants:** **regularized hurdle model / shallow nonlinear hurdle model** × **old aggregate features / EN448 ordered features / ordered plus EN450 premium state**. Model `P(net > 0)`, conditional positive net and conditional negative net, then combine them into expected rupees. No-fill is its own zero-reward event; unresolved full loss is a loss, not a missing row.

Regularized hurdle uses ridge-logit plus two shrunk ridge magnitude heads. Nonlinear hurdle uses at most four leaves per tree, fifty boosting iterations, fixed seed, date weighting and no hyperparameter search. Each fitted region must have observations from at least ten independent earlier dates; fall back to the earlier mean otherwise. Its model setting is fixed before money, and leaf support is checked independently.

**Controls:** EN439 direct/conditional-class models on the same labels and dates; direction-only classifier; constant gain/loss heads; shuffled date-block outcomes. Use the same action source and default exit. Report calibration, predicted versus actual gain/loss sizes and sequential net—not just Brier score or hit rate.

**Learning/stop:** if neither structured nor nonlinear heads produce profitable top-ranked actions under both fills in earlier-only evaluation, stop building selectors on this feature set. Larger neural networks are not the automatic next experiment. Academic end-to-end results use much larger, different datasets [S3].

### EN454 — Choose the trade object jointly (6)

**Question:** did separate side selection, contract selection and exit labels evaluate the wrong expression of a valid forecast?

**Variants:** three menus—**ITM1/20-minute fixed; ATM or ITM1 at 10/20 minutes; original OTM, ATM, ITM1 or ITM2 at 10/20/40 minutes**—× **expected net / expected net minus 0.25 times expected worst-quintile loss**. One action per decision: side, observed contract, exact exit policy and one lot, all chosen together.

Bind the EN453 regularized ordered-feature model as the primary value estimator; alternative winners cannot be silently substituted. Full labels for every affordable candidate action must use the same entry arrival and legal capacity. The larger menu does not get to skip hard-to-price contracts after viewing outcomes. Gains from menu size are adjusted for the added comparisons.

**Controls:** side-then-fixed-contract-then-horizon pipeline, exact EN440 deterministic route, minimum-friction expression, fixed each menu member, same total risk exposure. Keep the old half-premium convex exit as a separate named reference; do not treat it as another retrospectively selected menu item.

**Learning/stop:** a joint selector must beat both the fixed expression and the sequential selector on earlier-only economics and the final continuous wallet. More fundable contracts or a larger menu is not success by itself.

### EN455 — Price the option to wait before entering (6)

**Question:** should the system enter now, cancel, or spend a bounded period obtaining information before committing cash?

**Variants:** maximum observation wait **3 / 6 / 12 minutes** × **price-improvement-only / information-value waiting**. Start from the same ACTIVE trigger and freeze its episode, maximum order price and expiry. In price-only waiting, observe later arrivals at or below the original 1% limit; there is no upward repricing or retry after expiry.

Information-value waiting uses an earlier-trained one-step value comparison: enter now at expected net, remain in cash for the next completed minute, or cancel at zero. Training waiting outcomes can reference future realized labels, but a live decision only evaluates the current state with the frozen earlier fit. Maximum wait is enforced even if the model keeps asking to wait. Do not use the realized best later entry as a decision rule.

**Controls:** immediate entry, existing no-chase order with the same lifetime, old EN276 refused-entry retry, random delay with identical counts. Include opportunity cost of missed B and price runaways. A longer-valid order and a genuinely information-driven wait are different claims.

**Learning/stop:** require positive paid difference after cancellations, new fees and missed winners. If the improvement is explained entirely by paying a lower price on falling options, treat it as adverse selection, not patience alpha.

### EN456 — Optimize the whole campaign rather than a forecast metric (4)

**Question:** can a small auditable policy learn the linked entry/exit/turnover decision better than independently optimized labels?

**Variants:** **static rule list / two-state rule list** × **zero / one additional C turnover penalty** in the fitting objective. Both still pay all actual costs in every replay. Additional penalty is a regularizer, never a replacement fee model.

Limit the class to at most three entry clauses and two exit clauses using the frozen ordered-path score, premium-erosion score, time to flat and held executable net. Candidate clause thresholds come only from fit-date quartiles. Two states are uncommitted/owned; no pyramiding, reversal, invented half-lot or short position. Optimize date-weighted net minus 0.25 times mean worst-quintile daily loss; never optimize raw win rate. Persist complete policy-search multiplicity and tie-break toward fewer orders.

**Controls:** separate entry model plus fixed exit, same policy class fitted to gross returns, cash, exact B, and a shuffled-outcome complete policy search. Use nested chronology to select the rule list; outer dates are never searched. Enforce support before action clauses.

**Learning/stop:** an advantage must survive real turnover and complete-wallet accounting, not just the training objective. Four variants are deliberately sufficient: if this small policy cannot be identified from available independent dates, a large RL agent is unsupported, not the next justified escalation.

### EN457 — Continuation value on states the source can reach (6)

**Question:** can held-state knowledge transfer without learning from positions the policy never actually owns?

**Variants:** training **dense held-state pool / capped source-importance weights / iteratively collected earlier-policy states** × review interval **2 / 5 minutes**. Use the actual EN448 or fixed central source bound before freeze; the first implementation must choose one, not whichever later wins. Pair every held state with the immediate executable sale and the next-review executable sale under mandatory safety stops.

One independent campaign contributes at most unit total weight across all its review states. Importance weights are fit from earlier source/dense state membership only, capped at five; disclose overlap and effective independent dates. Iterative collection is confined to earlier fit folds, with at most one update. No test-state retraining.

**Controls:** EN441 estimators, unconditional wait, existing fixed exit, exact B continuation only where source states and exits actually match. Entry fees are sunk at review and must not be charged twice; later sale costs still count. A model may not waive missing bids or a hard stop.

**Learning/stop:** show whether losers are cut sooner while large winners remain. If only a handful of held campaigns support the overlay, mark it inconclusive and stop producing six cosmetic exit curves. Compare tail retention and loss reduction separately.

### EN458 — Economies of order size versus exposure (6)

**Question:** can shared fixed order charges make an otherwise small but genuine gross edge tradable, without pretending size creates information?

**Variants:** initial batch **1 / 2 / 3 lots** × **positive conditional mean / positive conservative calibrated lower estimate**. Entry and final sale are one order each where actual capacity permits; partial exits incur their own fee reservations. No later adds. Full premium plus all permitted sale charges must fit the actual allowance and free cash.

Use the same bound EN453 regularized model, trained to gross price gain and stochastic fill risk; convert each quantity to net with its exact order costs and capacity. The conservative estimate is a predeclared tenth percentile of whole-date refits on earlier dates, labeled descriptive unless interval coverage is independently established. A negative or unsupported estimate buys zero.

**Controls:** identical quantities on B, fixed one-lot economics, price gain per lot before/after costs, quantity-matched randomized entry. Separate fee amortization from larger capital exposure, missed unaffordable lots and dependence on the best one/two/five dates.

**Learning/stop:** only claim fee efficiency if after-cost gain per unit exposure improves, not merely total rupees. If quantity two cannot fit, report refusal; do not substitute a cheaper strike and call it the same size experiment. The ₹10,000 ceiling never becomes a sizing target.

### EN459 — Test the session and horizon boundary explicitly (6)

**Question:** are the useful opportunities outside the inherited afternoon policy window, or does a broader mandate just add churn?

**Variants:** entry windows **09:30–11:30 / 11:30–13:00 / 13:00–15:05** × hold ceiling **20 / 40 minutes**. New research mandate has a latest flat decision of **15:24**, only on dates whose dated exchange/contract evidence permits the required later sales. Exact B remains 15:14. Add a matched 15:14 control to isolate the added clock interval; aliases that never reach it are reported as aliases.

Use the EN448 central ordered representation with fixed settings and the same economic gates, not a hindsight-selected best entry model. Warm-up is required before any morning signal. Source generation must actually permit the new clocks; an inherited 13:00 guard cannot silently zero the morning panel. Uncovered morning/year/index cells remain UNAVAILABLE. The old 151-date morning panel through 2025 is not evidence about NIFTY 2026 or SENSEX mornings.

**Controls:** exact EN425/426 clock tests where compatible, same signals under the original window, same-clocks fixed-ITM policy, clock-matched random events. Later management always uses actual bids/volume and exchange-specific deadlines; no assumed auction execution or automatic settlement profit.

**Learning/stop:** attribute opportunity added by earlier decisions, longer holding and later liquidation separately. Do not use a late-only winner to justify risking the wallet all afternoon. This is an offline mandate experiment, not authorization to change Production hours.

### EN460 — A successor challenge with separate modules and one real wallet (6)

**Question:** can a validated new source add positive, affordable opportunities without displacing B's valuable campaigns or disguising exposure as intelligence?

**Variants:** maximum active campaigns **1 / 2** × **B-first / incremental-net ranking / fixed reserved sub-budget**. The reserved lane sets aside ₹5,000 full-loss headroom for B; it is a reservation within the same ₹10,000 ceiling, never an extra wallet. Same-minute rank ties use a frozen source order. Incremental rank charges the source for displaced orders and its expected cost/risk contribution, not merely its standalone return.

At most two auxiliary policies may reach this stage, nominated by a fixed earlier-only procedure from qualifying source families. Run whole-family nested selection inside the fit/calibration dates; do not select a 2026 winner using its 2026 table. If no auxiliary has economic support, the result is an explicitly documented fallback, not an integrated-successor test.

**Controls:** exact B, B under identical new mechanics, each auxiliary alone, virtual independent budgets reconciled to shared cash, EN445 fallback. Mechanical fixtures must include genuine simultaneous intents and conflicting reservations even if the historical sample has none. Mark historical noncompetition as untested opportunity cost.

**Learning/stop:** final money must come from independently useful new dates or improved risk-adjusted campaigns, with every displaced B winner/loss, extra fee and floor halt counted. Broad successor status requires the criteria in PROTOCOL41 and subsequent fresh evidence. A narrower positive standalone module can deserve a prospective test without claiming to replace all of B. No mandatory successor is selected if all six fail.
