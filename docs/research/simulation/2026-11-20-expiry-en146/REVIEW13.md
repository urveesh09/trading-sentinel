# Independent review of round12 — November20,2026

Reviewed checkout d7ec4f5c. No archived source, data, score, start marker,
registration or verification receipt was changed. New evidence:review13.json
and execution-probe13.json in this folder. No new strategy score was run.

## Verdict

The corrected financial claims reproduce **within their declared simulation
model**. The conclusion that no candidate qualified is correct. This is not a
clean bill of health for execution realism or a profitable forward strategy.

Fresh checks:

-78 archived artifact identities and all inherited source/data freezes match.
-40 mechanics/recovery/counter tests pass again.
-577 original plus80 supported-fit ledgers reconcile;36,762 parent cashflow
 identities and wallet arithmetic pass. These counts include repeated controls.
-Ten original policies and two supported-fit candidates rerun with exact
 ordinary/adverse/catastrophe, wallet and delay receipts where available.
-Eight corrected native-reference wallet/scenario combinations reproduce.
-Final supported-controller counter/checks rederive with no passing nominee.
-All44 expected transport dates reconcile to24 included/20 excluded, including
 November19 as unavailable rather than a zero-trade or profitable session.

EN139:0009's1,666.19 continuous gain versus S and654.49 independent loss versus
its own T base are both correct. It removes one869.28 loser and four winners
totalling1,523.77. Its superior continuous wallet is not evidence that those
entry removals select better trades. Native E03.2's corrected adverse NIFTY
wallet−4,035.53 is correct; the raw+11,586.18 wallet is invalid and was properly
superseded. No new correction of these headline rupees is required.

## New actionable execution-comparison gap

**[P1 research qualification] Fine-time and close-only exit paths do not use
the same liquidity aggregation.** engine12.execute always reads minute volume
and calls the minute fill helper. Its active_second12 flag does not select a
fine executor. seconds12.minute_sale exists but has no caller. The fine overlay
instead requires20% of each individual second's volume to fit a whole lot.

Reproduction:60 consecutive seconds each trade one65-share lot at the identical
price. Aggregate minute volume3900 is exactly the sum of those seconds.
The minute helper fills one lot; the fine helper fills zero over all60 seconds
because each second's20% participation credit is discarded before it reaches
one lot. See execution_probe13.py and execution-probe13.json.

This is an outcome-free demonstration of different execution contracts, not a
new strategy backtest. It means EN137/EN142 minute-versus-fine differences mix
decision timing with execution granularity. The reported38.92 is reproducible
under that mixed model, but cannot be credited solely to a faster stop. The
two-trade sample was already insufficient; this adds a qualification blocker.
Minute-only S/T/EN139 arithmetic and the no-nomination conclusion are unaffected.

Before another fine-time family score, implement a versioned common raw-tape
order executor for BOTH candidate and matched control: same arrival clocks,
prices, fees, consumption, gaps and lot rules. With only trade candles, choose
and disclose a consistent cumulative-participation proxy; never use the whole
future minute's volume at the order's start or claim depth/queue truth. With
recorded quotes, use post-arrival displayed depth once. Require source/volume
unit checks and JSON restart/partition-invariance tests. Archive old numbers;
any corrected execution replay is separately frozen and named.

## Other limits remain correctly disclosed

Basket parent wrapping changes signatures without changing financial orders;
it cannot count as an economic mechanism change. The two mixed cells have
only one feasible state each. Controller fallback and supported-fit windows
must stay distinct. EN145 confirmation controls change clock selection and
cannot isolate direction alone. SENSEX OI remains unavailable. A transport
coverage exclusion is not an entry rejection and cannot count as zero P&L.

## Implications for the next families

Test time-scaled contract choice, causal early signals and remaining entry
opportunity; manage a correctly directed option that still loses money; bank
when the underlying thesis completes or profitable motion stalls. Treat OI
innovation primarily as information that needs attribution, not established
alpha. Test its exit use separately. Test capital smoothing explicitly as risk
allocation and compare static-risk controls; do not advertise path effects as
prediction. A small fixed interaction study is preferable to another sparsely
trained strategy picker. Fine/constituent ideas remain source-gated if missing.

All existing dates remain studied. None of this validates a live broker fill,
changes Production, authorizes downloads or supplies a guaranteed expiry edge.
