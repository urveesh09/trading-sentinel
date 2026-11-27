# Research and transfer limits

Consulted 2026-11-27. These primary sources frame mechanisms and limitations;
none proves a profitable Indian expiry strategy for this mandate. No external
repository or model was installed, and no private trading claims were assumed.

1. [Barber, Lee, Liu and Odean, The Cross-Section of Speculator Skill](https://faculty.haas.berkeley.edu/odean/papers/day%20traders/The%20Cross-Section%20of%20Speculator%20Skill.pdf),
   Journal of Financial Markets 18 (2014), 1–24. Taiwan 1992–2006; prior-year
   ranks and next-year after-fee outcomes establish persistent skill in a small
   minority. This supports studying complete records, not the claim that all
   retail profit is luck or that those traders' strategies transfer to NIFTY.
2. [Kite order documentation](https://kite.trade/docs/connect/v3/orders/).
   Placing an order registers it with the OMS; it does not guarantee exchange
   receipt or fill. Order, exchange and fill timestamps are separate. Used for
   EN517/542's instrumentation and the correction of millisecond assumptions.
3. [Zerodha on chart ticks and execution prices](https://support.zerodha.com/category/trading-and-markets/charts-and-orders/order/articles/why-was-my-sl-order-executed-even-though-the-price-did-not-breach-my-trigger).
   Explains snapshot feeds and exchange prices absent from charts. It does
   not prove our recorder receives a packet every 250 ms or set a latency SLA.
4. [OIC, March 2026 options pricing/Greeks discussion](https://www.optionseducation.org/news/march-office-hours-faqs-option-pricing-greeks-and-market-dynamics).
   Explains direction, time decay, volatility and near-expiry sensitivity.
   Gamma is an exposure, not an entry indicator with guaranteed profit.
5. [Kaminski and Lo, When Do Stop-Loss Rules Stop Losses?](https://dspace.mit.edu/entities/publication/bb69ca4b-0cdc-487f-831d-63b2e84fafee),
   Journal of Financial Markets 18 (2014), 234–254. Process- and horizon-dependent
   stop value, with daily futures illustrations. No universal claim that an
   instant option stop improves expected return. The repository abstract was
   accessible; its PDF download returned 429, so no detailed theorem is
   attributed to that inaccessible full text here.
6. [Leung and Zhang, Optimal Trading with a Trailing Stop](https://arxiv.org/abs/1701.03960).
   Studies a specified diffusion/stopping model, including acquisition and
   liquidation. It motivates joint entry/exit contracts and sensitivity; its
   model assumptions and idealized execution are not our market evidence.
7. [Cont, Kukanov and Stoikov, The Price Impact of Order Book Events](https://arxiv.org/abs/1011.6402).
   Observed price response relates to flow/depth. Contemporaneous explanation
   is not enough for post-receipt paid prediction, especially with snapshots.
8. [Gould and Bonart, Queue Imbalance as a One-Tick-Ahead Price Predictor](https://arxiv.org/abs/1512.03492).
   Next mid-price prediction in ten Nasdaq stocks. Does not demonstrate a
   twelve-minute expiry-option edge or profitable execution after our delay.
9. [Muravyev and Pearson, Options Trading Costs Are Lower Than You Think](https://www.cicfconf.org/sites/default/files/paper_745.pdf),
   [published DOI](https://doi.org/10.1093/rfs/hhaa010). Timing around underlying
   repricing motivates EN532; our quotes must prove any remaining executable
   opportunity. No assumed discount to Indian spread/fees or passive queue fill.
10. [Lo, Mamaysky and Wang, Foundations of Technical Analysis](https://papers.ssrn.com/sol3/delivery.cfm/nber_w7613.pdf?abstractid=228099).
   Computationally specified patterns and conditional return distributions,
   with older US daily stocks. Some incremental information is not a guaranteed
   after-cost intraday option strategy. Public primary abstract consulted; the
   full-text request returned 403. No adoption of anecdotal indicators.
11. [Tsang, Directional-change research survey](https://www.bracil.net/finance/papers/Tsang-DCHorizon-2017.pdf).
   Event-driven sampling motivates distinguishing event time from clock bars.
   Confirmation is available only after the threshold crossing, not at the
   previous turning point. No claimed directional-change Sharpe is imported.

New basket, peer and news families inherit the primary-source caveats in
[SOURCES45](../2026-11-27-expiry-en501-plan/SOURCES45.md): no OI-as-seller-intent,
guessed consensus, current weights applied backward or US ETF returns imported
into Indian options. Prior synthetic power limitations remain in the archive.

The new numerical findings here come from the source-code/retained-input count
audit, not web profit stories. The local 49-rupee fee example is deliberately
illustrative and is not a published tariff or measured historical execution.
