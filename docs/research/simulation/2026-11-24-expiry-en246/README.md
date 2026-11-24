# EN246–EN260 offline research

Read [LESSONS24.md](LESSONS24.md), then [ANATOMY24.md](ANATOMY24.md). Current completion is in
[STATUS24.md](STATUS24.md);the immutable freeze-time plan is [PLAN24.md](PLAN24.md).

This is expiry-only research. It is not a full-system Sentinel day simulator,Production event replay,
broker execution or a deployed strategy. The new native comparison uses a conservative causal
minute-to-seconds adaptation of the inherited functions. Old archived reference parity is exact;
that does not establish equivalent live fills on the new dates.

## Files and reproducibility

`freeze24.json` binds source,registered cells,effective settings,receipts,old derived arrays and the
supplied immutable seconds database. `ledger-index24.json` binds local financial records.
`archive24.json` and `restore24.json` bind the archive and separate-directory physical restoration.
Large data/ledgers are intentionally excluded from Git. They are required to repeat the checks.

The supplied archive SHA256 is
`25bb674de26291816bebacec4be0b19510f76bc331578108cd17bc01626a9508`.
The extracted seconds SQLite SHA256 is
`e28375e0cccbfc6bf575f059e046e2a6fb8f8a4aaaf70754c383d809f25718aa`.
The paths are bound in freeze24.json and data24.py. No downloader is invoked by this experiment.

Commands used from `C:\Users\Urveesh\Desktop\trading-sentinel`,with
`C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B`:

```text
run24.py parity
test24.py
run24.py phase0
run24.py prepare                 # then commit the source/data/receipt freeze
run24.py score                   # once only;never delete its started receipt to retry selection
verify24.py
stress24.py
wallet_audit24.py
report24.py
components24.py
format_tables24.py               # formatting-only pipe escaping;financial text unchanged
```

The source filenames above are in this folder;invoke them with their full path. A safe mechanics
rerun that does not rewrite the frozen test receipt is:

```powershell
Set-Location 'C:\Users\Urveesh\Desktop\trading-sentinel'
$sentinelPython = 'C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe'
& $sentinelPython -B -m unittest discover -s docs/research/simulation/2026-11-24-expiry-en246 -p test24.py -v
```

The quote supplement has separate `depthb-*` receipts and a preserved invalid first version.
Its corrected commands were `depth24b.py test`, `depth24b.py freeze`,commit,then `depth24b.py run`.
The targeted post-selection stress was registered with `followup_stress24.py prepare`,committed,
then run with `followup_stress24.py run`. It never altered the original score or screen.

`verification24.json` records 2,742 unique ledgers (2,758 indexed aliases),1,288,922 fee events,
10,290,619 marks,63,668 selected local predicate checks and44 fresh-process reproductions.
`wallet-audit24.json` independently checks5,484 wallet paths and282,612 wallet-days.
`stress24.json` records1,786 scenarios and94 restart cases. The followup adds38 scenarios and6
pending/open/pending-exit recovery cases. Main47 mechanics/prefix tests and corrected depth4 tests pass.
These are research acceptance checks. The full application engine suite was not rerun:runtime
application code/configuration did not change. No profitability or qualification follows from tests.

## Operational scope

All changes are isolated to research and documentation in Dev. No schema migration,configuration
change,broker/Telegram/provider action,new Production export,push or deployment. Existing unrelated
working edits are preserved;shared documentation commits contain only this task's prefixes.
Do not push this branch casually:it also contains other agents' unpublished commits and archives.
Promoting any strategy requires a separate reviewed GitHub path and evidence decision.

The final local result commit is identified in the delivery message and `_local/final-postcommit24.json`.
Frozen source identities are recorded in ANATOMY24.md. The full result tables may be large;use the
ledger index and component attribution to audit a particular cell instead of selecting only winners.
