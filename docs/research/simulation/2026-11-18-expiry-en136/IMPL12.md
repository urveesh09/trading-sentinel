# November19 implementation slice — EN136–EN145

Owner authorizes implementation/testing using request12-20261119.zip. Build
all124 declared cells, with named controls, without changing prior archives,
normal F&O, E03.2/EN55 registrations, Production or any downloader source.
No extra calls. Preserve original proposals as proposals; this is their
versioned implementation contract. Freeze and commit before any candidate P&L.

## Files, evidence and clarifications

round12/data12/families12/policies12/engine12/basket12/seconds12/learn12/packet12
and run12/test12/verify12/render12 in this folder. Reuse pinned strategy
functions, fees, reserve, contracts, inherited OHLC spread/capacity assumptions
and round11's corrected delayed orders. Do not edit or monkey-patch old modules.

Archive checksum/CRC receipt:acquisition12.json. Extracted sealed database stays
ignored under _local; no active database copied or opened. Read metadata first.
Only two NIFTY and one SENSEX dates contain option seconds. Eight cohort dates
lack frozen reference records. All new SENSEX option OI is zero, so its OI
capability remains FALSE. Old197 NIFTY/63 SENSEX tapes remain the development
comparison set. New older SENSEX is additionally acquired, partially exposed
history, not certified untouched. Don't use its prices to design or rank cells.

New SENSEX bars may be inspected/scored only after the implementation freeze,
as fixed price-only B1 native/bank8/bank12 transport controls. OI cells stay
unavailable there. If a newly nominated policy requires OI it cannot claim
validation from those price-only controls. No unseen/prospective claim is made.

Minute tapes retain the existing09:15–15:29 matched horizon; ordinary strategy
flat exits are before that. Post15:30 candles don't authorize past-close sales.
Newest missing NIFTY sessions still have no minute option chain in this ZIP;
underlying repairs alone cannot make them replayable. Futures roll warm-up
uses the reported21-day addendum, not the erroneous seven-day description.

S/T are the literal EN126:0002/EN129:0011 objects from round11. B0/nativeE03/EN55
and price-only B1 remain explicit references. Future quantiles on new dates
must be prepared chronologically; never borrow an older date's future threshold.

EN136 runner explicitly enables the inherited partial-target rule,85% net-peak
floor and4-minute cap, while retaining all hard/base exits. EN138 custom target
uses aggregate cash proceeds/fees; one-lot or impossible banking sells all.
Cash recovery at observation is not guaranteed after a gap. A custom bank uses
the same sale accounting and runner-state transition after actual fills.

EN139 freezes18 contracts at12:45. Every required endpoint must exist. Exact
zero innovation has no agreement and no opposition. Missing J blocks the
affected side. Level thresholds remain literal round11, never fitted to J.
Controls can isolate level/J, price-only, lagged and date-seeded direction.

EN140's separate multi-child engine uses full basket reservation before first
fill, sequential next-bar buys, two buy submissions and total3lots. The1250 or
2500 ceiling also bounds inherited base room; it never raises a base allowance.
Nearest/legacy single controls use the SAME parent net-target, not literal
premium doubling. Mixed identical instruments collapse. A failed second buy
retains/fully manages the first child. No automatic undo, rebuy or reserve reset.
All exits include per-child hard protection and aggregate net target. Entry age
begins on first fill. Each child's order fees count, even for partial baskets.

EN141's labels use standalone base states with its time exit disabled until12,
but all other target/stop exits active. Snapshot exact open inventory at age8;
simulate liquidation-now versus horizon9/10/12, both at their next available
execution bars, including intervening mandatory exits. Aggregate labels once
per date for weighting and funded support. No model sees its evaluated date.
Insufficient20 funded prior dates or10 age8 dates gives registered exit8
fallback. Fixed horizon controls and random continuation are explicit.

EN144 uses independent S/T day labels including zero days, dailyR2500, prior
window/all-expanding mean anchor,50% shrink and500 seeded DATE bootstrap draws.
Require60 prior dates,10 funded dates each,20 union; refit every20 dates from
date60. Activate only with both supported. Choose once before trading and keep
literal fallback otherwise. Preserve actual evaluated cash/brakes. If no fit
leaves60 subsequent evaluation dates, it is infeasible for a nomination; do
not move the cutoff or lower support after money is seen.

Seconds families keep causal minute decisions, original minute entry mechanics
and original minute hard exits. A versioned hook can request an earlier exit
after completed1/10-second closes; its fill must be a later observed second,
with inherited spread stress and20% observed-second volume in whole lots.
Both fine-time candidate and its matched close-only control use this overlay
executor for such exits. Price/volume disagreement versus minute data is
reported; it is a mixed BAR_LIFECYCLE proxy, not executable bid evidence.
No fill at a high, no missing-second interpolation. Stop persistence resets
on missing seconds. Native mandatory exit takes precedence at its own clock.
Exact-contract seconds must have at least30 comparable minute endpoints and
95% close agreement within max(one tick,0.1% premium); otherwise classify the
fine-time financial comparison source-unavailable. Preserve mismatch counts.
Missing exact-contract source makes that parent/date unsupported, never zero.
Only common supported dates are compared; full-intent exclusions retained.
Keep minute entry+1 and seconds+1/2/5 delay results separate.

EN143 is implemented/synthetically tested but market-gated: no20 packet expiry
sessions per index. Existing OHLC cannot substitute. Urgent paper cap is5%
below each fresh bid with1-second retries; stops/flat preempt target patience.
No bid within cap remains pending; no claim of exchange fill/queue position.

## Acceptance, freeze, scoring and delivery

Before freeze: registry counts/controls, outcome-blind geometry and rolling
support, baseline parity, fees/reserve, quantity/partial/crash tests, future
prefix and prior-date fit tests, source coverage, whole-family synthetic
pipeline rehearsal. Preserve failed preparation receipts; no candidate tuning.
Freeze every imported local research source, own procedure, data/ZIP hashes,
configuration/control registry, clocks, model seeds and nomination criteria.
Commit only own changes and marker-delimited shared-doc sections, preserving
other agents' original tails. Regenerate atlas if scope changes (research docs
helpers are outside runtime atlas); verify documentation after each commit.

One-shot development score, every cell/control/source gate. At most two unique
forward nominations per the proposal, with recent40/support/year or post-fit
block checks and matched deployable drawdown. No gate relaxation. Independently
reconcile fees/cashflows and sampled complete ordinary/adverse/wallet/delay
receipts. Save anatomy, component ledger, all-cell tables, source exclusions,
per-year/quarter, best1/2 removed and clear verdicts. Archive large ledgers
losslessly, never commit raw private market databases.

Rollout: Dev research only. Rollback: these research commits, no book migration.
Remaining before execution: implementation/tests/acceptance/freeze/commit.
No broker, Telegram, Docker or Production access is needed or authorized.

Preparation note: the first29-test pass was followed by a deliberately stopped
unfrozen preparation while reviewing fine-time comparability and transport
bindings. Two earlier unit fixture errors omitted required position fields;
they were corrected before this pass, not by changing strategy outcomes.
No candidate financial score or score marker existed. The optimized loader
computes only literal REF OI/E03 inputs; acceptance also checks archived daily
returns/fees/admissions and raw array identities, not merely two new loops.
Actual historical lot-master feasibility is unavailable from this supplied
archive; current-policy normalized lots are the primary matched study, not a
claim all historical positions were affordable under their then-current lots.

## Final outcome-blind preparation correction

The first uncommitted freeze draft/acceptance/preflight is retained as
preparation-*-v1.json. Before scoring, review corrected conservative-but-wrong
source gating of explicit no-OI controls, added two fine-time gap/persistence
integration tests and bound the local preparation cache. These do not retune a
financial outcome. A failed optimized-loader attempt omitted frame8, required
by the literal REF score; acceptance subsequently reproduced2553 archived
arm-days and full raw arrays before this final preparation.

Support counts showed that waiting for an arbitrary20-date boundary delayed
EN144's first otherwise-supported fit. The final scheduler activates at the
FIRST prior-funded-count-supported date, then refits every20 dates thereafter.
The10/10/20/60 support floors, utilities, bootstrap and all124 grids stay fixed.
This change uses funded-date counts only, before any candidate P&L. Explicit
per-cell first-supported and post-fit-date counts are saved; a model with fewer
than60 post-fit dates cannot pass its three-block nomination. EN141 stays gated
by its original20-funded/10-age8-state requirements. No after-score relaxation.
