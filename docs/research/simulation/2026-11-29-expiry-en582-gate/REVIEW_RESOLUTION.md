# Final disposition: Amendment A1, EN576–EN583

Governing amendment: **AMENDMENT-A1-R2.md**, SHA256
`34d13fa93b514be2c63b397c6d88cba0dfacdbb4c38b43c100ffa6f4d8e5936c`, with the
conditions below. `packet-a1r2.json` and `claude-review-r2.json` bind it.
`AMENDMENT-A1.md`, its packet and its review stay unchanged. The EN574 plan's
PROPOSAL-R2.md and REVIEW_RESOLUTION.md still govern everything not changed.
No policy was implemented, no order priced and no SENSEX probe or forward move
computed.

## Review that actually ran

Claude Opus 5.5, high effort, claude2 account, persistent family-verifier session
`6286b6c6-1a92-432c-8e4c-aad5d79a4a77`, two runs through the claude-delegate
relay in read-only mode. Both completed with `readOnlyViolation: false`, and the
planner wrote nothing to the repository while either ran. R1 reported 58 turns
and R2 7. The relay cost fields belong to a resumed session and are not summed
or treated as a bill. The saved blocks come from the relay results through
`save_claude_review.py`. The verifier could not run code or recompute hashes.
The planner checked packet and review identity with `check_agents.py`.

| ID | R1 | Final (R2) | Next supported action |
|---|---|---|---|
| EN576 | PROCEED_PILOT | PROCEED_PILOT | Only after SENSEX_PASS and the G6 safeguard |
| EN577 | PROCEED_PILOT | PROCEED_PILOT | After a supported, unfalsified EN576 |
| EN578 | PROCEED_PILOT | PROCEED_PILOT | Same, plus S1 gross > 0 |
| EN579 | PROCEED_PILOT | PROCEED_PILOT | Same |
| EN580 | PROCEED_PILOT | PROCEED_PILOT | Same |
| EN581 | PROCEED_PILOT | PROCEED_PILOT | After a supported, unfalsified EN576; label only |
| EN582 | **REVISE** | PROCEED_PILOT | **Next run:** direction stage alone, with B1 and B2 |
| EN583 | PROCEED_PILOT | PROCEED_PILOT | Sealed until SENSEX_PASS, all triggers, G3, G4, G6 and owner approval |

No REVISE and no hard defect remain. Each verdict covers the stated research
stage only. None is a profit claim, a validator PASS or deployment permission.

## Binding conditions from R2 (adopted as written; they only tighten)

**B1 (EN582).** A *failed* stamp test (a) or (b) may not be rescued by changing
its threshold, tolerance, dates or minutes on the same evidence. Scoring stays
blocked unless a separate reviewed document supplies different clock evidence,
before any SENSEX score. STAMP_UNAVAILABLE may be answered by a predeclared
alternative test under the same review.

**B2 (EN582).** Equality in test (a) uses the `gates574.py` tolerance of 1e-9 on
all four values, as on D0. The end reading also needs at least 300 complete
minutes; otherwise it is STAMP_UNAVAILABLE.

The planner's timestamps-only check after R2 finds 510 comparable complete
minutes for the start reading and 510 for the end reading, so both floors are
attainable. No price column was read.

## Reviewer preferences

* **P1, adopted as a requirement.** The G6 sealed list is keyed by (underlying,
  date). Earlier frozen studies whose freezes hash engine files (EN564, EN575)
  are then reproduced at their own commits, because those files will change.
* **P2, correction to section 3.** The C1 column applies the without-two
  condition, which EN583 criterion (a) does not have. The C1 odds, and so the
  joint figures, are therefore slightly low, mostly for the T1 spread.
* **P3.** `packet-a1r2.json` is left as reviewed. EN582's nearest priors include
  EN467, as section 1 states.

## Answers to the four open questions in the Batch I checkpoint

1. **Price trades next?** No. EN582's SENSEX direction stage runs next. Nothing
   is priced without SENSEX_PASS (G1, G2).
2. **Exact ties?** The frozen IEEE reading stays primary. The SENSEX gate must
   pass under both readings; money has its own exact-paise check; new
   registrations use integer paise (G4).
3. **The copied sealed date?** It stays in C1, disclosed, with a 51-date result
   shown beside the 52-date primary (G5).
4. **Fix the safeguard?** Yes, in the engine, before batch J (G6, P1).

## Sequencing for the tester

**Next run, EN582 direction stage only:** stamp test (a) as redefined in G1 with
B1 and B2 → scorer and separately written recomputation → committed freeze →
count gate (at least 30 dates with a counter-day cue) → stamp test (b), per year
→ score once → recomputation → report → family-validator → stop. G1 replaces the
denominator of the EN574 resolution's C1(a); C1(b) is unchanged. No order is
priced.

* **SENSEX_PASS:** G6 engine commit, then batch J (EN576, EN577, EN581). K needs
  its R2 gate. EN582's money stage needs a supported, unfalsified EN576. EN583
  needs every trigger and the owner's explicit approval.
* **Scored without SENSEX_PASS, or UNDERPOWERED:** the S1 line closes for this
  round and C1 stays sealed.
* **Blocked stamp test:** nothing is scored or priced; return to the planner
  under B1.
