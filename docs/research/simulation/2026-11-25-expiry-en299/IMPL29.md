# EN299–EN313: implementation plan, clarifications and deviations (Dev only)

**Request.** The owner asked for the audit agent's EN299–EN313 proposal (`629a6d4b`; [FAMILIES29](../2026-11-24-expiry-en299-proposal/FAMILIES29.md), [PROTOCOL29](../2026-11-24-expiry-en299-proposal/PROTOCOL29.md), [FINDINGS29](../2026-11-24-expiry-en299-proposal/FINDINGS29.md)) to be implemented correctly and comprehensively, with honest learnings whether the families fail or succeed.

**Scope.**
- 15 families, 95 primary cells (the proposal's stable IDs), plus named controls and 15 exact archived references.
- Cohorts: 197 NIFTY and 63 SENSEX minute expiry afternoons, plus the chronological BOTH account where a family needs it. All of these dates are exposed development history.
- No new data, recorder exports, Production, runtime, normal F&O, configuration or migration change. Nothing is pushed or deployed.

## Files and contracts

| File | Role |
|---|---|
| `round29.py` | Imports the immutable round-27/28 objects |
| `families29.py` | Registry and effective settings |
| `signals29.py` | Plan maps built from the archived components |
| `hooks29.py` | Every new mechanism; the identity when settings carry no `r29` |
| `make_engine29.py` → `engine29.py` | 17 counted exact edits on the frozen `engine27.py` (`engine-changes29.json`) |
| `oi29.py` | EN87's frozen open-interest reading |
| `run29.py` | Parity, calibration, phase zero, freeze, the single score |
| `test29.py` | Mechanics tests |
| `verify29.py` | Independent ledger rebuild |
| `stress29.py` | Stress panel and archive restore |
| `evaluate29.py`, `report29.py` | Evaluation and reports |

**Comparators.**
- L = EN275:0005 (`REF28:L`).
- C = EN287:0004, the archived `signals27.pays` gate (two minutes, hurdle 1.5).
- A = EN298's one paid lot (the `hooks25.add` path).
- P21 = `REF28:P`.
- LEASE_V2 portfolio = corrected EN292 (`EN292:000{2,4,6}:LEASE_V2`).

Every reference row is run through engine29 and must equal its archived ledger byte for byte. Identity cells (an `r29` key, but no feature active) must equal their reference money-exactly.

**Acceptance before the freeze.**
- `parity29.json` PASS.
- `test29.json` PASS.
- `calibration29.json` and `phase0-29.json` hold counts only.
- The freeze commits sources, receipts, registry and effective settings.

**Acceptance after the score.**
- `verify29.py` independently rebuilds every ledger.
- The stress panel and archive restore run.
- Reports carry per-index/year tables, the continuous 2026 wallet for each fill model, best-two-day removal and changed-campaign anatomy.

**Rollout / rollback.** Research files only. Rollback means reverting these commits through Git. Nothing outside this folder (and the shared-doc sections) changes.

## Pre-freeze exposure disclosure

During integration a smoke run printed adverse NIFTY totals for 12 configurations:
- REF29:L, EN302:0001, EN299:0005, EN301:0001, EN306:0001, EN310:0001, EN304:0001;
- EN305:0001, EN309:0001, EN303:0001, EN311:0003, EN308:0004, REF29:V2.

This broke my own freeze-then-score rule. **No rule, threshold, grid, control or registry entry was changed after it.** Every later source change before the freeze was a mechanics fix found by tests, listed below. From that point all pre-freeze steps printed counts only.

## Clarifications (fixed before the freeze, with reasons)

1. **EN299 concurrency.**
   - At most two live campaigns, at most one per stream (P21 = P, L = N). Two P21 campaigns at once would change P21 itself, not test cross-stream capacity.
   - A pending initial buy occupies its stream's slot.
   - The daily limits are inherited from EN292 OWNED_TWO_EACH: two intents per stream, four in aggregate.
   - In two-campaign arms:
     - the five-minute post-close cooldown is per stream;
     - one campaign's pending sale does not block another stream's entry (exits are still decided first in the bar);
     - additions run after the bar's entries, through a try/finally around the entry section, so every `continue` path runs them.
   - One-campaign cells (EN299:0001–0003) carry no concurrency block and are exact identities of LEASE_V2.
   - **Inherited, retained in both arms:** the EN292 stream quota (`hooks27.quota_cap`) lapses from 14:30. The proposal wording ("never borrowed") is stricter. Keeping the archived rule avoids confounding concurrency with a quota change. It is disclosed here and in the reports.
2. **EN300 retained signals.**
   - **Base.** The EN299 one-campaign control at quota 5,000, the central quota.
   - **What is queued.** A plan is queued only when the entry is blocked by a live or pending campaign or a pending sale, or (in TWO_ACTIVE) by own-stream occupancy. The newest plan per stream is kept; replacements are logged.
   - **One reconsideration.** At the first bar with free capacity within the TTL, checked in order:
     - the campaign limit;
     - drift ≥ −k·σ from the signal close;
     - the 10-minute index/futures direction still agrees;
     - the inherited admission;
     - a contract from the signal bar's own quotes;
     - the 1% limit frozen from the signal-bar ask (never rebased);
     - then the normal cash/fee/quota checks in `submit`.

     A failure drops the signal, labelled THESIS / ADMISSION / NO_CONTRACT / CAMPAIGN_LIMIT, and a price refusal at send drops it too. It never retries.
   - **Cooldown bypass.** The retained signal ignores the post-close cooldown. With a five-minute cooldown and TTL ≤ 3 minutes, honouring it would make the family inert by construction. The signal also predates the close.
   - **NO_DRIFT** skips the drift and direction checks.
3. **EN301 scouts.**
   - **Detector.** Scouts are h2-only, TREND-routed events (EN295's independent detector; any bar with a canonical h3 plan is strict).
   - **Size, limit and lease.** Initial cap = scout cap, L's 1% limit. The lease runs from the scout's fill.
   - **Daily slots.** Scouts and strict entries each have their own two-per-day count (`campaign_limit24` = 4), so scouts cannot use up L's slots.
   - **Cooldown.** A strict entry is not blocked by the cooldown of an unpromoted scout's close, which keeps canonical h3 available after a scout veto.
   - **Promotion.** A same-side strict plan, while the scout is open with no queued exit, removes the lease. A due exit wins the tie, because a pending sale skips the gate.
   - **ADD_ONE.** One lot at the existing add price policy (ask × (1 + chase)). Requires net ≥ 0 and a campaign reservation ≤ 5,000. An opposite strict plan is blocked as usual.
4. **EN302.** Identity cells are the archived L / C / A ledgers. The two interaction cells are EN298's settings with EN287:0004's plan filter, both exact archived functions.
5. **EN303 cushion.**
   - **Check at the first trigger.** Evaluated once, on close-based bid/ask proxies: buy one lot, then liquidate everything at the bids.
   - **Cost model.** The added lot is its own tranche and is sold by its own order, as the engine sells it.
   - **Re-check at the fill.** Uses the actual fill price and the fill bar's open-based bids; a failure means no add.
   - **Fills.** Minute fills are all-or-nothing per order; there are no partial fills to keep.
6. **EN304.**
   - Arms when the anchor's observed peak reaches twice its fill.
   - Then, on each completed minute, it reads `d × (close[i] − close[i−W])`.
   - It needs two consecutive readings ≤ 0 and a positive executable net.
   - One bank, `floor(open × fraction)`. A one-lot half is UNAVAILABLE and the position stays a native runner.
   - TIME control: the same fraction W + 1 minutes after arming, a structural delay fixed before money.
7. **EN305.**
   - **Activation.** Age ≥ 8 minutes and bid ≥ 1.5 × fill.
   - **Fit.** OLS of 10 completed option-close changes on index-close changes (≥ 8 valid, positive denominator, else UNKNOWN). Drift = min(0, median residual); σ = residual standard deviation.
   - **Forecast and bound.** Prediction = H × (β × three-minute index slope + drift). Bound = (prediction − u·σ·√H) × quantity − the incremental sale-fee difference. The buy fee is sunk.
   - **Exit.** Two successive negative bounds request a full exit. UNKNOWN resets the count.
   - **FIXED_HOLD.** Exits H minutes after activation.
   - **DOUBLE_CHARGE.** Subtracts a full round trip; it is a diagnostic, never a nominee.
   - Every reading records the naive past-mean forecast, so action disagreement and forecast error can be measured.
8. **EN306.**
   - **Cues.** Canonical h3 raw events while the router is UNCERTAIN. The latest same-side cue is used at the first later transition into TREND within the TTL, if the 10-minute direction agrees. Opposite or disagreeing cues are dropped at that transition.
   - **Anchors.** ORIGINAL_CUE takes its contract and 1% limit from the cue bar's quotes. GATE_CONFIRMATION builds a new plan at the transition and must pass the EN287 gate.
   - **Slots.** The AUX stream runs with two concurrent campaigns, one per stream, and one AUX campaign per day; L keeps its own two.
   - **Controls.** NO_TRANSITION takes the first agreeing bar within the TTL. The matched delayed canonical decision is L's own entry+1 arm.
9. **EN307.**
   - **Frozen reading.** EN87's per-day threshold and basket come from `signals8.prepare` on EN87's own books, which are the same 197 tapes; S is hash-identical on every day (test). The reading is taken at the scout's actual send with its actual contract.
   - **Rules.** REQUIRE_AGREEMENT: d·S > q. VETO_OPPOSITION: d·S ≥ −q. UNKNOWN (no threshold yet, fewer than three valid pairs) admits no scout. SENSEX is NOT_APPLICABLE.
   - **Random control.** RANDOM_VETO vetoes at the share measured in counts-only calibration.
10. **EN308.**
    - **Quantity.** PLANNED_SIZE solves the engine's own quantity: cap, cash, fee reserve, 20% participation.
    - **Gate.** Cost = spread × quantity + one buy-order fee + one sell-order fee for that quantity; a refusal means no order.
    - **Fill-time reductions** are kept with their real costs (partial-fill semantics).
    - **ONE_LOT** is the archived `pays` at hurdle h in the plan map. Hurdles 1 and 1.5 equal archived EN287:0003 / 0004; hurdle 2 is new.
11. **EN309.**
    - **Evidence at send.** The send-time evidence is the last completed bar before the fill bar.
    - **Zero delay.** No new information exists before the send, so cells are structurally identical to L. This is tested and labelled, not presented as precision.
    - **Delay arms.** Judged at one- and two-minute send delays, ordinary and adverse.
    - **Rules.** "Futures contradict" means any adverse futures change since the decision. REDUCE_TO_ONE cuts the order to one lot.
    - **Random control.** RANDOM_CANCEL cancels at the calibrated share.
    - QUOTE_LIFECYCLE evidence is UNAVAILABLE.
12. **EN310.**
    - **Core.** EN297:0002.
    - **Banked.** Proceeds − sale fees − the pro-rata premium and buy fees of the lots sold by the actual DOUBLE_HALF27 sale.
    - **Budget.** min(25% of banked, cap, room, free cash).
    - **Contract.** One lot of the nearest listed further-OTM strike (1–4 steps) with a fresh bid whose full reserve fits, at a 1% limit.
    - **Exits.** OWN_PREMIUM_STOP sells the satellite alone at its inherited premium stop. Both arms exit with the campaign's terminal exit.
    - **Controls.** CORE_CONTRACT spends the same budget on the core contract. A one-lot core is labelled no-half.
    - EN65's bank-and-rebet comparison runs on an older engine and is cited, not rerun.
13. **EN311.**
    - **Strike.** Adjacent strike K − d·step (nearer) or K + d·step (further), at the existing add price policy.
    - **No fallback.** A missing, stale or unaffordable strike means no add.
    - **Common-affordability view.** The availability of all three candidates is recorded at every trigger.
    - **Stops.** Per-tranche ADD_STOP25 from the archived path.
    - EN311:0002 (SAME, 2,500) must equal EN302:0006 money-exactly, which proves the add replica.
14. **EN312 / EN313.**
    - D = min(10,000, cash // 3, ⌊α × max(cash − F, 0)⌋), with F the PROTECTED nondecreasing floor; α = 1 is exactly risk21 PROTECTED (test).
    - Independent sessions use the same controller at the 30,000 start, i.e. 8,000 × α.
    - LEGACY comparators: L (2,500), EN293:0003 (5,000) and a new 1,250 control.
15. **UPFRONT_PLUS1_V2** (`REF29:V2`, `REF29:V2_COST`).
    - q is solved at the initial cap; q + 1 must fit within 5,000, the remaining room, free cash and 20% participation. Otherwise the trade is INFEASIBLE and no order is sent.
    - If q + 1 shrinks at the fill, there is no fill.
    - The old trimming control is never overwritten.
16. **Scoring.**
    - run22's contract unchanged, plus a catastrophe continuous wallet for round-29 rows and EN309's delay arms.
    - Add-delay arms are now exercised for rows with paid adds; references keep the archived flag for byte parity.

## Not implemented / unavailable

- **QUOTE_LIFECYCLE evidence for every family.** No recorder export was authorized, and the only exported depth day (17 Nov) has no qualifying L trade. Everything is MINUTE_PROXY.
- **Sub-minute cancel/fill races and partial fills.** Not representable on minute bars.
- **Native one-second days.** Not scored this round; no family's primary question needs them except EN309, whose quote evidence is missing.
- **EN310's EN65 comparison.** Cited, not rerun.

## Amendment 29b: score attempt 1 aborted on a mechanics bug (before any ledger was read)

- **What failed.** The first `run29.py score` (head `0dcebf75`) aborted with `KeyError: 'mult'` in EN300. `hooks29.frozen_pick` tried to re-pick a retained P21-stream signal, but P21's plans already carry their contract. The engine itself only picks raw plans without one.
- **What was kept.** The partially written ledgers (`_local/score29-failed1`), the log (`_local/score29-failed1.log`), the started receipt and the first freeze (`_local/freeze29-attempt1.json`). None of those ledgers was read.
- **The fix.** `frozen_pick` now keeps a complete plan as it is, exactly as the engine does.
- **The regression test.** It reconsiders P21-stream signals in every scenario, cohort and a reduced budget.
- **No other rule changed.** Parity, tests and phase-zero counts were rerun, then the corrected freeze (29b) was committed and scored once.
- **Why the tests missed it.** They had exercised only N-stream reconsiderations (NIFTY/SENSEX, adverse, full budget).
