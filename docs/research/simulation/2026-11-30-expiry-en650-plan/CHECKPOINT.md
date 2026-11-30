# EN650-EN651 checkpoint after run 2 (2026-11-30)

Tester run 2 (plan `PROPOSAL.md`, SHA-256 `55feec59...d51fa5`, equal to `packet.json`, not independently reviewed) is **done**; validation is pending (last section). Branch
`codex/production-correction-hedge-p0`, local commits only: nothing pushed, deployed, downloaded or sent; Production, C1, NIFTY 2023, sealed and reserved dates untouched; L1 and C1X unused; no TR01 forward date read.
Earlier run: `../2026-11-30-expiry-en643-plan/CHECKPOINT.md`.

## Where things stand

| Item | State |
|---|---|
| EN648 amendment 2 | **done** (`66f93d14`, `freeze648-amend2.json`): `book_age_s` on every measured cue and baseline draw, and a description with books older than 20 s left out beside the full set; no rule, constant or verdict changed; 7 tests (65 in the EN643 folder) |
| EN650 (do real asks fall after an E03.2-style move?) | **NO_ASK_DIP**: 61 bursts (34 put, 27 call) recounted before any quote; 32 picked by E03.2's `plan()` and measured on 9 days (29 unpicked); E = -Rs 4.83 a lot, SE 32.3, p .535, 90% interval -57 to +50; the ask follows the index's next minute (fell Rs 100 when it gave back, rose Rs 144 when it kept going); spread 1 tick; the real ask was below the replay's lane A buy price. EN649 does not open |
| EN651 (E03.2 buys NIFTY only) | **built and tested in Dev, committed** (not pushed, not deployed); the owner promotes it |
| EN649 | **not opened** (NO_ASK_DIP; it needed ASK_DIP) |
| EN645, EN646 (C1X) | not run (earlier run) |

## Commits (all local)

| Step | Commit |
|---|---|
| EN648 amendment 2 | `66f93d14` |
| EN650 rules, code, tests, checker, freeze (before any quote record) | `1814fde7` |
| EN650 result | `7af03b16` |
| EN651 (code, tests, atlas, EN651.md, pin, guide sections) | `47be0bef` |
| This checkpoint | next commit |

## Plan fixes found before any score (`AMENDMENT.md`, A1-A8)

A book after T is stamped T (plan() refuses a later quote); CUE is E03.2's `signal()` on D2 bars (benchmark.py only reads EN584's clocks; parity 4 cues equal on 7 days); `economics43.lot_for` is None after 2026-10-27
(run from its source text, fall back to E03.2's own 65 for Nov 3, 9, 17); the exact BASE draw; silent verdict cases (burst with no baseline, empty resamples, outcome order); snapshot and best-price rules. After the score, one checker
amendment (`freeze650-amend1.json`): the separate rebuild now fully checks every picked BASE draw (368) instead of every twelfth (31); first pass kept.

## Commands (Dev root; Python `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`, `PYTHONPATH=.`)

* EN643 folder tests (65): `-m unittest discover -s docs/research/simulation/2026-11-30-expiry-en643 -p "test_*.py"`. EN650 folder tests (52): the same with `...-en650`.
* EN650 (from a checkout of `7af03b16` or `1814fde7`: EN651 changes `expiry_e02.py`, which the freeze hashes, see `en651_pin.json`): `en650.py recount bursts650.json`, `en650.py parity cue_parity650.json`, `en650.py score results650.json`,
  `check650.py results650.json check_results650.json <history.sqlite> <export folder>`, `anatomy650.py results650.json anatomy650.json`.
* EN651 (in `python-engine`): `-m pytest tests/test_expiry_e032_nifty_only.py tests/test_expiry_main_e032.py -q`; the full suite: `-m pytest -q -p no:cacheprovider` (about 10-20 minutes; wait for the exit line).
* Atlas: `python scripts/build_system_code_atlas.py`. Docs staging: `docs/research/simulation/2026-11-30-expiry-en636/stage_docs636.py stage|verify <MARKER> <section.md>`.

## What the owner can do

* **Promote EN651 through GitHub** when they want E03.2 off SENSEX (Dev commit only; rollback is the setting `EXPIRY_E032_SENSEX_ENABLED=true` or a revert). Nothing in Production changes until then.
* **TR01 exports for EN648** (R2): each NIFTY expiry folder within 35 days from 2026-12-08. After NO_ASK_DIP they are optional: EN648 measures the same idea on E03.2's exact signal and forward quotes.
* The broker and order-size choice (EN643) and R1 of the EN636 plan (skip) are as in the earlier checkpoint.

## Traps

* `freeze650.json`, `freeze648.json` and `freeze648-amend2.json` hash the whole `python-engine/expiry_e02.py`; EN651 changes it, so `en650.py score` refuses on the new file by design. Re-run from a checkout of `7af03b16`; `en651_pin.json` proves `signal()` and `plan()` did not change.
* `common643.check_freeze` needs an absolute path for the freeze file and repo-relative names (with a "/") for hashes.
* The shell has no `python3`; heredocs that carry apostrophes and long text break the tool's shell: write files with the Write tool.
* `Path.write_text` on Windows writes CRLF: the study folders are LF-pinned by `.gitattributes`, the plan folders now pin `AMENDMENT.md` and `CHECKPOINT.md` too. The shared guides carry another author's CRLF tail: use `stage_docs636.py`.
* `python-engine` files are CRLF: edit as bytes.

## Validator

**Validation pending: nothing in this run is called validated.** The family-validator was launched once for this run (EN648 amendment 2, EN650, EN651) and was stopped before it returned a verdict (the harness reported it stopped by the user; no findings, no fix commits, no file changed; its scratch worktree was removed). It has not been re-run: that needs the owner's word. What the tester checked itself: EN650 burst recount and cue parity before any quote record; synthetic gate cases; a separate rebuild importing nothing from the study (3,897 comparisons, 0 mismatches); the folder tests (EN643 folder 65, EN650 folder 52); EN651: 17 new tests, each safeguard removed once to see a test fail, the full python-engine suite once (6,490 passed, 4 skipped, 0 failed, 15:33), the 26 test files that read the shared guides rerun on the final docs (641 passed), `en651_pin.json` (only `run_tick` and `summary_lines` changed). What nobody else has checked: the scripts' run order against the freeze (hashes show which code ran, not when), the full text of EN650.md and EN651.md, the scheduler and Telegram path with a real SENSEX expiry. To resume: launch the family-validator once with this file, `EN650.md`, `EN651.md` and the commits `66f93d14`, `1814fde7`, `7af03b16`, `47be0bef` (re-run the EN650 score from a checkout of `7af03b16`).
