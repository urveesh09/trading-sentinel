# EN421–EN435 execution plan and checkpoint

Baseline Dev commit `2fabc234`. Follow the frozen proposal in [the sibling plan](../2026-11-26-expiry-en421-plan/README.md) and keep this run's changes within research and the root guides.

1. Verify proposal hashes and the ancestor receipts, collect only the existing sealed evidence, and bind the exposure, calendar and cost assumptions. Record evidence gaps by family.
2. Implement the integer-paise EN421 controllers and an independent adversarial verifier. Establish the bound on admission, pending liabilities, partial confirmations, fee allocation, cash, and restart before scoring. Preserve exact legacy B in its own executable lane.
3. Bind the EN422 source contexts, identical contract controls and actual entry/exit branches. Verify clock, funding, no-fill and unresolved fixtures. Freeze action semantics and inputs before scoring. Report instrument effects separately from exit changes and capital.
4. Use the same causal execution layer for EN423–428 and EN430–431. Apply available-data and independent support gates before monetary scheduling. EN429/432/433/434 need admissible evidence. EN435 needs eligible parent actions and the proven controller.
5. Save one outcome commit per family where possible, update the handover, independently reconstruct accepted ledger paths, and record unfinished tests explicitly.

No live rollout is in scope. Reverting the isolated local research commits restores the prior documentation pointers, and the original archive stays available. No runtime configuration, migration, shadow order, provider acquisition, push, or Production edit is part of this work.

## Current state

Initial checkout and plan read. EN421 proof and EN422 scoring pending. Dev has unrelated working-tree changes to preserve. Use `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B` for the archived panel.

## First freeze

EN421 proof commit 5ab7d050. First dispatcher preflight and parity passed. The frozen command is python -B run39.py score 6 in this directory with the scientific Python. Later structural sources are independent and are outside this freeze.

## Replay retry

First freeze f4f9133b. Its score exited 1 in the receipt writer on missing meta14 for an actual B paid addition. Two completed first-attempt books have been preserved in _local/ledgers. The v2 freeze uses an independent _local/ledgers-v2 directory and adds a paid-add verification fixture. No parameters changed.

## Clock and exit-domain corrections

The EN425/426 early clock freeze is e157ba9d. The prior structural-clock index is retained. The first EN423 wallet attempt stopped on July 30 SENSEX when B's legacy post-decision exit overrode the planned domain. explicit-exit-freeze.json binds the corrected branch and real discrepancy check. Replay with explicit_exit39.py score 6 and explicit_exit39.py wallet. Corrected custom files are written to _local/explicit-exits and _local/explicit-wallet.
