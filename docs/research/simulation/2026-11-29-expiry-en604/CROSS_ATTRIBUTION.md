# Where the SENSEX CROSS result comes from (EN608 and EN609)

Exposed SENSEX expiry afternoons, 63 dates, one lot per cue, independent daily
books, rupees after modeled fees. "Normal" buys at the next minute's open plus
one tick. "Strict" also never buys below the price known at the signal.
Sources: [EN608-effects.json](EN608-effects.json),
[attribution.json](attribution.json), [ENTRY_CASES.json](ENTRY_CASES.json).

## What removing the ₹1,250 limit does

It only **adds** cues. Of 121 cues, 7 are the old ones, 114 cost more than
₹1,250 a lot at the source's own reserve formula (54 dates gain a cue), none
within the limit is added and none is pushed out. This is the same under both
fee settings. The old 5 trades are identical in both books, so the whole change
is 84 new trades.

| | Old 5 trades, normal | Old 5, strict | **84 added, normal** | **84 added, strict** |
|---|---|---|---|---|
| Before fees | 2,357.00 | 1,874.00 | 11,825.00 | **-2,168.00** |
| Fees | 247.46 | 248.03 | 4,396.62 | 4,399.19 |
| Net | 2,109.54 | 1,625.97 | 7,428.38 | **-6,567.19** |
| Without the two best dates | -60.26 | -380.77 | 412.83 | -12,129.68 |
| 2025 | 2,157.56 | 1,673.99 | 2,381.57 | -1,151.86 |
| 2026 | -48.02 | -48.02 | 5,046.81 | -5,415.33 |

Under strict fills the added trades lose **before** fees, so lower fees would
not rescue them.

## Whole book

| | Normal | Strict |
|---|---|---|
| Net, 89 trades on 50 dates | 9,537.92 | -4,941.22 |
| Without the best date | 5,939.63 | -8,469.48 |
| Without the two best dates | 2,522.37 | -10,503.71 |
| Worst date | -2,642.86 | -2,988.00 |
| Fees | 4,644.08 | 4,647.22 |
| Peak money at risk in a day | 6,455.86 | 6,561.71 |

* Positive in **8 of 16** settings: every normal-fill setting, and none of the
  strict ones. The sign depends on whether one can buy below the signal price.
* The 3-second delay gives the same orders as 0.25 s at one tick. Minute bars
  cannot separate those delays, so this is not evidence about latency.

## Chosen side against the opposite side

All 121 cues had a usable contract on **both** sides (no missing-contract
asymmetry). Normal fills: 108 chosen and 106 opposite orders were sent; 19 and
21 did not fill; 89 and 85 trades closed.

| Net | Chosen, normal | Opposite, normal | Chosen, strict | Opposite, strict |
|---|---|---|---|---|
| Cues above ₹1,250 | 7,428.38 | -11,629.69 | -6,567.19 | -21,409.99 |
| Cues within ₹1,250 | 2,109.54 | -2,069.27 (0 wins of 5) | 1,625.97 | -2,242.44 |
| 65 clocks where both filled | 6,773.03 | -9,210.14 | 3,409.65 | -12,773.56 |
| Cues where only the chosen filled | 2,764.89 | | -8,350.87 | |

* The chosen side beats the opposite side in every group and under both fills.
  The opposite side loses before fees in every group.
* "Both filled" is known only afterwards. It can describe the cue; it can never
  select a trade.
* So the cue appears to carry **some side information** on these exposed dates,
  but not enough to pay when entry is not better than the signal price. This is
  not a significance claim, and no side flip or new limit is proposed.

## Checks added this session

* Causality ([check-cross.json](check-cross.json)): 369 raw-data cuts, 1,476
  comparisons, no mismatch. All 121 cues vanish when their own minute is hidden.
* The 121 cues and contracts equal the original EN161 rule with only the limit
  removed.
* Money ([recompute604.json](recompute604.json)): every order and summary
  rebuilt from raw rows by separately written code.

These show the replay follows its rules. They do **not** show that a real ask
was available at the modeled prices: there is no quote data here.
