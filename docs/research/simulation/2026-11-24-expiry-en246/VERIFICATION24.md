# Verification record

Environment:Windows,Dev working copy,Python in
`C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe`;version/NumPy are bound by freeze24.json.
All main commands use `-B`. No broker/provider/Telegram call or Docker/Production action.

|Command/stage|Result|Receipt|
|---|---|---|
|`run24.py parity`|21 complete records equal|parity24.json|
|`test24.py`|47 pass|test24.json|
|Post-freeze `unittest discover ... -p test24.py -v`|47 pass,15.301s|_local/test24-postfreeze.log|
|`run24.py phase0`|PASS,counts only,no new financial results inspected|phase0-24.json/effective24.json|
|`run24.py prepare`,commit `b15c43f0`|Source/data/receipt freeze before score|freeze24.json|
|`run24.py score`|Exit0;2,742 unique/2,758 indexed records|score24-started.json/ledger-index24.json|
|`verify24.py`|Exit0;1,288,922 fee events;10,290,619 marks;44 fresh reproductions|verification24.json|
|`stress24.py`|Exit0;1,786 scenarios;94 restarts|stress24.json/stress-index24.json|
|`wallet_audit24.py`|PASS;5,484 wallets;282,612 days|wallet-audit24.json|
|Corrected `depth24b.py test/freeze/run`|4 tests;36 independent walks;source manifests match|depthb-*.json/depth-verification24.json|
|`followup_stress24.py prepare`,commit `0877322b`,then `run`|38 scenarios;6 pending/open/pending-exit recoveries|followup-stress24.json|
|`report24.py`|Exit0;zero nominations/qualifications|results24.json/summary24.json|
|`components24.py`|21 paired campaign attributions reconcile|component-attribution24.json|
|Archive member verification and physical separate-directory restore|All2,742 hashes equal|archive24.json/restore24.json|
|`format_tables24.py`|Only identifier pipe escaping;financial text unchanged|formatting24.json|
|`python scripts/build_system_code_atlas.py`|315 runtime modules indexed|docs/SYSTEM_CODE_ATLAS.md|

The general ledger verifier independently reconstructs money/inventory/marks and checks selected
local predicates. It does not independently implement every signal or an exchange matching engine.
The supplemental wallet checker does not call the strategy allowance function. The physical archive
restore supplements the frozen reporter's earlier member-by-member byte check.

Pre-freeze corrections/source-guard refusals are recorded in PREFREEZE_FIXES.md and preserved local
logs. The first quote diagnostic is invalid and retained;its separately frozen correction is used.
The first supplemental wallet assertion misclassified proceeds-funded sale taxes and is retained;
the corrected checker validates the unchanged risk contract. The early stress launch refused the
missing index before computing cases,then ran after scoring. No main score was thrown away or rerun
to select a different policy. Full application tests were not run;this change is isolated research.

Commit identities:main freeze b15c43f0;initial depth100a2e85;versioned depth correction052ac60b;
wallet audit/targeted falsification0877322b. Each commit regenerated the atlas and immediately
verified shared-doc/plan prefixes while preserving unrelated working tails. Final result commit
and postcommit checks are recorded in the delivery and `_local/final-postcommit24.json`.
