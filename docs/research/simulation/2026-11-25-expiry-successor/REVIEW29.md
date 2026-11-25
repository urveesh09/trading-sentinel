# Round 29 independent targeted review

Reviewed against Dev `eb5f06ea`, the 29b source freeze and the local hash-indexed archives on November 25, 2026. No new strategy was scored. This review supports the principal numerical claims and the conclusion that no robust successor was established; it corrects several overbroad descriptions.

## Checks actually repeated

- `python -B test29.py`, without `--receipt`: all **21 checks passed** again. The original receipt was not overwritten. This script prints its verdict but does not guarantee a failing process exit on failed assertions, so inspect `TEST29 PASS 21`, not exit code alone.
- `python -B review_round29.py`: source/import/effective-setting freeze checks pass; **345 of 345 ledger file hashes** match; **nine selected ledgers**, **8,833 daily records** and **2,152 cash events** reconcile in a separately written cash/inventory/sweep check. [Receipt](review29.json).
- Read the implementation, source hooks, scorer, evaluator and verification receipts. The existing larger rebuild/stress/archive counts remain the previous developer's receipts; this turn did not rerun every predicate, stress panel, all financial scoring, fee repricing or the full application suite.

Hash agreement proves artifact identity. The arithmetic recheck does not establish that minute fills, normalized lots, quote availability or sampled market regimes match actual exchange execution.

## Headline rows reconcile

NIFTY, exposed history, rupees net of modeled fees. Continuous 2026 follows the account from the original cohort start.

| Row | Fresh adverse | Fresh ordinary | Continuous ordinary | Continuous 2026 adverse / ordinary |
|---|---:|---:|---:|---:|
| L | 34,454.15 | 29,466.96 | 29,466.96 | 4,351.91 / 1,994.49 |
| EN313:0008 protected C+A | 35,716.99 | 31,426.08 | 31,426.08 | 5,368.06 / 3,962.03 |
| EN302:0006 same C+A, legacy | 35,716.99 | 31,426.08 | 26,213.14 | 5,368.06 / −1,543.18 |
| EN305:0001 hold-value exit | 36,264.17 | 31,299.69 | 31,299.69 | 5,500.20 / 3,155.76 |
| EN304:0004 stall exit | 36,656.67 | 31,701.91 | 31,701.91 | 6,622.55 / 4,297.56 |

The legacy C+A ordinary account first records zero budget on March 2, 2026 and has 35 zero-budget sessions in 2026. The protected version has none. This is a meaningful correction to capital continuity, not new forecast information.

## Corrections and qualifications to carry forward

1. **Portfolio halt date depends on model and quota.** For EN299:0005 / REF29:LV2_5000, the adverse wallet first halts **March 7, 2024**, while ordinary first halts **February 22, 2024**. The broad claim that both arms halt February 22 is inaccurate for this quota. Both do miss March 28's large winner. Do not overwrite frozen results; use this disclosure in the next report.
2. **Campaigns are not dates.** L has 20 adverse campaigns on **18** NIFTY expiry dates over the 197-session cohort. In 2026, ordinary has eight funded dates and adverse four. A statement that it trades 20 expiries conflates units.
3. **SENSEX is not uniformly negative in every model/control.** L is −₹3,478.73 adverse but **+₹2,416.67 ordinary** over all SENSEX history; both 2026 figures are negative. The ₹1,250 control is +₹2,835.36 adverse / +₹2,891.29 ordinary, from **one funded date**. That control is neither a reliable successor nor merely the same four losing trades scaled down: affordability changes admissions. Preserve the exception instead of saying every possible L-based row loses.
4. **The reported significance failure is a screen on exposed history.** The daily bootstrap and family sign-flip do not correct for the entire multi-round search or prove exchange profitability. A positive future screen would still require prospective evidence and execution support.
5. **The freeze was not fully blinded.** Adverse totals appeared before the freeze; IMPL29 records that no rules changed afterwards. It says twelve configurations but its explicit list contains thirteen IDs; the original exposure log is not present among the archived local log names, so the exact preview count needs clarification. The first score then aborted on a mechanics path before its ledgers were reportedly read, followed by a versioned 29b fix and new freeze. This is transparent recovery, but the run is not equivalent to an entirely unseen, never-previewed experiment.
6. **Stress coverage has boundaries.** The prior panel covers 15 central cells and comparators, rather than every cell in every stress. Primary arms carry ordinary/adverse/catastrophe and delays; do not generalize sampled secondary stress coverage to the entire registry.
7. **Quota expiry is inherited behavior, not a desired universal contract.** EN292's stream quota stops binding at 14:30; the overall day cap remains. EN299 retained it to isolate concurrency. A permanent stream-quota proposal and that inherited arm are different experiments, now explicitly separated in EN320.

## Why the round did not produce the hoped-for successor

The main ceiling is opportunity selection. Most families modify sparse L entries rather than create new ones, and the 2026 improvement still comes from March 2 and September 1. Some rules cannot act, some remove both useful and harmful exposure, and several attractive fresh-session trades occur after a chronological account has stopped. New parameters cannot turn those different limitations into forecast skill.

There was hope: no-chase, protected continuity and selective profit management all yield useful, reproducible development observations. The mistake would be promoting those observations into a claim that a new strategy earns regularly. Each improvement is small relative to the tail concentration and execution assumptions. Available evidence does not support a promised return on every expiry or a loss-free long-option system.

The next plan therefore spends its first four families on explicit new causal event sources, retains two promising exits as fixed components, and tests the capital/execution explanations with proper controls. It does not repeat another broad sweep of loss-stop percentages on the same 20 campaigns.
