# EN554-EN563 execution checkpoint

Resumable record. Dev: C:/Users/Urveesh/Desktop/trading-sentinel, branch
codex/production-correction-hedge-p0, base HEAD 4e3552be. Production is
read-only. No push, deploy, download, export, broker call or reserved read.

## Runtime and commands

C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe (3.11.9, numpy 1.26.4
resolved through the venv .pth to python-engine/winvenv site-packages), with
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1, from this study folder:

    python -B -W error::RuntimeWarning -m unittest test554
    python -B -W error::RuntimeWarning study554.py freeze-foundation   (once)
    python -B -W error::RuntimeWarning study554.py parity
    python -B -W error::RuntimeWarning study554.py count EN555|EN556|EN557
    python -B -W error::RuntimeWarning study554.py witness EN558|...|EN561
    python -B -W error::RuntimeWarning study554.py harness | ledger | register
    python -B -W error::RuntimeWarning study554.py freeze-family <F>
    python -B -W error::RuntimeWarning study554.py score <F>
    python -B -W error::RuntimeWarning study554.py verify <F>
    python -B -W error::RuntimeWarning study554.py compare

Evidence inputs (read-only, existing): the November 17 packet under
2026-11-18-expiry-en41/_local (path from received43.json) and
~/sentinel-operations/tr01-export-20261118/2026-11-17/{instruments.jsonl,
manifest.json}. Hashes are in foundation-freeze.json settings.

## Status

- [x] Revalidated HEAD 4e3552be, branch and 273 pre-existing dirty paths
      against the owner's snapshot (all identical at start).
- [x] Planner claims re-run: tests46 95 OK, test49 6 OK, deliver49 verify
      (10 families, 5,664 order rows), witness49 144 retest witnesses,
      packet checks for R1 and R2.
- [x] New adapter, serialization, dispatcher, audit, witness, harness and
      tests written (27 new tests pass). Pre-freeze parity smoke: 48 EN527
      rows byte-identical. The independent reconstruction printed raw reclaim
      and band state counts (13, 24) during that smoke, after RULES.md was
      fixed; no definition changed afterwards.
- [x] Foundation freeze committed: 1a3d0c76 (262 bound files).
- [x] Parity PASS (parity.json, committed next): 48 EN527 rows byte
      identical (sha256 22f09563...), preflight identical, EN541 exit port
      96 decisions / 96 paired / 16 whole books identical, 460 orders on
      both audits, independent source reconstruction (26 breaks, 20
      returns) and 48+48 archived cue/buy parity; test49 6, tests46 95,
      deliver49 verify 5,664 rows, witness49 144 witnesses.
- [ ] Count-only receipts, witnesses, harness, ledger.
- [ ] Family freezes, scores, verification.
- [ ] EN554 registration and EN563 receipt commits.
- [ ] Delivery manifest, report, validator.

## Pre-freeze fixture corrections (no scored output existed)

- harness554: two fixtures contradicted their own prices (a 1s expiry
  control whose call had already run above the limit; a six-cap case whose
  ask rose one second after the arrival window). Expected behaviour is
  unchanged; fixtures fixed.
- test554: the not-applicable deadline fixture back-dated the cue anchor and
  was refused by the anchor reset rule; only the episode context is now
  back-dated. audit554 now adds the ledger folder to sys.path itself.

## Running processes

None.

## Recovery

Each stage refuses to run unless the previous receipts are committed and
frozen hashes match. Receipts are immutable (write refuses different
content). Never edit a frozen file or an emitted receipt; add a versioned
freeze and keep the rejected output.
