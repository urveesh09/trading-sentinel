# Round24: useful progress,not a qualified expiry successor

The important positive result is a new entry stream that captures a near-doubling on SENSEX.
The important negative result is that its apparent superiority is still one-day and execution-path
dependent. The old-history directional-state correction helps modestly. Broadening entries and
attaching OI to them does not reproduce the earlier rare-entry edge. Nothing here justifies a
Production strategy replacement or increased risk.

## The supplied recent seconds data

These are three different expiry sessions,using modeled adverse fills and charges. The starting
wallet is ₹30,000;the research risk ceiling is ₹10,000. Numbers are not broker cash or a full 2026 result.

|Book|NIFTY Nov 17|SENSEX Nov 19|NIFTY Nov 23|Total|
|---|---:|---:|---:|---:|
|P21 parent,with additions|928.22|0|0|928.22|
|Same-room parent, no additions|881.65|0|0|881.65|
|E03.2 native reference|287.48|0|0|287.48|
|Preselected central EN247|245.14|0|0|245.14|
|EN251:0002, index only, 5 s freshness|245.14|2016.09|−510.87|1750.36|
|EN251:0008, same setup requiring futures|245.14|0|0|245.14|

The native E03.2 reference retains its one-lot/2500 daily contract. The new streams can use more
lots,so comparing their raw totals is not a pure signal-quality comparison. The within-family
EN251 comparison holds the setup,management,capital rules and freshness setting fixed and changes
the required information. It gains 1505.22 on these three sessions:the SENSEX winner less the extra
NIFTY loser. That is an interpretable trade-off,not a reason to remove futures confirmation globally.

The two newly supplied dates first received the frozen central EN247 question,which made no
trades on them. EN251 is a maximum found in the subsequently exposed,frozen grid. It is not the
winner of that preselected test. Four EN251 cells have the exact same trades;they are one observed
path,not four independent confirmations. Adding option confirmation changes nothing in those cells.

SENSEX Nov 19:two 20-share lots of 82900CE buy at modeled 52.25 at 14:09:36 and sell at 104.05 at 14:33:41.
The result is 2016.09 after fees. Nov 23's new NIFTY call loses ₹510.87. Removing the SENSEX day leaves
the stream at−265.73. Removing its two best days leaves−510.87. It has 3 campaigns and 2 winning days.

The three-session continuous account ends with 30619.75 cash and 1130.61 swept aside,total 31750.36.
Its modeled liquidation drawdown is 510.87. Swept profit is not available for new positions.

## Why the attractive recent result is not robust enough

The separately registered,post-selection 38-case panel probes the actual winning and losing days.
It is falsification,not a fresh qualification test:

|Nov 19 SENSEX change|Modeled net|
|---|---:|
|Baseline|2016.09|
|Additional 1 s initial delay|2014.09|
|Additional 5 s initial delay|85.60|
|Additional 15 s initial delay|1992.08|
|Additional 30/60 s initial delay|0,unfilled|
|Half / quarter modeled participation|984.45 /1148.91|
|Additional2× modeled spread|1966.17|
|No exit observations|−2114.47,unresolved;not a sale|

Five seconds changes the purchase to53.75. The inherited110%-of-entry profit lock is then59.13
instead of57.48. A brief pullback crosses the higher floor and the trade leaves before the recovery.
This is a concrete entry/exit interaction,not a ledger error. See EXECUTION_CASE24.md for the exact
candles and events. Lowering the lock to rescue this one known winner would be overfitting. The
right next evidence is independent expiry paths and executable bid/ask validation.

All 6 targeted restart cases reproduce the full result byte for byte:pending purchase,open inventory
and pending sale,on both dates. That supports machinery correctness;it does not make the edge real.

## What changed on the old 197 NIFTY expiries

These sessions were already studied. The table uses independent-session adverse net;the continuous
columns are separately replayed accounts,not a sum of reset-day returns.

|Book|Independent net|2026 net|Continuous net|Liquidation DD|
|---|---:|---:|---:|---:|
|P21 parent|58691.42|−6249.70|59108.88|4175.27|
|Prior strict trend/lease reference|18427.41|−1343.28|22533.82|4735.92|
|EN246:0002,current direction/180s state|19985.11|−759.73|23605.86|4431.06|
|EN255:0003,broader reserved stream|37248.06|−10210.07|−4148.39|4206.77|

EN246 improves its matched trend reference by ₹1,557.70 and reduces2026's loss by ₹583.55. After removing
the two largest incremental improvements,its paired benefit is only ₹72.26. The continuous legacy
wallet admits 28 of its 54 campaigns and has 76 halted sessions. It is not a robust parent replacement.
Its correct lesson is to retain directional state explicitly and avoid stale/opposed routing,then
test the fix within the actual parent/strict-stream combination instead of assuming portability.

EN255 is the clearest inactivity lesson:it trades 129 of 197 sessions and wins 36. The P21 parent
trades 35 and wins 14. More activity brings worse2026 performance and an account that halts before
later winners,despite a positive independently reset-day total. Opportunity count is not edge.

The new OI family is also context-dependent. Its best primary minute analogue loses ₹40,638.62;
the no-OI version loses ₹56,584.84. OI can remove some bad entries without creating a profitable book.
The earlier frozen 15-minute OI controls do better than the new short-horizon OI representations,
but still lose here. EN87's good result was a conjunction of entry timing,contract and management;
its OI feature cannot be transplanted into any broad impulse stream and expected to retain that edge.

## What the families actually teach

|Family|Question / lesson|
|---|---|
|EN246|Directional state fixes a real routing ambiguity;modest matched gain,remaining losses and wallet attrition|
|EN247|Context window and age change which episodes are eligible;minute analogue fails its matched reference;native support tiny|
|EN248|Compression/acceptance variants produce few native opportunities;the recent combined range is−441.30 to0|
|EN249|Held pullbacks can earn in the new sample (up to ₹577.18),but only one campaign;NO_HOLD is an alias,not an independent control|
|EN250|Confirmed failure/reversal produces123.76–214.57 on the three-session account;one campaign cannot establish reliability|
|EN251|Required information can veto a good entry and a bad entry;best recent sample,but one-day and latency-sensitive|
|EN252|Option response gives234.52–245.14,essentially the same one campaign;not a new broad edge|
|EN253|Failure-exit changes do not act materially on this three-session parent;all primary totals881.65|
|EN254|Stress-sized additions are checked against same-arm FLAT controls on individual native dates;very few additions are available|
|EN255|Slot/budget reservation protects the parent mechanically;the broader old-history stream still degrades economics|
|EN256|Earlier admission windows give the same245.14 native path;no support for a morning edge|
|EN257|Short-horizon OI is not a transferable universal entry fix;SENSEX OI unavailable,not scored as zero|
|EN258|Proof-based retry variants give the same245.14 combined path;no observed incremental retry benefit|
|EN259|Existing depth shows immediate fillability for selected Nov 17 intentions;passive queue/acknowledgement P&L unresolved|
|EN260|Combining non-contributing components does not create edge;best recent1173.36 is the extra245.14 Nov 17 stream|

See COMPONENTS24.md for paired campaign attribution and ANATOMY24-tables.md/ANATOMY24-days.md
for every published model and active session. The 100 declarations are not100 independently tested
economic ideas:many share entries or produce identical paths. All 92 candle-supported primary cells
were scored,with their applicable controls;the 8 EN259 execution cells remain diagnostic-only.

## Where the effort should go next

Keep the directional-state correction as a narrowly scoped hypothesis. Retain the actual parent
and original rare-entry/lease components as benchmarks. Do not deploy the broad stream,short-OI
replacement or a looser risk controller because an independently reset table looks attractive.

The useful next development target is execution-aware validation of the recent information stream:
freeze a representative index-only setup against its exact futures-required sibling,record actual
bid/ask and decision/arrival/exit state,and evaluate fresh expiries without retuning after each day.
The intent is to test whether usable market information helps,not to reward a slower feed or loosen
freshness until a past winner appears. Two-/five-/twenty-second source-age arms already show that
timing changes downstream exits. A new source of information must beat activity-matched controls.

Further exit work must measure a neighborhood of entry prices and stop levels,not maximize this
one SENSEX recovery. Preserve the full-premium risk budget. Permission to risk ₹10,000 does not supply
predictive confidence or require spending10000 on a weakly supported entry. No new native successor
can qualify from three sessions;no Production or normal F&O change is part of this work.

## Integrity and limitations

The strategy source/configuration/data were committed before financial scoring. Old references
reproduce 21 archived full records. Main 47 mechanics/prefix tests pass. Native candles use an explicit
conservative information/arrival clock;they are not bid/ask fills. Small samples,normalized older
contract/fee settings,single-seed descriptive controls and exposed-history selection remain limits.

The initial quote diagnostic had an exact-arrival-time bug;its original source/result are preserved
and invalidated. A versioned corrected diagnostic has its own committed freeze. An added independent
wallet check initially misclassified proceeds-funded variable sale taxes as initial loss capital;
its failed attempt is retained and corrected to the pre-existing contract. Neither changed the main
strategy engine or score. See EVIDENCE24.md,DEPTH_ERRATA24.md and WALLET_AUDIT_NOTES24.md.

All work is isolated research in Dev. No broker/provider/Telegram calls,Production edits,push or
deployment. Large data and restored ledgers remain local under _local;hash indices are committed.
