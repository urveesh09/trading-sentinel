# Primary research and how it changes the plan

Reviewed 2026-11-26. These sources motivate mechanisms and measurement, **not a claim that an Indian expiry strategy has an edge**. Numerical grid values are our predeclared experimental choices; the papers do not recommend them. No social-media profit claim is used as evidence.

## S1: what it actually costs

[Zerodha: brokerage for resident individual accounts](https://support.zerodha.com/category/account-opening/resident-individual/ri-charges/articles/what-is-the-brokerage-at-zerodha-for-equity) states flat 20 per executed options order. Buy and sell order brokerage plus GST explains most of a roughly 49 small round trip before exchange levies/spread. Actual account terms and dated fees still need binding. A partial exchange fill is not automatically a new broker order. This motivates exact quantity and order-ID accounting, EN407 and the source economic gate.

[NSE circular NSE/FATAX/73524, March 31, 2026](https://nsearchives.nseindia.com/content/circulars/FATAX73524.pdf) specifies changed STT from April 1, 2026, including 0.15% on option premium sales. It establishes why a single undated schedule cannot be called exact multi-year broker history. The normalized old panel remains a declared research control; do not overwrite it to preserve an appealing result.

## S2: option direction, time and convexity

[CME: Options Theta](https://www.cmegroup.com/education/courses/option-greeks/theta) explains that option value responds to time as well as the underlying, and that near-ATM time decay increases near expiry. This supports testing move size, persistence and contract cost jointly, not assuming a correct direction implies option profit. EN381/383/399 investigate this. CME's examples are not Indian executable quotes, dated Greeks, or a recommendation to hold 20 minutes.

## S3: dynamic flow is different from static depth

[Cont, Kukanov and Stoikov: The Price Impact of Order Book Events](https://arxiv.org/html/1011.6402v1) studies U.S. equity best-quote changes, relating contemporaneous price changes to order-flow imbalance and depth. It motivates EN394's observed-update formulation and a price-only comparator. Contemporaneous impact is not automatically forward predictability; coarse Kite snapshots do not recover the underlying exchange message sequence.

[Gould and Bonart: Queue Imbalance as a One-Tick-Ahead Price Predictor](https://arxiv.org/abs/1512.03492) examines a short price-change prediction problem. Its horizon is not a profitable 20-minute Indian option campaign. EN394/395 must show complete costed payoff separately, and a one-day static-pressure failure cannot establish all dynamic order-flow hypotheses as false.

[Cont, Cucuringu and Zhang: Cross-Impact of Order Flow Imbalance in Equity Markets](https://arxiv.org/abs/2112.13213) distinguishes contemporaneous cross-impact from lagged prediction and evaluates additional order-flow information. It motivates a distinct basket/cross-market hypothesis, EN391/392/396. We do not transfer its coefficients or assume stock-level findings survive index-option fees.

## S4: why raw OI is not informed buyer flow

[Pan and Poteshman: The Information in Option Volume for Stock Prices, author paper](https://users.nber.org/~confer/2003/aps03/pan.pdf) uses a special buyer-initiated opening-volume dataset for individual equities. Its reported stock findings do not license interpreting public OI as signed trades; this version also reports no corresponding informed-trading evidence for index options. EN397 is therefore explicitly a distribution-change hypothesis, not “option sellers know the direction.”

[Cboe: 0DTEs Decoded, May 2, 2025](https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact/) reports balanced SPX customer flow and small net dealer-hedging impact in its studied context. This cautions against a universal story that large OI mechanically means a gamma squeeze. We do not apply Cboe's SPX flow percentages to NIFTY/SENSEX, infer dealer gamma from public OI, or add naked option sales.

## S5: sequence and variance are different prediction questions

[Adams and MacKay: Bayesian Online Changepoint Detection](https://arxiv.org/abs/0710.3742) formalizes causal sequential inference for distribution changes rather than retrospective segmentation. EN382 uses a simpler bounded CUSUM as an initial challenge; it is not presented as the authors' Bayesian algorithm or as a profitable trading signal. Any offline segmentation is a diagnostic upper bound only.

[Rosenbaum and Zhang: On the Universality of the Volatility Formation Process](https://arxiv.org/abs/2206.14114) studies volatility forecasts using many liquid stocks, with parsimonious parametric alternatives competitive with a pooled LSTM. It supports separating variance forecasting from signed returns and beginning with a low-capacity baseline in EN399. Daily-stock results do not establish expiry-minute option value or warrant fitting a large neural network to two native days.

## S6: timing and realistic execution

[Lalor and Swishchuk: Market Simulation under Adverse Selection](https://arxiv.org/abs/2409.12721), revised June 2, 2026, shows in a futures market-making setting why fill probability and adverse selection change simulated results. It supports full-path versus common-filled comparisons, not a specific Indian resting-order fill probability. Paper orders never join the actual exchange queue; a bid touch is not a confirmed fill.

## S7: basket identity

[NSE Indices: equity index methodology](https://www.niftyindices.com/Methodology/Method_NIFTY_Equity_Indices.pdf) describes constituent weighting and maintenance. EN391/392 require historically known membership/weights and sufficient covered weight rather than counting all stocks equally or projecting today's constituents backward. A methodology document is not itself the missing dated weight archive.

## S8: selection and allocation

[Bailey, Borwein, Lopez de Prado and Zhu: The Probability of Backtest Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf) addresses selection across many strategy trials and the limitations of ordinary holdout reasoning in investment research. This motivates the search ledger, complete-date comparisons and an explicit exposed-history label. Re-freezing another round does not reset past researcher knowledge or make old years fresh.

[Busseti, Ryu and Boyd: Risk-Constrained Kelly Gambling](https://web.stanford.edu/~boyd/papers/kelly.html) studies allocation with a specified outcome distribution and a drawdown constraint. It does not establish that estimated probabilities from sparse expiry data are correct. EN408 consequently treats allocation as a conditional use of measured edge, and retains flat-size and full-premium-loss comparisons; no theoretical risk guarantee is claimed here.

## Sources considered but not relied upon for new strategy claims

Intraday first-to-last-half-hour momentum was already tested as EN23 and failed after option costs. Repeating its abstract is not a new family. Generic time-series-momentum papers at monthly horizons cannot establish minute option profitability. No X post, anonymous P&L screenshot or an uninspected SSRN table is used to override our recorded economic failures. A Corsi lecture PDF retrieval timed out, so no result from its uninspected tables is asserted.
