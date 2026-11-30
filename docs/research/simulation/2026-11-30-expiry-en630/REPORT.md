# EN622-EN635: test of the EN630 proposal (2026-11-30)

**No entry is confirmed.** The one decisive test, SENSEX CROSS on 42 older
expiries, **gave no verdict**: CROSS fired only 21 times there, mostly because the
older SENSEX futures were barely traded. What those signals did was bad: they lost
Rs 9,103, and the index moved against them. NIFTY still has no usable entry. This
is research in Dev, **not validated**. Nothing is live and nothing was pushed.

## Results

| Family | Question | Result |
|---|---|---|
| [EN625](EN625.md) | Does CROSS work on 42 older SENSEX dates? | **No verdict (SUPPORT_BLOCKED):** 17 pairs on 12 dates; 30 on 15 needed. Chosen side -Rs 9,103, edge -Rs 205 a signal; the index moved -39 points |
| [EN630](EN630.md) | Buy one strike in the money? | Past dates: +Rs 63 a signal, weak. Test (i) on older dates: **no verdict**; it did worse there |
| [EN634](EN634.md) | Do holding-time patterns repeat? | **No.** Selling at 3 minutes was better on 12 of 13 older dates, the opposite of before |
| [EN623](EN623.md) | Are there cheap minutes to buy both options? | **Fails.** Cheap minutes were no better and still lost 2-6% in 8 minutes |
| [EN627](EN627.md) | Do SENSEX options move before the index? | **Fails.** Chosen side -Rs 32,263; the extra signals leaned the wrong way |
| [EN628/EN635](REGISTRATION628.md) | Track the rules on new expiries | Registered, **0 observations**; every arm is control-only |
| [EN624](EN624.md) | Default entry plus a fallback | Not opened: nothing passed |
| [EN633](EN633.md) | Cheap straddle | Not opened (EN623 failed) |
| [EN626, EN631, EN632 pilot](EN626P.md) | One-second delay, exits, waiting order | **Pilot only, on the 11 of 121 signals with stored rows:** a 3-second delay cost 41 ticks on average (middle value 5); quick exits worse; the waiting order missed 2 winners. Registered runs not done |
| [EN622](EN622.md) | Act within the minute | Not opened |

EN629 stays closed (EN618 failed).

## What changed in what we believe

* **SENSEX CROSS is weaker, not disproved.** It remains the only rule that ever
  showed a direction edge above its cost, but only on the dates it was found on.
  The new dates gave too few signals to judge it, and none of what they gave
  supports it.
* **CROSS leans on SENSEX futures trading.** Without recent futures movement it
  cannot judge a crossing. On the older dates that blocked far more crossings
  (283 for flat futures and 97 for missing bars, against 98 and 0 on 63 past
  dates).
* **No exit rule is reliable.** Even "quick exits are worse" reversed on the new
  dates.
* **Buying both options in cheap minutes does not work** on these afternoons.
* **There is no unused history left for this question** with SENSEX option prices.
  From here only new expiries can add evidence, which takes months.

## Decisions taken for the owner

| | Decision |
|---|---|
| D1 | No download; the download skill unchanged. So the registered EN626, EN631 and EN632 runs did not happen |
| D2 | EN622 recorded as not opened |
| D3 | Sentence 1' used: the 42 dates are now opened, once, for good |
| D4 | Sentence 4' used: forward rules registered at `7649e018` (09:19 IST) |
| D5 | The whole plan ran today in order, not three families a session |
| D6 | Fixed before the opening: S-A may only earn "keep recording" if EN625 passed. It did not |
| D7 | On the owner's later instruction, ran EN626, EN631 and EN632 as a pilot on the stored one-second rows (method frozen `44371866`). The first version wrongly left them out |

## What only the owner can do

* **Recorder exports.** After each expiry, export that day's TR01 recorder data
  within 35 days, or the day is never scored. The first are NIFTY 2026-12-01 (by
  2027-01-05) and SENSEX 2026-12-03 (by 2027-01-07). The scoring tool does not
  exist yet; it needs the first export. Not checked: whether the recorder
  currently captures both indices.
* **Full one-second tests (optional).** They would need a change to the download
  tool (sentence S), a same-day Breeze login and sentence 2'. The pilot's warning
  on delay cost is the best reason to do them if CROSS is pursued further.

## Checks

* Each score was frozen and committed first; no score was rerun.
* A second implementation from raw rows found **0 mismatches** for EN623, EN627,
  EN630 stage 1, EN625 and the one-second pilot. EN625's opening was also rehearsed: the same code
  repeated EN615's 121 signals and every priced figure on 63 past dates, and the
  checker passed on that dry run before the freeze.
* Causality: later rows changed no EN627 signal or order pick, and the planted
  look-ahead was caught; EN623's ratio ignores later rows.
* The rehearsal found one loader error before the freeze: it applied the
  pre-April-2026 sale fee to later past dates. The 42 older dates were never
  affected.
* Shared engine unchanged since `2b7bffc6`; its 58 tests and 48 new tests pass.
* Not run by an independent validator (the owner asks for one when wanted).
* Production: only read, to confirm that its two E03.2 signal functions equal
  Dev's. Nothing edited there.
* The guide-staging script stopped because another author's uncommitted copy of
  `NEXT_AGENT_PLAN.md` uses Windows line endings; a byte-exact copy of the script
  ([stage_docs630.py](stage_docs630.py)) was used. Their text is unchanged.

## Files

Plan and decisions: [PLAN.md](PLAN.md). Resume from [CHECKPOINT.md](CHECKPOINT.md).
