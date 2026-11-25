# Saved campaign details: good and failed comparisons

These are modeled historical candle fills,not broker cash. All timesIST refer
to the raw arrival bar start. Decisions use only completed evidence under the
declared conservative native clock. Lot65 is normalized research,not verified
dated contract-master evidence. Frozen input columnj23 is the selected NIFTY
call;archive/data metadata identifies the contract. No price/limit is invented.

## November9,2026: same purchase and add,different profitable exit

Ordinary model:

| Event | B | Fast stall EN340:0001 (=EN335:0003 here) |
|---|---|---|
|14:14:02 buy |2lots at16.60,fee24.57 |Same |
|14:17:02 paid add |1lot at26.80,fee24.38 |Same |
|Exit |14:23:02 at27.05 |14:21:31 at32.40 |
|Exit fees initial/add |30.35/26.98 |31.69/27.64 |
|Net after all fees |1268.47 |2309.72 |
|OriginalR0 |2229.79 |Same |
|Marked drawdown |642.68 |Same |

Difference1041.25 comes from selling the same3lots at a higher observed eligible
exit bar,after the armed stall rule. It does not discover a different winning
entry or improve this campaign's earlier downside. Hold-value-only exits later
at14:22:46/28.15 and earns1482.56. Thus the stall rule explains the combined
fast-exit gain on this date. A tighter0.20R0/2sec joint-damage exit instead turns
the campaign into−610.24 before it recovers;both good and bad comparisons remain.

Adverse model buys16.85(two lots) and27.15(one). B sells26.70,net1145.07. Fast
stall sells32.00,net2176.59. Difference1031.52. Total fees106.18/108.16 respectively.
The1% original price cap refuses the campaign at10sec/60sec arrival. No modeled
profit at those arrivals means no position,not successful loss prevention.

## New source,cost gate: the small winners and stressed loser are all saved

EN342:0002,micro30/h1.5 with actual-contract cost gate:

| Date | Ordinary events | Ordinary net | Adverse net |
|---|---|---:|---:|
|Nov3 |14:30:21buy3lots11.90;14:46:03sell12.25,TRAIL,total fees52.84 |15.41|−62.52|
|Nov9 |13:31:56buy1lot19.70;13:40:02sell22.80,TIME,total fees50.63 |150.87|115.16|

Ungated same-source ordinary daily totals were−383.03/−718.64 on those dates.
The gate changes accepted campaigns;do not subtract fees on only common fills
and call the entire change execution alpha. Its two-day ordinary166.28 and
adverse52.64 are useful diagnostic observations,not a reliable daily income.

Complete bank/order/position histories and failed attempts are preserved in the
tracked indexes and local hash-restored ledgers. components32/33 andANATOMY32/33
include the losing controls,partial cohorts,other fill models and all zero dates.
Do not preserve only this positive case or use it to raise live capital.
