# EN161–EN170: expiry failure investigation and next families

The investigation and detailed developer specification are in
[the audit folder](research/simulation/2026-11-21-expiry-failure-audit-en161/README.md).

- [Measured failure analysis](research/simulation/2026-11-21-expiry-failure-audit-en161/AUDIT.md)
- [Ten families,80 nominal variations](research/simulation/2026-11-21-expiry-failure-audit-en161/FAMILIES_EN161_EN170.md)
- [Primary sources](research/simulation/2026-11-21-expiry-failure-audit-en161/SOURCES.md)

Implementation and scoring are now complete in
[the run folder](research/simulation/2026-11-21-expiry-en161/README.md).
Read [results and lessons](research/simulation/2026-11-21-expiry-en161/LESSONS14.md)
and [verification](research/simulation/2026-11-21-expiry-en161/VERIFICATION14.md).

All80 cells and controls are accounted for. One new exit retains a modeled
19.36x premium cashout, but its total loses without the best day. A separate
six-trade SENSEX entry lead needs new evidence. The frozen EN162 nomination is
not recommended over its stronger controls. Prior financial scores were not
rewritten by the prefix-cache repair. No live strategy, capital, normal F&O,
registration, Production, push or deployment changes.
