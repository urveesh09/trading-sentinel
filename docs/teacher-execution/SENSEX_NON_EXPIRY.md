# Start_I_Sensex_NonExpiry | paper only, from 30 December 2026

SENSEX calls on days that are not a SENSEX expiry. No real order: it is a third SENSEX run of the evening check (teacher_sensex_rules.NON_EXPIRY). On expiry days it does not run; there Start_I_Sensex_Expiry trades real money.

## The rule

The live trader's own rules for such days (second chance, up to three lots inside the day's limit, open interest exit) with two changes:

1. No buy when his last SENSEX call of that day was for the other side. Every call he posted counts, bought or not, deleted or not.
2. When the profit lock would start (80% of the way to the first target, at most 20 points) the stop goes to the buy plus costs. There is no other lock. Ten minutes later the trade is sold.

It buys at any price. On 30 December 2026, its first day, it still left out options whose buy range ended above 250; that day (no trades) is not counted.

## Why the limit of 250 went (30 December 2026, evening, the owner's word)

The number was fitted too closely. With the plain exit a limit of 250 makes +15,294 on 71 days, 275 makes +3,580, 300 makes +16,518 and no limit +14,051; picked blind, a limit is worse than none. On 22 of 62 days every call is above it.

| Trader's own code | Days | At any price | With the limit of 250 |
|---|---|---|---|
| Before 10 September (open interest not known) | 64 | +20,728, 56 trades | +16,655, 16 trades |
| Since 10 September | 16 | +9,335, 43 trades, 16 won | +694, 19 trades |
| ... with buys 0.8 points worse | 16 | +7,943 | +22 |
| ... and without the best day | 16 | +381 | -2,715 |
| Worst day of all | 80 | -4,592 | -1,789 |

Not proven: all days had been seen. Rules without a limit did about as well as rules with one when picked on some days and counted on the others, not clearly better. With deleted losing calls put back the run is about zero since September. The gain is that it trades on most days, so it can be judged.

## What was known with the limit of 250

Private study, all days seen before, so nothing is proven. The build makes the trades of the tested rule: 35 of 35, 33 with the same lots and the same second of the sale. One differs because the stop looks at the last price, as a real stop order does, and not at the bid; one has a lot less inside the day's limit.

| Trader's own code | Days | This rule | The live rules for such days |
|---|---|---|---|
| Before 10 September (open interest not known) | 64 | +16,655, 16 trades | +10,837, 74 trades |
| Since 10 September | 16 | +694, 19 trades | -2,776, 63 trades |
| ... with buys 0.8 points worse | 16 | +22 | -4,792 |
| ... and without the best day | 16 | -2,715 | -8,727 |

So on recent days it loses less by trading less; it has not shown a profit. It skips most winners together with most losers (since September 34 of 49 and 24 of 32 of all calls).

## When it is judged

Once, after 25 of its trades on new days. It passes only if, with buys 0.8 points worse, it is above zero, above zero without its best day, and above the live rules on the same days (the run "paper"). Counted from 1 January 2027 on. Its two numbers (ten minutes, the start of the lock) are not changed before that. Passing makes it a candidate for real money; the owner decides.

## Start_I_Sensex_NonExpiry_30 (30 December 2026, paper only)

The same rule with a longer hold, and still no buy when the top of the teacher's buy range is above 250. From the same moment (80% of the way to the first target, at most 20 points) the trade is held for thirty minutes. Until then the stop is the higher of the buy plus costs and the buy plus a quarter of the best gain, and it never falls. A run of its own in the evening check (teacher_sensex_rules.NON_EXPIRY_30).

| Trader's own code | Trades | Thirty minutes | Ten minutes |
|---|---|---|---|
| Before 10 September (open interest not known) | 16 | +21,754 | +16,655 |
| Since 10 September | 19 | +8,111 | +694 |

Not proven: all days had been seen when it was chosen, and two trades make more than its whole profit since September. Every hold from 20 to 60 minutes was above zero in the study.

Judged once, after 25 trades on new days. It passes only if, with buys 0.8 points worse, it is above zero, above zero without its best day, and above Start_I_Sensex_NonExpiry on the same days. Its two numbers (thirty minutes, a quarter) are not changed before that. The owner decides about real money.

## Start_I_Sensex_NonExpiry_Both (30 December 2026, paper only)

Both classes of his calls in one wallet, with one day limit and two slots (teacher_sensex_rules.NON_EXPIRY_BOTH).

Class 1 is what Start_I_Sensex_NonExpiry_30 buys, traded as there. Class 2 is what that one leaves out (range above 250, or right after a call for the other side), and is bought only after proof:

1. The price at which the call would have been bought is noted, from 9:45 on. Nothing is bought.
2. The bid has to rise 15 above that price within 15 minutes. One second later the price is the top.
3. The buy is a limit order 5 below the top, within 3 minutes. If the option touches the call's first stop before that, it is not bought.
4. One lot; two after the first class 2 buy of the day.
5. The stop is the call's first one, at least 5 points under the buy and at most 15% of it. From 25 points of gain it keeps 30% of the best gain. Sold 60 points above the buy, or after 30 minutes.

| Study, one wallet, days that are not an expiry | Class 1 alone | Both classes | Worst day alone / both |
|---|---|---|---|
| Before 10 September (47 days) | +23,059 | +44,673 | -591 / -1,100 |
| Since 10 September (15 days) | +8,038 | +19,398 | -1,851 / -621 |
| Nine more days | +23 | +2,221 | -5 / -5 |

Class 2 with one lot: 65 buys, 86% won, +23,450; bought at once, as the calls came, the same calls make -59 and lose six times as much. The proof keeps two thirds of them out.

Not proven: all days had been seen, and the rule was chosen from very many. Calls with made-up times do not earn with it (-140), so it lives from his calls. Expect about half. With all neighbours of its numbers the result stays above zero.

Not better, tested on the same days: the earlier profit lock (12 back from 20) in place of the 30% or on top of it, two lots from the first buy on, more than two trades at once.

Judged once, after 25 buys of class 2 on new days (about five weeks). It passes only if class 2, with buys 0.8 points worse, is above zero and above zero without its best day, and the run is above Start_I_Sensex_NonExpiry_30 on the same days. Its numbers are not changed before that. The owner decides about real money.
