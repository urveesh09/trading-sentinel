# EN622-EN635: checkpoint (all sessions of the EN630 plan done)

Done 2026-11-30: EN622-EN624, EN626 (blocked), EN627, EN623, EN628/EN635,
EN630-EN634, EN625. **Nothing validated** (owner asks for a validator only when
wanted). Nothing live, pushed or deployed; no download; no engine, runtime,
setting, skill or Production change. [Report](REPORT.md).

## Governing order

`../2026-11-30-expiry-en630-plan/` (REVIEW_RESOLUTION, then CLAUDE_REVIEW_R1,
then PROPOSAL), then the EN625 and EN615 plans for their own families. The owner's
messages and decisions D1-D6: [PLAN.md](PLAN.md).

## Commits (branch codex/production-correction-hedge-p0, local only)

| Step | Commit |
|---|---|
| Planner's EN630 folder, bytes unchanged | `1f436536` |
| EN628/EN635 registration | `7649e018` |
| EN623 cuts freeze / result | `b2406555` / `5b60629c` |
| EN627 freeze / result | `63e40311` / `95b53f1b` |
| EN630 stage 1 freeze / result | `288d75a5` / `c3e8e143` |
| EN622, EN626, EN631, EN632 notes | `7645d902` |
| EN625 freeze / one opening | `6d7ccb48` / `d87fcc66` |
| EN624, report, checkpoint | `756d799e` |
| One-second pilot freeze / result | `44371866` / the commit adding EN626P.md |

## Used up, never rerun

* **EN625's opening** (`opening625.json`, 09:48:35 IST). The 42 older SENSEX
  expiries are now exposed. `study625.py open` refuses a second run.
* The scores of EN623, EN627 and EN630 stage 1.

## Reproduce (read-only)

Python `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B -W error::RuntimeWarning`,
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`, from this folder with `PYTHONPATH` =
this folder, `../2026-11-30-expiry-en618`, `../2026-11-29-expiry-en615`,
`../2026-11-29-expiry-sensex-open`, `../2026-11-29-expiry-en604`, the Dev root,
`../2026-11-29-expiry-en584`, `../2026-11-29-expiry-en594`,
`../2026-11-27-expiry-en486`.

* Tests: `-m unittest test_627 test_623 test_630 test_625 test_626` (48).
* Rebuilds (new output names): `check627.py results results627.json <new>`,
  `check623.py results results623.json <new>`,
  `check630.py results results630.json <new>`,
  `check625.py results results625.json <new>`,
  `check626.py results626p.json <new>`.
* `study625.py rehearse <new>` and `dryrun <new outside the repo>` use exposed
  dates only.
* Outside Git: `_local/` (guide receipts, loader snapshots).

## Traps

* `stage_docs630.py` replaces `stage_docs574.py` while another author's
  uncommitted `NEXT_AGENT_PLAN.md` uses CRLF.
* `common630.py`, `PLAN.md` and `replay630.py` are bound by freezes; do not edit.
* EN625's older panel used NORMALIZED_LOT_20 and the pre-April-2026 sale rate.
* `cross608` needs a futures sigma above zero even with a zero noise band; it is
  part of the tested rule, so changing it would be a new rule.

## Open

* **Forward judge (EN628).** Zero observations; counts expiries after 2026-11-30
  until 2027-04-30. The owner exports TR01 within 35 days of each. The
  recording and scoring tool is not built; it needs the first export, and the
  download skill needs a new target for these dates (its own new-target steps).
* Registered EN626/EN631/EN632 need sentence S (a one-second target in the skill),
  a same-day login and sentence 2'. A pilot ran on the 11 signals with stored rows
  (owner instruction; METHOD626P.md); never rerun it.
* The price a real order gets after a signal is not established. Pilot warning:
  3-second A3 = 41 ticks on 11 signals (middle value 5), trade prints.
* Root guides and `CURRENT_STATE.md` still hold other sessions' uncommitted
  sections; this work committed only its own prefix sections.
* Independent validation: not run.
