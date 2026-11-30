# EN643-EN649 checkpoint after run 1 (2026-11-30)

Tester run 1 of the plan (`PROPOSAL.md` v2, SHA256 `f089c74f...4559b`, not independently reviewed) is **done**. Branch
`codex/production-correction-hedge-p0`, local commits only: nothing pushed, deployed, downloaded or run live; Production, C1,
NIFTY 2023 untouched. Validator: see the last section.

## Where things stand

| Family | State |
|---|---|
| EN643 (what E03.2 pays) | **done**, accounting: lane B1 (buy a minute late) +Rs 3,750 at Rs 20 and +4,930 at Rs 0, but 2025 earns all of it, without its two best dates -749; lane A (buy at once) -1,911 and -353 at Rs 0 (no fee change rescues it); 0.15% sale STT present in all 30 sessions from 2026-04-01, no fix needed |
| EN644 (where the dip comes from) | **OPTION_ONLY**: the index gave back anything on only 19 of 37 cues (51.4% < 55%, median -0.14 bp); the option dip is real in the prints (23 of 25 cheaper, median 18 ticks = Rs 67.50 a lot vs 8 ticks = Rs 23.75 at random minutes) but not in the index |
| EN645 (2019-22 index test) | **NOT RUN by the rule** (OPTION_ONLY); L1 unused |
| EN646 (money exam on C1) | **NOT OPENED** (needs EN645 lead); C1 stays sealed; C1X unused |
| EN647 (E03.2 on SENSEX) | **NIFTY only**: 3 of 20 cues (15%) used a stale future (under the one-in-five line); the SENSEX prompt book is -Rs 2,957, which decides it |
| EN648 (forward record) | **registered** before 2026-12-08 (R2); code tested on an invented recorder day only; first forward day is 2026-12-08; judged once at 20 measured cues |
| EN649 (build the wait in Dev) | **NOT OPENED** (needs EN646 or EN648 to pass) |

## Commits (all local)

| Step | Commit |
|---|---|
| Rules and code for EN643, EN644, EN647, AMENDMENT A1-A6, freeze643/644 | `1ece164b` |
| EN643 result | `13b3edd5` |
| EN644 result | `253cda84` |
| EN647 result | `fbe08aae` |
| EN648 registration (rules, code, tests, freeze648) | `cbcc4b08` |
| This checkpoint | next commit |

## Plan fixes found before any score (`AMENDMENT.md`)

* **B2 as written cannot run** (delay 60.25 s needs 120.25 s of sale headroom, the calendar has 120 s) and would delay every sale
  too; B2 is the same contract re-issued at T+60 with a fresh quote (A1).
* EN644 routing, baseline, matching and useful-size definitions made exact (A2); EN643 uses the saved 1-tick books (A3); EN647 stale
  and "more than one in five" defined (A4); EN648 built on an invented day only (A5); sentences (A6): L1 and R2 authorised, C1X only
  after EN645 finds a lead (the owner said to hold it and that they would allow it then).

## Commands (from the Dev root; Python `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`, `PYTHONPATH=.`)

* Tests (55 OK): `-m unittest discover -s docs/research/simulation/2026-11-30-expiry-en643 -p "test_*.py"`.
* Freezes: `make_freeze643.py` (freeze643.json, freeze644.json) in `1ece164b`, `make_freeze648.py` in `cbcc4b08`.
* Runs: `en643.py results643.json`, `en644.py results644.json`, `en647.py results647.json`, `anatomy644.py anatomy644.json`.
* Separate rebuilds (nothing imported from the study): `check643.py results643.json check_results643.json` (260 comparisons, 0
  mismatches), `check644.py results644.json check_results644.json` (1,779 comparisons, 0 mismatches, one buy flag explained by the
  engine trace), `check647.py results647.json check_results647.json` (0 mismatches).
* Forward (from 2026-12-08, after each export): `en648.py day <folder>/<date> day.json`; at 20 cues `en648.py judge verdict.json day-*.json`.

## What the owner can do

* **Broker and size** (EN643): Rs 20 to Rs 10 brokerage is worth about Rs 600 on 25 trades; it cannot rescue 2026 or lane A.
* **E03.2 on NIFTY only** (EN647): a Dev configuration change after the owner agrees; Production is untouched.
* **Export each NIFTY expiry's TR01 folder within 35 days from 2026-12-08** (R2): without it EN648 has no data.
* **R1 of the EN636 plan** (EN641 registration before 2026-12-08): the earlier advice stands (skip); not related to this plan.
* **C1X**: not needed now.

## Traps

* `Path.write_text` on Windows writes CRLF; this folder is LF-pinned, every writer passes `newline="\n"`.
* The B2 lane needs the study-level wrapper (`en644.late_policy`); `Settings.delay` applies to sales too.
* A non-filled order holds the account until its time-to-live ends, so a cue one minute later in the same lane can be refused (seen once
  in B1 on 2025-11-11).
* The shared guides carry another author's CRLF tail: use `stage_docs636.py stage|verify <marker> <section.md>`.

## Validator

**FIXED** (family-validator subagent, Claude Opus 5.5, medium, one pass; result in the session, agent `adcec984bc71e524c`). It re-ran
every command into a scratch folder (7 outputs byte-identical), recomputed the EN643 money from the raw orders (B1 +3,750.05, A
-1,910.53, Rs 0 / 10 / 15 rows, 2 and 3 lots, break-even 83.56, STT in all 30 sessions from 2026-04-01), rebuilt lanes A, B1, B2 on
three dates against the raw minute data (same contract, 0 / 60 / 120 s, every fill one tick off the open, inside its limit), recounted
EN647 from the raw history (20 cues, 3 stale), and checked EN648 imports E03.2's own `signal()` and `plan()`. **One defect, prose
only:** EN643.md said B1's 2026 loses -1,782 "even with free brokerage"; -1,782 is the Rs 20 figure and the Rs 0 figure is -1,263
(validator commit `54de278f`; the same line in the three shared guides fixed in `88edad85`). No result file changed. Not checked by
the validator: EN584 and prompt-fill fills beyond the three rebuild dates, check644's own pass/fail logic, the full text of EN648.md,
and that the scripts ran only after the freeze (the hashes prove the committed code ran, not when).

Its three questions: (1) EN648 stamps every option quote fresh at T (looser than live's 20 s) by design; (2) the date refusal
compared names as text, **fixed after the validator in `freeze648-amend1.json`** (tested, not re-validated); (3) `plan()` uses E03.2's
lot caps with the Rs 30,000 budget, which only affects which contract is picked.

Commits after run 1: `6293cee1` checkpoint, `54de278f` validator fix, `88edad85` guide wording, EN648 amendment 1 (next commit).
