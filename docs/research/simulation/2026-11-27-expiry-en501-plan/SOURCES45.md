# Primary research used, and what it cannot establish

Consulted 2026-11-27. No cited paper demonstrates this wallet can profit on most
Indian expiry sessions. No external model/code was installed or executed.

* [Waudby-Smith and Ramdas, Estimating means of bounded random variables by betting](https://arxiv.org/abs/2010.09686).
  Variance-adaptive sequential inference motivates EN501. Bounds and conditional
  assumptions must match our target; a method can be valid and underpowered.
  The review's exact attainable-bound calculation is local, not a paper result.
* [Howard et al., Time-uniform, nonparametric, nonasymptotic confidence sequences](https://arxiv.org/abs/1810.08240).
  Supports explicit sequential error control, not short-horizon profitability
  or validity under arbitrary financial distribution shifts.
* [Muravyev and Pearson, Options Trading Costs Are Lower Than You Think](https://www.cicfconf.org/sites/default/files/paper_745.pdf),
  [published article](https://doi.org/10.1093/rfs/hhaa010).
  Execution timing relative to observed underlying moves matters. EN505 tests
  that mechanism with local later quotes and nonfills; it does not subtract
  the paper's US spread discount from Indian fees or assume cheap resting fills.
* [Gould and Bonart, Queue Imbalance as a One-Tick-Ahead Price Predictor](https://arxiv.org/abs/1512.03492).
  Evidence concerns the next mid-price movement in liquid Nasdaq stocks.
  That is neither a twelve-minute paid option forecast nor proof of information
  surviving a broker snapshot feed. EN506 tests those additional conditions.
* [Stoikov, Microprice author repository](https://github.com/sstoikov/microprice),
  [paper link](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2970694).
  A state-dependent fair-value estimate is a useful baseline. It is not an
  executable bid or a guaranteed trading profit; no third-party repo installed.
* [Pan and Poteshman, The Information in Option Volume for Future Stock Prices](https://www.mit.edu/~junpan/volume.pdf).
  Uses buyer-initiated opening transactions and discusses nonpublic information.
  Public OI changes do not reveal seller intent or reproduce that dataset.
  Prevents an unjustified interpretation of EN507 rather than certifying it.
* [Aleti, Bollerslev and Siggaard, Intraday Market Return Predictability Culled from the Factor Zoo](https://public.econ.duke.edu/~boller/Papers/MS_2025.pdf).
  Primary source carried from the prior review: high-frequency cross-sectional
  information differs from another transform of one index. EN508 requires
  actual local data and option economics; no ETF return/Sharpe is imported.
* [Kite WebSocket documentation](https://kite.trade/docs/connect/v3/websocket/).
  Distinguishes exchange timestamp, last-trade timestamp, daily volume and five
  depth levels. They do not expose order-by-order queues or all trade aggressors.
  Receipt time must be recorded locally; provider seconds are not subsecond
  network-latency measurements.
* [NSE real-time data description](https://www.nse.in/static/market-data/real-time-data-subscription).
  Distinguishes snapshot levels from tick-by-tick/full order-book data. Listing
  a dataset does not authorize a purchase or imply we already possess it.
* [Amaya et al., 0DTE Index Options and Market Volatility](https://cdn.cboe.com/resources/education/research_publications/gammasqueezes.pdf),
  [Cboe 2025 positioning report](https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact/).
  Dealer-position research uses richer participant data. Large public OI does
  not establish a dealer short-gamma squeeze. US results are not transported
  to NIFTY/SENSEX; no 'gamma wall' pseudo-causality is built into these families.
* [Bailey et al., Statistical Overfitting and Backtest Performance](https://sdm.lbl.gov/oapapers/ssrn-id2507040-bailey.pdf).
  Many variations can select noise. Re-freezing on the same observed dates
  does not recreate a holdout. No numerical PBO estimate is asserted here.

News/constituent families are conditional acquisition designs. No source is used
to justify guessed consensus, revised timestamps, current weights applied to
old dates, synthetic option fills or changing the owner's long-only mandate.
