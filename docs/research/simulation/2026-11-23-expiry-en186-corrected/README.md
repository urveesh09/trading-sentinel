# EN186–EN200: implemented, scored and audited

Fifteen families, **196 variations** including eight pre-financial-review
EN196 cap permutations. **Zero frozen-screen nominees.** Several positive
historical improvements exist; none is a qualified or activated strategy.
All history exposed. No Production or runtime changes; no push/deployment.

Start with [findings and lessons](LESSONS18_19.md) and
[verification/reproduction](VERIFICATION18_19.md). Full records:

- [Family/index anatomy](ANATOMY18.md) and [every main cell/control](ANATOMY18-tables.md).
- [Matched component comparisons](COMPONENTS18.md), [attribution](attribution18_19.json), [tail trade events](tails18.json).
- [Extra EN196 anatomy](../2026-11-23-expiry-en196-capacity/ANATOMY19.md).
- [Main results](results18.json), [independent screens](independent-screens18.json), [financial checks](verification18.json), [alias reruns](alias-verification18.json).
- [Main archive index](archives18.json), [cache restoration helper](restore18_19.py), [separate-cache restoration receipt](archive-portability18.json).
- [Stress metrics/index](stress18.json), [bounded stress archives](stress-archives18.json), [stress portability helper](archive_stress18_19.py).
- [Restart checks](restart-verification18.json), [long put/call symmetry](put-symmetry18.json), [lot arithmetic](LOT_QUANTUM18.md).
- [Frozen correction plan](PLAN18.md), [execution contract](IMPL18.md), [source freeze](freeze18.json), [evidence limits](evidence-limits18.json).

Main source frozen at `66c9686a`; eight supplementary configurations frozen
at `8a652c5d`, before primary financial review. Original17 source is preserved;
its 583 checkpointed draft records were invalidated before candidate financial
review and archived separately. No invalid record was reused in this score.

All actual paid premium, fees, pending reservations, additions and wings share
one day allowance, at most ₹10,000. Default also cannot exceed a third of
opening spendable cash. Verified model accounting does not establish broker
execution: normalized lots, incomplete dated specifications, minute-bar
capacity and adverse-fill assumptions remain explicit limitations.

Reproduction commands and exact test/audit counts are in VERIFICATION18_19.
Raw process logs and immutable checkpoints remain in ignored `_local`.
Portable archives include full official score and stress financial records.
Status: [STATUS18.md](STATUS18.md). Artifact hashes: [artifacts18_19.json](artifacts18_19.json).
