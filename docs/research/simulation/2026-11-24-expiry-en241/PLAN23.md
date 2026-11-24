# Round 23 plan: EN241–EN245 (the owner's five learning slots)

**Dev research only.** These are the five extra family slots the owner granted, to be used after testing EN226–EN240.

## Where this comes from

They were designed **after** the round-22 score (freeze `f3b7d17a`), from its results, on the same 2023–2026 history.

**Repeated searches on one history cannot supply independent confirmation.** These results are development evidence only. A cell passing every screen would at most be a hypothesis for a separately frozen forward test.

## What round 22 taught

**Bad parts, removed:**
- **Raw impulse and breakout chasing loses.** Central CUSUM: −₹43,016 on 318 NIFTY campaigns. The opposite side on the same bars loses less (−₹15,473): one-minute impulses fade at expiry. Neither side clears costs.
- **Learned payoff and hold models add nothing.** The payoff models mostly abstain. The hold model behaves like its unconditional mean.
- **New contract pickers and context-weighted add sizes do not help.**
  - Nearest-ATM, cost and response rankings are all below the original picker.
  - Context-sized adds are ₹111–9,263 below flat adds.
- **An unfiltered second stream displaces the parent's winners.** EN238 costs ₹35,000–102,000 on NIFTY.

**Good parts, kept:**
- **Impulses taken only during a confirmed, persistent trend** made +₹14,196 on 67 NIFTY campaigns. This is the trend component of EN239:0008 (ER_10 > 0.65, two confirmations): 2023 +3,260, 2024 +5,513, 2025 +5,607, 2026 −184.
- **The parent's own LATE-sleeve lease runner** is where its money is. On the same entries:
  - NO_ADD (parent exits): +₹49,643;
  - the fixed EARLY template: +₹14,445.
- **Larger size scales the parent's winners.** Cap 5,000 makes +₹99,173 on independent sessions. However, the legacy permanent ₹4,000-drawdown halt stopped its continuous book on 18 Jan 2024, before the 28 Mar 2024 winner.

## Families (30 cells)

| Family | Question | Grid |
|---|---|---|
| EN241 | Does the trend gate keep working on its own, and does a lease runner improve it? | b {0.50, 0.55, 0.60} × exit {EARLY template, LATE lease} |
| EN242 | Does the parent's edge scale in a continuous account if the permanent halt is replaced by a cash floor? | cap {3,750, 5,000} × controller {LEGACY, PROTECTED 24,000, PROTECTED 22,000} |
| EN243 | Can the trend stream add campaigns without stealing the parent's slot? | b {0.50, 0.55, 0.60} × reservation {first arrival, parent slot until 14:30 + 2,500} |
| EN244 | Does fading an impulse in choppy (low-efficiency) states pay? | ER_10 max {0.25, 0.35, 0.45} × exit {EARLY template, 6-minute horizon} |
| EN245 | Do the good parts work together? | size {2,500 legacy, 3,750 protected} × trend stream {none, EARLY, LEASE} |

## Contract, acceptance and rollback

- **Contract:** unchanged from round 22. engine22 runs with an explicit plan map; delay arms and wallets as before.
- **Acceptance before the score:**
  - `parity23.json`: the references and an EN239:0008 replicate equal the archived round-22 records;
  - `test23.json`;
  - `phase0-23.json`: counts only;
  - `freeze23.json`, committed.
- **After the score:**
  - `verify23.py`: full reconstruction, independent trend-state recheck, fresh reruns;
  - `report23` tables, with 2026 shown separately.
- **Rollback:** delete this folder. Nothing operational is touched, and nothing is pushed or deployed.
