# Next fifteen expiry research families: EN366–EN380

Status: PROPOSAL ONLY. No new strategy is implemented, scored, promoted or
registered for forward trading by this plan. Prepared on November 26, 2026,
from checked predecessor commit52a96593. All work belongs in Dev.

The problem is not a lack of permission to risk capital. The active economic
source extrapolates recent index velocity through an estimated option response;
the response estimate does not establish that future index velocity persists.
The latest labels show overprediction. Faster exits reduce the damage but do
not fix it. Sparse winning books remain concentrated in a few dates. Execution,
clock phase and shared capital can change which opportunities actually exist.

Read DIAGNOSIS36.md, CONTRACT36.md, FAMILIES36.md, PROTOCOL36.md, SOURCES36.md and
grids36.json. The finite proposal has15 families and82 variations:12 diagnostic
comparisons and70 strategy/model/mechanics settings, before named controls,
contexts, controllers or standardized sensitivity arms. They are experiments,
not82 candidates entitled to a forward test.

## Files and contracts for the developer

Create a separate implementation folder, suggested
`docs/research/simulation/2026-11-26-expiry-en366/`. Never patch frozen ancestors.
Reuse actual engine34/35 cash, fee, picker and coherent-clock primitives with
new default-off adapters. Implement explicit contracts for decision opportunities,
feature availability, action-policy labels, strictly prior-date forecasts,
whole-lot execution, new exits, risk allocation and all-cell reporting.

Recommended modules:opportunities36,features36,labels36,forecast36,families36,
hooks36,run36,test36,verify36,report36,stress36. Names are recommendations, not
permission to bypass the source/settings/data freeze. Record imported source
paths and effective settings. B,S15,MG,L,P21,E03.2 andEN55 remain distinct.

## Implementation sequence

1. Reproduce completed predecessor references and build EN366's diagnostic
   waterfall. Check all raw clocks, units, selected contracts, labels and joins.
2. Build one reusable dated action dataset and the fixed V0 benchmark. Develop
   EN367–EN371 against that dataset and proper chronological baselines. EN372
   evaluates whether sub-minute evidence is adequate; it is not another claim
   that minute bars prove rapid execution.
3. Implement EN373–EN378 as explicit action/management changes with matched
   controls. Build them even if V0 abstains, but do not create a confidence-sized
   trading claim when the predictive gate fails. Exit-only controls on existing
   entries remain useful independently.
4. EN379/380 require an honest monetary forecast and full shared-capital replay.
   If their upstream source has no usable positive economic forecast, record
   `BLOCKED_NO_VALIDATED_FORECAST` or `CASH_ONLY`; do not manufacture activity.
5. Freeze executable source, data, grids, all arms, settings, acceptance and
   counts in Git before reading new returns. This proposal is not that freeze.
6. Score the finite matrix once; independently reconstruct and stress it;
   publish every cell, failed comparison, unsupported lane and missing date.

## Acceptance, rollout and remaining work

Acceptance is specified in PROTOCOL36.md. In particular:forecast skill must
translate to positive net payoff after costs; increased trade count alone is
not success; sizing alone is not new alpha; no stale clock gain can qualify.
All known history is exposed development evidence. At most two sources may
eventually be nominated for a separately frozen prospective comparison.

Rollout:none. No runtime, scheduler, provider, broker, Telegram, Docker,
Production, normal F&O, E03.2, EN55, configuration or migration change. No push,
download or recorder export is authorized or performed here. Research rollback
means disable the new adapter and retain all evidence. Exits must remain active
when admissions halt in every implementation and stress arm.

Remaining:developer feasibility/count audit, implementation, executable freeze,
one score, independent verification, reports and a new-data/forward decision.
No profit or loss-free expiry is promised. Every slot must either test an
economic hypothesis or identify a specific information/execution limitation.
