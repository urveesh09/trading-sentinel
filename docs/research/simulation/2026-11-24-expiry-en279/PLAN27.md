# EN279–EN293 implementation, round 27

Authorized: implement the fifteen proposed families, score every feasible cell, independently
verify, then design five additional learning families from the results and freeze those separately.
All work is offline in Dev; no runtime, Production, broker, provider or deployment changes.

## Contracts and implementation

Proposal: ../2026-11-24-expiry-en279-proposal/FAMILIES_EN279_EN293.md (99 cells).
Reference L=EN275:0005; T=TL60 8%; P=P21. Wallet30,000, cumulative day commitment<=10,000,
own cash and inherited cash/3/controller; long options only. No capital-rule relaxation.
engine27 is a source-isolated copy of engine25 with documented hook points. Baseline identity
must hold. Sources: round27/families27/signals27/hooks27/execution27/engine27/run27/test27/verify27.
Minute counterparts and sub-minute scopes are explicitly distinct. Depth-only mechanisms cannot
claim L financial evidence where no qualifying event exists. No invented data/fills.

## Acceptance / sequence

1. Mechanics, causal perturbation/prefix checks, restart parity, fee/cash/cumulative risk,
   same settings archived parity and input-availability/alias counts before viewing new money.
2. Record exact implementation interpretations and unsupported scopes in IMPLEMENTATION27.md.
   Freeze actual source/dependencies/receipts and commit before one financial score.
3. Score feasible minute and native scopes with matched controls; ordinary/adverse/catastrophe,
   continuous wallet, one-minute latency, live-relevant seconds and acting cost stresses.
4. Independently reconstruct every scored ledger's integer money, inventory and applicable rule
   predicates; fresh-process reruns, restart/stress and hash restore. Preserve failed attempts.
5. ANATOMY27/COMPONENTS27/LESSONS27/RESULTS27 with supported, inert and unavailable cells.
6. Only after results: register EN294–EN298 from learning, separate executable freeze and score.

## Rollout / rollback / remaining

Research only, locally committed, no push/deployment/configuration/migration. Runtime rollback
not needed. Preserve other agents' dirty working tails in shared docs using prefix-only staging.
Every implementation commit updates guide/plan/handover/history and atlas, followed immediately
by consistency checks. Initial state: implementation and all acceptance steps outstanding.
