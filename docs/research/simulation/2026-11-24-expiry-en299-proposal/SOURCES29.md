# Primary research and how it is used

Accessed 2026-11-24. External research motivates mechanisms; it is not evidence that a particular
NIFTY/SENSEX strategy earns. No social-media screenshots, retrospective chart winners or invented
win rates enter the proposal.

| Primary source | Useful mechanism | Scope limit / family |
|---|---|---|
| [Lehalle & Mounjid, Limit Order Strategic Placement with Adverse Selection Risk and the Role of Latency](https://arxiv.org/abs/1610.00261) | A filled passive buy can select an adverse move; useful information decays with latency. | Motivates pre-send revalidation and common/exclusive fill attribution, EN300/309. It does not validate our minute fill probabilities or establish an Indian expiry alpha. |
| [Leung & Zhang, Optimal Trading with a Trailing Stop](https://arxiv.org/abs/1701.03960) | Acquisition, liquidation and trailing stops form a joint, path-dependent decision. | Motivates conditional banking and continuation-value comparisons, EN304/305. Their diffusion example is not a model calibrated to these expiry options. |
| [Busseti, Ryu & Boyd, Risk-Constrained Kelly Gambling](https://web.stanford.edu/~boyd/papers/kelly.html) | Growth and drawdown must be considered together under an explicit distributional model. | EN312 studies reserve/headroom empirically; it does not claim their theoretical probability bound or use a Kelly estimate from five trades. |
| [Sun & Boyd, Distributional Robust Kelly Gambling](https://web.stanford.edu/~boyd/papers/robust_kelly.html) | Optimize against uncertainty in the return distribution rather than one favorable fitted distribution. | Motivates EN313's worst-mode disclosure. Our three fill scenarios are stress assumptions, not a statistically estimated ambiguity set or certified worst case. |
| [Kite Connect orders documentation](https://kite.trade/docs/connect/v3/orders/) | Order acknowledgment, status, trades and cancellation are distinct; partial fills need reconciliation. | EN299/303/308/309 lifecycle. No broker endpoints were called and this proposal sends no orders. |

The hypotheses and finite parameter grids are our proposals. Research supplies reasons to test
them, not a prediction that they will succeed. Preserving a profitable tail and deleting every
loser cannot be assumed simultaneously: decisions must depend on evidence available at the time.
