# Session budget and one-second amendment

Owner instruction 2026-11-28: 30,000 wallet and at most 10,000 risk per session,
without a fixed 2,500 P21 entry/add cap. This amendment supersedes the new
candidate caps/floors in EN516–545 and adds seven families EN546–552.

Read [AMENDMENT47.md](AMENDMENT47.md), [ADDITIONAL_FAMILIES47.md](ADDITIONAL_FAMILIES47.md)
and the effective [37-family registry](families47.json). The existing
[thirty-family mechanisms](../2026-11-27-expiry-en516-plan/FAMILIES46.md) remain
the mechanism specifications, interpreted under the amendment. Old manifests
are unchanged and old 2,500 settings remain only in comparison controls.

The small [allocation/clock helper](contracts47.py) is implemented and tested
for research adapters. It funds actual supported whole lots without a ticket
or three-lot clamp, includes bounded fees, and prevents fractional allocation
from exceeding actual remaining cash/session room. Its elapsed checkpoint gate
does not depend on exact modulo phases. **It is not integrated into the P21
replay engine or Production yet.** Integration is EN547/549; do not claim the
actual trading book changed because a proposed setting or helper changed.

[Retained data inventory](inventory47.json) verifies the two existing Dev
one-second SQLite snapshots against their archived checksums. It inspects
dates, requested-window completion and row/timestamp counts, without newly
opening reserved prices or strategy outcomes. One-second trade bars can test
faster causal policies with declared execution assumptions. They cannot prove
fresh bid/ask depth, queue fills or subsecond broker latency.

The retained snapshots support six request-complete same-day expiry cases,
plus two partial cases and one different-expiry recording; 'request-complete'
does not mean every second contains a returned trade or a complete chooser
and exit path. Detailed dates and counts remain in the inventory receipt.

No new strategy profit was scored in this amendment. No provider calls,
download workspace edits, new export, runtime/config changes, Production
changes, push or deployment. [Verification](VERIFICATION47.md) records scope.
