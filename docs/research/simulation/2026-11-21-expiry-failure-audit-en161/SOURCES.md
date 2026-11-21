# Primary sources consulted November21,2026

Sources motivate falsifiable mechanisms; none proves a NIFTY/SENSEX profit edge.
Numerical thresholds in the family plan are our bounded research choices.

1. [OIC, Gamma](https://www.optionseducation.org/advancedconcepts/gamma) and
   [OIC, Theta](https://www.optionseducation.org/advancedconcepts/theta).
   Explain moneyness/expiry-dependent sensitivity and accelerating time erosion.
   Used to distinguish a capacity for large option returns from knowledge of
   direction/timing, and to justify testing horizon/payoff jointly. High gamma
   does not mean a far-OTM cheap option has maximum gamma at entry.
2. [Cboe, 0DTEs Decoded: Positioning, Trends, and Market Impact](https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact/).
   Uses net actual positioning for its SPX discussion. We do not infer dealer
   hedging or informed sellers from aggregate Indian OI. US results are not an
   estimate of Indian liquidity or profitability.
3. [Interactive Brokers, how option open interest is determined](https://www.interactivebrokers.com/support/faq/content/option-open-interest-determined-40363703).
   Both sides' opening/closing elections determine OI. Increasing OI alone
   cannot identify who has information or make an observed price cause tradable.
4. [Lehalle and Mounjid, Limit Order Strategic Placement with Adverse Selection
   Risk and the Role of Latency](https://arxiv.org/abs/1610.00261).
   Primary microstructure model: execution probability, adverse selection and
   delay interact. Supports separating fill mechanics and signal economics.
   Does not validate our historical volume-participation fill assumptions.
5. [Leung and Zhang, Optimal Trading with a Trailing Stop](https://arxiv.org/abs/1701.03960).
   Joint entry/liquidation/profit-taking under a specified stochastic model.
   Motivation for testing a joint payoff/stop/horizon design rather than only
   tightening an exit. No imported optimal threshold is assumed valid here.
6. [Bailey, Borwein, Lopez de Prado and Zhu, The Probability of Backtest
   Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).
   Selection across many investment backtests can manufacture apparent skill.
   Supports bounding grids and reserving new evidence; it does not make all
   tail strategies unprofitable or supply a significance test for this audit.
7. [Cawley and Talbot, On Over-fitting in Model Selection and Subsequent
   Selection Bias in Performance Evaluation](https://www.jmlr.org/papers/v11/cawley10a.html).
   Choosing the model can overfit the evaluation itself. All sessions used in
   these expiry rounds remain exposed even if the next source freeze is new.
8. [Kite WebSocket documentation](https://kite.trade/docs/connect/v3/websocket/).
   Timestamp/depth fields needed for future executable lead tests. Candles,
   sampled depth and paper orders do not reconstruct true exchange queue fills.

SEBI's aggregate retail-loss studies were checked for context but are not an
explanation of our specific code failures and are not used to reject a family.
No social-media success examples or claimed100%-accurate indicators are taken
as evidence. AUDIT.md's conclusions are drawn from the local measured records.
