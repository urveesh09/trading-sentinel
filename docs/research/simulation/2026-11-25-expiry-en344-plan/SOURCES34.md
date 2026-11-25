# Research used for this plan

Checked November25,2026. These primary sources motivate questions and controls;
none proves a profitable NIFTY/SENSEX expiry strategy. The parameter values and
family constructions are our hypotheses,not thresholds recommended by these
authors. No repo trading algorithm was copied or run against live services.

1. [Gârleanu & Pedersen, Dynamic Trading with Predictable Returns and Transaction Costs](https://www.nber.org/papers/w15205),
   published Journal of Finance2013. The primary abstract describes trading rules
   that account jointly for predictable returns,signal decay and trading costs.
   Application here:EN344 distinguishes forecast horizon from cost;345 limits
   the price paid;351 treats model disagreement explicitly. Their empirical
   application is commodity futures,not expiring Indian options. NBER search
   abstract was accessible;direct open returned403 and the author's PDF timed
   out,so this plan does not claim a full-text replication or optimal control.

2. [Lehalle & Mounjid, Limit Order Strategic Placement with Adverse Selection Risk and the Role of Latency](https://arxiv.org/abs/1610.00261),
   primary paper/abstract,v4March2018. It examines adverse selection and how
   latency reduces the value of order-placement information. Application here:
   EN345/356 separate admission from price/capacity and never infer a passive
   fill from a candle touch. Our bars lack their labelled trade/book data;no
   queue model or fill probability is claimed from this paper.

3. [Barndorff-Nielsen & Shephard, Power and Bipower Variation with Stochastic Volatility and Jumps](https://public.econ.duke.edu/~get/browse/courses/883/Spr16/COURSE-MATERIALS/Z_Papers/BNSJFEC2004.pdf),
   Journal of Financial Econometrics2004,author paper via Duke. The paper develops
   methods for separating continuous variation from jump contributions under
   stated conditions. Application here:348/349 distinguish a concentrated shock
   from distributed local movement. Our finite RMS/variance/concentration rules
   are descriptive proxies,not their asymptotic jump test or a directional edge.
   No significance threshold is borrowed from an inappropriate tiny window.

4. [Bollen & Whaley, Does Net Buying Pressure Affect the Shape of Implied Volatility Functions?](https://onlinelibrary.wiley.com/doi/full/10.1111/j.1540-6261.2004.00647.x),
   Journal of Finance2004. Their research links observed options demand and
   implied-volatility changes. Application here:EN350 tests common option-price
   repricing separately from directional movement. We do not observe their signed
   order flow,and call/put price differences do not identify dealer inventory,
   buyers versus sellers or IV by themselves. The family is an empirical price
   condition,not a reconstruction of their demand measure or a short-option trade.

5. [OCC Options Industry Council, April Office Hours FAQs](https://www.optionseducation.org/news/april-office-hours-faqs-options-strategy-time-decay-and-market-mechanics),
   April2026,official educational material. It explains the near-expiry interaction
   of price sensitivity and rapid time decay. Application here:every entry must
   be evaluated through its actual option costs and realized option payoff;being
   right about the index is insufficient. It does not provide a NIFTY/SENSEX
   trading signal or authorize a risk level. No unrelated U.S. contract or market
   rule is imported into the historical Indian calendar.

6. [Bailey, Borwein, López de Prado & Zhu, The Probability of Backtest Overfitting](https://carmamaths.org/resources/jon/backtest2.pdf),
   author manuscript,November2014 version read;later publication exists. It
   addresses selection among many backtests and the weakness of naive validation.
   Application here:finite68-cell ledger,aliases accounted for,unchanged source
   freezes,all failures retained,and no forward qualification from exposed
   history. A bootstrap,CSCV or sophisticated model cannot make the already-studied
   dates untouched or two native days into sufficient independent evidence.

Source access is recorded honestly above. No broad return estimate,profit target
or chance of success is inferred from these papers. The plan is testable because
its rules are causal and comparisons explicit,not because a publication guarantees
that a retail long-option strategy can monetize the same mechanism.
