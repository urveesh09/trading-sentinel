# Round 25 lessons: EN261–EN273 (the auditor's families)

**Scope.**
- Frozen at `5adecbf4`, scored once (`a7669595`).
- 388 configurations, 2,155 ledgers. All evidence is development on exposed history:
  - MINUTE: 197 NIFTY and 63 SENSEX expiry afternoons;
  - NATIVE: three one-second sessions (NIFTY 17 Nov, SENSEX 19 Nov, NIFTY 23 Nov 2026).
- Figures are rupees after fees under adverse fills, independent sessions, unless marked.
- "Paired" means cell minus its matched base, day by day.

## The plain answer

**One real lesson, and one important negative.**

1. **Don't chase entries on streams that buy into moves (EN266).** Capping the entry at about 2% over the decision ask:
   - **Trend lease stream (TL60, NIFTY):** +29,286 vs +18,427. Paired +10,858, bootstrap 95% +3,993 to +18,568, family-maximum sign-flip p = 0.0015. Drawdown 4,526 vs 4,736; 2026 +2,718 vs −1,343.
   - **Impulse stream B:** losses halve (−32k vs −65k), but it is still deeply negative.
   - **The parent (P21 entries without adds) loses −8,393 paired.** Its winners include chased fills.
   - So this is a rule for trend and impulse entries, not a universal rule.
2. **B, round 24's "best recent stream", is a loser on history.** Run as its index-only trend stream on completed minutes, it loses −65,358 on 197 NIFTY expiries (207 campaigns, 50 won) and makes +459 on SENSEX. Its +1,750 on three native days, mostly one SENSEX trade, was not representative.

Nothing else is significant. The exit refinements the auditor proposed around B's Nov 19 winner barely act at normal delays.

## Family by family

| Family | What it found |
|---|---|
| EN261 execution audit | On 17 Nov, the only day with recorded depth, B's single trade makes:<br>• +245 under the candle model;<br>• **+1,280** when exit triggers read quotes but fills stay on candles (HYBRID: the target fires at 13:11 instead of a trail at 13:15);<br>• **−537** when fills walk the recorded depth (QUOTE).<br>On QUOTE, the depth gave **better** prices on the first trade: bought 18.20 vs 18.45, sold 23.30 vs 23.00. But the real book also filled a second entry at 13:27 that the candle model had refused, and it lost −770. Held-window quote coverage was 100%. **Execution fidelity changes which trades happen, not just their prices.** One day: a mechanism, not a verdict |
| EN262 lock anchor | Inert at normal delays: 0–8 changed campaigns per cohort, and it never helps.<br>It rescues the delayed Nov 19 SENSEX winner natively (+1,870 under a +5 s entry delay). But on the parent's 197 NIFTY minute expiries the decision anchor costs −9,845 / −11,103 under one- or two-bar entry delays. **Rescuing that winner is not robust**; rejected as the proposal itself warned |
| EN263 soft-breach warning | Inert at normal delays; 0 changed campaigns on the three native days. Under a +5 s delay it keeps the SENSEX winner, like EN262. Not testable on minute data |
| EN264 thesis damage | Native: +133 to +195 over three days, mostly a smaller Nov 23 loss (−358 vs −511). The structure-only control cuts the SENSEX winner (−1,300).<br>Minute LOSS_ONLY analogue: cuts losers on B and the trend stream (B NIFTY −60,830 vs −65,358) but is not significant on any useful book |
| EN265 evidence-renewed lease | No cell significant: family-maximum p 0.30–0.65 on B and TL60; on the parent up to −22,398 |
| EN266 entry limit | **The one consistent effect**, above. All 9 TL60 NIFTY cells are positive (+1,972 to +10,858); 5 pass the full screen as DEVELOPMENT_LEADs. TL60 on SENSEX is negative (5–9 campaigns, too few) |
| EN267 futures evidence | Native only; at most +511 over three days. SENSEX futures are too thin on 1-second Breeze candles (3–5% of seconds), so every SENSEX event is UNAVAILABLE, exactly the Nov 19 case |
| EN268 retry semantics | Inert (−81 on all cells): B's native orders are almost never refused at normal delays |
| EN269 state fix inside EN243:0006 | Not significant: best +1,130 NIFTY, family p = 0.59; under 1-bar delay or lower participation it turns negative |
| EN270 composition | INELIGIBLE: its three fixed components change 0 native campaigns |
| EN271 cash floors | Not significant; hurts the parent (−6,124 NIFTY, −3.5k to −4.3k SENSEX) |
| EN272 common-premium exit | Helps only the losing B stream (+8k to +12.6k paired, still deeply negative). Hurts the parent (−21k to −43k) and the trend stream (−16k to −20k) |
| EN273 one paid add | Hurts NIFTY (B −10k to −11.6k, TL60 −3.4k to −4.7k); small SENSEX gains |

## 2026

**NIFTY.** All seven P21 parent trades in 2026 still lose under every rule here.
- The TL60 entry limit at 2% turns the trend stream's 2026 from −1,343 to +2,718 by skipping losing chased entries.
- B is −17,576 in 2026 on minute NIFTY.

**SENSEX.** P21 is +3,576 in 2026, unchanged by any family.

**Native (all 2026).** B makes +1,750 over the three days. No cell improves on it without the delayed-entry stress.

## Caveats

- Everything is exposed history; nothing here is a holdout.
- Sub-minute families have three sessions.
- The spread stress has no effect on minute tapes (the inherited minute fill model ignores it). Only the delay stresses bite there, and **every** book loses most of its profit under a one-bar entry delay (the known runaway-winner dependence).
- The verification needed two corrections to the frozen verifier (`verify25b.py`); no result changed.
