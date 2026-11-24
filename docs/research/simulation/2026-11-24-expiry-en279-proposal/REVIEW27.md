# Independent review of rounds 25–26

2026-11-24. Dev checkout `7025e42c` before this proposal. This review does not establish
Production's current release. No Production access or change was made.

## What I checked myself

- Both executable freezes still verify against their archived sources and receipts.
- All **2,155 round-25 + 294 round-26 indexed ledger hashes** match the local artifacts.
- Reran the unmodified mechanics suites, without `--receipt`: **29 tests in 63.811s** and
  **11 tests in 12.100s**, both exit 0. Their historical receipts were not overwritten.
- Independently summed **3,238 archived cash events** across ten selected round-26 records and
  all available fill scenarios. Each event's premium/fee arithmetic, sequential cash, day-end
  cash and settled daily net reconcile. Available wallet cash + swept vault - opening capital
  reconciles to the reported continuous P&L.
- Recomputed the central lead's totals, support, years, tail removal and one-minute delay from
  archived days. Inspected source for execution, order caps, retry, streams and evaluation.
- Reran EN275:0005 on six selected already-published days: its two best expiry days, all four
  nonzero 2026 days and a refused/no-fill day (overlap leaves six unique dates). Each complete
  daily record matched the archive exactly. See [fresh-parity27.json](fresh-parity27.json).

This is a substantial targeted review, **not** an independent regeneration of all 2,449
ledgers' signals/depth walks or a full application-suite run. The prior agent's much larger
reconstruction counts remain that agent's verified receipts. Hash agreement proves artifact
integrity, not correctness of every economic assumption.

Reproduce the read-only artifact/arithmetic audit with `python -B review27.py`; see
[review27.json](review27.json). One initial checker attempt wrongly expected catastrophe-wallet
continuity, which the archive does not store; the checker was corrected to audit available
wallets only. Its failure is retained in `_local/review27-attempt1.log`. No old result changed.

## The promising result is present, with important qualifications

EN275:0005 (gate 0.60 / 1% cap), NIFTY, 197 exposed sessions, adverse modeled fills:

| Measure | EN275:0005 | Its same-stream 8% control |
|---|---:|---:|
| Independent-session net | 34,454.15 | 18,427.41 |
| Campaigns / traded expiries | 20 / 18 | 58 / 50 |
| Winning campaigns | 10 | 19 |
| 2023 | -592.31 | -2,684.12 |
| 2024 | 30,556.52 | 28,901.12 |
| 2025 | 138.03 | -6,446.31 |
| 2026 | 4,351.91 | -1,343.28 |
| Net without best two **expiry days** | -121.25 | -16,147.99 |
| Continuous net | 34,454.15 | 22,533.82 |
| Continuous marked drawdown | 2,443.31 | 4,735.92 |
| Net with one-minute initial entry delay | -1,101.22 | -2,885.69 |

All money is INR after modeled fees, using the study's normalized contracts. The two-best-day
removal here is by expiry, not by individual campaign. This lead is promising for development,
but still tail-dependent and thin. It does not beat P21's 58,691.42 independent-session total;
it addresses a different stream and a particular losing year.

Its best day, Mar28 2024, contributes 30,747.55; the second, Mar2 2026, contributes 3,827.85.
Together they exceed the whole 34,454.15 total. This is why an apparently excellent net/DD
ratio still does not establish routine profitable expiry capture.

**Ordinary fills: distinguish gain from total.** EN275's absolute net is **29,466.96**; its
improvement over the ordinary control is **7,785.69**, versus **16,026.74** improvement under
adverse fills. The phrase "the gain halves" concerns the improvement, not total strategy P&L.
Catastrophe net is **-6,780.46**, despite beating its control by 4,581.10. Relative improvement
under stress is not absolute profitability under stress.

The blanket wording "every book turns negative with one minute of delay" must be scoped to
the trend-stream comparison. Archived P21 remains **+17,119.27** in its `entry_plus1` arm;
EN275:0005 is **-1,101.22**. The stress-arm name and whether it also delays additions must be
carried into comparisons; do not assume all books have identical execution sensitivity.

The 2026 no-chase ledger has four campaigns on four dates: Jan20 -265.72, Mar2 +3,827.85,
Jul21 -539.45, Sep1 +1,329.23. These reconcile to 4,351.91. This is not broad daily consistency.

## New attribution finding: the cap changes quantity too

Match initial BUY events by `(expiry, decision_i, contract_j)`:

| Scenario | No-chase buys | Control buys | Matched | Different lot counts among matched |
|---|---:|---:|---:|---:|
| Adverse | 20 | 58 | 19 | 4 |
| Ordinary | 39 | 58 | 38 | 8 |
| Catastrophe | 12 | 27 | 12 | 3 |

For example, on Sep1 2026 the no-chase version buys **two lots**, the control **one**. This is
consistent with reserving at a lower limit: an additional lot sometimes fits in the same cap.
It is not a cash bug, but it means a pure "eight losers removed, winners kept unchanged"
explanation is incomplete. Fixed-lot and common-reservation controls are necessary.

In the adverse archive, the removed control campaigns sum to **-15,629.83**; matched campaigns
change by **+905.75** including sizing/management effects, and one candidate-only campaign
loses **508.84**. These sum to the 16,026.74 improvement. This is an accounting decomposition of
the actual portfolios, not a causal fixed-entry counterfactual. The independent-session paths
can change admissions and exits after earlier trades differ.

## Admission depends on the fill scenario

`en_lab4.executable()` builds an ordinary BUY from next-bar open plus one synthetic half-spread.
Adverse BUY adds two half-spreads plus at least 0.05 or 1% of raw price. `engine25.process_buys()`
then refuses that scenario's order if its padded price exceeds the limit. Thus changing costs
also changes the traded sample, size and subsequent state. That is a coherent scenario model,
but not a pure price-only robustness test or a verified IOC fill model.

This explains why adverse no-chase buys can drop from **39 to 20** while its total net rises.
It is **not** evidence that worse real fills help. OHLC does not reveal contemporaneous asks,
arrival depth, quote sequence or queue priority. A real IOC may receive an available price up
to its limit, be partially filled, or not fill. Do not clip a fictitious cost to the limit to
manufacture a fill. Use executable depth where available, and explicit bounds elsewhere.

## Other conclusions and limits

1. **The execution audit is useful but narrow.** Nov17 quote execution changes which campaigns
   fill. That proves a mechanism; it does not validate EN275, which has no inherited TL60
   campaign on the three supplied native dates. Depth sampled before arrival cannot prove a
   later fill. Paper orders do not join the exchange queue.
2. **No causal 2026 rule has been proven.** The lead was designed on already-exposed sessions.
   Year-by-year parameter selection uses only prior years inside its code, but the family and
   its grid were designed after later years were known. Call it retrospective chronological
   selection, not an untouched out-of-sample discovery.
3. **Family sign-flip p-values are conditional diagnostics.** They address that round's grid
   under a sign-symmetry assumption, not 26 adaptive rounds. Rare large asymmetric outcomes,
   overlapping mechanisms and serial dependence need calibration. Do not call the discovered
   economic edge statistically established from `p < .001` alone.
4. **Stress PASS is a completed panel.** Minute spread stresses do not act in the inherited
   executor, as the developer disclosed. Replace them with acting cost/admission tests, and
   report inactive axes; never count those rows as proof of spread robustness.
5. **Normalized lot/fee assumptions need a separate deployment bridge.** Whole-lot sizing is
   internally consistent, but constant 65/20 units over old sessions do not establish actual
   dated historical tradability. Require dated contract/fee metadata or label the panel a
   normalized capital experiment. Do not silently revise frozen comparisons.
6. **B is rejected on this evidence.** Its minute-history loss of 65k makes further bespoke
   rescues of its one recent winner a poor main research direction. Keep it for mechanics
   contrasts, not as the new baseline.
7. **A shared account changes opportunity access.** P21 with a new stream is not the sum of
   two standalone books. Slots, cash, reservations, halts, add orders and order priority are
   part of the strategy. Adding capital or ownership rules requires matched controls.

## Why more permitted risk did not solve it

The constraint was not simply an underfunded wallet: new broad entry streams repeatedly lost
after costs, and the no-chase lead earns by **not** buying many opportunities. Long option
convexity supplies a large payoff if a move is caught; it does not identify the move before
the ask reprices. Permission to lose 10,000 changes feasible exposure, not predictive value.

A 100% gain on a 30,000 wallet means 30,000 net. If 10,000 is invested in one fully paid option,
that requires roughly a **4x sale price** before fees; a 2,500 ticket requires roughly **13x**.
Observed intraday low-to-high multiples are not evidence of a timely, executable round trip.

The useful next direction is to separate **signal timing, executable acquisition price,
position size and management**. Preserve the no-chase lead unchanged as a control. Improve
the opportunity/price relationship before scaling it; isolate any capital experiment.
