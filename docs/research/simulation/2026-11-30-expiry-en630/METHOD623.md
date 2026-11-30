# EN623 method: when is an option cheap?

Rules: EN615-plan C16 (binding) over its proposal. 139 exposed expiry
afternoons (76 NIFTY, 63 SENSEX). Description and one pre-set test; no trading
rule follows from it by itself. Frozen in two steps before any return.

## Decision minutes and the ratio (bars ended at the decision only)

* Decision minutes T = 13:00 .. 14:39 (bar-end clock).
* Strike: the strike with both a CE and a PE on the tape nearest the index close
  of the bar ending at T (ties: lower). The minute is used only if both legs have
  a bar ending at T with volume > 0; otherwise it is skipped and counted.
* Sigma: `data13.sigma` on the 31 index closes ending at T (30 one-minute moves),
  in index points. Zero or missing sigma skips the minute.
* **ratio = (CE close + PE close) / (sigma x sqrt(minutes left to 15:30))**.
* **Reading of the formula.** The proposal wrote "spot x 30-min realised sigma x
  sqrt(minutes left)" and C16 replaced the rule with "realised sigma =
  data13.sigma on index closes". That function returns **points**, so multiplying
  by spot again would count spot twice and make the ratio drift with the index
  level. The ratio above is dimensionless and uses the same three ingredients. It
  is fixed here before any ratio or return is computed.

## Terciles (step 1: no return is computed)

* Fit dates: NIFTY 2024 and 2025; SENSEX 2025 (from 2025-07-29). 2026 is not read.
* Cells: 13:00-13:29, 13:30-13:59, 14:00-14:29, 14:30-14:39.
* Per index and cell: the 1/3 and 2/3 quantiles of the ratio (linear
  interpolation). **Cheap = ratio <= the 1/3 quantile**; every other minute is
  "other".

## Returns (step 2, after the cuts are committed)

* Buy one lot of the CE and of the PE at the **open of the bar starting at T**,
  and sell both at the **open of the bar starting at T + 8 min**. Both bars of
  both legs need volume > 0, otherwise the minute is dropped and counted.
* No stop. Mark: NIFTY 6 ticks, SENSEX 20 ticks on every buy and sale. Dated lot,
  engine fee function (Rs 23.60 an order plus dated rates, on both legs).
* **Return = (CE net + PE net) / (CE premium paid + PE premium paid)**; premium
  excludes fees, nets include them. A sale price of zero counts as no sale.
* Primary hold 8 min. The 30-minute hold is reported only.
* This is a map: minutes are priced one by one, with no account, day limit or
  fill queue.

## Test on 2026

* Per date: mean return of cheap minutes minus mean return of other minutes. A
  date needs at least 5 priced minutes in each group.
* **PASS** needs, in **both** NIFTY and SENSEX: one-sided date-bootstrap p < .025
  (10,000 draws, seed 623, share of resampled means <= 0), mean difference > 0,
  at least 20 such dates, and mean > 0 without the two best dates.
* Reported beside it: the cheap group's own return (date means over the same
  dates), t, 2024-25 in-sample figures, and the 30-minute hold.
* **EN633 / test (j) opens only if EN623 passes and SENSEX 2026 cheap-minute
  mean return (date means over the qualifying dates) is above zero** (EN630-plan
  C7). A pass does not by itself mean buying cheap minutes earns money.

## Checks

* Before the cuts are committed (fit dates only): corrupting every bar after T
  leaves the strike, sigma and ratio unchanged; corrupting the bar that ends at T
  changes it.
* After the score: a separate rebuild from raw rows of every ratio, cut, return,
  date difference and p-value.
