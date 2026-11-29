# Independent review: Amendment A1 to EN574–EN583

## Identity and binding

- **Document:** `C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation/2026-11-29-expiry-en582-gate/AMENDMENT-A1.md`
- **SHA256:** `ac93de27f53bb6b4ae92c3cbb15c1254d4fef3767dc5916a822bd962451a8977` (owner-supplied; equals `packet.json` `document_sha256`; not recomputed by me).
- **Base HEAD:** 5c9e247fa86f4be09f4a64ef6d4c9c34c5737376.
- **Date:** 2026-11-29.
- **Reviewer:** Claude Code family-verifier, model claude-opus-5-5, persistent session 6286b6c6-1a92-432c-8e4c-aad5d79a4a77.
- **Mode:** Read, Glob and Grep only. No code was run, and no agent was launched.
- **Scope:** EN576–EN583 under the amended gates. R1 and R2 stay as saved. A verdict here covers only this hash.

## Artifacts read

- **In full:** AMENDMENT-A1.md, packet.json, gate_power.py, gate-power.json, TRANSFER.md, VALIDATION.md, CHECKPOINT.md, BRIDGE.md, REVIEW_RESOLUTION.md, PROPOSAL-R2.md.
- **Code in full:** sessions574.py, bar_snapshot.py, cp_underlying.py, cpf.py, estimand.py, score575.py, gates574.py, census574.py, EN564 study.py.
- **Parts:** derivation_diagnostics.py lines 315–394 and the `minute_convention` match lines; cohort-register.json cohort lists, summaries and native-second counts; census574.json shares; the placebo fields of d0-575.json and EN575-results.json; gates574.json gate 1; EN564 coverage.json SENSEX entries; registry rows found by search.

## Hard defects

### H1. SENSEX stamp test (a) is probably unattainable, and its failure closes the S1 line (EN582)

- **Evidence, afternoon index seconds out of 7,200:**
  - 2026-08-20, 08-27, 09-03, 09-10 and 09-17: 6,337, 6,465, 6,444, 6,481 and 6,397 (about 88–90%);
  - 2026-09-24, 10-01 and 10-08: 7,184, 7,183 and 7,180;
  - the D0 NIFTY dates have 7,196–7,200.
- **Evidence, minutes:** five sparse dates hold 9,508–9,740 native spot rows in the session copies, and two of the dense ones hold 10,768 and 10,771. That suggests about 180 minutes per date, or about 1,440 in all. At 99.9% only one mismatch is allowed.
- **Why it matters:**
  - the tester's `index_gate` accepts a minute with any seconds present;
  - the planner's version required 55 bars, and the R2 resolution states no rule;
  - one missing second can hide a minute's open, high, low or close;
  - G2 treats a failed stamp test like a failed gate, so EN576–EN583 would close because of gaps.
- **My error:** I proposed 99.9% in R2 and did not check SENSEX second coverage.
- **Uncertainty:** I have not measured the mismatches. If the feed omits only unchanged seconds, the test could still pass.
- **Exact repair:** "Test (a) uses only minutes whose 60 one-second starts are all present, pooled over the 8 dates. At least 300 such minutes are required. Pass: all four OHLC values equal in at least 99.9% under [s, s+60), and at most 5% under [s−60, s). Incomplete minutes are reported, not gated. Fewer than 300 is STAMP_UNAVAILABLE: the score stays blocked and the planner is consulted. It is not a failed gate and does not close the line. The complete-minute count may be taken before any price comparison."

### H2. EN582's money stage can run before EN576 (EN582)

- **Evidence:** G2 says it "may then run under its R2 conditions", and L's R2 gate is EN575 T > 0. G7 acts only after EN576 has failed. The packet says "deferred until after SENSEX_PASS and the EN576 rules".
- **Exact repair:** "EN582's money stage opens only after SENSEX_PASS **and** after EN576 is scored, supported and not falsified. It keeps its R2 conditions and gets its own freeze."

## Medium findings

### M1. The power table misses the registered placebo

- **Evidence, 95th percentile of the observed placebo against the t critical value:** D0 .289 against about .237 (n=41); T1 .367 against about .425. D0's placebo mean is +.012.
- **My hand normal approximation**, rescaling the observed placebo by √n and keeping the table's true-effect spread:

| True effect | SX, n=57 (D0 / T1 shape): A1 | SX: mine | C1, n=41: A1 | C1: mine |
|---|---|---|---|---|
| none | 5% / 5% | 2% / 7% | 5% / 5% | 2% / 7% |
| .205 | 52% / 25% | 37% / 31% | 42% / 21% | 28% / 26% |
| .227 | 59% / 28% | 44% / 35% | 48% / 24% | 33% / 29% |
| .453 | 99% / 69% | 96% / 74% | 94% / 58% | 88% / 63% |

- **Consequence:** the joint pass at .205 is about 8–10%, not 5–22%. The joint null is about 0.04–0.55%, not exactly 0.25%. These are planning numbers and no gate changes.
- **Repair:** add these columns, or rerun the script with each shape's observed placebo spread.

### M2. Section 3 omits a 2026-only effect

- **Evidence:** a Day-0-size effect on about 37 of 57 cue dates and none on the rest gives a mean near +.29. With my placebo approximation it passes about 66% (D0 shape) or 47% (T1 shape). Section 3's null rows do not cover this case.
- **G3 consequence:** with about 20 cue dates in 2025 and no true 2025 effect, 2025 T > 0 about half the time. The "2025 T <= 0" notice would then stay silent half the time.
- **Repair:**
  - add a 2026-only row to section 3;
  - make the G3.2 disclosure unconditional: 2025 and 2026 T, dates, t and without-two, and the sentence that a positive 2025 T is not evidence of 2025 support at that sample size;
  - keep the owner's choice.
- **Preference:** also require 2025 SX T > 0 for EN583. It is a tightening chosen before any SENSEX outcome.

### M3. SENSEX and C1 cover different regimes

- **Evidence:** SX has 58 of 63 dates after 2025-09-01. C1 has 9 of 52 there and 22 before 2024-11-20, the only T1 period with a clearly positive T.
- **Consequence:** "an effect too weak for this test had a smaller chance still on C1" holds only if both cohorts share one effect and spread. The gate is a forward-relevance screen, not a C1 predictor.
- **Repair:** say so in section 3.

### M4. G4 leaves money arithmetic unspecified

- **Finding:** "report both for S1" does not say which reading drives the EN576 falsification, EN577 emissions, the EN583 triggers or S-final. G4 requires both readings only for C1 direction.
- **Repair:** "IEEE is primary for every money result and gate. Exact paise is also computed for S1. If S1's .25 s T1 net, base or NBLP, is not > 0 under exact paise, trigger (ii) fails."

### M5. G6 is too late and too narrow

- **Evidence:**
  - `snapshot()` hard-codes `exposure="EXPOSED"` (bar_snapshot.py:22);
  - `mixed_snapshot` trusts the caller's label;
  - `allow_session` is used by both, by `BarTape` and by `ParityBarTape`;
  - evidence.py:154 is a separate check;
  - EN564's sealed copy of C1 date NIFTY-2024-01-11 is itself labelled EXPOSED.
- **Repair:** check the committed C1 list inside `allow_session` and in the evidence.py tape, so the caller's label cannot matter. It must cover `snapshot`, `mixed_snapshot`, `BarTape`, `ParityBarTape` and `Tape`, and the EN564 copies. Land it before batch J. Validators keep grepping for direct SQLite reads, which no loader guard can stop.
- **Agreed:** the SENSEX direction run does not need it, because those snapshots exist.

### M6. Reopening after a failed gate

- **Finding:** "closes for this round" does not say a later round must carry the failure.
- **Repair:** "Any later S1 pricing needs a new registration. It states the SENSEX and T1 results and cannot treat those dates as untouched."

## Section 1 and code claims

- **S1 never computed on SENSEX: supported.** The census imports no probe code, and EN564 left no SENSEX book files although NIFTY files exist. The 480 s move at study.py:273–276 is inside `book()`, which only `execute()` calls for supported cases. H's alias receipt stores event fields for three SENSEX dates, but no forward move.
- **Calendar-exposed is heavier than stated.** Older rounds priced E03/EN55, EN126 and similar rules on these same 63 dates. I found no S1-like rule, but a search is not proof. EN467 is a further SENSEX continuation/reversal prior; it is worth citing.
- **No shared calendar day: confirmed by inspection** of all SX, D0, T1 and C1 dates and the two unused 2026 dates. The script's check skips `never_open`, but no SX date is in it.
- **Coverage: confirmed.** Median 99.8% against 90.0%, and 57 of 63 against 36 of 52 dates at least 80%.
- **22 / 41 date split and 2025-09-01 periods (5 / 58): confirmed.**

## Other answers

- **gate_power.py:** it does what its docstring says. The critical value 1.674 is fixed for n=41, 45 and 57; the effect is trivial. The T1 split is arithmetically consistent with TRANSFER.md.
- **Without-two claim: correct, and provable.** If the remaining n−2 values sum to zero or less, then t ≤ √(2(n−1)/(n−2)), about 1.43. A t of 1.674 therefore implies a positive trimmed sum. The T1 shape's placebo critical value corresponds to t of about 1.44, so keeping the condition is right.
- **Gate strictness:** sound. The bar equals EN575's and C1's. A weaker sign-only gate would pass about half the time under no effect. The real cost is that a weak true effect is often closed, and A1 says so.
- **Pooling, periods and label:** no rescue found. SENSEX_PASS does not repair EN575's SIGN_ONLY.
- **R2 interactions:** PULLBACK_ONLY and SIGN_ONLY close the gate. EN576/EN577 support and falsification stay as in R2 or tighter. K and L add conditions. G3.1 closes the concentration gap for triggers (ii) and (iii). C4 is untouched.
- **G4:** the defect is real. `derivation_diagnostics.py:339` computes `strike + a - b` in floats, and `cpf.py` documents the two readings. I missed it in R1 and R2. Keeping IEEE as the witness and requiring both readings at the gate is right.
- **G5:** the code matches. `sessions574.py:113–118` copies, hashes, compares and deletes the file. The file is hashed as bytes, but no price is decoded and the row counts are discarded by that caller. Keeping the date, with disclosure and a 51-date companion, is acceptable. The 52-date result stays primary.
- **Run order:** EN582 now precedes J. Its R2 condition was already met, so nothing opens on a weaker condition, but section 1 should say "no condition is weakened" rather than "none opens a stage earlier".
- **Clerical, in packet.json:** EN577 still says "priced at both delays", and EN583 still lists PROPOSAL.md, despite R2 condition C5.

## Per-family disposition (this hash)

| Family | Verdict | Supported stage |
|---|---|---|
| EN576 | PROCEED_PILOT | T1 paid 2×2, only after SENSEX_PASS; fix M4 first |
| EN577 | PROCEED_PILOT | After EN576 is supported and not falsified; M4 |
| EN578 | PROCEED_PILOT | Same, plus S1 gross > 0; refines only |
| EN579 | PROCEED_PILOT | Same; only the ceiling is adoptable |
| EN580 | PROCEED_PILOT | Same; matched purchases first |
| EN581 | PROCEED_PILOT | After EN576 is supported; label only |
| EN582 | **REVISE** | Right next test; repair H1 and H2 before freeze |
| EN583 | PROCEED_PILOT | Sealed until all triggers, SENSEX_PASS, G3, G6 (M5) and owner approval |

## Whole-plan checks

- Shared ₹30,000 wallet, ₹10,000 session risk, no ticket cap, and no new sizing or exits.
- T1 and SX are never pooled or treated as one sample.
- The direction run costs one score, with no order and no null replay.
- A proceed verdict is research scope only. It is not a successor, a profit claim or deployment approval.

## Rebuttals

This is round 1 for A1. H1 and H2 are one-paragraph repairs. If a revised document adopts them, I expect EN582 to be PROCEED_PILOT, subject to its own hash.

## Not checked

- Hashes, reruns, test suites and the 22 and 9 study tests.
- Any SENSEX option or index price.
- The actual SENSEX 1 s gap pattern and whether missing seconds are unchanged seconds.
- Placebo percentiles on SENSEX; my power figures are hand approximations.
- C1 data, and whether any price was viewed on 2024-01-11 beyond the code's account.
- EN467's own source, and every earlier SENSEX study line by line.
- recompute575.py and the remaining test files.
