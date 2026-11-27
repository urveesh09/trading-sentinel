# EN446–EN460 execution checkpoint

Starting Dev proposal `271f10d7`. Branch `codex/production-correction-hedge-p0`. Use Dev at C:/Users/Urveesh/Desktop/trading-sentinel, scientific C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B, OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. Use sealed minute books and verified predecessor receipts. Keep Production read-only. No settings, migration, deployment, push, order services or provider acquisition.

## Scope and completion

The original plan slice was to isolate the EN446 repair and exact B/L and EN436/437 controls, test the legal-exit ceilings, implement causal candle and model lanes, stop for missing quote/support prerequisites, and replay eligible auxiliary sources inside the same capped wallet. The per-family outcome commit list and all bounded variants are in delivery.json. REPORT.md and LESSONS.md summarize accepted results. Research rollback is through reverting only this round's isolated commits and its matching guide entries.

A plausible 40-minute SENSEX result matched direct net and failed delayed sale at flat. The 20-minute result entered EN460 on one earlier-tested block. Four funded dates offered no B clocks. Partial research never qualified a new successor. No further worker is needed to reproduce the accepted set. Remaining named ablations, authentic quote coverage, genuine competing historical sources and fresh testing require additional work before broader claims.

## Reproduction order

Commands below run from this study directory. Scores write immutable outputs/indexes and expect empty target paths. A fresh isolated copy of the accepted input/output layout can reproduce results without overwriting this run. Some older inputs live in the existing sibling ignored research archives. All accepted freezes must match committed source bytes.

| Command | Frozen source commit | Output |
|---|---|---|
| `repair41.py score` | fa65950e | repair-index.json |
| `deterministic41.py score` | 8da4c990 | deterministic-index.json and exact reference parity |
| `learn41.py score` | 9dd68c55 | learn-index.json |
| `session41.py score` | 19e64520 | session-index.json |
| `held41.py score`, `wait41.py score`, `policy41.py score` | 3ed71a26 | Three separate model and campaign indexes |
| `stress41.py score` | 74b0face | learn-stress-index.json |
| `menu41.py score` | e5b07640 | menu-feasibility.json |
| `integration_follow41.py score` | 47fdb9f6 | integration-follow-index.json |
| `compare41.py score` | 5fd36031 | matched-comparisons.json |
| `controls41.py score` | 385235e2 | components-index.json |
| `audit41.py`, `unresolved41.py`, `model_audit41.py`, `anatomy41.py`, `components_audit41.py` | Delivered research code | Independent checks and restore archives |

Quote inventory comes from quote41.py. For tests import common41 before loading the six new test modules and inherited test_entry40/test_capital39. The combined run passed all 23 tests. All Python sources are isolated research modules. Runtime atlas regeneration indexes 315 modules with no change to deployed modules.

## Recovery and earlier attempts

- The batch fixture first preflight used the one-lot fee helper and then omitted a one-paise protective round-up. It was corrected before the EN454/458 freeze by routing through the existing reserve function. No money was scored in the failed attempts.
- The EN456 synthetic held-exit fixture initially never reached a loss. Its mark was corrected before freezing, and the actual policy fixture then passed.
- The EN460 first fallback runner halted with `Mixed-source dispatcher required for eligible sources: ['SENSEX|EN450:0004']`. It wrote no historical book. Its original freeze remains in the repository. Use the follow-up command for accepted results and zero overlapping B clocks.
- The initial receipt audit stopped on the held paired-control path's implicit arm index after reaching sixty archives. The reader was corrected, and the full audit reran successfully. No accepted order, input or ledger was changed.

Restore local receipt files from `_local/round41-evidence.zip` using verification.json's `files` mapping. For each original name, read archive member `<sha256>.json.gz` into `_local/receipts`. The archive stores 198 unique compressed ledgers, 31,594,038 bytes, SHA-256 `e3b59bef839920682caf13dc523cd88bbf60cc0d237266768e2d16956ffa07f7`. Each was reopened, hashed and decompressed. The separate ATM control archive is `_local/round41-components.zip`. Its checksums and file mapping are in components-verification.json. The comparison-only rank and paired-entry diagnostics are committed JSON.

The repository tracked scopes verified clean after final edits. The four guiding document prefixes were verified immediately after every commit, preserving unrelated dirty working tails. Production HEAD `55b5e9422d0262091719042daf4a72dbe9c94d6c` retained its previous tracked state, and normal F&O was outside the research diff.
