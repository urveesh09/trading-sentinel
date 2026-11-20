# EN146–EN160 — completed research, no nomination

Read LESSONS13.md first, then ANATOMY13.md and COMPONENTS13.md. Every available
cell/control is in ANATOMY13-tables.md. All history is already-studied evidence.
No Production, normal F&O, sizing or forward registration change.

## Reproduce verification without reselecting strategies

Use C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B from this folder.
Data paths and source versions bound in freeze13.json must still exist.
Run these scripts in order: restore13.py; -m unittest test13 test_study13;
finish13.py verify; verify_risk13.py; finish13.py report.

Do not regenerate the freeze, delete start markers or rescore to improve results.
restore13 reconstructs ignored caches from committed gzip archives, checking
record hashes, without running policies. No provider/network calls are needed.

## Evidence and corrections

- ee45eb56 froze162 cells,392 controls,7 references.120 supported minute cells;
  42 fine/stock cells source-gated.197 NIFTY,63 SENSEX,24 separate transport days.
  479 calculated records plus108 aliases; not587 independent hypotheses.
- a8c745d3 registered the source-only EN148 reset-day budget correction before
  financial inspection. SELF_AUDIT13.md/risk-audit-freeze13.json bind it.
  evaluation13.json is final selection view; raw results13.json retained.
  risk-corrected13.json.gz replaces72 views, unchanged wallets/rules/gates.
- finish13.py preserves frozen verify13.py but checks native incremental sweep
  rounding separately from new-wallet maximum rounding. No P&L change.
- Verification:43 unit tests,2553 predecessor arm-days;587 ledgers,42029 parent
  identities/84195 fee events,63 fresh policy/cohort reruns;72 corrected views
  and5 full risk-policy reruns. All pass. Final nominee list is empty.

ANATOMY13-tables.md, COMPONENTS13.md and quarterly13.json use corrected views.
Original proposal/review remains in REVIEW13.md and proposal-* files.
validation13.json describes the older e3c97558 proposal review, not this score.
VERIFICATION13.md records commands/limits; final-files13.json binds LF-normalized
texts and raw binary archives. Compressed full event ledgers are portable.

No download, broker/Telegram, Docker or Production operation was performed.
No runtime/config/migration change; full runtime suite was not run.
Local Dev commits only: nothing pushed/deployed. Rollback removes research
commits only, with no book/schema migration. Qualification remains unresolved.
