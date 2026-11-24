# EN246–EN260 implementation and study plan

Owner authorized implementation and comprehensive offline testing of the proposed families after
review commit3dc0eeb2. Work is Dev-only, no deployment, normal F&O/runtime changes, provider calls,
broker/Telegram access or Production exports. Preserve all other working edits.

## Problem and files/contracts

Implement the 100 registered variations plus controls in isolated research modules. Reuse frozen
round22/23 money, costs, picker and actual strategy/management functions where supported. Validate
the native seconds bridge explicitly; minute experiments and genuine seconds experiments are
different evidence. Full-depth execution in EN259 remains unavailable without actual depth.

Source/data proposal: ../2026-11-24-expiry-en246-review/FAMILIES_EN246_EN260.md.
Data: existing NIFTY197/SENSEX63/BOTH260 exposed minute tapes and owner-supplied full-seconds ZIP,
hash25bb674de26291816bebacec4be0b19510f76bc331578108cd17bc01626a9508.
No acquisition. Nov17 is development; Nov9 partial; Nov23 SENSEX non-expiry is excluded from expiry
money claims. Nov19 SENSEX/Nov23 NIFTY outcomes remain reserved until a separate committed freeze.

## Explicit implementation decisions before results

- EN246 uses the exact minute CUSUM/router and optional direction/TTL logic on old cohorts.
- Native five-second signals cannot be backtested on interpolated minute data. Where a separately
  labelled minute analogue is scientifically meaningful, freeze its effective settings and identify
  collapsed/inert sub-minute variants before money. Never pool analogue and native-second results.
- Reproduce old full records with features off, then test native clock/fee/inventory functions on
  synthetic tapes. Bind any supported minute-to-seconds management translation and parity limits.
- The native contract is BAR_LIFECYCLE with modeled fills, never quote/depth fidelity. Dated lot/
  fee/master arm is unavailable without sufficient official metadata; normalized parity is separate.
- Rs30000 initial, Rs10000 aggregate gross premium-plus-fee commitment maximum, actual cash and
  pending reserves binding; no unrealized credit/recycling; retain50% sweep. Exits survive entry halts.
- Legacy controller primary, protected22000/0.25 matching diagnostic separate; no operational brake
  changes. Default2 campaigns/6 submissions/2 adds; EN255 varies campaign count as proposed.
- New setup primary exit is existing lease runner; fixed EARLY is an ablation. Preserve parent sleeves.
- Primary reserved-date question fixed now: EN247 central W10/age300 native5s, no adds, original picker,
  lease exit, versus explicit reference books. At most this one mechanism is scored on the reserved
  dates; no grid selection on their outcomes. These dates have unverified prior external exposure and
  cannot provide qualification given their tiny support.

## Acceptance and validation

1. Freeze source/configuration/data and effective missing-data/clocks before any new financial score.
   Register full grids/controls and unavailable cells; commit freeze with shared guide/plan update.
2. No-lookahead/truncation/perturbation tests, inclusive/exclusive cutoff tests, state age/direction,
   supported gaps, partial fill/stop priority, fees, pending and cancellation, max commitment, restart.
3. Phase-zero every rule/subcomponent: opportunities, missing input, intents, affordability, funded
   campaigns, aliases, support. Counts only, no price/P&L summary. Unsupported is not zero performance.
4. Score once per frozen question. Preserve failed/invalid runs. Separate independent-session, legacy
   and protected continuous wallets. Restore delay/capacity/spread/gap/partial/crash stress evidence.
5. Independently reconstruct raw event cash, fees, inventory, marks and wallet paths; independently
   recheck causal signals, rerun selected full records in fresh processes, hash/archive local ledgers.
6. Recompute frozen screens, provide matched-control/component/year/2026/tail/coverage lessons,
   ANATOMY24 and final report. No test or in-sample improvement is called a qualified strategy.

## Rollout / rollback and remaining work

Research-only; no migration/configuration impact. New adapter/source/receipts stay in this folder;
large raw data/ledgers under ignored _local. Update required shared docs at each implementation
commit, regenerate atlas and immediately verify documentation, old freezes and preserved working
tails. No push: branch carries other agents' local commits. No Production change.

Remaining: implement, test/parity/counts, freeze, score development, verify, then frozen reserved-date
study, stress/independent rebuild, archive/report and immediate commit consistency verification.
