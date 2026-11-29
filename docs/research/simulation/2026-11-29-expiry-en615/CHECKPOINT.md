# EN615-EN624: checkpoint after session 1

Done: **EN615, EN616, EN617** (including the whole direction lab L1-L5, the A
choice and the single opening of B). **Not validated.** The owner said no
validator was needed this session; the review's single validator run over all
ten remains only if the owner asks. Nothing live, pushed or deployed. No engine,
runtime, setting or Production change.

Governing order: `../2026-11-29-expiry-en615-plan/` REVIEW_RESOLUTION, then
CLAUDE_REVIEW_R1 (C1-C18), then PROPOSAL. At most three families per session.

## Commits (branch codex/production-correction-hedge-p0)

| Step | Commit |
|---|---|
| Planner's plan folder, unchanged | `95414051` |
| Plan slice and count-only lab roster | `f56a66af` |
| EN616 freeze / results | `0f1497d1` / `d82293c3` |
| EN615 freeze / results | `993fda35` / `0a1f8f8a` |
| EN617 code and parity / freeze | `af51833a` / `3be920b4` |
| EN617 A and choice (before B) | `f6791fe9` |
| EN617 B, exposed diagnostics, report | `5e64db53` |
| Session report and checkpoint | the commit adding this file |

## Reproduce

Python `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B -W error::RuntimeWarning`,
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`, run from this folder with
`PYTHONPATH` = this folder, `../2026-11-29-expiry-sensex-open`,
`../2026-11-29-expiry-en604`, the Dev root, `../2026-11-29-expiry-en584`,
`../2026-11-29-expiry-en594`, `../2026-11-27-expiry-en486`.

* Tests: `-m unittest test_spread616 test_score615` (18), then **separately**
  `-m unittest test_lab` (21). Loaded together, an older predecessor adds paths
  that shadow `test_lab` with `2026-11-03-expiry-e031/test_lab.py`, and it
  silently runs no tests.
* EN616: `check616.py results616.json <new>`.
* EN615: `check615_v2.py results615.json <new>` (not `check615.py`, whose horizon
  sale lacks the stated 100% stop). `causal615.py <new>`.
* EN617: `check617.py a|b|exposed <new>`; `parity617.py <new>`.
* **Do not rerun any scoring.** Results are create-only. B was opened once
  (`b-opened.json`); `lab_run.py b` refuses to run again.

Inputs outside Git (hashes in the freezes or receipts): the saved prompt-fill
books `../2026-11-29-expiry-sensex-open/_local/books`, the 19 quote day files
`../2026-11-17-expiry-en/_local/quotes-20261117`, and the six 2019-22 mirrors
listed in `lab-roster.json`.

## Reuse in later families

* Marks (EN616): **NIFTY 6, SENSEX 20** ticks.
* Yardstick (C8): `score615.edge`, `random_intent`, `draw`, `null_summary`,
  `isolated`.
* Lab receipts (C1, no lab change allowed): `a-results.json`, `b-results.json`.
  L2 A mean -0.122, so under C12 a NIFTY pass in EN619 is flagged.
* C6: recount the lattice with `cross608`'s `_avail` test before EN619's freeze.
  The plan's 238 / 191 are upper counts.
* The 2019-22 authorisation covers the direction test only. It does not cover
  any new 2019-22 read by a later family.

## Next

* **Session 2:** EN618 (C7, C9; NIFTY CROSS at 6 ticks, scored once) and EN619
  (C5, C6, C12).
* **Session 3:** EN620 and EN621 write-ups (money not opened: L5 not shown on B;
  L4 negative on A), then EN622 (C15; NIFTY one-second direction only).
* **Session 4:** EN623, EN624, final report. Validator only if the owner asks.
* Keep the 110-signal one-second download on hold until EN618 and EN619 are in.

## Open

* No evidence of the price a real order gets seconds after a cue.
* `CURRENT_STATE.md` and the root guides still hold other sessions' uncommitted
  sections, including the planner's EN615 note; this work committed only its own.
* The code atlas covers runtime folders only, so it is unchanged.
