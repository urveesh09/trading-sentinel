# Start_I_Sensex_NonExpiry | paper only, from 30 December 2026

SENSEX calls on days that are not a SENSEX expiry. No real order: it is a third SENSEX run of the evening check (teacher_sensex_rules.NON_EXPIRY). On expiry days it does not run; there Start_I_Sensex_Expiry trades real money.

## The rule

The live trader's own rules for such days (second chance, up to three lots inside the day's limit, open interest exit) with three changes:

1. No buy when the top of the teacher's buy range is above 250.
2. No buy when his last SENSEX call of that day was for the other side. Every call he posted counts, bought or not, deleted or not.
3. When the profit lock would start (80% of the way to the first target, at most 20 points) the stop goes to the buy plus costs. There is no other lock. Ten minutes later the trade is sold.

## What is known

Private study, all days seen before, so nothing is proven. The build makes the trades of the tested rule: 35 of 35, 33 with the same lots and the same second of the sale. One differs because the stop looks at the last price, as a real stop order does, and not at the bid; one has a lot less inside the day's limit.

| Trader's own code | Days | This rule | The live rules for such days |
|---|---|---|---|
| Before 10 September (open interest not known) | 64 | +16,655, 16 trades | +10,837, 74 trades |
| Since 10 September | 16 | +694, 19 trades | -2,776, 63 trades |
| ... with buys 0.8 points worse | 16 | +22 | -4,792 |
| ... and without the best day | 16 | -2,715 | -8,727 |

So on recent days it loses less by trading less; it has not shown a profit. It skips most winners together with most losers (since September 34 of 49 and 24 of 32 of all calls).

## When it is judged

Once, after 25 of its trades on new days. It passes only if, with buys 0.8 points worse, it is above zero, above zero without its best day, and above the live rules on the same days (the run "paper"). The three numbers (250, ten minutes, the start of the lock) are not changed before that. Passing makes it a candidate for real money; the owner decides.

## Start_I_Sensex_NonExpiry_30 (30 December 2026, paper only)

The same calls, bought and left out alike, with a longer hold. From the same moment (80% of the way to the first target, at most 20 points) the trade is held for thirty minutes. Until then the stop is the higher of the buy plus costs and the buy plus a quarter of the best gain, and it never falls. A run of its own in the evening check (teacher_sensex_rules.NON_EXPIRY_30).

| Trader's own code | Trades | Thirty minutes | Ten minutes |
|---|---|---|---|
| Before 10 September (open interest not known) | 16 | +21,754 | +16,655 |
| Since 10 September | 19 | +8,111 | +694 |

Not proven: all days had been seen when it was chosen, and two trades make more than its whole profit since September. Every hold from 20 to 60 minutes was above zero in the study.

Judged once, after 25 trades on new days. It passes only if, with buys 0.8 points worse, it is above zero, above zero without its best day, and above Start_I_Sensex_NonExpiry on the same days. Its two numbers (thirty minutes, a quarter) are not changed before that. The owner decides about real money.
