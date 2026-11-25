# Completed expiry implementation: ten families plus five learning slots

No new successor qualifies. All 15 families and 81 registered primary settings
(including explicit aliases) are implemented and scored. Arithmetic, causality,
reference, stress and archive checks pass. No live strategy or Production change
was made.

Two useful native observations:

| Question | Ordinary baseline | Follow-up | Meaning |
|---|---:|---:|---|
| Armed winner stall exit, Nov 9 | 1268.47 | 2309.72 | Same buys/add; earlier profitable sale |
| Micro30 entry economics, Nov 3/9 | −1101.67 | 166.28 | Two expensive losing campaigns excluded; marked drawdown 2317.19 → 626.85 |

Both comparisons have tiny support: one campaign and two dates. Adverse results
are 2176.59 and 52.64 respectively. A 10-second arrival misses the parent winner
and turns the gated micro stream slightly negative. These are conditional candle
models, not actual bid/ask fills. Native NIFTY covers only two request-complete
sessions; SENSEX and October 27 are partial. No full-year conclusion follows.

The full 197-date NIFTY minute tests of changed economics, additions and size do
not beat the matched existing research reference. B has ordinary net 36885.32,
2026 net 9421.27 and marked drawdown 4889.75. Removing its best two dates leaves
−3309.32. Its 2025 and SENSEX ordinary totals remain negative. This is B research,
not deployed E03.2 profit. The permitted 10000 risk is a ceiling, not mandatory
spending or expected earnings.

The good parts isolated here are cost-aware admission for a new source and armed
winner stall exits. Failed comparisons remain evidence: tighter loss exits can
cut recoveries, longer or curved fits can remove rare winners, and smaller initial
exposure reduces both return and drawdown. Entry frequency, executable price and
management are distinct problems.

Verification: 23 scoped tests, 14 old complete reference books plus 29 matching
round-32 books, 507 score files independently rebuilt, 60 fresh reruns, an 81-cell
stress panel, and 588 score/stress files restored by hash. These checks do not
prove broker fills or independently rewrite every policy state machine. A
reporting-only diagnostic failed and was repaired in 33b. Frozen source and the
failed log remain; no strategy was rescored.

Start with [LESSONS32](../2026-11-25-expiry-en329/LESSONS32.md), [LESSONS33](LESSONS33.md),
[trade details](TRADE_CASE32_33.md), [verification](VERIFICATION33.md) and
[inheritance](INHERITANCE_UPDATE32_33.md). Every cell, zero date, partial cohort,
fee, controller, year and failed comparison is linked there. Final acceptance is
acceptance32_33.json; raw archives remain local outside Git.

Dev local commits only. No push, deployment, provider requests, exports or changes
to normal F&O, E03.2, EN55, configuration or migrations. The requested implementation
is complete. No forward book is registered and no capital increase is recommended
from these exposed historical results.
