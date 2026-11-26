# Thirty expiry families: EN381–EN410

All values below are pre-score research choices, not claimed optimal settings. The machine-readable grid is grid37.json. Policy contexts, controls and stress arms are additional to its finite cells. CONTRACT37 supplies the clocks, whole-lot costs, labels, safety, original contract picker and capital rules.

**Do not begin by testing all combinations of all good-looking past rules.** First establish source economics, then conditional decisions, then capital and integration. A family is allowed to answer “this mechanism does not add information.” It must not answer that by merely reproducing an unchanged book or silently never running.

## EN381 Multi-scale trend origin — six variations

**Question:** Can the system enter sustained moves before B's later signal, rather than buy one-minute noise? This extends the useful trend lesson; it does not assert that moving averages are a novel market discovery.

**Rules/grid:** slow window 20/40 minutes × hold 12/20/30 minutes. At the first threshold crossing require the 5-minute and slow displacement to have the same sign, absolute z5>=0.75, absolute zSlow>=0.50 and ERSlow>=0.35. Buy the long option in that direction. The horizon policy is explicit H_SAFE37; BASE_LEASE37 is the secondary context. Do not require B to have already signalled.

**Controls:** B; same events under H8 safety; opposite side and date-seeded random side; fast-only and slow-only sources with the same economic sizing. Report how much lead time exists relative to B and whether earlier entries actually improve executable price.

**Gate/lesson:** M warm-up must cover the slow window without filling gaps. Kill the source if neither hold policy pays at the 2,500 cap under both fills, except a positive-gross/fee-dominated source may proceed explicitly to EN407. Attribute gains to newly captured dates versus earlier versions of existing B winners. This is the first priority because it directly tests a broader opportunity source on available evidence.

## EN382 Sequential directional change — four variations

**Question:** Is a persistent change in the index's increment distribution more useful than EN371's one-shock classifier?

**Rules/grid:** reset session statistics at the first valid 13:00 observation. Maintain U=max(0,U+deltaX/s20-0.25) and D=max(0,D-deltaX/s20-0.25), using lagged s20. Threshold 3/5 × hold 12/24 minutes. First crossing chooses direction; if both qualify use the larger statistic, ties abstain. Rearm only under the common episode reset. A crossing is an observation, not proof of a new cause.

**Controls:** EN381 on the same calendar; ordinary momentum with matched event count; delayed crossing; reversed and shuffled increment signs by whole date. Record false change alarms and detection lag.

**Gate/lesson:** if the apparent benefit is only a delayed duplicate of B, identify that alias and stop. Compare causal sequential detection with an offline segmentation as a diagnostic upper bound only; never trade the retrospective segments. Primary research on online change detection supports the algorithmic distinction, not profitability.

## EN383 Expansion with persistence — four variations

**Question:** Does growing physical movement create an opportunity only when price is also progressing in one direction?

**Rules/grid:** RV ratio `(sum(deltaX^2,last5)/5)/(sum(deltaX^2,last30)/30)` crossing 1.25/1.75 × hold 12/24. Require ER10>=0.50 and abs(z10)>=1; direction is sign(deltaX10). All RV observations are already received. No inference about dealer gamma follows from this ratio.

**Controls:** variance-only with random side; direction-only; unconditional entries matched by time and reserve. Report both future displacement and option net; a good variance forecast with losing long options does not pass.

**Gate/lesson:** requires 30-minute index history, not option depth. Reject if expansion merely identifies an option repricing that has already occurred, or the entry price consumes the entire later move. This revisits volatility with a specified physical process and longer economics, not EN62's generic “mispricing.”

## EN384 Distributed accumulation — four variations

**Question:** Are many aligned small changes different from the large one-bar bursts that repeatedly faded?

**Rules/grid:** over the last 20 minutes require ER20>=0.45, abs(z20)>=1, and sign(deltaX5)=sign(deltaX20). The largest absolute increment may be at most 25%/40% of total absolute increments. Hold 12/24 minutes. Trigger the first transition into that state; do not repeatedly buy a trend every minute.

**Controls:** identical trend/displacement thresholds without concentration restriction; burst-dominated complement; B/L. Preserve all omitted winners.

**Gate/lesson:** no volume source is needed. The family succeeds only if distributed progress adds incremental after-cost information, not because it reduces trade count arbitrarily. Report positive drift, retracement severity and option time-value cost separately. It directly contrasts the past impulse failures with a different path shape.

## EN385 Failed break then durable reclaim — four variations

**Question:** Can the whole break→rejection→reclaim sequence distinguish a real second attempt from the losing EN14/EN30 second-push setups?

**Rules/grid:** freeze the preceding 30-minute high/low at the initial break. A break must fail back inside within three observed minutes. Within the next five minutes it must reclaim that same frozen boundary by 0.25/0.50 s20 and remain outside for 2/3 completed closes. Buy in the original break direction; H20_SAFE37. Expire the episode if no reclaim arrives; never move the level forward to manufacture acceptance.

**Controls:** first break on precisely those episodes; the earlier second-push implementation where portable; reclaim without rejection; matched random side.

**Gate/lesson:** this is a deliberate, falsifiable reopening of a previously failed concept. If its episodes and actions equal an old family, classify DUPLICATE and do not spend another score. Report winner opportunity cost of waiting. No further confirmation threshold is allowed after the frozen four cells fail.

## EN386 Liquidation exhaustion reversal — four variations

**Question:** Do rare joint price/participation shocks reverse in a monetizable way, even though broad impulse fading lost heavily?

**Rules/grid:** one-minute abs(deltaX)/s20>=2/3 and futures volume>=2 times its lagged same-time baseline. Then 2/3 observed minutes fail to make a new shock-direction extreme, and price retraces at least half the shock. Enter the opposite long right only if the last one-minute future change agrees with the reversal, within five minutes of the shock. H20_SAFE37.

**Controls:** shock continuation; the broad EN244 fade logic if comparable; no-volume and no-failed-extreme controls; time-matched random side. Call this an observed shock, not a proven forced liquidation.

**Gate/lesson:** volume semantics must be verified first. A reversal that appears only in last-trade candles but cannot pay executable spread/fees is a fail. Quantify damage from catching a falling knife and lost rebound trades caused by waiting.

## EN387 Opposite-push failure in a trend — four variations

**Question:** Does a failed opposing move provide new entry information, rather than merely delay a good first entry?

**Rules/grid:** establish a causal 30-minute trend with ER30>=0.50 and abs(z30)>=1. Freeze its observed 15-minute extreme and range. Observe a retracement of at least 25%/50% of that range, never more than 75%, followed by a 0.25/0.50 s20 reclaim from the retracement's observed extreme. Futures' current 3-minute change must agree. H20_SAFE37; one attempt for the entire sequence.

**Controls:** immediate original trend entry at the same episode origin; generic waiting by the same elapsed minutes; unconditioned pullback. Report whether the extra sequence predicts future payoff or just obtains a cheaper price on doomed trades.

**Gate/lesson:** frozen levels and event order are mandatory. If the source repeats EN14's missed-winner result, stop; do not label waiting inherently smart.

## EN388 Range acceptance state machine — four variations

**Question:** Can the system monetize a transition out of a range without paying repeatedly for every intrarange fluctuation?

**Rules/grid:** freeze a 20/40-minute observed high/low when price first closes outside by 0.25 s20. Require 2/3 consecutive closes outside that fixed boundary. H20_SAFE37. Returning inside before acceptance invalidates the episode. The system does not buy options merely because the market is sideways.

**Controls:** first outside close; midpoint reversion (a deliberately strong negative comparator after EN117); B; matched-count random entries.

**Gate/lesson:** report the cost of delayed acceptance, not just avoided stops. If range trading still cannot cover fees, the correct action in that state is cash, not unapproved option selling. This distinguishes range transition from promising profit inside every range.

## EN389 Participation-adjusted futures move — four variations

**Question:** Does sustained futures progress during abnormal participation differ from the raw-volume gates that failed in EN24/84?

**Rules/grid:** three-minute futures volume 1.5/2.5 times its earlier-date time baseline; futures displacement>=1/2 lagged futures-noise units; futures ER3>=0.50; index's three-minute direction agrees. Direction is the future's signed displacement. H20_SAFE37.

**Controls:** price-only, volume-only with a direction matched from the price control, and whole-date volume permutation; B. Record current price impact versus later returns.

**Gate/lesson:** require actual futures volume units and rollover identity; SENSEX may remain unavailable. If all apparent information is contemporaneous, do not treat causal price impact as a forecast. No OI-based claim of short covering or informed buying is allowed.

## EN390 Asymmetric realized path — four variations

**Question:** Does the imbalance of up/down realized variation, together with progress, identify a different continuation path than ER alone?

**Rules/grid:** window 10/20 minutes; choose the side contributing at least 65%/80% of sum(deltaX^2). Require direction-adjusted displacement>=0.75 s20*sqrt(window) and ER>=0.35. H20_SAFE37. This does not infer direction from unsigned volatility.

**Controls:** ER/displacement alone; equal-magnitude shuffled increment signs; current short-shock state model on its actual eligible domain.

**Gate/lesson:** declare exact aliases before money. If the same trades arise as EN381/384, the family teaches redundancy and is not an independent confirming lead. Report whether the remaining path asymmetry improves the conditional downside as well as mean.

## EN391 Marginal basket contributors — four variations

**Question:** Do newly contributing weighted stocks convey information before the index has already completed the move? EN15's 80% unanimity was contemporaneous, not leading.

**Rules/grid:** 1/3-minute changes; 15%/25% of known index weight must newly turn to the basket direction relative to the preceding equal window, excluding the five largest already-aligned contributors from the new-contributor count. Direction is the net dated-weighted contribution. Require index abs(zH)<=0.50 at the decision. H20_SAFE37.

**Controls:** index-only on the identical clocks; already-leading five names alone; unweighted breadth; delayed basket; weight-preserving shuffled membership. Require incremental benefit beyond current index movement.

**Gate/lesson:** BASKET plus M, >=80% known weight and valid historical membership. Minute data supports only minute claims; Q timing must be separately established. A basket of today's largest stocks projected into 2023 is forbidden. If the basket updates arrive after the index, the proposed lead is unavailable.

## EN392 Sector-to-basket propagation — four variations

**Question:** Does participation spreading across independent sectors make a move more durable than concentrated index strength?

**Rules/grid:** 2/3 dated sectors must independently acquire same-direction positive net contribution within 2/4 minutes of the first sector, with each sector's contributing weight at least half its known covered weight. The lagging index must still have abs(z3)<=0.75. H20_SAFE37.

**Controls:** EN391 on common evidence; dominant-sector-only; sector labels permuted with weight preserved; sector count known only later as an explicit nontradable diagnostic.

**Gate/lesson:** same historical membership, coverage and timestamp constraints as EN391. Treat correlated sector breadth and marginal breadth as one mechanism if they choose the same events. Do not build a two-signal confidence multiplier from duplicates.

## EN393 Official-event repricing — four variations

**Question:** Does a recorded public catalyst create a longer-lived opportunity than anonymous minute-price noise?

**Rules/grid:** 1/3 completed minutes after the first verified receipt of a scheduled policy/data statement; observed abs(z1)>=1 and event-window ER>=0.60 determine direction. Hold 12/24 minutes. One campaign per official event; no “surprise” field without an archived consensus available before the release.

**Controls:** identical time-of-day non-event dates; immediate versus waited entry on the same event; price-only events of matched magnitude; baseline B.

**Gate/lesson:** NEWS receipt history and enough independent event dates are compulsory. No retrospective LLM sentiment or revised-text leakage. If support is sparse, publish a recording specification and BLOCKED_DATA rather than fitting a news model. Research linking news to variance is not proof of directional drift or option profit.

## EN394 Dynamic futures order-flow imbalance — six variations

**Question:** Do changes in displayed supply and demand carry usable forward information beyond the static imbalance that failed on Nov 17?

**Rules/grid:** observed-update windows 5/15/30 seconds × lagged absolute-pressure quantile 75%/90%. Compute the best-level OFI event from changes in bid/ask price and displayed size using the Cont–Kukanov–Stoikov definition, normalize by observed mean top-level depth, and sum only actual successive packets. Threshold crossings choose direction. Service at recorded arrivals with at least two seconds processing/arrival delay; H20 safety with genuine quote review.

**Controls:** static imbalance, price-only, time-reordered OFI preserving per-date distribution, and 3/10-second added delay. Report next-price-change skill separately from long-option payoff.

**Gate/lesson:** Q only. Snapshot changes are not a full exchange message feed: do not call inferred decreases verified cancellations or market orders. Require coverage and age at every decision, not just a day's average. Fewer than 30 usable prior expiry dates cannot train/validate this family. Research on U.S. stock price impact does not establish an Indian option edge.

## EN395 Option bid replenishment — four variations

**Question:** Does a long option's executable bid recovering after visible depletion distinguish sustained demand from a price spike?

**Rules/grid:** on the contract sealed before the event, observe a >=50% drop in displayed best-bid quantity without the bid price falling more than one tick. Over 10/30 seconds, replenishment above the prior-date 75%/90% normalized quantile must persist, and the underlying's current direction must agree with the right. Enter against a fresh whole-lot ask within the sealed cap. H20_SAFE37.

**Controls:** identical underlying events without replenishment, last-trade-price triggers, static depth, and reversed side on common affordable contracts.

**Gate/lesson:** Q and repeated genuine bid/ask observations are required. Do not infer hidden liquidity, real order IDs or queue rank. Measure the adverse-selection markout and the cost of crossing the spread. A refill may be a liquidity provider leaning against the move; that is a meaningful failure, not a parameter to invert after scoring.

## EN396 Cross-market underreaction — four variations

**Question:** Does a synchronized futures/basket move sometimes precede a still-affordable option repricing?

**Rules/grid:** futures and a covered weighted basket agree over 5/15 seconds; require a statistically large move relative to the previous same-time quote scale. The sealed option has reflected at most 25%/50% of the **earlier-date estimated** signed option response to such moves. Both option sides are treated with the correct put sign. A new marketable purchase must fit before any claimed catch-up; H20_SAFE37.

**Controls:** futures-only lead; basket-only; quote-age-matched shuffled options; the old minute-basis lead. Compare all signals at their actual first joint receipt, not exchange timestamps that the engine had not received.

**Gate/lesson:** Q+BASKET, enough independent days and a stable response estimate; otherwise BLOCKED_DATA. If the apparent lag vanishes once timestamps align, stop. EN33/78 showed a small lead alone cannot pay option costs; this family must establish a larger conditional payoff, not just rediscover that lag.

## EN397 OI distribution migration — four variations

**Question:** Does the distribution of observed OI across strikes contain different information from raw total-OI agreement?

**Rules/grid:** 5/10-minute window × CENTROID/NEAR_ATM_SHARE. Freeze the current underlying anchor and the available common strike set at the window origin; do not let moving moneyness mechanically create a signal. CENTROID requires both call and put OI-weighted strike centroids to move in the same direction by at least a quarter strike step; trade that direction. SHARE uses change in call minus put OI share within one step of the frozen anchor; trade its sign after crossing the earlier-date 75% absolute-change quantile. H20_SAFE37.

**Controls:** same price/moneyness inputs without OI; total OI; within-date lagged OI permutation; opposite-sign hypothesis as a named control, never the post-score “correct” direction.

**Gate/lesson:** historical OI publication age must be known and <=180 seconds at decision; a fresh quote does not prove OI was recomputed. If that metadata is absent, block. OI is not signed opening flow and does not identify dealers' positions or who sold. This explicitly challenges, rather than blindly compounds, EN87/EN83's exposed lead.

## EN398 Option-led persistent repricing — four variations

**Question:** Is sustained own-contract repricing over several minutes useful where one-bar option residuals were not?

**Rules/grid:** fixed contract, 5/10-minute window × hold 12/24. Compute its bid change minus a strictly earlier-date empirical response to index movement and common same-strike call/put repricing. The residual exceeds its prior-date 75% time-bin quantile, at least three of the last five observed residual increments agree, and no single increment supplies >40% of the absolute residual path. Index direction agrees with the right.

**Controls:** own momentum, common premium change alone, residual without persistence and whole-date residual shuffles; old EN370 on a matched pool.

**Gate/lesson:** same contract across the entire window, enough paired observations and actual post-decision quotes. This is an extension, not a claim that a longer residual must work. If it aliases EN370 or loses top-ranked net under both fills, do not promote another learner on it.

## EN399 Physical variance versus convexity cost — four variations

**Question:** Can a physical variance forecast help choose when long convexity is worth paying for, conditional on a separate direction source?

**Rules/grid:** horizon 20/30 × variance model MULTISCALE/EWMA. MULTISCALE averages per-minute RV5/RV15/RV30; EWMA uses fixed 0.94 decay. Fit only earlier-date action-net labels using predicted variance, the fixed EN381:0002 direction/state, signed moneyness, time remaining and exact cost/reserve. Drift comes from earlier-date conditional outcomes, not projecting the current velocity forward. Admit only conservative positive net under both fill labels.

**Controls:** unconditional variance, variance-only/random direction, EN381:0002 without variance, and a direct same-feature net ridge. Do not equate risk-neutral IV with expected realized variance or estimated sensitivities with verified Greeks.

**Gate/lesson:** ready prior action outcomes for the longer policy, adequate option history and separate fit/calibration dates. Earlier EN46/62 failed; this new family must show incremental **option** payoff, not merely a better variance forecast. No unaffordable straddle, delta hedge or short option is introduced.

## EN400 Morning failed-drive recovery — four variations

**Question:** Is the repeated 13:00 start missing a different part of expiry, rather than a parameter that can be fixed within the same afternoon entries?

**Rules/grid:** opening range 15/30 minutes × wait 2/4. After a close outside the frozen opening range, require return inside within three completed minutes, then wait the chosen interval with price moving toward the **futures volume-weighted** session mean. Enter the opposite of the failed opening drive between 09:45 and 12:45; H20_SAFE37. Do not use an index “VWAP” constructed from nonexistent index volume.

**Controls:** failed drive continuation; prior EN44 opening retest; time-matched random side; same rule on afternoon ranges. Warm-up must be genuinely observed.

**Gate/lesson:** FULL data and dated expiry identity. A full-day label cannot be built from an afternoon chain. If morning options are unavailable (notably some SENSEX history), mark the requested cohort unavailable, not no-trade. Report this as a changed trading window, not an improvement on B's identical opportunity set.

## EN401 Small nonlinear net-payoff ranker — four variations

**Question:** Were useful interactions missed by linear heads, or is there still no after-cost information?

**Rules/grid:** depth 2/3 × HUBER/SQUARED net-payoff loss; fixed 50 boosting stages, learning rate 0.03, seed 381410, minimum leaf 100 observations spanning ten dates. No neural-network architecture search. Input blocks are the new price-path, state-transition, variance and cost features from EN381–390/398–399, with at most 16 scalar inputs fixed before scoring. The actual pre-money feature list is mandatory in the executable contract.

**Controls:** linear same-feature net ridge, old eight features, unconditional net, shuffled new blocks. Same action pool, policy, quantities and dates. Fit an entry-policy-specific model; never blend unknown management labels.

**Gate/lesson:** run only after the new features' count/availability check. A whole-block ablation identifies which new data, if any, adds information. If predicted top-quintile net is negative under either fill model, stop before sizing, exits or an integrated book. Better squared error alone is not success.

## EN402 Trajectory analog payoff distribution — four variations

**Question:** Does the shape and sequence of the last path matter beyond its final return and ER?

**Rules/grid:** lookback 15/30 × 10/20 distinct-date neighbors. Resample the already observed index displacement path to 15 ordered points, scaled by lagged s20, and use Euclidean distance. Restrict comparison to the same index, policy/contract tag and +/-30-minute clock bin. Select at most one closest action per prior date. Predict the empirical distribution of action-specific net payoffs, with shrinkage to that prior pool's mean and the registered calibration cushion.

**Controls:** endpoint-only matching, random prior dates with matched clock, linear same-path principal summaries. Neighbor search never reads outcome, future trajectory, today's labels or later normalizers.

**Gate/lesson:** if fewer than the requested distinct prior dates are available, use the explicitly registered pooled control and mark NOT_ADAPTED. This is a nonparametric challenge to the linear models, not a license to match today's path to a future winner.

## EN403 First-passage timing head — four variations

**Question:** Can timing of achievable profit versus damage be forecast over a horizon long enough to pay, rather than only classify an eventual short-hold winner?

**Rules/grid:** horizon 20/30 × net target 0.5/1R; net safety stop 0.25R plus inherited hard safety. Fit competing discrete hazards in five-minute bins for profit, damage, timeout, nonfill and unresolved paths, with L2=1 pooled logits, new source-state features and earlier-date conditional receipt severity. Request exits only according to the explicitly labelled policy; probabilities cannot fabricate an intrabar target fill.

**Controls:** unconditional hazard, old V0 on its own correctly bound policy, same longer policy with no learner and endpoint-only net model. Stop-first ambiguous ties and delayed fills remain in labels.

**Gate/lesson:** positive top-ranked action net under both models is mandatory. A longer-horizon version of EN368 may still fail; report whether the new information was event timing, path persistence or nothing. A time-to-hit forecast is not a stop-fill guarantee.

## EN404 Policy-matched continuation exit — six variations

**Question:** Did the prior continuation head damage B because it was trained on the wrong positions and the wrong remaining horizon?

**Rules/grid:** continuation 5/10 minutes or LEASE_REMAINDER × MEAN/DOWNSIDE_ADJUSTED. Train only on reachable, earlier-date **B-policy** held states; train separate domains if later applied to another source. SELL-request-now and HOLD both traverse the actual safety, liquidity and hard deadline. For DOWNSIDE_ADJUSTED subtract 0.25 times the estimated expected negative incremental receipts from the mean (the magnitude, not the signed loss). Sell only after two eligible completed-minute negative-value reviews. Support checks come first; unsupported states keep B unchanged.

**Controls:** B unchanged; correctly repaired old two-minute value head; simple fixed lease; same-domain versus explicitly labelled V0-to-B transfer. Entry fees are sunk and exact remaining order fees are included.

**Gate/lesson:** number of independent B campaigns, not state rows, controls support. Independently rebuild the decision values, not only exit timestamps and bank cash. Report every saved loss and every tail winner cut. The family is a targeted repair of a real domain/target mismatch, not another unsupported management head.

## EN405 Winner stall with economic giveback — four variations

**Question:** Can the recurring stall-exit lead protect accrued profit without selling every moderate winner?

**Rules/grid:** arm after 0.5/1R net progress × 3/5 completed minutes without a new observed liquidatable net peak. Also require at least 25% giveback of the observed positive net peak and no positive direction-adjusted futures progress over three minutes. Then request sale; original stop/hard exit always have priority. No fixed +50% liquidation is added.

**Controls:** unchanged B; stall alone; giveback alone; sell-at-arm diagnostic. New-source contexts are separate and require their own supported campaigns.

**Gate/lesson:** do not call four changed winners a consistent improvement. Report absolute gain preserved, later gains sacrificed, fees from partial exits and whether this is the same 2 March observation again. Positive-tail and steadiness objectives are separate.

## EN406 Structural paid addition — four variations

**Question:** Can a second independently useful market event justify adding, rather than treating any premium rise as confidence?

**Rules/grid:** SAME/ONE_NEARER contract × confirmed net gain 0.125/0.25R. After an observed >=0.5 s20 pullback, require a fresh index extreme beyond the previous three completed bars in the original direction. Consider one paid tranche capped at the smaller of 5,000, spendable cash and remaining consumed-risk headroom. Its actual whole-lot quantity, capacity and fees get their own separately trained, same-source marginal net under the remaining actual policy, conservative-positive under both fill models. It need not be a single lot, but it is at most one tranche. Hard deadline is not extended; full add premium/fees consume remaining day risk.

**Controls:** no add, one-lot add, old gain-only add, and buying the same added quantity initially at equal maximum premium risk. The nearer option gets its own quote, reserve and quantity-specific payoff label. Do not multiply one-lot net through fixed order fees.

**Gate/lesson:** insufficient marginal states means NO_ADD, not an assumed profitable add. Report whether the structural condition actually discriminates versus simple gain-only sizing and whether waiting forfeits the largest winners. No averaging down, borrowed premium or recycled loss room.

## EN407 Quantity and fixed-cost amortization — six variations

**Question:** Does a genuinely positive gross source fail only because order costs overwhelm a one-lot trade?

**Rules/grid:** maximum 1/3/AFFORDABLE_CAP lots × initial reserve cap 2,500/5,000. AFFORDABLE_CAP means no inherited three-lot ceiling: quantity is bounded by the exact initial cap, cash and causal depth/participation; it is not unlimited size. Buy only the affordable whole lots; zero remains zero. Label/replay the exact quantity and actual execution capacity, rather than multiplying one-lot net. Test fixed B and L plus only sources classified positive-gross/fee-dominated or positive-net by prior-date evidence. Build the current original/one-nearer/ATM candidate inventory up to the 5,000 cap before future labels. The primary fee-amortization contrast fixes the original 2,500-cap contract across quantities. Separately report previously unaffordable same-clock contracts as an affordability-control lane, with the chosen contract rule fixed before scoring; do not mix newly changed contracts into a claimed pure size benefit.

**Controls:** same contracts and source clocks at one lot; larger initial versus an equivalent paid add; equal-average-reserve comparisons. PRIMARY, LEGACY and AUTHORIZED10 all reported.

**Gate/lesson:** increasing size is a capital trade-off, not new predictive skill. Report break-even price movement by quantity, full-premium worst loss, cost fraction, marked drawdown, survival and zero-premium stress. If gross itself is negative, no amount of amortization is presented as a cure.

## EN408 Evidence-based allocation — four variations

**Question:** Can usable risk be allocated to measured opportunity strength without making an unsupported Kelly bet?

**Rules/grid:** FIXED/SHRUNK_EDGE × campaign cap 2,500/5,000. FIXED uses the named cap. SHRUNK_EDGE uses action-specific conservative expected net/reserve: <=0 abstain; (0,0.05] reserve tier 1,250; (0.05,0.15] tier 2,500; >0.15 tier 5,000, clipped by the family cap, actual cash and remaining session risk. The estimate is shrunk/calibrated on earlier independent dates and repriced at each attainable whole-lot tier; it is not an LLM opinion. Unsupported estimates use the registered fixed control, clearly flagged.

**Controls:** fixed size at equal average spend and actual quantity; random strength buckets on prior-matched episodes; full-loss stress. Initial stake never exceeds 5,000 and the whole session never consumes >10,000.

**Gate/lesson:** this family can improve use of an established signal; it cannot qualify a losing one. Report net improvement per extra worst-loss rupee and the size given to false positives. No probability is described as a guarantee of the future.

## EN409 Non-cannibalizing account scheduler — four variations

**Question:** Can a complementary source add profitable dates without stealing B's scarce capital or slots before its best entries?

**Rules/grid:** reserve 50%/75% of opening usable day headroom for B until 14:30/14:45. Unused allowance then pools; consumed allowance never returns. One active campaign per source, at most two simultaneously and six funded campaigns total/day. Source order is B first, then frozen auxiliary priority. Duplication by source episode/contract is identified before admission. Shared pending fees, cash, capacity and exit priority apply globally.

**Controls:** B alone; unused auxiliary reservation; naive first-come portfolio; standalone source results shown only as diagnostics. The auxiliary is selected on earlier dates by the EN410 rule, never the full-panel winner.

**Gate/lesson:** report every blocked B winner and every auxiliary opportunity forfeited by reservations. No summing separate wallets, double use of depth or resetting daily capital. A second stream that earns alone but damages the account is not an improvement.

## EN410 Integrated successor challenge — four variations

**Question:** Can a coherent source→contract→entry→management→capital policy beat B, rather than assemble a retrospective best-parts story?

**Rules/grid:** one/two auxiliary sources × FIXED_PROFILE/PRIOR_ONLY_SELECTOR. Fixed profile is B plus EN381:0002, with EN382:0001 added for source_count=2; these are chosen now, not after the score. Prior-only selector considers only feasible EN381–400 sources, using the preceding 60 dates, and admits at most the requested number. Eligibility: positive prior net under both fill models, at least six prior funded dates, and positive incremental net on the prior date-paired comparison. Rank by the smaller ordinary/adverse mean net per date; choose distinct sources with prior event Jaccard<0.50. No eligible source means B alone and NO_NEW_SOURCE.

Use the fixed EN409 50% B reserve to 14:30, 2,500 initial cap and unchanged B management for all sources initially. A conditional exit or risk head may be incorporated only under a **separately registered later** reserved slot; EN410 never substitutes whichever EN404–408 cell wins the full history. Compare all three named cash controllers.

**Controls:** B and L; B plus fixed auxiliaries; best-in-hindsight selector shown as a nontradable upper bound only. Replay the actual single account across all requested dates with restarts and exits during halts.

**Gate/lesson:** a successor requires an incremental result, not a configuration that aliases B. Publish net, marked drawdown, profitable-date coverage, new winners/new losers, tail capture, 2026 and other years, actual risk spent, stressed delay and concentration. All history remains exposed. A development lead can earn a prospective paper comparison; it is not permission for real capital or deployment.
