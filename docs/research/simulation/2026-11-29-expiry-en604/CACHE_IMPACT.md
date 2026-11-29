# Which results the research cache can affect

The hazard: `2026-11-03-expiry-e031/lab.py` (and the predecessor direction
cache) key signals by `id(tape)`, a memory address that Python reuses, so one
date can receive another date's signal
([mechanism](../2026-11-29-expiry-en594/EN596.md)). This table follows only the
results this batch uses. It is **not** an audit of all earlier research.

| Result used | Signal path | Status |
|---|---|---|
| EN584 E03 and P21 reference books, used by EN611 | date walk; its last step clears the tape's entries | EN596 found no entry left behind on that walk |
| Tables and entries of the previous batch (EN594–EN601) | `table594.own_signal_scope` plus a guard | guarded; the first, contaminated table was rejected |
| EN605–EN607 NIFTY phases | the pure E03.2 function from Production source, read in Dev | no research cache |
| EN608, EN609, EN614 SENSEX CROSS | `cross608.events`, no cache | cues equal the original rule (which has its own per-tape cache, cleared before each call in the check) |
| Native archived P21 | not rebuilt here | **not certified** |
| Older date-by-date studies calling research signals after the walk | not examined | **unaudited**; do not reuse without the guard |

What was tested for the guard itself:

* The original EN604 date-order comparison was vacuous (all arrays zero); see
  the [correction](EN604.md). The
  [replacement](EN604-signal-witnesses.json) uses signalling dates and a real
  planted signal.
* Planted marker, exception cleanup and reserved-date refusal
  ([EN604-results.json](EN604-results.json)).
* Nested scopes with an inner exception (`test_remaining.NestedScopeTest`).
* CROSS profile order, old/new/old ([EN608-counts.json](EN608-counts.json)) and
  new/old/new ([check-cross.json](check-cross.json)), on all 63 dates.

A possible hazard does not make every older result wrong. It means an older
number that depends on those two caches should be rebuilt with the guard before
it is relied on again.
