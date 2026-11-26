# Round 37 execution plan

The Dev research lane starts from the EN381–EN410 handover at Git `910fb77a`. It evaluates whether fresh causal entries can pay their own costs and whether policy repairs change the interpretation of earlier results.

1. Inventory the sealed Dev archives and establish the archived comparators. Bind every proposed cell to its evidence and prerequisite status before scoring.
2. Implement and test EN381–384 first in `sources37.py` and the offline replay adapter. Keep the original picker, normalized lots and fee calculator. Place the EN376–378 corrections in a separate adapter. Continue the remaining feasible entry work before downstream inference and account scheduling.
3. Freeze code, inputs, effective policies, controls and verification. Use the actual scoring and serialization path for funded, nonfill and unresolved fixtures, test future perturbations and independently reconcile the historical ledger.
4. Score and report after-cost economics against B and L, with ordinary/adverse paths and matched fills. Classify evidence blocks, source gates and incomplete work individually. Open reserve slots only under their documented conditions.

Dev research only. No runtime settings, schema migration, or live connectivity. Rollback is limited to reverting the new research commits. Archived evidence remains in its original directories. Maintain the root guide and plan with each commit and verify them immediately afterward.
