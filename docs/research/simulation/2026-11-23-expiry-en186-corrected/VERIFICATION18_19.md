# Verification and reproduction: EN186–EN200

Dev research only, branch `codex/production-correction-hedge-p0`. No runtime
module, Production file, normal F&O setting, live expiry allocation, broker
order, Telegram message, download/provider call, Docker service, forward
registration, push or deployment was changed by this implementation.
Unrelated dirty files and shared-document tails were preserved.

## Source chronology

|Commit|Role|
|---|---|
|72cc487b|Original ten-family/156-variation proposal|
|c21e0d72|Initial fifteen-family/188-variation implementation freeze, before financial review|
|66c9686a|Versioned strict quote/unknown-progress correction, before corrected score|
|8a652c5d|Eight extra EN196 cap permutations, before primary financial review|
|This result commit|Completed results, independent audits, attribution, stress/portable archives and documentation|

Bound source/rules/data/criteria remain unchanged after their respective
freezes. New reporting/audit helpers are explicitly post-score additions,
hash-bound in their receipts and final artifact manifest. They do not alter
trading decisions. Original17 source/freeze remain preserved; 583 invalid
draft records and logs are archived, explicitly excluded from all results.
Earlier15/16/proposal sources remain dependencies, not rewritten studies.

## Measured checks

|Check|Result/evidence|
|---|---|
|Corrected mechanics|45 tests PASS; `acceptance18.json`; final rerun in final-check receipt|
|Extra EN196 structural tests|4 tests PASS; `freeze19.json`; final rerun in final-check receipt|
|Original parent reference parity|1,530 archived reference arm-days exact; `acceptance18.json`|
|Input parity|Raw arrays match14; database bindings match16; `array-parity18.json`|
|Primary full-grid financial reconstruction|2,640 indexed records; 502,986 fee events; 3,169,221 recorded marked paths; 5,280 wallet paths; `verification18.json`|
|Primary full fresh replay panel|108 complete records reproduced in the independent verification process; `verification18.json`|
|Alias fresh replay panel|108 full reruns across 54 alias groups; `alias-verification18.json`|
|Primary independent classification|582 candidate/cohort checks and 5,280 allowance paths independently reconstructed; `independent-screens18.json`|
|Supplement financial/full fresh checks|All 96 records; 18,616 fee events; 96,010 marks; every full record rerun; `verification19.json`|
|Supplement independent classification|24 candidate/cohort checks; 192 allowance paths; zero-pass joint nominee ceiling verified; `independent-screens19.json`|
|Primary registered stress|250 keys × nine cases = 2,250 ledgers; 98,730 fee events and 545,688 marks checked; `stress18.json`|
|Supplement stress|All 64 primary-index cell/control keys × nine cases = 576 ledgers; 23,428 fee events and 112,886 marks checked; `stress19.json`|
|Actual-tape state persistence|18 restart comparisons over six pre-registered tape/cell cases; `restart-verification18.json`|
|Long call/put symmetry|30 synthetic mirrored cash checks, all fifteen families; `put-symmetry18.json`|
|Component attribution|Every selected primary example and all 24 supplemental candidate/cohorts reconcile by core/add/wing/replacement; `attribution18_19.json`|
|Dormant split-flag audit|2,442 NO_ADD/UPFRONT groups inspected; 702 retained true flags are late LEASE, never native runners; same attribution receipt|
|Portable main/supplement ledgers|All 2,640 + 96 keys reconstructed into separate initially empty caches; 1,881 + 72 unique files; exact per-file hashes; `archive-portability18.json`|
|Portable stress ledgers|Every one of 2,250 + 576 files restored into separate probe caches and hash-verified; `stress-archives18.json` / `stress-archives19.json`|
|Runtime source atlas|Regenerated: 315 Python modules; no atlas diff|

Counts include repeated scenarios and aliases where stated; these are not
counts of unique live trades. Replay-panel counts can overlap; do not sum
them as distinct strategies. Passing fee/ledger audits establishes internal
correctness under declared inputs, not actual fills or market profitability.
No full engine suite was run for this research-only change; the focused
lifecycle tests, archived parity, exhaustive cash/mark audits and fresh
replays cover the modified research contracts. No runtime source changed.

## Exact reproduction

Use `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`, with the frozen
local history and earlier study dependencies present. Do not source runtime
secrets, start a scheduler or contact a broker. Paths below are relative to
`docs/research/simulation/`.

In `2026-11-23-expiry-en186-corrected/`:

```text
python -B -m unittest test18
python -B restore18_19.py --probe
python -B restore18_19.py
python -B verify18.py
python -B audit18.py screens
python -B audit18.py aliases
python -B stress18.py
python -B report18.py
python -B restart_audit18.py
python -B put_symmetry18.py
python -B analyze18_19.py
python -B archive_stress18_19.py
```

Use the actual dedicated interpreter above in place of `python`. Restore
recreates missing `_local` caches from committed archives without running
policies; `--probe` validates all files in separate directories. Stress
archives are ZIPs containing original compressed JSON files; the stress
archiver restores and verifies them separately. Existing frozen score
checkpoints are immutable; fresh-process audits do not replace official
score results. `run18.py score` is the registered full scoring command,
with memoized cash translation independently audited.

In `2026-11-23-expiry-en196-capacity/`:

```text
python -B -m unittest test19
python -B run19.py verify
python -B audit19.py
python -B stress19.py
```

Its registered scoring command is `run19.py score`. Audits can be rerun to
validate existing records; no rule, input or frozen criterion may be tuned
on the results. Primary and supplemental strategy sources are mutually
hash-bound. The registered joint limit is at most two unique DEVELOPMENT
nominees; both sets are empty, independently verified.

## Retained failures and caveats

The deliberate original17 worker stop returned exit −1; this was an explicit
invalidation, not a clean score. Initial synthetic fixture failures and the
raw-byte Git-document verification correction are retained in preparation/
post-freeze evidence and ignored `_local` raw logs. No failed financial run
was quietly adopted. Corrected main score and every final audit/stress/test
process completed with exit 0. Cosmetic inherited console labels such as
`VERIFICATION17` refer to version18 filenames and records; receipts bind
actual source hashes, not those labels.

One wording correction is necessary: the frozen17 prose says added-family
NO_ADD/UPFRONT controls have a nonsplit flag. Some late LEASE flags remain
true. Their native split target is disabled by the called safety function,
and their lease manager exits all open lots. Actual paths are unaffected;
the verified 2,442-group inspection is preserved rather than changing frozen
source metadata after scoring.

Scope is NORMALIZED_BAR_RESEARCH, not exact historical execution: 197 NIFTY,
63 primary SENSEX, 24 separate transport sessions; all previously studied.
Normalized lots 65/20; dated lots/ticks/freeze/fees, volume-unit confirmation
and multi-lot depth are not established. Registered low/close valuation marks
are distinct from fresh decision marks; neither recreates a real order queue.
Unknown exits are separately written off and stop subsequent admissions.
Independent fresh-wallet sessions cannot be passed off as one capital path.
No runtime migration/configuration/rollout is required. Reversal consists
of removing this isolated research registration through Git; no deployed
book/schema has been changed.

See [LESSONS18_19.md](LESSONS18_19.md) for findings and next-study priorities.
The result commit identity is available with `git log -1 -- this-file`; the
immediate post-commit consistency receipt is retained in `_local` and the
delivery names the final SHA.
