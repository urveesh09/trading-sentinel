# What the next round should learn from the previous one

Reviewed November23,2026 against committed result557115e7 and original frozen
sources. evidence.py rechecked16 existing records, six paired comparisons and
the six PASS receipts. It ran NO new strategy. prior-evidence.json contains the
numbers below, including negative years, tails, stress and exact SENSEX entries.
These are observations on inspected data; proposed explanations remain hypotheses.

## 1. The useful exit change was conditional permission, not a magic floor

EN163:0008 gains5745.36 adverse versus one-lot native exits. But it gains only
158.95 over its PREMIUM-floor control, changing just one day. Its net floor
alone therefore has very weak evidence of a special advantage over a simple
price-based floor at this granularity. This is an exact paired-control result,
not an attribution guessed from a winning chart.

Against unconditional long holding, the same policy gains2418.48 independent
net, with319.77 left after its two best improvement days are removed. It changes
43 parents across38 sessions and helps2023/2024/2026, but costs1924.90 in2025.
This contrast is not a pure floor-only ablation: it also changes which trades
earn an extension. It supports testing conditional permission versus blanket
long holding, without proving which individual feature causes the improvement.
The unconditional-control continuous-wallet gap is much larger,11040.94:
funding history amplifies an exit difference. Do not equate that with new alpha.

The19.36x modeled cashout is genuine within the declared execution/normalized
lot contract. Overall163 still loses after removing its best day. We have a
demonstration that a tail can be retained, not a demonstration of reliably
predicting tails.171,172 and177 test different permissions to continue/exit.

There is a wider state worth investigating: native one-lot N has68 funded
parents,25 positive exits and16 positive TIME exits;163 has67/25/16. S and T
have6 and12 positive TIME exits respectively. These counts come from existing
records, not a new candidate score. They do not prove that further holding
pays.171 and177 explicitly include modest profitable time decisions rather
than making every new experiment depend only on the six changed163 states.
172 begins extra giveback protection at .5R earned gain; it does not wait for
another rare3R threshold. Actual branch support still needs blind preflight.

## 2. SENSEX gives a narrower, more interesting entry hypothesis

166:0004 has six trades, net4111.12 adverse. Without premium confirmation its
control has16 trades and loses1084.51. The paired difference5195.63 remains
2791.92 after its two best improvement days are removed, positive in both2025
and2026. Against random affordable same-side strikes, the difference is3962.01,
1553.04 without its two best improvement days. These are useful small-sample
mechanism contrasts; they are not significance or fresh-data passes.

The same controls can change event timing, strike, which submissions are used
and later access. Thus this does NOT prove that two increasing option bars
predict the next move.173 adds delay-matched/acceptance controls;174 changes
only contracts at the exact original episodes. Both are more informative than
simply making the confirmation threshold stricter after seeing its winners.

Six entries cost43.90–56.70 per share. At1250 room before fees, normalized
20-share SENSEX lots allow62.50 per share;65-share NIFTY lots allow19.23. A
cheap nominal ticket is therefore not equal exposure. The random-strike control
pays11.35% aggregate fees/entry premium, versus4.90% for166:0004, while the
no-premium control pays5.07%. Strike economics help explain the comparison
with random cheap strikes; they cannot alone explain the confirmation result.
None of these ratios identifies a causal return law.174 tests that distinction.

## 3. The best wallet gain is not the same as the best extra trade

SHARED gains1998.44 continuous versus S, but only281.80 in fixed-funding
independent economics. Remove the best two incremental days and that becomes
−1925.51. Its independent increment is positive only in2024;2023,2025 and2026
are negative. This is much weaker support for a new entry edge than the wallet
headline suggests.176 compares shared versus its own early-only component;
180 starts from the stronger shared parent instead of normalized losing N.

The formal162 nomination earns less than its own early-only and shared
controls. The previous screen was followed correctly but used an insufficient
benchmark for the stronger claim the owner wants. The new protocol separates
component usefulness, capital-path effects, reliability and replacement.
We retain the old nomination as recorded history; we do not revise its rules.

## 4. Normalized research needs a dated-contract reality check

The last reports already label NIFTY65/SENSEX20 as normalized research lots.
The next round must preserve that parity track and add a distinct dated-
contract track where evidence permits. NSE circular61415 changes NIFTY50
from50 to25 units under its April2024 transition;64625/64990 introduce another
transition in late2024, with different weekly/monthly/long-dated application;
70616 revises75 to65 under a later contract transition. One current lot size
is not the historical lot size for every expiry. [NSE61415](https://nsearchives.nseindia.com/content/circulars/FAOP61415.pdf),
[NSE64625](https://nsearchives.nseindia.com/content/circulars/FAOP64625.pdf),
[NSE64990](https://nsearchives.nseindia.com/content/circulars/FAOP64990.pdf),
[NSE70616](https://nsearchives.nseindia.com/content/circulars/FAOP70616.pdf).

This is a fidelity limitation, not a newly discovered breach of14's declared
normalized contract. The19.36x premium PRICE ratio is unchanged by a lot
convention; rupee profit, fees, affordability, integer sizing and subsequent
wallet path can change. Do not scale a normalized final wallet by a lot ratio
and call it a historical replay. Exact contract metadata and dated costs matter.

The prior inherited age clock is also a declared bar-clock approximation.
An actual timestamp-based extension must use identical strict clocks for its
candidate and comparator, while preserving the old parity result separately.
No future-close admission check at a bar's earlier OPEN. PROTOCOL.md makes
this a mandatory implementation contract rather than spending a strategy slot.

## 5. Research supports state-dependent decisions, not guaranteed forecasts

Long options have positive gamma; near-expiry at-the-money exposure can change
rapidly with the underlying. This explains convex payoff potential, not an
observable advance announcement of a10x winner. Time decay also accelerates
toward expiry under otherwise fixed conditions. A long hold can therefore
retain convexity and simultaneously lose more on nonmoving trades.
[OIC gamma](https://www.optionseducation.org/advancedconcepts/gamma),
[OIC theta](https://www.optionseducation.org/advancedconcepts/theta).
171/172/177 use that tradeoff to change the action on an owned position;
they do not assume gamma is a direction signal.178 tests payoff failure when
the underlying actually moved favourably, without inventing an IV attribution.

Leung/Zhang formulate entry and liquidation jointly with a trailing stop under
a diffusion model. Their model-dependent optimality result motivates comparing
acquisition/exit policies together and charging costs; it does not supply an
optimal NIFTY threshold or validate those modelling assumptions here.
[Primary paper](https://arxiv.org/abs/1701.03960).

## 6. OI and execution need more careful language than trader folklore

Open interest represents outstanding positions with a buyer and seller; its
change alone cannot identify a confident dealer's unhedged directional view.
Existing OI-based S/T evidence can remain useful without this story.
[OIC open-interest explanation](https://www.optionseducation.org/referencelibrary/faq/general-information).
Cboe's SPX0DTE study finds largely balanced customer activity and small net
market-maker gamma exposure in its sample. It is US evidence, not an Indian
measurement, but is a reason not to assume aggregate OI mechanically reveals
dealer gamma or that a squeeze is inevitable.
[Cboe research](https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact/).

Fu/Li/Musto/Pearson's SEC-hosted working paper finds favourable limit-order
economics in its US0DTE sample after correcting trade/quote sequencing and
accounting for unfilled-order costs. It does not contradict our one-day
adverse-selection finding: market, sample and order protocols differ. We
cannot import their fill rates. It motivates sequencing checks and measuring
missed opportunities, not assuming all patient bids save money.
[Primary working paper](https://www.sec.gov/files/dera-hope-reasonable-prc-2503.pdf).

Kite full-mode packets contain depth and exchange/last-trade timestamps;
those clocks are distinct. Displayed depth supports a marketable-walk replay
with capacity/latency limits, not proof our hypothetical resting order joined
or advanced in the exchange queue.175 tests missed intents on existing bars;
179 is explicitly gated on synchronized quote evidence.
[Kite primary documentation](https://kite.trade/docs/connect/v3/websocket/).

## 7. Why more permutations can make us less certain

Bailey et al. show why searching many configurations on the same history can
produce impressive but unrepresentative backtests. Freezing a new grid after
the researcher already knows these dates prevents silent within-run tuning;
it does not restore those dates to untouched status. Parameter stability and
chronological diagnostics help expose fragility, but cannot recreate a real
new-data exam. [Primary paper](https://www.davidhbailey.com/dhbpapers/backtest-pseudo.pdf).

The next grid has80 cells rather than unlimited permutations. It measures
entry support and state activation before P&L, retains every inert/duplicate
cell, uses stronger own comparators and limits nominations to two unique
financial policies. We explicitly permit TAIL_RESEARCH_ONLY, CAPITAL_PATH_ONLY,
RISK_TRADEOFF and INCONCLUSIVE outcomes rather than forcing a profitable label.

## What “smarter” means in these families

The proposed system changes actions when evidence changes: a lease can expire,
a profitable trade can receive more time, a large gain gets extra protection
after confirmed damage, an unfilled entry has a short-lived reason to retry,
and a strike is ranked for actual affordable exposure. Cash remains an action
when long-option economics do not support a sideways trade. None of these is
claimed reliable before scoring and genuinely new evidence. The aim is to
preserve more useful opportunities while measuring every sacrificed winner
and loss, rather than to promise profit in every possible market state.
