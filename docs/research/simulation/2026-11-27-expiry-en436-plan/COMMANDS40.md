# Verification commands and scope

Date: 2026-11-27 Asia/Kolkata. Dev branch codex/production-correction-hedge-p0.
Reviewed baseline fd416b6c. All changes are local proposal/review artifacts.

Scientific Python: `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`.

| Command | Working directory | Observed result |
|---|---|---|
| `python -B -m unittest test_capital39 test_action39` | Previous `2026-11-26-expiry-en421` folder | Exit 0; 8 tests; 24.072 s; 19,515 transitions / 1,200 histories |
| `python -B review40.py` | This folder | Exit 0; 68 delivery files, 648 members, 260 labels, 1,162 fit chronologies verified; descriptive existing-label/support aggregates saved |
| `python -B review_wallet40.py` | This folder | Exit 0; 182 books / 2,106 paths / 281,546 day checks / 93,414 order checks; selected report figures asserted |
| `python -B grid40.py` | This folder | Exit 0; ten families / 56 proposed primary cells; no market data read |
| `python -B scripts/build_system_code_atlas.py` | Dev root | Exit 0; 315 runtime Python modules; no atlas content diff |
| `python -B validate40.py` | This folder | Validates syntax, grid, local links, evidence counts, old delivery hashes and this package manifest |

The raw audit outputs are review40.json and wallet-review40.json. The test output
was observed in the tool terminal, not a separately fabricated raw log. Existing
score/verifier logs and model artifacts were not modified or rescored. The
93,414 order checks in this new script are **cash arithmetic**, not another
independent reconstruction of every price, signal, mark or learned decision.

Primary web sources and inaccessible full-text limits are listed in SOURCES40.md.
No provider requests, broker calls, extra data downloads, recorder exports or
runtime processes were started. Existing sealed research archives were read only.

Before commit, stage only this folder plus a new prefix over the index versions
of SYSTEM_GUIDE, NEXT_AGENT_PLAN, HANDOVER_CHECKLIST and EXPIRY_RESEARCH_EN. Use
the existing `_local/doc_cycle37.py` helper with phase `PLAN40`; it preserves and
hashes unrelated working tails. Inspect `git diff --cached --check fd416b6c`, then
commit the proposal. Immediately run its `verify PLAN40` mode and check package
manifest bytes against committed blobs. The Git commit itself supplies the final
identity; no self-referential commit hash is embedded in its own manifest.

No runtime/configuration/migration impact. No push or deployment. Production and
normal F&O were not modified; current live release was not polled in this task.
Unrelated pre-existing working changes and other agents' local commits remain.
