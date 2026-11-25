# How to develop and independently review an expiry family

## One family, one question, finite variations

Start from the relevant HISTORY chapter and the exact frozen reference. Write the mechanism and its counterfactual in plain terms: what information changes, what action changes, and why it might pay after costs. List the prior failed relatives. A changed threshold alone does not establish a different family. The next proposal has 66 declared primary cells; identity/control/stress rows are additional, not hidden strategy variations.

Before touching implementation, create the next run folder with PLAN, data inventory, parent IDs, axes, comparator identities, clocks, cash/risk contract, acceptance checks, rollout/rollback and remaining work. Mark unavailable scopes before scoring. If the parent engine is corrected, register that correction separately and rerun all affected controls consistently; never silently repair the candidate only.

## Concrete implementation sequence

1. Record interpreter, branch/SHA, full dirty status and indexed-file hashes. Read guides and applicable skills. Resolve all required local archives; missing files are a blocker to that comparison, not a reason to manufacture historical data.
2. Keep old folders immutable. Use unique `round30`, `signals30`, `hooks30`, `families30` module names and a new cache. Assert each engine hook replacement occurs exactly once. Absent-family settings must be the ancestor identity.
3. Generate stable IDs from the finite grid. Serialize all effective settings, parent source hashes, data hashes, lot/fee rules, controller, sweep, expiry/calendar, warmup and strategy clocks. CLI defaults must not choose a different time stop or exit family.
4. Reproduce full records, not just totals: fills, charges, decision IDs, inventory, exit reasons, marks, reservations and chronological wallets in each supported model. Include both L and P21 if the family touches their shared state. Count aliases and controls explicitly.
5. Write synthetic and real-tape mechanics tests for the new transitions. Future truncation/perturbation must not affect earlier decisions. Test all indices, reduced budgets, ordinary/adverse/catastrophic and initial/add/delay arms. The round-29 retained-plan failure illustrates why one happy-path test is insufficient.
6. Run phase zero without returning P&L: stage counts, missing inputs, independent days/episodes, direction/contract coverage, affordability, triggers, changed actions and aliases. Suppress money at the function boundary, not just terminal formatting; do not inspect internal monetary totals during a counts-only smoke test.
7. Commit source, registry, all effective settings, data bindings, tests, phase-zero counts and the executable freeze. Verify source and index hashes against working bytes. The proposal is not this freeze. A support-only amendment gets a reason and a new frozen version before scoring; no threshold tuning after money.
8. Score once into a fresh immutable location, recording start SHA and true exit status. Preserve interrupted attempts and checkpoints. Fix only a demonstrated bug, with regression test, amendment and new source freeze; retain the old failure. Do not rescore a valid strategy because the result disappoints.
9. Independently reconstruct every ledger. Recompute fees from the declared rate/contract specification and actual order IDs, premium/inventory/cash, worst-case reservations, marks, shared depth and wallet-controller/sweep/floor paths. Separate signal-predicate code should rederive inputs. Document any reused calculation rather than calling it independent.
10. Fresh-process rerun a preregistered sample across all families, controls, both indices, empty days, funded days and failures. Restore/hash every archived ledger. Run and record the entire registered stress coverage; distinguish full-cell panels from sampled secondary tests.
11. Publish every cell and failure, changed-campaign anatomy, lessons and a provenance manifest. Update shared guides/plan and regenerate the atlas when source declarations change. Immediately after each commit, verify documentation and plan consistency. Do not push another agent's commits as a side effect.

## Causal market and order clocks

Decisions use information received by that moment. Minute close decisions cannot fill at that same minute's open. A directional-change extremum may be stored earlier, but its reversal is known only at confirmation. No centered indicators, future daily labels, complete-day volatility, future-best strike, forward-filled missing quote or retroactive trade admission.

An accepted order is not a fill. A pending order reserves capital and its slot until fill or confirmed cancellation. Depth/quote quantities are consumed once across campaigns and restarts. Partial fills retain actual positions and per-order fee identity. A cancel acknowledgement racing a fill cannot erase the fill. In bar proxies those races are unsupported, not secretly instantaneous.

Keep quote exchange time, source observation time, receipt time, decision, send, arrival, fill and cancellation separate. Record latency sensitivity at realistic seconds when packets support it; whole-minute arms are coarse stress, not a measured live delay. Sparse futures trades do not imply a new futures quote every second. Do not loosen a freshness threshold because performance improves.

## Cash and risk identities

Use integer paise in the independent ledger. Each buy pays premium plus charges. Each sell realizes actual proceeds less its order's charges. Full-premium reserve plus entry and maximum exit charges must fit own cash and unspent day authorization. Sale profits do not refill the day's spent risk allowance. Stops and profit floors are intentions, not guaranteed execution prices.

Maintain pending, filled, sold, unresolved and assumed-settlement states separately. Entry halts never halt exits. No invented bid or auction sale after contract close. Preserve the earlier 15:14 flattening request or tighter dated rules. Treat unresolved full possible loss honestly; report assumptions separately from fills.

PROTECTED currently uses a nondecreasing floor `max(previous_floor, 22000 + 0.25*max(peak_spendable_cash-30000,0))`, plus `min(10000, cash/3, cash-floor)` admission. The legacy path uses its archived drawdown scales and ₹4,000 halt. Use actual frozen code for rounding and sweep. The 50% sweep protects a peak fraction of cumulative profit, not half of each winner; cash, vault and combined net must all reconcile. A protected controller changes drawdown and opportunity access, not just reporting.

## Mandatory report columns and controls

Give index, date and year, including zero/missing days; raw cues, routable plans, intents, accepted/pending/partial fills, campaigns and funded dates as separate units. Report gross, all fees, net, worst premium exposure, settled/unresolved/assumed cash, wallet/vault, closed and marked drawdown, first halt, zero-budget days and 2026 continuity under each model.

Show all cells versus the declared comparator, common and exclusive filled trades, saved losers, removed winners, changed size/price/exit, new winners/losers and displaced signals. Remove the best one and two expiry dates as sensitivity diagnostics, not a rule to cut future winners. Never sum standalone index wallets as BOTH without a real chronological shared account.

For new signals, include deterministic fixed-seed random-side/time/activity controls with matched opportunity and capital rules. Preserve native-size and fixed-one-lot views to separate entry selection from sizing. For exits include fixed-time contrasts and the original safety ladder. For additions include a genuinely affordable upfront exposure control and both capital controllers. Deduplicate exact aliases before inferential screening.

Stress ordinary/adverse/catastrophic fills, initial/add/joint/sell delays, wider spreads, lower participation, gaps, missing quotes, no exit and restart/cancellation boundaries. For quote-only scope without packets, publish UNAVAILABLE rather than a candle P&L under a quote label. For dated lots without verified masters, publish missing date/contract coverage.

## Evidence and inference

All current minute dates are exposed. Newly downloaded finer bars for the same known winner are not automatically an untouched market regime. Chronological selection on previously examined years is still development. A whole-day oracle can explain missed opportunities only if named NON_CAUSAL_DIAGNOSTIC and barred from selection.

Within-family variants are correlated. Daily/campaign observations overlap; resample at appropriate expiry/week groups, not millions of ticks as independent trades. Predeclare any screening statistic and examine its skewed-null calibration. Family-max corrections do not erase selection over the prior 300+ families. If only two campaigns change, say INCONCLUSIVE; do not lower support after scoring. A lack of significance is not proof no edge exists, and a tiny p-value from exposed selections is not forward qualification.

Use the existing testing playbooks as historical examples, while applying later expiry corrections: [RESEARCH_TESTING_METHOD](../../../RESEARCH_TESTING_METHOD.md) and [prior expiry protocol](../2026-11-24-expiry-en299-proposal/PROTOCOL29.md). Do not blindly rerun old `prepare`, `score`, `report`, `--receipt` or generator commands in a sealed completed folder; many write files even when they appear read-only.

## Deliverable to the independent reviewer

Provide PLAN/IMPL, grid/effective configuration, source/data freeze SHA, started/completed receipts and true process outcomes; test/parity/stress/archive evidence; all-cell/year tables; independent verifier and its exact scope; COMPONENTS/ANATOMY/LESSONS; missing-data ledger; unchanged Production/runtime status; Git commit/push/deployment status; and any skipped requirement or recovered failure. The reviewer should be able to choose a cell and rebuild its story without trusting the chat summary.

Forward testing and live promotion are separate decisions. A future candidate should have fixed identity, date of registration, execution model, comparators, minimum support and stopping rule before the next results are read. Never modify EN55, EN87 or another existing registration retrospectively to adopt a promising component.
