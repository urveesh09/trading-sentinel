# EN615-EN624, session 1: EN615, EN616 and EN617

**No new entry is shown to work. SENSEX CROSS still stands out on direction, and
NIFTY still has no entry that picks direction.** All of this is research in Dev,
**not validated** (the owner asked for none this session), and nothing is live.

| Family | Question | Answer |
|---|---|---|
| [EN615](EN615.md) | Does an entry pick direction by more than it costs? | Only SENSEX CROSS: +Rs 122 a pair against a Rs 40 cost at 1 tick (124 against 76 at 20), above random timing. NIFTY E03.2 and P21 sit in the middle of random runs |
| [EN616](EN616.md) | What does the spread really cost? | Small: half-spread H75 1 tick NIFTY, 3.5 SENSEX. Marks stay at the floors, **NIFTY 6 and SENSEX 20 ticks** |
| [EN617](EN617.md) | On 2019-22, does crossing a NIFTY strike predict the next 8 minutes? | **No** (-0.02 on 2021-22). The NIFTY index-only direction claim is closed. Day direction at 14:30 was positive (+0.22, p 0.08) but **not shown**, with little power |

## What it means for the next families

* **EN618 (NIFTY CROSS, priced once):** expect failure. On 2021-22 strike
  crossing without the premium test showed nothing. On already-seen NIFTY dates
  neither version shows direction. EN166 also lost with these settings. It is
  still the registered direct answer.
* **EN619 (any strike, both ways):** its NIFTY lab counterpart (L2) was negative
  on 2019-20, so a NIFTY pass would be flagged. SENSEX is not decided by the lab.
* **EN620 and EN621:** their money stages do not open (L5 not shown; L4 negative
  on 2019-20). Only write-ups remain.
* **SENSEX CROSS:** the premium test looks useful on SENSEX. Without it, the
  average 8-minute index move was +6.0 points, with it +13.3. Those are the dates
  CROSS was found on. The unproven part is still the price a real order gets a
  few seconds after the cue; the spread alone does not show it.

## Owner decision made in this session

The 2019-22 stamp test fails if every stored row counts (pre-open and post-close
rows). The owner chose to apply it to 09:15-15:29 before any 2019-22 price was
read. [Verbatim record](stamp-decision.json).

## Hold

The 110-signal second-by-second download stays on hold until EN618 and EN619 are
in, as the plan says. No download happened.
