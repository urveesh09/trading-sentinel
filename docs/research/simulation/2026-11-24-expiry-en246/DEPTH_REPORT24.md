# Existing Nov17 depth: execution diagnostic

Use depthb-results24.json. The earlier depth-results24.json is INVALID;see DEPTH_ERRATA24.md.
All802 raw chunks matched manifests. The exact NPZ cache hash matches the earlier independently
decoded raw-packet audit (84 instruments/2,199,622 selected packets). No new Production export.

|Poll seconds|Arm|Selected-contract intents|Fresh book within2s|At least one lot within original limit|
|---:|---|---:|---:|---:|
|1|MARKET|6|6|6|
|1|NO_PASSIVE_ACK1|6|6|5|
|1|NO_PASSIVE_ACK5|6|6|5|
|5|MARKET|3|3|3|
|5|NO_PASSIVE_ACK1|3|3|3|
|5|NO_PASSIVE_ACK5|3|3|3|
|10|MARKET|3|3|3|
|10|NO_PASSIVE_ACK1|3|3|3|
|10|NO_PASSIVE_ACK5|3|3|3|

No contract from the original picker: {1: 4, 5: 2, 30: 1}. At30s the only signal has no affordable/eligible contract,so there is no recorded-book entry comparison.

The12 immediate selected-contract intentions had sufficient displayed asks inside their frozen
limit. One delayed1s-poll intention ran outside the limit. The two replacement waits are assumed
cancel-ack bounds,not measured acknowledgements. The36 accepted fresh-book walks were independently
rebuilt by expanding quantities into individual shares and then rounding whole lots.

These overlap in time and share the same one-day market path. They are not12 independent trades
or a portfolio. No sale,fee-adjusted strategy return,actual fill,queue position or passive-order fill
probability is inferred. This does not settle how the Mar28,2024 large winner would have executed.
The full8-cell EN259 entry-style financial question therefore remains UNAVAILABLE.

First diagnostic failure and correction are retained,with separate source/test/data freezes and
started/result receipts. The strategy candle score was not modified or rescored for this correction.
