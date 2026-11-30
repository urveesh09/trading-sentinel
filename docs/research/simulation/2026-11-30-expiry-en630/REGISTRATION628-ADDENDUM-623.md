# EN635 arms S-F and N-F: added with EN623's freeze

Added by the commit that freezes EN623 (EN630-plan C9), **before** any EN623
return is computed. They count only expiries dated after this commit's date, and
use every common rule of [REGISTRATION628.md](REGISTRATION628.md) except as
stated here.

| Arm | Index | Rule |
|---|---|---|
| S-F | SENSEX | Cheap-minute straddle |
| N-F | NIFTY | Cheap-minute straddle |

* **Signal:** the first decision minute 13:00-14:39 whose EN623 ratio, from that
  day's Breeze minutes, is at or below EN623's frozen cheap cut for that index and
  half-hour cell (`fit623.json`, bound by `freeze623.json`). At most one straddle
  an afternoon. A day with no cheap minute has no trade.
* **Contracts:** one lot each of the CE and the PE at the strike with both legs
  nearest the index close (ties: lower), as in `cheap623.ratio_at`.
* **Buy:** both legs under the common received-quote buy rule, each with its own
  8% ceiling from its signal-minute close, and a combined all-in reserve of at
  most Rs 10,000. **Both must fill or there is no straddle**, counted.
* **Sale:** both legs by time only: decided at the later fill + 480 s or 15:12,
  no stop and no target; common sale and 15:14 last-sale rules.
* **Pair:** one straddle is one pair. There is no opposite side.
* **Reported beside it:** the same afternoon's first non-cheap decision minute,
  under the same rules.
* **Eligibility:** may CONTINUE only if EN623 passes, EN625 test (j) passes and
  EN625's primary passes (EN630-plan C7 and C11). If EN623 fails, both arms are
  closed and not recorded. N-F is expected to end INSUFFICIENT (at most one
  straddle an afternoon).
