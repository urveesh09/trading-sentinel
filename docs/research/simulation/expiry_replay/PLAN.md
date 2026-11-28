# Shared expiry replay engine plan

Problem. Received-depth family rounds repeatedly build their own adapter, entry
dispatch, execution, cash accounting, and reporting. A policy should supply
its signal and exit rules without owning execution or accounting.

Scope. Build an offline research package in this directory. Bind dated input
hashes, lot and tick sizes and local clocks in an explicit session manifest.
Use actual received depth. Separate causal policy callbacks, the single-wallet
dispatcher, fees, and independent ledger checks. Provide a small policy example
and retained EN527/EN541 regression controls. Keep archived scripts and results
immutable. The first implementation supports one open long-option campaign,
event or completed-minute checks, and whole-lot quote execution. Minute-only
and trade-second-only evidence, paid additions, and concurrent campaigns need
separate contracts; they cannot silently use the quote lane.

Acceptance. Test the normal entry point with funded, nonfill, missing liquidation,
same-depth, stale-data, deadline, partial-exit, frozen-source, and causal-prefix
cases. Prove budgets from cash and fill records. Rebuild named, already-exposed
EN527 and EN541 controls with the new dispatcher and compare orders, clocks,
cash, fees, and risk to frozen ledgers. Use exact mismatches to distinguish
engine defects from any declared execution-model differences. Report the checked
scope with no inference about repeatability or new strategy scores.

Rollout. Point the family testing playbook to the package for compatible
studies. Future studies keep their own proposal, feasibility gate and freeze.
Use the old scorer for exact archived reproduction outside this lane. No live
settings, migrations, recorder changes or deployment. Rollback is reverting
the Dev commit; prior study commands and artifacts remain available.

Scope amendment. The owner requested date-selectable one-second, ten-second,
minute and received-event testing. Add distinct trade-bar adapters and a
one-lot execution proxy as well as raw sealed Sentinel recorder ingestion.
Use the same FIFO ledger, tariffs, fixture controls and freeze workflow.
Bar and quote fidelity must remain identifiable in every output. Verify the
raw packet decoder against the retained NPZ on exposed evidence and run
bar-clock and gap regressions. Inventory existing Breeze evidence by metadata
without changing the download store or opening reserved outcomes.
