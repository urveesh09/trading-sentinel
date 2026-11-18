# EN126–EN135: completed round 11 research

Start with [LESSONS11.md](LESSONS11.md), [ANATOMY11.md](ANATOMY11.md), then
[STATUS11.md](STATUS11.md) for commands, verification limits and scope.

- Frozen source/rules: c002d8df; 140 cells, 452 controls, five references.
- Score: once on studied history; 670 applicable ledgers.
- Verification: 31 mechanics tests, 1,371 reference arm-days, independent cashflows,
  42 fresh sampled reruns, exact stress/wallet reproduction and nomination checks.
- Nominations: none. Several historical profit improvements remain unqualified.
- No runtime, forward-registration, acquisition or Production change.

## Evidence

Every cell/control/source gate: ANATOMY11-tables.md. Matched mechanisms and
losses/displacement: COMPONENTS11.md and components11.json. Per-quarter
independent/continuous results, executed-model versus assumed-writeoff totals
and affordability diagnostics: quarterly11.json. Post-score contrasts:
insights11.json. Causal controller labels/fits: labels11.json and models11.json.
Rules: IMPL11.md, freeze11.json, families11-proposed.json. Acceptance:
preflight11.json, acceptance11.json, pipeline-smoke11.json. Final verification:
verification11.json. Earlier audit: REVIEW11.md, SOURCES11.md and fresh-* receipts.

## Reproduce

Use STATUS11.md's runtime and matching local sealed databases. Entry points deny
networking. From this folder:

```
python -B archive11.py restore
python -B test11.py
python -B postfreeze_smoke11.py
python -B verify11_v3.py
python -B quarterly11.py
python -B render11.py
python -B insights11.py
```

The ledger is tracked as anatomy11.json.gz. archive11.json validates compressed
and restored bytes. Existing differing raw data is never overwritten. Source
hashes normalize text line endings; database hashes are raw.

Do not rerun the score or remove score11-started.json. Frozen verify11.py and
the first follow-up verifier retain receipt-handling errors as historical
evidence; use verify11_v3.py. Corrections normalize containers and import Path,
never change scored policies, prices, fees or numeric tolerances.

The explicit pending-order/controller engine is research tooling. A passing
replay is not real execution qualification.
