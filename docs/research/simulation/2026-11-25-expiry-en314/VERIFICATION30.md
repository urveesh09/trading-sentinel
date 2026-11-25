# Round30 final verification

Source freeze `271a0932`,66 primary cells,58 financially supported minute cells plus controls/references,416 score ledgers. New money was read only after the committed freeze and completed score. All history exposed. No runtime/configuration/migration/Production changes,push or deployment.

| Check | Result |
|---|---|
| Archived complete-record parity |24 ledgers,all exact |
| Mechanics |18 tests PASS,including future perturbation,all-family scenario/delay/reduced-budget coverage,slots,quotes,missing bids and restart |
| Activation |66 primary count-only rows;aliases are action-shape diagnostics,not proof of complete policy identity |
| Financial reconstruction |416 files;383426 fee events,2018455 marks,380866 depth checks,554840 daily reconstructions;189311 filled-plan checks |
| Continuous controllers |1238 wallet paths /165360 days,independent integer cash/floor/sweep reconstruction |
| Source verification |6457 initial independent/predicate checks;separate signal_audit30 adds4680 full config-day event-map comparisons for DC/residual/reversal and4897 events;EN314 has a second complete source implementation |
| Fresh processes |36 complete day reruns,exact |
| All-primary secondary stress |58 supported primary cells plus four references;804 cohort/mode arms,112320 days,75100 fee events and833402 marks rebuilt |
| Restarts/archive |137 transition restarts;478 score/stress files restored byte-identically |
| Process outcomes |Main score,independent verifier,report,signal audit and recovered stress finalization exit0 |

## Preserved failures and corrections

The pre-freeze mechanics failures were test-harness issues documented in IMPL30. Three attempts are preserved under_local. No monetary threshold/grid was changed from a result.

Frozen stress30 was launched concurrently with the main score. Its calculations completed and all files/index were written,but finalization failed because ledger-index30 did not exist yet (exit1). The failure/log remain. `finish_stress30.py` is an additive versioned verifier/finalizer:it hashes/rebuilds those existing stress files,then performs restart/archive steps,without rescoring or changing financial results.

The six EN316 RANDOM_SIDE controls have a separate side-veto defect found during source inspection. Their original financial outputs are preserved but quarantined as random-side evidence. Primary candidate rows are unchanged;FIX31 rows and a regression test provide the correction in the next independently frozen round. No inference about EN316 superiority to random is made from invalid controls.

## Reproduce safely

Do not call prepare/score in this completed folder. Source/hash checks are `run30.verify_freeze()`. `test30.py` without `--receipt` can rerun mechanics without replacing its receipt. Independent signal audit and verifier files are provided;they write their own receipts,so retain originals if independently repeating. Large score/stress archives are local and required for reconstruction;Git alone is not a complete data transfer.

This verifies mechanics under the declared normalized minute and fee assumptions. It does not establish actual exchange queue fills,dated contract tradability,profitable future returns or a whole-system deployed comparison. Quote lifecycle is isolated in round31;EN321 missing dated-master scopes remain unavailable.
