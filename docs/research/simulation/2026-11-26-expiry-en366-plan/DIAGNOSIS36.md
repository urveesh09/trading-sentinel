# What to retain, what failed, and what is actually new

The predecessor's completion receipts, not a chat claim, are the starting point:
round34 acceptance and round35 acceptance pass. The latest425 books include336
new books and89 hash-reused references; they are not425 independent strategies.
All old dates are exposed. Native core still contains only November3/9 NIFTY
request-complete windows. Partial cohorts are retained separately.

## The most important code-level diagnosis

In round33 `response`, a lagged option/index relationship estimates beta and a
nonpositive residual drift. A recent three-minute index velocity is then
extrapolated:

`predicted_two_minute_premium_move = 2 * (beta * recent_velocity + drift)`.

This estimates how the option responded and assumes the underlying move will
continue. It does not separately estimate the future underlying move. A good
historical beta or a strong recent candle is not a calibrated return forecast.
This is a modeling assumption, not a newly established software defect.

On1,827 selected old NIFTY cues, W10/MIN_NEGATIVE/H2 predicted +2.0632 per option
unit; the future bid endpoint averaged−0.1193. RMSE4.6095 exceeded the zero-move
benchmark3.9381. Only27.6% of endpoint one-lot marks covered modeled costs.
Those endpoints are labels, never assumed executable fills.

Matching the hold to two minutes reduced the independent-session old NIFTY EC2
loss from45,732.80 to25,396.77. The reduced loss is useful, but still a loss.
It cannot be presented as the continuous loss of one30,000 wallet:those totals
reset funding across historical sessions. Four prior-expiry calibration variants
admitted no trades. Honest abstention is evidence of weak monetary prediction,
not a profitable active source.

## Mechanisms worth retaining as controls

* Source-specific entry prices:the no-chase trend source EN275 improved while
  applying the same restriction to P21 additions hurt. There is no universal
  rule that either chasing or waiting is always right.
* Economics before frequency:cost-gated native MG changed−1,101.67 to+166.28 on
  two dates by excluding expensive losing campaigns. This is weak sample
  evidence but a useful admission mechanism.
* Protect a moderate winner:S15 changed the November9 campaign1,268.47→2,309.72
  with the same buys. Net0.5R arming improved MG166.28→653.72;0.75R lost that
  benefit. Extra giveback settings mostly reproduced the controls.
* Price versus quantity:with one lot fixed, EN361's ceiling made765.31 vs754.85
  under a static ceiling; marked DD423.87 vs1,419.17. Quantity is not the entire
  mechanism. Only two dates support this comparison.
* Composition:EN364's paid-add S15/earlier-MG combination made3,312.89 vs2,476.00
  on those two dates. It is not a full-year result or a qualified new entry.
* Clock repair:in one MG phase15/7 ordinary contrast, apparent+2,229.45 became
  −200.13 when due native/fast reviews ran. Skipped management is not alpha.
  B/S15 phase wallets had no funded core trades; their seeded unit checks do
  not turn empty phase outcomes into funded execution evidence.

## Reasons progress has been small

1. Many families resize, delay or exit the same few campaigns. Their entry
   information is unchanged. Several variations are aliases or never activate.
2. A rare winner dominates aggregate profit; a small apparent improvement can
   be one historical exit. The B research control loses after its best two
   dates are removed and has a losing2025. B is not deployed E03.2 profit.
3. A price target reached later is not necessarily reached before the stop,
   decay, quote gap or affordability/entry limit prevents participation.
4. Fill selection matters:waiting can fill falling options and miss rising
   ones. Bar touches do not prove order-book queue fills. More risk makes
   these same errors bigger.
5. A classifier can forecast labels better and still rank profitable trades
   worse. EN61 already demonstrated this. EN49 and EN118 mostly selected cash;
   merely adding another learner is not an improvement.
6. Very little native data supports sub-minute claims. One-minute history cannot
   supply a one-second path. No number of variations creates fresh evidence.
7. Reusing exposed dates for hundreds of choices increases selection risk.
   Walk-forward code prevents future leakage; it does not make previously
   studied years untouched again.

## How this plan differs from repeating failed filters

EN367 separates an underlying forecast from option transfer. EN368 jointly
models nonfill, target, stop and timeout with actual payoff magnitudes, rather
than optimizing directional accuracy or assuming a winning label pays enough.
EN369 tests the tail separately. EN370 tests option-specific repricing beyond
index movement; EN371 tests shock persistence without year labels or book-P&L
regime selection. They share one causal dataset and strong cash/base-rate/null
controls, so a forecast that cannot pay is stopped before confidence sizing.

Execution, exit and allocation families use fixed matched sources. They must
show whether a change helps price, admission, quantity, loss avoidance, profit
retention or capital availability. A winning total alone does not identify
which mechanism worked. Nothing here establishes that every expiry can be
traded profitably; the objective is more genuinely profitable opportunities,
not an obligation to place a ticket every session.
