# EN398 option repricing residual

Preserve each actual original-picker contract for its own 5- or 10-minute lookback. Require both rights at the same strike throughout that path and observed index/futures tape clocks. Estimate option bid changes from one-minute directional index changes and the common pair's bid changes. Use a ridge-regularized least-squares response on only earlier raw observations. Fit before each expiry on up to 30 past usable dates and require at least 20 and 300 distinct recorded increments.

Use each current fit to price its earlier action paths and derive the 75th percentile of residual change within the matching minute bin. The trigger must exceed the lagged threshold, have at least three positive residual increments in the last five, and cap the largest absolute increment at 40% of the path. Use the exact source-side index progress, original picker, same-episode rearm, explicit H12/H24 and B-management arms, and existing cost model. Compare own momentum, common repricing, and residual without persistence.

Verify chronology, known past contract changes and counts before the freeze. Replay the candidates in Dev only. The evidence tier is minute-bar execution with modeled bid/ask proxies. No deployment or runtime changes.
