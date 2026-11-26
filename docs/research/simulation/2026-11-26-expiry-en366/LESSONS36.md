# Round 36 lessons: EN366–EN380

**Scope.**
- Frozen at `132cb9df` (freeze 36b) and scored once: 1,221 ledgers. Attempt 1 aborted unread (IMPL36 Amendment 36b).
- Cohorts: 197 NIFTY and 63 SENSEX minute expiry afternoons, plus the native Nov 3/9 NIFTY core. All of it is exposed history.
- The model calendar starts at each index's 41st date (NIFTY 157 dates, SENSEX 23).
- Money is in rupees after fees. "Independent" means fresh-30,000 sessions; "continuous" means one wallet.

## The plain answer

**No forecast in this round is FORECAST_USEFUL, and no row is a DEVELOPMENT_LEAD.**
- Every model's predicted top-quintile actions lose money on average under both fill models: about −₹22 to −₹66 per action per date.
- Every monetary comparison is INCONCLUSIVE (fewer than 20 independent changed dates) or worse.

**The auditor's diagnosis was right, and this round makes it sharper:**
- the edge is not lost in execution or in exits;
- the forecasts themselves cannot identify trades that pay after costs.

## What the four forecasting families showed

| Finding | Evidence |
|---|---|
| **The underlying is not predictable at 2–8 minutes from these inputs** (EN367) | Stage-1 index-move RMSE equals the zero forecast: 1.758σ vs 1.759σ at 2 min, 2.324 vs 2.324 at 4 min, 3.323 vs 3.318 at 8 min. Ridge and Huber are the same. |
| **The old velocity forecast is worse than zero** (EN366/367) | On NIFTY EC2 episodes it predicts +₹81 per action at 2 minutes; the realized average is −₹43. Its RMSE is worse than a zero forecast at every horizon. As a book (VELOCITY control) it loses ₹11.6k to ₹22.6k independently. |
| **Better probabilities do not mean better trades** (EN368, the EN61 pattern again) | V0's Brier score beats the base rate (0.5517 vs 0.5567) on 59% of dates, yet its top quintile loses (−₹54 ordinary / −₹29 adverse per action-date). |
| **The cushion makes V0 abstain, which is correct but nearly empty** | V0 trades 4 campaigns on 3 NIFTY dates: +₹1,316 ordinary / +₹1,312 adverse. Without its best two dates it is −₹475. It never trades SENSEX or the native days. Uncushioned, the same model loses −₹7.7k (ordinary) on 33 dates. |
| **Tails are not recognisable beforehand** (EN369) | Tail heads that had support lose ₹1.9k to ₹4.4k (ordinary) against V0 on 6–17 dates. The unconditional tail base rate trades 95–118 campaigns. |
| **Cross-strike repricing adds nothing beyond noise** (EN370) | Cells move by −₹2.5k to +₹0.5k against V0 on the same pool, on 1–8 changed dates. The shuffled control behaves the same as the real features. |
| **Shock persistence is not learnable here** (EN371) | The cells trade 0–6 dates, ₹0 to −₹1.8k. The state model is no better than the shuffled state. With margin 0.15 the 40-window cushion is never known. |

## Latency kills every positive model row

With entries one minute late (adverse fills), every positive V0-family row turns negative:

| Row | On time | Entry +1 minute |
|---|---:|---:|
| V0 | +₹1,312 | −₹1,741 |
| EN368:0005 | +₹2,517 | −₹612 |
| EN373:0001 | +₹1,973 | −₹98 |
| EN379:0004 | +₹3,614 | −₹695 |

B itself drops from ₹41.1k to about ₹8.3k. The same few dates carry all of these gains, and a minute of delay removes them.

## The forecast-to-fill waterfall (EN366, NIFTY, 2-minute, ordinary)

| Population | Fills | Net | Fees | Entry slippage | Post-fill move |
|---|---:|---:|---:|---:|---:|
| EC2 episodes | 1,047 | −₹63.0k | ₹51.6k | −₹11.7k | −₹11.4k |
| Every 3 minutes (GRID3) | 6,520 | −₹392k | ₹320k | −₹41.6k | −₹72.5k |

- **Fees** alone exceed any move: about ₹49 per one-lot round trip.
- **Fills** are adversely selected.
- **The move itself is negative.** About 40% of fills never rise above their entry price (39% on the grid, 44% on EC2 episodes).

There is no single fixable stage. A faster or cheaper execution would still be trading a forecast with the wrong sign.

## Execution, exits and capital (families on fixed entries)

- **EN372 (native feasibility):**
  - About 6 MG events a day on the two core dates. Latency loses 0–1 of them, while 13–15 per day find no affordable contract.
  - Verdict: **INSUFFICIENT_NATIVE_TRAINING**. Two dates cannot train or validate a sub-minute learner.
- **EN373 (contract choice):**
  - Choosing among the original, one-nearer and ATM contracts by value per reserve gives +₹3.2k at the 2,500 cap (15 dates) but −₹0.7k against the original-only control. At 5,000 it loses (−₹3.8k).
  - Better contracts do not survive equal-reserve comparison.
- **EN374 (value cap): BLOCKED_NO_VALIDATED_FORECAST.** V0 has no positive native action, even uncushioned.
- **EN375 (bank a moderate winner on B):**
  - The STALL triggers match B (+₹5.4k against the net-0.5R control on 2–3 changed dates).
  - **The value head destroys B:** VALUE_NEGATIVE at arm 0.25R gives ₹11.8k against B's ₹37.7k. The continuation head says "sell" far too often.
  - On native MG the changes are ±₹0.9k on 1–2 dates.
- **EN376 (runner):**
  - The checkpoint heads never had support (NOT_ADAPTED). Fixed controls: selling everything at +50% costs B about ₹27k–34k, and keeping a runner after +100% is close to B.
- **EN377 (invalidation exits):** every variant gives up about ₹2.7k–2.8k on B. The early exits cut recoveries.
- **EN378 (marginal add):** the add head never had support. Gain-only adds at 0.25R are +₹0.9k ordinary / −₹0.8k adverse against no add, on 5 dates, inconclusive.
- **EN379 (fractional Kelly):**
  - At quarter-Kelly with a 5,000 cap, V0 makes +₹3.8k on 2 dates, against +₹1.3k at fixed size.
  - That is leverage on the same 2 dates: drawdown is ₹804 vs ₹1,130, but there is no new information.
- **EN380 (shared wallet):**
  - B + V0 at Kelly size gives +₹41.6k against B alone at ₹37.7k (2 changed dates, 2026 +₹12.3k vs +₹9.4k).
  - In the native S15+MG bundle the V0 stream is empty, and the quota rules only cost money (−₹0.3k).

## 2026 (NIFTY, ordinary, independent; adverse in brackets)

| Row | 2026 |
|---|---:|
| B (common calendar) | +₹9,421 (+₹10,759) |
| L | +₹1,994 (+₹4,352) |
| EC2 | −₹13,969 (−₹15,915) |
| V0 EN368:0004 | +₹811 (+₹681), one date |
| EN370:0001 | +₹821 (+₹503) |
| EN373:0001 | +₹1,116 (+₹1,051) |
| EN379:0004 (Kelly) | +₹2,862 (+₹2,699) |
| EN380:0002 (B + V0 Kelly) | +₹12,314 (+₹13,458) |
| EN375:0002~B (value exit) | +₹6,586 (+₹7,966) |

## Mistakes of mine, found after the score (disclosed, not rescored)

1. **EN376 B-context cells with a 25% runner fraction did not leave B unchanged.** Amendment A said those cells would leave the parent book unchanged. The frozen code applies the plan's "remainder zero ⇒ sell all" rule *before* checking head support. So with 2–3 lots and a 25% fraction they sold everything at +50% (B ₹37.7k becomes ₹30.2k). The fraction-0.5 cells are unchanged, as Amendment A intended.
2. **EN376–EN378 "~V0" rows used V0's entries but the inherited LEASE exits, not V0's barrier exits.** The proposal settings of those families carry no `policy` field, and the registry did not add one. The within-family contrasts (cell vs its named controls) are still matched, because they all use LEASE exits. Comparisons of those rows with EN368:0004 mix two exit policies. The rows cover 3–4 campaigns.
3. **Process slips:**
   - The first score crashed on an untested worker path (36b).
   - The first diagnostics run crashed on raw MG plans (versioned `diagnostics36b.py`).
   - A label-cap bug was caught by the independent verifier before money.

   The lesson is the round-29 one again: **tests must run the real scoring and report paths for every case kind, not just the inner function.**

## Learnings for the next round

1. **Stop building selectors on these features.** Five model families reached the same conclusion: the eight causal features, cross-strike residuals and shock-state inputs carry no after-cost information at 2–12 minutes on these tapes.
   - Better log loss or Brier does not translate into money (V0, and EN61 before it).
   - Any further learner must first show a positive top-quintile realized net under **both** fill models before a book is built.
2. **Costs are the first-order problem.** About ₹49 per one-lot round trip against a typical 2–8-minute premium move of about ₹0 means a trade is negative before forecasting even starts. Fewer, larger-move entries (B's trend lease) are the only sources that cover fees. Every-clock or every-episode sources cannot.
3. **The honest abstention is the useful output.** The calibration cushion correctly refuses almost every action. A forecast that "trades a lot" here is a forecast that loses.
4. **Management heads need many more independent states than one round of history gives.** Checkpoint and add states occur at most once per campaign. The continuation head had support, but its value-exit rule hurt B badly.
5. **Leverage (Kelly, AUTHORIZED10) is not information.** It scales the 2–4 V0 dates and nothing else.
6. **New data is the only route left.** That means fresh expiries recorded forward, or real quote and depth data from the recorder (which needs your OK). History variations on these tapes are exhausted.

## Honest status

Nothing qualifies; this is exposed, studied history. If a forward paper study is ever authorised, the only defensible design is B (or L) as the source, with V0 shadowed as an abstention filter to measure whether its few admitted trades are better than B's average. That would be a prospective study, not something this round established. No live, size or Production change follows from this round.
