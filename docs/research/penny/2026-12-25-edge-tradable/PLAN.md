# EDGE overnight: trade only what can really be bought and sold (Dec 25, 2026)

Owner request (Dec 25): "see what they are doing, why they are doing it, and how do we improve it … smarter … earn more money".
Research only, Dev only. No runtime change in this slice.

## What was found first (development data, seen)
- Live book Oct 5 - Dec 24: 128 trades, net -Rs 636. Per trade: close -> open +0.93%, 15:20 -> close -0.13%, above-LTP buy 0.44%, charges 0.43%.
- 83 of 128 live picks had the maximum strength 1.0; three-pick nights came out in A-Z order on 28 of 37 (6 expected): ties are broken by list order.
- The booked exit is the auction price. Where the auction size was recorded (28 trades), +178 becomes -1,420; at the 09:17 bid 105 trades are -6,893 instead of +495.
- The gain sits in stocks too thin to trade. By the signal day's traded value: < Rs 50 lakh +1.38% a night but 0.91% paid over the close and
  1.46% lost from open to bid; >= Rs 5 crore +0.63%, about 0.0-0.15% paid, auctions big enough on 14 of 14 mornings.
- Buying before the upper-limit lock (stop-buy 0.5-3% below the limit): -1.17% to +0.45% before charges. Dropped.

## Cost model (`book2.py`, live receipts, by the day's traded value)
Buy above official close; opening price to 09:17 bid; share of the order the auction could take (10% of its volume). Values in `BUY`, `GAP`, `COV`.
Limits: 147 buys, 124 bids, 36 auctions; the >= Rs 5 crore buy cost is set at 0.15%, above the measured -0.02% to 0.14%.

## Frozen rule (T1)
Same EDGE scan and refusals; only picks with >= Rs 5 crore traded that day; two equal tickets of a fixed Rs 25,000; scan order; sell in the opening auction.
Threshold and slots were chosen on 2025-09-19..2026-12-23, so that window is development, not proof.
**Test windows:** Yahoo daily 2019-04..2022-12 and 2023-01..2025-06. These years were seen by earlier EDGE studies, but never scored by the day's
traded value with measured costs. Regime is neutral there (no proxy series).
**Pass, in both windows:** net > 0; net without the best 5 trades > 0; beats today's book at honest costs; worst fall <= Rs 6,250 (25%); still > 0 with the buy 0.10% dearer.

## Learned picker (T2)
LightGBM on every heavily traded band stock (not only EDGE signals), trained on Yahoo to 2025-06-30, scored once on 2025-09-19..2026-12-23.
**Pass:** net > 0, net without best 5 > 0, beats the T1 rule on the same window (+6,688) and random heavily traded stocks. One configuration, no tuning afterwards.
A pass means "worth a paper shadow", never a promise of profit.

## Amendment A1 (written after T1/T2 were scored, before any 15:15 price was read)
Scores so far: T1 fails its own worst-fall limit (9,087 and 6,485 against 6,250) and passes every other check in both windows (+87,384, +61,083).
T2 passes (+43,383, 14 of 16 months), but about half of it is gold and silver funds, Nov and Dec 2026 lose, and both tests buy near the official
close using the finished daily bar. A real order decides and pays at 15:15-15:20.
**A1 test:** Yahoo hourly bars (public). For each heavily traded stock and day, rebuild the bar as it stood at 15:15 (open, high, low, volume so far, last price),
recompute the features, choose, pay the 15:15 price + 0.15%, sell at the next official open - 0.05%. Funds (ETFs) are excluded by instrument name.
Same model, same training data, two tickets, fixed Rs 25,000. Window 2025-09-19..2026-12-23. The EDGE rule (Rs 5 crore so far by 15:15) and random
picks are scored on the same prices.
**Pass:** net > 0, net without best 5 > 0, both halves > 0, t by night > 2, beats the EDGE rule. Nov-Dec 2026 is reported separately.
