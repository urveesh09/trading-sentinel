# Developer handover:next fifteen expiry families

Proposal EN366–EN380, prepared November26,2026 from completed52a96593.
No strategy implementation, new backtest, promotion, push or deployment.

Read in this order:

1. [Diagnosis](DIAGNOSIS36.md):verified losses, retained mechanisms and modeling gap.
2. [Plan and scope](PLAN36.md):sequence, files, acceptance and remaining work.
3. [Shared contracts](CONTRACT36.md):features, labels, clocks, models and own cash.
4. [All fifteen families](FAMILIES36.md):questions, variations, controls and lessons.
5. [Testing protocol](PROTOCOL36.md):freeze, gates, all-arm checks and reporting.
6. [Primary research](SOURCES36.md):evidence, transfer limits and our hypotheses.
7. [Finite machine-readable grid](grids36.json) and [proposal validation](validation36.json).

There are82 parameter settings, including12 diagnostic and70 monetary/model
settings, before controls/contexts/stress. V0 is fixed EN368:0004; the checkpoint
tail reference is EN369:0003; integrated sizing uses EN379:0004. Do not choose
new references after looking at this wave's money.

The user's wallet is30,000 and daily risk ceiling10,000. The inherited22,000
cash floor leaves8,000 initial headroom. EN379/380 explicitly compare a separate
20,000-floor research controller so the full permission is testable without
silently changing old controls. A risk ceiling is never a requirement to bet.

This proposal validator checks grid counts, IDs, references, document hashes
and77 predecessor artifacts. It does not validate strategies that do not yet
exist. The developer must create a separate implementation and executable
freeze, score once, publish all failures and update the inheritance.

Earlier research:[round35 inheritance](../2026-11-25-expiry-en359/INHERITANCE_UPDATE34_35.md),
[latest lessons](../2026-11-25-expiry-en359/LESSONS35.md),
[main15 lessons](../2026-11-25-expiry-en344/LESSONS34.md),
[no-chase lead](../2026-11-24-expiry-en274/LESSONS26.md),
[earlier classifier failure](../2026-11-18-expiry-en56/ANATOMY6.md).
Follow the inheritance chain back through EN01 rather than relying on chat memory.
