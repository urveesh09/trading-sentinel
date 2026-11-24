# Why 2026 is small, and what the archive actually supports

Read-only attribution at Dev 8c82835c95411ee397791eac04534919bd92b801. No new strategy was scored.
forensics29.py verifies prior freezes/completion hashes, reads hash-checked existing ledgers,
re-sums each cash event and groups cash flows by campaign. This is a narrower check than a fresh
independent verification of all strategy predicates. Prior full audit receipts remain the evidence
for those predicates; this proposal does not claim to re-perform all 625 financial replays.

## The 2,000 figure is one model, not the whole result

NIFTY 2026 subset: 43 expiry sessions in the archived cohort. All rupees below are modeled paper,
with fees, normalized research contracts and existing policies, not actual broker cash.

| L reference, EN275:0005 | Ordinary fills | Adverse fills |
|---|---:|---:|
| Funded dates |8|4|
| Campaigns |10|5|
| Winning / losing campaigns |3 / 7|3 / 2|
| Positive campaign P&L |5,734.49|5,500.72|
| Negative campaign P&L |-3,740.00|-1,148.81|
| 2026 net |1,994.49|4,351.91|
| Continuous-wallet 2026 net |1,994.49|4,351.91|

The adverse model buys fewer trades. It is not a real-world guarantee that poor fills improve
profit: padding a modeled arrival price above a tight 1% limit refuses orders, including losers.
The ordinary model funds five more campaigns. Compare common versus exclusive fills before
claiming a signal or execution improvement. A low buy price alone does not establish a good trade.
Adverse selection is a known limit-order concern; research links fill likelihood and latency with
subsequent price behavior, without proving an Indian expiry edge. [Lehalle and Mounjid](https://arxiv.org/abs/1610.00261).

Deleting every losing campaign in hindsight while retaining these exact winners and quantities
would leave 5,734.49 ordinary or 5,500.72 adverse. This is not implementable or an upper bound on
a different entry/exit/sizing strategy. It shows that merely preventing the current losses cannot
produce 30,000 of 2026 profit. More profitable opportunity selection, better management of those
opportunities, or additional paid exposure is also needed; each has different risk consequences.

Day and campaign accounting differ. Adverse has two winning dates totaling 5,157.08 and two losing
dates totaling -805.17. Jul21 includes both a winning and losing campaign; do not describe four
funded dates as four trades or say that total losing campaigns cost only 805.17.

## Activity is sparse before money is allocated

The read-only signal/trace funnel finds 17 routed raw plans on 13 of the 43 dates. The archived
adverse trace contains 15 buy intents, 10 buy rejections and two NO_CONTRACT entry skips. These
are differently staged units, not a disjoint count subtraction that proves all missed profits.
Thirty dates have no routed plan at all. Increasing the day-risk ceiling cannot create a valid
entry on those dates. Earlier experiments which loosened every signal increased losses.

Strict h3 versus replacement h2 is a state-machine issue, not just a tighter filter: replacement
h2 removed 49 of 79 later canonical events. The preserved union restored most return but increased
DD. The engine still allows only one active campaign globally; owned daily slots do not change
that. There were four parent raw cues while trend was held, and seven trend cues while parent was
held. None is automatically a missed winner. EN299/300/301 test actual executable access to them.

## A newly surfaced wallet-path qualification

The paid 0.5R one-lot addition, EN298:0005:

| 2026 result | Ordinary | Adverse |
|---|---:|---:|
| Fresh-session sum |3,111.32|5,368.06|
| One continuous wallet |**-1,543.18**|5,368.06|
| Zero-budget 2026 sessions |35|0|
| First all-year halt |2026-03-02|none|

The previously reported ordinary full-history fresh-session sum 29,981.24 is not its continuous
account result. LESSONS28's statement that independent and continuous totals agree applies to the
adverse headline rows, not all models. This is an additional disclosure, not a rewrite of frozen
outputs. Positive independent sessions must not hide a brake that prevents their real sequence.
No A or C+A successor claim follows from a positive adverse total. EN312/313 address this directly.

## The 10,000 risk allowance was not 10,000 invested in every signal

The main L initial reservation cap remains 2,500. Some dates have several fills and day commitment
above 2,500, but the starting order is smaller. A 30,000 wallet is not the notional of each option
purchase. The 10,000 allowance is a full-premium-plus-charges worst-loss ceiling, not extra margin
and not evidence of confidence. Most of it is unused when the entry is sparse or unaffordable.

Existing size experiments already show more rupee return when more paid risk is used:

| Initial cap / controller | Fresh-session 2026 | Continuous 2026 | Full-history continuous net | Full-history marked DD |
|---|---:|---:|---:|---:|
|5,000 / PROTECTED|10,572.65|10,768.08|77,827.04|5,573.63|
|10,000 / LEGACY|20,255.99|0.00|31,104.13|4,483.58|
|10,000 / PROTECTED|16,058.93|20,255.99|111,864.64|12,188.61|

Adverse model only; these are different capital policies, not equal-risk alpha comparisons.
The 10,000 legacy wallet halted Feb20 2025 and has zero budget for all 43 2026 sessions. Its
apparently attractive independently restarted 2026 is unavailable to that continuous account.
PROTECTED starts with 8,000 headroom and grows it along its path, explaining why independent
and chronological sizes differ. The larger protected book earns more but has much larger DD.
Daily risk authorization is not an annual or multi-expiry drawdown cap.

Risk-constrained and distributionally robust Kelly research studies growth under explicit
distribution/drawdown assumptions. It does not justify fitting aggressive Kelly sizes from a
handful of these campaigns. Use it as a reason to evaluate uncertainty and survival, not as a
source of a fabricated win probability. [Risk-constrained Kelly](https://web.stanford.edu/~boyd/papers/kelly.html),
[distributionally robust Kelly](https://web.stanford.edu/~boyd/papers/robust_kelly.html).

## What to keep, and what to stop repeating

Keep the no-chase trend lead as a frozen comparator, independent detector memory, its useful
runner, exact fee accounting and full-premium risk reservation. Keep C and A as small hypotheses
with their model/path weaknesses exposed. Do not call either a proven improvement.

Stop treating all missed entries as profitable, all earlier signals as the same signals, and all
lower drawdown as superior forecasting. Do not add blind retries to price-refused entries or
replace every winning runner with an early bank. Never count the same quote depth twice across
campaigns. A broker's accepted order ID is not proof of execution; partial fills, pending status
and actual trade records remain separate. [Kite order documentation](https://kite.trade/docs/connect/v3/orders/).

The next fifteen families are designed to isolate these errors and opportunities. They cannot
promise that all useful opportunities are recognizable before the outcome. No new entry signal
here is claimed to dominate E03.2 or generate 100% return. The probability and size of a future
winner remain unknown until prospective evidence exists.
