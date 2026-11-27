# Primary research and implementation sources

Accessed 2026-11-27. External evidence motivates hypotheses; none establishes an
Indian expiry-option edge or supplies parameters to copy blindly.

1. [Tsang, Ma & Chinthalapati (2024), Nowcasting directional change in high frequency
   FX markets](https://onlinelibrary.wiley.com/doi/10.1002/isaf.1552).
   Read the primary open-access article. Event time distinguishes an observed
   directional-change confirmation from a hindsight extreme. Motivates EN437's
   causal episode clocks. Its FX nowcasting result is not an after-cost expiry
   option strategy. No assumed universal overshoot rule or perfect pivot entry.

2. [Beckmeyer, Filippou, G. Zhou & Z. Zhou, Intraday Option Reversals](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5081696)
   and [coauthor's research page](https://chosenzhou.com/research).
   Primary abstract and author page accessible through search/page; direct SSRN
   fetch returned 403, so this review does not claim a full-table replication.
   Option-demand pressure can differ from underlying direction. Motivates testing
   recovery after cheapening, with a long-only implementation and costs. A
   zero-delta straddle study does not prove a fixed-lot Indian pair is delta-neutral
   or that either standalone long leg earns. Updated author-page work discusses
   intraday option return predictability; versions are not pooled as independent
   confirmations.

3. [Leung & Li, Optimal Mean Reversion Trading with Transaction Costs and Stop-Loss
   Exit](https://arxiv.org/abs/1411.5062), [primary full text](https://arxiv.org/html/1411.5062v1).
   Read the model setup and entry/exit results. Entry, exit and stop geometry are
   jointly determined when costs matter. Motivates joint EN436/EN441 economics,
   not an assumption that our index or option is an OU process.

4. [Cboe, Evaluating the Market Impact of SPX 0DTE Options](https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options/).
   Exchange analysis distinguishes gross activity from signed inventory exposure;
   it uses participant information unavailable in public OI. Supports rejecting
   seller-identity or dealer-gamma assertions in EN443. US-market evidence is not
   transplanted as a NIFTY/SENSEX coefficient.

5. [Pan & Poteshman, The Information in Option Volume for Future Stock Prices](https://www.nber.org/papers/w10925).
   Primary abstract specifies buyer-initiated opening volume. Public OI is a
   different observable. Earlier EN75/EN87 information must be represented as
   empirical features, not claimed private order-flow knowledge.

6. [Bailey et al., The Probability of Backtest Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).
   Read the primary paper. Multiple strategy choices on reused data contaminate
   apparent validation. Motivates finite grids, whole-date evaluation and one
   forward challenge; it does not license reporting a new bootstrap as untouched.

7. [Kite quotes and instruments](https://kite.trade/docs/connect/v3/market-quotes/)
   and [margin/charges API](https://kite.trade/docs/connect/v3/margins/).
   Official definitions distinguish snapshot/last-trade timestamps, visible depth,
   lot/tick/expiry identity and charges. They support explicit research limitations
   and later deployment preflight. This planning task made no provider/API calls.

No trading forum, social-media profit claim or unaudited strategy repository is
used as proof. No downloaded library/model is installed for these proposals.
