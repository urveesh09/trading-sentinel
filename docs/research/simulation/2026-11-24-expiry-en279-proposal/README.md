# Round 27 — independent review and next fifteen families

**Status: PROPOSAL ONLY.** No new family is implemented, financially scored, pushed or deployed.
Existing paper-main/runtime/normal F&O and Production are untouched. Review and proposal in Dev.

Read in order:

1. [REVIEW27.md](REVIEW27.md): what reconciles, no-chase's sizing/admission effects and limits.
2. [FAMILIES_EN279_EN293.md](FAMILIES_EN279_EN293.md): fifteen developer-ready experiments,
   99 parameter cells, controls, causal clocks, failure interpretations and acceptance.
3. [family-grids27.json](family-grids27.json): declarative axes and central settings, **not**
   a freeze of executable strategy code.
4. [SOURCES27.md](SOURCES27.md): primary execution, event-time and multiple-testing research.
5. [PLAN27.md](PLAN27.md), [review27.json](review27.json),
   [fresh-parity27.json](fresh-parity27.json), [validation27.json](validation27.json).

## What was actually rerun

- Source/receipt freeze checks for rounds 25/26.
- All 2,449 indexed artifact hashes.
- Forty unchanged mechanics tests, exit 0, without rewriting historical test receipts.
- Selected archived cash/fee arithmetic (3,238 events), totals and wallet identity.
- Six complete daily records regenerated for EN275:0005, exact against its archive.

This is not a fresh financial score, a full independent regeneration of all ledgers or a full
application-suite run. Prior large reconstruction counts belong to the developer's receipts.
One corrected audit-checker assumption is recorded in REVIEW27; old result files are unchanged.

## Family map

| Family | Experiment | Cells |
|---|---|---:|
| EN279 | Separate fill selection, execution cost and quantity | 9 |
| EN280 | Fixed-price IOC versus short bounded order lifetime | 9 |
| EN281 | Earlier CUSUM with the no-chase cap | 6 |
| EN282 | Event-triggered decisions inside the minute | 6 |
| EN283 | Held pullback followed by causal recovery | 6 |
| EN284 | Fully reset new setup after a refusal | 9 |
| EN285 | Conditional alternative strike at frozen references | 6 |
| EN286 | Synchronized index/option price evidence | 6 |
| EN287 | Local option move projection versus real acquisition cost | 6 |
| EN288 | Compression becoming directional expansion | 6 |
| EN289 | Trend maturity and explicit rearming | 6 |
| EN290 | Option nonresponse despite favorable index progress | 6 |
| EN291 | Runner contribution on the new stream | 6 |
| EN292 | Shared-wallet quotas and campaign ownership | 6 |
| EN293 | Risk/return frontier and friction-based shrinking | 6 |

The next action is isolated implementation/phase zero, followed by an actual executable
freeze. Start with EN279, then EN280/286: do not maximize another fill-model-dependent number
before establishing what the no-chase price is buying.
