# Pre-money implementation clarifications

No financial34 scores read;extra5–7slots CLOSED. Frozen ancestors are unedited.
Economic source selection is fixed per-day at min(2500,opening cash,opening
authorization),with actual remaining cash rechecked at admission. SeePLAN34 for
why changing the whole source history after fills would violate source independence.
Contracts/limits remain fixed after each signal. No cheaper strike is substituted.

Source348 acceptance,347 pause proof and354 persistence require elapsed time
between distinct completed observations. OHLC does not establish a continuously
held level inside a minute. Such claims are limited to accepted endpoint evidence.
Source344 warmup cannot emit a first-valid fabricated crossing;reset counters
cannot cross contract IDs or missing observations.350uses the sameK for its
predecessor test. Models are empirical responses,not gamma/IV/probabilities.

Engine34 has five asserted extension groups over engine32:hook import,per-order
settings,legacy-add delegation,entry state context and a default-one-pass admission loop. Portfolio
may admit parent+aux at one clock,without replaying liquidity or management twice.
Aux/reload orders receive their own native/no-add settings;parent adds are run
only over parent groups. Parent-only identity cases retain original attempt limits.
355 reserves original parent attempt rights separately from its one fresh reload;
reload wait0/2replaces its own cooldown,not cash/risk/campaign restrictions.

Template settings are copied before wrapper overrides,preventing the old scorer's
temporary factories from changing a nested source's actual effective configuration.
New source/spread caches have an explicit scope token;old32source memo is isolated
when used under a new stress scope. Ordinary nonstress reference parity is required.
No update to any archived primary score or frozen parent source is made.

Named controls relax only their declared condition.347 NO_COST keeps its cost-
reset episode but relaxes the renewed entry cost/recross,348CONTINUE uses the
accepted repair time with opposite side and no post-randomization economic veto.
354 uses no sunk entry cost in incremental holding value. MG's known ordinary
improvement/adverse net decline remains explicit in all reports.

Remaining:mechanics,source audit,complete parity,count-only final source,committed
freeze,one score,all-file independent reconstruction/stress/restore/report. Any
failure is retained and corrected before freeze,or versioned after financial score.

Initial mechanics attempt1 found two test reference IDs missing their~B context
suffix;attempt2 passed12tests. Final suite adds actual identity-worker archive
roundtrip and same-clock collision resolution after a raw parent contract is
selected (not merely comparing a missing raw j). It passed14tests before the
last input-geometry check. Source audit's first full7950maps/30869events pass.
The final audit is rerun on final guarded sources. No new strategy P&L inspected.

The preliminary count pass was intentionally stopped before final source binding,
to correct the verifier's fresh LEGACY arm settings and add a strict regular-grid
input guard. Only its own child process was stopped,log/receipt retained. No score
was running. This avoids a checker using PRIMARY settings on a LEGACY fresh rerun.
Minute arrays must contain explicit missing rows rather than compressed time.
New source native admissions also require fresh currently observed X/F/O where
used;minute feature availability alone cannot manufacture native execution inputs.

Final matched-control review also stopped the next preliminary count pass before
completion:EC2 receives a LEGACY comparison path,and351's10/30controls cover both
hurdles. Arming comparisons use the same persistence before attributing an arm
effect. A new mechanical test compares actual LEGACY factory wiring with a direct
day call. These are pre-score coverage/correctness changes,not tuning on returns.
All stopped count logs remain. No financial34 evaluation has been inspected.
