# Independent review, round 2: Amendment A1 revision 2 (EN576–EN583)

## Identity and binding

- **Document:** `C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation/2026-11-29-expiry-en582-gate/AMENDMENT-A1-R2.md`
- **SHA256:** `34d13fa93b514be2c63b397c6d88cba0dfacdbb4c38b43c100ffa6f4d8e5936c` (owner-supplied; equals `packet-a1r2.json` `document_sha256`; not recomputed by me).
- **Base HEAD:** 5c9e247f.
- **Date:** 2026-11-29.
- **Reviewer:** Claude Code family-verifier, model claude-opus-5-5, persistent session 6286b6c6-1a92-432c-8e4c-aad5d79a4a77.
- **Mode:** Read and Glob only this round. No code was run, and no agent was launched.
- **Status of prior documents:** R1 (bound to `ac93de27…`) stays as saved. This verdict covers only the hash above.

## Read this round

- AMENDMENT-A1-R2.md, ISSUES_A1.md, packet-a1r2.json, gate_power_r2.py and gate-power-r2.json, in full.
- From R1, relied on again: the code and receipts listed in CLAUDE_REVIEW_R1.md.

## R1 items reconsidered

| ID | Status | Check |
|---|---|---|
| H1 | Resolved, with conditions B1 and B2 | See below |
| H2 | Resolved | G2 and the packet both require SENSEX_PASS plus a scored, supported, unfalsified EN576, with its own freeze |
| M1 | Resolved | Table equals gate-power-r2.json |
| M2 | Resolved | 2026-only row added; G3.2 disclosure unconditional |
| M2 preference | Declined, accepted | See below |
| M3 | Resolved | Claim removed; section 1 says recent-regime screen, not a C1 predictor |
| M4 | Resolved | IEEE primary; exact-paise S1 .25 s T1 net must be > 0, base and NBLP, for trigger (ii) |
| M5 | Resolved | Guard in `allow_session` and evidence.py, all paths tested, before batch J |
| M6 | Resolved | New registration required; dates cannot be treated as untouched |
| Section 1 and clerical | Resolved | Reworded; C5 packet text fixed; EN583 no longer cites PROPOSAL.md |

### H1: stamp test (a)

- **The count is plausible.**
  - Three dense dates give 540 minutes with 501 complete. Two of them hold 10,768 and 10,771 native rows of 10,800, so they miss about 30 seconds each, which fits roughly 13 incomplete minutes per date.
  - Five sparse dates hold 9,508–9,740 rows, about six missing seconds a minute, which fits 1–4 complete minutes each. 501 + 9 = 510.
  - I did not repeat the planner's count.
- **Attainability.** The 300 floor leaves room below 510. 99.9% of 510 allows no mismatch. D0 had 15,731 of 15,731 in-session minutes equal, including minutes with a missing second, so this is attainable if the convention holds. The end reading matched 0.36% on D0, so 5% separates the readings clearly.
- **Coverage limit.** 501 of the 510 are on three late-2026 dates, so (a) says little about 2025. Test (b), per year on all SX dates, carries 2025. That is why R2 required both.
- **Redefinition is disclosed.** It relaxes R2's unspecified denominator, reads no S1 outcome, and is stated as a redefinition.
- **Blocked, not closed.** No pricing path opens: J, K, L money and M all need SENSEX_PASS, and nothing is priced while blocked. The line stays NOT_OPENED.
- **Residual gap.** "Returns it to the planner" does not limit what the planner may do after a *failed* test. A rewritten threshold could let a wrong clock be scored.

**My errors:** I proposed 99.9% on all minutes in plan R2 without checking SENSEX coverage, so that fault is mine as well as the planner's. My R1 repair left the equality tolerance and the end-reading floor unstated.

### M1 and M2

- The script resamples as described, and the rescaling by √(41/n) is correct.
- The 2026-only case uses 37 of 57 dates, and the order of dates does not matter for an iid resample.
- Checked against the JSON: 37/31, 28/25, 43/34, 33/29, 96/75, 88/64, 66/47, joint .101/.078 and .0004/.0051, and the 2025 figures .502/.492, .872/.741.
- **Small residual:** `passes` applies the without-two condition to the C1 column too, but EN583 (a) has no such condition. The C1 odds are therefore slightly low, mostly for the T1 spread. My R1 figures there (28/26, 88/63) did not include it.
- **2025 requirement not adopted: accepted.** It would cut a 2026-only pass about in half but would also block a persistent half-size effect 13–26% of the time. With the unconditional disclosure and owner approval, I withdraw the preference.

## Hard defects

None remain.

## Binding conditions (tightening, no re-review needed)

- **B1 (EN582).** A *failed* stamp test (a) or (b) may not be rescued by changing its threshold, tolerance, dates or minutes on the same evidence. Scoring stays blocked unless a separate reviewed document supplies different clock evidence, before any SENSEX score. STAMP_UNAVAILABLE may be answered by a predeclared alternative test under the same review.
- **B2 (EN582).** Equality in (a) uses the `gates574.py` tolerance of 1e-9 on all four values, as on D0. The end reading also needs at least 300 complete minutes; otherwise it is STAMP_UNAVAILABLE.

## Preferences

- **P1:** G6 should key the list by (underlying, date) and say that earlier frozen studies (EN564 and EN575 freezes hash the engine files) are reproduced only at their own commits, because the engine files will have changed.
- **P2:** note under the table that the C1 column applies the without-two condition.
- **P3:** add EN467 to EN582's `nearest_prior` in the packet. Section 1 cites it.

## Contradictions with R2 or the resolution

- None that loosens a gate.
- R2's C1 says a failed test blocks EN582 scoring, and A1-R2 keeps that.
- R2 ran EN577 and EN581 whenever EN576 was supported; G7 also closes them if EN576 is falsified. That is tighter and stated.
- R2's batch L gate is superseded by G2 and stated.
- C4 is unchanged.

## Per-family disposition (this hash)

| Family | Verdict | Supported stage |
|---|---|---|
| EN576 | PROCEED_PILOT | T1 paid 2×2 only after SENSEX_PASS and G6 |
| EN577 | PROCEED_PILOT | After EN576 is supported and not falsified; (A) gates, (B) labels |
| EN578 | PROCEED_PILOT | Same, plus S1 gross > 0; refines a passing S1 only |
| EN579 | PROCEED_PILOT | Same; only the ceiling is adoptable |
| EN580 | PROCEED_PILOT | Same; matched purchases first |
| EN581 | PROCEED_PILOT | After EN576 is supported and not falsified; label only |
| EN582 | PROCEED_PILOT | Direction stage next, alone, with B1 and B2; money only after a supported, unfalsified EN576 |
| EN583 | PROCEED_PILOT | Sealed until SENSEX_PASS, all triggers, G3, G4, G6 and owner approval |

## Whole-plan checks

- Shared ₹30,000 wallet and ₹10,000 session risk, no ticket cap, no new sizing or exits.
- The next run is one direction score with no order, no null replay and no sealed day.
- A real but weak effect probably fails this gate, and a pass could be a 2026-only effect. Both are stated.
- Proceed is research and pilot scope only. It is not a successor, a profit claim or deployment authorization.

## Not checked

- Hash recomputation, any rerun, and the packet validity checks.
- The planner's complete-minute count and SENSEX second-gap pattern.
- Any SENSEX option or index price, and the SENSEX cue-date count.
- C1 contents.
- EN467's report and the older SENSEX studies at source.
- The G6 code, which is not yet written.

This is the final focused exchange.
