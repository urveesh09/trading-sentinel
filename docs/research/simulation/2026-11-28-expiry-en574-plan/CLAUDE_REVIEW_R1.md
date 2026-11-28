# Independent family review: EN574–EN583

**Proposal:** `C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation/2026-11-28-expiry-en574-plan/PROPOSAL.md`

**SHA256:** `3d012d8baa51b5b2e7992f8791674ee4a3eb8fbda9a301dba7a03804cb448bfa`
- This is the value the owner supplied, and it matches `packet.json` `document_sha256`.
- I did not recompute it, because I have no shell.

**Base HEAD:** f956ea8a (codex/production-correction-hedge-p0). **Review date:** 2026-11-28.

**Reviewer:** Claude Code family-verifier, model claude-opus-5-5. Same persistent session (6286b6c6-1a92-432c-8e4c-aad5d79a4a77) on the claude2 account. Read, Glob and Grep only. Continuity with my earlier reviews is a convenience, not evidence.

**How the review was done.** I launched no other agent and executed no code. Every number below was checked by reading committed JSON and the code that produced it. Nothing was recomputed.

## Scope and evidence

**Read in full**
- `PROPOSAL.md` (635 lines), `EVIDENCE.md` and `cohorts.py`.
- `derivation_diagnostics.py`:
  - lines 1–99 and 100–674 (sections A–D);
  - `probes`, `minute_forward`, the placebo, `trailing_matched`, fundability, `money_bootstrap` and `e032_overlap`.

**Read in part**
- `derivation-results.json`:
  - section B, the native episodes and the against/with-day split;
  - section C, the committed money split;
  - section D: fidelity, fundability, the native and parity classes, the paid population, the primary estimand, the placebo, trailing-move matching at lag 120 s and 300 s, power, the money bootstrap and the E03.2 overlap.
- `cohort-register.json`: the summary block only.
- `packet.json`: hash, budget and family IDs.
- Shared engine at the current HEAD:
  - `bar_replay.py` lines 41–205: `FilledBarPosition`, `marked_sale`, `simulate` with `entry_deadline`, `matched_bar_purchase` and `_exit` with `filled_exit_policy`;
  - `bars.py` lines 86–125 (`read_rows`) and the index and spot checks.
- `paired_seconds.py`, by grep:
  - the strike is `round(09:15 minute open / step)` (lines 88 and 125);
  - the opening reference is limited to the 09:15–09:16 bars (lines 115–121).
- Round-8 `PLAN.md`, by grep for `ALIGN_DAY`: the DAY definition and its use as a filter on E03.1.
- Grep only:
  - `EN_REGISTRY.md`: EN13, EN15, EN23, EN31, EN32, EN45, EN89, EN244, EN249, EN283 and EN385;
  - `EN_LESSONS.md`;
  - the EN564 `REPORT.md`.
- Role documents:
  - `REVIEW_RUBRIC.md` and the top of `CURRENT_STATE.md`. CURRENT_STATE is stale: it predates the EN564 results.
  - WORKFLOW, REVIEW_TEMPLATE and PACKETS were read earlier in this session and not re-read.

**Not read:** `INHERITANCE.md`, `PLAN.md`, `make_packet.py`, `derivation-episodes.json` contents, the EN564 `retest.py`, `study.py`, `census.py`, `roster.py`, family notes and results files, `expiry_e02.py`, the E032 report, ANATOMY3/4 this round, EN480, `native43.py`, `sn427b.py`, `bar_snapshot.py`, `evidence.py`, and the source of the 30 engine tests.

**Planner execution, not mine:** the derivation script reruns, `cohorts.py`, and the 30 shared tests.

## Derivation check

**Numbers.** These quoted figures match `derivation-results.json`:

| Claim | Value(s) |
|---|---|
| Plain retest money | −16,675 / −13,491 net; fees 10,604; gross −6,071; ₹53.8 per campaign |
| Continuation after break / return / failure | 46.5% (839) / 43.7% (574) / 43.5% |
| Against-day returns | 256 cues; 62.1%; +4.49; null 53.6% / +1.57; excess +2.941 (t 2.36, 27/42) |
| With-day returns | −0.892 (t −0.85) |
| EN565 opposite arm | +17,601 on 46 campaigns (without top two +8,516); −3,634 on 83 (without top two −5,850) |
| Continuation with-day | −9,375 on 94; mean buys ₹4,630 / ₹949 / ₹4,953 |
| Parity counter-day | 213 cues, 41 dates, 60.6%; +4.964 (t 3.75, 29/41, without top two 3.966); 180 s +2.004; 900 s +3.992 |
| Primary statistic T | +0.453 (t 3.20); placebo p 0.0068 over 5,000 draws |
| Parity with-day | −0.337 (t −0.29) |
| T_pb | lag 120 s: +4.051 points (t 3.19, 27/41), ATR +0.364 (t 2.57); lag 300 s: +3.508 (t 2.97) |
| All returns | 44.9% (490) |
| Paid population | +7.228 (t 4.11) on 172 cues / 32 dates; refused +0.272 on 41 cues |
| Fidelity | median 96.8%; 41/42 dates at ≥80%; min 9.1%; offset +2.4 (−17.4 to +15.45) |
| Native vs parity breaks | recall 378/927 = 40.8%; precision 378/692 = 54.6% |
| Lead-lag | lag −1 correlation 0.173 vs +1 at 0.113, consistent with "native slightly ahead" under the code's sign convention |
| Power | 97/53/30/5 and 93/47/27/5 |
| Money bootstrap | 81/51/14 |
| E03.2 overlap | 18 signals on 12 dates; 0 within 120 s |
| Fundability bound | 124 spaced campaigns on 32 dates |

**Not regenerated:** "cues sit between the 7th and 41st percentile (10th–90th)" appears nowhere in the results JSON (H4).

**Code matches §4.3 and §4.5:**
- Selection at 13:00:01+60k.
- Segments over (t−661+60j, t−601+60j], with at least 48 observations each.
- Order of work: expiry, then selection, then observation.
- Break check `prev ≤ K < cur`, both processed observations at or after selection, at most 5 s apart, up side checked first.
- Lock at break+120.
- Return is a changed value with `s·(U−edge) ≤ 0`.
- D is `U(t−1) > O`.
- The outcome reference is the first minute bar ending at or after t.
- The placebo span is 7,199.
- T_pb uses quintile `bisect_right` with 60 s exclusion.

**Multiplicity.** The day split was chosen after scanning:
- native data at 3 clocks × 5 horizons;
- two side splits;
- clock buckets and months;
- money by arm, scenario, premium and exit;
- parity data at 3 horizons with two outcome definitions.

Some of these looks are not in the script; EVIDENCE.md lists them. After that many looks, the native against-day t of 2.36 is not significant by itself.

The parity result (t 3.75, placebo p 0.0068, not adjusted for multiplicity) is not independent of it:
- same dates;
- same index outcomes;
- same split, chosen after seeing the native result;
- about 55% of parity breaks are also native breaks.

Treat D0 as a suggestive, selected lead. The proposal mostly says this ("expect shrinkage").

**Overstatements (M8):**
- §1.3 says the split "explains" the positive book. It shows concentration, not explanation.
- §3 says refused cues "show none". With n = 41, sd 13.4 and t 0.08, that subset is uninformative, not null.

## Issue table

### Hard defects

These involve lookahead, causality, false claims or gate integrity.

**H1. Strike rule uses future series existence on multi-strike dates.**
- Families: EN574 and the D0 witness.
- Finding: §4.2 picks K from strikes "with both CE and PE one-second series", and `section_d` uses `tape.options` from the whole day. On the two multi-strike D0 dates, a strike whose legs first appear later in the day could be chosen. That is a future fact. T1, C1 and SX use a single strike chosen by the downloader at 09:15, which is causal (`paired_seconds.py:88,125`; register 52/52/63 within half a step).
- Repair: choose K only among pairs whose two legs each have a positive-volume bar available by 09:16:00. Regenerate the witness if K changes on either date.

**H2. Minute-bar timestamp convention is untested.**
- Families: EN574 and EN575, and every number in §3 and §4.5.
- Finding: `minute_forward` and O both assume Breeze minute stamps mark the bar's start. If stamps marked the end, `c_ref` would fall at or before the cue. The outcome would then contain the cue's own return move, which is day-ward exactly for counter-day cues, and would inflate T while depressing the with-day result.
- Evidence it is probably fine: the engine assumes start stamps, and the downloader treats the 09:15:00 bar as the opening reference. The unreproduced 1 s-outcome parity figure (+5.50) is also consistent with start stamps.
- Repair: add a decisive EN574 test on D0. Aggregate the 1 s index into [s, s+60) bins and require equality with the stored minute bars stamped s, on open, close, high and low. If it fails, invalidate §3 and §4.5.

**H3. A selected S-final can rescue a failed S1 at EN583.**
- Families: EN583, plus EN576 and EN577.
- Finding: the EN583 trigger checks only S-final. If EN576 falsifies S1 (net ≤ 0, or S1 at or below C-with), the T1 gross-only gate still opens EN578–EN580. An S-final selected on T1 from up to about 12 entry/ceiling/exit combinations can then open C1. EN577 says this outright: if S1 is below the 80th bucket percentile, "EN583 can then open only if an adopted S-final passes trigger (iii)".
- Repair: add to the EN583 trigger that S1 itself, on T1, has .25 s base net > 0, beats C-with at .25 s, and is at or above the 80th percentile of the EN577 (A) null. Adoptions may only refine a passing S1. Otherwise C1 stays sealed.

**H4. One quoted figure is not regenerated.**
- Family: proposal §3.
- Finding: "7th–41st percentile (10th–90th)" is not produced by `derivation_diagnostics.py`, despite §0 saying every derivation number is.
- Repair: add the computation to the script and the JSON, or delete the sentence.

**H5. Mixed-snapshot lookahead hazard (already required in the text).**
- Family: EN574 engine extension.
- Finding: the current tape builds every bar as `end = start + native_seconds`. A 1-minute index bar loaded in a 1 s session would expose its close 59 s early.
- Status: the EN574 test "no minute close ahead of its end" is mandatory and must use per-token native width. Keep it as a blocking test.

### Medium findings

**M1. Option-print bounce can flatter S1's money.**
- Families: EN576, EN577 and EN583.
- Finding:
  - At a counter-day return, the day-direction leg (D leg) has typically just printed up. At a with-day return it has just printed down. Fills are the next print's open plus slippage. Bid-ask bounce therefore makes S1's proxy entry cheaper than C-with's and than the random-clock nulls'.
  - This cannot create the direction result, because the outcome is the cash index measured after the cue. U-print noise only attenuates the direction estimate.
- Repair:
  - Report the fill minus the decision close for each arm.
  - Add a no-better-than-last-print stress: buy = max(next-open proxy, decision close) plus ticks, a nonfill if above the ceiling. Do it as a labelled post-hoc recomputation or an opt-in engine option.
  - Require EN576's S1 > C-with, and EN583 (b), to hold under this stress as well.

**M2. "Matched null" is ambiguous.**
- Family: EN583 (iii) and (d).
- Finding: it is not stated whether the bucket null (A) or the pullback null (B) applies.
- Repair: name (A) for (iii) and (d), and state whether (B) is reported or gated.

**M3. Pullback matching is coarse.**
- Families: EN575 T_pb and EN577 (B).
- Finding: quintile bins leave cues concentrated at the counter-day extreme of their bin. So "about 0.9 of 4.96 is generic pullback" is a bound from coarse matching.
- Repair: keep T_pb primary. Add a predeclared decile or nearest-r secondary (not a gate), and report the cue-versus-matched r distribution inside each bin.

**M4. Pullback-and-resumption priors are not cited.**
- Families: EN575 and EN577.
- Missing priors:
  - EN89, option-informed pullback and reclaim: POSITIVE_LEAD entry, net negative on 31 parents;
  - EN249, held pullback with prompt resumption: ALIAS, one campaign;
  - EN283, buy a held pullback.
- Repair: cite them in EN575 and EN577 and state how S1 differs.

**M5. Day direction uses U against the cash open.**
- Families: EN574 and EN575.
- Finding: the per-date U-to-index offset reached ±17 points on D0. On T1 it is unmeasured, so D can be misclassified near O. This adds noise, not bias.
- Repair: in EN574 or EN575, report on T1 and SX only (never C1 before freeze):
  - U minus the index minute close at minute ends;
  - the agreement between D from U and D from the index minute close.

**M6. The C1 seal is procedural.**
- Families: EN574 and EN583.
- Finding: the C1 rows sit in the same readable archive. PROSPECTIVE only guards engine loads.
- Repair: record each C1 session's hash at registration. Have the validator grep every new script for archive queries touching C1 dates. Allow C1 price loads only through the engine with `--allow-prospective` in EN583.

**M7. The carry exit is a hold, not a clock.**
- Family: EN577 (C).
- Finding: `hold` runs from the fill bar's start, so "held to 15:00" would drift.
- Repair: express it as a clock exit through `filled_exit_policy` at 15:00:00 or later, with hold ≥ 5,400 s and `target_percent` null.

**M8. Wording.** Covered in the derivation check above.

**M9. The money-power proxy assumes 65-unit lots.**
- Families: EN576 and EN583.
- Finding: T1 and C1 have 18 dates with 25-unit lots, which carry heavier relative fee drag and fund a different set of cues. The proposal reports this.
- Repair: recompute the joint pass estimate with the T1 dated-lot mix before C1 opens (already planned).

### Preferences

**P1.** SIGN_ONLY (T > 0, p > .05) can still open money and EN583, since trigger (i) needs only T > 0 and T_pb > 0. State that explicitly.

**P2.** Merge EN581 into the EN574 diagnostics. It cannot touch T1 or C1, and its only decision (which live series to use) can wait for forward data.

**P3.** The cue's outcome reference starts 0–59 s after the cue, while the minute-grid null starts 59 s after. The placebo and the T_pb pool use arbitrary seconds and so control for this. Note it.

**P4.** The interleaved T1/C1 split gives adjacent-week twins. That is fair for date-level confirmation, but not regime-independent. This is already implied by "calendar-exposed".

## Alias and retired-branch check

- **EN565 opposite and EN569:** on D0, S1 is a day-conditioned relative of these, which the proposal states. The reopening premise is that the rule has never been computed on T1, a defensible case backed by new data.
- **Range fades (EN13, EN32, EN45, EN244, EN385):** these were minute fades, mostly in cheap options. The registry lesson is "direction can be useful while the cheap-option, cost or target combination loses". S1's in-the-money D leg (89% ITM on D0) and its day conditioning are a different contract. Not an alias.
- **EN30, EN15, EN23:** negative priors on burst continuation and late-day momentum. EN577 (A) and (C) test exactly those alternatives.
- **Round-8 ALIGN_DAY:** the same DAY definition, but used there as a filter on E03.1 signals on 2024–25. It is a negative prior on simple day alignment that the same-date null addresses.
- **E03.2:** no overlap within 120 s on D0, from minute OHLC.
- **EN568:** opposite side (break-direction trend retests). Distinct.

## Sealing

The claim "rule-unseen, calendar-exposed, backward-in-time" is honest and correctly limited.

**Exposures that remain:**
- Day-drift knowledge of 2024–25 from P21, B, E03.2 and ALIGN_DAY.
- SN427 priced opening-ATM bars up to 13:35 on some expiries.
- The 09:15 open and afternoon row counts were read for C1. These are availability only.

The excess-over-same-date-null estimand limits how much day-drift knowledge can leak. M6 makes the seal auditable.

## Engine scope

**Already supported:**
- `entry_deadline`;
- the filled callback (`FilledBarPosition` with premium, fees and units);
- `matched_bar_purchase`;
- `hold` of 900 s;
- `target_percent` set to None;
- 10 s arrival (10 + 1 ≤ 60 headroom).

**New and required:**
- mixed 1 s options with 1 m index reading, since `read_rows` uses one interval for all kinds;
- per-token bar width (H5);
- a derived close-only U token exposed to policy and exit views;
- `bar_snapshot` support for that mix;
- coverage semantics for a minute spot.

**Policy-side checks:** positive volume at the latest bar, because `latest` does not filter volume.

## Per-family disposition

### EN574 — PROCEED_PILOT

- **Stage:** bridge, D0 witness and availability census.
- **Closest prior:** the EN564 bridge.
- **Why it proceeds:** it unlocks 104 + 63 dates without a trading claim, and every check is cheap.
- **Repairs for the freeze:** H1, H2 (as a blocking test), H5, M5 (T1/SX only), M6. Optionally fold in EN581 (P2).

### EN575 — PROCEED_PILOT

- **Stage:** direction only on T1, after EN574.
- **Why it proceeds:** it is the decisive cheap test. Power is 97% at the full D0 effect and 53% at half. Its falsification retires the premise.
- **Repairs:** M3 secondary, M4 citations, P1 wording. H2 must pass first.

### EN576 — PROCEED_PILOT

- **Stage:** T1 paid 2×2, only after EN575 gives T > 0.
- **Why it proceeds:** C-with is the right leg-type control, and the support floor (10 dates, 30 campaigns) is attainable given D0's 124 on 32.
- **Repair:** report and gate under the M1 stress, and use dated lots (M9).

### EN577 — PROCEED_PILOT

- **Stage:** time-bucket null, pullback money null and carry.
- **Why it proceeds:** this is the necessity core of the plan.
- **Repairs:** M2 (name the null), M3, M7, and the M1 stress for nulls as well as S1.

### EN578 — PROCEED_PILOT

- **Stage:** breach fade versus return, conditional on S1 T1 gross > 0.
- **Why it proceeds:** it prices runaway probes and reports both D populations.
- **Condition:** it may refine S-final only under the H3 repair.

### EN579 — PROCEED_PILOT

- **Stage:** execution decay and the 3% ceiling, same condition as EN578.
- **Value:** the 10 s cell is relevant to deployment. Latency is reported as a fact, not adopted.

### EN580 — PROCEED_PILOT

- **Stage:** matched-purchase first, then whole books, same condition as EN578.
- **Basis:** the filled callback exists, and the probe-resumption thesis stop is causal.
- **Note:** the 900 s arm is a falsifier.

### EN581 — PROCEED_PILOT

- **Stage:** in-sample D0 diagnostic only; no orders.
- **Note:** low decision value. I recommend merging it into EN574 (P2) and freeing the slot.

### EN582 — PROCEED_PILOT

- **Stage:** frozen-S1 SENSEX direction, then money if EN575 T > 0 and support passes.
- **Note:** reported separately and never pooled with NIFTY.

### EN583 — REVISE

**What must be fixed before the trigger can be frozen:**
- H3: the rescue path through a selected S-final.
- M2: the ambiguous "matched null".
- M1: the money criteria must hold under the no-better-than-last-print stress.

**What is not affected:** the pass bar (a)–(e) is attainable and internally consistent. A true effect at half the D0 size will probably fail it, as the proposal states.

**Report only:** add C-with to the C1 report as a reported control, not a gate.

**Effect on other work:** none of this blocks batches I–K.

## Whole-plan checks

**Account and risk:**
- ₹30,000 own cash and a shared ₹10,000 all-in session allowance.
- One dated physical lot; no ₹2,500 ticket and no three-lot clamp.
- Six intents including nonfills; 60 s cooldown.
- Dates are independent wallets; no portfolio sums.
- The fee-dilution overlay is barred from gates.

**Ordering:** direction comes before money and C1 comes last. That ordering is sound.

**Compute ceiling:** about 59,000 replays, of which about 54,000 are nulls. Acceptable.

**Gate consistency:** consistent once H3 and P1 are fixed.

**Proposed new hypotheses** (not proved; they would replace EN581's slot, not add to the count):
- A money arm that enters at the first positive-volume D-leg print at or after the minute reference bar used by the estimand. It aligns money with the direction estimand and removes the bounce coupling.
- A U-free direction check on T1 that recomputes D from the index minute close.

**Scope:** every proceed here is research or pilot scope only. None means a profitable successor, a validator PASS, or deployment authorization.

## Rebuttals and disposition

This is the first review of this hash, and one focused revision is available. If disagreements remain:
- planner and reviewer positions should both be recorded;
- EN583 stays sealed until H3 is resolved.

Current SHA: `3d012d8baa51b5b2e7992f8791674ee4a3eb8fbda9a301dba7a03804cb448bfa`.
