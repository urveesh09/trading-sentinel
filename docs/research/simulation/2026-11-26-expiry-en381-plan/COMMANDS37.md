# Commands and verification scope

Dev working directory: `C:/Users/Urveesh/Desktop/trading-sentinel`.
Scientific Python: `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`.
Reviewed starting commit: `50de1d2a7234896a1683fd3edce48f11a5b68b6a`.
No trading strategy/model score was computed by this planning turn.

## Existing mechanics, rerun without replacing its receipt

From `docs/research/simulation/2026-11-26-expiry-en366`:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B -u test36.py *> ..\2026-11-26-expiry-en381-plan\mechanics36-review.log
$sentinelReviewExit=$LASTEXITCODE
exit $sentinelReviewExit
```

Exit 0; 18 tests PASS in 319.735 seconds. `--receipt` was deliberately omitted. No old test receipt or source was changed. This reruns the developer's tests; it does not turn them into independently authored tests. The complete captured output is preserved here.

## Bounded receipt/hash and selected-account review

```powershell
& C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B docs/research/simulation/2026-11-26-expiry-en381-plan/audit37.py
exit $LASTEXITCODE
```

Exit 0: 20 source, 3 receipt, 402 input, 1,221 main-ledger and 4,896 stress-ledger hashes match. Selected B/L bank cash identities and wallet sums PASS. Complete receipt audit37.json; scope limits are in REVIEW37.md. Do not rerun archived scores, label construction or the archive restore merely to inspect this receipt.

## Proposal structure

```powershell
& C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B docs/research/simulation/2026-11-26-expiry-en381-plan/build_grid37.py
exit $LASTEXITCODE
```

Exit 0: 30 consecutive families, 128 unique finite settings, ten later reserved slots, required documents/receipt checks and 18-test log check. Validation37.json binds this proposal's files. This writer reads no prices, imports no trading strategy and does not establish executable-policy correctness or profit.

Exploratory `rg` calls initially used unsupported Windows glob paths and one stale research path; they returned path errors. Later searches used discovered explicit paths. Those failed searches changed no files and are not omitted trading/financial runs. Browser primary-source lookup included an NBER 403 and Corsi-PDF timeout; source limitations are preserved in SOURCES37.md.

Before the local documentation commit: normalize only this new text folder's line endings; regenerate the existing runtime atlas (expected no runtime declaration change); prepend the current plan summary to the four root research guides with doc_cycle.py so other agents' dirty tails remain unchanged. Stage only this proposal and the helper-staged prefixes. Run git diff --cached --check, commit, then immediately run doc_cycle.py verify and verify every proposal file hash without rewriting validation37.json.

No full engine runtime test suite is claimed. No source/configuration/migration/Production, provider request, recorder export, push or deployment occurred. Existing unrelated working-tree modifications remain preserved. Final commit identity is recorded in the postcommit documentation-cycle receipt and the delivery message.
