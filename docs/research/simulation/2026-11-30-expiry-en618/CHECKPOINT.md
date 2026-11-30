# EN615-EN629: checkpoint after session 2

Done: EN615-EN621. EN620 and EN621 are write-ups only. **Nothing is validated**
(the owner asks for a validator only when they want one). Nothing live, pushed or
deployed; no download; no engine, runtime, setting or Production change.

## Governing order

* EN615-EN624: `../2026-11-29-expiry-en615-plan/` REVIEW_RESOLUTION, then
  CLAUDE_REVIEW_R1 (C1-C18), then PROPOSAL.
* EN625-EN629: `../2026-11-29-expiry-en625-plan/` (same order). Owner message
  and the four sentences, verbatim: [PLAN.md](PLAN.md). At most three families
  per session; one lot, Rs 30,000, shared Rs 10,000, no ticket limit.

## Commits (branch codex/production-correction-hedge-p0, local only)

| Step | Commit |
|---|---|
| Session 1 (EN615-EN617) | `95414051`..`d574ca4a`, see `../2026-11-29-expiry-en615/CHECKPOINT.md` |
| Planner's EN625 folder, bytes unchanged | `36723de3` |
| Cues, counts, parity, causal, rebuild script | `11e00b89` |
| EN618 and EN619 freezes (before either score) | `8c7127a9` |
| EN618 result | `58b78faa` |
| EN619 result | `e0d6612a` |
| EN620/EN621 write-ups, report, checkpoint | the commit adding this file |

## Reproduce (never rerun a score)

Python `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B -W error::RuntimeWarning`,
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`, from this folder with `PYTHONPATH` =
this folder, `../2026-11-29-expiry-en615`, `../2026-11-29-expiry-sensex-open`,
`../2026-11-29-expiry-en604`, the Dev root, `../2026-11-29-expiry-en584`,
`../2026-11-29-expiry-en594`, `../2026-11-27-expiry-en486`.

* Tests: `-m unittest test_618` (20). Session 1's: see its checkpoint (run
  `test_lab` alone).
* Rebuild: `check618_v2.py results results618.json <new>` and the same for
  `results619.json`; `check618.py cues <new>`. Use v2 for results (v1 differs
  only in what "attempted" means and stops on one 40-tick refusal).
* `parity618.py <new>` and `causal618.py <new>` (about 7 minutes) read no
  outcome. `study618.py run` refuses once results exist.
* Outside Git: `_local/books618`, `_local/books619` (hashes in the results).

## Reuse and traps

* `cues618.cross13` / `lattice` / `incremental` take a panel tape;
  `money618.policy`, `whole_book`, `dispositions` and `Source` run any CROSS-shaped
  list through the prompt-fill lane.
* EN625 test **(g) is NOT_OPENED for good**: EN619 SENSEX was not a lead. Its
  freeze must say so (C15). (h) waits for EN627.
* EN629 stays closed: EN618 failed.
* No passing source from this session. EN624 part A needs two per index, and
  EN618 and EN619 count as one nested source (C17). In EN628, EN618's rule can
  only be CONTROL_ONLY because it failed (EN625 plan, C13).
* NIFTY added-signal reversal in EN619 is a post-hoc observation, not a rule.
* The 2019-22 authorisation covered EN617's direction test only.

## Next

* **Session 3:** EN626 phase A (EN625 plan C7, C8, C17; its download sentence;
  only through the breeze-history-download skill, at most 260 requests), EN627
  (C10, C11), EN622 (or its NOT_OPENED note if the owner says so).
* **Session 4:** EN625 (one opening; its freeze holds everything first), EN626
  phase B, EN623.
* **Session 5:** EN624 (part B is EN628), EN628, EN629 decision, final report.

## Open

* No evidence yet of the price a real order gets seconds after a cue.
* `CURRENT_STATE.md` and the root guides still hold other sessions' uncommitted
  sections; this work committed only its own.
* The code atlas covers runtime folders only, so it is unchanged.
