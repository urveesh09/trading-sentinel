# Session 2: EN618, EN619 and the EN620/EN621 write-ups

Plan slice, written before any code. Dev only, base `36723de3`, 2026-11-30.

## Owner message

The owner pasted the planner's EN625-EN629 handoff and added, in their own
words, "please develop this". Its section "(e) Message for the tester":

> Continue EN615–EN624 from docs/research/simulation/2026-11-29-expiry-en615/CHECKPOINT.md, then EN625–EN629 from docs/research/simulation/2026-11-29-expiry-en625-plan/. In that folder REVIEW_RESOLUTION.md governs, then CLAUDE_REVIEW_R1.md (C1–C18 binding), then PROPOSAL.md (unedited). Entries only, one lot, ₹30,000 wallet, one shared ₹10,000 daily allowance, no ₹1,250 or ₹2,500 limit. Freeze before each score, score once, commit each family. At most three families per session. No push, nothing live, no download except as authorised below, and only through the breeze-history-download skill.
>
> Session 2: EN618, EN619 (EN620/EN621 write-ups need no run). Session 3: EN626 phase A, EN627, EN622 (or record it NOT_OPENED if I say so). Session 4: EN625 (one opening; its freeze holds everything first), EN626 phase B, EN623. Session 5: EN624 (part B is EN628), EN628, EN629 decision, final report. Validator only if I ask.
>
> I authorise opening once, for EN625 and its conditional tests (g) and (h) only, the SENSEX expiry-day one-minute index, front-future and option rows from 12:00 to 15:30 of the 42 SENSEX expiries 2024-10-04 to 2025-07-22 listed in docs/research/simulation/2026-11-29-expiry-en625-plan/evidence/exposure625.json (SHA256 6730c66d04a3f528213717c5e7bd25fb9571dc8bef02c6efd8aa885939561b5b, data request 12), accepting that they are partly exposed; no one-second rows, no other date, no NIFTY row, no C1 or reserved date.
>
> I authorise a Breeze download through the breeze-history-download skill only: one-second option rows for the chosen and opposite contracts of the 121 EN615 SENSEX CROSS cues, from 60 seconds before to 120 seconds after each cue, at most 260 requests, for EN626 only.
>
> I authorise the same one-second download for the chosen and opposite contracts of EN625's frozen cues, at most 200 requests, for EN626 phase B only.
>
> I register EN628: for each NIFTY and SENSEX expiry after its registration commit until 2027-04-30, I will export that day's TR01 recorder data within 35 days, and I authorise downloading that day's Breeze one-minute index, front-future and option rows (13:00 anchor plus or minus 10 strikes) through the skill, for EN628 only. No one-second rows.
>
> Delete any sentence you don't want to authorise. Sentence 5 (EN629) only matters if EN618 passes; its text is in the resolution.

**This session uses none of the four sentences.** It reads no sealed date,
downloads nothing and registers nothing. The message's "Validator only if I
ask" is later than, and replaces, the tester playbook's per-batch validator.

## Governing order for this session

`../2026-11-29-expiry-en615-plan/`: REVIEW_RESOLUTION, then CLAUDE_REVIEW_R1
(C5-C9, C12; C14 for the EN621 write-up), then PROPOSAL. The EN625 plan changes
nothing in EN618/619; it only consumes their verdicts later.

## Problem

* **EN618:** does the unmodified SENSEX CROSS rule, with no price limit, pay on
  NIFTY at its own strikes? Mark 6 ticks (EN616).
* **EN619:** do cues the 13:00 three-strike grid cannot see (any listed strike,
  both directions, all of 13:00-15:00) earn their cost? Only the **added**
  trades are judged, as their own account. Marks NIFTY 6, SENSEX 20.
* **EN620, EN621:** write-ups from the committed EN617 lab receipts. No run.

## Files and contracts

Only this new folder, plus doc sections. No shared-engine, runtime, setting or
Production change.

* Cues: `cross608.events(..., ceiling=None)` unchanged, with the SENSEX settings
  (approach noise 0, two premium rises) on both indices. The lattice is a new
  function that must reproduce CROSS13 when restricted to its six contracts and
  the planner's count script when its option-availability test is removed.
* Money: the prompt-fill lane (`promptfill.score`, `money606.entry`), ₹30,000,
  shared ₹10,000 day allowance, one lot, 35% stop, +50% target, 480 s hold,
  exit 15:12, last sale 15:14, six attempts, 60 s cooldown. No ₹1,250 or ₹2,500
  test anywhere in the call path.
* Yardstick: `score615` (isolated pairs, horizons, 200-replicate null, seed 615).
* Data: the exposed rosters only (76 NIFTY, 63 SENSEX expiries). No C1,
  reserved, sealed, 2019-23 or new row.

## Acceptance checks

Before either freeze: synthetic tests; CROSS13 equal to the plan's cue list; the
two lattice parities; this money wiring reproducing the saved SENSEX CROSS
prompt-fill books exactly; raw-row cut and corruption checks for both cue
builders, with a control that does change the cues; count-only gates, including
NIFTY cues without a usable contract. After each run: a separate rebuild from
raw rows of cues, books, refusals, pairs, null and verdicts with zero
mismatches and a planted error caught.

## Order

1. Counts, parity, causal checks and the rebuild script, committed.
2. Freeze EN618 and EN619 **both** before either is scored.
3. Score EN618 once, check, commit. Then EN619 the same way.
4. EN620/EN621 write-ups, report, checkpoint. Stop (session limit).

## Rollback and remaining work

Remove the new folder and its doc sections; nothing else changes. Later
sessions: EN626 A, EN627, EN622 (3); EN625, EN626 B, EN623 (4); EN624, EN628,
EN629 decision, final report (5).
