# Round 24 review and EN246–EN260 proposal

Status: review and design in Dev; no strategy scoring or runtime change authorized by this plan.

## Problem

Audit the EN226–EN245 claims, identify entry/execution/capital limitations, inspect the owner-supplied
`full-seconds-20261124.zip` offline, and specify the next ten research families plus five optional
families. Do not manufacture a positive outcome or treat exposed-history improvements as qualification.

## Files and contracts

- Read frozen rounds 22/23 and their inherited engine, settings, ledger indexes and verification receipts.
- Write only this new review directory and clearly delimited updates to the active shared documentation.
- Preserve prior frozen sources/receipts, all unrelated working changes and Production.
- Inspect the external ZIP read-only. Extract only its SQLite member into this run's ignored `_local`
  directory for an immutable read-only SQL inventory. No provider calls, orders or recorder exports.
- New archive inspection is limited to identity, timestamps, OHLC validity and coverage; do not inspect
  price patterns or score any strategy before a separate implementation freeze.
- Capital for future proposals: Rs30,000 initial wallet; owner-authorized Rs10,000 aggregate day ceiling,
  additionally bounded by cash, fees and reservations. This is a maximum loss allowance, not a target.
  No margin, naked selling, borrowing, top-ups or unrealized-profit financing.

## Acceptance checks

1. Validate inherited freezes, hash every local indexed ledger, re-run mechanics tests without overwriting
   receipts, independently rebuild event cash/whole-lot identities and year sums on all unique records.
2. Re-use the separately written published financial verifier on all unique records, disclose its reuse;
   sample fresh complete-record reproductions and rederive original nomination screens without mutation.
3. Audit the claimed continuous net versus actual cash plus swept vault, entry/stream interactions, 2026
   results, hero dependence, support limits and missing stress panel.
4. Validate archive checksums, safe member paths, SQLite integrity, schema, declared versus actual
   instrument coverage and expiry identities. Report missing observations without forward filling.
5. Research primary sources and give each new family an explicit hypothesis, small variation grid,
   controls, causal input/decision/execution clock, acceptance/learning outcome and data requirements.
6. Save reproducible audit receipts and a complete technical review. New families remain unimplemented
   and unscored. No claim about today's deployed behavior without Production evidence.

## Rollout / rollback

Research-only files and documentation. No migrations, settings, capital, runtime, scheduler or deployment
changes. Any implementation, future-data study or promotion is a separate task. Reverting this review
must not revert other agents' edits. Local documentation commit only; no push or deployment.

## Completed verification / actual state

- `audit24.py`: PASS in623s.43 mechanics tests;939 unique financial files;1553136 fee events,
  8602735 marks and1878 wallets;6 complete-record reproductions;original screens exact/zero nominees.
  Reused financial verifier and independently authored event/cash/lot/year identities are disclosed.
  Full published rule/parity/fresh-process panel and the missing stress panel were not all rerun.
- `archive24.py`: PASS.69 ZIP members,68 expected checksums plus manifest;SQLite integrity;
  3074195 rows independently counted/validity checked;per-instrument coverage reconciled.
  No bid/ask depth or new strategy score.Only identity/time/aggregate validity inspected.
- `context24.py`: existing-campaign state/direction/tail diagnostics saved;not a counterfactual score.
- Developer reporting correction:EN241:0003 stays+4160.36 without its best two days,but its continuous
  net is-1124.86. Directionless persisted trend state motivates a specific new design;no cash bug found.
- `check24.py`: PASS,15 families/100 cells,all shared old working tails/unrelated files preserved.
- Atlas regenerated:315 runtime Python modules,no atlas diff. No runtime suite needed/run.
- No configuration/migration/operational capital impact.No broker/provider/Telegram/Docker/Production
  access,export,push,deployment or forward registration. Local commit identity in delivery and
  `_local/postcommit.json`;immediate postcommit consistency check required before stopping.

## Remaining work

This review/design is complete. EN246–EN260 are proposed,unimplemented/unscored. A separate next
implementation must freeze effective rules and check archive exposure/dated metadata before opening
reserved outcomes,restore the missing execution stress panel,and validate any prospective lead.
No promotion or real-capital recommendation is made here.
