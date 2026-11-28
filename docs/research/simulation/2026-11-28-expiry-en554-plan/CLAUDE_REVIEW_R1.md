# Independent family review — EN554–EN563

**Proposal:** `C:\Users\Urveesh\Desktop\trading-sentinel\docs\research\simulation\2026-11-28-expiry-en554-plan\PROPOSAL.md`
**Proposal SHA256 (as supplied and as recorded in packet.json):** `a661f057f73eb027bab1a605ecad6d47d49c8f94799377301ced917a579a3dfe`
**Base HEAD:** `9a5ecacd9b54bc9046cd25f474a29fad9fe4291d` · **Review date:** 2026-11-28
**Reviewer:** Claude Code family-verifier, model `claude-opus-5-5`, one read-only session (Read/Grep/Glob only). No subagent was launched, so no claim of independent agents is made.

## How the review was performed

**Read:** `.claude/agents/family-verifier.md`; `docs/agents/family-research/{CURRENT_STATE,INHERITANCE,REVIEW_RUBRIC,REVIEW_TEMPLATE,PACKETS}.md`; the plan folder's `PROPOSAL.md`, `packet.json`, `EVIDENCE.md`, `PLAN.md`, `CLAUDE_BRIEF_R1.txt`; the EN553 delivery's `REPORT.md`, `RULES.md`, `EN527.md`, `EN541.md`; `sources49.py` (all); `book49.py` lines 60–340; `witness49.py` lines 1–102; `EN516/quotes46.py` (constants, `at`, `events`, `choose`, `completed_bars`, `ceiling`); `EN516/dispatch46.first_fill`; `EN516/EN548.md`; `EN476-plan/LINEAGE43.md`; `next-ten/REVIEW48.md` (first 80 lines).

**Archived ledger checked:** in `EN527-Q.json` I extracted the full `retest|full|adverse|base` trace (lines 23112–23300). Its realized net of 960,701 paise equals the reported ₹9,607.01. The other seven retest slices were not inspected row by row.

**Not done or unchecked:**
- I could not recompute the proposal SHA256 (no shell). The binding relies on the supplied value matching `packet.json`.
- I did not rerun `deliver49.py verify`, `test49` or the 95-test suite. I rely on the planner's EVIDENCE.md statement for the reruns.
- Not read: the four root guides, `WORKFLOW.md`, `compare49.py`, `study49.py` (beyond constants), `audit49.py`, the Ledger and fee classes, `reactive46.fee_profile`, `delivery49.json` contents, `witness.json`, `CHECKPOINT.md`.
- Not read: the old EN05/10/12/14/18/25/26/28/29/30/34/50/53/57/70 artifacts beyond LINEAGE43 and INHERITANCE summaries. No raw tapes, no S inventory, no Q availability for any new date. Production was not touched.

## Code facts that bind this review

1. **Plain retest semantics (confirmed).** In `sources49.structural`, EN527 accepts the first spot event after the break with a new exchange stamp, a changed trade and `side*(trade-boundary) <= 0` (`sources49.py:190-203`).
   - It buys the first state at or inside the old range edge, inside the 120 s episode.
   - It uses the break-time 1% ceiling (`hold_limit = cross_limit`) and treats the return price as its invalidation (`invalidation = accepted.trade`).
   - No reclaim, resumption or held level is required. The planner's semantic correction is accurate.
2. **Episodes roll and stair-step.** The loop makes at most one break per minute pass, then skips minutes until break+120 s.
   - Each later episode uses a fresh five-minute window ending at the new minute. That window still contains the previous excursion's bars.
   - So a later same-side episode must exceed the earlier excursion's extreme. Levels never repeat by construction.
3. **The archived trace records the return price, not the range edge.** For retest rows, the `boundary` field is the return price; `witness49.py:60` asserts `z["boundary"]==retest.trade`. The original range edge, high/low, ATR threshold and break displacement are not serialized. `witness49.prefix` can rebuild them from the episode ID.
4. **Dated universe is hard-coded.**
   - `quotes46.py:12-19`: `DATE="2026-11-17"`, NIFTY-only instrument filter, `LOT=65`, `TICK=5`, export path bound to `tr01-export-20261118`.
   - Strike step 50 and a 0<offset≤200 OTM window appear in `sources49.menu` and `quotes46.choose`.
   - `LOT` is imported as a constant by `sources49`, `book49.size` and `witness49`.
5. **Sizing.** `book49.size` sizes from ask depth at or below `cue.limit`. For retests that limit is the break ceiling, so a looser ceiling also enlarges full-size lots. The one-lot profile is `min(cap,1)`.
   - I saw no ₹2,500 or three-lot clamp in `size`, `menu` or `replay`.
   - Selection affordability in `menu` uses `ROOM`=₹10,000, not remaining room.
6. **Fill.** `first_fill` takes the first post-arrival quote within the 2 s TTL whose depth at or below the limit covers the units. `witness49` independently asserts the funded packet.
7. **C0.** `book49.manage` sets the stop at net ≤ −35% of premium, the target at net ≥ +50%, and a 480 s horizon from the fill quote, with request flat at 15:13 and the final modeled sale at 15:14. Confirmed boundary needs two distinct adverse index states at least 1 s apart and current full-position value below the entry value.
8. **Archived six campaigns (`retest|full|adverse|base`, 3 s).**

| # | Side | Break | Decision | Lag | Return price | Lots | Exit |
|---|---|---|---|---|---|---|---|
| 1 | −1 | 13:00:44 | 13:01:53 | +69 s | 25449.35 | 6 | TARGET |
| 2 | −1 | 13:07:18 | 13:08:15 | +56 s | 25410.65 | 8 | TARGET |
| 3 | +1 | 13:15:54 | 13:16:51 | +56 s | 25389.70 | 8 | H480 |
| 4 | −1 | 13:27:05 | 13:27:49 | +44 s | 25371.55 | 8 | STOP |
| 5 | +1 | 13:35:45 | 13:35:50 | +5 s | 25394.35 | 5 | TARGET |
| 6 | +1 | 13:43:14 | 13:43:38 | +24 s | 25420.75 | 3 | H480 |

   - The sixth admission is at 13:43:38, so the six-attempt cap binds about 76 minutes before the window ends.
   - At break+120 s, five of six positions were still open; only #2 had already hit its target.

## Per-family disposition

### EN554 — DATA_BLOCKED (money); registration-only stage may proceed
- **Nearest prior:** EN527 (exact), EN549, EN70. This is a genuine new-dates replication, not a parameter change, and it is the most valuable branch.
- **Blocker:** no new eligible Q date is available or authorized. Nov 19 and Nov 23 stay closed. That is a data block, not a trading failure.
- **Hard repairs before the registration counts as "unchanged EN527":**
  - (a) Parameterize the dated inputs (date, underlying, catalogue lot, tick, strike step, export root). Prove the adapter reproduces the Nov 17 EN527 ledgers byte-identically (the retest/break slices of `EN527-Q.json` and the `deliver49` 5,664-row verify) before any new date.
  - (b) Make it NIFTY-only. SENSEX (100-point strikes, different lot) is not "unchanged" and needs its own registration.
  - (c) Pre-declare the replication estimand: per-date paired retest minus first-break net, one-lot primary, both arrivals, plus full-size and fee secondaries. Pre-declare what "no improvement" means.
  - (d) State how the chronological "next ten eligible" handles the reserved Nov 23 NIFTY. If it has Q, it is the next NIFTY expiry: it must neither be silently skipped nor opened without the owner.
  - (e) Record that the six-attempt cap makes the policy effectively "first six setups after 13:00".
- The S bridge is optional, cue-only and approximate, because S seconds lack received tick ordering and depth.

### EN555 — PROCEED_PILOT (count-only, then one paired exposed-date diagnosis)
- **Value:** it addresses the confirmed semantic gap directly (return-inside versus reclaim). This is a different trigger from the EN527 holding-bid/uptick arm (an option-bid confirmation). The EN14/EN30 second-push work differs in data tier and contract.
- **Required freeze repairs:**
  - (R1) B's reclaim threshold. `>0` lets jitter at the edge qualify, so B may be A delayed by one tick. I recommend the same frozen outward test as the break (`> max(.05,.25·ATR)`), or justify `>0` before any count. Report the A→B lag distribution against the arrival delays.
  - (R2) Define C's band top as either the frozen threshold or the realized break displacement `side*(x.trade-edge)`. "Approaches from above" must mean a strictly later observation with signed distance above the band top.
  - (R3) Because the descent passes through the band, C will precede A in almost every A episode. Report C-before-A versus C-only episodes, and state B and C windows as within the original 120 s.
- Changing entry clocks also shifts which setups fit under the binding six-attempt cap. Whole-book changes must be reported separately from paired joins.

### EN556 — REVISE
- **Premise:** the archived ledger does not support "six buys around one excursion". The six alternate sides, and only the pairs (#1,#2) and (#5,#6) are adjacent same-side, each at a new extreme (fact 2).
- **Contrast B** is near-alias for retest-funded episodes. The retest itself already satisfies "observed back inside", and later five-minute ranges almost always differ.
- **Contrast C**'s "one admission per frozen level/side" can never bind under A, because levels never repeat. It is only meaningful as a modification of B.
- **Repair:** replace B/C with one canonical excursion rule before counting. Example: same-side episode k+1 belongs to k's excursion if no received index state between the two breaks reached k's frozen ex-ante midpoint.
- Apply it count-only to the archived funded campaigns (all arrivals and sizes) using the `witness49` reconstruction. Open a single dedup money replay only if at least one funded campaign merges in both arrival scenarios.
- Its likely effect is removing winners #2 and #6, which is descriptive evidence about independence, not a tuning target.

### EN557 — PROCEED_PILOT (count-only; ALIAS_REUSE expected for C)
- **Question mismatch:** A/B/C test price protection and retry admission, not whether the return predicts payoff. The wording must be restated. Buying the same token after the index retraces is mechanically cheaper, and no limit contrast tests the signal's predictive value.
- **Repairs:**
  - B tightens the limit, which also cuts full-size lots (fact 5). Make one-lot paired the primary estimand and report lot changes separately.
  - C differs from A only when the first post-arrival quote lacks full depth. Compute that from the `witness49` "first eligible book" logic. If it never differs in either scenario, record ALIAS_REUSE without money.
- Report each fill against the decision-time ask and the break ceiling. I did not check that headroom.

### EN558 — PROCEED_PILOT (route availability/fill witness first)
- **Value:** a legitimate source×contract contrast.
- **Why EN548's nonfills don't transfer directly:** at the 14:00:01 P21 cue, ATM/ITM failed to fill under their decision ceilings. At a retest, by contrast, higher-delta options have fallen further below their break ceilings.
- **Repairs:**
  - Select all routes with strict pre-break reads (`sources49.menu` uses `strict=True`; `quotes46.choose` uses non-strict `at()`).
  - Define ATM as offset 0 from `round(spot/50)*50` and ITM as −50.
  - Report ceiling headroom per route, since equal 1% rules give unequal effective tolerance.
  - Note that ITM full size is likely one lot, which would make one-lot and full identical for that route.
  - Stop any route with no affordable supported lot before money.
- I did not check Q menu coverage of ATM/ITM.

### EN559 — PROCEED_PILOT (post-hoc, same-date, single level)
- **Mechanism:** EN541's invalidation at the return price sits essentially at the edge, which explains why it cut EN527. C is honestly a one-step looser-level variant motivated by that result on the same date. Label it post-hoc.
- **Repairs:**
  - Serialize the original edge, threshold and break displacement, and assert them against `witness49.prefix`.
  - Fix D as either the frozen threshold or the realized displacement.
  - Define C's level as the more adverse of (edge − side·D) and the return price, so C is never tighter than B and is never already breached at entry.
  - Pre-money witness: count EN541-on-EN527 `CONFIRMED_BOUNDARY` exits whose index stayed between the return price and C's level.
  - No further levels.

### EN560 — PROCEED_PILOT
- **Activation is plausible:** 5 of 6 archived campaigns were open at break+120 s, 48–112 s after the fill.
- **Repairs:**
  - Delete "cancel new entry" for fills after the deadline. An exit family must not change the purchases. Mark them DEADLINE_NOT_APPLICABLE and keep C0.
  - Define "reclaim" as a distinct index state after the accepted return, up to break+120 s, using the same rule as EN555-B.
  - Define the entry liquidation value as `manage.initial_value`.
  - Report EN555-B and EN560-B as one "reclaim matters" hypothesis, not two independent confirmations.

### EN561 — PROCEED_PILOT (lowest priority)
- **Activation is certain** on three archived target exits, but this is a paired path anecdote on one date.
- **Repairs:**
  - B's projection uses the serialized range edge plus side·(high−low) and needs a post-fill crossing.
  - Its result is descriptive only. It may change a decision only by registering B/C, regardless of their Nov 17 sign, as secondary paired-exit arms on EN554's future buys.

### EN562 — PROCEED_PILOT (synthetic first)
- **Value:** retained state means the 1 s/10 s schedules cannot miss events, only delay them, so this is a decision-latency and implementation feasibility study.
- **Repairs:**
  - Define latched versus still-valid semantics: does the cue fire at the check if the index is already back outside?
  - Use the then-fresh quote under the original ceiling.
  - Cancel a latched cue when the check falls after break+120 s, and count those cancellations.
  - Its 12 phase panels must be counted against the variant/ledger cap.
- Report the median and worst phase, never the best. Do not treat this as a live cadence change.

### EN563 — SUPPORT_BLOCKED (integration); count-only Nov 17 collision ledger permitted
- **Prerequisite:** at least two new funded EN554 dates and a frozen P21 Q adapter are absent.
- **Repair:** state whether the six-attempt cap is shared across sources. On Nov 17 the retest exhausts six attempts by 13:43:38, before P21's 14:00:01 cue, so a shared cap fully displaces P21. The collision ledger must report this along with shared FIFO room.
- Whether the P21 adapter preserves P21's inputs is unchecked.

## Issue table

| # | Fam | Severity | Finding | Required repair |
|---|---|---|---|---|
| 1 | 554 | HARD | DATE, LOT, TICK, strike step, NIFTY filter and export root are hard-coded (`quotes46`, `sources49`) | Parameterized dated adapter with a byte-identical Nov 17 reproduction; NIFTY-only |
| 2 | 554 | OWNER | Reserved Nov 23 NIFTY may be the next chronological eligible date | Owner-gated rule in the registration |
| 3 | 554 | REPAIR | Replication estimand and "no improvement" undefined | Pre-declare the paired per-date estimand |
| 4 | 559–561 | HARD | Trace `boundary` is the return price; range edge, threshold and displacement not serialized | Serialize and assert against `witness49.prefix` |
| 5 | 555 | REPAIR | Reclaim `>0` is a jitter alias; band top and "from above" ambiguous | Fix definitions before counts |
| 6 | 556 | HARD | Premise weak; B/C aliases by construction | Canonical-excursion count ledger first |
| 7 | 557 | REPAIR | Question mismatch; B changes lots; C likely alias | Restate; one-lot primary; alias check |
| 8 | 558 | REPAIR | Strict-selection mismatch; headroom scales with delta | Strict reads; report headroom |
| 9 | 559 | REPAIR | D undefined; level could be breached at entry | Adverse-of rule; post-hoc label |
| 10 | 560 | HARD | "Cancel new entry" breaks identical purchases | Not-applicable rule instead |
| 11 | 562 | REPAIR | Latched versus still-valid semantics undefined | Define; count expiry cancels |
| 12 | All | HARD | Listed contrasts are about 25 variants / about 300 ledgers versus the stated 24 / 288 | Publish an allocation table within the cap, or amend the cap explicitly |
| 13 | All | REPAIR | Exposed-date results are in-sample to the lead's own date | Carry activated arms forward as pre-registered EN554 secondaries; never choose by Nov 17 P&L |
| 14 | 563 | REPAIR | Shared six-attempt cap semantics undefined | Define and report the P21 displacement |
| 15 | Review | LIMIT | Hash not recomputed; tests not rerun by the reviewer | Run `check_agents.py` and a SHA check on save |

## Whole-plan checks

- **Budget:** the shared 30,000 wallet / 10,000 session contract is consistent with the inspected `size`, `menu` and `replay` paths. I found no candidate ticket or lot clamp there; the Ledger and fee internals are unchecked.
- **Families and scope:** no family is omitted and no Cartesian mixture is proposed.
- **Independence of evidence:** EN555-B and EN560-B share one hypothesis. Everything in EN555–EN562 uses the single exposed date.
- **Dependencies:** open EN555/556/557 count stages first; then EN558–EN561 only after their pre-money difference witnesses; EN562 synthetic first; EN554 is registration-only; EN563 is a collision ledger only.
- **Scope of any proceed verdict:** it means worth that bounded research only. It is not a qualified successor, not a profit expectation, not authorization to score unopened or reserved data, and not a deployment decision.

## Rebuttals and final disposition

- Round 1; no rebuttal yet. The planner may contest #6 or #12 with counts or source evidence.
- Any change to the proposal requires a new SHA and a new review binding. This review covers only `a661f057…3dfe`.
