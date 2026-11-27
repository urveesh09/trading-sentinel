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

## Delivery and resumption

All EN421–EN435 family receipts are complete at their supported stage. The per-family commits each use the subject `research: record ENxxx family outcome`. Read REPORT.md first. See the machine receipts under family-results and verification.json for accepted books, coverage, checks and the local archive hashes.

Run from this directory with `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`. The historical trial disables network access at import. Reproduce fresh outputs in a separate copy with the same inputs and Git-registered files. The generated indexes deliberately refuse overwrite. Full order and action evidence is in the ignored `_local/round39-evidence.zip`. Its 648 members were restored and decoded, with SHA-256 `5a717a8d8f9a8c0dd039f139fb53bfd9d8eeabe5349e370f8bddf961b31d03b1`.

| Command and accepted identity | Scope |
|---|---|
| `python -B test_capital39.py`; proof `5ab7d050` | Four proof tests, 1,200 seeded transition histories, zero-value adversary |
| `python -B run39.py prepare`; final first freeze `01a93ed2` | Eight mechanics tests, 520 archived B day matches before money |
| `python -B run39.py score 6` | 52 EN421/422 books with two source contexts and two protected floors. The accepted current exit-domain result replaces affected EN422 books below |
| `python -B stages39.py prepare`, `score 6`; `d37b7b19` | First-pass structural activation and controls |
| `python -B prepare_forecast39.py`, `label_panel39.py 6`, `forecast39.py 6`; `bd3902ed` | Four model/action fixtures, shared true-bar outcome labels, prior-only prediction |
| `python -B structural_clock39.py prepare`, `score 5`; `e157ba9d` | Earlier clock correction for EN425/426 and funded path fixtures |
| `python -B explicit_exit39.py prepare`, `score 6`, `wallet`; `c54f7ac0` | Real July 30 regression, explicit custom exits, funded EN423 and final custom-exit controls |
| `python -B legacy_controls39.py` | Four complete B/L comparator books and four unchanged EN400 controls |
| `python -B audit39.py` | 182 accepted books, 2,106 paths, archive restore and mark/price/risk/clock reconciliation |

The first EN421/422 error stopped on missing addition metadata during receipt serialization. Its two complete files survived under `_local/ledgers`. The initial EN425 failed all morning eligibility because the archived plan template only allowed afternoons. The first EN423 wallet run stopped at the real SENSEX exit mismatch. All these attempts are distinguished from the accepted current indexes. `receipts39.effective_index` merges preserved base and corrected variants; raw paths follow each entry's archive set. Do not read a superseded mixed- or afternoon-only policy lane as a current result.

No worker remains active. Conditional data requirements and unfinished controls are in the report. No configuration or migration impact, provider call, Production modification, push or deployment.
