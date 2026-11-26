# Research sources and what they do not establish

Reviewed November26,2026. These primary papers support design questions and
evaluation methods. None establishes an edge in NIFTY/SENSEX expiry trading,
validates our historical fills or promises a return on a30,000 wallet.
All specific thresholds/grids in this proposal are our test hypotheses.

1. **Lalor and Swishchuk, Market Simulation under Adverse Selection.**
   [Author paper, version3 June2026](https://arxiv.org/abs/2409.12721).
   Studies how fill probability and adverse fills change simulated futures
   strategy performance. Application here:joint fill/payoff labels and explicit
   nonfill/adverse-selection checks in EN366/368/374. Different instruments and
   market-making setup; it does not confirm a passive Indian option fill model.

2. **Da, Filippou, Goyenko, Zhang, G.Zhou and Z.Zhou, Intraday Option Return
   Predictability.**
   [Author-listed SSRN paper](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5018430).
   Accessible indexed abstract reports intraday straddle-return patterns and
   within-day reversals associated with temporary demand pressure. Direct PDF
   requests returned403 in this review; no claim relies on uninspected detailed
   tables, strategy profitability or transaction-cost assumptions. Application:
   test common versus directional premium repricing in EN370/371. This is not
   permission to copy a US straddle rule or assume the same horizon/sign here.

3. **Gneiting and Raftery, Strictly Proper Scoring Rules, Prediction, and
   Estimation, JASA2007.**
   [Author-hosted paper](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf).
   Supports evaluating probability distributions honestly with proper scores.
   Application:Brier/log scores plus a separate monetary gate in EN368/369.
   Better probability scoring does not, by itself, establish profitable trading.

4. **Barber and Pananjady, Predictive inference for time series, ALT2026.**
   [Primary proceedings paper](https://proceedings.mlr.press/v313/barber26a.html).
   Examines temporal dependence and predictive-interval coverage under stated
   assumptions. Application:whole-date splits/resampling and no iid-style
   confidence guarantee from our dependent expiry sequences. Our empirical
   overprediction cushion is not presented as a conformal coverage theorem.

5. **Busseti, Ryu and Boyd, Risk-Constrained Kelly Gambling,2016.**
   [Author research page and manuscript](https://web.stanford.edu/~boyd/papers/kelly.html).
   Develops growth/drawdown trade-offs for a modeled outcome distribution.
   Application:the conservative discrete allocation question in EN379, with
   full-premium/cash constraints. Estimated probabilities can be wrong; no
   theoretical drawdown bound is asserted for our real trading process.

6. **Bailey and López de Prado, The Deflated Sharpe Ratio,2014.**
   [Author-hosted paper](https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf).
   Addresses selection bias/multiple trials and non-normal performance.
   Application:retain every variation, count prior research, calibrate nulls
   and keep old-history results developmental. A correction for this round
   alone cannot erase all previous exposure and human strategy selection.

7. **CME Group, Speculative Strategies with Treasury Options,2013.**
   [Exchange educational paper](https://www.cmegroup.com/content/dam/cmegroup/education/files/speculative-strategies-with-treasury-options.pdf).
   Explains the interaction of option convexity and time-value decay near
   expiration. Application:forecast net option payoff, not merely a correct
   index direction. Treasury futures options differ from our index options;
   no current Indian fee, calendar, lot or settlement rule is inferred.

The reviewed OI and option-implied-level leads from ANATOMY7 remain historical
context, not newly independent information. OI does not identify the beneficial
owner or signed dealer inventory. No social-media win or screenshot is used as
evidence that a causally executable daily doubling strategy exists.
