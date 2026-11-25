# Primary research consulted for this plan

Read on2026-11-25. These sources inform test design;none supplies a proven Indian
expiry strategy or the numerical parameter grid in this plan. Proposed mechanisms
and parameter choices are our hypotheses. No social-media profit screenshots or
unverifiable win-rate claims were used as evidence.

1. [Lehalle and Mounjid:Limit Order Strategic Placement with Adverse Selection Risk
   and the Role of Latency](https://arxiv.org/abs/1610.00261).
   The authors model limit-order control under adverse selection and latency.
   Relevance:cheap fills can be conditional on subsequent adverse moves;speed and
   execution quality must be tested together. EN329/330 therefore compare whole
   books,not only price savings on filled orders. Boundary:our OHLC archive has no
   order-book imbalance or queue position,so this paper cannot validate its fills.

2. [Kharroubi and Pham:Optimal portfolio liquidation with execution cost and risk](https://arxiv.org/abs/0906.2565).
   This is a finite-horizon liquidation model with execution frictions and solvency
   constraints. Relevance:continuation versus sale is an economic decision with
   costs and remaining time,not a universal target percentage. EN335/336 use that
   distinction. Boundary:the paper does not calibrate our empirical response model
   or establish the profitability of its Indian expiry application.

3. [Bailey,Borwein,López de Prado and Zhu:The Probability of Backtest Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).
   Relevance:selection across many historical trials can produce an attractive
   backtest without reliable out-of-sample performance. We retain all62 cells,
   aliases,failures and the full prior exposure history. New ZIP dates are not
   automatically unseen strategy evidence. Boundary:no scalar overfitting metric
   can rescue inadequate trade support or establish next-expiry profits.

4. [Novy-Marx:Backtesting Strategies Based on Multiple Signals](https://www.nber.org/papers/w21329).
   The paper studies selection bias from combining signals. Relevance:mixing the
   historically best components is itself a search,not independent confirmation.
   EN338 therefore fixes component identities before their outcomes,and evaluates
   one shared wallet. Boundary:it does not show which component should trade here.

5. [Kite Connect historical candle documentation](https://kite.trade/docs/connect/v3/historical/)
   and [WebSocket packet documentation](https://kite.trade/docs/connect/v3/websocket/).
   Historical candles and streamed market-depth packets are different evidence
   types. Relevance:the one-second OHLC ZIP is a bar-path dataset;existing received
   packets contain distinct depth/clock evidence. Neither makes paper orders
   exchange-confirmed fills. Boundary:Kite documentation does not certify ICICI's
   timestamp or volume semantics;those require the supplied data contracts and
   separate validation before replay.

The RFS options-cost paper was also located,but full text retrieval was restricted.
No numerical cost or predictability claim from that inaccessible text is used.
All rupee results cited elsewhere are from our stored ledgers,not these papers.
