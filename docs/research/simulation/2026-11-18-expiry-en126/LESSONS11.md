# What I learned by implementing and scoring the families

These are development results on the197 NIFTY expiry sessions already studied,
not a fresh test. The fixed rules were committed as c002d8df before the one-shot
score. All140 cells were implemented;128 can use the available bars and12 EN131
packet cells are unavailable for a market score.452 controls and5 references
retain their outcomes too. Nothing was promoted, deployed or funded.

## Positive findings, without hiding the risk

There are historical policies with substantially more money than EN87. The
failure is to establish durable superiority, especially in2026, not a failure
to produce any positive number.

NIFTY adverse model, common30,000 wallet and2500 daily risk contract:

| Policy | Independent-session net | Continuous combined P&L | Wallet liquidation drawdown |2026 independent net |
|---|---:|---:|---:|---:|
| EN87/B0 reference |5,840.68|4,948.38|2,057.55|−1,662.73|
| EN126:0002 B0,legacy,bank100,hold12 |13,179.28|12,308.99|2,612.96|-2,976.45 |
| EN126:0018 calls-gated B2,legacy,bank100,hold12 |13,409.97|12,416.60|3,185.52|−5,544.43|
| EN127:0024 B2,net runner85%,target150,cap8 |16,797.00|12,901.78|3,319.29|−3,711.71|
| EN129:0011 call agreement,put veto,end14:29 |15,059.27|12,042.95|2,565.11|−3,365.39|

Independent totals reset the risk experiment each day; continuous P includes real brake/sweep consequences. Do not add the two
columns or combine independently funded index books. These are paper-model
prices and charges, never broker cash.

The strongest nominal runner earns2.61x EN87's adverse continuous P, but its
drawdown is about61% larger. It is not a dominance result. Its own changed-parent
comparison has only7 altered parents, and only3 ordinary target/runner cases.
The same old rare trades drive multiple family wins.

EN129:0011 is a more balanced lead:36 adverse parents,19 winners,15,059 net and
8,084 after removing its two best profit days. It still loses3,365 in2026 and
improves over B0 only in2024/25. It fails the registered year/recent-period
criterion, even though it passes the wallet, concentration and entry-delay
checks. We did not relax that criterion to nominate it.

## Where each mechanism stands

- **EN126 banking transfers.** The best B2 banker has49 adverse parents and
  remains positive without its two best days (+6,435). However2026 loses5,544.
  The simpler original-clock bank100/12 control remains useful inheritance;
  longer holds and busier entry windows are not universally better.
- **EN127 bounded runner improves selected historical payouts.** The best
  version adds7,594 to its B2 base, but only7 parents change. Raising a net
  profit floor and imposing a runner clock helps those cases; this is not a
  newly proven entry signal. Higher total profit comes with more drawdown.
- **EN128 progress extension does not beat the simple fixed bank12 profile.**
  Its strongest cell is8,544 independent /6,462 continuous adverse. Correct
  observed progress is not the same as enough *future* progress to pay for
  waiting. Do not infer success from its positive total against a weaker base.
- **EN129 direction-specific OI remains useful but conditional.** Agreement
  for calls plus vetoing strongly opposed puts is preferable to indiscriminately
  insisting on full agreement on every side in this sample. It still lacks
  recent-period durability. This is aggregate OI, not identified seller intent.
- **EN130 normalized contract scores mostly replicate nearest.** All twelve
  nominal grids made the same preflight rankings:74 selectable clocks,58
  different from legacy but only4 different from nearest. This is weak
  identification of the economic ranking, not twelve independent tests.
  Best independent net9,288 becomes−3,808 in its continuous wallet, with a halt.
  A positive reset-each-day total would have been unreachable. One independent
  parent is unresolved and written off; it is not a real sale.
- **EN131 fast execution is mechanically developed but market-unavailable.**
  Tests cover post-arrival quotes, capped book walks, one-share insufficiency,
  no repeated consumption, cancellation reservation and a late fill during
  cancellation. One recorded NIFTY expiry does not satisfy20 sessions. Faster
  execution cannot be credited with hypothetical profits here.
- **EN132 earlier premium expansion fails decisively.** Even the strongest
  cell loses44,443 on259 adverse parents, with66 winners and13,159 fees. It
  loses31,285 *before* fees as well, in every year. A premium that has risen
  enough to cover past friction has not thereby forecast a further profitable
  move. The result is consistent with chasing an already-repriced move; the
  simulation does not establish a unique market cause.
  Simply flipping direction is insufficient: the strongest NIFTY opposite-side
  control still loses20,549. Profitable EN132 controls reuse existing B0 clocks,
  not the proposed new opportunity signal.
- **EN133 bank-and-rebuy costs money.** The best extra entries are two trades:
  2025-08-07−708.75 and2025-12-30−648.53. Their−1,357.28 exactly explains the
  drop from the same bank100/12 profile's13,179.28 to11,822.00. These proved
  continuations failed too. Native re-entries after other exits remain allowed.
  The literal bank-and-stop control disables other second admissions as well;
  its contrast includes that effect. The pure extra-bet contrast is against
  EN126:0002, not a claim that all its control difference is due to two retries.
- **EN134 reserving capital does not repair a losing early setup.** Its best
  cell earns5,453 independent /3,987 continuous, below B0. Reserve fractions
  also make whole lots unaffordable. Reduced activity/size is not an entry edge.
  The stronger early-only control (9,604) reproduces the known nearest-one-lot
  B0/hold12 policy; adding the late setup fails to improve it.
- **EN135 does not demonstrate learning value.** Its strongest cell exactly
  reproduces the original B0 trades over the same97 dates. It does not beat
  its fixed components. See the feasibility limitation below.

## A limitation in my own plan

The60-expiry controller could never train any proposed action: before each
fit it had only7–9 funded B0 dates and14–17 funded B2 dates, against a required20.
Its apparent best performance is fallback, not a trained adaptive model. The
expanding-history version could train B2, and late in the sample B0, but did
not beat the fixed profiles. This should have been more prominently flagged
in rolling-window preflight; a whole-calendar opportunity count was insufficient.

Also, the EN135 outer sample starts2024-12-26. No proposed action has a funded
trade in its remaining2024 dates. The blanket three-positive-years nomination
criterion is therefore impossible for this controller evaluation period.
That is an evaluation-design defect in my plan, not proof a controller can
never work. We keep the registered failed check, document the limitation and
do not lower it after scoring. This alone does not rescue EN135: its best
policy also ties B0, fails changed-decision support and fails to beat fixed
components. No financial result or frozen rule has been rewritten.

## Research correctness and self-audit

The corrected engine retains inventory/reserve until a delayed sale actually
fills and commits controller memory only after admission fills.31 mechanics
tests and1,371 historical reference arm-days pass; additional post-freeze
synthetic checks cover nine family pipelines, duplicate nomination slots and
restart halfway through a three-lot target sold in pieces. The latter smoke
was run after freeze, whereas IMPL11 had intended a pre-freeze rehearsal.
Its source and receipt are retained; it never examines market profit.

The first verifier correctly stopped on EN134:0012's raw-vs-JSON diagnostic
object comparison. Its outcome is preserved in verification11-v1-failure.json.
The corrected verifier normalizes tuple/list representation and requires exact
equality of full stressed receipts; no numerical tolerance is widened. A second
verifier attempt completed its assertions but failed while writing its receipt
because of a missing Path import (verification11-v2-failure.json). The final
fresh verifier is verify11_v3.py; its exact source hash is in verification11.json.
No policy was rescored or tuned. The scored financial ledger is archived
losslessly as anatomy11.json.gz with raw/gzip checksums in archive11.json.

Two documentation distinctions matter:

- Preflight's repeated packet_expiries=1 is a global exported-evidence count,
  not one expiry for each index. The qualifying export is NIFTY Nov17; there
  are zero qualifying SENSEX expiry exports in that evidence. EN131 remains
  source-gated either way. The frozen metadata is preserved with this correction.
- Native E03.2's ordinary wallet first halts2024-01-18; its adverse wallet
  halts2023-09-14. Older prose used the ordinary date without specifying the
  scenario. Both archived numeric ledgers reproduce; they must not be conflated.

## Practical recommendation

No promotion or size increase. Keep the bank-all, bounded-runner and asymmetric
OI findings as explicitly unproven component leads. Stop expanding premium-chase
and extra-bet variants on the same archive. Correct the controller feasibility/
evaluation contract before another controller registration. Do not pretend a
larger wallet supplies predictive information. New packet evidence can measure
execution behaviour; it is not guaranteed to reveal a profitable signal.

All returns are development evidence. ANATOMY11.md, COMPONENTS11.md,
ANATOMY11-tables.md, insights11.json and every trial preserve the full outcome.
E03.2/EN55, normal F&O, runtime configuration and Production are untouched.
