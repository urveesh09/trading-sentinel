# Commands, verification and scope

Date: 2026-11-27 Asia/Kolkata. Dev branch `codex/production-correction-hedge-p0`. Reviewed baseline `172bb7ec`. Scientific Python: `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`.

| Command | Working folder | Observed result |
|---|---|---|
| `python -B review41.py` | This proposal folder | Exit 0; 47 old delivery hashes, 172 unique archive members / 200 mappings; 104,432 order cash checks, 109,326 day cash checks, 842 path sums; 370 primary gate receipts; strict baseline self-comparison reproduced |
| `python -B -m unittest test_entry40` | Sibling `2026-11-27-expiry-en436` | Exit 0; five dispatcher/mechanics tests, reported 0.007 s test time; no new policy scored |
| `python -B grid41.py` | This folder | Generates the fifteen-family / 88-variant finite proposal without market data |
| `python -B validate41.py` | This folder | Checks registry identity, 88 unique IDs, local links, Python syntax, package hashes and predecessor bytes |
| `python -B scripts/build_system_code_atlas.py` | Dev root | Regenerates the runtime atlas; isolated research declarations do not change runtime inventory |

`review41.py` and `grid41.py` refuse to overwrite their existing outputs. Preserve the receipts. `validate41.py` is read-only and safely repeatable. Cash reconstruction is not another independent reimplementation of all model signals and execution prices. Old test counts and audit totals are not presented as newly rerun.

The final manifest binds this package's bytes except the manifest itself. The Git commit supplies commit identity without a circular self-hash. Before committing, stage only this folder and a fresh BANNER41 prefix over the index versions of four root guides using `../2026-11-26-expiry-en381/_local/doc_cycle37.py stage PLAN41 <absolute-BANNER41-path>`. Preserve all unrelated working tails. Inspect staged names and `git diff --cached --check 172bb7ec`; commit locally. Immediately run the helper's `verify PLAN41`, validate the package again and compare its manifest to committed blobs.

No strategy implementation/monetary score, provider or broker call, download-folder access, recorder export, runtime setting, migration, push or deployment. Production and normal F&O were untouched. Existing Production release identity was not freshly polled; no current-runtime claim is made. Unrelated dirty work and other agents' local commits remain.
