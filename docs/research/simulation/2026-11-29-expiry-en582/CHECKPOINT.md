# EN582 direction stage: checkpoint

## State

EN582's SENSEX direction stage is tested. **Frozen verdict SIGN_ONLY under both
tie readings, not SENSEX_PASS** ([SENSEX.md](SENSEX.md)). Amendment A1 (G2)
therefore closes the S1 line for this round. **family-validator: PASS** on its one
pass, no repo file changed ([VALIDATION.md](VALIDATION.md): claude-opus-5-5,
medium, session `cf7c0313-e826-4cbc-8a4c-e90a9e14b70c`). PASS means the work
matches its plan; it says nothing about profit.

| Family or stage | State |
|---|---|
| EN574 | Tested, validator PASS (infrastructure) |
| EN575 | Tested, validator PASS: SIGN_ONLY on T1 |
| EN582 direction | Tested: SIGN_ONLY on SX. T +0.047, p .361, -0.003 without the two largest dates, T_pb +0.058 |
| EN576-EN581 | NOT_OPENED. Closed for this round; not losing results |
| EN582 money | NOT_OPENED |
| EN583 | NOT_OPENED. C1 stays sealed |

No S1 order has been priced. SIGN_ONLY is not a falsification.

## Commits (Dev only, not pushed or deployed)

Base `d07fdb42`. Freeze `ea4179e2`, count gate and stamp test (b) `a186d2bd`,
result `7bb90b81`, then the commit that records the validator verdict.

## Commands

From the repository root, with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`,
`PY=C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B -W error::RuntimeWarning`
and `S=docs/research/simulation/2026-11-29-expiry-en582`. Every output must be a
new file; use `_local/` for reruns. Do not use `score` to try anything new.

```bash
$PY $S/stamp582.py d0 $S/_local/<new>.json     # code calibration, NIFTY Day 0
$PY $S/stamp582.py sx <new>.json               # stamp test (a)
$PY $S/score582.py d0 <new>.json               # Day-0 dry run
$PY $S/recompute582.py d0 <new>.json           # against the committed d0-582.json
$PY $S/score582.py freeze                      # ran once, before ea4179e2
$PY $S/score582.py count <new>.json
$PY $S/score582.py stamp <new>.json            # stamp test (b)
$PY $S/score582.py score <new>.json            # the one score
$PY $S/recompute582.py sx <new>.json $S/EN582-results.json
(cd $S && $PY -m unittest test_582)
```

## Verification run by the tester

* 42 engine tests, 31 EN574/575 study tests and 8 new synthetic tests pass.
* The EN582 and EN575 freezes both verify. The engine and the EN574 study folder
  are unchanged since `5c9e247f`, so the engine parity gates were not rerun.
* Day-0 stamp calibration: 15,653/15,653 complete minutes match as start stamps,
  51 as end stamps.
* The Day-0 dry run equals EN575's Day-0 T and T_pb. The second calculation
  matches it under both readings, and a one-off check showed its comparison
  catches 11 of 11 planted errors (`_local/planted.py`, not committed).
* On SX the second calculation has no mismatch.

One defect, found and fixed before the freeze: the Day-0 dry run crashed because
two parts of its output both used the field `scope`. The score path did not use
that line.

## Data boundaries

SX was scored once. This run's scripts load only SX and Day-0 data. T1 was not
rescored. C1 was not opened, copied or queried in this run. Reserved NIFTY
2026-11-23 and SENSEX 2026-11-19 and unknown-exposure dates were not opened. No
download, broker call, runtime, setting, migration, atlas, push, deployment or
Production change. The earlier disclosed copy of NIFTY 2024-01-11 still stands.

## What is left

Nothing is open in the S1 line for this round. The next step is the owner's. The
validator asks whether to accept the closure, which A1 already requires, and
whether to build the G6 safeguard now as standalone work.

* A later S1 pricing would need a **new registration** that states the SX and T1
  results and treats neither set of dates as untouched.
* C1 is unspent. EN574 condition C4 allows at most one later registration to
  open it, once.
* The G6 engine safeguard (the engine itself refusing sealed dates) was required
  before batch J, which is not opened. It is not built. Build it before any
  later work could read C1 or rebuild snapshots.
