# Independent review of EN211–EN225

Reviewed developer source freeze `0e5ae036` and results `fe8db9f3` on November 24,
2026. Dev research only. This review does not implement or score a new strategy.

## Conclusion

The reported financial results and zero-nominee verdict reproduce under the
registered model. I found no cash/fee/ledger defect that explains away the losses.
That is narrower than establishing correct historical broker fills, dated
contracts, a complete opportunity search, or a profitable future strategy.

There is substantial historical improvement over the native research reference.
The early-add parent makes 58,691.42 independently and 59,108.88 continuously on
NIFTY under adverse modeled fills. It remains dependent on exceptional days,
loses the covered 2026 period, and halts under its legacy controller. The apparent
contradiction between 'we improved' and 'no successor qualifies' disappears once
historical profit, drawdown, execution robustness and fresh evidence are reported
separately. A reference with different lot/risk restrictions is not a fair proof
of strategy alpha merely because its total is smaller.

## Verification actually performed here

See `audit22.py`, `audit22.json`, `stress-audit22.json`, `diagnostics22.json`.

- Round-21 source and receipt freeze hashes pass, including earlier frozen studies.
- Re-ran all **42 mechanics tests**, without the receipt-writing flag: PASS.
- Opened and hash-checked every unique score and stress archive member:
  **344 + 684 = 1,028 files**. Archive ZIP hashes match the published manifest.
- Re-ran the published financial/rule reconstruction over all 344 score files:
  **808 indexed records, 166,788 fee events, 643,051 marks, 30,108 rule rechecks,
  688 continuous wallet paths**. Independently authored cash/whole-lot event
  identities and year sums also agree. The reused reconstruction is disclosed;
  this is not a claim to have written a second independent fill engine.
- Rechecked all **1,332 indexed / 684 unique stress files**: 42,576 fee events,
  149,964 marks and 9,587 rule checks.
- Freshly reproduced six complete records, including every scenario/wallet/delay
  arm: P21/NIFTY, P21/BOTH, native/NIFTY, EN212:0001/NIFTY,
  EN217:0007/NIFTY and EN220:0003/NIFTY. Exact equality.
- Re-derived every classification and the empty nominee list from the archives.
- Reproduced the market-regime census and separately traced admissions and the
  seven funded 2026 NIFTY campaign paths.

The developer's 102 parity cases and 74 fresh reruns remain their hash-bound
receipts; I did not personally rerun those entire panels. This review read and
decompressed every archive member; it did not repeat their physical restore into
a fresh folder. No full runtime engine suite was run or needed for this
research-only review. Production was not inspected or modified.

## Why the book is inactive

The funnel below is from the unchanged source and adverse independent reference.
Raw parent bars are strategy-direction outputs before `data18.plans` performs
window/coverage/contract selection. They are already filtered outputs, not all
price opportunities. Repeated same-day signals are not independent opportunities.

| NIFTY | Parent signal bars / days | Selected plan bars / days | Funded campaigns / days |
|---|---:|---:|---:|
| 2023 | 10 / 8 | 6 / 5 | 5 / 5 |
| 2024 | 21 / 15 | 15 / 12 | 13 / 12 |
| 2025 | 21 / 17 | 15 / 12 | 12 / 11 |
| Covered 2026 | 13 / 8 | 10 / 8 | 7 / 7 |
| Total | **65 / 48** | **46 / 37** | **37 / 35** |

The primary bottleneck is the admission logic: it gives no direction on 149 of
197 days. Further selection removes eleven signal days, and funding removes two
more. This does not establish that the rejected days were profitable to trade.
It establishes where to investigate. A gate-by-gate rejection census must include
all failed gates, not just the first failure.

`data18.plans` selects contracts with a fixed 2,500 allowance before the newer
capital/addition settings act. This preserves earlier parity intentionally; it
is not itself a cash bug. It means a 10,000 day maximum does not create broader
admissions or make initially rejected contracts eligible. New entry research must
start before this cache and keep price/affordability selection explicit.

Both indices must be traced separately. SENSEX generated direction on only six
days in its 63-session cohort and funded six campaigns. A SENSEX management rule
that changes two tickets cannot be judged as a robust entry strategy.

## Why the 2026 losses are not simply 'wrong direction'

The published 70% figure is seven favorable 12-minute index moves out of ten
selected signal bars. There are only seven funded campaigns. Among those seven,
five were in the favorable index direction at the same 12-minute horizon.
Repeated signals and two rejected orders explain the population difference.

All seven options campaigns nevertheless lost under their actual exits. The
12-minute index endpoint is not an option's actual liquidation return: stops can
occur earlier, a small underlying move can fail to pay the premium/costs, and
adverse reversals can dominate several small correct forecasts. Do not attribute
the gap specifically to theta, volatility or delta without a matched price
decomposition; those are plausible mechanisms, not established attribution here.

| Funded NIFTY date | Exit | Maximum observed campaign net before exit | Final net |
|---|---|---:|---:|
| 2026-02-17 | STOP | -654.33 | -660.82 |
| 2026-03-02 | TRAIL | **1,059.00** | **-1,872.33** |
| 2026-04-07 | TIME | 482.51 | -558.73 |
| 2026-04-21 | STOP | 376.30 | -1,063.92 |
| 2026-05-26 | STOP | -324.72 | -947.52 |
| 2026-09-01 | STOP | -539.34 | -928.59 |
| 2026-09-22 | TIME | -101.01 | -217.79 |

These maxima are completed-observation liquidation estimates in the campaign
history, not prices an actual order is proven to have filled. They are diagnostic
upper opportunities, not a new sell-at-the-peak strategy.

On March 2 the core bought at 14.60, additions at 21.90 and 23.80, then all sold
at 12.10 under the model. The core lost 376.07; the campaign lost 1,872.33.
Pyramiding amplified a transient move and the reversal. The next study should
distinguish persistent continuation from temporary profitability before paying
for additional exposure, without importing a rule learned from this date alone.

The four STOP exits cost 3,600.85, the trail cost 1,872.33 and two time exits
cost 776.52, totaling 6,249.70. A blanket 'faster stop' is not demonstrated to
solve this. Earlier rounds and this round also cut major winners with stricter
exits. A new exit hypothesis must assess both saved losses and sacrificed tails.

## Corrections and qualifications to the interpretation

1. **'All baseline entries lose, therefore exits cannot fix 2026' is too strong.**
   The valid statement is that none of this registered grid made aggregate NIFTY
   2026 positive. EN215 itself turns March 2 into a winning session but loses
   materially elsewhere. The path table demonstrates room for management,
   without proving a learnable profitable exit policy.
2. **'No strategy beats what we have' needs its comparator and criterion.**
   Earlier additions improve historical money; no configuration clears every
   registered robustness screen. Calling all those mechanisms worthless discards
   real descriptive findings. Calling them qualified ignores recent losses.
3. **ATM failed purchases are not predictive success.** The developer correctly
   disclosed that 19 of 35 attempted ATM additions were unaffordable at 2,500,
   including every 2026 attempt. Any proposed contract benefit must be split into
   fill coverage, quantity, exposure and same-trade payoff; also compare simply
   not adding. One ATM lot cannot be fractionally purchased.
4. **The one-minute delay stress is a price-limit and sizing experiment too.**
   It can remove the March 28, 2024 winner entirely. A wider limit sizes fewer
   lots even at normal speed. It does not show that every one-second live delay
   loses the edge, or that unrestricted market buying fixes it.
5. **Activation is not adequate support.** The phase-zero labels contain only
   22 ACTIVE cells, 19 BELOW_SUPPORT_FLOOR, 21 ACTIVATION_LIMITED and three
   references. Some ratchet/contract subcomponents never bind even though the
   overall configuration changes a path. Report subcomponent counts separately.
6. **2026 is the covered sample, not a complete year or 84 independent bets.**
   The same-minute book ends October 27 for NIFTY and October 8 for SENSEX.
   Cash days belong in daily returns but are not failed trade forecasts.
7. **'Wallet' in the tables usually means cumulative net P, not spendable cash.**
   P21 NIFTY continuous P is 59,108.88. Spendable cash is 57,476.54 and the
   protected profit vault is 31,632.34, totaling 89,108.88 including initial
   capital. Keep these three fields separate in future reports.
8. **The model is still normalized, not dated broker reconstruction.** Fixed
   65/20 units, proxy spreads and minute-volume capacity do not establish
   historical whole-lot affordability or executable multi-lot depth. Retain the
   normalized parity arm, but require a separate dated-contract/fee evidence arm
   before historical-operational or deployability claims. Missing metadata is
   unavailable, not a convenient guessed lot size.
9. **Packet absence is scoped.** No packet sessions overlap this scored minute
   cohort, so EN211/219's registered matched comparisons correctly did not run.
   A standalone packet-derived pilot on the recorded expiry could still debug
   an event engine if its full inputs exist. Ten expiries is a collection/support
   target, not a prerequisite to a single mechanical rehearsal. It would not
   establish an edge or actual passive queue fills.

## What survives as useful evidence

- Early gain-only adds and the futures-noise permission amplify historical
  winners. They have not solved selection of recent opportunities and worsen
  some reversals. Keep them as controlled components, not a proven successor.
- A 2,500 ATM budget is an important integer-lot constraint. Joint signal,
  contract and quantity selection is more useful than calling an unaffordable
  contract 'better'.
- Tight earned-profit floors cost 13–16k because major winners first give back
  small gains. Preserve a controlled tail while testing contextual management.
- Shared capital can improve participation and cash allocation, but cannot
  convert two weak entries into a forecast edge or justify a loss-brake reset.
- Signal onset, payoff magnitude and executable entry price need separate tests.
  More indicators attached to the same 37 campaigns cannot measure broad
  opportunity coverage.

## Research: mechanisms versus actionable information

[Cont, Kukanov and Stoikov](https://arxiv.org/abs/1011.6402) explain short-interval
price changes using order-flow imbalance and depth in US stocks. This motivates
testing event data, but explaining the same interval is not forecasting the next
interval after our latency and costs. Snapshot imbalance is also not their full
order-event measure.

[Baltussen, Da, Lammers and Martens](https://academicweb.nd.edu/~zda/intramom.pdf)
link intraday momentum to hedging demand in a broad futures sample. Their effect
does not establish profitable Indian expiry-option buying at an arbitrary
minute. The direction, size and decay of the option payoff must still be tested.

[Pan and Poteshman](https://www.mit.edu/~junpan/volume.pdf) use buyer-initiated
opening option volume in a special dataset to forecast individual stock returns.
Our total volume/OI fields do not identify those categories. Do not call a put-OI
increase 'sellers adding' as an observed fact. [CME's definition](https://www.cmegroup.com/market-data/volume-open-interest/about.html)
explicitly includes a buyer and seller for an open contract.

[Cboe's 0DTE analysis](https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options/)
uses exchange-level customer/dealer and buy/sell classifications to measure net
gamma. OI alone cannot recover that position sign. Do not manufacture a reliable
dealer-gamma switch from a public chain.

[CME's theta explanation](https://www.cmegroup.com/education/courses/option-greeks/theta.hideSubnav.educationIframe.html.html.html?hideAddThisExt=y&hideFooter=y&hideHeader=y&hideRightRail=y)
explains why option price depends on time as well as the underlying. This supports
forecasting net payoff rather than direction alone, not assuming every expiry
buyer must lose.

[Leung and Li](https://arxiv.org/abs/1411.5062) jointly model entry, exit, stop and
costs in a mean-reverting spread. Their assumptions do not make a decaying option
premium an OU process. Use cost-aware joint decisions as a design principle,
not their analytic barriers as ready-made expiry settings.

[Adegboye, Kampouridis and Otero](https://link.springer.com/article/10.1007/s10462-022-10307-0)
study directional-change sampling on FX data. A causal event clock is useful to
test; its FX result and genetic search do not validate a new NIFTY option edge.

[Gârleanu and Pedersen](https://archive.nyu.edu/jspui/bitstream/2451/28346/2/DynamicTrading.pdf)
provide a transaction-cost-aware dynamic trading framework. This motivates
partial adjustment and time-varying decisions, not automatic profitable adds.

[Bailey et al.](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf) explain
why repeated selection inflates backtest evidence. A newly committed plan does
not make already-examined 2023–26 history unseen. [Chronological splitting](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html)
avoids future-to-past training, but cannot erase this human research exposure.

## Next action

Use `FAMILIES_EN226_EN240.md`. The 15 families contain 97 bounded proposed
configurations plus controls. They change the opportunity-generating layer and
cost/payoff decision layer, with explicit diagnostic tasks. No result, success
probability, daily-income guarantee, download or deployment is asserted.
