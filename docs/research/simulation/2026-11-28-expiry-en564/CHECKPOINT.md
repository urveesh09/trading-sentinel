# EN564–573 execution checkpoint

Delivery complete in Dev C:/Users/Urveesh/Desktop/trading-sentinel on
codex/production-correction-hedge-p0. Base 56265ac6. The target remains
PROPOSAL-R2.md and REVIEW_RESOLUTION.md in the neighboring plan directory.
Read REPORT.md for conclusions and CARRY_VALIDATION.md for the original
five carry-forward checks.

## Freeze, result and validation identities

| Stage | Freeze / foundation | Result commits | Validation |
|---|---|---|---|
| Carry A–D | Archived in EN554 study | 2a978d8c validation record | Claude A with frozen EN555-C ruling, Codex B/C after relay limit, Terra D |
| E | e469c34d and 58942221 shared engine, f810954a exposure | cacbc1b1 | Independent bridge and census PASS |
| F | 8ae54369 | 1a497f09, fb5c8974, a011597d | Terra scoped PASS |
| G | 03f0d713 | 5ed45f1a, e25bf1ed, dfefa113 | Terra scoped PASS |
| H matched exit | 27c50b1d | 91cbbb04 | Terra scoped PASS |
| H native/window | 53ee6770 | 11d0c63a, b8ede580 | Terra scoped PASS |

Engine tests passed 30/30, bridge test suite 6/6 and targeted family
fixtures 5/5. Archived parity matched 24 books and 256 orders. The raw
recording parity matched 401 chunks and 158,831 packets on four instruments.
Original handoff, model-role installed-byte checks and 288-book prior
delivery verification also passed. The shared atlas was regenerated and
remains at 315 runtime modules. Final verification confirms unchanged
source input, workspace-local reports and 6,614 books with 36,777 orders.
This includes sensitivity and identical-buy books.

The independent validators held the scopes below. Later artifacts were
not scored until the relevant count and comparison stage had been fixed.

- Bridge PASS independently matched native availability across all 211
  sealed dates. It independently reconstructed 116 breaks and 46 returns
  covering usable sampled sessions in strict and partial modes. Raw slot,
  source and engine parity passed. Some SENSEX dated increments remain
  unknown. Nov17 is exposed, with only prefix diagnostics in EN564.
- Terra F independently recalculated all 1,512 journals and 10,632
  order rows. It rebuilt both extreme full raw-order books on Mar24,
  checked the index prefixes and replayed all six arms on that date.
  Peak used risk ₹9,979.63.
- Terra G independently recalculated all 1,044 journals and 5,925
  orders. It independently checked the distinct three-date route census,
  two full raw books, trend/failure source samples and re-ran all six arm
  paths at base on Nov17. Peak used risk ₹9,988.80. Three individual
  OTM 3s scenario books hold one unresolved lot each on Oct27.
- Terra EN571 independently checked all 504 whole and 2,294 matched
  books, exact purchase identity, timestamps, fees and costs. It
  reconstructed an actual Jan27 fee-positive stall and subsequent modeled
  opening prices. Matched-purchase P&L and whole-account P&L reconcile.
- Terra H independently recalculated 1,260 journals and 11,102 orders
  and re-ran all five paths on Mar2. It checked both full books with
  the ordinary extremes, a native source trigger, the morning window
  event, exact alias aggregate, and 196 actual afternoon cap collisions
  per arrival. Peak used risk ₹9,999.93.

Full independent journal arithmetic and sampled raw causality checks
cover different layers. Broker costs, real quote capacity and future
performance remain unverified. Historical captures were not modified.
No new Q monetary policy was scored. The two still-reserved dates and
65 unknown-exposure dates stayed closed.

## Reproducing or resuming

Runtime C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe, Python 3.11.9,
NumPy 1.26.4. From Dev set PYTHONPATH to the working directory. Use -B and
-W error::RuntimeWarning for Python verification.

- Shared engine tests
  `python -m unittest docs.research.simulation.expiry_replay.test_engine docs.research.simulation.expiry_replay.test_bars`
- Regression
  `python -m docs.research.simulation.expiry_replay.parity`
  and `python -m docs.research.simulation.expiry_replay.raw_parity`
- Family fixtures
  `python <this-folder>/witness.py` and `python <this-folder>/pilot_witness.py`
- Stage
  `python <this-folder>/study.py <count|freeze|score> <F|G|H>`,
  `python <this-folder>/summarize.py <F|G|H>`,
  `python <this-folder>/stall.py <count|freeze|score|report>`
- Verify
  `python <this-folder>/delivery.py` checks the committed receipt and
  every original sealed database and ledger. The compact case outputs
  and hashes are tracked; native source subsets and ledgers are saved
  once under ignored _local/sessions and _local/books-*.

For an older replay phase use the committed freeze's source revision and
the same sealed local snapshots. The first PLAN.md freeze captured the
PowerShell final CRLF byte pair. The delivery verifier compares that
known byte variant with the canonical Git source, and checks exact bytes
for engine code, proposal, roster, count and results. Open a fresh output
location for retesting. Earlier ledger files are immutable.

Current next research status is exposed-only; no qualified successor.
Completed scoped studies require no more implementation or scoring.
There are no active replays at delivery. Only Dev research files and
documentation changed. No runtime settings, migration, acquisition,
push or deployment. Production HEAD 55b5e942 was inspected read-only.
