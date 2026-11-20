# Primary research consulted for successor families

Accessed November20,2026. These sources motivate mechanisms and falsification;
they do not prove a NIFTY/SENSEX edge or set our numerical thresholds. No quotes.

1. [OIC Gamma](https://www.optionseducation.org/advancedconcepts/gamma).
   Near-expiry sensitivity depends strongly on moneyness and time. This motivates
   EN146's time-scaled contract distance rather than a fixed rupee premium or
   simply buying whichever is nearest. Gamma is a sensitivity, not a forecast.
   Our scaling variables are proxies, not a calibrated option pricing theorem.

2. [Leung and Zhang, Optimal Trading with a Trailing Stop](https://arxiv.org/abs/1701.03960).
   Jointly studies acquisition and liquidation under a specified diffusion and
   trailing constraint, including profit-taking. It motivates distinguishing
   a completed underlying thesis, failing payoff transmission and profit
   exhaustion (EN149/152/153), and testing their interactions. Its assumptions
   do not establish the correct expiry target, trail or holding time.

3. [Lehalle and Mounjid, Limit Order Strategic Placement with Adverse Selection
   Risk and the Role of Latency](https://arxiv.org/abs/1610.00261).
   Fill probability, adverse selection and control delay interact. This informs
   EN147/150 and the common-executor prerequisite. A more patient order is not
   automatically a cheaper successful trade. The paper does not supply our
   fill rate, broker latency or exchange queue position.

4. [Cont, Kukanov and Stoikov, The Price Impact of Order Book Events](https://arxiv.org/abs/1011.6402).
   Relates contemporaneous stock-price changes to order-flow imbalance and
   depth. Used to separate causes of observed movement from information still
   usable after arrival. It is not a theorem that public OI or stock prices
   forecast an executable future option return. EN154 requires a measured
   lead after futures and quote latency are accounted for.

5. [Cboe, Evaluating the Market Impact of SPX 0DTE Options](https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options/).
   Exchange analysis uses actual net positioning rather than inferring dealer
   hedging from gross option activity alone. This is why we reject a made-up
   dealer-gamma signal from aggregate OI and keep EN151 an empirical innovation
   test. U.S. SPX conclusions do not establish Indian index dynamics.

6. [ECB, The risks from hidden leverage in short-term equity options](https://www.ecb.europa.eu/press/financial-stability-publications/fsr/focus/2023/html/ecb.fsrbox202311_02~0cf2c71d00.en.html).
   Discusses near-expiry leverage/sensitivities and possible hedging feedback,
   noting that portfolio hedges can offset. It motivates capped full-premium
   risk, observed rather than assumed feedback, and EN148's explicit risk
   allocation test. An expiry's capacity for big moves is not a profit forecast.

7. [Kite WebSocket streaming documentation](https://kite.trade/docs/connect/v3/websocket/).
   Documents timestamps, streaming modes and displayed depth required for a
   causal tape. Motivates EN147/150/154's receive-time and quote-age controls.
   A documented field does not prove our recorder captured all events or that
   historical candles contain executable depth. No recorder changes are made.

8. [Cawley and Talbot, On Over-fitting in Model Selection and Subsequent
   Selection Bias in Performance Evaluation](https://www.jmlr.org/papers/v11/cawley10a.html).
   Model selection can itself overfit noisy evaluation outcomes. It supports
   bounded predeclared grids, actual mechanism support, date-level dependence,
   fixed-component controls, all failed trials and separate future validation.
   Another frozen round on the same archive is still development evidence.

Other 0DTE papers and public strategy material were searched for context, but
no unattributed indicator recipe, social-media success claim or backtest profit
was imported as evidence. Only the primary sources above underpin this handoff.
