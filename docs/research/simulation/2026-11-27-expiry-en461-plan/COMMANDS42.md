# Commands, results and review scope

Date: 2026-11-27 Asia/Kolkata. Baseline Dev `8fcef4e5`, branch `codex/production-correction-hedge-p0`. Scientific interpreter `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`.

| Command | Working directory | Observed result |
|---|---|---|
| `python -B review42.py` | This proposal | Exit 0; 79 delivery hashes, two archives / 216 unique members / 257 mappings; 144,288 order cash steps, 349,558 days, 8,934 path sums; stage counts and 40-minute direct alias verified |
| Import `common41`, then `unittest` load `test_actions41,test_held41,test_learn41,test_policy41,test_repair41,test_wait41,test_entry40,test_capital39` | Sibling EN446 implementation | Exit 0; 23 tests in reported 1.590 s; 19,515 independently reconstructed transitions / 1,200 seeded histories; BLAS/OMP threads fixed to one |
| `python -B component_checks42.py` first attempt | This folder | Exit 1 before receipt: overly broad 20-minute all-path-equality assertion; preserved in REVIEW_ATTEMPT42.md |
| `python -B component_checks42.py` corrected | This folder | Exit 0; admitted 20/40-minute paths match exact direct controls; 20-minute ungated paths differ; extra spread cushion illustrated before calibration |
| `python -B grid42.py` | This folder | Fifteen families / maximum sixty variants; no market data or money read |
| `python -B validate42.py` | This folder | Checks finite registry, syntax, links, raw review findings, own manifest and predecessor hashes |
| `python -B scripts/build_system_code_atlas.py` | Dev root | Exit 0; 315 runtime modules indexed; no atlas content diff |

The `economic_primary_variants` field name in the initial review JSON was corrected to `registered_primary_variants`; numbers, cash checks and archived inputs were unchanged. No historical strategy was rescored for this label correction. The first component-check failure was a checker overreach, not an engine failure. Do not summarize it as a successful universal alias check.

Raw review generators refuse to overwrite their existing receipts. Validation is read-only and repeatable. Cash reconstruction here is not a new independent refit or price reconstruction of every old model. Native policy behavior and future profitability remain unestablished.

Before commit, normalize this isolated package to LF, create MANIFEST42.json, stage only this folder and a fresh BANNER42 prefix over the index versions of SYSTEM_GUIDE, NEXT_AGENT_PLAN, HANDOVER_CHECKLIST and EXPIRY_RESEARCH_EN. Use the existing `docs/research/simulation/2026-11-26-expiry-en381/_local/doc_cycle37.py stage PLAN42 <absolute BANNER42 path>` helper; preserve unrelated working tails. Inspect staged names and whitespace against 8fcef4e5, commit locally, then immediately run `verify PLAN42`, package validation and committed-blob manifest checks.

No new candidate score, provider request, broker call, download-folder access, export, runtime/configuration/migration change, push or deployment. Production was not edited or freshly polled. Normal F&O and all predecessor evidence remain unchanged. Other agents' dirty working files and unpushed history are preserved. Git supplies the final local package identity without a circular self-hash.
