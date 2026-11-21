# Expiry failure investigation and EN161–EN170 design

Owner requests a thorough bug/behavior investigation and next ten families.
Question: are historical failures caused by accounting/clock/fill/selection
bugs, or insufficient economic edge? Have books actually captured 3x/5x/10x
moves; where are losses controlled and where does profit escape?

Scope: read frozen round13 sources/ledgers and pinned historical data read-only,
run diagnostic decompositions, exact-source checks, independent arithmetic,
positive controls and causal-prefix probes. No new profitable candidate search
or score this turn; recommendations follow the measured diagnosis. All old
history is exposed. No downloader/provider calls or new data acquisition.
Never alter old freezes, rules, archives or pass gates.

Files: audit14.py and tests; audit-results.json, AUDIT.md, family plan/grid,
sources and reproducibility receipt. Use versioned diagnostic modules only.
Preserve all unrelated dirty files. No runtime/normal F&O/Production edits,
positions, broker/Telegram, Docker or registrations. Assess historical research,
not current live performance. Historical traces are not exchange fills.

Acceptance: identities and corrected view reconcile; per-parent gross-fee-net
and peak-versus-realized reconcile; positive-control price paths recognized;
future-mutated suffix leaves prefix decisions unchanged where testable;
funded versus raw-signal/missed/early-exit opportunities separated; failure
gates counted and structural impossibilities disclosed; risk cap measured.
Report all failures and bounded reruns rather than claiming no possible bugs.

Next-ten design: EN161–EN170 as bounded families with multiple named variants,
matched same-funding controls, causal clocks, mechanism/support checks and
classification of discovery vs replication. Risk-only designs get risk tests,
not impossible independent-day alpha tests. No guarantees of profit/zero loss.

Rollout/rollback: local Dev research/docs commit only, no push/deploy/schema.
Update shared guide/plan/checklist and verify tails/docs immediately at commit;
regenerate atlas if applicable. Remaining: implement audit, verify/research,
write report and ten-family developer specification, commit and verify.

## Completion

Forensic outputs/reproduction, audit narrative, versioned prefix-cache isolation
and7 tests complete.66 corrected prefixes match;12 real feature/two-rule cuts,
1973 Decimal fee checks and4 March28 fresh references pass. Independent receipt
verification checks900 parents/1869 events. All old freezes/results preserved.
Ten proposed families/80 cells are documented, not financially scored. No open
implementation work remains for this investigation. New family implementation
and prospective market qualification remain future work, not implied success.
