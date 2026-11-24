# Next-family proposal and review

Read [REVIEW25.md](REVIEW25.md) for the newly checked failure causes, then
[FAMILIES_EN261_EN273.md](FAMILIES_EN261_EN273.md) for the complete developer contract.

There are ten primary families (77 parameter cells), three conditional additions (16 cells), and
two unallocated slots. The enumeration is in [family-grids25.json](family-grids25.json). Counts do
not include controls, execution scenarios or aliases as independent discoveries.

[SOURCES25.md](SOURCES25.md) records primary literature and official order-lifecycle documentation,
with explicit limits on applying those results to expiry options.
[signal-inspection25.json](signal-inspection25.json) records inputs at three already-exposed entry
decisions. [review-check25.json](review-check25.json) records artifact hashes and existing-trade
cash/fee arithmetic. [proposal-validation25.json](proposal-validation25.json) records proposal checks.

Status: recommendations/documentation only. This folder has not implemented,financially scored,
qualified or deployed these families. Executable source,settings,controllers,clock/data contracts
and exact controls must be frozen before the next study. The exposed three-day sample cannot
become a new holdout. The committed proposal is not a substitute for that executable freeze.

The work is Dev-only and changes no normal F&O/expiry runtime,Production setting,broker/provider
integration or database. Other agents' working edits are preserved. Nothing pushed or deployed.
PLAN25.md contains this task's problem,contracts,acceptance,rollout and remaining work.
