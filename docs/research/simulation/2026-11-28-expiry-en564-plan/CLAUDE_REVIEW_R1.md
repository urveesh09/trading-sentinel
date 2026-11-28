# Independent family review: EN564–EN573 planning packet

**Proposal:** `C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation/2026-11-28-expiry-en564-plan/PROPOSAL.md`
**SHA256:** `e83467645b6d7cf11b514183dc86d69e6da0f54a230e18365a5170286e381a2d`. This is the owner-supplied value, and it matches `packet.json` `document_sha256`. I did not recompute it, because I have no shell.
**Base HEAD:** b8b523ad. **Date:** 2026-11-28.
**Reviewer:** family-verifier, claude-opus-5-5, persistent session 6286b6c6-1a92-432c-8e4c-aad5d79a4a77 on the claude2 account.

## How the review was performed

**Mode.** Read-only: Read, Glob and Grep only. No shell, edits, scoring, outcome access, exports, subagents or commits. This is a planning review. It is not the missing EN554–EN563 family-validator verdict, and not a PASS for any implementation.

**Scope.** Ten new IDs, EN564–EN573. The five carried slots (EN554, EN555, EN561, EN562, EN563) are unchanged old designs and keep their saved R2 review and pending stages. I did not re-verify them and have not rescored them.

**Read in full:**
- PROPOSAL.md (543 lines), EVIDENCE.md and packet.json.
- Shared engine: README.md, CHECKPOINT.md, bar_replay.py and bars.py.

**Read narrowly:**
- `engine.py`: Settings and Intent (lines 1–70).
- `workflow.py`: arm_callbacks and execute (lines 100–208).
- `evidence.py`: Calendar defaults (grep).
- `source554.py`: generate, opposite_at, warmup and band_state (lines 88–127 and 125–299).
- EN554 CHECKPOINT controller-check limitations (lines 355–386).
- `metadata_inventory.py` query, and the presence and row counts in `metadata-presence.json`.

**Nearest-prior reading:**
- ANATOMY4 EN30, EN31 and EN32 (lines 136–170).
- LESSONS23 head and EN241/EN243 gate lines.
- LESSONS26 EN275 lines.
- LINEAGE43 lineage table and retirement list.

**Workflow and guides:**
- TESTING_PLAYBOOK token-budget section, REVIEW_TEMPLATE, the PACKETS review schema, and the WORKFLOW verdict table.
- Root guide prefixes (about 25 lines each) of SYSTEM_GUIDE, NEXT_AGENT_PLAN and HANDOVER_CHECKLIST: shared-replay block and EN554 controller block.
- Planner toml: shared-engine instruction, via grep only.

**Planner execution, not mine:**
- 27 shared mechanics tests.
- Metadata-only presence scan: 151 NIFTY and 127 SENSEX dates.
- Engine PASS (ecf9a087) and 24-book parity, as recorded in the CHECKPOINT.

I ran none of these.

## Issue table

| ID | Sev | Families | Finding (evidence) | Exact repair |
|---|---|---|---|---|
| V1 | HIGH | R-S shared; directly EN565, EN569, EN573; EN570 blocked | **Sparse historical menus.** `metadata-presence.json` shows 546k–806k same-expiry 1s option rows only on NIFTY 2026-10-27, 11-03, 11-09, 11-17 and 11-23, and SENSEX 11-05, 11-12 and 11-19. Every other date has under 100k rows, roughly 17k–57k. Nov17 had 42 series (README) in about 712k rows, so sparse dates hold only about 2–3 full-session series. That is consistent with "opening-ATM only", but it is an inference from row counts, not certified. On roughly 270 dates, "nearest observed" therefore means "the opening strike at whatever moneyness the afternoon drift produced". Moneyness then confounds the time-of-day contrast (EN573). It also confounds retest versus opposite (EN565, EN569): the main right can be deep ITM while the opposite is deep OTM. | Before counts, add a causal admissibility band to R-S. A right is eligible only if its nearest observed strike lies within ±2 *dated* strike increments of the then-known index close; otherwise UNAVAILABLE_MENU, counted. Report menu class (dense versus sparse) and the signed-moneyness bucket for every result. Do not fit the band. Batch E produces a count-only census of the menu class per date. |
| V2 | HIGH | EN565 opposite arm; EN569 main contrast | **Opposite ceiling frozen at break time.** By the return, the opposite premium has typically risen by about delta×K. By the failure clock it has risen by about delta×2K or more. Both usually exceed the 1% room plus one slippage tick, so the opposite arm structurally fails to fill or fills only after an adverse bounce. The archived Q control `opposite_at` (`source554.py:115-119`) priced the opposite from its quote at the *action* clock. | Keep the opposite token frozen from the original selection. Set its ceiling to its own fresh close (≤5 s old) at the decision clock ×1.01, rounded down to the tick. For EN569, use the same rule for both arms. Report ceiling refusals per arm and scenario. |
| V3 | HIGH (feasibility) | All S families; SENSEX especially | **Strict-complete aggregation.** The README real-data check found SENSEX 2026-11-05 had only **79** strict-complete 60 s index bins through 15:00; NIFTY 2026-11-17 had 344. The engine drops any incomplete bin (`bars.py:176`). R-S needs eleven consecutive complete minutes; EN566 needs 300 and 660 consecutive complete seconds; EN572 needs eleven minutes. SENSEX may be near-zero, and historical NIFTY index coverage is unknown. | Before counts, predeclare one uniform coverage rule. Strict is primary. The fallback is a declared partial-bin rule: a minimum number of native seconds per minute, no internal gap over 5 s, and retained `leaves` and `last_source_end`. Choose from counts only, never from P&L, and report per index. This is not a causality defect. |
| V4 | MED | R-S; EN566 | **Range staleness.** With a 1 s availability lag, a selection at hh:mm:00 using bars "ending ≤ t−1 s" excludes the minute that just completed. The range is then a minute staler than in the Q generator, whose warmup appears to include the minute ending at `now`; EN564(C) should confirm this. Breaks during the excluded minute can be missed as "no crossing". EN566's 300 s window ends at t−1 s, so its contrast mixes refresh cadence with a range about 59 s fresher. | Schedule R-S selection at phase 1 (hh:mm:01). EN566 then nests R-S exactly at minute-aligned refreshes. Otherwise, state the joint confound explicitly. This is a fidelity choice, not a hard defect. |
| V5 | MED | All S; differential for opposite and OTM rights | **Hidden 1 s freshness filter at entry.** `bar_replay.simulate` refuses entry unless the token's latest bar ended within `feature_seconds` of availability (lines 68–71). With a 1 s feature width, that means the option must have traded in the last available second, stricter than R-S's declared 5 s. Exit marks have a similar roughly 1 s freshness rule (line 144); stale seconds skip stop and target checks. | Declare both rules in the freeze. Count `NO_FRESH_COMPLETED_OPTION_BAR` per arm and right in the waterfall. Do not relax them privately; any change needs an opt-in engine extension. |
| V6 | MED | EN565 first-break control | **Break arm is adverse-selected.** The break-time 1% ceiling, plus next-open pricing at 1–3 s plus one tick, means the break arm fills mainly when the option stalls or dips after the break. The control is tilted toward failed breaks, which favors the retest by construction. | Report the break fill rate and ceiling refusals per scenario. Make no "retest beats breakout" claim unless this disclosure accompanies the common-episode comparison. |
| V7 | MED | EN569 | **Failure window undefined.** "While the episode is valid" has no horizon, and the anchor is unspecified. | Failure must occur no later than break+120 s and before 15:00. The gap rule ends the episode. Anchor is the break clock. One intent per episode. |
| V8 | MED | EN573 | **Calendar is session-level.** The calendar lives in the session manifest (`evidence.Calendar` defaults to entry_open 13:00), and `bar_cues` requires `first ≤ entry_open`. "Reused afternoon R-S" under a 09:30 calendar is a different scored object unless shown identical. | Use one 09:30–15:00 calendar with windows enforced in the policy. Prove the afternoon arm's cue and intent stream hash equals the common R-S reference, or label it a separate reference. The window-versus-moneyness confound is handled by V1. |
| V9 | MED | EN571 | **Exit callback lacks paid cost.** The exit callback receives `(view, intent, entry_open_clock)` only (`bar_replay.py:151`), and BarView exposes no tariff. Arm B ("marked net > paid cost") would need a private fee re-implementation. Separately, LINEAGE43 retires "early profit taking", and the proposal does not address that. | As part of the opt-in S matched-purchase extension, add tested access to position premium and fees in the exit callback. State the reopening basis: an index-state stall trigger plus a positive-net condition is a different action contract from a fixed early target. |
| V10 | MED | EN567 | **Gaps bias the partition.** Missing seconds push episodes into the complement, so acceptance correlates with data density. | Use a three-way partition: ACCEPTED, NOT_ACCEPTED_COMPLETE and UNDETERMINED_GAP. The complement is NOT_ACCEPTED_COMPLETE only; report UNDETERMINED separately. |
| V11 | LOW | EN568 | **0.60 gate is not independent.** It was picked among 0.50, 0.55 and 0.60 in EN241/EN275 on overlapping 2023–2026 exposed expiries (LESSONS23 lines 39 and 58; LESSONS26 lines 16–18). EN275 also lost on SENSEX, and a one-minute delay turned the trend books negative (LESSONS26 line 31). | Cite EN275's exact formula and source line to claim identity. Report each index separately and label the gate as inherited exposed selection. |
| V12 | LOW | EN572 | **Uncited priors.** The retirement list ("short-horizon aggregate-candle prediction") and the EN30 lesson (after a burst, the next direction was a coin toss on fresh data) are not cited. The "new direction" side is defined only by implication. The six-intent cap will concentrate events near 13:00. | Add the reopening basis: a native 1 s hysteresis event with symmetric paired arms at identical events and contracts. Define the continuation side explicitly. Report the distribution of event clocks. |
| V13 | LOW (gate) | All S money | **No dated lot table.** The table is not reconstructed (EVIDENCE.md lines 77–82). The fee proxy is constant across 2024–2026 despite statutory changes. | Make the dated lot and tick table, with circulars cited per expiry, a batch-E deliverable that gates S money. Keep the fee as a declared proxy and report break-even cost. |
| V14 | LOW | Carry scope / sequencing | **Ambiguous ordering.** §5 orders A–D before E. However, EN564 and count-only work depend only on the PASSed engine (b8b523ad), not on EN555–EN563 validation. Also, 278 presence dates include two reserved dates, so at most 276 are eligible. | State that batch E may run independently of A–D. New-family money waits only on E, unless a specific dependency is named. Correct the ceiling note to 276. |

**No hard causality defect found.** The engine's views use completed and available bars only (`bars.py:183-185, 225-229`). Option registration uses first bar end plus lag. Fills use a later bar's open with volume above zero (`bars.py:187-193`, `bar_replay.py:87-92`). Fresh policy closures are created per session and arm (`workflow.py:162-169`). The hard items above (V1, V2) are identification and control defects, not lookahead.

## Per-family disposition

### EN564: PROCEED_PILOT (infrastructure only)

- **Stage that may proceed now (batch E):**
  - (A) Reuse the recorded 24-book Q parity.
  - Build the opt-in per-intent not-after deadline in both dispatchers, with the listed tests. Then re-run the 27 tests and the 24-book parity in a separate `engine:` commit.
  - A count-only census per date: exposure, index coverage under V3's rules, menu class and moneyness (V1), and dated lot and tick (V13).
- **Waits for the focused revision:** (B) the R-S freeze and (C) the Nov17 S/Q prefix diagnostic, until V1–V5 are fixed in the R-S definition.
- **Closest prior:** EN554 rules and controller checks; EN527/EN541 parity.
- **Value:** it removes per-round engines. It establishes no alpha.
- **Note:** the deadline extension binds only for returns in the last few seconds of break+120 s or near 15:00. It is cheap and correct, not a power issue.
- **Hard versus preference:** none hard. Folding V4 (phase 1) into (B) is a preference.

### EN565: REVISE

- **Why:**
  - The opposite control is structurally unfillable as written (V2).
  - The opposite and moneyness comparison is confounded on sparse-menu dates (V1).
  - The break control is adverse-selected (V6) and needs disclosure.
- **The R-S arm itself is sound.** Its break, return, refractory, 120 s and gap rules match the `source554.generate` shape (break at prior ≤K and current >K; return at signed distance ≤0 with a price change; at most `min(break+120, 15:00)`), with declared S differences.
- **Closest prior:** EN527, EN14 and EN30. EN30's development advantage collapsed to a random-side null on fresh data, which is a strong caution for any retest-direction claim.
- **Repair:** V1 band plus stratification; V2 action-clock opposite ceiling; V6 reporting; V3 coverage rule.
- The count-only census may run in batch E meanwhile.

### EN566: PROCEED_PILOT (count-only first)

- **Value:** a clean source-timing question. The gates (unique excursion IDs, ≥3 dates and ≥10 changed episodes, retire if duplicates) are honest.
- **Feasibility risk:** 300 and 660 consecutive complete seconds may be unattainable on SENSEX (V3).
- **Repair:** adopt V4 phase 1 so the 10 s arm nests R-S at minute refreshes, or state the cadence-plus-recency confound. Report how much contract reselection alone changed. A preference, not a hard defect.

### EN567: PROCEED_PILOT (count-only first)

- **Value:** the arm is a pre-return partition of R-S episodes, distinct from EN555's post-return reclaim and EN202's adds. It is cheap, since R-S fills are reused for matched episode economics.
- **Repair:** V10 three-way partition. Apply the per-complement count gate.
- **Falsification:** as written. No 2, 4 or 5 s search.

### EN568: PROCEED_PILOT (count-only first)

- **Setup:** the context is frozen at the break from eleven known minute closes, with a zero denominator treated as not-trend. That is causal.
- **Repair:** V11, inherited exposed selection of 0.60, per-index reporting, and an exact formula citation.
- Within-episode partition, so V1 needs stratified reporting only.

### EN569: REVISE

- **Why:**
  - The opposite arm at the failure clock with a break-time ceiling is structurally nonfillable (V2).
  - The validity window and anchor are undefined (V7).
  - The opposite-versus-continuation contrast is moneyness-asymmetric on sparse dates (V1).
- **Closest prior:** EN31. Accepted reversal occurred once in 248 afternoons; the blind flip was a coin toss.
- **Repair:** V2, V7 and V1.

### EN570: DATA_BLOCKED (count-only menu census allowed)

- **Why:** the route contrast needs at least two observed strikes per right near spot. The row counts imply this exists only on the exposed dense dates: NIFTY 10-27, 11-03, 11-09 and 11-17, and SENSEX 11-05 and 11-12, subject to their exposure status. On the remaining roughly 270 dates, all three routes alias or are unavailable.
- **Next action:** in batch E, count distinct-token common episodes per route on exposed dense dates. If there are ≥3 dates and ≥10 episodes, reopen as a dense-date pilot with its claim limited to Oct–Nov 2026. Otherwise record it as DATA_BLOCKED.
- **Prior:** EN32 found ATM/ITM cut losses but still lost, and fundability was a binding constraint.

### EN571: PROCEED_PILOT (after the extension)

- **Gated on:** the opt-in S matched-purchase evaluator with cost access (V9) and its parity tests.
- **First stage:** causal action-witness counts on funded R-S purchases, without reading hypothetical P&L.
- **Repair:** V9, including the explicit reopening statement against the LINEAGE43 "early profit taking" retirement.
- **Stop rules:** as written. No stall or trail sweep.

### EN572: PROCEED_PILOT (count-only first; expect null)

- **Design:** symmetric paired arms at identical events and contracts, with ceilings from the current fresh close for both, so V2 does not apply. The falsification is cheap and the retire rule is honest.
- **Priors:** strongly negative (EN30, EN60, EN437).
- **Repair:** V12. Seeding at 12:50 is supported (`first ≤ entry_open`), but warmup is subject to V3.

### EN573: REVISE

- **Why:**
  - On sparse-menu dates, morning contracts are near the opening ATM and afternoon contracts have drifted, so the window contrast is mechanically confounded with moneyness (V1).
  - Reuse of the reference under a different calendar must be proven (V8).
  - Morning warmup and coverage are unknown (V3).
- **Repair:** V1 band, V8 single calendar plus identity proof, V3.
- The all-day shared wallet and six-intent design is otherwise correct for the engine (`bar_replay.py:60-61, 77-86`).

## Whole-plan checks

- **Shared risk:** ₹30,000 own cash and a ₹10,000 shared all-in allowance. No ₹2,500 ticket or lot clamp; the engine's one lot is a declared evidence limit. One position, six admitted intents including nonfills, 60 s cooldown and prior-anchor rejection are all enforced by the engine. Each arm and date has a standalone wallet with no portfolio sums.
- **Policy budget:** 18 new policies plus 1 reference reconcile exactly. The ceiling is 19×278×6 = 31,692 (eligible dates at most 276).
- **Count stage:** the engine `count` returns raw cues only (`workflow.py:174-176`). The eligible, fundable and refusal waterfall must be built by policy-side counters and tested.
- **Batching:** batches of at most three families are consistent with the playbook.
- **Data integrity:** no omitted family, and no duplicated evidence presented as independent. Exposed 2024–2026 dates are screening evidence, not fresh.
- **Dependencies:** EN565–EN573 money depends on batch E plus the focused revision (V1–V5, V13). EN571 also depends on the V9 extension. EN570 depends on the dense-menu census.
- **Carried families:** I did not re-read `claude-review-r2.json` this turn; its R2 verdicts stand as saved. From the narrow `band_state` read: it returns the first in-band [0, K] state after any earlier post-break state above K, and ignores states below the edge. Whether a touch after a plain return is admissible is the validator's ruling, not this review's.
- **Scope:** every proceed verdict here is research or pilot scope only. It does not mean a profitable successor, a guaranteed return, validator PASS or deployment authorization.

## Unchecked

- SHA256 not recomputed.
- No tests, parity, counts or metadata scan run by me.
- Exposure registers not read.
- Historical index 1 s coverage unknown beyond the two README samples.
- The sparse-menu reading is an inference from row counts.
- Dated lot and tick table, and fee formula and rates.
- `capital.py` and `audit_bars` not read.
- EN241/EN275 gate source code.
- Sources for EN437, EN60, EN44, EN531, EN421–435, EN304/305, EN476/502, EN244/536 and EN202 not inspected.
- CURRENT_STATE, INHERITANCE and REVIEW_RUBRIC not re-read this turn.
- The atlas prefix not re-read.
- The planner toml was grepped only.

## Rebuttals and final disposition

This is the first review of this hash. One focused revision is available. V1, V2 and V7 are the load-bearing items for EN565, EN569 and EN573. V3 is a count-stage feasibility item. The rest are specificity or disclosure items that may be folded into the revision or the freeze. No authorization, holdout or risk escalation is needed: no reserved dates are used and the risk contract is unchanged.

Current proposal SHA: e83467645b6d7cf11b514183dc86d69e6da0f54a230e18365a5170286e381a2d.
