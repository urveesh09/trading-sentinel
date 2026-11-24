# Primary research used for the next-family design

Checked 2026-11-24. These sources motivate experiments and measurement contracts. None establishes
a profitable NIFTY/SENSEX expiry strategy, appropriate live parameter, or guaranteed stop execution.
No paper's model assumptions are being substituted for missing historical option/quote data.

1. [Leung and Zhang, Optimal Trading with a Trailing Stop](https://arxiv.org/abs/1701.03960).
   The paper studies acquisition and liquidation jointly with a path-dependent trailing stop.
   Design inference: entry-price tolerance and the subsequent exit must be evaluated together
   (EN262/EN266), rather than selecting the exit on a single favorable acquisition price.

2. [Kaminski and Lo, When do stop-loss rules stop losses?](https://www.sciencedirect.com/science/article/abs/pii/S138641811300030X).
   Its framework makes the value of a stop conditional on price dynamics; its equity examples are
   not an expiry-options result. Design inference: distinguish temporary profit retracement from
   persistent thesis damage (EN263/EN264), without disabling hard loss protection globally.

3. [Aït-Sahalia and Mykland, How Often to Sample a Continuous-Time Process in the Presence of Market Microstructure Noise](https://www.nber.org/papers/w9611).
   High-frequency inference is affected by observation noise and sampling. Design inference:
   preserve fast safety monitoring, distinguish new observations from repeated as-of values, and
   estimate noise causally rather than assuming every rapid fluctuation is information (EN261/EN263).

4. [Huang, Lehalle and Rosenbaum, Simulating and analyzing order book data: the queue-reactive model](https://arxiv.org/abs/1312.0563).
   A state-dependent order-book model provides a framework for execution analysis. Design inference:
   match trigger, arrival, depth consumption and inventory in one event ledger (EN261/EN268).
   Displayed depth still cannot establish the queue position of our unsubmitted passive order.

5. [Lehalle and Mounjid, Limit Order Strategic Placement with Adverse Selection Risk and the Role of Latency](https://arxiv.org/abs/1610.00261).
   The study links limit-order selection, adverse selection and latency. Design inference: retain
   missed-runaway and adverse-fill outcomes when evaluating patient or capped entries (EN266/EN268).
   A cheaper fill price alone is not evidence of higher expected profit.

6. [Bailey et al., Backtest Overfitting in Financial Markets](https://escholarship.org/uc/item/4hn4t174).
   Repeated strategy search on the same history creates selection risk. Design inference: account
   for every registered variation, split by complete expiry sessions, keep prospective evidence
   separate, and compare the selected family with equally searched null/control families.

7. [Kite Connect order lifecycle documentation](https://kite.trade/docs/connect/v3/orders/).
   Order acknowledgement, execution and terminal state are distinct; order history and trade
   records supply different evidence. Design inference: accepted requests are not filled campaigns,
   and a cancellation request does not authorize a replacement against released cash (EN261/EN268).
   Research uses offline modeled acknowledgements, never live order API calls.

8. [Kite order-type manual](https://kite.trade/docs/kite/orders/).
   Limit and stop-order behavior and product restrictions must be checked for the dated instrument.
   Design inference: model bounded marketable limits and unfilled exits; do not assume every stop
   can be a guaranteed market exit. Reverify restrictions before any separate live implementation.

The proposed common-premium component in EN272 is a statistical basket-return diagnostic. It is
not an estimate of implied volatility, theta, dealer inventory or fair value, and no source above
is cited as proof that it predicts expiry returns.
