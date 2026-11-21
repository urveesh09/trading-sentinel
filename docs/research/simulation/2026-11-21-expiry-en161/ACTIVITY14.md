# Source-only activity-counter correction, before financial inspection

Frozen policies/financial execution are unchanged. Source review during the
checkpointed score finds that mechanism14 currently records named custom exits
only. This undercounts genuine EN163 arming/extension when a later native stop
closes the parent, and EN169 replacements that use native exits. EN168 decisions
also have an explicit state flag. The registered support contract is actual
changed funded management STATES, not custom reason-name counts.

activity14.py retains the raw score and annotates only activity booleans in a
separate final view. For163, replay the same frozen adverse day and require the
complete original trimmed receipt to match, then read raw armed14 state.
For168/169, use already serialized model_decided14/replacement14 fields.
Economic signatures, scenarios, dates, prices, fees, net, wallet paths and all
pass thresholds remain exactly unchanged. Changed economics are still required
by the frozen gate; harmless arming with identical fills cannot inflate support.

freeze-activity14.json binds correction/verifier/tests before applying it or
inspecting candidate financial results. Unit tests demonstrate the missed-state
cases. Original outputs are preserved. final-evaluation14.json is the corrected
selection view; activity-map14.json is the metadata delta. Corrected reports are
generated with this view; old source/results are never overwritten.
