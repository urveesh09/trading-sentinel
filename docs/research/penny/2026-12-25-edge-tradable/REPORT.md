# EDGE overnight: what it does, why it does not earn, and what would (Dec 25, 2026)

Research only, Dev only. Nothing here is in the runtime. Plan and rules: `PLAN.md` (frozen f84ca5e1, amendment A1 frozen 1641ba53). Raw output: `results/`.

## Why today's book does not earn
| Per live trade (128 trades, Oct 5 - Dec 24) | % |
|---|---:|
| Official close -> next open | +0.93 |
| 15:20 price -> close | -0.13 |
| Buying above the last price | -0.44 |
| Charges (about Rs 8,000 a ticket) | -0.43 |
| Net (booked) | -0.09 |

1. **The gain is in stocks too thin to trade.** Signal-day traded value under Rs 50 lakh: +1.38% a night, but 0.91% paid over the close and 1.46% lost
   between the open and the 09:17 bid. Rs 5 crore or more: +0.63%, about 0.0-0.15% paid, and the opening auction could take the order on 14 of 14 mornings.
2. **The booked sale is too kind for thin stocks.** Trades with a recorded auction size: 17 thin ones +703 booked, -895 at the size the auction really had;
   11 heavily traded ones -525 booked and -525 real.
3. **Ties are broken by list order.** 83 of 128 picks had the top score 1.0; three-pick nights came out A-Z on 28 of 37 (6 expected). Not shown to cost money, only not a decision.
4. **"MR" is not a fall.** `intra_drop` is (close - low) / close: how far the price has bounced off its low.
5. Replayed Sep 2025 - Dec 2026 on daily bars: +14,058 as the paper books it, **-18,651** with measured buy and sell costs.

## Scores (two tickets, fixed Rs 25,000, honest costs)
| Test | Window | Trades | Net | Per trade | Months + | Worst fall | Verdict |
|---|---|---:|---:|---:|---:|---:|---|
| Rule: >= Rs 5 crore traded that day | 2019-04..2022-12, daily bars | 1,129 | +87,384 | +0.62% | 36/45 | 9,087 | FAIL on worst fall (limit 6,250), passes the rest |
| Same | 2023-01..2025-06, daily bars | 966 | +61,083 | +0.51% | 26/30 | 6,485 | FAIL on worst fall, passes the rest |
| **Rule at the real 15:15 price** | 2024-01..2025-06 | 467 | **+25,230** | +0.43% | 15/18 | 3,068 | supporting check, run after A1 (not pre-registered) |
| **Rule at the real 15:15 price** | 2025-09..2026-12 | 394 | **+6,952** | +0.14% | 10/16 | 6,836 | weak; Q4 2026 -2,424 |
| Learned picker (T2) | 2025-09..2026-12, daily bars | 624 | +43,383 | +0.56% | 14/16 | 3,391 | passed, then broken by A1 |
| Learned picker at 15:15, stocks only (A1) | 2025-09..2026-12 | 616 | +9,044 | +0.12% | 8/16 | 6,905 | **FAIL**: first half -991, t 1.3, Nov-Dec -6,905 |

Both 15:15 windows of the rule together: 861 trades, +32,182, t by night 3.35, +19,508 without the best 10. The threshold and the two tickets were chosen
on 2025-26. The live book's own heavily traded picks (46 trades since Oct 5) lost Rs 1,435, so the recent weakness is real.
Rs 1 lakh wallet, same trades: +122,562 and +45,953 (worst fall 10,795 and 22,086): the fixed sale charge shrinks.

## Anatomy of the rule (15:15 prices; `results/anatomy.txt`)
- **Won:** 2024 Q1-Q3 (+21,596), 2026 Q2-Q3 (+14,011). **Lost:** 2025 Q4 - 2026 Q1 (-4,941) and 2026 Q4 (-2,424).
- Almost all picks are risers (824 of 861). Best band 12-21% up: +8,445 and +4,365.
- Rs 35-60 stocks: +11,595 then -7,038. No price rule follows from that.
- Charges take 20,156 of 45,386 gross, then 16,992 of 23,944 gross.
- Worst: MOKSH -13.6%, RPOWER -10.1%, GNRL -9.7%. Best: ASHOKAMET +20.0%, COFFEEDAY +13.6%.
- Order among the picks hardly matters: random order +19,110 / +5,474, most traded first +22,369 / +5,522, scan order +25,230 / +6,952.
- **Good parts:** sellable, positive in both windows, scales with the wallet. **Bad parts:** thin after charges, weak in a falling small-cap market, losing now.

## Tried and dropped
- Stop-buy 0.5-3% under the upper limit, before it locks: -1.17% to +0.45% before charges; 62-94% fall back.
- Stocks within 2% of the limit that still have sellers: about +0.4 to +1.2% a night, no better than the rest.
- Learned picker: about half its first result was gold and silver funds; the rest leaned on the closing price.

## Limits
Yahoo hourly bars, 15:15 stands in for 15:20; 8-14% of stock-days had no price; buy cost set at 0.15% from 48 live buys; auction size from 14 mornings;
the older pool is 2025-26 band membership (survivorship); JETFREIGHT was wrongly dropped as a fund in the 2025-26 run. All these years are now seen: only forward paper can settle it.
Kite minute history was not used (the saved login had expired).

## Recommendation
Shadow = this rule (same scan, >= Rs 5 crore traded by 15:20, two equal tickets, visible asks, opening-auction sale), in place of the after-close shadow,
whose fillable orders lost. Book every sale at what the auction could take. Judge after 40 or more closed trades. No real money before that.
