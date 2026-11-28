# EN574–EN583 planning checkpoint

Planning is complete in Dev `C:/Users/Urveesh/Desktop/trading-sentinel` on
`codex/production-correction-hedge-p0`, base f956ea8a. Governing documents:
`PROPOSAL-R2.md` plus `REVIEW_RESOLUTION.md` (conditions C1–C5). No
implementation, new policy score, acquisition, export, live book, setting,
migration, push or deployment. Production was not touched.

## Identities

| File | SHA256 |
|---|---|
| PROPOSAL-R2.md | `dc49caa4695d4409bdbac82a5efd6af23e07bc8d9158712c1ba57fc2f15a5fd9` |
| PROPOSAL.md (R1) | `3d012d8baa51b5b2e7992f8791674ee4a3eb8fbda9a301dba7a03804cb448bfa` |
| derivation-results.json | `a806dbd34e4dd5f93b14781f212a6b6f3436731c2866f28cc44ba4c542ff3ce3` |
| derivation-episodes.json (parity witness) | `079d5c3fd580e8d4576f225f0eeea45fc5cbb99db5473f873f91bdc8582b2215` |
| cohort-register.json | `788eb8d9a3e8c93b2561dd7ccd4585b6cbdfb84984b7945118d24b5347a1bfc2` |
| boundary-check.json | `e6555764a4c8249d4a25dc7fcadbf01a1f12df35df17fa494d5cd7a4328de5ab` |

Verifier: Claude Opus 5.5 high, claude2 session
`6286b6c6-1a92-432c-8e4c-aad5d79a4a77`, two read-only rounds.

## Reproduce

Runtime `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe`, run from Dev
with `-B`:

```text
python docs/research/simulation/2026-11-28-expiry-en574-plan/derivation_diagnostics.py
python docs/research/simulation/2026-11-28-expiry-en574-plan/boundary_check.py
python docs/research/simulation/2026-11-28-expiry-en574-plan/cohorts.py
python docs/research/simulation/2026-11-28-expiry-en574-plan/verify_handoff.py --committed
```

The derivation and boundary scripts need the ignored local EN564 evidence
(`../2026-11-28-expiry-en564/_local/`) and the read-only Breeze archive named in
the EN564 roster. They read 2026 NIFTY price series only. `cohorts.py` reads
metadata, positive-volume counts and the 09:15 open for the strike check. The
30 shared-engine tests passed on 2026-11-28. The engine is unchanged.

## Next

Batch I with a fresh family-tester: EN574 (separate `engine:` commit, every
blocking test, C3), then C2 and EN575. A T1 result of T ≤ 0 falsifies the
premise in EN575; then stop EN576–EN583 and leave C1 sealed. Never open C1
except through the triggers in EN583, and at most once (C4).
