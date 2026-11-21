# Pure offline acceleration, not a strategy change

Scoring repeats construction of immutable rule objects and identical completed
signal arrays on the same frozen tapes. A5-real-day probe returned identical
receipts and took0.119seconds versus0.011seconds with pure memoization (~11x).
No financial values were displayed to choose policies/parameters.

fast14.py memoizes rules by full family/base/settings JSON, and signal arrays
on their owning tape under the same full configuration key. It never keys a
discarded object by an unowned Python ID. Cached signals are read-only copies.
The tape is frozen offline evidence: this must NEVER be applied to a mutable
live/partial tape. No prices, fills, costs, events, thresholds or model inputs
are changed. Four tests compare all80 synthetic family receipts and ownership.

Original checkpointed score can be stopped at a complete saved ledger and
resumed with fast14.py score. Preserve the original started marker, checkpoints,
completed record hashes and log. Re-run completed161/162/163 real ledgers with
the accelerator and require full record equality before continuing. Hashes
and the new wrapper are registered before financial inspection. This is a
research runtime improvement, not evidence of faster broker execution or profit.
