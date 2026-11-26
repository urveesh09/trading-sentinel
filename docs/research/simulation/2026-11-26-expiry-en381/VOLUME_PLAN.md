# EN386 and EN389 volume evidence

The original scoring arrays include futures OHLC without volume. Two sealed Dev archives contain dated futures rows and minute-volume observations. Join them on the underlying, session and completed-minute clock. Require a single declared front expiry per source/date and exact OHLC overlap before attaching volume. Record admissible dates, mismatches, daily contracts, positive and missing observations, and decreases that distinguish interval volume from an increasing session counter. Keep volume and the original price path paired within each date.

Use a same-time median from the most recent 30 earlier usable expiry dates, at least 20 dates, with a ±5-minute clock band. Count only past sessions when making decisions. Implement the frozen shock, retracement and participation rules and their price/volume controls, then test future perturbations and reachability through the same minute scoring path. Bind the data receipts and executable rules before scoring. Keep dates with missing evidence visible. Treat results as modeled after-cost research on exposed dates.

This work uses existing sealed Dev files and read-only SQLite. Rollback consists of reverting the volume research files. No live schema, configuration, permissions, external acquisition or deployment.
