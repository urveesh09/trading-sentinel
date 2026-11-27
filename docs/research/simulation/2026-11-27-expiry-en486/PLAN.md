# EN486–EN500 implementation

Dev proposal `200a787a`. Implement offline against the retained evidence and the
45-cell registry. Keep previous results and unrelated working changes.

- EN486 normalizes explicit ten-second trade-bar schemas, preserves file and row
  provenance, rejects conflicts, and independently checks matched clocks and tails.
- EN487 reports exact B, L and P21 input dependencies and evaluates feasible
  source phases on recorded dates. Keep sampled and trade-bar inputs separate.
- EN488–489 isolate volume, charges, market thesis, expression and FIFO risk.
  Reuse the tested replay path, identify ignored settings, and compare matched
  and whole-wallet effects wherever the evidence permits.
- EN490 and EN494 use predeclared seeds, tests and frozen simulation assumptions.
  Publish finite-sample uncertainty and retain the distinct estimands.
- EN491–493 advance only on the supported contract/economic/received inputs.
  EN495–500 require their own evidence and independent support checks. Record
  every unopened cell and the specific missing prerequisite.

Acceptance requires tested input/clock/risk controls, pre-score freezes, dated
receipts, independent arithmetic and one local result commit per family. Use
content hashes and a checkpoint. Keep all changes under Dev research and its
required guide updates. No settings, migrations or release. Rollback is a Dev
revert. Production, external services and normal F&O stay outside the run.
