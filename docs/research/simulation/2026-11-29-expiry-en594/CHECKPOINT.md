# EN594-603 tester checkpoint: delivered

All ten families have a result or a recorded disposition. **Read
[REPORT.md](REPORT.md).** The owner waived family-validator; the controlling
session developed and checked the work itself. Nothing is pushed or deployed.

## State

| Family | State |
|---|---|
| EN594 | Counts: whole-day map |
| EN595 | Counts: simultaneous conditions |
| EN596 | Fidelity: NIFTY reconstructs; SENSEX Rs 1,250 in-signal limit; cache hazard |
| EN597 | Counts on 13 dates: polling adds nothing; setups depend on minute boundaries |
| EN598 | Morning priced (frozen `0d1713d9`): fragile development lead. After 15:00 SUPPORT_BLOCKED. Coverage completion BLOCKED at parity |
| EN599 | 3-minute priced: rejected. 1-minute inert |
| EN600 | NOT_OPENED |
| EN601 | Ledger of every added signal |
| EN602 | NOT_OPENED |
| EN603 | Synthetic preservation checks |

## Reproduce

From the repository root, in Bash:

```bash
S=docs/research/simulation/2026-11-29-expiry-en594; E=docs/research/simulation/2026-11-29-expiry-en584
export PYTHONPATH="$(pwd -W);$(cd $E && pwd -W);$(cd $S && pwd -W);$(cd docs/research/simulation/2026-11-27-expiry-en486 && pwd -W)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
PY="C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B -W error::RuntimeWarning"
R=$S/_local/rerun-new; mkdir -p $R                      # every output is create-only
$PY $S/table594.py $R/table594.json                     # about 70 s
$PY $S/parity594.py $S/_local/table594.json $R/table-parity.json
$PY $S/diagnose594.py $S/_local/table594.json $R        # EN594-596 tables
$PY $S/fidelity596.py cross $R/EN596-cross.json         # also: cache
$PY $S/clock597.py parity $R/EN597-parity.json && $PY $S/clock597.py run $R/EN597-parity.json $R/EN597-results.json
$PY $S/entries594.py count $R/counts.json
$PY $S/entries594.py parity $R/entries-parity.json      # harness against EN584
$PY $S/later594.py $R                                   # EN600-602, reads the frozen books
$PY $S/coexist603.py $R/EN603-results.json
env -u PYTHONPATH $PY $S/recompute594.py $R/recompute.json
(cd $S && $PY -m unittest test_594)
```

`entries594.py run` replays the frozen money and reuses `_local/entry-books`;
it refuses if any frozen file changed. Do not use it, or
`coverage598.py freeze/run` (never run), to try new rules.

## Local files (git-ignored; hashes in [verification.json](verification.json))

`_local/table594.json` (shared table), `_local/entry-books/` (152 books
files), `_local/table594-rejected-stale-cache.json` and the two cache probes
(defect evidence). The local snapshots and books of EN584 are also required.

## Cache rule for any later work

`2026-11-03-expiry-e031/lab.py` caches directions by `id(tape)`. Wrap every
research-signal call made after `state()` in `table594.own_signal_scope`.
Older studies that walk dates one at a time were not audited.

## Open, owner's decision (nothing started)

1. Test whether setups that survive most minute offsets differ from those that
   appear at one offset (a new, registered study).
2. Whether to observe 12:00-13:00 forward with no money.
3. What "do not hurt existing trades" means for the wallet ([EN603](EN603.md)).
4. Audit older date-by-date research for the cache hazard.

## Boundaries kept

Production not written. No download, export, broker call, setting, migration,
push or deployment. No tape, signal, probe or price was built or read for C1,
reserved NIFTY 2026-11-23 or SENSEX 2026-11-19. Two things touched them without
reading a market value: one archive coverage query counted all futures rows by
interval and returned their first and last timestamps (the latest was on
2026-11-23), and two older result files that also hold protected dates
(EN516's `anatomy46.json` and an EN306 ledger) were loaded whole, with only
admitted dates looked up. SX and T1 were not rescored; S1 was not priced. The
forward registration is unchanged. Unrelated uncommitted work in this tree was
left as it was.
