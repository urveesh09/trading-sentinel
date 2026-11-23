# Implementation, capital and decision contract

This is a proposed research design, not a source-frozen trading implementation. Owner-authorized ceiling: **₹10,000 all-in per expiry day**, with initial spendable wallet₹30,000. The ceiling is shared by every parent, add, replacement, wing and index. It is not₹10,000 per trade and is not a target that every signal must consume. Production and the existing forward registrations remain unchanged.

## 1. Two independent constraints: cash and total day commitment

Maintain actual cash movements. BUY subtracts premium and its actual fee. SELL adds actual gross proceeds less its actual fee. No borrowing, margin, short inventory, transfers from other modules or vault access. Pending buys also reserve cash. A real sale may release cash, but **does not replenish the used day commitment** in this primary contract.

At every event enforce, in integer paise:

`committed = all filled BUY premiums + actual BUY fees + fixed SELL fees already charged + unused SELL-fee/rounding escrow + worst-case pending BUY reservations ≤ D`

Here D is the approved day allowance. Future sell-fee escrow covers at most one sell child order per purchased lot, including the possibility of one-lot partial exits, and necessary per-child paise-rounding slack. Actual variable sell charges must use the real schedule; the implementation must prove that nonnegative sale proceeds cover the variable part before funding those charges from the proceeds rather than the zero-recovery reserve. Otherwise reserve a valid upper bound and disclose the resulting size reduction. Actual cash/P&L always deduct **all** fees. A large profitable sale can pay larger variable charges without increasing the possible principal loss; do not incorrectly prevent that safety exit by charging its entire gross funded expense against a spent-risk counter. Do not copy a fee shortcut from the earlier small-book engine.

Canceling an unfilled buy releases only its pending reservation. Completing a sell releases unused **fee escrow**, not historical purchase commitment. Fees already spent never vanish. Failed/rejected submissions and broker-child partitions have distinct event IDs. A fee model or partial-fill contract that cannot enforce these identities makes the arm INVALID, not profitable.

Reserve every live long option as if its remaining premium can become zero. An intended stop, raised floor, favorable mark, profitable direction or “confidence” cannot release that reservation. Additional contracts always consume new day commitment and real cash. Realized profits can restrict a replacement's size (EN193), but cannot expand D. The fixed quantity/price/tax assumptions bound a **modeled** loss; this is not a claim that every real operational charge is known.

The default ceiling is fixed at the expiry day's opening boundary: `D = min(B×legacy_scale, floor_to_paise(opening_free_wallet/3))`, with B normally₹10,000 and the named lower values in EN186. Opening free wallet excludes swept money and any separately reserved carry; an unresolved carry blocks fresh campaigns until reconciled. During the day subtract every outstanding cash reservation before admitting an order. Do not recompute D from the smaller cash balance after buying options, which would retrospectively invalidate an already approved commitment. A recovery inside a day never increases D. The next expiry uses its own actual opening wallet and accumulated drawdown state. The exact₹2,500 archived reference keeps its original contract and is reported separately. Family195 explicitly tests its named alternatives.

The one-third guard matters after losses: before drawdown brakes, wallets₹30,000/₹20,000/₹10,000 have ceilings₹10,000/₹6,666.66/₹3,333.33. Repeatedly risking a fixed₹10,000 would instead mean50% and100% of those smaller wallets. Do not silently equate those policies.

## 2. Entry brakes and exit authority

Preserve the legacy absolute₹1,500/₹3,000/₹4,000 book drawdown steps with their0.5/0.25/halt scales in the primary track. Freeze its exact basis from the prior wallet implementation; continue reporting both closed and marked-liquidation drawdown. A₹4,000 admission halt does **not** prevent an already-open ₹10,000-risk position from losing more than₹4,000. Do not describe that halt as a guaranteed loss cap.

Add a separately labelled common admission guard to the new research track: once actual negative closed campaign outcomes for the day reach25% of the approved D, admit no further campaigns/adds/replacements. Do not offset those losses with another campaign's profit. Compare every new policy against the same guard, and retain a guard-off control where an apparent improvement depends on it. This soft guard cannot repair a gap in an already-open position.

At all times, safety exits, retries of pending liquidations and unresolved-exposure handling continue during every entry halt. Family195's proportionally wider book brakes are a **research alternative**, never a silent change to Production or to the primary control. No weekly/daily drawdown resets, deposits, martingale or loss-forgiving new wallet.

## 3. Campaign and inventory state machine

The old engine15/16 is deliberately a single-parent engine without additions. Do not bolt extra lots onto its weighted-average entry and assume its risk/cash logic remains valid. Implement an isolated research inventory/campaign adapter:

- At most two parent campaigns, three buy tranches per campaign and six BUY child submissions total per day, including rejected add stages and exchange-size child slices. A wing counts as a tranche. No unlimited cancel/retry loop.
- Each fill retains immutable lot IDs, original entry price/cost, fees, contract identity, completed-observation decision time and actual fill time. A campaign tracks realized cash plus executable remaining value; accounting must reconcile down to the lot ledger.
- Same-contract core/wing subgroups share one inventory and one market-capacity ledger. They cannot sell the same lot or reuse the same displayed size. Separate contracts still share one day risk and cash account.
- BUY reservations are recomputed at actual fills. A worse price can reduce quantity or reject the remaining order; it cannot overspend the registered room. Do not consume liquidity for an order rejected before execution. Partial buys charge the actual child orders only, with remaining cash/risk retained until cancellation is confirmed.
- Event priority: hard-flat/safety exit, pending sell/retry, cancellation of conflicting add, then a new add or campaign. A pending sell blocks new buys. Idempotent restart restores lot IDs, fee escrow, pending-order and depth-consumption IDs.
- Require whole lots; zero available lots means no fill. A one-lot position cannot sell a fraction. A missing quote/contract/fill is missing evidence, not a trade at a guessed price.

Original R used for confirmation/management stays fixed at the original core's actual reserve. Recompute a separate **campaign total committed exposure** after additions. Report both denominators; never make a mediocre gain look like a high-R win by ignoring the extra tranches.

## 4. Causal prices, larger-order capacity and clocks

Use only completed observations. A decision on minute k submits for the next eligible open or observed executable quote. Pending orders cannot fill before submission; incomplete current volume cannot inform earlier sizing. Actual elapsed minutes determine holding age, cooldown, proof windows and deadlines. Missing rows consume time. Bind each parent's entry and hard-flat clocks from the verified prior rules; do not extend a trading window to make a new add possible. Any dated venue close supersedes a later model flat time.

For the **normalized bar track**, preserve the parent quote/fee model and register capacity sensitivities at1%,5%,10% and20% of volume. Select requested size from information already complete; any use of eventual fill-minute volume is an explicitly ex-post participation proxy, not evidence of executable opening liquidity. Share that capacity across every fill at the same contract/time/side. No multiplier may create additional independent volume. Report which financial gains disappear as participation tightens.

For the **quote track**, buy at available asks and sell at available bids, walking dated whole-lot depth and counting each consumption once. Preserve latency, stale/missing quotes, child-order charges and unfilled exits. A displayed order book and subsequent prints do not prove our paper order joined the queue. There is no passive-fill credit in this design. Current verified exports contain only one expiry, insufficient for financial qualification or a new multi-lot executable-profit claim.

Freeze ordinary/adverse/catastrophe scenarios, one- and two-minute entry/exit delay and ±one/two-tick threshold perturbations. An adverse scenario may produce a better management branch; it is not a mathematical bound. Second-level timing cannot be inferred from minute data. Explicitly retain unresolved full-premium writeoffs separately from actual fills or sampled settlements.

## 5. Same-risk comparisons and evidence limits

First reproduce the previous source/result contracts, including corrected diagnostic native runner clocks and all candidate/control ledgers used as parents. Preserve exact legacy-clock references separately. Then establish matched higher-ceiling references before evaluating a new mechanism. Source/rules must disclose every override of `day_budget`, `max_lots`, `slots`, `parent_cap`, `max_parents`, `max_intents`, tranche caps and fixed cash-room constants.

Required tracks for every new policy:

1. Original₹2,500 reference and its exact historical executor, explicitly separated from normalized strict references.
2. Same new day allowance, cash fraction, brakes, entry guard, quantity/contract and native management where feasible.
3. Same day allowance with simple static sizing; same actual deployed spend/quantity comparisons where whole lots allow, with mismatches disclosed.
4. Independent-session P&L and one chronological wallet, with identical50% profit sweep. `wallet + vault − initial_cash` must equal total net; swept money cannot fund entries.

The main old dataset is197 NIFTY and63 SENSEX sessions;24 older SENSEX transport sessions remain separate. The covered main union has260 nonoverlapping dates and is **not complete market history**. No missing day is inserted as a zero-day success. Exact dated lot/tick/freeze/cost evidence is unavailable in the normalized archive. Do not substitute today's contract lot size over past prices. Dated exact and executable tracks remain unavailable where evidence does not exist.

## 6. Preflight, bounded grid and decision rules

Before financial results, save effective configurations, sources, data/date manifests, dependencies, arms, costs, execution/cash/control contracts and the finite156-cell registry. Verify distinct signatures. Report inert axes and causal trigger counts, especially one-lot splitting, same ATM after clipping, BANK_ALL hysteresis aliases, unavailable wings and reused lot caps. Do not relax support thresholds after seeing money; mechanical success and financial support are separate outcomes.

Support for management families187/188/189/191/193: at least ten changed, funded activated management states over ten distinct sessions and at least two years. Other families require at least20 changed funded campaign outcomes over at least two years. More buys within one parent, aliases, controls and scenarios are not new independent observations. These floors govern development nomination, not whether a well-documented slot is considered completed.

After parity/preflight, commit the complete implementation freeze before scoring. Score each fixed cell once with immutable checkpoint/start receipts. Preserve any stopped/failed run. Correct a demonstrated defect in a versioned, explicitly registered audit; never silently tune financial rules or overwrite earlier source/evidence.

For a **development nomination**, require all accounting/causality gates; positive ordinary/adverse chronological net; no book halt; improved independent paired net and chronological net versus the stronger same-risk parent; marked adverse drawdown no worse than that parent; positive total net and paired improvement after removing their respective best day; nonnegative recent40-session paired gain; positive one-minute-delayed paired gain; and at least two thirds of immediate one-axis neighbors improving against their own matched controls. Report two-best-day removal as well. For numerical axes, neighbors are adjacent levels only. Do not convert those descriptive neighborhood checks into calibrated significance.

Raw cash gains against a smaller old position alone are CAPITAL_SCALING. Larger net with materially larger risk is CAPITAL_RISK_TRADEOFF. Risk-only protection is PROTECTIVE_RESEARCH, not a profitable replacement. Too little support is INCONCLUSIVE. Unsupported inputs are UNAVAILABLE. Any accounting/clock/data defect makes the affected comparison INVALID. A tested losing mechanism is FAIL. Keep all these outcomes in the anatomy.

At most two unique development nominations across all ten families, deduplicated by actual funded trade/event paths. Rank passing nominations by paired improvement with the best improvement removed, then smaller marked drawdown, then stable ID. All current history has been studied; **no historical winner qualifies for real capital or a forward registration automatically**. A future source/date registration is still necessary.

## 7. Implementation files and acceptance checks

Use a fresh run folder such as `2026-11-23-expiry-en186/` with versioned `round17`, `families17`, `inventory17`, `risk17`, `engine17`, `policies17`, `manage17`, `run17`, `evaluate17`, `verify17`, `report17` and focused tests. Reuse prior pure entries, selectors, fee functions and managers through explicit adapters; use the corrected manager16 where applicable. No runtime import with scheduler/broker/Telegram side effects.

Acceptance must include: exact no-add parity; one/two/many-lot and tick rounding; all-in10k reserve at full-premium loss; partial fills and per-child fees; add cancellation when an exit wins; a winner that gaps to zero after adding; same-quote consumption across legs/restart; no premature cash-floor credit; unchanged original R versus campaign exposure; pending order restart and duplicate receipt; crossed target/arm threshold traces; current-cash fraction after losses/sweeps; book halt with exits still operational; unavailable dated contracts and quote coverage; independent money and selection audits; fresh-process highest-wallet and alias reruns; portable ledgers and manifest restore.

Deliver complete per-cell/event archives, component ledger, branch support, year/recent/tail/capacity reports, cash/vault/drawdown paths and plain-language lessons. Refresh the guide/active plan/checklist and atlas with implementation commits; immediately verify consistency afterward. No Production changes or promotion are part of this plan.
