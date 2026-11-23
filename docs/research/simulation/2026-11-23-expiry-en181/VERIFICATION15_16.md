# Verification of the EN171–EN185 implementation

Research-only Dev work on `codex/production-correction-hedge-p0`. Main frozen sources: `b3e3746f` and canonical correction `5e1e6a63`; extra source/audits: `c3755060`. Result commit identity is in the final delivery and the ignored local postcommit receipt. No push, Production inspection/change, Docker action, provider call/download, broker order or Telegram message was performed in this task. Normal F&O and live expiry settings are unchanged. No migration or live rollback is needed.

## Contracts checked

The tests exercise completed-observation timing, elapsed holding time with missing rows, entry-cutoff rejection, actual-time cooldown, whole lots and fees/reserves, net floors, proof renewal, negative/absent proof, extra-time state, banker exits, refreshed/rearmed anchors, bounded replacement funding, one chronological wallet, collision priority and deterministic depth consumption/restart. They also isolate the split-runner branch correction and canonical-control identity regression.

The legacy reference track reproduces **4,329 arm-days** before the new main score. The extra track reproduces **3,738 strict-reference arm-days**. These are deterministic arm comparisons on repeated history, not independent market evidence.

The final combined source test command initializes `run16` first so its explicit import paths expose both test modules. It runs **40 main + 21 extra = 61 tests**. The first combined invocation, `python -m unittest test15 test16` from the extra folder, produced an import error for the sibling `test15`; the 21 extra tests passed. This was a command search-path error, corrected without changing registered sources. Initial fixture failures and their pre-score corrections remain in `preparation15.json` and the local preparation logs. No failing test was hidden or excluded from the final suite.

## Completed financial and independent audits

|Audit|Main 15|Extra 16|
|---|---:|---:|
|Ledger records, including aliases|1,128|600|
|Chronological wallet paths reconstructed|2,256|1,200|
|Marked day-equity paths checked|219,094|128,904|
|Parent cash-flow records checked|100,556|66,370|
|Fee-event calculations checked|201,118|132,652|
|Independent financial flags reconstructed|2,000|1,030|
|Complete fresh-process ledger reruns|81|42|
|Additional fresh alias ledger reruns|36|50|
|Independent candidate/cohort classifications|200|103|

All pass. Counts include scenarios, controls, aliases and repeated sessions; they must not be represented as independent trade samples. The independent classification auditor reconstructs changed-parent/support counts, financial gates, neighborhood conditions, primary scope, the component ablation rule and nomination deduplication. The joint maximum is two development nominations across both rounds. **Actual nominations: zero.**

`reference-audit16.json` checks all **1,104 non-reference main records**, observes **zero partial-runner events**, corrects six diagnostic N/B1 reference ledgers separately and proves all main candidate checks/nominations identical. The corrected reference view is labelled in the reports; the original main archive is preserved. This is an isolated research-wrapper correction, not a claim about Production behavior.

`archive-portability16.json` records a missing-cache rehearsal for both archives. One known cache file per round was temporarily retained outside the cache, restored by streaming the committed archive, and checked against its original per-file SHA. Every archive record was then checked. No strategy was executed by restoration. This proves the ledger archives can recreate their caches; it does not bundle all external market source data.

`presentation-corrections16.json` records corrected report-only title/filename/escaped table cells and verifies table widths. No financial archive, gate or nomination is changed by presentation corrections.

## Reproduction

Use the frozen external DB/ZIP/export inputs named and hashed in the registration. New or mutated provider databases are not equivalent inputs. Start in this extra-family folder in Dev:

```powershell
$researchPython = 'C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe'
& $researchPython -B -c "import run16; import unittest; s=unittest.defaultTestLoader.loadTestsFromNames(['test15','test16']); r=unittest.TextTestRunner().run(s); raise SystemExit(0 if r.wasSuccessful() else 1)"
& $researchPython -B restore15_16.py
& $researchPython -B ../2026-11-23-expiry-en171/verify15.py
& $researchPython -B verify16.py
& $researchPython -B reference_audit16.py
& $researchPython -B audit_checks16.py
& $researchPython -B audit_aliases16.py
& $researchPython -B publish_final16.py
```

Each completed command exits 0. The first run of the main score was deliberately stopped, exit 1, after 42 complete ledgers to register the canonical identity correction. Those 42 hashes are preserved in `canonical-correction15.json`; the same started marker/checkpoint resumed and completed. Both finished score commands and every final audit exit 0. A source-frozen score can be resumed with `run15.py score` or `run16.py score`; do not delete the started markers/checkpoints, retune policies, or treat a restart as a fresh experiment.

Local command logs are under each ignored `_local/` directory. Public JSON receipts retain counts, hashes, comparisons and sampling keys. The system atlas was regenerated with `python -B scripts/build_system_code_atlas.py`: **315 runtime modules, no atlas diff**. The full runtime engine suite was not rerun because this task changes only isolated research source and documentation. Research tests and ledger audits are the relevant checks; they are not a substitute for runtime integration checks if a strategy is later promoted.

## Material limits and completion status

- All 125 finite variations were implemented and assessed; no extra tuning was added after financial inspection. No future profitability or absence of loss is established.
- Main market scope is 197 NIFTY and 63 SENSEX sessions, plus 24 older separately funded SENSEX transport sessions. The portfolio experiment uses the 260 covered main dates; no overlapping covered dates exist, making its collision-priority axis inert on these inputs.
- Exact dated contract lot/tick/charge evidence is unavailable. All money is explicitly normalized minute-proxy research, not historically exact broker execution. The source registrations bind the declared specs and effective rules.
- EN179 has verified recorder integrity and an execution kernel, but only one recorded expiry. It cannot meet the frozen minimum of 20 funded matching exit episodes over ten expiries. Its financial result remains inconclusive; synthetic P&L was not substituted.
- Gaps, stale quotes, queue position, latencies and auction fills cannot be settled by minute bars. Safety floors are exit intentions, not guaranteed liquidation proceeds. Full-premium plus modeled charges constrains the simulated loss allowance.
- Implementation, scoring, audits, portable archives, anatomy, component ledger, lessons and handover are complete. Remaining work is explicitly future evidence/qualification, not an unreported passing strategy or a pending deployment.
