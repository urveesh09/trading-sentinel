# Expiry rounds22/23 independent review and EN246–EN260 design

Start with [REVIEW24.md](REVIEW24.md), then [FAMILIES_EN246_EN260.md](FAMILIES_EN246_EN260.md).

- Accounting:939 unique ledgers checked,43 mechanics tests pass,6 complete records reproduced,
  original screens rederived with zero nominations. Published independent signal verifier reused/reviewed
  where stated; not a second full exchange simulator or a rerun of all original signal/stress receipts.
- New finding: the persistent TREND state has no direction; current-direction mismatch and state age
  merit separate tests. Blanket tightening also discards winners.
- Reporting correction: EN241:0003 retains+4160.36 independent net after its two best days are removed,
  but its continuous legacy wallet loses1124.86 and halts. No qualification changes.
- Supplied ZIP:all69 members checked, SQLite integrity and3,074,195 row-validity/counts checked.
  Three completed-request expiry sessions, one partial expiry and one non-expiry SENSEX session;
  raw seconds have gaps and no depth. No new outcome prices or returns were inspected.
- Next design:10 core families/66 cells plus5 optional families/34 cells,100 variations plus controls.
  These are proposals, unimplemented and unscored. Risk ceiling remains10000 aggregate day commitment
  on a30000 initial research wallet, bounded by actual cash/fees and explicit controller.

## Evidence

`PLAN.md`: scope, contracts, acceptance and rollout. `audit24.json`: financial/test/reproduction receipt.
`context24.json`: descriptive state/direction and all-six-cell tail comparison. `archive24.json`:
checksums, SQLite schema and instrument/time coverage. `checks24.json`/`manifest24.json`: final
artifact and consistency checks. `_local` holds extracted source SQLite and execution logs, ignored
by Git. No raw market data is copied into a tracked artifact.

## Reproduce

In Dev with `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`:

```text
python -B docs/research/simulation/2026-11-24-expiry-en246-review/audit24.py
python -B docs/research/simulation/2026-11-24-expiry-en246-review/archive24.py
python -B docs/research/simulation/2026-11-24-expiry-en246-review/context24.py
python -B docs/research/simulation/2026-11-24-expiry-en246-review/check24.py
```

Requires the exact hash-bound ancestral source/data and local rounds22/23 `_local/score` ledgers, plus
the external ZIP at the documented path. Missing local files are not replaced with zero results.
`audit24.py` runs the original test programs without `--receipt`, reconstructs finances and replays six
existing configurations; it performs no new parameter search. `archive24.py` extracts only the
SQLite into this run and opens it immutable/read-only. It checks aggregate validity, not price patterns.
`context24.py` classifies already-scored campaigns; it does not score a deletion or a new entry policy.

## State

Research and documentation in Dev only. No runtime/normal-F&O/expiry policy/settings changes,
broker/Telegram calls, provider requests, Production export/edit, push, deployment or forward registration.
The release identity in Production was not rechecked. Atlas315 runtime modules unchanged. Other
agents' working changes are preserved. Local commit identity and immediate consistency receipt are
reported in the delivery and ignored `_local/postcommit.json`.
