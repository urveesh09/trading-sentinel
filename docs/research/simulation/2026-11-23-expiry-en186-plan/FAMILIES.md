# EN186–EN195: ten families under the new capital contract

These are **156 proposed finite variations**, not implemented or scored strategies. `families.json` is the machine-readable grid. Freeze the eventual implementation and effective controls before computing its P&L. All existing dates remain exposed development data. Read [PROTOCOL.md](PROTOCOL.md) first: the new ₹10,000 ceiling is shared across the day, includes costs and every addition, and is never released by a requested stop.

## What changed in the question

The owner allows up to ₹10,000, one third of the initial ₹30,000 wallet. This makes multi-lot banking, a nearer contract and additions feasible on more decisions. It does not make an entry more predictive. We must compare a new management policy against **the same higher-capital parent**, not merely celebrate beating an older smaller position.

The March28 example is one normalized65-share lot: `(149.10−7.70)×65 = ₹9,191` gross and ₹9,124.96 net. The old policy intentionally capped it at one lot. At the literal ₹7.70 fill, the current research reserve permits four lots inside ₹2,500 or nineteen inside ₹10,000. This is arithmetic only: there is no evidence that nineteen lots could have bought at ₹7.70 and sold at ₹149.10. Entry limits, per-order charges, participation, actual depth and exit capacity must all be checked.

Fixed parents, chosen before any new score:

- **NATIVE:** corrected strict-clock native E03.2 reference; also retain the exact older-executor reference separately for historical parity.
- **BANK:** existing SHARED banker on NIFTY and CROSS on SENSEX, preserving their admissions and native exits.
- **LEASE:** BANK plus the exact EN180:0003 earned holding mechanism. It is a research parent, not a qualified strategy.
- **SCOUT_CENTRAL:** EN187's fixed cell: initial₹1,250, first arm0.5R, add ceiling₹2,500, PRICE_NET proof. This is registered here, not selected after scoring187.

Unless the grid specifically changes it, preserve entry side/time, contract, hard stop, fee schedule and hard flat. Main cohorts are evaluated separately by index. No short options, futures positions, margin, borrowing or top-ups.

|Family|Variations|New question|
|---|---:|---|
|EN186|36|What actually changes when more money and more lots are permitted?|
|EN187|16|Can a winner earn additional paid-for exposure?|
|EN188|16|Can whole-lot banking retain a smaller tail while reducing giveback?|
|EN189|12|Can consistent net thresholds remove the mixed-unit exit collision?|
|EN190|18|Should the extra money buy nearer exposure rather than more cheap lots?|
|EN191|8|Can partial de-risking avoid the damage of an all-or-nothing exit?|
|EN192|8|Can an unchanged banking core coexist with a separate small long tail?|
|EN193|16|Does a new, profit-funded second wave beat simply holding or banking?|
|EN194|8|Can market state allocate size rather than veto the entry?|
|EN195|18|Which wallet contract survives the higher risk allowance?|

## EN186 — Capital and lot-limit frontier

**Grid:** day ceiling{₹2,500,₹5,000,₹7,500,₹10,000} × lot cap{ONE,THREE,RESERVE_CAPACITY} × parent{NATIVE,BANK,LEASE}=36.

Run each parent without changing its directional decisions or exit mechanism. ONE and THREE explicitly override the campaign's lot ceiling. RESERVE_CAPACITY removes that arbitrary ceiling but still enforces cash, all-in reservation, dated lot/freeze limits where available and shared execution capacity. Never retain a hidden `min(3,…)` or `min(1250,…)` in a supposedly uncapped arm. Bind every effective field, including `slots`, `parent_cap`, `max_lots`, `day_budget` and entry-room caps.

Controls: exact archived₹2,500 reference; same-parent/same-ceiling one lot; matched quantity with old exits; a scale-only parent at the same ceiling. A larger bankroll result without superior efficiency is classified **CAPITAL_SCALING**, not improved information. Report net per committed rupee, turnover, largest loss, marked drawdown, depth/participation failures and wallet-halting dates. A cap that never binds is a duplicate, not a new strategy.

**Learning even if it fails:** identify whether the bottleneck is policy size, option affordability, capacity, fees or an unprofitable parent. This family is the calibration required to interpret all later money figures.

## EN187 — Earned additions to a surviving winner

**Grid:** initial campaign cap{₹1,250,₹2,500} × first arm{0.5,1.0} initial R × each add cap{₹1,250,₹2,500} × proof{PRICE_NET,PRICE_NET_BREAK}=16.

Use LEASE admissions and initial management. R is the original core's filled full-premium-and-fee reserve, fixed at inception. At most two additions: the first requires original-core liquidation gain≥arm×R; the second≥2×arm×R. Measure permission on the original lot IDs, not a changing weighted-average entry or gains manufactured by an add. Only one addition may be submitted per completed observation, and the previous stage must be resolved.

PRICE_NET requires two consecutive complete observations with increasing original-core net liquidation value and favorable index **and** futures movement over the last three minutes. PRICE_NET_BREAK additionally requires a new same-direction three-minute index and futures extreme. At an add decision the core must still be profitable, with no safety exit, stale/missing bid, pending sell or previous-stage rejection. Use the same contract; no averaging down. Fill next eligible open/quote, recheck cash/risk/limit/cutoff, and never assume a fill at the trigger price. Add cutoff is the earlier of the original campaign entry cutoff,14:55 and four minutes before hard flat.

All tranches share the day commitment and parent exit state. New buys do not raise a stop, reset the holding clock or move the cash floor backward. Additional lots are independently marked and charged. Cancel a pending add before processing an exit. A rejected stage is not repeatedly chased.

Controls: no add; all permitted capital upfront; time-matched additions without proof; one-minute delayed additions. Also compare gain per actually deployed rupee. **The key test is whether waiting earns better use of risk than simply buying more initially.**

## EN188 — Whole-lot banking with a bounded runner

**Grid:** bank fraction{one third,one half} × fee-inclusive campaign gain target{1.0,1.5}R × remaining campaign net floor{0,0.25}R × remaining exit{fixed central lease3/8,cap40 minutes}=16.

Same BANK admissions/contract; allocate at most₹5,000 to the initial position, within the shared day allowance. At the target, sell `ceil(fraction×initial_lots)`, capped so at least one lot remains when two or more were bought. If only one lot is affordable, sell it fully at the same target and mark the partial mechanism unavailable. No fractional lots or fictional half-sales.

Permission to trail the remainder starts **after actual partial fills**, not submission. Track initial spend, actual recovered cash, remaining premium and the campaign's realized-plus-executable net. The floor applies to that total after every actual fee; it is an exit intention, never a credit against full-premium reservation. Fixed40 and the3-minute/8-minute lease both preserve native safety and hard flat. The floor can only rise.

Controls: original banker exits at the same initial quantity; sell all at the same net target; keep all; original native split behavior at the same size. Report how much original cash was actually recovered, residual giveback and tail retained. Do not call a half-sale “principal recovered” unless its real proceeds after fees cover the defined principal.

## EN189 — One fee-inclusive target and continuation clock

**Grid:** net hysteresis band{0,0.05,0.10}R × net target{1.0,1.5}R × decision{BANK_ALL,LEASE_AFTER_ARM}=12.

This addresses the observed SENSEX collision: gross doubling can bank an ordinary fill, while a slightly worse entry misses that threshold and later earns a much larger net-risk lease. Use BANK entries and matched quantities. Define the target and lease arm from the **same fee-inclusive net liquidation measure and original R**. Process hard safety/flat exits first. BANK_ALL exits at its target. LEASE_AFTER_ARM uses the existing causal3-minute JOINT progress proof to choose continuation at that same target; without proof it banks. No unseen future bar may decide that choice.

For an armed lease, hysteresis deactivates continuation at the lower net boundary `(target−band)×R`, with the original nondecreasing cash safety floor retained. Test deactivation only from the next complete observation, not immediately after arming on the same reading. At a renewal checkpoint preserve the fixed3/8 causal proof. Bank-only hysteresis levels are intentionally identical and must be declared aliases before scoring.

Controls: mixed gross/net policy with **matched size and protection floor**, net bank without lease, coherent net lease without hysteresis. Stress identical fee schedules and ±one/two-tick execution perturbations, entry delay and exit delay. Report branch switches as well as P&L. **Success can be a less fragile mechanism; favorable money under one cost scenario alone is insufficient.**

## EN190 — Affordable nearer-contract tradeoff

**Grid:** contract{original,one strike nearer,two nearer} × campaign fraction of day allowance{0.25,0.50,1.00} × exit{BANK,LEASE}=18.

Hold the original decision episode and side fixed. Move along actually quoted same-expiry contracts toward ATM, never farther than the contemporaneous nearest ATM strike; clipping duplicates are labelled. A more expensive contract is not automatically more expensive exposure. Buy the largest affordable whole-lot quantity at the chosen allowance, respecting capacity. Preserve the original entry cutoff and protective logic with explicit per-contract normalized thresholds. Do not use the failed instantaneous slope rank, future returns, theoretical option quotes or a strike missing from that observation.

Controls: original strike at equal allowance; equal lot count across distances; closest feasible actual-spend match from the same three contracts; no favorable volume/capacity uplift. Report index-specific results, net-versus-spread cost, reserve, fees, loss and tail participation. Exact actual-spend equality may be impossible with lots; show the difference instead of claiming exact risk matching.

## EN191 — Trim damage without discarding the tail

**Grid:** giveback fraction{0.25,0.50} of earned positive peak × weak reads{1,2} × first trim fraction{0.25,0.50}=8.

Use LEASE admissions/contract with at most₹5,000 initially, no additions. After earning0.5R, flag weakness only when campaign net has given back the grid fraction of its positive peak **and** futures have reversed by at least one current sigma from their favorable extreme. Missing/nonconsecutive observations restart confirmation. On the first confirmed episode, sell the rounded-up fraction of open lots, preserving one runner if possible. On the next confirmed episode after a new completed observation, exit the remainder. If only one lot remains, close it. Otherwise keep the original earned lease, safety exits and nondecreasing cash floor; do not re-add sold lots.

Controls: no trim, full exit at the exact same first trigger, price-only and net-only triggers. Record first/second episodes, shares actually liquidated and peaks/giveback after partial fills. Earlier all-or-nothing EN172 rarely acted; more lots make this a distinct test of **inventory reduction**, not another stronger entry filter.

## EN192 — Banking core plus a separate long tail wing

**Grid:** core cap{₹5,000,₹7,500} × wing cap{₹1,250,₹2,500} × wing contract{same,one strike OTM}=8.

At the same BANK admission, reserve both components before either buy. Core uses unchanged BANK exits; wing uses the fixed LEASE manager. Same-contract components are lot-ID subgroups of one inventory, not duplicated positions or duplicated mark-to-market. OTM means the next actually recorded same-direction farther strike; no fabricated wing if missing or unaffordable. Core gets priority; if only the core fills, manage it alone. Cancel any unfilled wing once a core exit is pending. No later wing chasing and no short funding leg.

The **sum** of components and fee escrows must fit the day commitment. A₹7,500+₹2,500 nominal pair still needs charges included and may fill less. Controls: identical core alone, all permitted room in core, all in tail, and a one-contract split. Report separate component P&L **and the one cash account**. This tests whether preserving a good banker while containing tail risk beats changing every winner into a runner.

## EN193 — Realized-profit-funded second wave

**Grid:** initial cap{₹2,500,₹5,000} × reusable realized-profit fraction{0.5,1.0} × deadline after actual close{2,5 minutes} × contract{same,one nearer}=16.

Core uses BANK exits. Only after a full, confirmed profitable liquidation may one same-direction replacement be submitted. Replacement reserve≤the chosen fraction of realized net profit, unused **original** day commitment and available cash. It cannot recycle the core's used commitment merely because premium returned. Require two consecutive favorable completed index/futures readings and increasing executable premium at the candidate contract. It must also establish a new post-exit directional extreme; no buy merely because the first trade won. Preserve parent cutoff,14:55/add cutoff and hard flat. Failed/missing evidence ends the attempt; no repeated chasing. The replacement banks at the coherent1R net target or exits by the native hold/flat safety.

Controls: bank only, keep the original for a matched extra horizon, larger initial size at equal day ceiling, no progress proof. Prior EN184 mostly could not fund a replacement. Here the larger core tests that affordability explanation, while the controls distinguish a new opportunity from additional paid exposure.

## EN194 — Let market state allocate size rather than veto the entry

**Grid:** base campaign cap{₹2,500,₹5,000} × strong-state cap{₹7,500,₹10,000} × strength{EFFICIENCY,EFFICIENCY_NET}=8.

Use BANK admissions and contract/exits. At its existing entry time, compute ten-minute futures efficiency `abs(Fnow−Fpast)/sum(abs(one-minute changes))`. All eleven complete observations and a positive denominator are required. Strong means efficiency≥0.55 with index/futures direction agreeing with the original side. EFFICIENCY_NET additionally requires that side's quoted option premium rise over three complete minutes exceeds two estimated one-lot round-trip frictions. Missing state selects the base cap; it does not reject an otherwise valid parent admission. Submit one position at base or strong cap, with no additions in this family.

Controls: fixed base, fixed strong, five fixed-seed session-shuffled state nulls and a one-read delayed state. Nulls are retrospective diagnostics, never live causal policies. Strong is a **state label, not a probability of winning**. Report the incremental net/loss from extra lots within each state. Previous state filters and OI strength sizing failed; this tests a different proposition—conditional allocation—without pretending those failures disappear.

## EN195 — Wallet survival under the higher allowance

**Grid:** entry controller{LEGACY_ABSOLUTE,PROPORTIONAL_4X,LIQUID_FLOOR20000} × cash ceiling{fixed₹10,000,one third free wallet} × fixed profile{BANK,LEASE,SCOUT_CENTRAL}=18.

LEGACY_ABSOLUTE preserves₹1,500/₹3,000/₹4,000 book drawdown steps and their0.5/0.25/halt scales. PROPORTIONAL_4X is an **explicit research relaxation**, scaling those levels to₹6,000/₹12,000/₹16,000. LIQUID_FLOOR20000 instead limits further commitments so available wallet cash after total failure of current/pending premium and reserved costs remains≥₹20,000; if already below the floor it admits nothing. It has no reset or deposits. A requested stop or unrealized gain cannot make that floor pass.

Fixed₹10,000 still cannot exceed actual free cash. One-third-free declines with the remaining trading wallet and excludes swept money. Controller exits always continue. BANK and LEASE use the largest whole-lot quantity allowed by their current day room/cash/capacity, explicitly overriding the old one/three-lot ceiling; their entry and exit signals remain fixed. SCOUT_CENTRAL starts at its predeclared₹1,250 cap and is the only profile with additions. Compare controllers within the **same** profile before comparing profiles. Preserve the50% profit sweep and separately record total profit, spendable wallet and vault. The controller never recovers lost money by weekly resets or martingale size.

Compare each profile against its own legacy-controller and exact₹2,500 historical reference. Score each index separately; the covered260-date union is secondary and restricted, not full-market diversification evidence. Report probability-free observed halts, worst liquidating equity, longest loss sequence, capital concentration and gains without best days. A bootstrap may describe sensitivity under its assumptions, not certify a true ruin probability from these small, selected samples.

## Required outcome for every family

Record support and no-op axes **before** inspecting money. For sparse branches, describe the actual episode or missing input. After scoring, save every variation and matched control, positive and negative component contributions, and a plain-language causal limitation. Retain best-day dependence, years/recent periods, capacity and timing stress. At most two unique **development** nominations across this entire round; none can qualify on this already-studied data. A failed idea with a clear, reproducible explanation is a completed slot.
