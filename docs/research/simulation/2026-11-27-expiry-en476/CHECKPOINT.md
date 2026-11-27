# EN476–EN485 recovery checkpoint

Dev proposal 10375456. Keep the predecessor archives and uncommitted work in
the guide files. The research path is this directory. No external publication
or runtime/config change is required.

## Commands

Use the scientific Python at
`C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`, with
`OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1`. All commands below run
from this research directory. Each `*-freeze.json` binds source and protocol.
A score command checks the worktree file and the corresponding Git object.

- `python -B -m unittest -v test43 test_economics43 test_cross43 test_gates43`
  runs the independent mechanics fixtures.
- `python -B pipeline43.py score WORLD LO HI sensitivity` scores one of four
  250-panel batches for each of NULL, MODERATE, RARE and CONTEMPORANEOUS.
  `python -B pipeline43.py aggregate` needs all 16 receipts.
- `python -B economics43.py score INDEX SOURCE` expects NIFTY or SENSEX and
  B, L or P21. All six jobs write compact indexes and detailed local ledgers.
  The first dry dispatch exposed missing cache attributes. The next batch
  rejected archival sell records with no per-order instrument index.
  The current implementation resolves sale identity through campaign
  position ID and verifies integer quantities and cash. Old hashes and
  console traces are retained. Existing archives remain immutable.
- `python -B cross43.py score INDEX` runs the source and exit isolation plus
  the continuous two-lot replay on the normalized minute evidence.
- `python -B gates43.py simulate WORLD LO HI` runs the deterministic-source
  calibration experiment. `python -B gates43.py aggregate` and
  `python -B gates43.py historical` run in order after all batches and EN477.
- `python -B native43.py inspect` inventories exact contracts and clocks
  in existing received/finer trade archives.

Read the family receipts and final report for statuses. Fall back to each
`_local` receipt/index when a shell session ends during compaction. Restart
missing partitions only and keep any failed logs. One result commit per family.
Use the prior `doc_cycle37.py` helper to preserve all shared guide tails.
