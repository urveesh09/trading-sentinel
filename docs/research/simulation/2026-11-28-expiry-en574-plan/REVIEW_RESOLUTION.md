# Final disposition: EN574–EN583

Current proposal: **PROPOSAL-R2.md**, SHA256
`dc49caa4695d4409bdbac82a5efd6af23e07bc8d9158712c1ba57fc2f15a5fd9`.
`packet-r2.json` and `claude-review-r2.json` bind it. Read this resolution and
`CLAUDE_REVIEW_R2.md` with that proposal. R1, its proposal and packet stay
unchanged. No policy was implemented or newly priced in this planning task.

## Review that actually ran

Claude Opus 5.5, high effort, claude2 account, persistent family-verifier session
`6286b6c6-1a92-432c-8e4c-aad5d79a4a77`, run twice through the claude-delegate
relay in read-only mode (Read/Glob/Grep only). Both runs exited 0 with
`readOnlyViolation: false`, and the planner wrote nothing to the repository
while either ran. R1 reported 32 turns and R2 15. The relay cost fields
(about $11.27 and $13.11) belong to a resumed session. They are not summed or
treated as a bill. The saved blocks come from the relay results through
`save_claude_review.py`. The verifier could not run code or recompute hashes.
The planner checked hash, packet and review identity with `check_agents.py` and
`verify_handoff.py`.

| ID | R1 | Final (R2) | Next supported action |
|---|---|---|---|
| EN574 | PROCEED_PILOT | PROCEED_PILOT | Engine extension, parity witness, census, seal register, stamp gates, probe origin, boundary diagnostic |
| EN575 | PROCEED_PILOT | PROCEED_PILOT | T1 direction after EN574 and condition C2 |
| EN576 | PROCEED_PILOT | PROCEED_PILOT | T1 paid 2×2 only if EN575 T > 0; falsified under base or stress |
| EN577 | PROCEED_PILOT | PROCEED_PILOT | Every-second necessity null (gates), pullback null (labels), carry at :06 |
| EN578 | PROCEED_PILOT | PROCEED_PILOT | Only if S1's T1 gross > 0; can only refine a passing S1 |
| EN579 | PROCEED_PILOT | PROCEED_PILOT | Same gate; only the ceiling can be adopted |
| EN580 | PROCEED_PILOT | PROCEED_PILOT | Same gate; matched purchases first |
| EN581 | PROCEED_PILOT (probe origin) | PROCEED_PILOT (aligned entry) | Label-only aligned entry |
| EN582 | PROCEED_PILOT | PROCEED_PILOT | Scoring blocked until condition C1 passes |
| EN583 | **REVISE** | PROCEED_PILOT | Stays sealed until triggers (i)–(iii); one single-shot score |

No REVISE remains. Every verdict covers the stated research stage on exposed or
rule-unseen history under a one-lot trade-bar proxy. None is a profit claim,
a validator PASS or deployment permission.

## Binding conditions from R2 (part of the handoff)

The proposal is not edited after its review, so these are added requirements.
They only tighten it.

**C1 (H6, the one remaining hard defect; blocks EN582 scoring).** SENSEX has no
one-minute option bars, and D0's index stamp test is NIFTY only. Both tests are
required: (a) on the 8 SX dates with a 1s index, [s, s+60) matches the minute bar
stamped s on OHLC in at least 99.9% of minutes; (b) after the EN582 freeze and
before scoring, per calendar year over all SX dates, the change between
consecutive stored minute closes, `close(s) − close(s−60)`, correlates more with
`U(s+60) − U(s)` than with `U(s) − U(s−60)`. The reviewer offered (b) as a
fallback. The planner requires both, because the 8 native dates are all 2026 and
the 2025 bars may come from another download batch. D0 calibration of (b): 0.908
for start stamps against 0.048 for end stamps on 4,805 minutes.

**C2 (R2-M2, adopted; blocks EN575 scoring).** The T1 option-bar gate does not
test the index minute bars that carry the outcome. After the EN575 freeze and
before scoring, run test C1(b) on T1 per calendar year. Both years must favour
start stamps. It uses no forward outcome.

**C3 (R2-M1).** EN574 reproduces `boundary-check.json` on D0, and EN575 reports
the same exclusion on T1 as a secondary: cues at seconds 0–5 of the minute.
The planner has already run the D0 part (`boundary_check.py`, SHA256 of output
`e6555764a4c8249d4a25dc7fcadbf01a1f12df35df17fa494d5cd7a4328de5ab`, identical
twice):

* cues cluster mildly there: 14.1% of counter-day cues against 10% if uniform;
* without them, T rises from +0.453 (t 3.20) to +0.622 (t 3.87), and the excess
  from +4.96 to +6.00 points on 183 cues. **The direction effect is not a
  boundary-second artifact.**
* part of S1's cheap-entry gap sits there: −0.126 → −0.073 (.25s) and
  −0.247 → −0.182 (3s) rupees a unit without them.

**This exclusion is never adopted** into S1, T, any gate or S-final. It was seen
after the rule was frozen, so using it would be tuning.

**C4 (R2-P1).** C1 (the sealed cohort) can be opened at most once in total, by
one registration. If EN583 does not open, or EN575 is PULLBACK_ONLY, it stays
sealed for at most one later registration. Once any registration reads its
outcomes, it is spent.

**C5 (R2-P2, packet wording; `packet-r2.json` is left as reviewed).** EN577
`data_support` should read: (A) priced at .25s base, 3s base and .25s NBLP;
(B) at .25s base and NBLP. EN583's evidence entry "PROPOSAL.md" means
PROPOSAL-R2.md.

## What changed between R1 and R2

All R1 items are resolved in `ISSUES_R2.md` and R2 accepted them. The important
ones: the minute-stamp convention was tested (15,720/15,720 on D0) and gated
for T1; a selected S-final can no longer rescue a failed S1; the strike rule is
causal; trade-print bias is handled by a no-better-than-last-print stress in the
gates; the old probe-origin slot moved into EN574 and the reviewer's
aligned-entry idea took EN581.

After R1, the planner also found that the :01 minute grid used by R1's necessity
null pays an unusually high next-print premium (+0.170 rupees a unit against
+0.009 over every second). The null now samples every second, carry moved to
:06 and aligned entry to t_a+6. The reviewer agreed and corrected its own R1
statements on this and on the M1 mechanism.

## What this plan can and cannot do

It can test, on 52 NIFTY expiries where the rule has never been computed,
whether a failed counter-day probe is followed by day-direction movement beyond
both ordinary drift and an ordinary pullback. If so, it can test whether one lot
of the day leg pays after costs, and then confirm one frozen rule on 52 sealed
expiries once. It cannot show queue, depth or latency execution, size, a forward
edge or deployment readiness. A true effect half the 2026 size will probably fail
the sealed bar. Everything in the derivation is selected, exposed 2026 evidence.

## Sequencing for the tester

Batch I: EN574 (blocking tests, C3), then EN575 (C2 first). Batch J: EN576,
EN577, EN581. Batch K: EN578, EN579, EN580. Batch L: EN582 (C1 first). Batch M:
EN583, with C4. Fresh tester per batch of at most three families, validator per
batch, as in `VALIDATOR.md`. Carried items from earlier rounds (EN554 reserved Q
date, EN555-C unpriced reading, EN563 integration, EN570 routes) are unchanged.

Wallet ₹30,000, shared ₹10,000 all-in session allowance, one dated lot, no ₹2,500
ticket. No acquisition, export, reserved outcome, live book, runtime or setting
change, push or deployment. Production untouched.
