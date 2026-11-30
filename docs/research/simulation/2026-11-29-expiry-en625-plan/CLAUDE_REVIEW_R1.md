# Independent review: EN625–EN629

- **Document:** `docs/research/simulation/2026-11-29-expiry-en625-plan/PROPOSAL.md`
- **Document SHA256:** `733d71284221b4dbae93b401f4ed4c2a0fcd6ec08a10157ac73ee79c23e550e2` (as supplied and as stated in `packet.json`; a hash cannot be computed read-only)
- **Base:** `d574ca4a`, uncommitted planning folder. **Date:** 2026-11-29
- **Reviewer:** Claude Code family-verifier, claude-opus-5-5 (high), session `22877bdf-e053-48a7-a0e9-922e1b6834d3`. Independent of the planner session.
- **How performed:** Read, Glob and Grep only. I executed no script and opened no SQLite, `breeze.env` or sealed file. Nothing was written. For request 12 I read only `README.txt` and `manifest.json`.
- **Scope:** all five families, in the single round the owner allows. Conditions are therefore written as replacement wording. C1–C18 are binding; ADVICE items are not.
- **Artifacts read:** proposal, packet and `evidence/`; EN615–617 code, reports and `results615.json`; `score615.py`, `points617.py`, `cross608`, `cross_open`, `en_lab4.py`, `expiry_replay/` (bars, protection, snapshot, README); `economics43.py`; EN136 `data12.py`, `recover12.py`, `RECOVERY12.md`, `LESSONS12.md`, `IMPL12.md`, `transport12.json` exclusions; EN26–40 `data-binding4.json`; EN582; `EN_LESSONS`, `EN_REGISTRY`, `CURRENT_STATE`, `PLANNER_HANDOVER`; `SN_STRATEGY_HISTORY`, `SN_TESTING_PROCEDURE`.
- **Unchecked:** hashes; SQLite counts; the 240-window output; bootstrap p-values; the raw books behind every t; whether TR01 records both indices now; which lots and tariffs applied to SENSEX in 2024–25.

## 1. Numbers recomputed or traced

| Claim | Result |
|---|---|
| EN615 SENSEX CROSS edge, cost, t | **Agrees.** `results615.json`: 1 tick edge 12,215.9 paise/pair, t 2.062; 20 ticks 12,362.8, t 2.079; average of sides −3,978.7 and −7,599.9. 121 pairs, 57 dates, 40 + 81 by year |
| ₹101 a date, ₹48 a trade | **Agrees.** Chosen net at 20 ticks 576,307 paise = ₹5,763; /57 = 101.1, /121 = 47.6 |
| Net and edge t (0.67, 2.08, −4.0) | **Internally consistent** with `net_t625.json` (mean, sd and t agree; net = edge + average of sides). The per-date sums were not rerun |
| Null 3.5% | **Agrees** at 1 and 20 ticks (`share_of_replicates_at_or_above_chosen` 0.035). It compares chosen **net**, not edge |
| Break-even 35–38 ticks | **Agrees** by interpolation (+₹5,763 at 20, −₹1,837 at 40 gives about 35) |
| EN617 L1, L5; +13.3 vs +6.0 points | **Agrees** with EN617.md and `points617.json` |
| 42 / 17 / 25, none C1 | **Agrees** with `exposure625.json`. See C2 for what G1 really is |
| EN166:0004, −₹415 | **Agrees**, but this is the **adverse** book; ordinary is −₹298.90. 5 trades |
| 25.5% futures staleness | 1,925/7,560 = 25.46%. Source count not rerun |
| 240 windows | Script reads only cue metadata and its logic is right. Output not rerun |
| 80-null maximum z ≈ 2.4 | **Agrees** (≈2.43) |
| 390 / 560 dates for +0.20 | **Agrees** (391, 557) |
| Power, EN625 | 2.08·√(38/57) = 1.70, p-condition ≈ 52%. **Agrees** |
| Power, EN627 | 1.74 at 40 dates gives 60%; 2.08 at 57 gives 72% for t ≥ 1.5 **alone**. The text says 60–70% for that condition only, so the whole gate is lower |
| Power, EN628 | 2.08·√(20/57) = 1.23. **Agrees** |
| EN629 ~300 cues, 1,800 requests | **Agrees** (≈311; 180 × 10) |

The proposal text has these errors:
- Insight 2, "every NIFTY minute-crossing rule leaned negative", is overstated. L1 B's index outcome is +0.039, and exposed L1 is slightly positive.
- The cost range "₹40–64 / ₹76–91" omits SENSEX E03.2 (150/189) and NIFTY P21 (53/84).
- The −₹415 figure is not labelled as adverse.
- `DOWNLOAD_GUIDE.md:300` describes the 2024–26 downloaders. It does not show why the 2019–22 rows stop a day early.

## 2. Blocking conditions

**C1 BLOCKER (EN625): lots, fees and loader.** `economics43.py:52` returns a SENSEX lot only for 2025-07-29 to 2026-10-08. All 42 dates are earlier, so "a date without one is dropped" removes **every** date and SUPPORT_BLOCKED is certain. `study604.admitted`, the coverage43 roster and the EXPOSED-only check also refuse these dates. Replace the Lots and Fees sentences of EN625 **Data** with:
> "The verdict book uses NORMALIZED_LOT_20 (the lot and fee function of EN615) on every date, labelled so. If a BSE circular committed before the freeze gives the dated lot for a date, the same cues are also reported at that lot and cannot change the verdict. A date is never dropped for its lot. The panel is read by a new EN625-only read-only loader that accepts exactly the 42 dates in the frozen list, hashed in the freeze. Neither `economics-coverage43.json` nor any exposure label is edited, and no date is relabelled EXPOSED. Before any real cue is computed the loader must reproduce EN615's SENSEX CROSS cues on at least 20 exposed dates from its own code path."

**C2 BLOCKER (EN625): G1 is not a random set of unseen dates.** G1's 17 dates are exactly EN136's strict-transport failures (`transport12.json`), excluding 2024-11-14, 2024-11-22 and 2026-11-19. Eight carry UNDERLYING_OR_LEGACY_SOURCE_GATE: 2024-10-04, 10-11, 10-18, 10-25, 11-08, 12-06, 2025-01-03 and 07-15. The rest have a contract below 200 of 210 minutes (as low as 125 on 2025-04-29 and 132 on 2025-03-25). On 2024-10-18 and 10-25 presence625 counts 210 futures minutes but EN136 refused the underlying, and no reason is given. CROSS needs 31 contiguous futures minutes, 10 prior bases and finite option bars, so cues will be fewer than 80. Replace **Expected support** with:
> "At the exposed rate about 80 cues on 38 dates is an upper figure. G1 consists of the 17 dates that failed EN136's coverage gate, so support will be lower. Before any price is scored, the single run records, for every date, CROSS cues blocked by a missing futures, index or option bar, and why the loader accepts 2024-10-18 and 2024-10-25. No date is dropped for coverage and no bar is filled."

Power figures stay, with "at 38 dates; proportionally less at fewer". At the gate floor of 15 dates the non-centrality is 2.08·√(15/57) = 1.07, and the p-condition holds about 28% of the time, not 52%. A miss at that support is not evidence against CROSS.

**C3 BLOCKER (all): disclosure of what planning read.** `presence625.py`'s OI check read OI on SENSEX 2025-03-18, a G1 sealed, UNKNOWN_EXPOSURE date. Section 10 and OUTPUTS.md call it one of "five exposed dates". Only OI > 0 was read, no price, and IMPL12 already recorded all older SENSEX OI as zero. Replace with:
> "whether option OI is above zero on five dates: four exposed and SENSEX 2025-03-18, which is one of the sealed G1 dates (OI only, no price; a planning slip). The date stays in the list and the slip is reported with the result."

Section 10's first bullet must also drop "exposed" for that count.

**C4 BLOCKER (EN625): exposure wording.** "G1 = never scored by an EN option rule" covers EN only. `SN_TESTING_PROCEDURE.md:213` and `SN_STRATEGY_HISTORY.md` show SN201–SN209 priced SENSEX options at 14:55–15:29 on expiries from 2024-10-04, and EXAM-S scored 306 SENSEX sessions from Oct 2024 to Apr 2026. EN146–EN211 also loaded SENSEX_TRANSPORT (`data13.py`, `data17.py`, `data18.py`, `run19.py`). Replace the G1/G2 sentence with:
> "G1 = 17 dates never scored by an EN option rule; G2 = 25. Both were read by SN studies (14:55–15:29 expiry options and SENSEX sessions) and request 12 calls them partly exposed. The result is on dates CROSS was not selected on. It is not on untouched dates and must not be called unseen, sealed or out-of-sample without 'partly exposed'."

Owner sentence 1 must add the SHA256 of `exposure625.json` (or the list inside the freeze) and "EN625 and the conditional tests (g) and (h)". The base wording "for EN625's registered tests only" is right and stays.

**C5 BLOCKER (EN625): redundant gate and false-pass rate.** For pairs, edge − cost is exactly the mean chosen net, so "edge > cost" and "net > 0" are one test. The real conditions are edge p < .05, net > 0 and net without two best > 0. Conditional tests (g) and (h) use the same rule at .05 each, so three tests give about 14%. Replace the **Conditional tests** sentence with:
> "(g) and (h) are tested only after the primary, at one-sided .025 each, in this fixed order, and their results are never pooled with the primary or used to change it. A pass of (g) or (h) when the primary is REJECTED is reported as LEAD_ONLY and is not a default candidate."

Also replace **Fail: edge ≤ 0 → REJECTED … edge ≤ 0 is strong** with:
> "Edge ≤ 0 → REJECTED for the default role: evidence against a useful edge. At 38 dates it would occur about 4–5% of the time if the exposed edge is real and about 20% if it is half. Not proof of no edge. No year, side, hour, strike, group or threshold rescue."

**C6 BLOCKER (EN625): null for a 2024–25 panel.** `score615.null_summary` hardcodes "2025" and "2026" in its year checks, so on 2024–25 data it returns NOT_ABOVE_NULL whatever the result. Replace in **Reported**:
> "random-time null: EN615's draw with 200 replicates and seed 625, read only as `share_of_replicates_at_or_above_chosen` and the p95 comparison; the verdict label of `null_summary` is not used and no year condition is read."

**C7 BLOCKER (EN626): entry definition and parity.** "EN615's entry" must be named, because each EN615 level already includes N ticks of stress on both sides. The 70% parity threshold cites a 77% NIFTY **close** agreement, but opens agreed 11 of 11 and 1,298 of 1,309. Replace the parity sentence with:
> "Raw entry = the EN615 1-tick record's premium less one tick, i.e. the minute open. Parity: the open of the first one-second bar at or after T equals the raw entry within one tick on at least 90% of cues that have one-second rows; otherwise DATA_MISMATCH and no mark is set."

A3 is then `entry_3 − raw entry`.

**C8 BLOCKER (EN626): fixed exits and population.** Stop and target are 35% and 50% of the entry paid, so holding EN615's exit fixed while moving the entry is an approximation that keeps exits a higher entry might not have taken. Add:
> "Exits are the records of EN615's 20-tick isolated book (chosen and opposite), including its sale ticks, held fixed; a later stop or target is not re-evaluated. An unfilled cue contributes nothing to A3 and zero net to chosen net; the common population (cues filled at every k) is reported beside it. TRADEABLE_AT_3S is stated on both populations and needs both. Label APPROXIMATE_ENTRY_ONLY."

"Edge beats the cost at k = 3" is the same test as net > 0, so state net > 0 only. The **mark** is M = max(20, ceil(A3)) with a frozen cap of 40. If A3 > 40, M = 40, CROSS is NOT_TRADEABLE and EN625 is reported at both 20 and 40. Fix this before opening.

**C9 BLOCKER (EN626 phase B): after the fact.** Phase B follows the single EN625 result. Replace its verdict with:
> "Phase B is description only. It cannot change EN625's verdict or mark, and runs whether EN625 passes, misses or is rejected, or not at all."

Sentence 3 stays.

**C10 BLOCKER (EN627): rule gaps.** There is no index condition at bar i−1. The index may already have crossed and returned, and K0 can move between bars. U may carry a persistent offset from the index. `EN_LESSONS` requires the same adjustment for a futures basis as C14 of the EN615 review. Add to the **Rule**:
> "A lead also needs d(K − index_(i−1)) > 0. A bar where K0 changes is kept and counted separately; nothing is filtered on it. The offset is the trailing median of U − index over the previous 10 bars; both the raw and the offset-removed cue counts are reported, and the registered cue uses the raw U. 'Traded' means volume > 0 in that one-minute bar for both legs."

Count U and cue freshness before scoring.

**C11 BLOCKER (EN627): gate.** "Net > 0" and "edge > cost" are one test. Four remaining conditions are correlated, and a null rule passes t ≥ 1.5 alone about 6.7%; "about 2%" is for all conditions. Replace the **Power** bullet with:
> "A CROSS-sized rule clears t ≥ 1.5 about 60–72% of the time on 40–57 dates and the whole gate less often; a null rule clears it about 6.7% of the time alone and less for the whole gate. The gate only admits one test of (h); it is not evidence. Added-only cues are report-only unless at least 20 pairs, and then are a veto, not a rescue."

The exploration dates are the CROSS selection dates, so a pass only admits (h).

**C12 BLOCKER (EN628): data and authority.** The TRADE_PRINT fallback needs one-second rows, but sentence 4 authorises one-minute rows only. ±5 strikes is too narrow: `en_lab4.available` needs every strike within `cover` = 400 points beyond spot on the trade side (step 100, `en_lab4.py:50,159`), while the anchor can move. Replace sentence 4 with:
> "I register EN628: for each NIFTY and SENSEX expiry after its registration commit until 2027-04-30, I will export that day's TR01 recorder data within 35 days, and I authorise downloading that day's Breeze one-minute index, front-future and option rows (13:00 anchor plus or minus 10 strikes) through the skill, for EN628 only. No one-second rows."

A date without TR01 is recorded NO_RECEIVED_QUOTES and not scored.

**C13 BLOCKER (EN628): judging.** Replace the **Judging** bullet with:
> "Per index and rule: the review is on the first date at which at least 20 expiries and at least 30 pairs have both been recorded, or 2027-04-30; before it nothing is read except the kill, which is checked daily by the recording tool and not used to change a rule. STOP at once if cumulative isolated chosen net is at or below −₹10,000. At review CONTINUE needs net > 0 and net > 0 without the two best dates; the buy fills at the first received ask with size of at least one lot at or after T+3 s and the sale at received bids of at least one lot, else unfilled and counted. CONTINUE is available only to a rule whose historical verdict is not REJECTED, FAILED or NOT_OPENED. Any other rule is recorded CONTROL_ONLY and cannot be CONTINUED."

State the operating characteristics: at 20 dates a real CROSS-sized edge leaves net > 0 on roughly two in three reviews and a zero-edge rule on roughly one in four, and the −₹10,000 kill rarely fires. CONTINUE therefore has weak meaning.

**C14 BLOCKER (EN629): DATA_BLOCKED as written.** ±2 strikes cannot satisfy `available()` for NIFTY: `cover` reaches strikes up to 200 points past spot, step 50, so the rule cannot run unmodified. Sentence 5 and the 2019–22 permission (EN617: the direction test only) do not authorise re-reading the index and futures minutes for option pricing. A dated-lot and tariff loader for 2019–22 does not exist (`lot_for` starts at 2023). Replace Rule and Data with:
> "Step 1 availability check of 5 requests. Step 2 the 13:00 anchor ± 7 strikes, CE and PE, 12:00–15:30, 180 dates: about 5,400 requests; only if EN618 PASSES and the owner sends a sentence that also authorises re-reading the 2019–22 NIFTY index and front-future minutes for EN629. A committed dated-lot source for 2019–22 is needed before freeze."

At 5,400 requests the cost needs a fresh owner decision. Until C14 is met the family is DATA_BLOCKED.

**C15 BLOCKER (EN625, order): the freeze includes everything.** The freeze commit must contain (g) and (h) rules, M, the date-list hash, the null settings and the loader hash, and the create-only opening marker must be written **before** the first row is read. If EN626, EN619 or EN627 is not finished, the freeze says which and those tests are NOT_OPENED for good. They cannot be added after opening.

**C16 BLOCKER (EN625): no one-account claim.** The "share of afternoons ending positive" is activity. State that it is not the owner's goal measured, because the book uses a trade-bar proxy at M.

**C17 BLOCKER (EN626): which cues.** Phase A uses the committed `cross-cues.json` list with a hash in the freeze, not a re-derived list. Delays and order are frozen before the first one-second row is read. The 11 cues with rows already read are marked ALREADY_READ, and A3 is also reported on the other 110.

**C18 BLOCKER (all): validator and counts.** EN615–617 were not independently validated. EN625 must not cite them as validated.

## 3. Code traces

- **SENSEX CROSS settings.** `cross608.events(tape, settings, spec, ceiling)` with `approach_noise` 0 and `premium_confirmation` 2, called with `None` through `cross_open.events`, reproduces SENSEX CROSS as EN615 used it. The settings come from `policies15.base(config, tape).settings`, so a frozen copy of them must be in the freeze.
- **Loading request 12.** The shared engine, `protection.allow_session` and the coverage43 roster all refuse these dates (C1). EN136's `data12.fresh_transport` is the only precedent that built such tapes. It reads its own `request12-sealed.sqlite` and drops futures short of 200 minutes, so it is not reusable unchanged. 2024-11-14 is also a NIFTY expiry; no NIFTY row may be read.
- **EN626 substitution.** Entry-only substitution does what the text says only with C7 and C8 in place.

## 4. Repeats

- **EN625:** EN166:0004 and the EN608/615 rule on new dates. New dates, no cap and prompt fill make it an effective difference, on partly exposed dates (C4). It is not a fresh mechanism.
- **EN626:** EN616 and the 11-cue check. The delay measurement is new, but EN18, EN25 and EN504 set a low prior.
- **EN627:** EN621/L4 is the closest failure. SN's synthetic-forward work, EN16's synthetic forward and EN574/575/582's use of U are also priors and must be named. EN582 already used U on the same 63 SENSEX dates (57 cue dates, SIGN_ONLY), so U is not new information on those dates.
- **EN628:** duplicates EN624-B except for the judging rule, and says so.
- **EN629:** EN617 L1 on the same dates was −0.024 (B) and −0.040 (A), so the prior is poor.

## 5. Rescue paths

The one-opening rule, the report-only G1/G2 and year splits, and the ban on later variants are sound with C15. Remaining openings are closed by C5 (conditional tests after REJECTED), C9 (phase B), C13 (CONTINUE for a failed rule) and C11 (added-only cues). Phase B and the forward judge must not be used to argue a NOT_CONFIRMED EN625 upward.

## 6. Exposure and authorisation

Sentence 1 opens the request-12 panel, described as partly exposed, with exact dates and a 12:00–15:30 window, and it excludes NIFTY, C1 and reserved data. That is right once hashed (C4). Sentences 2–4 are adequate with C12 and C17. Sentence 5 must be replaced (C14). Nothing in the proposal opens C1, NIFTY 2023, a reserved date or an unknown-exposure date without a sentence. The planning slip is C3. Reading panel presence counts and futures volume on the 63 exposed dates is acceptable.

## 7. Number of families

Five is acceptable. Four are real. EN629 is nearly filler, since it is expected to be NOT_OPENED, and its registration can stay short. No clearly stronger missing family was found: the considered-and-rejected list in section 8 is fair. EN622 as NOT_OPENED is the owner's call, not the plan's.

## Per-family disposition

- **EN625 — PROCEED_PILOT**, blocking C1–C6, C15, C16, C18. Do not open sealed rows until the freeze is committed and sentence 1 is sent.
- **EN626 — PROCEED_PILOT**, blocking C7–C9, C17. Phase A only after sentence 2.
- **EN627 — PROCEED_PILOT**, blocking C10, C11. Exposed dates only.
- **EN628 — PROCEED_PILOT**, blocking C12, C13. Zero observations today.
- **EN629 — DATA_BLOCKED**, C14.

## ADVICE

- **A1** Put the adverse/ordinary label on every EN166 figure.
- **A2** Say "leaned" only for rules with their own figures.
- **A3** `DOWNLOAD_GUIDE.md:300` is about other downloaders; say the 2019–22 cause is unknown until checked.
- **A4** EN71's 46.4% remains unverified; the definitions differ.
- **A5** The extent of EN136–EN211 on transport dates is confirmed only for EN136, EN146–EN166 and EN171–EN211 source files; not every file was read.
- **A6** "Edge ≤ 0 is strong" is replaced by C5.

## Whole-plan checks

Order is right: EN618, EN619 and EN627 first, EN626 phase A where authorised, EN625 last. EN625 cannot run until C1's loader exists and reproduces EN615. No profit is claimed, and none is qualified here. The ₹30,000 / ₹10,000 contract, no ticket cap, entries only and standard exits are kept.

## Rebuttals and final disposition

No rebuttal round. Conditions are binding as worded; if the planner declines one, the family is REVISE.
