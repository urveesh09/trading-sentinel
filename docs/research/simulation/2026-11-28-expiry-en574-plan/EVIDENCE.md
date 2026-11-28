# Planning evidence for EN574–EN583, 2026-11-28

Bounded planning work by the Claude family-planner. It is not a result
validation, a score of any new policy, or an independent review.

## Rules and prior work read

* `.claude/agents/family-planner.md` and `family-verifier.md`;
  `docs/agents/family-research/` CLAUDE_VERIFIER, WORKFLOW, PROPOSAL_TEMPLATE,
  PACKETS, REVIEW_RUBRIC, REVIEW_TEMPLATE, EN_LESSONS, CURRENT_STATE (top),
  INHERITANCE, TESTING_PLAYBOOK; the sentinel-trading-simulation SKILL.md.
  Planner commits 4e3552be and 12922aa4 were inspected for delivery form.
  Registry searches used mechanism words.
* Root guide prefixes (SYSTEM_GUIDE, NEXT_AGENT_PLAN, HANDOVER_CHECKLIST,
  SYSTEM_CODE_ATLAS). The atlas covers runtime modules only, and none changed.
* EN564 delivery: REPORT, CHECKPOINT, CARRY_VALIDATION and all family notes;
  `retest.py`, `study.py`, `summarize.py`, `census.py`, `roster.py`,
  `price_events.py`. EN564 plan: PROPOSAL-R2, REVIEW_RESOLUTION, EVIDENCE and
  both saved Claude reviews.
* Shared engine: README, `bar_replay.py`, `bars.py`, `engine.py`
  (Settings/Intent).
* Priors opened at source: `python-engine/expiry_e02.py` (signal, variants,
  contract chooser), the E032 put report and round-8 PLAN/README
  (`ALIGN_DAY`), ANATOMY3 EN23/EN15, ANATOMY4 EN30, LESSONS23 EN244, the EN31,
  EN45 and EN75 definitions, SN427 pricing code, EN480 and `native43.py`.
  EN13, EN32, EN385, EN446–460, EN557 and EN562 were taken from registry lines
  and not re-opened.
* Acquisition: `expiry-download/scripts/paired_seconds.py` and its notes for
  the strike rule `round(09:15 minute open / step)`. `breeze.env` was not
  opened. No download or provider call was made.

## Data touched

The Breeze archive was opened `mode=ro` with `query_only`.

* **All 211 exposed sessions:** option series identity (strike, side), row
  counts and first/last clocks; minute and second index row counts.
* **All 211, strike check only:** the 09:15 minute index open. The register
  stores only whether the strike is within half a step.
* **D0 only (42 NIFTY 2026):** sealed EN564 session snapshots (index and option
  1s bars), the committed local ledgers of EN565–573 (126 files verified
  against the committed manifests), minute index and nearest-future minute
  OHLC.
* **Not read:** any 2024, 2025 or SENSEX price series for any probe, outcome or
  money statistic; reserved NIFTY Nov 23 / SENSEX Nov 19; unknown-exposure
  dates.

Disclosure: EN564 earlier sealed local copies of the 2024–2025 sessions. Its
loader read their rows into memory and raised before computing anything.

## Reproduction

From the Dev root with `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe`
(Python 3.11.9, NumPy 1.26.4):

```text
python -B -W error::RuntimeWarning docs/research/simulation/2026-11-28-expiry-en574-plan/derivation_diagnostics.py
python -B docs/research/simulation/2026-11-28-expiry-en574-plan/cohorts.py
python -B -W error::RuntimeWarning -m unittest docs.research.simulation.expiry_replay.test_engine docs.research.simulation.expiry_replay.test_bars
```

* The trailing-move matched control was added after the first draft, to attack
  the pullback explanation. The derivation script was then rerun twice with
  identical outputs. `derivation-results.json` SHA256
  `64fcfac81210add1c5dc7b30b5588308c37b734be3fa68ae164878cb224ef5ab`;
  `derivation-episodes.json` SHA256
  `079d5c3fd580e8d4576f225f0eeea45fc5cbb99db5473f873f91bdc8582b2215`.
  It needs the ignored local EN564 evidence (`_local/sessions`,
  `_local/books-*`) and the archive.
* `cohort-register.json` SHA256
  `7d6f840fc11999c716df1e285fc65a583c5c5301e67a48e7d503e2ac1ee2e7d6`.
* The 30 existing shared-engine tests passed. Engine and EN564 files are
  unchanged.

## After review R1 (revision 2)

The script gained these sections: the causal strike rule (`multi_strike_choice`),
the decile pullback control and percentile and offset distributions, the
index-minute stamp test (E), the option-bar stamp calibration (E, D0 only), the
entry-print gaps by arm (F, D0 entry prints only, no P&L) and the NBLP-penalty
money bootstrap. A later pass added entry gaps by second of the minute, which
exposed the :01 minute-boundary effect. Run twice, both outputs were identical:
`derivation-results.json` SHA256
`a806dbd34e4dd5f93b14781f212a6b6f3436731c2866f28cc44ba4c542ff3ce3`;
`derivation-episodes.json` is unchanged (`079d5c3f…`). `cohorts.py` now also
records whether both chosen legs printed positive volume by 09:15:59 (a count
only). `cohort-register.json` SHA256 is
`788eb8d9a3e8c93b2561dd7ccd4585b6cbdfb84984b7945118d24b5347a1bfc2`. A
metadata count found that the archive holds one-minute option bars at the stored
strike on all 104 T1/C1 dates, and on no SX date. No T1, C1 or SX price series
was used; the only price read there remains the 09:15 index open for the strike
check. EN89, EN249 and EN283 were opened at source: the EN89 anatomy, lessons
and definition; the EN249 row of the 2026-11-24 EN246 lessons; and the EN283
definition with the 2026-11-24 EN279 lessons.

## Looks not reproduced by the script

Scratch exploration also viewed: the all-cue index share by 30-minute bucket and
month (the return family was at or below 50% in every month); 30s and 60s
horizons (at the break clock, 30s was 50.8%); up versus down breaks (similar:
41.8% and 45.5% continuation at 480s); a 1s-outcome version of the parity result
(480s excess +5.50, t 4.02); the premium-bucket and exit-reason splits of the
committed money. None is used as a claim, a gate or a rule choice beyond what
§3 of the proposal states. They add to the multiplicity of the day split.

## Limits

* Everything in §1.3, §1.4 and §3 of the proposal is in-sample on exposed data
  and selected after viewing. Several correlated variants and horizons were seen.
* The E03.2 overlap uses archive minute OHLC. The live book samples 10s quotes.
* Fidelity of U was measured on D0 only. T1/SX fidelity cannot be checked
  against 1s index data that does not exist; EN574 reports coverage there.
* Fundability uses the declared fee proxy and trade closes, not quotes.
* The money bootstrap uses the native-rule EN565 opposite subset as a proxy.
* Web sources are abstracts and secondary summaries, not exchange circulars.
  Dated lots come from the roster's circular-backed basis.
* No second agent has reproduced these numbers. The family-verifier review is
  read-only and cannot run them.
