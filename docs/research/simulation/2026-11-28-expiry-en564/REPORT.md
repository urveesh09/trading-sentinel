# EN564â€“573 results and family-tester assessment

**The broad plain retest failed.** Across 42 exposed NIFTY expiry sessions
the same-clock opposite side beat it under both base fills. The 3-second
opposite result earned only â‚¹876.17 and turned slightly negative with
â‚¹5 extra per order. The remaining positive leads were concentrated or
lost their matched control. No successor qualified.

## Monetary results

Amounts below are after modeled fees, in rupees. Arrival is assumed.
Both base lanes use one outward tick per side. A physical lot uses the
dated unit contract, with â‚¹30,000 starting cash and a shared â‚¹10,000
session allowance per book. Each date is a new wallet. All payable
outcomes in this table are from genuine one-second trade-bar evidence
through the declared next-open model.

| Family and comparison | .25s | 3s | Conclusion |
|---|---:|---:|---|
| EN565 plain retest | âˆ’16,674.91 | âˆ’13,491.32 | Lost under all six assumptions |
| EN565 first break | âˆ’16,128.75 | âˆ’21,823.37 | Lost under all six assumptions |
| EN565 opposite at return | +13,966.63 | +876.17 | 3s falls to âˆ’11.97 with extra fees |
| EN566 rolling range | âˆ’11,112.20 | âˆ’7,718.61 | More distinct episodes and still negative |
| EN567 accepted retest | âˆ’3,582.53 | âˆ’5,818.99 | Better than plain return and still negative |
| EN567 non-accepted retest | âˆ’17,260.46 | âˆ’14,427.53 | No paid continuation lead |
| EN568 directional trend context | +596.90 | +872.31 | Loses without its two best dates |
| EN569 opposite after deep failure | +2,562.67 | +2,091.62 | Loses without its two best dates |
| EN570 ATM-or-ITM on three dense dates | +6,408.86 | +4,821.67 | Nearest observed on those dates earned +7,760.50/+6,451.28 |
| EN571 paid stall, matched delta | âˆ’6,234.46 | âˆ’9,552.86 | Whole-book effect is worse |
| EN572 confirmed directional change | âˆ’10,988.52 | âˆ’10,924.06 | Both choices lost |
| EN573 all-day shared wallet | âˆ’13,795.59 | âˆ’16,642.94 | Used almost all six intents before afternoon |

The family reports and JSON receipts hold the complete arms and execution
stresses, per-date results, paired controls, costs, missed fills, price
limits, drawdown and tail sensitivity. The 3-second opposite EN565 result
also falls to âˆ’â‚¹4,749.11 without its top two dates, while the .25-second
case retains â‚¹5,804.81. EN569's same-clock direction pair has 48 and 42
common closed campaigns under the base models. `REPLICATION.md` and
`FAILED_BREAK.md` separate full-book differences from episode joins.
Trade bars cannot establish an exchange queue, actual broker latency,
depth or returns on larger positions.

## Evidence and scope

- The source archive contains 278 dates with same-expiry native option
  rows. The history and protected-date intersection allowed exactly 211
  local snapshots. The availability pass found enough strict afternoon
  feature/option clocks on 42 NIFTY and three SENSEX dates. SENSEX had only
  nine actionable canonical retests and did not clear the shared control
  or paired-action gates for the scheduled money comparisons.
- EN564 prices no strategy. It delivered the as-of source, deadline support,
  coverage mode lock, and separately checked NIFTY Nov17 depth/trade-bar
  prefixes. The archived depth controls remain an execution reference.
- EN570's count stage reopened prices only on three dates with supported
  distinct physical routes. ATM-or-ITM lost to nearest observed at both
  delays. OTM trailed at .25s and has an unresolved October 27 lot at
  3s in all three scenarios. That date retains open risk.
- EN573's single all-day wallet had already consumed six intents at 196
  baseline afternoon purchase clocks in each base scenario. Increasing the
  clock window changes activity and competition for the existing allowance.
- All five carried families have scoped validator records. EN554's first
  new Q date remains reserved. EN555-C's 24-cue frozen result applies to
  the first witness-eligible touch; the alternative reading has ten cues
  and no money. EN563 has a collision ledger and no integration score.

## Was the family-tester worth using?

Yes, for disciplined testing. The shared executor and audited risk ledger
ran all 19 policy/control arms. This study uses about 1,800 lines of
Python including its census, reporting and tests. The prior round's study
folder has about 5,200. The two studies differ in scope, so this measures
implementation size and gives no speed or token ratio. The installed
GPT-6.2 Sol high role matched its tracked definition. I followed its playbook
directly during test execution.

The independent checks changed the work. They caught a missing sale-fee
reservation at setup, a raw action difference incorrectly used as the
rolling support gate, and an unsupported single-side SENSEX case being
admitted to a paired comparison. These were corrected before the affected
money was scored. The Claude limit interrupted two historical validation
batches. The completed Claude verdict and fallback validator evidence are
retained with the affected scope. One Terra agent performed the requested
cold verification for the eligible monetary work. See CHECKPOINT.md for
commands, immutable identities and the raw-check scope.

All delivery commits are local to Dev. Production HEAD was checked read-only
at 55b5e942. No push, deployment, configuration or migration occurred.
