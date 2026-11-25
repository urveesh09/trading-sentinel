# Completed EN314â€“EN328: what improved and what did not

Implemented all ten requested families (EN314â€“EN323,66 primary variations) and the five separately frozen learning families (EN324â€“EN328,38 variations). This is **development screening on exposed history**, not a fresh profitable-strategy qualification. No runtime, normal F&O, deployed E03.2, EN55 forward registration or Production change was made. No push or deployment.

## A real historical management improvement

The useful result is EN319:0007, reproduced as EN327:0006: keep the existing no-chase/cost-gated stream and paid addition, then exit on the first of two deterioration conditions. Stall4 acts after a doubled winner stops progressing; Hold2/u0 compares the estimated remaining two-minute opportunity with selling now. Native safety exits retain priority. Neither exit guesses the eventual day's maximum.

NIFTY,197 exposed expiry sessions, modeled net INR after fees, continuous wallet starting30000. Drawdown is peak-to-trough marked account equity under the corresponding model, not a daily maximum loss. Profit includes wallet plus separately swept vault change; it is not the trading wallet's final cash alone.

| Book | Total ordinary / adverse | 2026 ordinary / adverse | Drawdown ordinary / adverse |
|---|---:|---:|---:|
| L (EN275:0005) |29466.96 /34454.15|1994.49 /4351.91|see round30 full table /2443.31|
| Prior C+A protected (EN313:0008) |31426.08 /35716.99|3962.03 /5368.06|4889.75 /2583.38|
| **Same-size FIRST_TRUE (EN319:0007 = EN327:0006)** |**36885.32 /41108.13**|**9421.27 /10759.20**|**4889.75 /2583.38**|
| Larger exposure (EN327:0009:5000 initial,2500 one-lot add cap) |80209.42 /88391.13|18852.07 /21992.34|10827.15 /5764.58|

The same-size gain over prior C+A is5459.24 ordinary /5391.14 adverse, entirely from **two exits**, March2 and September1 2026. Entries and three-lot campaign totals on those dates are unchanged. March2 ordinary improves5194.46â†’8911.80;September1 improves1216.75â†’2958.65. Losses do not improve. This is useful extraction of observed winners, not a discovery of new winning opportunities.

The larger row roughly doubles both earning and loss exposure. At the same5000 cap, FIRST_TRUE **without any addition** makes78563.03 ordinary versus70044.91 for matched native exits, with the same10210.47 drawdown. The paid addition raises that to80209.42 and drawdown10827.15. Report those components separately: capital deployment and exit improvement are different contributions. The user-authorized10000 daily ceiling is preserved; a10827 multi-day drawdown is not a violation of that daily ceiling.

## Why this is not yet a successor

- Same-size adverse execution funds14 campaigns on13 dates,8 winning campaigns. Ordinary execution funds27 on25 dates,8 winning campaigns. Activity depends on the fill model; neither is close to almost every expiry.
- Without the best two expiry dates, same-size fresh-session net is1640.26 adverse and **âˆ’3309.32 ordinary**. At larger exposure it is2292.87 and **âˆ’7498.96**. Tail dependence remains.
- Same-size ordinary2023 isâˆ’803.62 and2025 isâˆ’2692.67. Catastrophic continuous net isâˆ’3317.37;larger exposure losesâˆ’6779.46. SENSEX same-size isâˆ’1569.77 ordinary/âˆ’3478.73 adverse;larger exposure isâˆ’2734.45/âˆ’5847.36. Do not export a NIFTY development lead to SENSEX.
- Entry+1minute fresh-session adverse net remains positive8200.33 at same size and18847.11 at larger size, but is much lower than immediate execution. These delay sums are **not** continuous-wallet or ordinary-fill results.
- The years, dates and variants were already inspected. No multiplicity-adjusted proof, untouched-holdout win or qualifying forward record is established. More searched cells do not create more independent evidence.

Ordinary and adverse fills need not rank monotonically in a stateful limit strategy. Different prices change which orders fill, which later positions exist, and how the controller sizes them. Both complete books must be reported; selecting the more flattering label would be misleading.

## What each extra family taught

| Family | Result and actionable lesson |
|---|---|
| EN324 received-depth execution,6 cells | All six lose on Nov17:netâˆ’108.38 toâˆ’472.03,1â€“2 campaigns. Widening1%â†’2% admits an additional losing trade. Fast arrival alone does not generate alpha. One day cannot estimate general fill quality or qualify the new source |
| EN325 exit neighborhood,9 cells | u1 rows0003/0006/0009 have matching reported financial paths:37644.37 ordinary/41857.43 adverse, ordinaryDD4550.01. They rescue June12 2025 by1148.30 ordinary, but trim each2026 winner byabout194.63. 2026ordinary9032.02 andentry+1adverse5628.03 are below the u0 center. No universal parameter dominance; do not silently replace the center with the highest historical total |
| EN326 directional-change economics,8 cells | C and FIRST_TRUE do not turn the active DC source into a robust profitable NIFTY stream. More turn detections are not enough;larger adverse/ordinary and delay losses remain. Cost gating can shrink losses but does not establish positive expectancy |
| EN327 paid exposure,9 cells | 2500+2500 exactly reproduces EN319:0007 financial paths. At2500, a1250 add cap misses the useful adverse additions and worsens ordinary net.5000 initial increases tails and losses. First separate matched native exit, no-add and add comparisons before claiming smarter sizing |
| EN328 actual-contract gate,6 cells plus6 one-lot controls | Evaluate the hurdle on the contract actually bought. Nearer/ATM does not rescue NIFTY DC:even ATM5000 continuous isâˆ’2476.61 ordinary/âˆ’525.17 adverse. Its SENSEX row is+195.34 ordinary/+4234.46 adverse, but ordinaryDD5236.26 and only reused data:neither a general contract advantage nor a nominee |

See [COMPONENTS31.md](COMPONENTS31.md),[RESULTS31.md](RESULTS31.md),[YEAR31.md](YEAR31.md) and [ANATOMY31.md](ANATOMY31.md) for the complete comparison. The inherited anatomy JSON bucket `resized` also contains exit-only P&L changes; inspect order quantities before interpreting it.

## Why repeated families failed

Round30's four new entry clocks genuinely activate; some fund hundreds of campaigns. Most lose after option execution costs and unfavorable timing. The failure is not solely inactivity, an over-tight filter or a stop that is always too early. We can increase activity, then lose more. Confirming an index direction also does not guarantee that an option purchased at the available price has enough remaining payoff.

Exit adaptation improves management of a few existing winners. Sizing spends more on the same forecasts. Concurrency admits the old blocked March2024 tail. None independently demonstrates broad new entry expectancy. Remove an apparently harmful condition only with matched causal trials across all dates:conditions that block losers can also block tails, and losing years cannot be repaired by selecting their hindsight winners.

Some continuous rows also stop for conservative unresolved carry or affordability. For example EN316:0005 adverse first reacheszero authorization on2023-11-09 with carry_block and an unresolved position;this differs from a lack of signals. EN314:0005 does not have a zero-budget halt. Do not invent settlement proceeds to reopen a book or describe every inactive row as the same brake defect.

## Execution and risk boundaries

Minute results use normalized NIFTY65/SENSEX20 lots, not point-in-time broker masters for every historical date. EN321's dated scope remains unavailable. The quote day uses the recorded Nov17 master and received option-depth packets, but completed candle context for index/futures, one-second polling, and modeled IOC-like marketable fills. It is not a broker-fill experiment. New quote packets are observed liquidity, not a guarantee that a counterfactual order's depletion would replenish identically.

No passive queue fills, borrowing, short legs, top-ups or recycling of the day's consumed authorization. Reserve full premium plusbuy and worst exit-order charges. Protected controller startswith8000 available risk because of its22000 cash floor, then uses the minimum of10000, cash/3 and floor headroom. A50's paid extra lot is conditional on observed profit but that profit can reverse;it is not risk-free confidence. The50% cumulative-profit-peak vault remains outside spendable cash.

## Recommended next use

Retain EN319:0007 as the clearest **same-size historical management lead** and EN327:0009 as a separately labelled capital trade-off. Do not nominate EN325's slightly higher historical total as a proven parameter winner. No strategy is promoted or registered forward automatically. A future registration should freeze one economic proposition and execution contract, keep NIFTY and SENSEX separate, and evaluate new expiries including zero-trade/missing days. Larger live risk is not justified by this screen.

All requested implementation, scoring, stress, reconstruction and reporting is complete. The remaining limitations are qualification/data limits, not unfinished simulation work. Read [VERIFICATION31.md](VERIFICATION31.md) for failures, recoveries and exact coverage;[INHERITANCE_UPDATE31.md](INHERITANCE_UPDATE31.md) for continuation instructions.
