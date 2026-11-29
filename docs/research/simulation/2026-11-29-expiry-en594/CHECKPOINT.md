# EN594-603 tester checkpoint: foundation done, no family reported yet

Written 2026-11-29 because the owner is compacting the session. Stopped here on
their instruction.

## The task

Owner: "This is the plan of the planner. No need to run the validator at all,
developed and test it and get me the results. Of course, you have to ensure
correctness in your work." The controlling session is developer and tester: no
subagents, no family-validator. The owner will repeat the prompt after compaction.

## Read first, in this order

1. This file.
2. [PLAN.md](PLAN.md): conditional-stage rules, fixed before any new count or
   price. Do not change them after looking at results.
3. [PROPOSAL.md](../2026-11-29-expiry-en594-plan/PROPOSAL.md): governing rules
   for EN594-EN603.
4. `common594.py`, `predicates594.py`, `table594.py`, `parity594.py` and
   [table-parity.json](table-parity.json) (the summary, not the table).
5. For the money stages only:
   [EN584 benchmark.py](../2026-11-29-expiry-en584/benchmark.py),
   [EN584 checkpoint](../2026-11-29-expiry-en584/CHECKPOINT.md) and the
   [engine README](../expiry_replay/README.md).
6. [Testing playbook](../../../agents/family-research/TESTING_PLAYBOOK.md).

Do not print `_local/table594.json` (about 23 MB). Read it with scripts.

## State

| Stage | State |
|---|---|
| Plan slice | committed `6a9dadb7` (planner base `0707ef27`) |
| Shared table and parity | done; committed with this checkpoint |
| `test_594.py` | NOT WRITTEN |
| EN594-EN603 | NO report, disposition, freeze or price yet |

No order has been priced and no money result exists in this run.

## What is verified

[table-parity.json](table-parity.json), 139 dates (76 NIFTY, 63 SENSEX), 52,125
minute clocks. Table SHA256 `96755f26...1061`.

* My separate predicates against the isolated Production `signal`, whole day
  (a clone with only the window widened) and the original window: 0 mismatches
  of first refusal, 0 of pass or direction, 0 of ER or ATR on passes.
* Research vectorized E03 before its option mask equals the pure signal: 0
  mismatches for 780-899 (E032) and 780-869 (E03_ENV).
* The research mask (`available`: every strike in the cover band needs finite
  quotes) is a real extra gate. It removed 2 clocks, in both arrays:
  NIFTY 2026-09-15 14:19 (-1) and SENSEX 2026-02-19 14:03 (-1). No additions.
* EN585's `EARLY_BASE_SIGNAL_ABSENT` flags agree with this clean rebuild at all
  6,840 NIFTY 13:00-14:29 clocks. The ledger hash equals EN585's receipt.

Raw all-pass counts (preliminary inputs for EN594/595, not yet a report):
NIFTY 158 over the whole day, 37 inside 13:00-14:59; SENSEX 70 and 20. All
counts outside the window are counterfactual.

## Cache hazard found, and my own mistake

`2026-11-03-expiry-e031/lab.py` caches research directions under `id(tape)`, a
memory address Python reuses. EN584's `state()` happens to evict a tape's
entries in its last step (`prefix14.signal_for_prefix`). **My first table builder
called the research function after that step**, so its entries outlived the tape
and a later tape read another date's signals. Seen directly: 2025-03-20 read
2025-02-06's entry (bar 808), 2025-09-16 read 2025-04-17's (bar 833).

* That table is rejected and kept as `_local/table594-rejected-stale-cache.json`:
  `e032` wrong at 17 clocks and `e03` at 14, on 9 dates; no other field differs.
  No report or number was taken from it.
* Fix: `table594.own_signal_scope` evicts before and after, and the builder now
  fails unless each masked research array equals that tape's own vector after
  the mask. It passed on all 139 dates.
* EN584's census walk (`state`, `raw_plans`, expression) leaves 0 cached
  entries for any NIFTY or SENSEX tape, so it cannot pass signals between dates.
  EN585's exact walk was not replayed; its saved flags match, as above.
* Older studies that walk dates one at a time were NOT checked.
* For EN596: `_local/cache-origin-probe.py` produced the two examples against
  the pre-fix builder. With the fix it may no longer reproduce, so write a small
  self-contained reproduction (call `L4.M.directions` after `state()` with no
  eviction during `M.panels`). `_local/cache-en584-walk-probe.py` is the EN584
  walk check.

## Facts already established (do not re-derive)

**Source identity.** Production `expiry_e02.py` SHA256 `fcc24174...ad47`; Dev's
`signal` and `_count` are AST-identical. `common594.cloned_signal(low, high)`
changes only the window constants.

**Research chain.** `E032`: PULLBACK, look 10, efficiency .7, stretch 4, 780-900;
`E03_ENV` is the same with end 870. Unmasked vector:
`M.data8.L7.L4.M.directions(tape, rule)`. The builder `S9.e03_dirs` applies the
coverage mask. P21 EARLY (780-869) = `e03` and finite OI score `S` and
`d*S > q9["REF"]` (80th percentile, previous 20 covered sessions). LATE
(870-899) = `base14["N"]` plus 3-minute futures progress and the chosen option's
bid progress. SENSEX uses CROSS. Dispatcher: `market_plans` in
`2026-11-27-expiry-en486/intent44.py`. P21 is fully rebuildable on 23 of 76
NIFTY dates (`certain_p21`); the other 53 are archived output only. The table
stores `S`, `oi_threshold`, `late_base`, `fut3_*` and `bid3_*` (any same-side
strike, as EN585 did, not necessarily the chosen one).

**EN584 money pipeline.** `benchmark.choose/policy/CALENDAR/SCENARIOS/group`;
retained books `EN584/_local/benchmark-books/NIFTY-*.json`, keys like
`E03.2_RAW|0.25|1|0|0` (primary A) and `...|0|1` (B); per-date snapshots in
`EN584/_local/benchmark-minute`; actionable cues in `benchmark-counts.json`.
`choose` reads the module-level `CALENDAR` for `entry_deadline`, so a new window
needs its own calendar there too. From `bar_replay.simulate`: a cue at minute e
fills on the bar opening at e+60 s. That makes 903 the last late cue with a full
hold, as in PLAN.md. Cover this with a synthetic test before the freeze.

**EN597 inputs.** Existing archive (path in
`2026-11-28-expiry-en564/roster.json`, table `candles`) has BOTH 1 s futures and
1 s index on admitted dates: NIFTY 2026-08-25, 09-01, 09-08, 09-15, 09-22,
09-29, 10-06, 10-13, 10-19, 10-27 and SENSEX 2026-08-20, 08-27, 09-03, 09-10,
09-17, 09-24, 10-01, 10-08. Futures start about 12:30 (NIFTY 10-27 has the full
day). EN564 session manifests carry no futures. Query admitted dates only.
Before counting, build phase-0 minute bars and compare them (index AND futures,
which also checks the contract) with the minute tape.

**Nearest prior work for EN598/599.** EN564-573 morning and all-day
continuations lost (different sources); EN256/337/400/425 earlier-hour variants;
EN306 `signals29.aux` (CUSUM impulses remembered while the router is UNCERTAIN);
EN523 no-pullback continuation (one received-depth date); EN14, EN283. No exact
alias has been checked event by event yet.

## Remaining work, in order

1. `test_594.py`: random synthetic bars (predicates against the pure signal),
   reporting-order permutation, the clone's single-gate check, an outer-window-
   only clone shown to be inert, unknown OI threshold labelled UNKNOWN rather
   than no signal, cache-scope eviction.
2. EN594-EN596 (`diagnose594.py`): day-clock map and waterfall by window;
   failure masks plus single and pair soft-predicate ablations; check in-window
   joint masks against EN516 `2026-11-28-expiry-en516/anatomy46.json` on
   admitted dates ONLY (that receipt spans a wider calendar: filter at load,
   never print or use other dates); P21 traces; gate inventory and fidelity.
3. EN597 (`clock597.py`): 1 s, 10 s and 60 s polls on the same features, then
   phase offsets 0-50 s after the parity step.
4. EN598/599 (`entries594.py`): count and alias check; commit a freeze; price
   only what PLAN.md's floors open; then `recompute594.py` from raw rows.
5. EN600-EN603 under PLAN.md's gates. EN603 is synthetic-only unless EN602
   qualifies an auxiliary.
6. REPORT, final checkpoint, one result commit per family actually run.

## Commands

From the repository root, in Bash:

```bash
S=docs/research/simulation/2026-11-29-expiry-en594; E=docs/research/simulation/2026-11-29-expiry-en584
export PYTHONPATH="$(pwd -W);$(cd $E && pwd -W);$(cd $S && pwd -W)" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
PY=C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe
$PY -B -W error::RuntimeWarning $S/table594.py $S/_local/<new-table>.json      # about 70 s; never overwrites
$PY -B -W error::RuntimeWarning $S/parity594.py $S/_local/table594.json <new-receipt.json>
```

Each commit: add a short guide section with
`2026-11-28-expiry-en574/stage_docs574.py stage <MARKER> <section.md>`, commit,
then `verify <MARKER>` at once. End commit messages with the two attribution
lines used in `git log`.

## Boundaries

Production is read-only. No download, export, broker call, setting, migration,
push or deployment. C1, reserved NIFTY 2026-11-23 and SENSEX 2026-11-19 and
unknown-exposure dates stay unopened. SX and T1 are never rescored and S1 is not
priced. Do not run `sessions574.py build`. Never edit frozen study files or
receipts. Leave the unrelated dirty work alone (8 tracked files, 944 insertions
and 253 deletions, plus untracked files): no `git add -A`, revert or stash.
Other sessions commit to this tree, so check `git log` and status first.
