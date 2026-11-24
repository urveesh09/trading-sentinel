# Research sources and how they constrain this proposal

Primary sources checked on 2026-11-24. They motivate experiments; none demonstrates an edge in
Indian expiring index options. No repository or social-media profit claim is treated as evidence.

1. [Lehalle & Mounjid, Limit Order Strategic Placement with Adverse Selection Risk and the Role
   of Latency](https://arxiv.org/abs/1610.00261). Limit fills depend on future flow and can select
   adverse moves; latency erodes execution decisions. Relevant to EN279/280/286. This paper's
   empirical setting is not our expiry book and does not validate any proposed queue fill rate.
2. [Huang, Lehalle & Rosenbaum, Simulating and analyzing order book data: the queue-reactive
   model](https://arxiv.org/abs/1312.0563). Book state and order flow matter for execution
   simulation. Supports explicit packet/capacity consumption and execution sensitivity; it
   cannot be estimated faithfully from minute OHLC or a day's sparse snapshots.
3. [NSE, Impact Cost](https://www.nseindia.com/static/products-services/indices-impact-cost).
   Quantity and available counterparties affect acquisition cost. Relevant to fixed-lot,
   whole-quantity VWAP and liquidity-limited sizing controls. The page explains liquidity;
   it does not provide historical option depth or a universal 1% optimal cap.
4. [Kite Connect orders documentation](https://kite.trade/docs/connect/v3/orders/).
   Placement acknowledgment is not execution; order states, fills and pending quantities
   must be reconciled. Supports IOC/partial/cancel/restart mechanics. Broker documentation
   is not a source of historical fills. This proposal sends no orders or API calls.
5. [Leung & Zhang, Optimal Trading with a Trailing Stop](https://arxiv.org/abs/1701.03960).
   Acquisition and liquidation are jointly path-dependent. Supports separating price-only
   diagnostics from full stateful replays and management changes from entry changes. Its
   diffusion/example model does not prescribe a profitable expiry target or stop.
6. [Petrov, Golub & Olsen, Instantaneous Volatility Seasonality of High-Frequency Markets in
   Directional-Change Intrinsic Time](https://www.mdpi.com/1911-8074/12/2/54).
   Event-time representations can differ from fixed-clock sampling. Motivates the clock
   comparison in EN282 and episode renewal in EN284; no forecasting or profit claim is
   transferred from its forex/Bitcoin/index volatility analysis to options.
7. [Bailey, Borwein, Lopez de Prado & Zhu, The Probability of Backtest
   Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).
   Repeated model/parameter selection can create false discoveries. Supports a complete
   searched-family ledger, equally searched nulls and genuinely prospective evaluation.
   Retrospective walk-forward checks do not erase previous exposure to the dates.

The concrete parameter grids below are hypotheses chosen from Sentinel's observed failure
mechanisms, not parameters asserted by these papers to be optimal. New feature feasibility
and alias checks must precede financial scoring.
