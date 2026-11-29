# EN604–613 planning checkpoint

All ten slots are PROPOSED_NOT_IMPLEMENTED_NOT_SCORED. Base Dev162fb5f0.
Read PROPOSAL.md and EVIDENCE.md, verify current HEAD/dirty state and newer
owner steering before implementing. Do not duplicate these IDs.

Priority: EN604 then EN605–607; SENSEX EN608/609 after cache safety without
waiting for NIFTY. EN610 is registration only. EN611 reuses normalized
evidence before any native management extension. EN612/613 remain gated.

The owner waived external validation of this plan. No reviewer is claimed.
Actual future implementation still needs executable freezes, score-path
tests, independent decision/money reconstruction and transparent corrections.
Latest tester self-checks were reviewed as saved evidence, not rerun.

Planning verification:

```powershell
python -B docs/research/simulation/2026-11-29-expiry-en604-plan/verify_plan.py
```

This checks metadata, links, saved receipt hashes and numerical facts only.
It does not open raw market inputs or validate new strategy performance.
No market tape or protected outcome was accessed, and no broker/provider,
download/export, live scheduler, settings, migration, push or deployment
was invoked. Existing dirty files are preserved. All writes stayed in Dev.
