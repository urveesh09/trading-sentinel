# EN625–EN629: review resolution (governs the run)

One read-only review round by the Claude family-verifier (claude-opus-5-5, high,
claude2 account, resumed session `22877bdf-e053-48a7-a0e9-922e1b6834d3`, 92 turns,
about $8.49). Saved verbatim in [CLAUDE_REVIEW_R1.md](CLAUDE_REVIEW_R1.md)
(SHA256 `af8bacf4…08bf`) and [claude-review-r1.json](claude-review-r1.json); relay
metadata in [claude-verifier-run-r1.json](claude-verifier-run-r1.json).

**Verdicts: EN625, EN626, EN627, EN628 PROCEED_PILOT; EN629 DATA_BLOCKED.** No
profit is qualified. The owner allows one round, so there was no rebuttal exchange.

Read in this order, the earlier one winning: this file, the review (C1–C18 binding,
A1–A6 advice), then [PROPOSAL.md](PROPOSAL.md) (SHA256 `733d7128…e550e2`, left
unedited so the review hash still binds). Evidence files are also left as reviewed.

## The read-only tripwire

The relay reported `readOnlyViolation: true`. The reviewer's events show only Read
(43), Grep (44) and Glob (3) calls. The tripwire compares `git status` before and
after, and **the planner** changed four tracked files while the review ran:
`EN_LESSONS.md` (EN615–617 lessons), `EN_REGISTRY.md`, `en-registry.json` and
`en-overrides.json` (registry regenerated, EN615–629 rows pinned). The reviewer may
have read either version of those files. No review text depends on them.

## Conditions

All eighteen are **accepted and binding**. Each was checked against source where it
could change the plan.

| Condition | What was wrong | Planner check |
|---|---|---|
| C1 | "a date without a dated lot is dropped" would drop all 42; the engine's roster and seal refuse these dates | confirmed: `2026-11-27-expiry-en476/economics43.py:52` gives a SENSEX lot only from 2025-07-29 |
| C2 | G1 is EN136's failed-coverage set, so support is lower than 80 cues | accepted; power at 15 dates is about 28%, not 52% |
| C3 | the OI check read SENSEX 2025-03-18, a sealed G1 date, and called all five dates exposed | confirmed; **planning slip**: OI > 0 only, no price. The date stays in the list; the slip is reported with the result |
| C4 | "never scored" covers EN only; SN201–SN209 and EXAM-S priced SENSEX options on these dates | accepted; the result must say "partly exposed" |
| C5 | "edge > cost" equals "net > 0"; three tests at .05 | accepted: (g) and (h) at .025 each, after the primary, never pooled; family-wise about .10 |
| C6 | `null_summary` hardcodes 2025 and 2026 | confirmed: `2026-11-29-expiry-en615/score615.py:151` |
| C7 | "EN615's entry" undefined; 70% parity too loose | accepted: raw entry = 1-tick premium less one tick; parity ≥ 90% |
| C8 | fixed exits are an approximation; unfilled cues; no cap on the mark | accepted: exits from the 20-tick book, APPROXIMATE_ENTRY_ONLY, M capped at 40 |
| C9 | phase B comes after EN625's result | accepted: description only |
| C10 | EN627 rule had no index condition at i−1, no offset report, "traded" undefined | accepted |
| C11 | EN627 gate redundancy and power wording | accepted |
| C12 | EN628 fallback needed one-second rows; ±5 strikes too narrow | accepted: ±10 strikes, no one-second rows, NO_RECEIVED_QUOTES dates not scored |
| C13 | EN628 judging could CONTINUE a failed rule; weak operating characteristics | accepted |
| C14 | EN629 cannot run as written (±2 strikes, no 2019–22 lot source, no permission to re-read index and futures) | accepted: DATA_BLOCKED; ±7 strikes, about 5,400 requests |
| C15 | the freeze must contain everything before opening | accepted |
| C16 | the afternoons-positive share is activity, not the goal | accepted |
| C17 | EN626 must use the committed cue list | accepted; 11 cues marked ALREADY_READ |
| C18 | EN615–617 are not validated | accepted |

**Partly rebutted, a note only:** the review says EN582 "already used U on the same 63
SENSEX dates, so U is not new information on those dates". EN582 used U as the
underlying price for the S1 counter-day probe test. It did not measure whether U
crosses a strike before the index. EN627's premise is that timing relation, so it is
a new measurement on exposed dates, not new data. The added priors (EN16's synthetic
forward, SN synthetic-forward work, EN574/575/582) are accepted and named here.

## Corrections to the proposal text (accepted, from the review)

* Insight 2 is overstated. L2 A, L4 A, L3a B and L1 A (futures) leaned negative, but
  L1 B's index outcome is +0.039 and exposed L1 is slightly positive (A2).
* The cost range "₹40–64 / ₹76–91" leaves out SENSEX E03.2 (₹150 / ₹189) and NIFTY
  P21 (₹53 / ₹84).
* EN166:0004 on the transport dates: −₹414.83 is the **adverse** book; ordinary is
  −₹298.90; 5 trades (A1).
* Insight 6: `DOWNLOAD_GUIDE.md:300` describes the daily downloader. It does not prove
  why the 2019–22 option rows stop a day before each expiry; the cause is unknown
  until checked (A3).
* EN71's 46.4% stays unverified; the definitions differ (A4).
* Section 10 and `evidence/OUTPUTS.md` say OI was read on "five exposed dates"; four
  were exposed and SENSEX 2025-03-18 is sealed (C3).

## Effective rules after the conditions (summary; the review's wording governs)

* **EN625:** NORMALIZED_LOT_20 and EN615's fee function on every date, a new EN625-only
  loader for exactly the 42 dates, which first reproduces EN615's SENSEX CROSS cues on
  at least 20 exposed dates. PASS = edge p < .05, chosen net at M > 0, and > 0 without
  the two best dates. REJECTED (edge ≤ 0) is evidence against a useful edge, not proof.
  Null read only as the replicate share and p95. (g) then (h) at .025 each; a pass
  when the primary is REJECTED is LEAD_ONLY. The freeze holds everything, and the
  opening marker is written before the first row is read.
* **EN626:** raw entry = minute open; parity ≥ 90%; exits fixed from the 20-tick book;
  M = max(20, ceil(A3)) capped at 40; phase B is description only.
* **EN627:** add d(K − index_(i−1)) > 0, offset counts reported, volume > 0 for both
  legs; a pass only admits (h).
* **EN628:** the C13 judging text; only rules not REJECTED, FAILED or NOT_OPENED can
  CONTINUE; others are CONTROL_ONLY.
* **EN629:** DATA_BLOCKED until EN618 passes and C14's data, lot source and sentence exist.

## The owner's sentences, as amended

1. **EN625:** "I authorise opening once, for EN625 and its conditional tests (g) and
   (h) only, the SENSEX expiry-day one-minute index, front-future and option rows from
   12:00 to 15:30 of the 42 SENSEX expiries 2024-10-04 to 2025-07-22 listed in
   docs/research/simulation/2026-11-29-expiry-en625-plan/evidence/exposure625.json
   (SHA256 6730c66d04a3f528213717c5e7bd25fb9571dc8bef02c6efd8aa885939561b5b, data
   request 12), accepting that they are partly exposed; no one-second rows, no other
   date, no NIFTY row, no C1 or reserved date."
2. **EN626 phase A:** "I authorise a Breeze download through the
   breeze-history-download skill only: one-second option rows for the chosen and
   opposite contracts of the 121 EN615 SENSEX CROSS cues, from 60 seconds before to
   120 seconds after each cue, at most 260 requests, for EN626 only."
3. **EN626 phase B:** "I authorise the same one-second download for the chosen and
   opposite contracts of EN625's frozen cues, at most 200 requests, for EN626 phase B
   only."
4. **EN628:** "I register EN628: for each NIFTY and SENSEX expiry after its
   registration commit until 2027-04-30, I will export that day's TR01 recorder data
   within 35 days, and I authorise downloading that day's Breeze one-minute index,
   front-future and option rows (13:00 anchor plus or minus 10 strikes) through the
   skill, for EN628 only. No one-second rows."
5. **EN629, only if EN618 passes:** "I authorise a Breeze availability check of 5
   requests, then a download through the skill of NIFTY expiry-day one-minute option
   rows, 12:00 to 15:30, the 13:00 anchor plus or minus 7 strikes, CE and PE, on the
   180 dates of the EN617 roster, at most 5,400 requests, and re-reading those dates'
   NIFTY index and front-future minutes, for EN629 only."

## Still open

* No loader for the request-12 panel exists yet (C1); EN625 cannot run until it does.
* Not checked by planner or reviewer: SQLite counts were not rerun by the reviewer;
  bootstrap p-values; whether TR01 records both indices now; dated SENSEX lots and
  tariffs for 2024–25; Breeze one-second availability for the cue contracts.
* Nothing implemented, scored, committed, pushed or deployed by this plan.
