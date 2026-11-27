# EN436–EN445 component anatomy

All money in the narrative is normalized simulated rupees. The JSON ledgers for
this round use integer paise, while exact legacy B fields labelled rupees stay in
rupees. Dates were previously exposed. “Ordinary / adverse” uses the same
requested population, but may use a different set of fills. Session starts,
one-lot order limits, broker-free cash, full loss, confirmed principal, fees and
sell deadlines are explicit. No holding bound is a promise of a sale.

| Family | Exercise and verdict | What changed and what we learned |
|---|---|---|
| EN436 | 6 primary cells, same-clock ITM half-premium/index controls and OTM expression controls. Economic fail as a replacement entry engine. | NIFTY 6C + episode damage earned ₹2,071.33 / ₹4,915.47 versus ₹3,746.74 / ₹10,764.63 for the half-premium control. Excluding the two best dates gives −₹2,173.70 / ₹743.69. SENSEX 12C + index noise earned ₹3,283.60 / ₹2,108.09 but dropped to −₹500.74 / −₹1,333.54 without its best two dates, and −₹2,635.71 in the independent initial-delay arm. The central 6C index stop was positive on SENSEX, with both arms negative without the two best dates. |
| EN437 | 6 event-state policies, confirmed/no-cost/reverse/random-side and h3/ACTIVE clock controls. Economic fail. | The k2 confirmed central profile found 1,312 NIFTY actions on 196 dates, versus 79 ACTIVE actions on 64. The PRIMARY book funded on 54 / 22 dates and made −₹2,995.85 / −₹5,225.99. Five common tranches made ₹2,353.34 / ₹1,736.33. Exclusive fills lost ₹5,349.19 / ₹6,962.32. More triggers failed to translate into better paid entries. |
| EN438 | 4 primary fixed-contract residual cases, 2 time scales, separate ITM and joint ATM paths. Action economics failed. | The smallest ordinary loss was −₹648.05 on SENSEX 30-minute single (adverse +₹438.55). None was positive across both fills. NIFTY pair losses ranged from ₹34,798 to ₹82,400 across the two horizons and fills. There is no sequential pair-wallet P&L. Time-only and inverted residual experiments and matched old pair outcomes are in the replay. |
| EN439 | 6 primary chronological value models. Economic gate closed in all 222 tested primary windows. | NIFTY full-feature direct ridge had unadmitted test action outcomes of ₹6,019.75 / ₹1,513.59 before sequential admission. These overlap and include cash/no-fill outcomes. They supplied no funded result because prior sequential calibration failed. The SENSEX half-premium label control trained on the older target and funded on test dates as an exploratory comparison; it is outside the new primary label. |
| EN440 | Two deterministic friction route cases plus four learned route cells. Economic fail or support-gated. | Under B clocks the SENSEX friction route chose ITM2 eight times, identical to fixed ITM2. It made ₹2,301.42 / ₹2,493.83, with ordinary −₹113.63 after the top two dates. ACTIVE routing was negative on both indices under both fills. Learned routing had zero chronological windows with the required actual source calibration coverage. |
| EN441 | Six estimators/horizon cells. Held-state support and threshold test. | Four reachable windows per fill in NIFTY, zero in SENSEX. Some single-fill windows passed prior economics. None passed in the same fold under both fills. Across 32 NIFTY folds per fill, 28 lacked required reachable support. No owned-position overlay was funded. |
| EN442 | Six FIFO roll policies and keep/close/direct controls. Economic fail. | The strongest NIFTY ordinary roll, ITM1→OTM at one ATR, still made −₹2,887.16 / −₹4,578.81. Its starter sale confirmed 38 / 26 times, and only 25 / 15 replacements funded. Those are paid second orders, with separate sale and arrival clocks and quarantined profits. All six cells lost under both fills on both indices. |
| EN443 | Six original option information transfers plus strike-omission control. Economic gate closed. | The matched archive supplied 16,023 joined NIFTY action rows with both features. An independent route using the original reference formula matched the broad OI component. No earlier-date economic window admitted an entry. Missing valid SENSEX OI precludes its transfer test. |
| EN444 | Four supported chronological history/pooling policies. Economic gate closed in all 148 primary windows. | The longer/shared models could train on the dense panel. NIFTY shared last-120 had ₹7,368.86 / ₹3,372.68 in ungated, overlapping test action outcomes. Neither earlier-date sequential economics nor support for a funded policy improved enough to open the gate. |
| EN445 | Six registered wallet variants. One admitted source date, no competing B clocks. | EN437 was eligible on 2025-10-14 only. Across the funded PRIMARY variants it cost ₹394.64–₹2,327.85 ordinary and ₹456.34–₹1,440.47 adverse versus B-only FIFO. Neither NIFTY EN436 nor either SENSEX auxiliary opened. The ranker fell back to B because no trained head passed. No B displacement test was available on that one date. |

## Matched results

The exact B comparator reproduced complete baseline records for both indices
and both fills, alongside L. NIFTY exact B earned ₹36,885.32 / ₹41,108.13 and
SENSEX exact B −₹1,569.77 / −₹3,478.73. B with FIFO release in EN445 is independently
replayed and separately labelled. Its ordinary NIFTY PRIMARY book made ₹36,116.82
without the auxiliary. The moderate-move books and B use their own execution
conventions and should not be combined by summing standalone totals.

The NIFTY 6C episode-damage result illustrates why totals need matching. The 21
common tranches earned ₹4,081.07 ordinary and ₹1,427.69 adverse. Ordinary-exclusive
fills lost ₹2,009.74 while adverse-exclusive fills earned ₹3,487.78. The larger
adverse wallet total arose from a different paid population. For the central
SENSEX cell, adverse target sales gave back ₹43.92 on average relative to the
decision mark. Full daily rows, identical-entry counts and exit reasons are in the
indexed archive. [Read the family receipts](family-results).
