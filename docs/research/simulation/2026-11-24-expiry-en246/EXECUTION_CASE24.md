# Why five seconds changes the apparent SENSEX winner

This is post-score attribution of EN251:0002 on Nov19,not a new rule or an untouched test.
The event ledger and the supplied82900CE seconds candles explain the effect without rewriting it.

|Case|Buy|Sale|Net after modeled fees|Exit|
|---|---:|---:|---:|---|
|Baseline|52.25 at14:09:36|104.05 at14:33:41|2016.09|Lease end|
|Added5s initial delay|53.75 at14:09:41|57.20 at14:21:21|85.60|Trail|
|Added15s initial delay|52.85 at14:09:51|104.05 at14:33:41|1992.08|Lease end|
|Added30s initial delay|No filled purchase|—|0|Rejected intentions|

Both filled cases buy2 lots of20 shares. The five-second case did NOT miss the buy from insufficient
volume:it bought at a higher price. Its exit changed. Native safety arms a price lock after a50%
peak gain and raises the stop to110% of entry. That gives the baseline a57.48 floor and the higher
entry a59.13 floor. At14:21:20 the completed,receipt-delayed candle reads close58.30;its modeled
bid is between those floors. The higher entry stops,while the lower entry remains held. The exit
arrives on the14:21:21 candle and modeled adverse charges/slippage produce57.20. The later recovery
lets the baseline enter its profit-backed lease and leave at104.05. The source candles for this
interval are retained in execution-case24.json.

This is threshold/path sensitivity,not a ledger bug or proof that5s always ruins a strategy. The
fifteen-second case costs less than the five-second case and stays through that pullback. Longer
delay is therefore not a monotone-return penalty when entry price changes subsequent stops and
fills. Wider spreads also change quantities/decisions,so whole-book stress returns need not be
ordered even when a particular execution price worsens.

The winning day stays positive under the two lower participation assumptions (984.45/1148.91)
and extra spread assumptions,but it is not robust in magnitude to entry timing. With no sale
observations it remains unresolved and takes a conservative2114.47 loss. That is inside the
registered10000 maximum risk capital;it is not a fill or a promise of a live exit.

Do not remove or lower that lock merely to rescue this already-seen winner. It also protects wrong
trades. A credible improvement must survive many fresh paths and a neighborhood of execution
prices,with actual bid/ask evidence. The new data demonstrates a near-doubling that the setup can
capture;it does not yet demonstrate a stable successor. Its apparent advantage is largely this
one day,and the matched NIFTY Nov23 trade loses510.87.
