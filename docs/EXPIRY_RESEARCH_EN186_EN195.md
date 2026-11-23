# EN186–EN195 — ₹10,000-ceiling expiry research design

[Ten families and156 finite variations](research/simulation/2026-11-23-expiry-en186-plan/FAMILIES.md).
[Capital, cash, inventory, controls and testing protocol](research/simulation/2026-11-23-expiry-en186-plan/PROTOCOL.md).
[Local findings and primary-source research](research/simulation/2026-11-23-expiry-en186-plan/RESEARCH.md).
[Status and reproduction](research/simulation/2026-11-23-expiry-en186-plan/README.md).

Owner-authorized new research ceiling₹10,000 per expiry day, shared across all
campaigns/additions/fees, initial wallet₹30,000. Default allowance also cannot
exceed one third of opening spendable cash; legacy drawdown brakes retained
as primary control. Alternatives explicit, never silently enabled in runtime.

Design/evidence checks complete:8 archived records verified,156 proposed cells,
0 new strategies implemented/scored. A larger budget does not make old entries
more predictive. Scope separates static capital scaling from earned additions,
multi-lot banking, coherent net exits, contract choice, partial de-risking,
core/wing allocation, profit-funded replacement, state sizing and wallet survival.

The₹9,124.96 example was one normalized65-share lot, not the₹30,000 wallet.
Literal fee reserves can fit4 such lots inside₹2,500 or19 inside₹10,000; that
is not verified liquidity, a backtest at larger size or a future-profit claim.

Original result3ec51d69 and all earlier studies preserved. No Production,
runtime, normal F&O, capital setting, provider, push or deployment change.
Implementation must be frozen and independently tested before new scoring.
