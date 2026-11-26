# Why we miss expiry opportunities: measured investigation

Reviewed Dev f35a1e0f and immutable rounds 36–38. No Production performance claim, new strategy score, acquisition or deployment. New evidence is an explicitly hindsight diagnostic on the same 197 NIFTY and 63 SENSEX already-exposed dates. Read diagnostic-contract.json, diagnostic.json, feasibility.json and verification39.json for exact scope.

## 1. The opportunity exists; our entry process rarely participates

NIFTY's causal event pipeline is **926 raw h3/.25 impulses → 79 persistent trend-state events → 43 one-lot economic-gate events → 27 funded campaigns on 25 dates**. These counts cover the original 13:00–15:00 source window. The broad hindsight action pool uses different, fixed three-minute 13:00–14:45 clocks and is not the same entry strategy.

At least one original-contract one-lot H20 action earned ₹250 under both fill models on **163 of 197 NIFTY dates**. B funded no trade on **138** of those dates. On SENSEX the equivalent figures are 59 of 63 dates, with 55 untouched by B. This proves opportunity and participation differ. It does not tell us which direction/minute to choose in real time.

Our recent families mainly modified the 27 B campaigns. They could not create entries on the 172 dates where B never funded a trade. Some earlier families did propose new entries and genuinely lost. Repeating management/sizing on B is not a substitute for a different entry action space.

## 2. A visible multiplier is not a profitable implementable policy

On NIFTY's 9,082 filled ordinary-model grid actions, within twenty minutes:

| Completed-close bid / actual entry | Observed touches | Before first observed 35% premium drawdown | Distinct dates with a touch |
|---|---:|---:|---:|
| 1.2× | 4,556 | 4,016 | 197 |
| 1.5× | 2,440 | 2,113 | 187 |
| 2× | 1,124 | 975 | 162 |
| 5× | 95 | 79 | 38 |
| 10× | 11 | 8 | 8 |

All the counted touch paths had complete observed close/low rows in this audit. Stop/target ties are conservatively stop-first. Touches are not confirmed sales: only 4,232 of the 4,556 1.2× touch actions retained that multiple at the later executable open proxy. A profit signal can give back money during execution. The audit separately retries missing sales and preserves unresolved observations.

These are overlapping actions, not independent trades or strategy returns. They cover only the original sealed candidate, afternoon grid and twenty-minute horizon, not every strike/all-day opportunity. A 10× trade elsewhere may exist. We cannot generalize the eight-date count to the entire exchange.

For the actual 27 B anchor contracts, within forty minutes, **one reached 10× before B exited**. Five anchors reached 2× only after their actual exit, versus four before exit. There are real exit givebacks and early exits to study, but an after-exit recovery does not establish a feasible instruction to hold every loser. Anchors ignore added quantities; these are contract diagnostics, not wallet returns.

## 3. Being directionally right still fails the actual option policy

The existing one-lot H20 policy outcomes average **−₹77.74 ordinary / −₹97.79 adverse** per filled NIFTY action. Ordinary median net is −₹208.46; median fees ₹48.73. Only 2,096 of 9,082 ordinary fills finish net positive. Of 2,595 gross-positive actions, 499 are nonpositive after fees. The broad entry pool has weak economics before fees as well as fee drag.

The index is directionally favorable twenty minutes after entry on 4,565 ordinary actions; **2,568 of those still have nonpositive H20 policy net**. This includes decay, repricing, costs, path reversals and earlier safety exits. The diagnostic does not identify their individual causal contributions or call all of them theta. Endpoint direction prediction is not the same target as profitable option first passage.

## 4. Two design choices deserve substantially different tests

**Risk budget versus turnover budget.** The inherited risk17 ledger keeps every purchase premium and buy fee in irrevocable daily commitment after the position closes. It safely bounds full loss, but it is a gross-purchase allowance, stricter than the owner's ₹10,000 maximum daily loss. This is an intentional conservative contract, not a newly discovered arithmetic bug. It does not explain the 926→79 event gate; it can constrain a genuinely more active, higher-premium book. EN421 will compare it with a separately proven gross-realized-loss + currently-at-risk-premium controller. No live risk rule is changed by this proposal.

**Cheap-option action space.** The original instrument policy focuses on a low premium band. At eligible observed NIFTY decision/side clocks, a contract at least one strike in the money was feasible at **0 of 14,117 observations under ₹2,500**, 5,061 under ₹5,000, and **14,090 under ₹10,000**. These are one-lot, current-bar capacity and normalized lot/fee checks, not future fills. ATM options were already affordable much more often, so the genuinely expanded lane is ITM/high-delta with underlying-thesis exits—not a claim that ATM has never been tested.

The bigger allowance creates a practically different action space: capturing a useful underlying move with a more sensitive option instead of requiring an OTM premium explosion. It can also create bigger losses and fewer affordable retries. Equal-risk controls and exact current cash are mandatory.

At the normalized NIFTY lot of 65, at least fifty points of intrinsic value alone costs ₹3250 before fees. Its exclusion by ₹2500 is therefore partly mechanical, not a newly discovered predictive signal. Actual dated lots and true execution must still be checked. The historical ten-thousand feasibility count does not override a tighter continuous cash floor.

## Wallet return must be separated from option return

A 20% premium gain on a ₹2500 position is ₹500 before costs, or 1.67% of a ₹30000 wallet. The same gain on ₹10000 is ₹2000 before costs, or 6.67% of the wallet. Doubling the wallet using only a ₹10000 ticket requires about a 4× option sale price before costs, not merely a 2× sale price. A 10× option can create a huge wallet gain; sizing cannot make its probability higher. Future reports must show allocated premium, all fees, net account return and time exposed together.

## 5. What the evidence does not establish

- The market has reasons for moves; our observable inputs need not reveal the future reason soon enough to trade it after costs.
- A faster loop cannot fix a negative forecast. A minute tape cannot establish second-level arrival or queue fills.
- Hundreds of related variants on a few dates are not hundreds of independent discoveries. All old dates remain exposed, even after a new Git freeze.
- Many proposed management models were never supported by enough B campaigns. They are untested at that domain, not universal proof that adaptive exits cannot work.
- Price-based families are not all invalidated by the two adapter mapping mistakes in round 38. Corrected source binding actually changed events, while correcting fee sizing left aggregate results unchanged. Both histories remain preserved.
- This panel has **no next-expiry symbols**. It has zero complete SENSEX mornings under even the coarse count check. The coarse NIFTY morning check finds 154 dates, whereas the stricter previous replay admitted 151; scoring must keep the strict contract rather than silently expanding coverage.

## Consequence for the next fifteen

Change the economic problem: a provable daily-loss controller; premium/strike choices that monetize ordinary index moves; source-specific index barriers; full-session auction opportunities; first-passage rather than endpoint labels; then genuinely new flow/basket/news information where data exists. Keep B as a separate convex reference. A small-profit book and a rare-tail book should have explicit separate objectives and one real cash ledger.

The next plan is not another stop/size sweep. Nor does it promise every-expiry profit. Each family must answer an economic question, show real action differences before money, and stop before expensive model/scheduler work if its required evidence or after-cost ranking fails.
