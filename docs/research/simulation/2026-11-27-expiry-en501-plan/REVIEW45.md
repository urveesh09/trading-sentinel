# What progressed, what failed, and what the gate concealed

## What was actually checked

At Dev `4a27b175`, `verify44.py verify` passed: fifteen family commits, forty-five
cell dispositions, 22 raw-ledger hashes. Its independent arithmetic checked
6,176 minute order records, 18 received-depth order records, 19,958 minute day
records, 1,032 shared-wallet days and 1,450 shared journal events. These include
repeated controls. All 53 tests in the documented collection passed again,
including 19,515 independent FIFO transitions across 1,200 seeded paths.

I inspected the economic, minute-source, quote, learning, inference and financial
verification implementations. I did not independently refit every model,
reconstruct every historical source decision, or rerun all market scores.
Financial reconciliation cannot certify a predictive edge or true exchange fills.

The completed-minute bridge aggregates 09:15:00–09:15:59 into a 09:16 label;
the received replay makes that source available one second later. I did not
find the suspected same-minute-close lookahead there. That availability lag is
still a model assumption for downloaded trade bars, not a measured provider
delivery timestamp. Received depth supplies execution; the market source uses
the separate archived trade-bar input. The joined chain is only 42 of 82
registered options; 49 of 120 checked entry clocks have its near-ATM menu.

## The remaining lead is source-specific

These are PRIMARY controller / RAW_UNITS / dated-charge **proxies**, rupees.
The NIFTY economic panel has 109 common tariff-supported dates, not all 197
old normalized dates. Different calendars/contract specifications cannot be
compared as if an intervening rule caused the entire difference.

| Source / index | Ordinary | Adverse | 2026 ordinary / adverse | Funded dates O / A |
|---|---:|---:|---:|---:|
| B / NIFTY | -1,385.61 | 8,495.42 | 3,656.32 / 11,184.15 | 18 / 11 |
| L / NIFTY | 346.71 | 4,331.20 | 2,389.03 / 4,773.58 | 22 / 12 |
| P21 / NIFTY | 4,858.48 | 4,686.89 | -6,099.80 / -5,316.93 | 18 / 17 |
| P21 / SENSEX | 11,586.33 | 16,859.82 | 3,819.02 / 3,577.29 | 6 / 6 |

NIFTY P21 without its best date is **-761.24 / -726.73**. This is stronger
concentration than the headline positive total suggests. SENSEX P21 without
its best two dates is **2,965.54 / 4,561.35**; it still rests on only six funded
dates. Neither establishes majority-expiry profit or superiority to the exact
deployed E03.2 policy on matched physical contracts and risk.

NIFTY P21's ordinary gross is 6,329.50 and fees 1,471.02. Costs matter, but its
remaining problem is not explained solely by fees. Common-date B ordinary is
already gross negative. L ordinary is mostly consumed by costs. A single
universal entry cap, stop or runner is therefore not justified across sources.

The extra 5-per-order stress leaves NIFTY P21 at 4,358.39 / 4,406.89. This
supports retaining it as a cost-tolerant hypothesis, subject to the declared
tariff proxy. It does not attest actual brokerage or historical volume units.
Identical RAW_UNITS/RAW_LOTS realized orders mean those scenarios did not bind
here, not that either volume interpretation was proved.

On November 17, source-limit one-lot P21 earns 232.42 at 0.25-second delay and
148.03 at three seconds. B/L each lose 140.31 at 0.25 seconds and do not fill
at three seconds. The minute P21 replay with an addition earns 681.85 / 571.44.
Those amounts differ in quantity, additions and execution: **not** a pure
measurement of candle-price bias. Ordinary/adverse can change the population
of fills; adverse net need not be lower when it avoids losing trades.

## Detection barrier 1: no sparse policy could pass this gate

`learning44.panel` permits only its first synthetic clock on an eligible date.
It applies `repair41.gate_reason` on the immediately preceding ten dates.
That gate requires at least five funded dates **and ten campaigns in each fill**.

The immutable source masks permit at most:

| Mask | Funded dates in entire panel | Max eligible in any ten-date window | Max in windows actually used |
|---|---:|---:|---:|
| NIFTY B | 25 / 197 | 5 | 5 |
| NIFTY L | 36 / 197 | 5 | 5 |
| NIFTY P21 | 33 / 197 | 5 | 5 |
| SENSEX B | 4 / 63 | 2 | 1 |
| SENSEX L | 6 / 63 | 2 | 1 |
| SENSEX P21 | 6 / 63 | 3 | 1 |

One clock per eligible date implies at most five campaigns in the NIFTY gate,
below ten regardless of forecasting accuracy or profit. Broader training
restored learning but could not remove this separate admission impossibility.
The sparse zero-admission result is a valid reproduction of that inherited
contract, **not** a capable test that the planted paid signal cannot work.
The dense null's positive economic admissions are not a formal false-positive
rate: the later inference step and the estimand remain separate.

This does not invalidate losing historical books. It corrects the conclusion
we can draw from the synthetic detection experiment. It is not permission to
change an old gate and present a newly selected market curve as fresh proof.

## Detection barrier 2: the chosen evidence statistic was unreachable

EN490 cash uses X = net / 10,000 and the fixed mixture
E(n) = mean over lambda in (.01,.03,.10,.30) of product(1 + lambda X_t).
The per-policy threshold is 40. Every mixture term is increasing in each X.
Therefore replacing every observation by the world's maximum is an exact
upper bound, including on every earlier prefix.

For the moderate alternative X <= .065:

* At 25 observations even **all maximum wins** yield E = 1.215683.
* At 36 observations the upper bound is 1.340800.
* At 200 observations it is **13.462865**, still below 40.
* It takes 261 consecutive maximum wins for this fixed mixture to cross 40.

For the rare alternative X <= .40 the upper bounds at 25 and 36 observations
are 5.529575 and 16.482610. Even those all-jackpot sparse paths cannot cross;
45 consecutive maximum jackpots are needed. The 200-date rare experiment is
not algebraically impossible, but may have very low power.

These bounds concern the cash-e mixture and these synthetic supports, not every
statistical method, every utility comparison, or actual market outcomes. The
conditional-null product can be valid and simultaneously unsuitable for the
useful effects/sample size. No false-positive guarantee can supply missing
statistical power. See `review45.py` for independent arithmetic and direct
comparison with the predecessor implementation.

## Why five hundred family numbers did not create five hundred chances

1. Most versions reused the same independent dates and a few large winners.
2. Many were aliases, inactive rules, blocked data or support tests, not new
   information. A large archive is not many independent expiry outcomes.
3. Earlier normalized lot assumptions overstated some reference economics.
4. Most new candle directions or short holds never covered real option friction.
5. Stops and adds changed payouts; they did not identify unseen winners.
6. Sampling/qualification rules sometimes prevented detecting even planted
   sparse effects. This must be repaired separately from market strategy design.
7. Selecting all successful components from exposed data compounds selection.
   P21's runner and L's no-chase limit are not interchangeable winning parts.

Progress is real in execution honesty, causal source reconstruction and risk
accounting. There is **not yet commensurate progress in demonstrated new paid
information**. The next proposal is explicitly conditional on that distinction.

The research does not establish hopelessness or future profitability. It says
we should preserve P21, fix the test's ability to answer its question, and fund
only genuinely distinguishable mechanism studies with adequate observations.
