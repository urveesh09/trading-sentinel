# EN594-EN603 implementation plan slice

Developer and tester: the controlling Claude session (claude-sonnet-5-5), at the
owner's request. The owner waived family-validator for this round. Base Dev
`0707ef27`, branch `codex/production-correction-hedge-p0`. Governing text:
[PROPOSAL](../2026-11-29-expiry-en594-plan/PROPOSAL.md). Nothing below was
chosen after seeing a new count or price; only the published EN584-593 results
were known.

## Problem

Explain where and why the E03.2 / P21 source is silent over a whole expiry,
then test only the additional entries the proposal allows.

## Files and contracts

New files in this folder only. EN584 scripts, the shared engine, application
code and every older freeze stay unchanged. No Production write; its two pure
functions are read and executed in isolation, as EN584 did.

| File | Role |
|---|---|
| `common594.py` | admitted roster (EN584's 76 NIFTY / 63 SENSEX), isolated pure signal |
| `predicates594.py` | separate three-valued evaluation of every predicate |
| `table594.py` | one per-clock table per date, reused by every family |
| `diagnose594.py` | EN594-EN596 reports |
| `clock597.py` | EN597 |
| `entries594.py` | EN598/EN599 sources, counts, freeze and replay |
| `later594.py` | EN600-EN603 |
| `recompute594.py` | second reconstruction of fills and money from raw rows |
| `test_594.py` | synthetic tests |

## Fixed definitions

* Clocks are completed-bar end minutes. Half-open windows: 09:15-09:30
  [556,570), 09:30-12:00 [570,720), 12:00-13:00 [720,780), 13:00-14:30
  [780,870), 14:30-15:00 [870,900), 15:00-close [900,930].
* Episode: EN584 `group()`, consecutive-minute same-side cues count once.
* Validity predicates (never removed): twelve bars, consecutive, one session,
  finite positive ordered index and futures OHLC. Policy window is separate.
  Soft predicates: efficiency, extension, pullback, resumption, futures. With
  zero ten-interval travel, or zero net move, direction is NOT_EVALUABLE.
* All counts outside a source's written window are named counterfactuals.

## Conditional stages, fixed now

* **Money lane:** EN584's normalization unchanged: its `choose` picker (NIFTY
  reach 200, 8% ceiling, one dated lot, Rs 10,000 all-in), `Settings(delay,
  ttl=60)`, 35% fee-net stop, +50% target, 480 s, flat request 15:12, last
  sale 15:14, its 16 scenarios, independent daily books. The 13:00-15:00
  reference is EN584's retained books, not rescored.
* **Primary fills:** A = (0.25 s, 1 tick, +0, normal) and B = the same with
  no-better-than-decision buys. "+5" adds Rs 5 per order to each.
* **SENSEX is count-only:** EN584 priced no SENSEX control to reuse.
* **EN598 clones:** Production's pure `signal` with only the window constants
  changed (checked on the syntax tree). Morning [570,780). Late [900,904): a
  15:03 cue fills at 15:04 and completes 480 s at the 15:12 flat request.
  Each window is priced only with >= 10 actionable NIFTY episodes on >= 3
  dates at base and +Rs 5 fees, and only if it is not an exact alias.
* **EN599:** the proposal's state machine, grace 1 and grace 3 completed
  minutes. Cancel on invalid history, `direction * ER <= 0`, or a completed
  close more than one arm ATR against the arm close. The first arm wins; a new
  arm is allowed only after expiry, cancellation or consumption. An added cue
  is one the original does not emit at that clock. A grace is priced only with
  >= 10 actionable added NIFTY episodes on >= 3 dates at both fee levels.
* **Development lead:** net > 0 under both A and B.
* **EN600:** new money only with >= 10 episodes on >= 3 dates where a real
  cue (E03.2, or a supported EN598/599 added cue) is refused by the picker
  while a same-expiry ATM or ITM1 option is observed and affordable.
* **EN601:** ledger only for routes whose money stage opened. No second score.
* **EN602 opening gate:** an EN598/599 profile with net > 0 under A, B, A+5 and
  B+5, and net without its two best dates > 0 under A and B. EN598 is preferred
  over EN599. Otherwise NOT_OPENED.
* **EN603:** a real combined book only if EN602 qualifies an auxiliary;
  otherwise synthetic controller and preservation checks only.

## Acceptance checks

1. My all-pass mask equals the isolated pure signal (direction included) at
   every clock of every admitted date, and the first refusal reason matches.
2. In-window joint masks equal EN516's retained receipt on admitted dates.
3. Research-vector versus pure differences are each attributed to a named
   gate. A clone that moves only an outer window is shown to be inert.
4. EN597 uses a date only after phase-0 bars built from native seconds are
   compared with the minute tape; the comparison is reported before counts.
5. Money: committed freeze before any new price; engine audit; a second
   raw-row reconstruction of every fill, exit and cash figure.

## Data boundaries

Affirmatively exposed EN584 roster only. C1, reserved NIFTY 2026-11-23 and
SENSEX 2026-11-19, and unknown-exposure dates are not opened. Existing local
files only: no download, broker call, export, setting, migration, push or
deployment.

## Rollout, rollback, remaining work

Offline Dev research. Rollback is reverting these commits. Remaining: every
stage above; a blocked or unopened stage is not a losing result.
