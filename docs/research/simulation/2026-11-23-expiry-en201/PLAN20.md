# Round 20 plan slice: EN201–EN210

**Problem.** The corrected round 18 found one useful lead: staged additions (EN187:0012), worth +₹3,316 independently. The lead is sparse (9 changed sessions), weak in 2026, and its continuous wallet halts. The forwarded proposal asks ten narrower questions about the lead: sizing against remaining headroom, minimum add evidence, cost cushion, separate add exits, whole-lot quantities, add contract, later adds, missed-add recovery, an aggregate profit floor, and whether the parts cooperate.

**Files and contracts.**
- `round20.py`, `families20.py` (registry and effective settings), `risk20.py` (allowance controllers), `engine20.py` (hooked copy of engine18).
- `run20.py` (parity, freeze, score), `phase20.py` (outcome-blind activation), `evaluate20.py` (frozen screens), `verify20.py` (reconstruction and reruns), `test20.py` (synthetic mechanics), `stress20.py` (registered panel).
- Post-score: `report20.py`.
- Cash, fee, inventory and execution contracts are round 18's, unchanged.

**Acceptance before score.**
1. `test20.py` all pass.
2. `parity20.json` PASS:
   - 14 old configurations × 3 cohorts reproduce archived records exactly;
   - 14 keys-off round-20 configurations equal their archived twins.
3. `phase0-20.json` written with no money fields; labels in `PHASE0-20.md`.
4. `freeze20.json` binds sources, registry, effective settings, data, dates and receipts. It is committed before `run20.py score`.

**Acceptance after score.**
1. `verify20.py` PASS over every unique file, with fresh reruns.
2. Stress panel complete.
3. Anatomy, components and lessons written:
   - where each cell won and lost, by how much;
   - added, removed and changed tickets against its comparator;
   - core versus addition attribution.
4. Documentation and the plan updated, then committed. The push follows the owner's standing practice for research commits.

**Rollout and rollback.** Dev research only, with no runtime or config change. To roll back, revert the commit.

**Remaining:** everything above, in order.
