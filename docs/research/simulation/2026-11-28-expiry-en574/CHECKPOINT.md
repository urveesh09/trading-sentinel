# EN574-EN583 Batch I checkpoint (state of record)

Batch I is closed as of 2026-11-29: EN574 and EN575 are tested and
**family-validator returned PASS for both** ([VALIDATION.md](VALIDATION.md)).
Resume notes: [INHERITANCE.md](INHERITANCE.md). Plan slice: [PLAN.md](PLAN.md).

## Status by family

| Family | State |
|---|---|
| EN574 | **Tested, every blocking check passes.** [BRIDGE.md](BRIDGE.md), [PROBE_ORIGIN.md](PROBE_ORIGIN.md). Infrastructure only. |
| EN575 | **Tested: SIGN_ONLY, transfer not established.** [TRANSFER.md](TRANSFER.md). T +0.205 (Day 0 +0.453), p .177, without the two largest dates -0.004, T_pb +0.151. Direction only. |
| EN576-EN583 | Not run. |

No order was priced and no money result exists. No successor.

## Commits (local only; not pushed or deployed). Base HEAD 0f00576a

| Commit | Content |
|---|---|
| 2d8af1ca | `engine:` parity underlying, copy-only mixed snapshot, no-better-than-last-print rule, recorded decision close, tests |
| 01e89bb9 | `engine:` U emitted as the double (K + CE) - PE |
| 63b2c83d | interim checkpoint: CPF source, S1 policy, session register, Day-0 witness |
| 4a73a4e2 | EN574 results |
| f98dbb9b | EN575 freeze (scorer, second calculation, Day-0 reproduction) |
| 475a817c | EN575 count gate and condition C2 |
| 3e57c6c3 | EN575 results (the commit the validator checked) |
| next after 3e57c6c3 | validator record and one corrected statement |

## Validation

One pass, 2026-11-29: claude-opus-5-5, medium effort, claude-delegate relay on
claude2, session `e12a8d17-c92c-4431-b0c9-d2783be4a1aa`. **EN574 PASS, EN575
PASS.** It changed no tracked file. It re-ran the gates and wrote its own
recalculation from sections 4.2-4.5; it did not recode the probe-origin
matching, paid population or parity-versus-cash block, and did not re-run
`score575.py count`, `c2` or `score`. The tester confirmed that HEAD, the index
and unrelated edits were unchanged and that its 8 gate outputs have the same
SHA256 as the committed receipts. It found one inaccurate statement in BRIDGE.md
about archive access, now corrected; no number changed, so no second pass.
Relay result: `validator-run/result.json` in that session's scratchpad (not
durable); its scripts are in the ignored `_local/validator/`.

Open questions it raised for the owner:

1. Keep the rounding-dependent IEEE tie reading for EN576 onward, or register
   exact paise?
2. Is the disclosed C1 copy acceptable, leaving that date in the sealed cohort?
   It found no outcome exposure in the code. That no price was viewed rests on
   the script and the tester's account.
3. Fix `sessions574.py`, and make the snapshot guard look up the sealed cohort
   itself, before any rebuild?
4. Run the money stages? T > 0 opens them, but they reuse T1 and cannot confirm
   this weak direction result.

## Verified by the tester

| Check | Result |
|---|---|
| Engine tests | 30 OK before the extension; 42 OK at 01e89bb9 and again on 2026-11-29 |
| Quote and raw parity, both engine commits and 2026-11-29 | 24 books / 256 orders; 401 chunks / 158,831 packets match |
| Retained EN564 F/G/H trade-bar books, before and after both engine commits | 3,816 books, 27,659 orders identical; digest `0560cd26eb7cc6b8...` |
| Study tests | `test_cpf.py` 22 OK; `test_estimand575.py` 9 OK |
| Snapshots | 209 hashes verify; D0, T1, SX option rows identical to EN564 sealed rows; C1 row counts only |
| Day-0 witness | 42/42 dates: 692 breaks, 490 returns, 213 counter-day; 252 later-bar checks |
| EN574 stamp gates, census, C3, probe origin | pass; 0 register mismatches on 157 dates; 60/60; 17/17 |
| EN575 Day-0 reproduction | 291 planner numbers, 0 mismatches |
| EN575 second calculation | Day 0 and T1: 0 mismatches |
| EN575 gates | 41 of 52 dates with a cue; C2 passes 2024 and 2025 |

The study checks and the second calculation were written by the same session as
the code they check.

## Matched by identifying an unstated detail

These were found by matching planner counts, not read from the text. Each was
fixed before the T1 score.

* Witness: IEEE double ties (below).
* C3 entry gap: the engine's 2 s fill window. Stamp correlation: minute starts
  13:00-15:07; C2 uses the same window.
* Planner's "native_close" excess: native cues against the parity date's null.
  Against the native null it is +3.04 points, not +3.50.
* Planner's medians on even date counts are the upper middle value; its
  pullback-gap percentiles take sorted[floor(q*(n-1))].
* Gate 1 minute count differs (15,769 here, 15,720 in planning; all 15,731
  in-session minutes are equal).

## Finding: the frozen witness depends on float rounding at exact ties

All 42 dates match only with U = (K + C) - P in doubles. In exact paise 7 first
returns come 2-52 s earlier (3 counter-day); direction and counter-day class are
unchanged. The first run is kept as `witness574-rejected-exact-paise.json`. On
T1, exact paise gives the same totals and T (+0.205, p .176), so EN575's result
does not depend on it. **Open for the owner or validator:** whether later
batches keep the rounding-dependent tie reading.

## Defect to disclose: one C1 date copied without the prospective flag

`sessions574.py` repeats a copy for two dates. One, **NIFTY-2024-01-11, is a C1
sealed date**. That repeat used the default EXPOSED label, was hashed, compared
with the sealed copy and deleted. No price passed through Python, and no U,
probe, move or outcome was built for any C1 date. The same earlier session had
also read that date's row counts, first and last clocks and EN564 manifest. The
script still names the date. It is left as run so the register receipt matches
its code; change the key to a T1 date before any rebuild. The snapshot guard
trusts the caller's exposure argument.

## Other changes after a first run

* One new test had a wrong expected value (a probe with no later price expires;
  it is not a gap drop). The code was right.
* Before the EN575 freeze, both calculations were made to accept a date with no
  U after 13:00 (T1 2024-07-11), which would have crashed the score. Day-0
  output is identical before and after.
* First drafts of the gates, census, origin and Day-0 receipts are in `_local/`.
  They differ from the accepted files by added fields or comparisons. The first
  boundary draft used the narrower stamp window.

## Data touched

* D0: read in full. No money.
* T1: census and stamp gate (U built); counts and condition C2 under the
  committed freeze; forward moves read by one score and its second calculation.
  T1 is now exposed for this direction question.
* SX: copy, availability census only; no probe or move.
* C1: copy-only snapshots and counts (see the defect above). Never opened by a
  tape.
* Not opened: reserved NIFTY 2026-11-23 and SENSEX 2026-11-19, unknown-exposure
  dates. Archive queried read-only. No download, broker call, setting change,
  push, deployment or Production access.
* `derivation_diagnostics.py` and `boundary_check.py` were not opened; an
  earlier pattern search printed five lines of the second. No subagent was
  launched for development.

## Receipts

| File | SHA256 |
|---|---|
| EN575-results.json | 0d3241f63a359840056ae4d19c0a4fcde61c4df80d7355b6cc0b2512550ad1cb |
| recompute575-t1.json | a5e26bae3f5bf500d975818c8a763043e00dd15c78511985dc0e1730fc8b7b7d |
| freeze575.json | f3f6c9d43aa53f6915b37ee9290caacc574de10dc1a777605c8f1aa8cd68574c |
| gates574.json | b099af63630c540be4d7109632dfa60fb026d59462a2f56535397e331a502719 |
| census574.json | e8650fe95343c523880cc24d24396a6a13900acbc712881800605c9710302799 |
| boundary574.json | f549dbf5130e4cd935211798898cb8468405a542e2f6b148e53f464c1f08df5d |
| origin574.json | 4b4c62aa4f905940e552183e0df8ede4c493e3d38b4a1e852a9a2e9206316ea0 |
| witness574.json | 5ccde57760ea95fcd81b3da92a99e2cdd52886d1c0d586c71a599ad1b21a2cad |
| session-register.json (C1 seal register) | 80641febf1e646e77ec8f55ff4ab172e26626a8903b4206566fe12c970c7013e |

## Next

Nothing remains in Batch I. The next batch is **not** started. The frozen rules
leave J (EN576, EN577, EN581) open because T > 0, with the weak support stated
in TRANSFER.md. It is the owner's choice and needs a fresh tester, which should
first get answers to the open questions above.

## Blockers

None.

## Earlier round, unchanged

EN554-EN563 were processed in their supported stages with result commits
(EN554 registration only, EN563 count only). Their family-validator verdicts
are still pending; see `../2026-11-28-expiry-en554/CHECKPOINT.md`.
