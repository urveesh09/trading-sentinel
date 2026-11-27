# EN446–EN460 execution checkpoint

Starting Dev commit `271f10d7`. Preserve the round-40 frozen code and receipts. Scope is offline expiry research in this directory.

1. Rebuild the old candidate and its comparator through the same wallet. Add an independent positive-versus-cash comparator, test its selection and funded dispatch, and freeze the 10/20/30 calibration schedules. Keep the old fit cap and gate in the defect-isolation control.
2. Reproduce B/L and the central deterministic controls, then measure legal exit/side ceilings. Keep hindsight isolated from policy features. Register transition and ordered/payoff candidate data and report actual support before accepting wallet results.
3. Verify the received-data inventory for the quote variants. Run independently identified candle and clock tests and evaluate later variants only at the stage their actual dependencies permit.
4. Verify chronology, immutable input/source hashes, cash, funded/nonfill/unresolved behavior and the ledger. Record each tested family in its own outcome commit, with consolidated results and a durable handover.

Contracts are the sibling FAMILIES41 and PROTOCOL41 documents. Use the scientific Dev Python. The ₹30,000 own cash, ₹10,000 maximum loss, archived floors and protective reserves apply. No migration or rollout. Roll back by reverting only the isolated research commits.
