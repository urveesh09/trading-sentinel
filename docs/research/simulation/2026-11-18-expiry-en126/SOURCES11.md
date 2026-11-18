# Primary research consulted for round 11

Accessed November18,2026. Sources motivate questions; none demonstrates profit
for our indices, our fills or these proposed policies. All numerical Sentinel
claims come from local frozen evidence, not these papers. No quoted passages.

1. [Leung and Zhang, Optimal Trading with a Trailing Stop](https://arxiv.org/html/1701.03960v2).
   The paper jointly treats entry and liquidation with a trailing constraint;
   a profit-taking boundary can coexist with that trail. This supports testing
   banking versus waiting as coupled decisions. Its diffusion assumptions and
   illustrative price process do not establish the right +100% target or
   eight/twelve-minute limit for expiry options. Used for EN126–128/133.

2. [Leung and Li, Optimal Mean Reversion Trading with Transaction Costs and
   Stop-Loss Exit](https://arxiv.org/abs/1411.5062).
   Entry/exit regions depend on transaction costs and loss constraints in a
   modelled mean-reverting spread. A directionally sensible fade may still
   be economically unattractive. This is a reason to stop repeating cheap-option
   range fades after EN117, not a theorem that all range trading must lose.

3. [Lehalle and Mounjid, Limit Order Strategic Placement with Adverse Selection
   Risk and the Role of Latency](https://arxiv.org/abs/1610.00261).
   Fill probability and subsequent price change are coupled, and delay changes
   order-control value. Supports arrival-aware capped orders and cancellation
   accounting (EN131). Their evidence concerns limit-order placement; it does
   not measure our latency, confirm our paper fills or justify chasing any price.

4. [Cont, Kukanov and Stoikov, The Price Impact of Order Book Events](https://arxiv.org/abs/1011.6402).
   Their stock-market evidence relates contemporaneous price changes to supply/
   demand imbalance and depth. This helps explain why price moves have causes
   without implying that an already-observed imbalance forecasts the next
   executable option return. Aggregate OI is a different object. We do not
   transplant its coefficients or claim event-level identification from our
   sparse snapshots. Used in the failure interpretation and EN131/132 controls.

5. [Cawley and Talbot, On Over-fitting in Model Selection and Subsequent
   Selection Bias in Performance Evaluation](https://www.jmlr.org/papers/v11/cawley10a.html).
   Selection over a noisy finite evaluation set can itself overfit. Successive
   family searches over already-inspected expiries therefore remain development
   evidence, even if each search freezes first. Supports duplicate accounting,
   fixed-component comparisons and independent prospective evaluation.

6. [OIC: Gamma](https://www.optionseducation.org/advancedconcepts/gamma) and
   [OIC: Theta](https://www.optionseducation.org/advancedconcepts/theta).
   Near-expiry option sensitivity and time decay explain why a correct index
   direction is insufficient: magnitude, timing, strike and price paid matter.
   These educational Greeks are local sensitivities, not a pathwise forecasting
   or fill model. EN130 must value risk with full premium, not a delta scenario.

7. [Kite Connect: WebSocket streaming](https://kite.trade/docs/connect/v3/websocket/).
   Documents quote/depth fields, packet modes and timestamps needed for a
   timing/arrival audit. A supported field is not proof of complete event
   capture or exchange-queue position. EN131 needs measured coverage; no
   production recorder or subscription change is made by this review.

8. [Bailey, Borwein, Lopez de Prado and Zhu, The Probability of Backtest
   Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).
   Addresses financial strategy selection over multiple configurations. Used
   to interpret the cumulative search history and the need to preserve failed
   trials. Its proposed estimates are not automatically valid for this tiny,
   sparse, dependent expiry sample; no new PBO number or significance claim is
   computed here, and a fresh observation set cannot be created by reshuffling
   already-studied dates.

These are complementary economic and methodological references. No public
indicator or model here supplies an established expiry edge for Sentinel.
