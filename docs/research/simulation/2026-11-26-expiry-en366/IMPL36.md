# IMPL36: executable clarifications for EN366–EN380 (fixed before any round-36 money)

Proposal: `../2026-11-26-expiry-en366-plan` (`a1175116`). Where CONTRACT36, FAMILIES36 or PROTOCOL36 left a choice open, the rule below is the one implemented. Each was fixed before any round-36 return was computed or read. All history is exposed development data.

## A. Ancestry and engine

- `round36.py` imports the immutable round-35 → round-34 chain. The engine is the frozen `engine34.py`; nothing in it is edited.
- New behaviour lives in `hooks36.py`. It is installed as a context manager over the round-34 hook module (the round-35 pattern) and chains to whatever hooks are current at install time.
- With no `policy36` / `r36` key, every engine path is the inherited one.
- The V0 base settings are EN344:0004 (EC2) settings with `campaign_limit24 = 2`, `parent_attempt_limit = 2` and no additions. The inherited 5-minute cooldown and the 15:14 flat are kept.
- Controllers:
  - **PRIMARY** = PROTECTED22 (`r29.risk29` α = 1, floor 22,000 plus a 25% ratchet).
  - **LEGACY** = the inherited drawdown brake.
  - **AUTHORIZED10** (EN379/380 only): the same formula with a 20,000 floor. At 30,000 it opens at a 10,000 day allowance; it never lowers or resets.

## B. Action population (`actions36.py`)

- **Decision bars.** Minute bars whose minute is 780, 783, …, 897 (13:00–14:57, 40 clocks). Both sides are evaluated. The decision uses the completed bar `i`.
- **Contract pool.**
  - **ORIG:** the inherited original picker (`economics34.choose`) at caps 2,500 and 5,000. It is the inherited OTM, premium-band picker; when it returns nothing, there is no action at that clock and side.
  - **NEAR:** one strike toward the money from ORIG, same kind.
  - **ATM:** the same-kind strike nearest the decision close.
  - Every contract is sealed with the inherited no-chase limit `down(ask_of(close)·1.01)`.
  - A contract is in a cap's pool only if one lot's full reserve (`L4.reserve(limit, 1)`) fits the cap.
  - The pool is deduplicated by contract; tags record membership, e.g. `ORIG2500`, `NEAR5000`.
- **EC2 population.** EC2 episodes (EN344:0004 `economical` map) are a second, separately tagged population. They are used only for EN366 diagnostics.
- **The eight base features** are exactly CONTRACT36 1–8:
  - Noise σ is the RMS of the 20 index increments ending at bar `i−1`, with at least 16 known (inherited `economics34.sigma`).
  - ret1 = `d·Δ1/σ`.
  - ret3 = `d·Δ3/(σ√3)`.
  - eff10 = `d·(c_i − c_{i−10})/Σ|Δ|`.
  - basis3 = `d·((F_i−F_{i−3}) − (c_i−c_{i−3}))/σ`.
  - opt_resid1 = `((bid_i − bid_{i−1}) − β·Δ1)/(cost/lot)`. β is the through-origin slope of the bid increments on the index increments over the 20 pairs ending at `i−1`, with at least 16 valid.
  - dist = `d·(K − c_i)/(σ·√(914 − minute))`.
  - time_left = `(914 − minute)/134`.
  - cost_reserve = one-lot round-trip cost / one-lot reserve.
  - Any missing input makes the action UNKNOWN. It stays in the counts and is never zero-filled.

## C. Labels (`labels36.py`)

**Method.** Each action is run through the actual `engine34.run` as a one-lot campaign:
- only that sealed plan;
- a fresh 30,000 wallet and 10,000 budget;
- both the `ordinary` and `adverse` inherited fill models.

So a label is exactly the engine's own outcome for that action alone. Fills happen at later bars. Capacity is 20% participation. A missing exit bar keeps the sale pending; anything still open at the close is a full premium loss.

**Management (`hooks36.decide36`), in priority order:**
1. The inherited 15:14 flat.
2. The inherited native safety: the premium stop and the underlying stop. The trailing lock is disabled because the policy target replaces it.
3. The policy net stop. Net uses the inherited group-net convention against the group's actual reserve `R`. The stop is tested on the bar-low bid, so a stop wins any tie.
4. The policy target: a net target on the close bid, or for tail policies a premium tail of (1+g) × the fill price.
5. The policy horizon, in minutes since fill (the inherited HORIZON22 age).

**Fifteen policies:**
- **EN368 BARRIER:** H ∈ {4, 8, 12} × (target, stop) ∈ {(0.25R, 0.20R), (0.50R, 0.25R)}. V0 = B8_050_025.
- **EN367 HORIZON:** H ∈ {2, 4, 8}, with no extra stop beyond the inherited safety.
- **EN369 TAIL:** H ∈ {8, 12, 20} × tail ∈ {+100%, +200%}, with a 0.25R net stop.

**Classes.** NOT_FILLED, TARGET_FIRST, STOP_FIRST (the policy stop or any inherited safety stop), FILLED_TIMEOUT (horizon or flat), FUNDED_UNRESOLVED.

**Training fill model.** Models train on **adverse** labels, the conservative choice declared before money. Under the inherited 1% no-chase limit, most adverse buys do not fill, and that nonfill is kept in the model.

**Index labels.** `c_{i+h} − c_i` for h ∈ {2, 4, 8, 12, 20}. A label is None past 15:14 or when unknown.

## D. Forecasts (`forecast36.py`)

**Windows and calendar.**
- Per index and test date, the window is the previous ≤ 60 dates. The most recent 10 calibrate; the older ≤ 50 (at least 30) fit.
- The common evaluation calendar starts at the 41st date: NIFTY 157 dates, SENSEX 23. The earlier dates are training only.
- The baseline books are scored on the same calendar from the same 30,000 wallet, and the full 197/63-date references are kept separately.

**V0 value model.**
- Standardisation uses the training median and MAD (·1.4826 + 1e−6), clipped to ±5.
- Classes: multinomial L2 logistic, C = 1. Each fit date carries total weight 1, spread equally over its actions.
- Magnitudes: per-class ridge (α = 1). A class with fewer than 100 rows or 5 dates uses its weighted mean; NOT_FILLED is 0.
- A model is READY only with at least 300 fit actions and with both positive and negative funded outcomes on at least 5 fit dates. Otherwise there is no learned admission (base-rate diagnostic only).

**Cushion.**
- On each calibration date, take that date's predicted top quintile of eligible actions (at least 1) and compute mean(predicted − realized adverse net).
- The cushion is the positive part of the 90th percentile of 1,000 date-bootstrap means, seed 366380.
- Fewer than 6 calibration dates or 100 calibration actions makes the cushion UNKNOWN, and then there is no admission.

**Admission.**
- Conservative value = expected − cushion > 0.
- Among simultaneous alternatives (call/put; EN373 contracts), choose the highest value per one-lot reserve. Ties go to the lower reserve, then the lower contract index.
- The engine then enforces one active campaign, at most two campaigns per session and the cooldown.
- The engine sizes the campaign as the inherited source does (whole lots that fit the 2,500 initial cap, 20% participation). The net-R barriers are re-evaluated on the actual group reserve, so one-lot net is never multiplied up.

## E. Family mechanics

**EN366**
- Diagnostic only: no book.
- Horizons 2/4/8 come from the HORIZON-policy labels. The two populations are EC2 and GRID3 (ORIG2500).
- Waterfall stages:
  1. forecast;
  2. decision ask vs fill price (pre-fill);
  3. fill to exit (post-fill movement);
  4. fees;
  5. management reason.
- Forecasts in the waterfall:
  - the original EC2 velocity net forecast;
  - the zero forecast;
  - prior-date base rates (a chronological mean);
  - a fixed-side and a seeded date-clustered random-side action set.

**EN367**
- Stage 1 predicts the unsigned index move over h, in σ units, and its square. Inputs are the unadjusted ret1, ret3, eff10 and basis3 plus time_left. Estimators: ridge α = 1 or Huber (ε = 1.5, α = 1), with date weights.
- Stage 2 is a ridge (α = 1) on [β·σ·m1, |β|·σ·√m2, time_left, cost_reserve, opt_resid1]. The target is the H-policy adverse net.
- The cushion and admission follow V0. Exits are the HORIZON H policy.
- Controls:
  - VELOCITY: the EC2 forecast move × lot − cost, same cushion.
  - ZERO: m1 = m2 = 0.
  - UNCONDITIONAL: the training means.
  - DIRECT: ridge of the H-policy net on the eight features.

**EN368**
- V0 machinery on each BARRIER policy.
- Controls:
  - UNCUSHIONED: same model, cushion 0.
  - BASERATE: Dirichlet-one class rates × class means. A constant value either admits every eligible action or none.
  - CASH: an empty book.
  - FIXED_CALL and RANDOM_SIDE: at exactly the clocks V0 admits, buy the call / a seeded date-clustered random side, with the same exit.
- EN61 is a historical reference only. It is not reproduced on this action set.

**EN369**
- V0 machinery on the TAIL policy labels. The tail head needs at least 10 distinct prior fit dates with a tail; otherwise it reports TAIL_SUPPORT with no admission.
- Controls:
  - UNCONDITIONAL: base rate.
  - V0EXIT: the identical admitted entries with the V0 exit.
  - Leave-best-1/2/5-date analyses, in the reports.

**EN370**
- Four extra features at response window W ∈ {5, 10} and confirmation m ∈ {2, 3}. They use the same-strike opposite-kind contract and the two neighbouring same-kind strikes; the traded contract is excluded from consensus.
  - Each contract's residual is its W-minute bid change minus β·ΔW, per unit of the traded contract's cost.
  - common = (same-side mean + opposite)/2.
  - directional = (same-side mean − opposite)/2.
  - confirmed = directional if its one-minute sign persisted over the last m minutes, else 0.
  - own = the traded contract's residual.
- Controls: V0SAME (V0 on the same pool), OWN (eight features + own), COMMON (eight features + common), SHUFFLED (seeded date-permuted cross features).

**EN371**
- The state logit (C = 1) predicts whether the next two-minute index move continues the last one-minute shock. Inputs: lag-1 autocorrelation, shock-signed ER10 and shock size. It is fit on the most recent 20 or 40 fit dates.
- Experts:
  - The continuation and reversal experts are V0 value models fit on fit rows whose realized state was continuation or reversal.
  - An expert needs at least 100 rows on at least 5 dates, otherwise the pooled V0 model is used.
  - The mixed value is p·V_C + (1−p)·V_R.
- State machine (per session, starting CASH):
  - CONT if p > 0.5 + margin; REV if p < 0.5 − margin; otherwise the state is unchanged.
  - CONT permits the shock side and REV the opposite side.
  - The mixed value still needs its own cushion.
- Controls: CONT_EXPERT, REV_EXPERT, SHUFFLED (state probability drawn from prior-date predictions), V0, CASH.

**EN372**
- Native diagnostic only. It records, at the Nov 3/9 MG micro-events under service 5/15/30 s × receipt lag 2/5 s:
  - observation ages and the availability of the contract and cross-strike quotes;
  - the complete-minute V0 context and whether the executable cap holds;
  - the 2/4-minute future bid labels;
  - the first later macro evaluation of the same contract.
- Verdict: INSUFFICIENT_NATIVE_TRAINING. There are fewer than 30 native dates.

**EN373**
- The V0 machinery is trained on the cap's whole pool (ORIG/NEAR/ATM), with each contract's own labels and features.
- Ranking: NET or NET per reserve.
- Controls: ORIG_ONLY and NEAR_ONLY at the same cap with the same model; ONE_LOT versions.

**EN374**
- Native only. The minute V0 plans are lifted to the native tape (complete-minute context).
- Validity is the inherited `validity34` TTL.
- FIXED_1PCT is the inherited limit. CONSERVATIVE_VALUE = `down(ask + conservative_value/(lot·(1+buy_rate)))`, never below the decision ask; when the conservative value is ≤ 0 there is no order.
- Controls: a FIXED_2PCT limit, an uncapped marketable order, and one-lot versions.

**EN375–EN378** use one generic held-state head, plus EN376/EN378-specific heads.
- **States** are generated from reachable V0-policy positions on the GRID3 ORIG2500 actions of fit dates (adverse fills): every completed minute between fill and exit.
- **Features** (12): the eight base features recomputed for the held contract at the review bar, plus elapsed minutes/134, net/R, observed peak net/R and minutes since that peak.
- **Weights:** each date has total weight 1, split equally across its campaigns, then across each campaign's states.
- **Continuation head:**
  - Ridge α = 1. The target is the two-minute HOLD-minus-SELL-now incremental receipts per lot, under adverse fills.
  - Both arms sell at later executable bars. HOLD re-decides two minutes later unless the policy net stop triggers first.
  - The entry fee is sunk; only the remaining sell fees count.
- **EN376 checkpoint head:** states at the first +50% / +100% bid checkpoint. It predicts the remaining receipts relative to selling now, plus the EN369:0003 tail event (an additional +100% from the checkpoint bid within 12 minutes before the stop). It needs at least 10 tail dates, otherwise NOT_ADAPTED.
- **EN378 add head:** states at the first 0.125R / 0.25R net gain. The target is one added lot's net: bought at the next bar under the adverse model within the 1% limit, and sold at the parent's own exit.
- **Contexts:**
  - Minute: B (REF34:B) and V0 (EN368:0004).
  - Native: B and MG (EN375).
  - The native lane uses complete-minute predictors plus the current position state. This is a declared resolution proxy.

**EN379**
- Discrete spends of 0 / 1,250 / 2,500 / 5,000, capped at the cell's campaign cap. Each spend buys the whole lots of the sealed contract that fit within it at its limit.
- The value of a spend s is the expected log of the day's opening spendable cash W after the action, `E[log(W + payoff_s/κ)]`, where κ = 1/8 or 1/4. Dividing the payoff by κ is the discrete form of fractional Kelly: it makes the chosen spend about κ × the full-Kelly spend.
- `payoff_s` uses the V0 class probabilities and class magnitudes for n lots: `n·(m + 2·order fee) − 2·order fee`, with the cushion spread over the funded classes.
- A full-premium-loss stress state carries probability q = max(1%, the calibration-block share of unresolved or ≤ −0.9·R0 outcomes).
- The spend with the highest value wins (0 if nothing beats no action). Spends that could make wealth non-positive are excluded.
- **Controls:**
  - FIXED2500 is the V0 book.
  - CONSTANT_QTY is the V0 book at one lot.
  - FLAT_MATCHED uses the identical V0 admissions with every campaign capped at the cell's own mean funded initial reserve. That reserve is computed inside the score worker from the cell's own ordinary independent ledger, a mechanical control rule fixed here.

**EN380**
- The B+V0 bundle runs on the minute lane and native; S15+MG(net 0.5R)+V0 runs native only.
- Quotas:
  - PARENT_RESERVED reserves up to 5,000 of actual day headroom for the parent until 14:30.
  - EQUAL_SLEEVES splits the opening headroom equally between the streams.
  - Unspent quota joins the pool at 14:30. Consumed risk never returns.
- Risk: FIXED2500 or the EN379:0004 policy for the V0 stream.

## Amendment A (count-only findings before any money, 26 Nov)

The rules were fixed as above before any round-36 return was computed. Four facts came from count-only checks of the frozen forecasts and change how some rows are run. None changes a threshold.

1. **V0 admits almost nothing.** It is READY on every one of the 157 NIFTY and 23 SENSEX evaluation dates, but its cushion admits only 6 NIFTY actions on 4 dates and no SENSEX action.
   - This is the honest abstention CONTRACT36 anticipates, not an inert rule, so V0 is kept exactly as frozen.
   - Every V0-sourced row is therefore expected to be sparse. Verdicts will say BLOCKED_NO_VALIDATED_FORECAST wherever no action is admitted.
2. **V0 is empty on native sessions.** On all four native sessions (NIFTY Oct 27/Nov 3/Nov 9, SENSEX Nov 5) no V0 action is positive even without the cushion.
   - **EN374 (all 6 cells and their controls) is BLOCKED_NO_VALIDATED_FORECAST.** Its books are still run: they contain no order by construction, and the verifier checks the abstention itself.
   - No substitute source is introduced. Using another parent would be a new experiment, not EN374.
3. **EN380's native S15+MG bundle has an empty V0 stream.**
   - A third-stream adapter for a stream with no possible order was not built.
   - The bundle is therefore run as S15 + MG (net 0.5R, giveback 0) under the registered quota and risk rules.
   - Its four risk-policy pairs are ALIASES by construction, which is reported as such.
4. **EN378's matched-reserve control** would need the cell's own add spending, which is hindsight. It is replaced by the pre-fixed LARGER_INITIAL control (a 5,000 initial cap), which is not called "matched".

5. **The held-state heads use the V0 support rule.** A head needs at least 300 fit states on at least 5 fit dates; otherwise it reports FEW_STATES. That threshold appeared only in code until now, so it is declared here before money.
   - **Reachable NIFTY V0 states:** 18,792 states over 4,052 campaigns and 197 dates.
   - **Continuation head:** READY on all 157 evaluation dates.
   - **Checkpoint heads:** a campaign reaches its checkpoint at most once, giving 424 states at +50% (150 dates, 40 tail events) and 61 at +100% (45 dates, 14 tail events). Both heads are FEW_STATES on every date.
     - EN376's model-criterion cells therefore follow the plan's rule, "report support failure and leave the native book unchanged": the trace records RUNNER_NOT_ADAPTED36 and the parent exits apply.
     - Its SELL_ALL and ALWAYS controls still run.
   - **Add heads:** 955 states at 0.125R and 497 at 0.25R. They are FEW_STATES on every date except one, and that date has no cushion.
     - EN378's model cells therefore never add, and reduce to NO_ADD.
     - Its GAIN_ONLY control still adds.
   - These are support failures, reported as NOT_ADAPTED. They are not tuned away.
6. **EN371 cells with margin 0.15 have almost no cushion.** At this margin the state rarely leaves CASH, so the cushion is known on only 13 dates (20-expiry window) and 0 dates (40-expiry window). Those cells can admit almost nothing; this is the frozen rule, not relaxed.

7. **Label cap bug (found by the independent verifier, fixed before money).**
   - Label runs had kept the inherited 2,500 initial cap. Every contract whose one-lot reserve is above 2,500 (the 5,000-cap-only pool) was therefore labelled NOT_FILLED. That would have made EN373's 5,000-cap pool untrainable.
   - Label runs now use initial_cap 5,000 with exactly one lot. The quantity never changes; only those contracts become fillable.
   - All labels, the dataset, the held states and every forecast spec were rebuilt from scratch. The superseded v1 artifacts are kept, unread for money, in `_local/superseded-v1`.
   - The counts quoted in items 1–6 are re-checked against the rebuilt artifacts before the freeze.

## Amendment 36b (score attempt 1 aborted on a mechanics bug before any ledger was read)

**What happened.**
- The first score from freeze `51bf128b` crashed in the score worker.
- The reference controller lookup called `families34.REG`, but the round-34 registry lives on `run34` (`P.REG`).
- The mechanics tests had run `score_one` for every case. They never ran the real `worker()` on a reference, which is the same gap as round 29's first score.

**What is preserved, unread.** Under `_local/failed1`: the 22 ledgers written before the crash, the log, the start marker and the attempt-1 freeze.

**The fix.**
- The lookup now uses `P.REG`.
- A new test runs the actual worker for one case of every kind (round-34 and round-35 references, CAL36, CELL, FLAT_MATCHED, Kelly, both EN380 bundles, a native management case, an empty EN374 case) and reads back each file.
- A count check confirms every reference's worker keys equal its archived keys (65 of 65).

**Unchanged.** No rule, threshold, label, forecast or setting changed.

**Next.** Parity, tests and counts are rerun on the corrected source and refrozen as 36b. The score runs once from 36b.

## F. What is not claimed

- Labels are counterfactual engine outcomes on exposed history, not executable fills.
- Native results cover two dates.
- Lots 65/20, the synthetic spread and bar-volume participation are inherited assumptions.
- No row qualifies anything for live trading.
