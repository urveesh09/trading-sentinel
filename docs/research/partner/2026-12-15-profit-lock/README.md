# Partner profit lock: PX01 rule and the PX02 "smarter sell" search (2026-12-15)

Data:
- The partner's real round trips (`partner_watch_trips`) on 13 tick-recorder days, Nov 16 to Dec 15: 555 trades (534 in the cx harness).
- Each option's bid every second, read in place from the Production tick recorder (`sx_extract.py`, `cx_extract.py`, read-only, `nice 19`).
- Synthetic trades on all 20 recorder days: buy at the ask every 5 min, 09:30–14:55, CE/PE at ATM, 1 and 3 strikes ITM; 7,604 paths (`cx_paths.py`).

Method:
- The partner is assumed to act 15 s after the message, at the bid; charges are included.
- The rule looks every 5 s (the watch's tick).

## PX01 (shipped to Dev, 56d310fd)
- **Rule:** arm at +8% from the buy; SELL when 30% of the rise is given back. It was frozen on Nov 16–Dec 3 before the holdout; see `FROZEN.md`.
- **Holdout, Dec 9–14:** +Rs 18,608 as traded; better on 3 of 4 days.
- **All 13 days:** +Rs 40,618 as traded (sx harness); better on 9 of 13 days.
- **Cost:** on Nov 30 a 12-lot trend winner was cut (−Rs 50,356 that day).

## PX02: can it sell later ("smarter") and do better? No.
On the partner's trades, each variant can only make them sell earlier than they did; measured against F1 (= PX01) over 13 days, as traded:

| Variant | vs F1 | Days |
|---|---|---|
| Noise-aware line (giveback ≥ k × the option's normal 1-min move), k 1.5/2/3 | −22k / −38k / −51k | |
| Trend-aware (40–60% giveback while NIFTY is with the trade, 30% otherwise, plus a break-even floor) | −22k to −38k | |
| Momentum-confirmed (sell at 30% only if NIFTY's last minute turned against; hard 50–60%) | −32k to −36k | |
| Break-even only | −15k | |
| Learned "calculated sell" (LightGBM: sell now vs hold on; 16 causal features; theta chosen by leave-days-out CV on the Nov days) | −26k | better on 8 of 13 days, smaller losses |
| Sell half at F1; rest own exit / 50% giveback / break-even | −23k / −26k / −12k | halves the Nov 30 hit |

Settings grid (arm 5/8/12% × give 20/30/40/50%):
- Wider giveback is worse almost everywhere: give 40–50% is worse on 9–10 of 13 days.
- Tighter is better: give 20% scores +22k over F1. It was not adopted, because it was chosen on seen data and sells even earlier.

Synthetic trades:
- The best exit flips with the period. In the Nov tuning days, holding to the 25% stop / 60 min beat F1 by +436k per lot over 4,449 paths. In the Dec test days, F1 beat holding by 191k.
- Trend-aware variants were worse than F1 on the tuning days and better on the test days.
- The learned model lost to F1 on the test days (−35k).

Conclusion:
- No variant tested here sells later and does better on average.
- The partner's rises usually reverse, so the rule's early sale is its value.
- The Nov 30 type of day (a strong trend) was not detectable in advance by any rule or by the model.
- Keep PX01 as is. Re-score from the forward record (the LOCK message context) after about 20 sessions.

Data seen: all recorder days through Dec 15 have now been used for exit research. Any new exit idea needs forward days.
