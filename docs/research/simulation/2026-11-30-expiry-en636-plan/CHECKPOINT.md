# EN636-EN641 checkpoint after run 1 (NIFTY only), 2026-11-30

Tester run 1 of 4 is **done**. **Nothing validated**: the owner said not to run the validator on this run.
Nothing live, pushed or deployed; no download, no provider call, no Production edit, no setting or
migration change. Branch `codex/production-correction-hedge-p0`, local commits only.

## Where things stand

| Family | State |
|---|---|
| Engine extension | built, tested, committed alone |
| EN637 (NIFTY) | **gate FAILED** on the 56 evaluation dates; one scoring, no refit |
| EN638, EN639, EN640 (NIFTY) | **NOT_OPENED** by the frozen gate rule; EN638/EN639 coded, tested and frozen, never run on evaluation dates |
| EN636 (NIFTY) | **scored**: random tickets lose (cheap −₹95 on ₹155; nearest −₹78 on ₹577; 0 of 2,000 cheap runs ahead) |
| EN642 (extra, owner's instruction, description only) | **CLOSE** (rule `5f40f890`, result next commit): the option market's rms miss of the official value is at or below both of ours at 15:20 (4.66 vs 5.02 / 4.82; a tie) and at 15:25 (2.10 vs 3.79 / 3.27; clear), and 0.72 vs 3.7 / 3.1 at 15:28. Settlement idea closed for NIFTY; rule recommends **not opening SENSEX**. The 56 dates now count as seen for EN638 |
| EN641 | not touched; needs sentence R1; **registration commit is due before 2026-12-08**. The planner's advice after EN642: skip R1 (NIFTY could only register random batting, already answered, and the fade, closed by the gate); the owner decides |
| SENSEX (all families) | not started; needs D1 (and O1 for the 42 older dates as fit dates) |

## Commits (all local)

| Step | Commit |
|---|---|
| Engine: late calendar and cash settlement | `422f400f` |
| Plan slice, data checks, AMENDMENT A1-A3 | `e07619ad` |
| Joint freeze EN636-EN639 (rules, seeds, roster, hashes) | `7582a7c8` |
| EN637 result (gate fails; EN638/EN639 not opened) | `6612ba28` |
| EN636 result | `515cfee8` |
| This checkpoint (run 1) | `96edaf93` |
| EN642 rule, code, hashes, before any figure | `5f40f890` |
| EN642 result and checkpoint update | next commit |

Study folder `docs/research/simulation/2026-11-30-expiry-en636/` (notes `EN636.md`, `EN637.md`, `EN638.md`;
`PLAN.md`). Plan folder is the planner's, unchanged except `AMENDMENT.md` and this file.

## What the data checks changed (read before reusing the roster)

* The stored NIFTY `kind='daily'` close is **not** the official close on 11 early-2024 dates (2024-01-04 to
  2024-05-16): it equals the 15:29 bar's close. The plan's own check caught it. Those 11 are dropped; 72 dates
  kept (2024: 16, 2025: 26, 2026: 30). The check was changed to a majority rule (A1) so stale deep-option prints
  do not drop dates by the quantity under test.
* Seven of the 11 have the official close in the post-15:30 index rows; not used (would be a new data rule).
* Each option contract's rows run back about a week before expiry: any raw query must filter
  `substr(datetime,1,10)=<expiry>` (a rebuild bug of mine, caught by the cross-check).

## Commands (from the Dev root; Python `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`, 3.11.9, NumPy 1.26.4)

* Engine gate: `-W error::RuntimeWarning -m unittest docs.research.simulation.expiry_replay.test_engine ...test_bars ...test_cp_underlying ...test_decision_open ...test_entry_clock ...test_protection ...test_settlement` (76 OK); `-m ...expiry_replay.parity` (24 books, 256 orders); `-m ...expiry_replay.raw_parity` (401 chunks, 158,831 packets).
* Default identity: the HEAD engine and the new one on 24 real archived EN564 sessions × 2 settings: 48 books,
  144 orders, byte-identical (`identity_check_engine.py` in the study folder, setup in its docstring).
* Study tests: `-m unittest discover -s docs/research/simulation/2026-11-30-expiry-en636 -p "test_*.py"` (18 OK).
* Rebuild chain: `build636.py` (72 sealed sessions into `_local/sessions`), `fit636.py`, `make_study638.py`,
  `workflow count` then `workflow freeze` on `study638.json`, `make_freeze636.py`, `gate637.py`, `describe637.py`,
  `tickets636.py <out>`, `check636.py tickets|gate|expect ...`, `score636.py`, `describe636.py`.

## Verification results

* Gate rebuild with separate code: beta, b, k, 28 floors and all gate figures agree to 2e-16.
* Tickets: 5,325 × 6 = 31,950 engine books, each audited; separate rebuild from raw rows: 0 mismatches.
* Exact expectation of the 2,000-run draws agrees with the simulation within sampling error.
* One defect fixed after the first EN636 run (pool builder ignored "must be fillable"): `freeze636-amend1.json`,
  rejected output `results636-v1-rejected.json`. `check636.py` gained the `gate` and `expect` actions after the freeze.

## Artifacts outside Git

`_local/sessions/` (72 snapshots, 137 MB, hashes in `sessions636.json` and `freeze638.json`) and
`_local/tickets636.json` (6.9 MB, SHA256 `64e7defef1bb24152e729edb971fe1c8d083b61ce42c44c1fa5f89f648544407`).
No process is running.

## Traps

* `Path.write_text` on Windows writes CRLF; the repo pins LF for this folder (`.gitattributes`), so every writer
  passes `newline="\n"`. Freeze hashes are over working-file bytes.
* The engine seals refuse the 52 C1 dates even for a synthetic test fixture; use an open roster date.
* The shared guides carry another author's CRLF tail: use `stage_docs636.py stage|verify <marker> <section.md>`.
* `check636.py` re-implements everything with no engine, policy or estimator import; keep it that way.

## EN642 (extra run after run 1; `EN642.md` in the study folder)

Who guesses the official close better, the option market (K + C - P at the nearest strike) or our frozen EN637 mean /
the no-fit blend? NIFTY 2025-26, 56 dates, 15:15 / 15:20 / 15:25 / 15:28. **CLOSE**: market rms 7.68 / 4.66 / 2.10 / 0.72
points; frozen 8.27 / 5.02 / 3.79 / 3.71; blend 8.16 / 4.82 / 3.27 / 3.15. 15:20 alone is a tie (bootstrap 90% range
crosses zero); 15:25 and 15:28 are clear. In 2026 the market leads at every clock; in 2025 ours were level at 15:15-15:25.
Separate rebuild from raw rows: 224 rows, 0 mismatches. 17 new tests (study folder 35 OK). Run with
`en642.py <out>`, `check642.py <results> <out>`; `make_freeze642.py` wrote `freeze642.json` before any figure.
Consequences: EN638/EN639/EN640 stay NOT_OPENED for NIFTY; **SENSEX not recommended** (D1/O1 not needed); R1 is the
owner's call (advice: skip). The only untried angle is constituent-level prices (the known part of our estimate is off
by about 3 points even at 15:28, which two minutes of random walk cannot explain): untested, needs new data and a new plan.

## Next runs (as written after run 1; superseded by the EN642 result above unless the owner says otherwise)

* **Run 2 (needs R1, owner's sentence):** EN639 and EN640 are NOT_OPENED for NIFTY by the gate. What remains is the
  **EN641 registration commit before 2026-12-08**. Under the plan, model arms (F638, F639) register only for an index
  whose EN637 passed, so on NIFTY only the model-free arms (F636, and F640 if the owner wants a lead check) can be
  registered; the owner should say which. The registration scorer, fixtures and tests on a TR01 export are not built.
* **Run 3 (needs D1; O1 optional):** SENSEX EN637 (fit on the 42 older dates if O1, else SENSEX 2025's 22), then EN638 and
  EN636 only if its gate passes. The SENSEX daily-close sanity check must be run first: the stored daily closes
  were last-tick on some NIFTY dates and SENSEX has none stored.
* **Run 4:** SENSEX EN639, EN640 and the report.
* A new NIFTY settlement model would need a new plan (more fit dates, a drifting offset) and fresh evaluation dates:
  2025-26 is now seen. The forward recorder is the source.
* Run the family-validator on this whole run before anything is called validated.
