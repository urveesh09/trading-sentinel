# EN582 SENSEX direction stage: implementation plan slice

**Status: all seven steps are done; family-validator returned PASS
([VALIDATION.md](VALIDATION.md)).** All three gates passed. The one score is SIGN_ONLY under both readings, not SENSEX_PASS
([SENSEX.md](SENSEX.md)). Nothing further is open in the S1 line for this round
([CHECKPOINT.md](CHECKPOINT.md)).

Tester: the controlling Claude session (claude-sonnet-5-5), acting as developer
and tester at the owner's request. Started 2026-11-29 from Dev HEAD d07fdb42,
branch codex/production-correction-hedge-p0.

Governing, in order of precedence:
[gate resolution](../2026-11-29-expiry-en582-gate/REVIEW_RESOLUTION.md) (B1, B2),
[amendment A1 revision 2](../2026-11-29-expiry-en582-gate/AMENDMENT-A1-R2.md)
(SHA256 34d13fa9...36c), then the EN574 plan's REVIEW_RESOLUTION.md (C1, C3) and
PROPOSAL-R2.md sections 4.2-4.5.

## Problem

EN575 left S1's direction sign weak on 2024-25 NIFTY (SIGN_ONLY). Before any
order is priced, the same frozen cue and estimand are scored once on the 63
exposed SENSEX expiries (SX). **No order, fill, fee or money.**

## Files and contracts

New files in this folder only. EN574/EN575 scripts and the engine are imported
unchanged, so EN575's freeze keeps verifying.

* `stamp582.py`: stamp test (a).
* `score582.py`: freeze, count gate, stamp test (b), the one score, and a Day-0
  dry run of the same code.
* `recompute582.py`: second calculation from raw rows, both tie readings.
* `test_582.py`: synthetic tests.

## Sequence and acceptance checks

1. Stamp test (a), after a Day-0 code calibration. Complete minutes only, at
   least 300 for each reading, all four OHLC within 1e-9, start >= 99.9% and
   end <= 5%. Fewer than 300 or a failure blocks the score. No change to
   threshold, tolerance, dates or minutes on the same evidence (B1).
2. Day-0 dry run: T and T_pb equal EN575's Day-0 receipt; the second
   calculation matches it under both tie readings.
3. Committed freeze before any SENSEX probe is computed.
4. Count gate: at least 30 SX dates with a counter-day cue, else UNDERPOWERED.
5. Stamp test (b) for 2025 and for 2026. Both must favour start stamps.
6. One score. SENSEX_PASS needs T > 0, p <= .05, T without its two largest
   dates > 0 and T_pb > 0, under IEEE **and** under exact paise.
7. Second calculation agrees; report; result commit; family-validator; stop.

Anything other than SENSEX_PASS after scoring (or UNDERPOWERED) closes the S1
line for this round. A blocked stamp test is a data finding and closes nothing.

## Data boundaries

SX and, for code checks only, Day 0. T1 is not rescored. C1 is not opened,
copied or queried. Reserved NIFTY 2026-11-23 and SENSEX 2026-11-19 and
unknown-exposure dates are never opened. Local snapshots only: no download,
broker call, runtime or setting change, push or deployment. Production is not
touched. The G6 engine safeguard belongs before batch J and is not built here.

## Rollout, rollback and remaining work

Dev research only; rollback is reverting these commits. After this run: report
and stop. G6 and batch J start only with SENSEX_PASS and the owner's request.
