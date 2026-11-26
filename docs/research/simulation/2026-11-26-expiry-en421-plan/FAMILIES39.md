# EN421–EN435: fifteen structural research families

These are proposals, not tested improvements. **76 finite primary cells**, plus named controls/contexts. A family is a coherent mechanism with meaningful architectural alternatives, not one arbitrary threshold trial. Do not expand the grid after seeing P&L. Data-blocked families stay untested; they are not failures or an excuse to fabricate inputs. Cash/no entry is a valid action when estimated net value is negative.

Read DIAGNOSIS39.md, CAPITAL39.md and PROTOCOL39.md first. The central change is a joint opportunity/contract/exit problem, instead of tuning B's existing 27 campaigns. Old B, L and old family rules remain separate immutable controls. All old dates are development history.

## Common action and risk contract

M = actual archived minute index/futures/options; V = verified futures volume; Q = received quote/depth sequence; X = dated component weights and component observations; N = first-received official news; NEXT = real next-expiry chains. A one-second trade OHLC archive is not Q. Unsupported Q/X/N/NEXT does not become a candle approximation.

Default new directional prototype: one long option, no add, no synthetic short, at most six funded campaigns/twelve initial buy intents/day, explicit elapsed hard-flat 15:14 in the historical matched lane. No after-close fills. Same declared calendar as controls; future dated close/expiry changes need their own frozen contract. New sources use independently costed actual contracts. Original band B control keeps its own policy.

Current-observation entry limit is ask × 1.01 rounded down to tick; minute evidence permits only later-bar open-proxy fills and at most two observed purchase opportunities. Q evidence uses actual receive/decision/arrival timestamps. Missing sale remains pending and retries, with unresolved exposure separately retained. A policy cannot spend profits/marks/pending exits as cash. Exact quantities, cost schedule, lot metadata, source, clock, contract selection, entry validity, exit policy, controller and model vintage must all be explicit keys.

`noise20` is RMS of the previous twenty contiguous increments excluding the present increment. `ATR20` uses preceding completed true ranges. A frozen boundary never rolls forward after the event. Default index stop buffer is one pre-entry noise unit. Default structural index target must be at least three times estimated round-trip trading cost expressed in index points at the declared sensitivity. This is geometry, not proof of a move's probability. Unknown sensitivity uses a separate predeclared moneyness lane, not an invented delta.

All proposed model decisions need economic validation on their exact action/quantity/policy. Calibrate prior dates only; no current-day best action, MFE, hindsight labels, future volatility, revised news or today's index weights in entry features. More rows from one campaign are not more independent dates.

Maximum ₹10000 is not automatically available under every continuous wallet. Keep PRIMARY's ₹22000-floor mandate and the authorized ₹20000-floor mandate in separate matched lanes, and use each actual allowance/cash at admission. The new ITM feasibility count describes potential at the full cap, not a universal funded entry.

## EN421 — Loss-budget capital release, with complete risk proof

**Question:** can confirmed returned principal support additional opportunities without increasing the ₹10000 worst-case daily-loss ceiling?

**Six cells:** release mode `{LEGACY_TURNOVER, WHOLE_CAMPAIGN, FIFO_LOT}` × maximum simultaneous campaigns `{1,2}`. Six funded campaigns and twelve buy intents/day are fixed in every cell. No profit offsets gross losses. The detailed invariant and cash-credit rules are in CAPITAL39.md; this is a new research controller, not an arithmetic fix or a live risk change.

**Sources:** original B first, then the identical registered active source in each paired controller. Release only confirmed execution; never release on an exit signal, mark, submission or cancel request. One wallet; shared capacity. Current continuous floor/sweep persists. Matched legacy controls keep both the old two-campaign book and an explicit six-campaign/legacy-turnover control, separating slot expansion from capital release.

**Acceptance:** independent worst-case proof before score; exact default-off parity. Report extra gross wins/losses/fees and usable-risk time. If it merely buys more negative-edge actions it is a valid controller and a failed profit hypothesis. It cannot supply information.

**New versus prior:** fixed cash floors and fractional headroom did not distinguish a daily gross-turnover cap from maximum realized loss plus still-at-risk premium. This family does, while retaining full-premium protection.

## EN422 — Higher-delta directional capture with an appropriate exit domain

**Question:** do ordinary index moves pay in contracts outside the old cheap-option band, with underlying-thesis exits?

**Six cells:** contract `{original cheap OTM, nearest ATM, at least one strike ITM}` × exit domain `{original B premium/lease, index-barrier}`. Maximum ticket reserve ₹10000, maximum one lot for the ATM/ITM primary comparison. An equal ₹10000 original-contract/no-add control must also run; more money alone cannot win the family.

Run two explicitly separate source contexts: **exact original B events** and **all original persistent-trend impulse events before the OTM economic gate**. Do not apply a forecast for the cheap OTM contract to the new contract. The second context is a new source, not B parity. All whole-lot/affordability/capacity rejections are retained.

Index-barrier policy: freeze entry index and ATR20; target two ATR20 favorable, stop one ATR20 adverse, 30-minute maximum, hard-flat priority. Decisions at completed observations, sale later; an index stop does not guarantee a premium-price stop. The premium domain keeps B's original rules unchanged. The matrix isolates contract effect, exit-domain effect and interaction.

**New versus EN18/EN53/EN63/EN373/EN407:** direct inspection shows one-strike ITM could not fit ₹2500 on any eligible NIFTY observation, while it fits ₹10000 at 14090/14117 observed-capacity points. This expands feasible action space and changes the exit domain; it does not claim ATM was never studied. Require matched source, quantity, premium-at-risk and Greek-exposure reports.

## EN423 — Small-move first-passage book, not terminal-return ranking

**Question:** can we identify a modest positive net target before an adverse barrier, instead of forecasting a positive option price twenty minutes later?

**Six cells:** net target `{.20,.50,1.00} × initial all-in reserve` × loss domain `{35% premium drawdown, one ATR20 index invalidation}`. Fixed 20-minute maximum. Entry candidates: original fixed three-minute afternoon clocks, calls and puts, using one-strike ITM when feasible; identical OTM control labels also generated. Target/stop signals route to later real/synthetic execution, never fill at the barrier.

Fit a regularized multinomial first-event model `{profit-first, loss-first, timeout}` with a common bounded feature set: time-to-flat, moneyness, implied/empirical sensitivity quality, current round-trip cost, lagged index/futures path and range placement. Use exact event-dependent payoff distributions, not win probability × an assumed fixed stop fill. Compare unconditional time/contract-conditioned hazards and the earlier EN403 specification on the same new action labels.

Admit only if prior-calibrated expected net is positive under both fill models and the configured loss bound is respected. Target-touch accuracy is insufficient. The diagnostic's 4016 early 1.2× touches are **not** labels that say buy those historical minutes; the model never sees future touch times at admission.

**New versus prior:** different affordable instrument, first-passage profit objective and precise exit/quantity labels. It directly tests whether the large gap between path MFE and H20 terminal/safety P&L contains usable information. If ranking still loses, stop this learner before a funded selector is built.

## EN424 — Range/fake-break recovery in a contract that can pay for the move

**Question:** did the earlier range entries fail because the auction idea was wrong, or because the option instrument and exit economics were wrong?

**Six cells:** frozen range `{30,60 minutes}` × pattern `{failed break/reclaim, repeated rejection, VWAP re-entry}`. These are distinct state machines, not six fine thresholds. Use one-strike ITM and index-level stops/targets; original OTM/old-exit factorial controls are mandatory.

- Failed break: two closes outside the frozen range, followed within three minutes by a close back inside and a second inward close; buy toward the midpoint.
- Repeated rejection: two boundary approaches separated by at least three minutes, no accepted outside close, second completed close moves inward; one action per boundary episode.
- VWAP re-entry: real futures-volume VWAP observed at event origin, price outside the range, then returns inside and crosses that fixed VWAP toward the midpoint. V unavailable means this cell is untested.

Target frozen midpoint; stop beyond the frozen boundary plus one pre-entry noise unit; 20-minute time cap. Do not enter if the target is already passed or geometry cannot pay three round trips at the actual contract/quantity. No repeated fade while a break remains accepted.

**Controls/lesson:** reproduce EN13/EN32/EN244/EN385 where their exact entry events overlap; retain every old losing entry. If a matched old source/action pair is identical, alias it rather than spend another family scoring it. This is an economic-domain test, not evidence that every sideways expiry is harvestable.

## EN425 — Opening auction and failed opening drive

**Question:** are we excluding useful expiry price discovery by starting after 13:00?

**Four cells:** initial observed range `{15,30 minutes from 09:15}` × pattern `{accepted escape, failed opening drive}`. Evaluate 09:30–11:30 only; no afternoon substitute. Use the prior strict morning coverage set, not the more permissive new 154-day coarse count. SENSEX mornings remain unavailable unless genuine evidence is supplied.

Accepted escape: freeze the opening range; two contiguous completed index closes outside, futures agree, then enter one-strike ITM. Failed drive: an outside attempt returns through opening real futures VWAP and is confirmed inward twice; trade toward the opposite opening-range half. Stop back across the invalidation boundary plus noise; target one opening-range width for escape or frozen midpoint/opposite-half boundary for recovery; cap 30 minutes.

Compare the exact old EN44/EN400 source/exit controls plus higher-delta contract-only/exit-only ablations. If no new event or economic domain exists, classify as a duplicate. A previous failed morning strategy is not a reason to claim the whole morning is untestable or profitable.

## EN426 — Midday inventory reset relative to the morning auction

**Question:** can a genuine return to/rejection of the morning's traded-value anchor identify a different afternoon entry population?

**Four cells:** morning reference end `{11:30,12:15}` × thesis `{resume morning inventory, morning trend fails}`. Opening reference begins 09:15. Requires real futures volume, complete morning and contemporaneous price data; no cash-index volume or synthetic VWAP.

Freeze morning VWAP, range and directional displacement at the reference end. During 12:45–14:15, resume after a pullback regains the anchor with two agreeing index/futures closes; reverse only after a morning trend loses the anchor and two closes accept the opposite side. One signal per thesis transition, never persistent every-minute entries. Buy the affordable ITM contract in the new direction.

Targets are the already-known morning extreme or the next already-known range boundary in that direction. Skip insufficient geometric reward after costs. Stop on a return across the anchor plus noise; 30-minute cap. Compare time-only, no-VWAP and same moments/random-side controls.

**New versus EN08/EN09:** morning context determines a new auction entry, not a calm-day veto or another generic squeeze breakout.

## EN427 — Fresh trend legs as new campaigns, rather than stale signal retention

**Question:** can distinct waves of a persistent move be monetized without repeatedly paying for stale impulses?

**Four cells:** leg trigger `{held pullback, new high/low after failed opposite push}` × proof `{index only, index plus futures}`. A campaign episode starts at an original h3 impulse during confirmed trend; it expires after 40 minutes, direction reversal or two accepted trend-failure closes. Frozen origin/noise/anchor is immutable.

Held pullback: a new favorable extreme followed by a 25–50% retracement of that leg, then a new favorable pivot; enter only on the pivot event with current prices. Opposite-push failure: an adverse three-minute push fails to extend twice, then price breaks that push's favorable extreme. Events must be new after the previous **confirmed sale**, not a queued copy of the old signal.

One-strike ITM, index stop beyond that leg's adverse pivot, target two times the structural distance, 20-minute cap. Test legacy turnover and proven EN421 separately. Compare exact EN14/EN30 events and the unchanged original-contract variants; a gain from released principal alone is not signal skill.

## EN428 — Directionless convexity only when a whole pair pays

**Question:** can a forecast of a sufficiently large move pay for two bought options without requiring a directional prediction?

**Four cells:** pair `{ATM straddle, one-strike OTM strangle}` × input `{lagged physical variance, directional-shock mixture from EN430}`. Whole pair reserve ≤₹10000; no short legs, borrowed margin or synthetic perfect simultaneous fills.

The variance lane uses previous completed 5/15/30-minute variance and current time/option-cost state; the shock lane uses frozen prior-only probabilities of either large move. Both require actual earlier pair outcome labels and cost calibration. Implied volatility is not an unbiased physical forecast or a profit guarantee.

Joint net exit at +.20 of all-in pair reserve, joint loss signal at -.25, 20-minute time cap. Order both legs with shared cash/depth; until both fill retain the exact unbalanced-leg exposure and a predeclared cancellation/unwind policy. Exit legs separately against subsequent evidence; report legging losses. Unconditional pairs, EN17/EN51/EN59 and same eligibility/time controls must run.

Do not recreate EN52 by dropping a losing leg without a funded forward rule. Without positive selected-pair economics under both fills, the answer is cash and this branch stops.

## EN429 — Buy this expiry or the next expiry, without selling either

**Question:** can reduced decay make the same correctly forecast move more profitable in a later contract now that the ticket can fit?

**Six cells:** expiry choice `{current, next available, prior-only economic router}` × source `{directional, joint pair}`. Use fixed source EN422's active trend lane and EN428's variance lane; no global best-source substitution. All contracts are bought; this is not a short calendar spread.

Same hold and underlying invalidation across expiry choices. Match actual paid reserve and report delta/vega exposure, not equal lots masquerading as equal risk. Router labels contain actual current and next-expiry fills, fees, moneyness and remaining lifetime; choose by prior-calibrated net distributions only. Compare a fixed-expiry choice at identical available clocks.

**Data:** the inspected panel has no next-expiry symbols. This family is explicitly NEXT-blocked until a sealed real-chain bundle exists. The old EN34 affordability failure at ₹1250/₹2500 and EN16's redundant direction confirmation did not test this instrument-choice question at ₹10000. Do not replace missing next-week prices with theoretical fills.

## EN430 — Competing shock cascades, rather than average momentum

**Question:** does the order and clustering of large signed shocks forecast continuation versus a counter-shock?

**Six cells:** exponential event memory `{1,5,20 minutes}` × process `{same-side excitation, competing up/down excitation}`. A shock is a completed index/futures displacement above two lagged noise units; event clocks are the observed minute clocks, not invented sub-minute prints. Use volume marks only if V is valid.

Fit a small regularized discrete-time intensity model on earlier full paths, with time-of-day baseline and stationarity constraints. Predict the probability/direction/magnitude class of the next qualifying shock over twenty minutes. True point-process/Hawkes claims require Q timestamps; the M version is explicitly a discrete approximation.

Translate into a long-option decision only through exact earlier economic payoff labels. Higher event intensity alone cannot select a call or put. Controls: homogeneous/time-of-day Poisson, ordinary h3 momentum, shuffled signs and shuffled event order. Measure held-out likelihood and after-cost selected-action net. If only activity is predicted, use it as a risk forecast, not an alpha nomination.

## EN431 — Joint physical paths and feasible option actions

**Question:** would a distribution of paths, rather than a point return or a state name, support the right contract/exit choice?

**Six cells:** path model `{zero-drift volatility baseline, ordered empirical block scenarios, regularized two-state jump mixture}` × horizon `{20,40 minutes}`. Model dimension ≤6, maximum two latent states; no unrestricted model/feature/seed search.

Use only earlier dates to fit joint index/futures changes and observed option repricing states. Current IV is a conditioning input; future IV cannot be held at its observed future value. With unreliable implied vols, use a separately named empirical same-moneyness repricing lane and retain unknown coverage. Forecast paths never become historical fill data.

For each source event, evaluate cash, call/put in `{cheap original, ATM, ITM1}` at exact whole-lot quantities, actual fees, remaining time and declared stops/targets. Optimize conservative expected **net executable payoff**, not raw direction or model likelihood. Compare unconditional distributions, EN367's point forecast and EN401–403 on the same expanded contract/action labels. An order-sensitive representation must beat an order-scrambled control; complex signatures are not presumed superior.

Only a positive selected-action rank under both fills opens funded scheduling. This family answers whether conditional variance/path order contains usable option economics; it does not assert that a better volatility forecast necessarily overcomes the price of convexity.

## EN432 — Dynamic executable flow, not static depth imbalance

**Question:** do sequences of real supply/demand changes add information beyond price in a way that pays for the option?

**Four cells:** input `{dynamic best-quote OFI, replenishment/impact response}` × past history `{10,30 seconds}`. Requires Q for index/futures and candidate options, receive/exchange clocks, size changes and cumulative-trade observations. Displayed-size changes alone do not distinguish trades/cancellations, and unknown aggressor side must remain unknown.

Predict the same net first-passage targets as EN423, conditioning on broad state and exact intended contract. Include spread/depth resilience and whether large displayed changes actually move price; use small linear/event models before a DeepLOB-style network. Controls: price-only, static EN41-style imbalance, time-order shuffle and observed 1/3/10-second arrival delays.

At least thirty independent usable past expiry dates plus a separate calibration block are needed for an economic learner; one recorded day supports mechanics only. An executable next-tick forecast smaller than spread/fees cannot enter. No paper queue confirmation claim. This is Q-conditional, not another score of the old one-day static-book result.

## EN433 — Component-to-index information with real dated weights

**Question:** do innovations across constituent groups precede a sufficiently large index move rather than just describing one already priced?

**Four cells:** representation `{large-contributor residual flow, cross-sector propagation}` × context `{trend formation, reversal formation}`. X requires historical weights and synchronized component observations available at the decision. Neither today's top-ten weights nor the old 15-minute stock bars are adequate substitutes.

Remove the common contemporaneous index return using coefficients fit on prior dates; retain each group's innovations and their arrival order. Test twenty-minute path/first-passage net targets, not merely whether eighty percent of stocks agree. Controls: index/futures-only, the same observations delayed to index receipt, cross-group/order shuffles and old EN15/EN391-style breadth.

Require incremental after-cost action value beyond price and enough dates; otherwise no funded strategy. This can reuse a proper collector from the previously data-blocked work, but cannot claim those earlier untested ideas were validated failures or successes.

## EN434 — Received-event repricing, with a real news surprise

**Question:** do verified information arrivals explain a different opportunity population?

**Four cells:** `{verified surprise only, observed market response only, surprise + response, event-avoidance control}`. N requires first-received official payload/version and a consensus snapshot recorded beforehand if a surprise is claimed. Revised headlines and later article timestamps are forbidden.

Start after actual receipt and an attainable processing delay; model context-dependent response rather than assuming good news means call. Trade one affordable directional option only if calibrated net first-passage value is positive; otherwise avoid the window. Preserve the same fill/stop/cash rules. Controls: reaction-only price events at matched clocks, shuffled event timing and no-news source.

Learn generic underlying response from prior real event days only where transfer to expiry is separately checked. Too few independent expiry events means SUPPORT_INCONCLUSIVE, not fabricated fit samples. This is N-conditional; the prior one-event EN48 exercise did not support an economic learner.

## EN435 — One coherent, funded opportunity controller

**Question:** can validated directional, range and convexity policies coexist without destroying B's best opportunities or loosening risk?

**Six cells:** policy `{fixed state chart, finite receding-horizon net-value policy, uncertainty-aware receding-horizon policy}` × capital `{legacy turnover, proven EN421 loss ledger}`. This is an integrated source-to-exit architecture, not a vote among the full-panel best P&Ls.

The predeclared parent set is B plus central new lanes from EN422, EN424 and EN428. A lane opens on a date only if prior-only eligibility is met. No full-panel survivor filter decides earlier trades. No qualified auxiliary means B-only, labelled NO_NEW_SOURCE.

Available actions: cash, enter, keep, exit, or switch **after confirmed exit**. Cap the solver at fifteen feasible actions and record distribution/cost/risk inputs and decisions. Each action uses its own policy-specific labels; unsupported continuation keeps the registered safe policy instead of a rounded zero-lot sell. Never assume an exit before its fill or net off two separately funded positions.

State chart follows registered source states. Receding-horizon chooses highest conservative expected net under actual cash/risk and known deadlines; uncertainty-aware adds a fixed downside penalty calibrated on prior dates, never a magically asserted confidence score. Risk cannot exceed ₹10000, and uncertain probability does not justify a bigger bet. Matched static-size/exposure controls separate information from leverage.

Compare real single-wallet B, fixed-source books, naive union, pure capital-controller changes and the identical-source fixed policy. Report blocked B winners, new winning/losing dates, fees, turnover and cross-index funding. At most two complete candidates may be registered for genuinely future evidence; no forced successor.

## Order of work

1. EN421 safety/semantics proof, then EN422's contract × exit-domain matrix. These directly test two measured constraints; do not build a giant classifier first.
2. EN423–427 active-source/auction first-passage economics on existing eligible M/V evidence; all old entry/contract/exit ablations retained.
3. EN428, EN430 and EN431 only after joint/action labels and support checks. Stop negative selected-action models before portfolio work.
4. EN429/432/433/434 are conditional on named new evidence. Produce a precise manifest/request, not fictional monetary results. This plan itself authorizes no acquisition/export.
5. EN435 only after its inputs qualify on earlier data and the new risk invariant passes independently. Then freeze a complete policy for fresh expiries. No unexplained weekly brake reset, new margin, top-up, Production edit or normal-F&O interference.
