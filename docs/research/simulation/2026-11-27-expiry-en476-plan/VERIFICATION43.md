# Verification and limitations

Baseline Dev: da24b3c1. Python:
`C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`.
Scientific runs set OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. All paths below
are inside Dev. No scheduler or provider was started.

## Actually run for this review

1. In predecessor `2026-11-27-expiry-en461`, run
   `verify_delivery42.py verify`: exit 0; 15 result commits, 60 dispositions,
   69 file hashes and 153 members verified. This verifies retained evidence;
   it does not independently re-create every historical model or source.
2. In that folder, import common42 and use unittest to load test42,
   test_entry40, test_capital39, test_repair41, test_actions41, test_learn41,
   test_held41, test_wait41 and test_policy41: exit 0; 27 tests, 1.519 seconds
   as reported by unittest. Includes 19,515 reconstructed capital transitions
   in 1,200 seeded histories. No full runtime-engine suite was needed or claimed
   for this documentation/review task.
3. In this folder, `audit43.py`: final exit 0. Verifies 69 delivery files,
   the 41,058,123-byte evidence archive and all 153 unique members representing
   168 named receipts. Independently checks 133,982 order cash steps,
   345,984 day cash identities and 10,520 path net sums. Traversal is over unique
   stored structures, not the original auditor's order population; counts are
   not directly comparable with the quoted 137,604 modeled-order audit.
4. `check_claims43.py`: asserts selected deadline/calibration amounts against
   the stored indexes and calculates the explicitly illustrative sparse-gate
   binomial probability. It does not independently price or refit those claims.
5. `build_registry43.py`: generates ten specifications with at most forty
   primary contrasts; reads no price data and generates no strategy result.
6. `validate43.py`: validates registry, local links and package hashes. Atlas
   generation uses `python scripts/build_system_code_atlas.py`; immediate
   post-commit guide consistency uses the existing doc_cycle37 helper with
   journal PLAN43. Final delivery identifies the verified commit. No candidate
   policy was implemented or scored here.

## Preserved review failure

The first audit43 invocation exited 1 on a KeyError before writing a receipt.
It assumed every archived order had fields kind/gross/fee. The retained B
size-control schema instead uses side/premium/fees. I inspected both schemas
and added an explicit independent cash mapping for each. No predecessor
strategy, score, archive or source data changed. The final audit passes both
schemas; no unsupported order is silently skipped. The failure is a review
adapter error, not a discovered defect in accepted monetary results.

## Reproduction

Review generators refuse to overwrite their receipts. Preserve this package;
version a fresh review if rerunning them. `validate43.py` is repeatable/read-only.
The old accepted integrity checker is repeatable/read-only. Do not rerun old
scoring commands over their frozen receipts to reproduce an integrity review.

## Not established

No full independent reconstruction of all historical signals/model features;
no rerun of all old stress panels or all AR numerical alternatives; no verified
dated contract/tariff schedule; no complete new Q lifecycle; no prospective
observations or real fills. This is not a Production performance audit or a
claim that an undiscovered bug explains the failed economic forecasts.
