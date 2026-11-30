# EN630–EN635: review resolution (governs the run)

One read-only review round by the Claude family-verifier (claude-opus-5-5, high,
claude2 account, resumed session `22877bdf-e053-48a7-a0e9-922e1b6834d3`, 78 turns,
about $11.94, `readOnlyViolation: false`). Saved verbatim in
[CLAUDE_REVIEW_R1.md](CLAUDE_REVIEW_R1.md) and [claude-review-r1.json](claude-review-r1.json);
relay metadata in [claude-verifier-run-r1.json](claude-verifier-run-r1.json).

**Verdicts: all six PROCEED_PILOT** under C1–C14. No profit is qualified. One round,
no rebuttal. Read in this order, the earlier winning: this file, the review (C1–C14
binding, A1–A6 advice), then [PROPOSAL.md](PROPOSAL.md) (SHA256 `a0b85d2a…787813`, left
unedited so the review hash binds). Evidence files are left as reviewed.

## Conditions

All fourteen are **accepted and binding**, in the review's wording.

| Condition | What it fixes | Planner check |
|---|---|---|
| C1 | ITM vs cue contract is not equal risk; add the per-premium paired test | accepted |
| C2 | ITM events rewritten with the new strike; opposite = mirrored ITM; D from the 10 SENSEX quote days only | confirmed: 19 quote files, 10 on Thursdays (SENSEX) |
| C3 | (h), (i), (j) are candidates only if EN625's primary PASSES; α fixed in the freeze; unused α not moved | accepted |
| C4 | EN631 needs its own scorer (BarTape needs one index stream; `simulate` buys at a bar open); reproduce 20 EN615 exits first | accepted |
| C5 | Q1 is early profit taking at second width; only Q1 can feed S-E; the fidelity band never adjusts EN625 | accepted |
| C6 | EN632's screen could pass by skipping losers; add the filled-cues-only condition | accepted |
| C7 | EN633 contradicted EN623's C16: 8 minutes only, decision minutes 13:00–14:39; (j) needs EN623 PASS and a positive SENSEX lowest-tercile return | confirmed: `2026-11-29-expiry-en615-plan/CLAUDE_REVIEW_R1.md:137`. **Planner error**: the proposal's "30 minutes if both passed" reopened a reported-only horizon |
| C8 | EN634 goes in EN625's freeze; the 99-date view cannot activate anything; S-C activation is a coin flip under no effect | accepted |
| C9 | Only fully written arms register in session 3; later arms by their own freeze commits, each counting only later expiries | accepted |
| C10 | Arms that cannot reach 20 expiries and 30 pairs are INSUFFICIENT; N-A, N-B, S-F, N-F expected so | accepted (E03.2 NIFTY: 37 cues on 23 of 76 dates) |
| C11 | S-B…S-E CONTROL_ONLY unless EN625's primary PASSES; N-B and NIFTY CROSS13 CONTROL_ONLY | accepted |
| C12 | Without 2′ EN631/EN632 are NOT_OPENED; 3′ goes back to +120 s and EN626 phase B only | accepted |
| C13 | One request per contract window, no merging, ≤961 rows; if the skill has no one-second path, phase A is DATA_BLOCKED | **confirmed, and it binds now** (below) |
| C14 | EN625's new loader returns a BarTape-compatible tape; parity on ≥20 exposed dates for CROSS cues, ITM, horizon sales and a straddle pair | accepted |

Advice A1–A6 is accepted: "are not shown to reverse" replaces "do not reverse" and
"proven" in section 2 and insight 4 (the stand-in labels 101 of 229 cues as re-cross,
where EN619's class covers 149 of 186); the 3-minute exit is one of five horizons read
on exposed rows; the 30-minute NIFTY figures are differences, not edges, and E03.2
is −₹53 and P21 −₹2,359 without their two best dates; S-C activation is a coin flip;
the ₹76 and 4-of-11 figures rest on unvalidated EN615 rows. Insight 3 applies to SENSEX:
NIFTY has full index seconds on 41 exposed dates.

## Found by checking C13: the one-second downloads are blocked today

The installed skill (`~/.claude/skills/breeze-history-download`) fetches only
`1minute` and `1day` rows: every `fetch` call in `download.py`, `fetch_target.py` and
`repair_target.py` passes `"1minute"` (or `1day`), `download.py:90` formats the start
to the minute, and `targets.json` has no one-second target. Earlier one-second rows in
the history database came from study scripts, not the skill. Because every download
must go through the skill, **EN626 phase A and B, EN631 and EN632 are DATA_BLOCKED**
until the owner approves a guarded one-second target (sentence S below) or drops them.
This also affects the EN625 plan's sentences 2 and 3. Not checked: whether Breeze
returns one-second option rows for these contracts now.

**Consequence for EN625 (planner amendment, not reviewed):** if EN626 has no A3 by
EN625's freeze, EN625 uses M = 20 and reports 40 beside it, and its verdict carries
UNMEASURED_DELAY. That is the EN616 mark and the cap already in the EN625 plan's C8.

## Effective rules (summary; the review's wording governs)

* **EN630:** ITM events with strike K∓100, PROMPT lane, mirrored ITM opposite, D from
  the 10 SENSEX quote days (D = 10 below 5 days). Test (i) PASS = paired d one-sided
  p < α_i, d > 0 without the two best dates, ITM net > 0, **and** the per-premium
  paired difference > 0. Candidate only if EN625's primary PASSES; otherwise LEAD_ONLY.
* **EN631:** separate scorer, 20-cue reproduction first; E-SEC on positive-volume
  one-second closes; Q1 the only possible S-E arm; Q2 description. DATA_BLOCKED now.
* **EN632:** same cues, no entry mark either book, missed = 0, paired date t, plus
  limit minus prompt > 0 on filled cues alone. DATA_BLOCKED now.
* **EN633:** 8 minutes, 13:00–14:39, EN623's frozen terciles by hash, both legs fill
  or no straddle, combined reserve ≤ ₹10,000, 15:14 last sale; opens only if EN623
  PASSES and its SENSEX lowest-tercile return is positive; else (i) keeps .025.
* **EN634:** inside EN625's freeze; description only.
* **EN635:** session-3 commit registers S-A, S-B, S-C, N-A, N-B and EN628's NIFTY
  CROSS13 control written in full; S-D, S-E, S-F, N-F join only with their families'
  freezes. C10 INSUFFICIENT rule and C11 statuses apply.
* **α in EN625:** primary .05; (h) .025; (i) .025, or (i) and (j) .0125 each when (j)
  opens. Fixed in the freeze; unused α is not moved.

## Session order, as amended

At most three families a session.

| Session | Families | Needs |
|---|---|---|
| 3 | EN628 + EN635 registration (fully written arms only), EN627 | sentence 4′ |
| 4 | EN623, EN630 stage 1 (EN622 NOT_OPENED note if the owner agrees) | none |
| 5 | EN626 phase A, EN631, EN632 — **only if** the skill has a one-second target; else DATA_BLOCKED notes | sentences S and 2′ |
| 6 | EN625 one opening with (h), (i), (j); EN633; EN634 | sentence 1′ |
| 7 | EN626 phase B (if unblocked), EN624, final report | sentence 3′ |

## The owner's sentences, as amended

These replace the EN625 plan's sentences 1–4; its sentence 5 is withdrawn.

1′. "I authorise opening once, for EN625, its conditional tests (h), (i) and (j), and
the EN634 description only, the SENSEX expiry-day one-minute index, front-future and
option rows from 12:00 to 15:30 of the 42 SENSEX expiries 2024-10-04 to 2025-07-22
listed in docs/research/simulation/2026-11-29-expiry-en625-plan/evidence/exposure625.json
(SHA256 6730c66d04a3f528213717c5e7bd25fb9571dc8bef02c6efd8aa885939561b5b, data request
12), accepting that they are partly exposed; no one-second rows, no other date, no
NIFTY row, no C1 or reserved date."

S (new, only if the owner wants EN626, EN631 and EN632). "I authorise adding, in Dev,
a one-second option target to the breeze-history-download skill that keeps the skill's
daily cap, pause, ledger and guards, makes one request per contract window of at most
961 seconds with no merging, treats a 1,000-row reply as a truncation and refetches it
once in two halves, and passes the skill's offline tests before any real call; no other
change to the skill."

2′. "I authorise a Breeze download through the breeze-history-download skill only:
one-second option rows for the chosen and opposite contracts of the 121 EN615 SENSEX
CROSS cues, from 60 seconds before to up to 900 seconds after each cue, at most 260
requests, for EN626, EN631 and EN632 only."

3′. "I authorise the same one-second download, from 60 seconds before to up to 120
seconds after each cue, for the chosen and opposite contracts of EN625's frozen cues,
at most 200 requests, for EN626 phase B only."

4′. "I register EN628 and its EN635 arms: for each NIFTY and SENSEX expiry after their
registration commit until 2027-04-30, I will export that day's TR01 recorder data
within 35 days, and I authorise downloading that day's Breeze one-minute index,
front-future and option rows (13:00 anchor plus or minus 10 strikes) through the
skill, for EN628 and EN635 only. No one-second rows."

If 2′ is not sent, EN631 and EN632 are NOT_OPENED and EN626 uses the old sentence 2
(still blocked without S). If 1′ is not sent, the old sentence 1 governs and (i), (j)
and EN634 are NOT_OPENED for good on those dates.

## Still open

* Whether the recorder (TR01) captures both indices' chains now; only one export exists
  (Nov 16–17). Forward arms without received quotes are NO_RECEIVED_QUOTES.
* No loader for the request-12 panel yet (EN625-plan C1, this review's C14).
* Not checked by planner or reviewer: bootstrap figures, raw books, ITM quotes, dated
  SENSEX lots for 2024–25, option-selling margin.
* Nothing implemented, scored, committed, pushed or deployed by this plan.
