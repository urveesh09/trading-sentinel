# Source-only nomination-counter correction, before financial inspection

November20, while the checkpointed ORIGINAL_DRIVER recovery is running. No
candidate P&L was opened. Original recovery/evaluation source and manifest stay
immutable; v1 view stays available in evaluation12.json.

Source inspection shows run12.nomination uses parent runner/checkpoint/exit12
flags as the generic mechanism counter for EN144. Daily policy selection sets
none of those flags. Therefore that counter is structurally zero regardless
of actual supported S/T/cash selections. V2 counts supported model dates on
which the actual funded-parent decision differs from the exact base. Required
floor remains5; changed-parent floor remains20. All other gates, strategies,
training, dates, bootstrap, fees and money contracts stay identical. No new
candidate calculation or parameter search. Rank/deduplicate by the existing
rules and save evaluation12-v2.json separately; preserve both older views.

EN145's ORIGINAL_SAME_DELAY control actually waits for original-direction
confirmation, so it does not preserve the opposite-confirmation strategy's
exact timestamps. Random-direction confirmation can also change its clocks.
The full-policy economic comparison is valid, but these controls cannot isolate
direction from timing. Do not make that attribution or a directional significance
claim. Keep source/control ledgers; this turn does not retune or add strategies.
