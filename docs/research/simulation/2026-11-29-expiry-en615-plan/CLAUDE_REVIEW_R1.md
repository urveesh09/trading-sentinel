# Independent family review: EN615–EN624

* **Proposal:** `C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation/2026-11-29-expiry-en615-plan/PROPOSAL.md`
* **Document SHA256:** `0ddf6ed44930d84c9150aa7a30eb44bbfffc6a09d1fe51e4f700179fefb074af`. Supplied by the caller and equal to `packet.json`. Not recomputed: I cannot hash.
* **Base HEAD:** `2b7bffc67c0a4bdc7fa0b9c1a0a31da45e4f15df`
* **Date:** 2026-11-29
* **Reviewer:** Claude family-verifier, claude-opus-5-5 high
* **How performed:** one read-only pass with Read, Glob and Grep. No code was run, no file written, no agent launched. No SQLite, gzip or score book was opened; the cue JSON, results JSON, code and reports were read as text.
* **Scope requested and completed:** all ten families, the common contract and the direction lab. This is the only round, so every repair below is a binding condition with replacement wording. BLOCKER means it must be applied before any score, or before the stage it names.

**Disposition:** all ten are PROCEED_PILOT, subject to C1–C18. In EN622 the SENSEX part is SUPPORT_BLOCKED and NIFTY money stays DATA_BLOCKED. In EN624, part A is conditional. Nothing here is a qualified profit claim, a successor or deployment permission.

## Numbers I recomputed

| Claim | Check | Result |
|---|---|---|
| CROSS edge +117 | (8,029 + 17,003) / 2 / 107 = 116.97 | agrees; chosen and opposite have 107 buys each at 1 tick |
| E03.2 SENSEX −35; NIFTY +6; P21 −42 | −1,043/30; 369/66; −1,747/42 | agree |
| Random buyer −42 / −64 | −8,974/214; −4,191/66 | agree |
| "fees are ₹52 and ₹50 **of that**" | SENSEX fee 52 exceeds the loss of 42 | **wrong wording**: before fees, at 1 tick, the SENSEX random buyer is about +₹10 (C18) |
| Fee share 2.2% / 3.7% | 52.4/2,424; 50/1,346 | agree |
| NIFTY 133 cues on 67 dates; 10/39/84 | listed from `cross-cues.json`: 10, 39, 84; dates 5 + 22 + 40 | agree |
| Quote-date NIFTY cues 10 | Sep 15 to Oct 27 = 10 | agrees; none is reserved |
| 183 dates, A 81, B 102 | 28 + 53; 51 + 51; `census.json` has 183 rows for 2019–22 | agree (rows existing in the mirrors was not rerun) |
| 20 ticks = 2.7% of ₹37; 0.8% of ₹121; NIFTY 6 ticks | 1/37; 1/121.55; 0.30/37.2 | agree |
| B power at .25 and .30 (z = 2.128) | n 102: 65% and 82%; n 90: 60% and 76% | agrees for the p-test alone. The four extra conditions lower it, so .30 is about 80% at best |
| −₹684, 38 ticks, 107 trades | `sensex-open/REPORT.md` | agree |
| **EN166 ₹−13,204, 56 trades** | `ANATOMY14-tables.md:576` is cell **0003**. Cell **0004**, the noise-0, two-rise settings used here (`LESSONS14.md:111`), is line 588: **−14,722.22 on 56** | **wrong cell** (C9) |
| "Counts already known: without premium SENSEX 337, NIFTY 256" under EN617 **L1** | `lattice_count.py` key `LATTICE_noprem_fut`: the **L2** lattice | **wrong label** (C18) |

## Whole-plan conditions

**C1 — BLOCKER. Lab order contradicts "B confirms once".** The sessions run EN617 (needs B) in session 1. L2, L4 and L5 belong to later sessions, yet "B is not opened until A's choice is committed". Replace "Tester session 1: EN615, EN616, EN617 …" with:
> "The entire lab (L1–L5 code, count-only gates, all A results and the A choice) is built and committed in session 1 as part of EN617. B is then opened exactly once, in one run, for L1 and every chosen rule. EN619, EN620 and EN621 consume those receipts. No lab rule is coded or changed after the A choice commit. A rule with A mean > 0 that is not among the two chosen is NOT_OPENED, not falsified."

**C2 — BLOCKER. Futures support is not shown for one contract.** The mirrors hold several futures expiries (`sn366_build.py:74-81`, `sn482_build.py:67-76`). `lab_dates.py:12` counts distinct minutes over all of them and has no underlying or contract filter. Add:
> "Loader: `underlying='NIFTY'`, `interval='1minute'`. The future is the single contract with MIN(expiry) ≥ the session date that has rows that day (the `en4_data.py:76` rule). Overlapping mirrors must agree exactly on every duplicated row or the date is dropped. A date enters only if index and that one future each have ≥190 of the 195 minutes 12:00–15:14 and, for L5, the 09:15 index open and the 14:29 index close. The roster is count-only, committed and hashed before any price is read. If A < 70 or B < 85 dates remain, the lab is SUPPORT_BLOCKED."

**C3 — BLOCKER. Bar clock and stamp test.** The stated danger is mis-argued. With one consistent stamp convention, the next bar's open cannot lie inside the signal bar. The real risks are index and futures using different conventions, and the wording "close 14:30" in L5: a bar stamped 14:30 ends at 14:31. Replace the stamp guard with:
> "Every clock uses start stamps: the bar stamped s is [s, s+60) and is usable at s+60. A decision at T uses bars stamped ≤ T−60. The outcome entry is the futures open stamped T; the outcome exit is the futures open stamped T+480 s (L5: T = 14:30, signal = close of the bar stamped 14:29 over the open of the bar stamped 09:15, exit = open stamped 15:12). Missing entry or exit bar: the cue is dropped and counted. Before any signal, per year and per kind (index, future), report first and last session stamps: 09:15 and 15:29 on ≥95% of dates are required. Report index/future one-minute return correlation at lags −1, 0, +1 (2021–22 only when B is opened, before its signals): lag 0 must be the largest in every year. A failing year is excluded whole, then C2's minimum is rechecked. The one-bar skip stays as a required robustness sign."

**C4 — BLOCKER. Authorisation and the word "unseen".** A proposal cannot authorise itself. The rows are not in `protected-sessions.json` or `RESERVED`, and they were already opened by the non-expiry SN/N08 line (SN318; 2022 under SN195/SN366; 2020–21 under SN482). `seal-sn316.json:370-372` still labels 2019 "SN318 only" and 2020 "SN317 only". Replace "the owner sending this plan authorises opening" with:
> "The tester quotes in its freeze an owner message that names NIFTY 2019–2022 expiry-day index and futures minutes. Without that message EN617, EN620 and EN621 are DATA_BLOCKED and the other families run."

Replace "unseen panel" and "unseen dates" everywhere with:
> "not used by any EN expiry study; the non-expiry SN/N08 programme replayed these years".

Replace "A B pass qualifies a **direction** rule" with "A B pass supports a direction rule". The exact guard is:
> "date in the frozen roster and ≤ 2022-12-31, kind in ('index','future'), no option row, and no 2023 row, read for any reason."

**C5 — BLOCKER. The new mark can rescue the closed SENSEX verdict.** The SENSEX lattice contains about all 121 CROSS13 cues. CROSS at 1 tick already passes every old money condition (+8,029; +2,799 without two best). A mark of 2–4 ticks, which a displayed ATM spread will probably give, would pass the lattice on the closed book's own trades. H75 also leaves out delay: 4 of 11 covered cues were more than 20 ticks higher after 1 s. Replace the EN616 mark paragraph with:
> "Mark = max(ceil(H75 in ticks) + 1, floor), floor = 20 ticks SENSEX and 6 ticks NIFTY. If the EN616 gate fails the mark is the floor. 1/10/20/40 are reported beside it and cannot give a PASS. The mark applies only to EN618, EN619 and conditional EN620/EN621 money. No book that contains CROSS13 cues may be called a pass of SENSEX CROSS."

**C6 — BLOCKER. EN619 incremental book is undefined and can be carried by the old cues.** "Lattice minus CROSS13" could be a filtered report of the lattice book or a separate book, and the two differ. Replace the contrasts with:
> "Incremental cues = lattice cues whose (date, clock, strike, right) is not a CROSS13 cue. Three separate books per index: CROSS13, lattice, incremental-only (its own account, never blocked by CROSS13). A lead requires the PASS rule at the mark on the **incremental-only** book, and lattice net > CROSS13 net on the same dates. Report CROSS13 cues missing from the lattice, CROSS13 trades displaced in the lattice book, and cues refused by busy, cooldown or the six-attempt limit. Class is RECROSS if the strike was already crossed the other way today, otherwise CASCADE if its definition holds, otherwise FIRST."

The priced lattice must use `cross608.events`' `_avail` test. `lattice_count.py` omits it, so recount before the freeze; 238 and 191 are upper counts.

**C7 — BLOCKER. Effective wiring for NIFTY and the hidden activity limit.** `money606.rows_for` (lines 25–31) has no CROSS path for NIFTY. `money606.entry:49` forces the cue's strike only when the profile name starts with `CROSS`; any other name buys the nearest OTM within 200. `promptfill.arm_entry` hardcodes SENSEX. `engine.py:19,37` caps buy attempts at 6 a day. Add:
> "Profiles are named `CROSS…`. A test asserts that every funded buy's strike and right equal the cue, and for the opposite arm the same strike and other right. Lane is PROMPT only. `cross608.events(..., ceiling=None)`. The only limits are cash, the ₹10,000 day allowance, the 8% ceiling judged at 1 tick, one position, 60 s cooldown and 6 attempts a day; refusals by each are counted. No ₹1,250 or ₹2,500 test appears in the call path. Before scoring, NIFTY cues without a usable minute contract are counted from the tape."

I found no ticket cap in `cross608.events` with `ceiling=None` or in `money606.entry` (only `1_000_000` paise).

**C8 — BLOCKER. Direction edge and null.** Unequal busy periods make day-net differences mix activity with direction, and the EN615 falsifier has no statistic. Replace with:
> "Step (a) reproduces the saved-book table. All later direction edges, horizon tables and nulls use **isolated one-cue purchases** (`simulate` with a single intent), chosen and opposite paired on cues where both fill; unpaired counts are reported. Edge = mean over pairs of (chosen − opposite)/2; t uses date sums; dates without a pair are excluded. Null: for each cue, one random minute of the same date and same half-hour (13:00–15:00, the cue's own minute allowed), same strike offset in steps from the spot-nearest strike, random side, fresh bar required; one draw of all cues is one replicate; 200 replicates with seed 615. CROSS is 'above null' if its pooled net exceeds the 95th percentile of replicates **and** its net exceeds the replicate median in 2025 and in 2026. Any other result is reported as 'not above null'. This is exposed-data description, never a gate."

**C18 — ADVICE. Wording and reporting.**
* Replace "fees are ₹52 and ₹50 of that" with "fees are ₹52 and ₹50; before fees the SENSEX random buyer is about +₹10 and the NIFTY one about −₹14, at 1 tick".
* In EN617 replace "Counts already known: without premium SENSEX 337, NIFTY 256 cues" with "Known L2 lattice counts without premium: SENSEX 337, NIFTY 256; the L1 count is not yet known and is reported first".
* EN620 nearest: add SN125 (last half-hour to 15:25, NOT PROVEN).
* State how many priced books were scored; one chance pass among them is expected to be possible.
* Both index and futures outcomes should be shown for L4, because a futures-led signal measured on futures contains its own basis repair.
* Session 1's lab load is larger than planned; checkpoint after the A commit.

## Per-family disposition

### EN615 — PROCEED_PILOT (diagnostic)
* **Nearest:** EN608/609 (opposite arm), EN585, EN603. Distinct: cost-versus-edge scale and a random-time null.
* **Findings:** inputs exist and the arithmetic agrees. Without C8 the falsifier is nearly unfalsifiable, because both years are already known to be positive.
* **Conditions:** C8, C18.

### EN616 — PROCEED_PILOT (measurement)
* **Nearest:** EN18 and EN25. EN18/EN16 already read real bid/ask on the same archive (`rec2026.py`, 9 NIFTY and 10 SENSEX sealed sessions), so this is a reread, not new data. EN18's 5.7% and 5.0% are round trips with fees; they suggest the displayed half-spread is small.
* **C10 — BLOCKER.** Replace the data sentence with:
> "Only export `20261117T103003Z`, only dates sealed in its manifest and listed in `archive.py` (9 NIFTY; 2026-11-17 is unsealed there and excluded; 10 SENSEX), each file checked against the manifest hash through the `rec2026`/`qa` loader. `archive.load_day` is not used: its check is `or True`. No glob over an export root, and `20261127T103004Z` is not opened: it spans the reserved dates. Spot = synthetic forward (K + CE mid − PE mid at the strike nearest the future, same minute). Contracts = the three strikes nearest spot, CE and PE, 13:00–14:59. Half-spread = (ask − bid)/2 with both sides ≥ one lot at best; the excluded share is reported. H50, H75 and H90 are percentiles over dates of the date medians, and the pooled snapshot values are shown beside them."
* **Reason for the spot rule:** Breeze index and futures are missing for NIFTY Nov 3/9/17 and SENSEX Oct 29, Nov 5/12 (`DATA_REQUESTS.md`), and `archive.py` holds no spot.
* **Gate:** easily attainable (about 120 minutes × 6 contracts × 9–10 dates). Conditions: C5, C10.

### EN617 — PROCEED_PILOT (direction only)
* **Nearest:** EN166, EN564–573, EN33/38. The placebo levels and the 2019–22 panel are a genuine new contrast.
* **Findings:** A/B selection is valid: dates are disjoint and .05/3 covers three tests. A miss means not shown.
* **C11 — BLOCKER.** Add:
> "p = share of 10,000 resampled B date-means ≤ 0 (seed 617), mean over dates of the within-date mean. 'Same-date 30-minute futures sigma' = `data13.sigma(f[i-31:i], 30)`, the trailing value that excludes the decision bar. The lab's event code must reproduce, cue for cue, `cross608.events` with the premium test removed on the 76 exposed NIFTY dates before 2019–22 is opened. The strike-minus-half-step interval is descriptive and decides nothing."
* **Conditions:** C1–C4, C11. SENSEX diagnostics should use index outcomes; its futures are thin.

### EN618 — PROCEED_PILOT (one score)
* **Nearest:** EN166:0004, not 0003. On NIFTY that cell lost −14,722.22 on 56 trades. Its random-strike control lost −6,365.58 on 54, less than the rule. This is materially adverse.
* **Difference:** no in-signal cap, prompt fill, dated lots and a different hold. EN166 also used a 100% target and a 24-bar hold on 197 expiries.
* **C9 — BLOCKER.** The alias gate cannot fire. With a 65-share lot, ₹1,250 allows at most about ₹18–19 a share. The median cue is ₹37.2, so at most 66 cues are below it. Even adding all ten 2024 cues (lot 25) gives 76, below 95. Replace point 4 of the evidence section with:
> "EN166:0004, the cell with this rule's settings, lost ₹−14,722 on 56 NIFTY trades; its random-strike control lost ₹−6,366 on 54."

Replace the alias sentence with:
> "The tester reports how many cues lie within the old ₹1,250 reserve and their net and count as a report-only row. The alias rule is dropped because it cannot trigger: the population is not EN166's."
* **Conditions:** C5, C7, C8, C9. No BLOCKER on novelty.

### EN619 — PROCEED_PILOT (activity lead)
* **Nearest:** EN553 (rolling menus lost, a different signal) and EN608.
* **Findings:** gates are attainable: about 117 SENSEX and 58 NIFTY extra cues before overlap. The main risk is that the total inherits CROSS13.
* **C12 — ADVICE.** For "L2 sign in the lab" use:
> "the L2 B mean if L2 was chosen, otherwise its A mean; ≤ 0 flags the NIFTY pass".
* **Conditions:** C5, C6, C7, C8, C12.

### EN620 — PROCEED_PILOT (direction; money conditional)
* **Nearest:** EN23 (failed; calls lost every year), EN575/582 and SN125. Unconditional at 14:30 on fresh-to-EN dates is a cheap test. Failure is the expected result.
* **C13 — BLOCKER before money.** The common 480 s hold does not match the registered 42-minute horizon, and no contract is defined. Add:
> "If L5 passes B: one buy at 14:30 on each exposed date, the option at the spot-nearest strike with a fresh bar, CE if side = +1 else PE, PROMPT lane at the mark. Settings unchanged except `hold=2520`, so the exit request is 15:12 and the last sale 15:14; the 480 s result is a diagnostic. NIFTY and SENSEX are separate; a NIFTY lab pass supports NIFTY only, SENSEX is reported as transfer and cannot pass."
* **Conditions:** C1–C4, C13.

### EN621 — PROCEED_PILOT (direction; money conditional)
* **Nearest:** EN33, EN38, EN78, EN24; adverse on balance. The level-specific form is new.
* **C14 — BLOCKER.** The rule does not say what "crosses" means, and adding a premium test to the money stage prices a different rule. Replace the L4 rule and money text with:
> "a_i = f_i − median(f−spot over bars i−10…i−1). Lead at bar i for direction d and strike K if d(K − a_{i−1}) > 0 (a_{i−1} with its own prior-10 median), d(K − a_i) ≤ 0, d(K − spot_i) > 0 and d(K − spot_{i−1}) > 0. Each (K, d) once; if several, the K nearest spot_i. Window 13:00–15:00, decision at that close. 'Resolve back' = spot has not crossed K by +5 min, hindsight only. Money after a B pass uses exactly this rule with the contract at K; the two-rise premium variant is a reported diagnostic and cannot pass. ≥40 dates with a lead on A is required."
* **Conditions:** C1–C4, C7, C14.

### EN622 — PROCEED_PILOT (NIFTY direction only); SENSEX SUPPORT_BLOCKED
* **Nearest:** EN504, EN562, EN597. Different signal and hold contract.
* **C15 — BLOCKER.** The plan says one-second index data exists on "EN582's SENSEX cue dates". EN582 had a one-second index on **8** dates, with 510 complete minutes and 935 incomplete (`SENSEX.md:17`). Replace the data sentence with:
> "Index one-second rows: NIFTY 2026 exposed dates only, from the EN564 roster. SENSEX is SUPPORT_BLOCKED (8 dates). A count first: a date enters with ≥95% of the index seconds in 13:00–15:08; ≥25 dates and ≥60 HOLD cues per hold are required or NIFTY is SUPPORT_BLOCKED."

Replace the falsifier with:
> "HOLD decision = end of the 10th (30th) consecutive traded second beyond K; missing seconds break the run. All holds count, including those undone by the minute close. Measure: date-mean signed index move from the first index second after the decision to +480 s, HOLD minus L1 no-premium minute cue, on dates with both. Shown only if the 10,000-draw date-bootstrap 95% interval excludes 0 upwards, for HOLD10 and for HOLD30 separately at .025 each; otherwise 'not shown' and the minute decision stays. Failure share and points saved are reported."
* **Money:** stays DATA_BLOCKED (21 and 11 cues).

### EN623 — PROCEED_PILOT (map)
* **Nearest:** EN36 (a straddle-to-expected-move gate that cut the hero), EN399 (blocked) and EN428 (selected six, lost). The dense unconditional map differs in unit and claim. Cheap options meant quiet days in EN36, which is direct adverse evidence.
* **C16 — BLOCKER.** The horizon, terciles and multiplicity are undefined. SENSEX has no 2024 and only the 2025 panel from 2025-07-29. A 30-minute hold past 14:44 passes the 15:14 last sale. Replace the rule and PASS text with:
> "Decision minutes 13:00–14:39, ratio from bars ended at the decision, spot-nearest strike with both legs fresh, realised sigma = `data13.sigma` on index closes, minutes left to 15:30. Terciles from exposed NIFTY 2024–25 and SENSEX 2025, by index and half-hour, frozen before 2026 is read. Return = (CE net + PE net) / (CE paid + PE paid), buy at the decision open and sell at the open +8 min, no stop, at the EN616 mark (each leg one lot, fees included). Primary = 8 min; 30 min is reported only. Per date: mean of the lowest-tercile minutes minus mean of the others, needing ≥5 minutes in each. PASS = 2026 date-bootstrap p < .025 in NIFTY **and** in SENSEX, both differences > 0, ≥20 such dates per index, and > 0 without the two best dates. Absolute lowest-tercile return is reported; a pass does not mean it is positive."

### EN624 — PROCEED_PILOT (A conditional; B registration)
* **Nearest:** EN603, EN593, EN610.
* **Findings:** the 14:00 time gate is causal: "no default cue so far" is known at each fallback decision. A position open when a default cue arrives still displaces it, and the plan reports that.
* **C17 — BLOCKER for part A.** Opening on one survivor leaves no fallback, and CROSS13 is nested in the lattice, so that pair can be inert. Replace the opening line with:
> "Part A opens per index only with **two** passing sources on that index that are not nested. Nested means every cue of one is a cue of the other, checked by count; EN618 and EN619 are nested by construction, so together they are one source. Otherwise NOT_OPENED. Default is the passing source with the larger paired date-level edge (C8) at the mark, fixed and committed before the combined book is scored. Combined must beat the default alone at the mark, be > 0 without its two best dates, and not be worse than the default in 2025 or in 2026. The 90% activity figure is reported, never a pass condition."
* **Part B:** may run with zero observations. Any owner-authorised export is separate. The reserved and sealed sets stay closed, and registration dates start after the registration commit.

## Whole-plan checks

* **Alias:** no ALIAS_REUSE. EN616 partly rereads EN18's data. EN619's lattice book partly repeats CROSS13, handled by C6.
* **Protected data:** panel dates pass `protected()` and the affirmative roster, and no C1 entry in the register carries a 2026-09 to 2026-11 date. EN616 and the lab loader are the only new doors; C4 and C10 close them.
* **Look-ahead:** the panel tape sets `now = 09:15 + i + 1` (`en4_data.py:149`), so `tape.minute` is the bar end and the prompt fill is the bar that starts then, as already validated for CROSS. The "close 14:30" ambiguity is fixed by C3.
* **Risk contract:** ₹30,000, shared ₹10,000, one lot; `packet.json` has no ticket cap.
* **Compute and data cost:** small, no acquisition. A failed gate ends only its family.
* **Dependencies:** EN616 before EN618/619. A commit before B. EN620/621 money after B. EN624 part A after two non-nested passes.
* **Interpretation:** every priced arm is on exposed dates. A pass is a lead only.

## Not checked

* Document hash, git state, SQLite contents, saved gzip books, and all t values and count outputs (not rerun).
* The 2019–22 row counts, stamps and duplicate agreement.
* NIFTY coverage of the cue contracts on the minute tapes, and every family's actual code (none exists).
* EN504, EN562, EN597, EN399, EN428, EN33, EN38 and EN78 were read only through registry, lesson or report lines, not source.
* The four root guides were not reread in full.

## Rebuttals and final disposition

No exchange took place; the owner set one round. The conditions apply to the cited SHA. Changing anything beyond them voids this review. C1–C11 and C13–C17 are BLOCKER at the stage named; C12 and C18 are ADVICE.
