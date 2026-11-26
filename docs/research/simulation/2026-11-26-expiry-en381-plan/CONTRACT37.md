# Common contracts for the thirty families

These are mandatory implementation rules. Counts and availability can resolve mechanical ambiguity before money; no developer may silently choose a policy, feature, source universe or a better-performing fallback.

## 1. Repair and establish the comparison before the new families

Create a new research folder, not edits to round 36. Reproduce its actual B, L, E03.2, P21, V0 and controller references. Add a separate intended-policy repair lane for EN376–EN378: explicit entry policy, explicit held policy, support-before-action, and independently checked model decisions. This prerequisite is not claimed as thirty new strategies.

Each effective action contains `source_id`, `decision_event_id`, `contract_id`, `entry_policy_id`, `management_policy_id`, `quantity_policy_id`, `cost_schedule_id`, `clock_id`, `controller_id` and `model_vintage_id`. Unknown required fields are fatal at registration; no fallback to LEASE because a key was omitted. Round-36 reproduction deliberately uses its original semantics and remains distinct.

Separate a historical reconstruction with dated lots/charges from the normalized 65/20-lot research world. The old panel does not contain a verified dated contract master. Reproduce it as declared; do not claim broker tradability. A newly downloaded master or changed fee schedule is a new evidence version, never a silent parity repair. Use official dated sources for statutory changes and the actual account tariff for brokerage. An executed order may have many fills: charge order brokerage once per executed order ID, not per exchange fill. Distinct exit orders each incur their own fee.

## 2. Data tiers and scope

- **M:** existing sealed index, futures and option minute tapes. Signals can use completed observed minutes only. Displayed spread/depth is unavailable; fills retain named bar proxies.
- **Q:** genuine received quote/depth snapshots with exchange and receipt timestamps, sequences and contract mapping. One-second trade bars are not Q.
- **BASKET:** historical membership and weights known on each date, component prices and receipt timestamps. Require at least 80% known index weight for a basket decision; report 60% sensitivity separately. No current weights projected backward.
- **NEWS:** official event/publication time plus demonstrable first receipt, exact original payload and revision history. A present-day article timestamp does not prove historical availability.
- **FULL:** genuine pre-13:00 warm-up, futures, option and index coverage for the proposed morning action. Partial afternoons cannot test morning trades.

This proposal grants no new downloads or Production exports. Inventory already permitted Dev evidence first; ask for missing evidence through its applicable acquisition workflow. Preserve requested dates, missing windows, unavailable contracts and nontrading sessions. A family awaiting data is BLOCKED_DATA, not a strategy failure. No late-arriving quote is backdated into the signal.

Q statistical/model work requires at least 30 independent, usable prior expiry dates per index; 10–29 dates permit descriptive mechanics-only results. Fewer than 10 dates: unit tests and named case studies, no fitted trading learner or aggregate edge claim. These are support classifications, not a claim that 30 dates prove skill. Basket/news methods need at least 30 prior usable event dates before fitting; pooled microseconds do not substitute for independent dates.

## 3. Source clocks, episodes and signals

Unless a family says FULL, use M decision clocks from 13:00 to 14:45 inclusive. Every minute is a possible observation, not a mandatory order. Source threshold crossings start episodes. One attempt per episode; rearm after five observed minutes without its condition. Default cap: two funded campaigns/day, one active campaign, five minutes after closure before new admission. Blocked events stay in the opportunity ledger. EN409/410 alone vary account scheduling.

Compute lagged scale `s20` from RMS of the preceding 20 valid one-minute index increments, excluding the current increment; at least 16 observations and known endpoints are required. `zH = (X_t-X_(t-H))/(s20*sqrt(H))`. `ERH` is absolute H-minute displacement divided by summed absolute one-minute increments. A direction sign must be frozen with each entry. None of these scales uses a full day's future range.

Time-of-day baselines are medians from the last 30 earlier usable expiry dates in the same clock's +/-5-minute bin, at least 20 dates. Missing OI/volume/quotes are unknown. Futures contract rolls use dated identity; no jump across two contracts is a market signal.

Do not add a universal hard filter combining every idea. A source is a finite state machine with an explicit reason for entering, invalidating, rearming or abstaining. Different causal states can use different admitted actions. Rules protecting funded positions always outrank new admissions.

## 4. Fixed source controls and default policies

**B_SOURCE/B_LEASE:** bind the exact ancestral source and settings that reproduce `REF34:B`, tracing back through `REF32:EN319:0007`. Keep its real original entry, additions and exits in the reference. **L_SOURCE/L_POLICY** is separately bound. Neither is E03.2 or V0.

For new sources EN381–400, isolate entry information initially:
- at most one long option position per campaign; no additions;
- original 2,500-cap contract picker, fixed at the decision; forced alternate contracts require their named family;
- one-lot and actual-whole-lot results both shown;
- two explicit evaluation policies, not hidden defaults:
  - `BASE_LEASE37`: copy the exact B **management** parameters/safety/renewal behavior, with additions disabled, on the new entry. List effective parameter values and test the new source's supplied metadata against this policy;
  - `H20_SAFE37`: original B hard safety plus no renewal, request sale 20 minutes after actual fill, or at 15:14 if earlier. No fixed +50% target and no claimed optimal horizon.
- Primary source comparison is the same family cell under BASE_LEASE37 versus B on the same calendar. H20 is a predeclared secondary contrast. Family cells explicitly carrying a horizon use H_SAFE37 at that horizon, with BASE_LEASE37 retained as a secondary control.

The registry expands these mandatory policy contexts and controls before the executable freeze. A proposal cell is not a ledger count. No model can inherit V0 exits merely because it used V0 entries. Borrowing B's management must not borrow B's historical admission decisions.

## 5. Contract, economics and fill contracts

At each decision, seal the specific contract and purchase cap. Default purchase cap is 1% above the observed decision ask proxy; Q uses actual displayed ask and whole-lot depth. M limit lives for the next two observed minutes; Q TTL is 15 seconds. A cap is never raised just because an unfilled trade later wins. No resting bid-touch fill is assumed.

If the original picker returns none, count NO_AFFORDABLE_CONTRACT. Never substitute a favorable strike discovered later. At most the original, one nearer and ATM can be considered by explicitly declared selection families, each with its own action label. Missing identity or exit observations remain unknown/unresolved, not an invented zero-loss sale.

Pre-trade accounting uses exact buy costs, all modeled exit-order fixed fees, quantity, tick rounding, participation/depth and full-premium reserve. Option payout is approximately `quantity * price_move - entry/exit_costs`; the **forecast** must cover all of those, not just call the index direction correctly. For illustration, 65 units moving 0.50 earn 32.50 before charges, less than a roughly 49 round trip. This explains why indiscriminate short holds fail; it does not prove every 20-minute hold is profitable.

Ordinary/adverse proxies are **different fill-and-action paths**. A harsher fill may refuse a losing order and therefore improve the overall book. Report both full paths AND common-filled, fixed-contract/fixed-quantity comparisons. Do not train on “adverse” as if it were an action-wise lower bound. A robust source must pay under both models; shared-filled deterioration and the price of missed winners are separate outputs.

M decisions use completed bars and later executable observations. Ambiguous stop/target ties use loss-first; also report alternative tie bounds. Q decisions wait for receipt, feature completion, computation delay and later observed depth. Reused displayed liquidity is debited across orders/restarts; quote freshness does not establish queue priority. No interpolation creates quotes or triggers.

## 6. Forecasts and labels

The target is an **action-specific net payoff distribution**, conditional on the exact source, contract, quantity, entry cap, policy and horizon. Predicting return sign, realized volatility or probability of an event is intermediate evidence only. Do not choose the training universe by whether a future exit happens to exist.

Use five disjoint outcomes: NOT_FILLED, PROFIT_EXIT, SAFETY_EXIT, TIME_EXIT, FUNDED_UNRESOLVED. Every label records buy and sell decision/fill times, fee order IDs, quantities, gross receipts, fees, net, path drawdown and causal target identity. A funded unresolved action is bounded at full premium debit plus incurred costs in the conservative financial account, separately labelled from a fill. Entirely unavailable future paths get an explicit missing-data bound; excluding them cannot establish unconditional profit.

All held-state targets must come from the policy/source domain where they are applied. At state t compare SELL-request-now with HOLD under the actual remaining safety/hard exit, both using later executable fills. Entry fees are sunk for this comparison. Recompute actual requested quantity and its exit fees. Do not treat a sell at current marked bid as guaranteed or reuse a V0-held-state model on B without an explicit transfer control.

Use earlier-date expanding or rolling fits, never bar-wise random train/test. Primary training: previous 60 expiry dates, older 50 fit and recent 10 calibrate, requiring at least 30 fit and 10 calibration dates. Models are not refit within the test session. Normalize and select features using fit dates only. Purge action overlaps at fold boundaries; group both rights/strikes and all states from a date. Calibrate held heads on separate dates in their own domain, not on the in-sample states they predict.

New feature blocks must demonstrate positive top-ranked **net** payoffs under both fill models before quantity/confidence allocation. Report underlying directional skill, payoff ranking and funded policy separately. A better Brier score with losing top actions is a failure of the monetary objective.

The whole test day's top quintile is a retrospective **ranking diagnostic**, not a tradable admission cutoff: later feature rows were not known at an earlier clock. Real-time score thresholds must come from the earlier calibration block, conditioned only on currently known clock/state. Choosing today's best forecast after reading all of today's forecasts is lookahead even if its return labels were hidden.

Model support is checked before every rounding/action branch. At least 300 fit actions on 30 dates and positive/negative funded outcomes on five distinct dates each for a generic fit; a conditional leaf/expert requires 100 observations on 10 dates or falls back to its registered pooled control. Rare tails are not declared supported by ten rows from one day. Unsupported = unchanged registered policy or cash, explicitly selected in the registry; never an accidental SELL.

## 7. Capital and the user's permitted risk

Opening own cash 30,000. Initial research cap 2,500; capital-family choices can raise it, and maximum campaign full-premium-plus-fees reserve is 5,000 initially. A later paid addition can use remaining session headroom. All initial orders, pending orders, fills, additions and failed-exit fee reserves together consume **at most 10,000** for the session. Sell proceeds and intraday profits do not replenish consumed risk. No option shorts, futures positions, borrowing, margin-funded legs or top-ups. Futures are signal data only.

Stress assumes premium can go to zero; a stop does not shrink required admission reserve. A larger lot count is never justified by a self-described “confidence” number without calibrated, independent action-payoff evidence. Initial allocation 5,000 plus add 5,000 is an upper bound, not the default.

Keep LEGACY permanent-halt and PROTECTED22 controls. PRIMARY historical research floor 22,000 yields only 8,000 opening usable risk. In EN407–410 additionally test AUTHORIZED10 with a separate 20,000 protected floor and otherwise identical ratchet/sweep mechanics. This research floor does not reset after losses or weekly, does not replenish spent capital, and is not a Production setting change. Continue all exits during every entry halt.

The existing 50% profit sweep is reported as wallet cash and swept vault separately. Account wealth = wallet + vault + marked open assets - pending fees; do not call gross turnover wallet growth. Deposits/top-ups remain zero. If the floor leaves no buying room, the account waits; this is not a failed signal or a fabricated later trade.
