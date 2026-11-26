# Forecast batch execution and additional spread stress

The v2 serial forecast completed atomic prediction files but took several minutes per NIFTY boosting cell. The serial process was stopped and its finished predictions were preserved. The batch runner uses the same frozen estimators, input hashes, dates and parameters. It verifies and summarizes complete serial files and partitions the remaining cells across workers. It checks earlier date timestamps on reused predictions and identifies reused files in the forecast report. File completion determines reuse.

The core run already included a named one-extra-half-spread arm. The additional arm doubles the adverse model's two-half-spread component while preserving its separately modeled adverse surcharge. No re-estimation or tuning is involved. Score all unique first-slice books and keep reuse identifiers for aliases.

The order and mark audit continues to use the sealed raw tape. Full-premium-zero is a separate conservative funded loss bound. The artifact archive contains this round's new gzip ledgers, with SHA-256 validation of every member and a decoded representative restore from each bundle.
