# EN636–EN641 amendment (tester, 2026-11-30, before any score)

Written by the family tester before the EN637 fit and before any family figure was read.
The plan's `PROPOSAL.md` is unchanged (SHA256 `ab162689…b80e`, checked against
`packet.json`). Each item says what the plan said, what the data or code showed, and the
smallest change. Evidence: [`../2026-11-30-expiry-en636/verify636.json`](../2026-11-30-expiry-en636/verify636.json),
the first as-written run [`verify636-run1-plan-as-written.json`](../2026-11-30-expiry-en636/verify636-run1-plan-as-written.json)
and [`verify636.py`](../2026-11-30-expiry-en636/verify636.py).

## Facts checked before building (plan section 8 "Not checked")

| Fact | Result |
|---|---|
| Rule before 2026-08-03: expiring NIFTY options settle at the index's closing value, which NSE derives from constituents' last-half-hour weighted prices | NSE product pages: final settlement price = closing price of the index in the cash market on the last trading day. The 30-minute weighting is described by NSE for stock closing prices and by broker pages for the index; **secondary sources only**, NSE index-methodology text not read. The plan's estimator treats it as a model (β, b, k absorb the difference) and EN637 tests it. |
| Exercise STT dated | 0.125% of intrinsic value to 2026-03-31, 0.15% from 2026-04-01 (Zerodha bulletin, Income Tax Department wording quoted by press). Applied by date in the session manifests. |
| SEBI circular of 15 Oct 2026 (30-minute VWAP, expiry stops 15:30 from 2026-12-07) | Press and law-firm summaries agree; **PDF text not read**. Matters for EN641 only (run 2). |
| Index minute bars are stamped at their start | Yes. All 83 dates have exactly 375 bars 09:15…15:29; the 15:30 row is a single post-close print. Daily high = max high on 83 of 83, low = min low on 82, open = first open on 79 (the 4 exceptions include 3 of the 11 dates below). |
| The stored NIFTY `kind='daily'` close is the settlement value | **Not on 11 dates.** See A1. On the other 72 it is: 70 pass as written (every deep in-the-money option within 5 points of S−K, worst miss 3.2) and the other 2 pass by A1's majority; on 40 dates the index's final post-15:30 row equals the daily close to the paisa. |

## A1 — the sanity check keeps its purpose; it fails a date only on a majority

* **Plan:** each deep in-the-money option's last trade within 5 points of S−K, else the date
  is dropped from every family.
* **Found:** as written, 13 of 83 dates fail. On **11** of them (2024-01-04 … 2024-05-16) the
  stored daily close equals the 15:29 bar's close to the paisa: it is a last tick, not the
  official close, and every deep option on those dates disagrees with it (7 of the 11 trade at
  the final post-15:30 index row instead, e.g. 2024-02-29: stored 22,042.05, official 21,982.80).
  The check caught a real data defect. On the other **2** (2026-06-30, 2026-07-28) the daily
  close is not a last tick and 12 of 13 and 11 of 13 deep options agree with it; one or two
  deep options traded 14–26 points below S−K. An option trading below its settlement value is
  the thing EN638 looks for, so dropping the date for it would remove evaluation dates by the
  very quantity under test.
* **Change:** a date fails when **more than half** of its deep options (at least 3) are outside
  5 points; with fewer, the date is kept and the outliers are listed. Result: the 11 failing
  dates are exactly the 11 with daily close = 15:29 close; they are dropped from every family.
  The 72 kept dates are 2024: 16, 2025: 26, 2026: 30. **Fit dates are therefore the 16 kept
  2024 dates** (plan: 27); evaluation dates stay 2025–26 (56).
* The final post-15:30 row is not used as a replacement settlement value for the 7 recoverable
  dates (that would be a new data rule; it can be proposed later).

## A2 — values the plan leaves open and the engine needs (fixed in the freeze)

1. **Buy ceiling.** The engine requires a limit. The plan names none, so the ceiling is the
   highest tick price whose premium + buy fees + the per-order exit reserve fits the ₹10,000
   allowance: a market-style order inside the allowance. There is no edge-based limit; a fill
   worse than the decision's reference price is kept.
2. **Clocks.** `availability_lag` 0: the bar that ended at the decision clock is visible at
   it (the plan's "completed bars 0…t−1"). Buy order lifetime 60 s, so the only fill is the
   bar that starts 60 s after the decision (nonfill if that bar has no volume; a later clock
   retries). The engine allows at most 6 buy attempts per date; dates reaching it are counted.
3. **Hold.** `cash_settle`: no mark-based stop or target (they would sell near-worthless lottery
   tickets before settlement), one position per date.
4. **Settlement value S.** The stored daily close of the kept dates, in whole paise, written
   into each session manifest (so it is inside the freeze hash). Exercise costs: dated STT on
   intrinsic value plus the same charge components as the engine's sale tariff (exchange
   0.03553%, SEBI, GST), and brokerage ₹23.60 (the plan's conservative case).
   The ₹0-brokerage case is a payoff adjustment on the same trades (decisions unchanged) and
   is labelled that way.
5. **EN637.** σₜ floor = 10th percentile of the fit dates' σ at the same clock; k = the sample
   standard deviation (n−1) of z over fit dates × clocks 15:15…15:28 with k = 1; the model is
   defined for clocks 15:01…15:28 (the EN636 fair-value guard uses 15:01…15:25).
6. **EN636 draws.** Clock uniform over 15:00…15:25 and side uniform; if that clock and side
   have no eligible strike, both are drawn again (uniform over the clock/side pairs that have
   one). A ticket must be fillable (the next bar has volume and the price fits the allowance);
   EN638 is conditioned on a fill in the same way, so the two are comparable. Control (a) draws
   from the fillable members of EN638's own eligible set. The prompt lane is run for EN638,
   not for EN636. Marks of 1×, 2× and 4× are reported for EN636 and EN638.
7. **"Lose everything"** in the 10-lakh table: every ticket of the player settles worthless.
   "Double their stake": proceeds net of exercise costs at least twice the outlay including
   buy fees.

## A3 — scope of this run

No SENSEX sentence (D1, O1) and no R1 were given, so run 1 is NIFTY only: EN637 fit and
gate, EN638, EN636. EN639 is frozen with them but scored in run 2; EN640 and EN641 are not
touched. The validator was **not run** on the owner's instruction, so nothing is called
validated.
