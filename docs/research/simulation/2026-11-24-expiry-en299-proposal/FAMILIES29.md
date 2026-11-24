# EN299–EN313: fifteen bounded research families

Proposal only. Read PROTOCOL29.md and FINDINGS29.md first. Every cell is development research, not a qualified successor.
15 families / 95 declared primary variations; parity, matched-capital and execution controls are additional.

## EN299 — Two campaigns, one real wallet

**Grid:** concurrent_campaigns = [1, 2]; trend_day_quota = [2500, 5000, 7500]. 6 cells.

Remove the engine's global one-campaign bottleneck, not its shared capital protection. Use corrected EN292 LEASE_V2 P21+L entries. Parent quota is 10,000 minus the trend quota; quotas are cumulative premium-plus-charge authorizations, never replenished by sales. Allow two filled campaigns per stream per day and four aggregate, with pending initial buys occupying slots. No quota borrowing. A multi-order campaign still owns one campaign slot. Same-epoch ties: exits and cancellations first, then P21, then L, then additions; sort equal IDs deterministically. All live campaigns must receive every exit check even when entries are halted. Same-contract campaigns have separate ownership but one reconciled broker-equivalent net position; depth capacity is consumed once across all owners. Serialize complete pending/fill/cancel/risk state for restart parity. Run NIFTY and SENSEX separately before a BOTH account. A BOTH account has one 10,000 cap, not one per index.

**Required comparisons:** Corrected EN292 LEASE_V2 at one concurrent campaign; P21 alone and L alone, same controller and quota; All portfolio extensions OFF must reproduce complete archived ledgers.

**What it must teach:** Does a valid executable opportunity disappear because of capacity, rather than because its signal is bad? Report newly admitted campaigns and displaced campaigns, not summed standalone profits.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN300 — Retain capacity-blocked signals briefly

**Grid:** ttl_minutes = [1, 2, 3]; adverse_move_sigma = [0.5, 1.0]. 6 cells.

Queue only an otherwise admissible signal blocked by an occupied campaign slot. Do not queue price-limit refusals or failed setup checks; EN276 already showed blind retries were harmful. Freeze original direction, option contract, decision price P0, sigma and time. Keep the newest signal per stream; replacing a queued one is logged. Reconsider after capacity is actually released, no later than TTL, only if signed index movement since the signal is at least minus the specified sigma and current index/futures direction still agrees. Retain the original 1% buy cap, never rebase to today's higher option price. Recheck quote, cash, fees and day quota before send. A pending cancellation does not release capacity. First study on the one-active-campaign control; compare the two-active version separately without optimizing another grid.

**Required comparisons:** Discard capacity-blocked signals; Same TTL without drift revalidation; EN299 one-active and two-active matched schedules.

**What it must teach:** Measure whether brief capacity deferral recovers winners or merely buys stale signals. Attribute delay, price refusal and thesis failure separately; unchanged configurations are aliases.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN301 — Short early scout promoted by a new strict signal

**Grid:** scout_cap = [1250, 2500]; scout_lease_minutes = [3, 6]; promotion = ['MANAGE_ONLY', 'ADD_ONE']. 8 cells.

Keep h2 and canonical h3 detectors independent, including their refractory clocks. A router-approved h2-only signal may buy a short-lease scout, using the original 1% limit and the smaller cap. Canonical h3 signals remain available even after an early veto. If a same-side h3 event arrives while the scout is open and before a terminal exit is queued, transition to the existing LEASE management. Hold age remains measured from the original fill; never reset the 40-minute maximum or loosen a stop already raised. ADD_ONE may buy one additional paid lot only if executable campaign net is nonnegative, own cash fits and total campaign reservation is at most 5,000. No confirmation means the scout exits at its 3/6-minute deadline. A due exit wins a same-timestamp promotion tie. Opposite strict signals do not silently flip the scout; they follow normal capacity rules.

**Required comparisons:** L canonical h3; EN295 preserved h2+h3 union; Scout alone, no promotion; MANAGE_ONLY isolates management from additional capital.

**What it must teach:** Can a genuinely short early probe improve timing without destroying the later strict opportunities? This differs from promoting LEASE to LEASE, which would be inert. Report promoted, expired and strict-blocked scouts.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN302 — Minimal cost-gate and paid-add factorial

**Grid:** cost_gate = ['OFF', 'EN287_0004']; add_gain_R0 = [None, 0.25, 0.5]. 6 cells.

Use L as the unchanged parent. The cost gate is exactly the archived two-minute forecast with 1.5 times one-lot round-trip cost, not a refitted model. The addition is exactly the archived same-contract, one-paid-lot rule at the specified initial R0 profit. Preserve initial 2,500 reservation cap, all fees, the addition's existing price policy, native exits and cumulative 10,000 day limit. Do not choose different gate/trigger values for ordinary and adverse fills. The four identity/component cells must match archives before the two interaction cells are interpreted. Show both fresh-session and chronological-wallet results; the existing 0.5R add loses in continuous ordinary-fill 2026 despite a positive fresh-session year.

**Required comparisons:** REF28:L; REF28:COST; EN298:0003 (0.25R); EN298:0005 (0.5R).

**What it must teach:** Do two modest positive components complement each other, or does the gate remove precisely the entries that additions need? Six predeclared cells answer interaction without an adaptive selector.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN303 — Pay the extra spread only with a real cushion

**Grid:** add_gain_R0 = [0.25, 0.5]; retained_net_fraction = [0, 0.25, 0.5]. 6 cells.

Start from the fixed cost-gated L. At the first eligible gain trigger, price one extra same-contract lot and immediately liquidating the entire enlarged campaign against the executable bid ladder. Require that hypothetical fee-net liquidation value to retain the specified fraction of the current pre-add campaign net. Reserve the new premium and maximum charges in full; a positive mark never pays for an order or frees daily authorization. Make at most one addition. Evaluate again at actual send using fresh quotes; if quantity is partly filled, keep its real costs and manage it, never erase it. On minute history label both sides of this cushion as bid/ask proxies, not observed depth.

**Required comparisons:** Same cost-gated gain-only addition; Cost gate with no addition; Corrected UPFRONT_PLUS1_V2 common-quantity control.

**What it must teach:** Does accounting for the immediate spread/fee hit protect the enlarged winner? A cushion is an admission calculation, not a guaranteed future profit floor. First prove this rule can bind on this parent.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN304 — Bank after observed deterioration, not every doubling

**Grid:** progress_window_minutes = [2, 4, 6]; bank_fraction = [0.5, 1.0]. 6 cells.

Leave the native runner intact until its option has reached twice the initial actual fill price. Then watch signed index progress over the specified completed-minute window. Only after two consecutive readings at or below zero, and while current executable campaign net is positive, request the bank fraction. Use floor(open_lots*fraction); a one-lot half sale is unavailable and remains a native runner. After a partial bank the existing stop can tighten but cannot loosen. Native stop, already-pending sale and session flat all take priority. All sales use later executable evidence; a peak never becomes a fill. This is conditional banking on a stalled winner, not another unconditional 2x target.

**Required comparisons:** L native runner; EN297 unconditional half/all banking; Fixed holding-time exit with the same observed exit delay.

**What it must teach:** Can observable deterioration distinguish a fading double from the rare continuing tail? Show best-day removal, saved giveback, lost upside and extra order fees by campaign.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN305 — Continue only if the remaining hold can pay

**Grid:** forecast_horizon_minutes = [2, 4]; uncertainty_multiple = [0, 0.5, 1.0]. 6 cells.

After eight minutes and an observed +50% option gain, estimate the remaining premium change using the same causal ten-minute local-response machinery as the cost gate: signed index/futures changes, option response beta, negative residual drift. Use only completed observations; record fit inputs and residual scale. Lower bound equals predicted additional proceeds minus uncertainty_multiple times residual standard deviation times sqrt(horizon), minus incremental sale-cost difference. The buy fee is sunk: never charge a new round trip to decide between sell now and hold. Two successive completed-minute negative bounds request a full exit. Missing or ill-conditioned fits keep native management and log UNKNOWN. Preserve all original stops, maximum 40 minutes and 15:14 flattening; this rule cannot extend the native lease.

**Required comparisons:** Native LEASE; Fixed two/four-minute post-arm hold; Sunk-cost double-charge diagnostic, never a nominee.

**What it must teach:** Does a causal continuation estimate preserve tail trades better than a fixed trail? Compare its recommendation with a simple past-change mean. Forecast error and action disagreement matter even if profit fails.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN306 — Remember a raw impulse until the regime confirms

**Grid:** cue_ttl_minutes = [1, 2, 3]; price_anchor = ['ORIGINAL_CUE', 'GATE_CONFIRMATION']. 6 cells.

Keep the canonical h3 raw-event generator unchanged and independent from admissions. Save raw events that occur while the state is UNCERTAIN, including direction, sigma, P0 and timestamp. At the first later transition to confirmed TREND within TTL, consider that cue only if its direction agrees with the causal ten-minute index/futures direction. ORIGINAL_CUE retains its original 1% limit; GATE_CONFIRMATION forms a new decision price only at the genuinely new state confirmation, and must also pass the fixed cost gate. No backdated entry. Drop opposite, expired and already-used cues. Give this auxiliary stream its own daily slot inside the shared cap so it cannot consume the canonical L slot; overlapping fills still require EN299 lifecycle support. Do not restart CUSUM after a veto.

**Required comparisons:** Canonical L; Same retained cue without a new state transition; Matched delayed canonical decision.

**What it must teach:** Are opportunities missed because signal memory expires before the regime becomes confirmable? Quantify the price paid for waiting. This is different from lowering the threshold, which changes later event identities.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN307 — Use OI only to judge the extra early scouts

**Grid:** oi_reading = ['FROZEN_EN87', 'OWN_STRIKE_EXCLUDED']; action = ['REQUIRE_AGREEMENT', 'VETO_OPPOSITION']. 4 cells.

Keep all canonical L entries untouched. For the additional h2-only scout, use the archived EN87 option-OI reading or the exact own-strike-excluded version. REQUIRE_AGREEMENT needs a positive side reading; VETO_OPPOSITION permits zero but rejects opposite readings. Both need valid fresh causally available OI; UNKNOWN admits no extra scout. Freeze the previous EN87 thresholds and aggregation instead of searching new ones. Scout initial cap is 1,250, one lot maximum, three-minute lease; strict same-side confirmation can promote management under EN301's no-add rules. No fictional fractional lot when unaffordable. NIFTY only; SENSEX without OI is NOT_APPLICABLE. Changes in OI do not identify who bought or sold contracts.

**Required comparisons:** Identical scout without OI; Canonical L unchanged; Activity-matched random-side veto; Archived EN87 reading and own-strike exclusion parity.

**What it must teach:** Can the weak option-market side information rescue additional early entries without deleting the original winning puts? If both readings produce identical actions count one effective experiment.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN308 — Charge the cost gate for the quantity actually planned

**Grid:** cost_quantity = ['ONE_LOT', 'PLANNED_SIZE']; hurdle_multiple = [1, 1.5, 2]. 6 cells.

Keep the two-minute cost forecast. ONE_LOT reproduces the current cost assumption. PLANNED_SIZE first calculates affordable whole lots under the unchanged initial cap, cash, depth proxy/actual depth and fee reserve, then evaluates forecast proceeds and complete buy/sell costs for that exact size. Fixed brokerage is charged once per actual order, not once per lot. Quantity and price must be solved consistently; no gate passing at three lots followed by an unexamined one-lot plan. Revalidate unsent orders if size changes. A partial fill already executed cannot be retrospectively rejected: charge it, cancel any remainder if required, manage the filled position. Separate proxy evidence from quote lifecycle evidence.

**Required comparisons:** EN287:0004 one-lot 1.5 hurdle; Fixed one-lot sizing; Common actual quantity on days both rules admit.

**What it must teach:** Is the one-lot cost gate unnecessarily rejecting an affordable multi-lot trade, or is the extra scale itself causing the apparent improvement? Preserve fees and report common versus exclusive admissions.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN309 — Check that the thesis survives until the order is sent

**Grid:** max_adverse_move_sigma = [0.25, 0.5, 1.0]; unsent_action = ['CANCEL', 'REDUCE_TO_ONE']. 6 cells.

Freeze direction, index/futures values, sigma, option P0 and 1% cap at decision time. Immediately before actual send, use the latest genuinely available fresh evidence. If signed index change is below minus the specified sigma or futures now contradicts direction, cancel the unsent order or reduce it to one affordable lot. Otherwise send unchanged. Never use a bar close learned after an assumed open fill. After send, a cancel request can race a fill; reserve remains until acknowledgment and all real fills enter the ledger. Evaluate native clock plus one/two-minute delays as stresses, with both revalidation and equal waiting without revalidation. Zero-delay minute cases may be structurally identical; label them, do not invent precision.

**Required comparisons:** Same send clock without thesis check; Same waiting time without selective cancellation; Activity-matched random cancellations.

**What it must teach:** Are cheap fills adverse selection after the underlying thesis has failed? Requires arrival timestamps. No inference about actual execution from a one-minute OHLC touch.

**Evidence:** QUOTE_LIFECYCLE primary; causal delayed minute proxy secondary, zero-delay may be inert.

## EN310 — Keep the core tail and fund one bounded satellite

**Grid:** tail_cap = [250, 500, 1000]; tail_exit = ['OWN_PREMIUM_STOP', 'CORE_THESIS_EXIT']. 6 cells.

Use the fixed EN297 cost-gate-OFF/HALF core: bank half the whole lots at 2x, with the remainder on native LEASE management. This explicitly introduces the bank; do not assume unmodified L already does it. Only after that actual partial sale has banked positive fee-net realized profit may one additional long OTM lot be considered. The remaining core runner is retained. Satellite full reserve must be <=25% of banked net, the tail cap, remaining day authorization and own cash. Choose the nearest further-OTM contract that fits, using only the archived quote universe, not an invented cheaper strike. At most one satellite per campaign. OWN_PREMIUM_STOP uses the inherited premium stop; CORE_THESIS_EXIT requests exit when the core's directional thesis/terminal exit fires, with a full-premium worst case reserved in both arms. Both flatten at 15:14. One-lot cores cannot pretend to bank half. Profits do not replenish the 10,000 daily authorization.

**Required comparisons:** Native core alone; Same banked core without satellite; Same extra paid risk in the core contract; Prior EN65 bank-and-rebet behavior as a separate archived comparison.

**What it must teach:** Can a small convex satellite add tail exposure without replacing the profitable core runner? Rare activation means inconclusive, not permission to increase the cheap-option budget.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN311 — Choose the added contract, not the whole entry again

**Grid:** added_strike = ['SAME', 'ONE_NEARER_ATM', 'ONE_FURTHER_OTM']; add_reservation_cap = [1250, 2500]. 6 cells.

Use fixed cost-gated L plus one paid add at 0.5R0. Buy at most one lot from the specified adjacent listed strike, same direction and expiry. If missing, stale or unaffordable, record no add; do not silently fall back to another strike. Preserve campaign R0 and original core stop/peak state; an added contract has its own actual premium accounting and inherited percentage hard stop, while campaign terminal exits liquidate every tranche. Assess both the policy's full opportunity set and the subset where all three candidates are available and affordable. Record equal-lot and equal-reserved-rupee views; inability to buy ATM is not evidence that ATM reduces losses. Quote depth and each contract's incremental costs are explicit.

**Required comparisons:** No addition; Same-strike addition; UPFRONT_PLUS1_V2 with actually matched affordable quantity; Common-affordability paired days.

**What it must teach:** Does the add need more directional exposure or more convexity? Previous ATM failures on other parents remain evidence; this is one bounded interaction study on the no-chase/cost-gated parent.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN312 — Risk from remaining wallet headroom

**Grid:** initial_cap = [1250, 2500, 5000]; headroom_fraction = [0.25, 0.5, 1.0]. 9 cells.

Use a matched L policy, no added rule, to isolate capital control. Protected floor F is the existing nondecreasing max(previous_F,22,000+0.25*max(peak_spendable_cash-30,000,0)). Start-day authorization D=min(10,000,floor(cash/3),floor(alpha*max(cash-F,0))). The initial order cap is the grid value further limited by D, pending commitments and cash. Peak spendable cash, sweep and F update only by the documented closed-cash boundary convention; pending exits and unrealized marks cannot replenish headroom. Keep the existing 50% cumulative-profit-peak sweep unchanged, with the vault never used to refill trading cash. No weekly reset or reset after a losing streak. Do not pool independent fixed-wallet days and call them continuous returns.

**Required comparisons:** LEGACY controller at each identical cap; Existing PROTECTED alpha=1 at each cap; Same policy and sizes under matched controllers.

**What it must teach:** Can fractional use of remaining loss headroom avoid permanent halt without granting a hidden top-up? Show gains forgone, halts and multi-expiry drawdown. A 10,000 day cap is not a 10,000 total drawdown guarantee.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.

## EN313 — Small robust composition, not a winner-of-winners

**Grid:** cost_gate = ['OFF', 'EN287_0004']; paid_add = ['OFF', 'GAIN_HALF_R']; headroom_fraction = [0.5, 1.0]. 8 cells.

A fixed eight-cell ablation: cost gate exactly two minutes/1.5; addition exactly one same-contract paid lot at 0.5R0; initial cap 2,500; protected floor as EN312. Do not feed the best thresholds from EN299-EN312 into this family after reading results. Under each alpha compare against L with the same capital controller, so a relaxed brake cannot masquerade as entry alpha. Also show original LEGACY behavior as an additional disclosure. Run ordinary/adverse/catastrophic, original and delayed entry/exit clocks, individual and continuous wallets. The primary objective is positive worst-mode continuous performance with tolerable drawdown, not the largest optimistic total. If no member survives, conclude composition failed; do not switch to a different historical scoring objective.

**Required comparisons:** All eight ablations; L matched separately at alpha=0.5 and 1; Legacy L and legacy component archives.

**What it must teach:** Do the small cost and paid-add leads survive together when the adverse wallet path is confronted, rather than hidden? At most two distinct forward registrations after all controls, never automatic promotion.

**Evidence:** MINUTE_PROXY; QUOTE_LIFECYCLE when matching evidence exists.
