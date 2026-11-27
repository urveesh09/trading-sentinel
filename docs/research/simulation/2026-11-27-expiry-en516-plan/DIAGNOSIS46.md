# Why the system is inactive, and why fast exits have not supplied an edge

## Scope and verification

Reviewed Dev e43e83d9. The accepted verifier reconstructed 564 wallet order
records and 8,704 minute plus 36 received opportunity witnesses; their sum is
8,740. Its opportunity ZIP hash is
646e6a3d242a534b78398c758e470b93b1299d95675a89091acc615ca487e295.
All 65 documented mechanics tests passed again, including 19,515 independent
FIFO transitions over 1,200 seeded paths. This is not an independent rebuild
of every source, every model, or every historical execution price.

The latest implementation tested EN501, EN502, EN503 and the EN505 one-date
order comparison. It correctly retained distinct dispositions for the other
families. A proposed but unsupported family is not a failed trading policy.

## 1. The strategy does not attempt to interpret every expiry move

The ordinary NIFTY P21 common-calendar waterfall is:

| Outcome | Dates / 109 |
|---|---:|
| No observed market thesis | 84 |
| Thesis, but no original expression | 5 |
| Limit/capacity nonfill | 2 |
| Funded | 18 |

On the full 197-date dated-lot/legacy-charge panel: 149 no observed thesis,
11 unexpressed, two nonfills, 35 funded. Missing input, thesis, instrument
selection, account refusal and execution are different stages. Most inactivity
here starts before execution. Giving the same source a larger wallet or faster
order sender does not produce a thesis on those 149 days.

P21 is not the deployed E03.2 policy. Its NIFTY parent combines an early S
banker (EN87-derived OI-gated source) before 14:30 with a native late branch,
then source-specific economic selection and paid additions. The late chooser
also requires progress in the chosen option and futures over prior observations.
The SENSEX parent uses the separate CROSS template, not the same OI rule.
Do not describe all three as 'E03.2, just smarter sizing'.

The Production checkout's E03.2 signal itself requires twelve consecutive
completed minute bars, 13:00–15:00, absolute ten-change efficiency at least .7,
acceptable extension from its recent average, a preceding pullback, a fresh
resumption and agreeing futures. A one-way surge without that pullback, a
zigzag sideways opportunity, a morning move and an after-15:00 move can all
exist while this signal remains deliberately silent. Contract affordability,
fresh depth, cooldown, daily attempts and account brakes restrict it further.

### Independent raw-pattern count

`review46.py` extracts only the unchanged pure `signal` and `_count` functions
from Production's expiry_e02.py; no application module is imported. On the
existing historical trade-minute index/futures bars it finds:

| Raw signal diagnostic | NIFTY | SENSEX |
|---|---:|---:|
| Dates | 197 | 63 |
| Allowed minute checks | 23,640 | 7,560 |
| First refusal: low efficiency | 22,273 | 7,243 |
| First refusal: no pullback | 1,117 | 255 |
| First refusal: stretched | 101 | 31 |
| First refusal: no resumption | 23 | 0 |
| First refusal: futures disagree | 19 | 11 |
| Raw pattern passes | 107 | 20 |
| Dates with at least one raw pass | 76 | 13 |

These are first-failure counts in the function's order, not independent effects
of each requirement. Co-occurring failures remain possible. This experiment
does not feed the runtime's ten-second sampled bars, choose an option, apply
P21's extra source logic or run an account. It therefore cannot claim exact
Production P&L/parity. It establishes how selective that unchanged pattern is
on a declared complete minute-input panel. It does not establish that removing
efficiency or pullback requirements would pay; that failed in prior research.

## 2. Current automation is not a millisecond trading system

In Production checkout 55b5e942, scheduler_setup.py registers expiry_paper_tick
at second='*/10', max_instances=1, coalesce=True. The job collects the primary
paper snapshot, then runs expiry_e02.run_tick. Normal E03.2 management calls
`action` under `elif completed:` using the completed minute's option reading.
Pending-exit retries and the flat deadline have separate paths. A new arbitrary
packet does not normally rerun every stop/target decision immediately.

There are therefore at least four clocks: market observation, completed-feature
availability, policy evaluation, and the later executable order. In this book
there is no actual broker order: fills are paper depth simulations. Research
delays .25 and 3 seconds are assumed arrival profiles, not measured broker
round trips, exchange priority, or proof of 250-millisecond end-to-end reaction.
Production defaults inspected here are source code, not attested container
environment values or measurements of the currently running service.

Automation may avoid manual typing, coordinate rules and record every decision.
Its maximum useful speed is limited by its information feed, decision contract,
network/OMS/exchange handling, depth and risk checks. A Python calculation in a
millisecond does not make one-minute inputs or ten-second polling instantaneous.
Kite explicitly distinguishes order registration from successful execution.

## 3. Why the owner's proposed fast rule needs a direct experiment

Consider a received bid path 10 → 11 → 12 → 11.90. Two future paths can have
that identical observed prefix: one next rises to 20, the other falls to 1.
At 11.90 the same causal algorithm has the same information on both paths.
Selling protects the second and leaves much of the first; holding does the
reverse. Speed cannot distinguish the futures before new information arrives.

This does not mean every price is causeless or all prediction impossible.
Causes can be hidden, already incorporated in the quote, or too small to pay
friction after our receipt. A profitable rule needs a favorable conditional
payoff over many repetitions, not correct explanations after the event.

There is also a purely economic obstacle to 'buy every uptick, sell the first
downtick'. Assume, illustratively, one 65-unit lot bought at 10 and total buy/
sell charges of 49 rupees. A sale at bid 10.10 loses **42.50**; a sale at 9.90
loses **55.50**. The zero-net exit bid is about **10.754**. These are declared
example assumptions, not an attested historical tariff. A tiny correct move
can be a losing trade; frequent immediate exits can repeatedly pay the spread
and order fees. The actual Q experiment must charge its real modeled schedule.

Under a deliberately assumed integrable martingale mid-price and bounded
causal stopping horizon, buying at/above mid and selling at/below mid with
positive costs cannot create positive expected profit just through stopping.
Actual option prices need not satisfy that physical-measure assumption. It is
a counterexample to 'speed alone guarantees an edge', not a proof that all
our possible strategies fail. Stop research also depends on the process and
cost assumptions; it does not supply a universal best trail.

## 4. The opportunity result confirms movement, not causal selectability

EN503 found a modeled +20% premium-return opportunity on every supported date
under its one affordable observed-OTM route and hindsight sale timing. NIFTY
had 794 overlapping episodes: 754 had no observed P21 thesis during qualifying
entry clocks, 17 had the opposite thesis, and nine matched clock and side.
Only four were classified captured on a matched native tranche. The generic
route differs from P21's chooser; most rows cannot diagnose an exit error.

This is evidence of a source-coverage problem. It is not evidence that the
entry time or the peak was recognizable before the move. Same-date/side
episodes overlap, use selected later profitable sales, and do not form 794
independent funded trades. Buying throughout the day to catch them can lose
on the much larger set of unsuccessful attempts. A new entry family must
show the paid precision/coverage tradeoff, not just higher recall of hindsight.

## 5. What genuine discretionary winners tell us

Some traders have repeatable skill. A large primary study of Taiwan day traders
found persistent after-fee performance in a small minority using prior-year
ranking and next-year returns. It did not conclude every successful trader
can profit on every session, or identify a universal indicator for our market.
The right comparison is a complete independently verifiable after-cost record
with starting capital, sizing and losing days, not a screenshot of one payoff.

A large rupee win may involve more capital, more risk, short-option/multi-leg
exposure, different access or real skill. Our mandate is different: 30,000
own-cash wallet, at most 10,000 all-in session risk, long options only. A trader
earning a lakh does not establish a feasible expected return for this mandate.
No assumption that any particular reported trader is dishonest is required.

## 6. What we should change in the research

Preserve P21 as an unproven convex reference; it is positive overall but weak
on NIFTY 2026 and concentrated. Retain L/B only as exact controls. Keep the
paid-add accounting, deadline fixes, quote consumption, honest nonfills and
prior-only state. Do not randomly combine switches that worked on other sources.

The next families test the actual proposed fast policy, source coverage,
physical trade size, information lifetime and event-driven entry/exit contracts.
They include entry hypotheses without a mandatory pullback and explicit range
and reversal hypotheses; they do not quietly weaken P21. Fixed causal rules
may be piloted without fitting thirty-date models, but one native day cannot
establish profit. Trained channels stay closed without independent support.

The inference-power problem is now understood; do not allocate another ten
families to slightly changing significance rules. A valid but underpowered
test means 'not established', not 'negative edge'. The genuine trading losses
and missing information remain. New family numbers do not supply new data.
