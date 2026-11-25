# Source review while the primary score is running

No new financial totals have been inspected. Executable freeze aed62334 remains
unchanged. These are observations from code,not return-based rule changes.

1. Random-side source controls use `EC.seal`'s default two-minute diagnostic
   prediction without an economic veto on the randomized side. In EN344's
   horizon-one control this differs from the main source's horizon metadata.
   The primary verifier currently reads the cell's horizon,so its fit assertion
   is expected to reject that control's diagnostic field. Run and retain the
   frozen verifier first. A versioned checker correction must use the actual
   explicitly coded two-minute diagnostic for RANDOM_SIDE only. It cannot
   change the source,control timing,contract,fill or score. Primary cells are
   unaffected by this checker distinction.

2. EN351 TEN_ONLY/THIRTY_ONLY controls keep the implemented one-lot treatment
   when the two forecasts disagree. They are not pure full-size single-model
   controls. The reports must label that sizing confound explicitly instead of
   attributing a return difference entirely to model agreement. The separately
   registered FULL/ONE_LOT controls and both hurdles remain visible. Do not
   silently rewrite completed controls. Any new isolation experiment must be
   independently registered after main lessons/checks,not spliced into this run.

3. Frozen component renderers use realized position `net`. The additive34b
   component table explicitly deducts still-open premium as a separately labelled
   worst-case unresolved debit and reconciles each day. Main summary,integer
   cash ledger and independent mark/wallet calculations already account for
   that debit. Original renderer/source/output remain retained;no strategy rescore.

4. The completed34b phase stress latches the *outer* policy loop,but inherited
   native decisions/additions still require an exact macro second,and fast
   overlay logic still requires an exact15-second boundary internally. Offset
   samples can therefore miss those internal checks. The phase outputs expose
   this research engine's clock-lattice fragility;they are not clean estimates
   of a correctly rescheduled trader's latency performance. The three mechanics
   checks establish outer-loop service/event clocks/finance,not inner cadence
   equivalence. Default one-second primary books still hit their declared
   boundaries and are unchanged. Do not infer that a larger polled winner proves
   better entries/exits:it may have escaped a scheduled stop/time/add check.
   Any elapsed-time scheduling repair needs its own separately registered
   after-learning family,default-clock parity,restart tests and financial audit.
   No claim is made that this is a bug in Production's separate expiry engine.
