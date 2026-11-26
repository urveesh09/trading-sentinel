# Accepted round 38 delivery: EN411–EN420

**Read REPORT.md and LESSONS38.md first. No development successor passes.** Ten families / 40 finite cells were implemented, plus B and two fixed-size controls. The final accepted run is **V3**, source freeze **c6b756d2**, not the first attempt.

1. REPORT.md: results, full finite grid and limits.
2. LESSONS38.md / ANATOMY.json: actual changed dates versus read counts, causes and failed comparisons.
3. TRADE_CASE38.md: original/counterfactual order paths, dates, lots, prices and fees.
4. ledger-index-v3.json / results.json / family-results/: every accepted cell, fill arm, controller and year.
5. verification.json / supplemental-verification.json / v3-unchanged-parity.json: final checks, 14 fresh-process paths, actual restore and correction scope.
6. PLAN.md / freeze-v3.json / RECOVERY_V2.md / RECOVERY_V3.md / COMMANDS.md / INHERITANCE.md: written hypotheses, implementation corrections and reproduction.

The older ledger-index.json and verification-v2.json deliberately describe V2, not the final accepted run. V1 partial output is `_local/ledgers`; V2 is `_local/v2`; V3 is `_local/v3`. Do not overwrite or merge their raw ledgers. Final raw files are read using run38c.py / round38c.py. The C bootstrap redirects the original generic reader to ledger-index-v3.json explicitly; old frozen source stays unchanged.

These are normalized, already-exposed historical models, not broker cash. B and L are different strategies; this round challenges B. PRIMARY and AUTHORIZED10 are distinct continuous account controllers. Neither isolated sessions nor two separate index wallets can be added into a fictitious one-account result.

Dev only, local commits, no push/deployment. No runtime configuration, migration, broker call, provider download or Production edit. The scientific environment is `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`. Imports deny network access. No new market data was opened. Evidence storage is compact, local and hash-indexed.
