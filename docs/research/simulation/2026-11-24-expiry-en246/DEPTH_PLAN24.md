# EN259 existing-export execution supplement

The candle engine cannot score queue-sensitive entry styles. The existing Nov17 recorder export
now overlaps the supplied chain; assess this evidence instead of assuming there is no depth.
Do not copy anything from Production. Do not modify the main frozen source or its results.

Question fixed before this supplement's outcomes: for central EN247's same W10/age300 signals at
poll1/5/10/30 seconds, does the original contract picker identify a recorded contract, and can a
one-lot marketable buy fit the original8% limit against the first received fresh book after arrival?
Report requested size and one-lot separately. Reserve at limit plus fees; no favorable cash reuse.
Observe at decision+1 second, freshness2 seconds by exchange and local receipt timestamp. A rest
then cross arm waits5 seconds plus assumed cancellation acknowledgement1 or5 seconds; it never
asserts a passive fill. Its replacement is explicitly a no-passive-fill bound. Original and delayed
arms use the same signal and limit, not a new lookahead price. Use only packets received by the
query time; require at least one packet received after order arrival. Walk5 levels, whole lots.

This is an intention-level execution diagnostic, not portfolio P&L: it deliberately excludes entry
arbitration/overlapping inventory and endogenous exits. It cannot establish actual order queue
position, real fills, cancellation acknowledgement or late-fill races. Consequently EN259's full
entry-style financial comparison remains unavailable. Signal counts and reason codes are lessons,
not a qualified strategy or independent sessions. Bind source, mechanics tests, original export
manifests, audited cache hash and parent freeze, commit, then run once. Independently re-walk all
accepted books. Keep all failed diagnostics. Document source/coverage, timestamps, and limitations.

Dev-only; no runtime/normal F&O change, no migration or rollout. Supplement is independently
removable; frozen candle source unchanged. Remaining: implement tests, freeze, score diagnostic,
independent depth walk and report alongside ANATOMY24.
