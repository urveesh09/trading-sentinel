# Primary research checked, and what it changes

Checked 2026-11-28. The hypotheses are ours; none of these sources demonstrates
a profitable NIFTY/SENSEX strategy at our costs, feed or capital.

1. [Cont, Kukanov and Stoikov, The Price Impact of Order Book Events](https://arxiv.org/abs/1011.6402).
   Studies NYSE stocks and a relationship between price change and best-level
   order-flow imbalance over intervals. This motivates distinguishing genuine
   quote-state evidence from repeated displays, **not** importing an after-
   arrival forecast. Our inference: explaining an already observed interval
   does not establish the next paid option move. Relevant to EN529 and why
   another uncalibrated OFI predictor is not included.
2. [Ma and Smith, Optimal two-parameter portfolio management with transaction costs](https://arxiv.org/abs/2411.07949).
   A simplified single-asset signal model analyzes filtering and a no-trade
   zone's interaction with trading frequency. It motivates distinct entry and
   exit hysteresis rather than treating every tick as actionable. It does not
   select our bands, estimate an Indian option edge or justify risk scaling.
   EN538 must measure noise and paid tradeoffs on its own observations.
3. [Leung and Li, Optimal Mean Reversion Trading with Transaction Costs and Stop-Loss Exit](https://arxiv.org/abs/1411.5062).
   Uses a mean-reverting spread model with transaction costs and jointly
   dependent entry/exit regions. The transferable design lesson is to test
   entry/exit interactions (EN536), not transplant the OU assumptions or
   analytical thresholds to a decaying long expiry option.
4. [CME, Squeezing the Spread: Inside E-mini Equity Options Tick Change](https://www.cmegroup.com/articles/2026/squeezing-the-spread-inside-e-mini-equity-options-tick-change.html).
   Its US option market study separates nominal premium buckets when examining
   spread/depth. This motivates EN553's actual point-in-time menu, premium and
   physical liquidity accounting rather than inferring cost from moneyness
   alone. Reported US tick changes/spread reductions are not parameters for
   NIFTY or SENSEX and are not copied into fills.
5. [Kite full WebSocket format](https://kite.trade/docs/connect/v3/websocket/)
   and [orders](https://kite.trade/docs/connect/v3/orders/).
   Full mode provides five-level depth; order registration does not attest
   execution. These bound what our recorded Q and hypothetical arrival can
   establish, and why EN542 must await actual modeled later fill confirmation.
   No websocket connection or broker order was opened in this review.

No social-media profit claim, US Sharpe, theoretical fill, signed dealer gamma
inferred from bare OI, or unsupported learned model enters the proposal.
