# Round 20 phase zero: what can act on this parent (receipt `phase0-20.json`, script `phase20.py`)

**Method.**
- Adverse independent sessions only.
- Each cell is compared with its matched comparator by path identity.
- Only counts are kept: changed campaigns, days and years; activated states; mechanisms; entry-skip reasons; cutoff-blocked additions; cross-cell duplicate paths.
- No net, P&L, wallet or price figure was computed for reading, written or printed. The script asserts this on every key.

**Base book.**
- Campaigns: NIFTY 37 in 197 sessions; SENSEX 6 in 63.
- Added tranches: 9 on NIFTY, 1 on SENSEX.
- The base cutoff blocked one addition that gain and proof would otherwise have allowed (NIFTY, 15:00, binding 14:55).
- These numbers set the ceiling on what any addition-only family can change.

| Family | NIFTY changed campaigns (activated states) | Label | Why |
|---|---|---|---|
| EN201 headroom sizing | 35–37 at opening allowances ₹1,000–₹4,000; 7 (1) at ₹4,000 STAGED; 2 at A ₹8,000 / 100% INITIAL_ONLY; 0 at ₹8,000 STAGED | ACTIVE except 0010–0012 | At D ₹1,000 (A 4,000, 25%), 20 of 46 NIFTY signal minutes cannot buy one lot. 23 of 37 campaigns survive. The wallet-path effect needs money, so it is not measurable here |
| EN202 add evidence | 14 / 13 / 11 at 0.25R; 10 / 10 / 9 at 0.5R; 1 at 1.0R | 0.25R and 0.5R (GAIN, PROGRESS) ACTIVE; 1.0R ACTIVATION_LIMITED | A 1R core gain almost always coincides with the parent's +100% target, which sells everything first |
| EN203 cost cushion | **0** in all 6 | **NOT_IDENTIFIED** | No armed net floor is close enough: add friction (spread and fees) is small next to the 0.5R gain that permits the add |
| EN204 tranche exit | 4 / 2 / 1 at 10%; 0 at 25% and 40% | ACTIVATION_LIMITED / NOT_IDENTIFIED | Few added tranches fall that far before the campaign's own exit |
| EN205 whole lots | 6 (one-lot core); 9 (FIT core) | BELOW_SUPPORT_FLOOR | FIT/HALF_UP and FIT/FIT have the same path as the base: the base never adds more than ⌈n/2⌉ lots |
| EN206 add contract | 7–10 | ATM ACTIVE (10); others below the floor | — |
| EN207 later adds | **0** on NIFTY; 1–2 on SENSEX | **NOT_IDENTIFIED** | NIFTY EARLY campaigns close through their 12-minute time exit long before the 14:30 window end matters. The one blocked add is not executed even at 15:05. The remaining-time axis is dead (flat 15:14), as registered |
| EN208 missed-add recovery | 1 at 4% chase; 0 at 8% | ACTIVATION_LIMITED / NOT_IDENTIFIED | At 8% (the parent's chase) no addition was ever rejected; the 4% limit rejects one, which HOLD then retries |
| EN209 aggregate floor | 0–1 | NOT_IDENTIFIED / ACTIVATION_LIMITED | Only 2 NIFTY campaigns ever reach 1R of campaign net before the +100% target exit |
| EN210 interaction | 0 for every LEGACY cell; 7 (1–2 states) for HEADROOM cells | Components NOT_IDENTIFIED | Only the controller acts. The cost and floor components never bind, and the central tranche exit (25%, 2 minutes) never fires |

**Duplicate paths** (identical on all three cohorts): 11 groups. The largest is the base itself: 31 cells, including all 6 EN203 cells, the 25% and 40% EN204 cells, every LEGACY EN210 cell, EN207:0001/0002, EN209 at the 25% and 50% keeps, and EN208 at 8%.

**Sensitivity probe, counts only.** Would a lower aggregate-floor arm make EN209 identifiable?

| Arm | NIFTY campaigns armed | NIFTY campaigns changed |
|---|---:|---:|
| 0.5R | 12 | 2–7 |
| 0.75R | 7 | 1–4 |
| 1.0R | 2 | 0–1 |

Every level stays below the support floor, so **no revision was made.** The registered grid is scored as written.

**Decisions, fixed before any money is read.**
1. Labels in `phase0-20.json` are final. A NOT_IDENTIFIED or ACTIVATION_LIMITED cell's P&L cannot be used to claim that its mechanism works or fails.
2. No cell is added, removed or retuned.
3. The main lesson is already visible: **this parent rarely creates the state that these addition and protection rules act on.**
   - In 197 NIFTY sessions only 12 campaigns ever reach 0.5R of campaign profit.
   - Only 2 reach 1R before the +100% target sells them.
   - Only about 9–14 campaigns ever qualify for an addition.
