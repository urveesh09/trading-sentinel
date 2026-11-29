# Batch I implementation plan slice: EN574, then EN575

**Status 2026-11-29: all seven acceptance checks are done.** EN575's frozen
label is SIGN_ONLY: T +0.205, p .177, without the two largest dates -0.004,
T_pb +0.151; the transfer is not established ([TRANSFER.md](TRANSFER.md)). Before
the freeze, both calculations were made to accept a date with no afternoon U (T1
2024-07-11); D0 output is unchanged. family-validator returned PASS for both
families in one pass ([VALIDATION.md](VALIDATION.md)). Batch I is closed. The
next batch is not started.
On 2026-11-29 the owner also allowed validation: one family-validator pass
(claude-opus-5-5, medium, separate claude2 relay session) over the batch after
both families are committed. See [CHECKPOINT.md](CHECKPOINT.md) and
[INHERITANCE.md](INHERITANCE.md).

Tester: Claude family-tester role (embodied by the controlling session at the
owner's request), 2026-11-28. Base Dev HEAD 0f00576a, branch
codex/production-correction-hedge-p0. Governing documents:
`../2026-11-28-expiry-en574-plan/PROPOSAL-R2.md` (SHA256 dc49caa4...5fd9) and
its `REVIEW_RESOLUTION.md` (binding conditions C1-C5). **The owner will run
validation later, so this run does not launch family-validator.**

## Problem

104 NIFTY 2024-25 expiries have one-second option bars but only a one-minute
index. EN574 must let the shared engine read them without look-ahead through a
put-call-parity underlying and reproduce the S1 probe source exactly. EN575
then asks, with no orders, whether counter-day probe returns precede
day-direction movement on the 52 T1 dates where S1 was never computed.

## Files and contracts

* Engine (separate `engine:` commit, opt-in only): `cp_underlying.py` (parity
  tape), `bar_snapshot.mixed_snapshot` (copy-only mixed snapshot),
  `BarRules.no_better_than_last` plus the recorded decision close in
  `bar_replay.py` and `audit.py`, two `BarView` hooks, session dispatch in
  `workflow.py`, `test_cp_underlying.py`.
* This folder: CPF source and S1 policy, session builder and register, D0
  witness and prefix checks, minute-stamp gates, boundary check, probe origin,
  EN575 scorer, a separate recomputation, reports and checkpoint.

## Acceptance checks

1. Engine: old and new tests pass; quote parity and raw parity unchanged; the
   committed EN564 F/G/H trade-bar books reproduce byte for byte.
2. D0 witness: 692 breaks, 490 returns, 213 counter-day returns, with identical
   strike, side, clocks and day direction. The source is written from the
   proposal text before the planner's script is opened.
3. Changing later bars cannot change earlier U, setups, probes or D, on
   synthetic and real D0 prefixes.
4. Stamp gates: D0 index OHLC at least 99.9% of minutes; T1 option bars per
   year at least 60% within one tick and at least three times the end-stamp
   share. No T1 returns are read by them.
5. Census of T1 and SX; C1 availability counts only; every C1 mixed snapshot
   hash in the committed seal register; C1 manifests PROSPECTIVE.
6. C3 boundary diagnostic reproduced; probe origin (D0 only) reported.
7. EN575: committed freeze before any T1 outcome; at least 30 T1 dates with a
   counter-day cue; condition C2 passes in both years before scoring; T with
   the 10,000-draw circular-shift p, T without its two largest dates, T_pb and
   the predeclared secondaries; a separately written recomputation agrees.

Any witness mismatch, suffix dependence, parity change or failed stamp gate
stops the batch. **T <= 0 falsifies the premise: EN576-EN583 do not run.**

## Data boundaries

D0 may be read in full. T1 outcomes are read only after the EN575 freeze. C1:
copy-only snapshots and availability counts; no U, probes or forward moves.
SX: availability census only in this batch. Reserved NIFTY 2026-11-23 and
SENSEX 2026-11-19 and unknown-exposure dates are never opened. No download,
broker call, runtime or setting change, push or deployment. Production is not
touched. EN575 prices no trades.

## Rollout, rollback and remaining work

Dev research only. Rollback is reverting the engine commit, or leaving the new
mode unused; existing studies are not edited. After this batch the next batch,
if EN575 does not falsify the premise, is J (EN576, EN577, EN581) with a fresh
tester. Validation of this batch is pending and belongs to the owner.
