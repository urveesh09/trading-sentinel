# EN201–EN210: what the ten addition and risk families taught

**Scope.**
- Scored once from freeze `edfa8cb6`; verification PASS.
- The frozen screens produced **zero development nominees**.
- All figures are modeled rupees after fees, on already-studied history (197 NIFTY and 63 SENSEX expiry sessions), with normalized lots and adverse minute-bar fills.
- **Independent** means a fresh ₹30,000 wallet each session. **Continuous** means one wallet across sessions, with the 50% profit sweep and the lifetime brakes.
- Nothing here is qualified, activated, pushed or deployed.

## The base, and why most of the grid could not act

Every family modifies the same book, EN187:0012: LEASE admissions, a ₹2,500 initial position, and adds at 0.5R core gain with breakout proof.

| NIFTY | Independent adverse | Continuous adverse | Marked DD | Continuous halt |
|---|---:|---:|---:|---|
| Base (staged adds) | 52,959 | 54,105 | 4,417 | 2 Jun 2026, 22 sessions missed |
| No adds | 49,643 | 49,861 | 4,575 | 8 Sep 2026 |
| All ₹7,500 upfront | 159,852 | **−4,468** | 4,579 | **18 Jan 2024**, 146 missed |

**Concentration.** 2024 is ₹47,609 of the base's ₹52,959; without its best two sessions only ₹9,990 remains.

**Latency fragility.** One minute of entry delay takes the base from ₹52,959 to ₹18,384. Catastrophe fills lose ₹7,609.

**Phase zero settled most of this round before any money was read** (PHASE0-20.md).
- In 197 NIFTY sessions there are 37 campaigns. Only 12 ever reach 0.5R of campaign profit, and only 2 reach 1R before the +100% target sells everything.
- Only 9–14 campaigns ever qualify for an addition.
- Rules that act on "a winner that has earned more" therefore have almost nothing to work on. They are the cost cushion, the separate tranche exit, the later cutoff, retry, the aggregate floor, and their combination.
- These rules are **not identified** on this parent. That is a finding about the parent, not proof that the ideas are wrong.

## Family by family: where it won, where it lost, by how much (NIFTY unless stated)

**EN202 — how much evidence before adding? The clearest lesson.**

| Arm | Gain only | + progress | + breakout |
|---|---:|---:|---:|
| 0.25R | **+9,048** (23 tranches, 14 campaigns) | +8,050 | +7,641 |
| 0.5R | +3,592 | +2,777 | +3,316 (the base) |
| 1.0R | +814 | +454 | +454 |

Add-tranche P&L against no adds, independent adverse sessions.

- **Earlier and simpler wins at every level.** Against gain-only adds at 0.25R, breakout confirmation:
  - saved ₹1,601 on the campaigns where gain-only lost;
  - cost ₹3,008 on its winners, mostly 2025-08-07 (−₹2,231).

  Net: −₹1,408 for breakout and −₹999 for progress confirmation.
- **EN202:0001 (0.25R, gain only):**
  - continuous wallet ₹59,109, which is +₹9,248 over no adds, with *lower* drawdown (4,175 against 4,575);
  - +₹4,802 without its best day, +₹1,836 without its best two;
  - by year +2,070 / +4,591 / +3,884 / **−1,496 (2026)**.
- **Best and worst sessions:**
  - best: 2024-06-27 +₹4,246, 2025-08-07 +₹2,965, 2023-06-22 +₹2,070;
  - worst: 2026-03-02 −₹1,496, 2024-01-11 −₹1,193, 2025-04-17 −₹859.
- SENSEX agrees in direction (+₹3,987), but on only 2 campaigns.
- **Why it fails the screens:**
  - its continuous wallet halts on 28 Apr 2026;
  - the latest 40 sessions are negative;
  - entry one minute later erases the benefit (₹17,119 against ₹17,195 without adds; two minutes: ₹14,426 against ₹14,552);
  - it does not beat the upfront control on independent money.
- The benefit survives ±1–2 tick fills (+₹6,875 to +₹9,698) and later exits (+₹9,940 at exit+2). Capacity limits of 1–10% never bind.

**EN201 — size against remaining loss headroom.** Continuous adverse wallet / marked DD / halt:

| Profile | Legacy brakes | Wider brakes (A ₹8,000) | Headroom A ₹4,000 at 25 / 50 / 100% | Headroom A ₹8,000 at 25 / 50 / 100% | Constant size, halt at A ₹8,000 (100%) |
|---|---|---|---|---|---|
| ₹7,500 upfront | −4,468 / 4,579 / Jan 2024 | 106,083 / 8,766 / Sep 2026 | 9,848 / 23,980 / 28,079, no halt | 25,415 / 51,292 / **62,899** (DD 7,421), no halt | 163,904 / 9,615 / Apr 2026 |
| Staged adds | 54,105 / 4,417 / Jun 2026 | 52,959 / 6,128 / no halt | 9,848 / 23,980 / **51,427** (DD 3,280), no halt | 25,415 / 50,112 / 52,959, no halt | 52,959 / 6,128 / no halt |

- **What it fixes.** Headroom sizing removes every halt: the upfront book goes from −₹4,468 to +₹62,899.
- **What it costs.** It shrinks size after drawdowns, which in 2024 was just before the large winners. So it earns less per rupee of drawdown than simply widening the brakes (WIDE ₹106,083 at DD 8,766) or sizing constantly (₹163,904 at DD 9,615, but halting in April 2026).
- **Staged adds.** Headroom buys "no halt" and a ₹1,137 lower drawdown for ₹2,678 of wallet (A ₹4,000 at 100%).
- **Affordability.** At an opening allowance of ₹1,000, 20 of 46 NIFTY signal minutes cannot buy one lot. Only 23 of 37 campaigns exist, and adds are impossible.
- **This is a risk choice, not prediction.**
- Frozen-screen caveat: the independent "paired" check penalizes any smaller opening allowance by construction, so every EN201 cell fails it. The wallet comparisons above are the informative part.

**EN206 — contract of the added tranche.**
- ATM adds at a ₹2,500 cap make +₹7,299 against no adds, which is +₹3,983 over same-contract adds. 8 of 10 changed sessions improve.
- **The cost:** drawdown +₹440, a halt on 28 Apr 2026, 2026 is −₹2,335 (2026-03-02), and status is CAPITAL_RISK_TRADEOFF.
- The original contract is usually out of the money by the time the add fires, so an ATM add buys more delta per rupee.
- One strike beyond ATM (+₹3,271 / +₹2,671) is no better than the same contract.
- A ₹5,000 cap does not beat ₹2,500 for ATM (+₹6,324). It does help the same contract (+₹5,456 against +₹3,316).

**EN205 — whole-lot quantities.**
- A one-lot core book makes ₹13,761 against ₹49,643. Initial size is pure scaling.
- On a one-lot core, adds pay: +₹2,382 with one-lot adds and +₹2,808 with ₹2,500 adds, and all 6 adds win.
- On the normal core, one-lot adds give +₹2,334 against +₹3,316 for the base.
- HALF_UP equals the base, and on a one-lot core it equals one-lot adds (⌈1/2⌉ = 1).
- Extra order charges did not outweigh the benefit, but smaller adds earned less. Nothing beat the base adds.

**EN204 — separate exit for a failed addition: harmful.**
- At a 10% loss after 1 minute, it cut 4 tranches. **Every one would have recovered** to a target or time exit: −₹3,516 in total (2023-06-22 −₹1,460, 2024-08-08 −₹947, 2024-02-22 −₹769, 2025-06-12 −₹341).
- At 25% and 40% it almost never fires.
- No loss was avoided: the dip after an add was noise.

**EN209 — aggregate profit floor: harmful where it acts.**
- Arming at 1R never acts.
- Keeping 75% of the peak cut one runner, 2024-06-27: −₹2,206 on NIFTY, and also −₹1,654 on the plain no-add parent.
- SENSEX: +₹616 over 2 campaigns.
- The parent's own +100% target, trail and lock already take profits before a floor matters.

**EN208 — recovering a missed addition.**
- At the parent's own 8% chase, no addition was ever rejected.
- A tighter 4% chase missed one add (2024-06-27, −₹454). Neither a hold nor a repriced retry recovered it.

**EN203 — post-add cost cushion: inert.**
- 0 changed campaigns in all 6 cells, on both indices.
- Spread and fees on an add are tiny next to the 0.5R gain that permits it. No armed net floor is ever close.

**EN207 — later additions: inert on NIFTY.**
- 0 changes in all 8 cells. NIFTY EARLY campaigns end through their 12-minute time exit long before 14:30. The 4- and 8-minute buffers can never bind before hard flat at 15:14.
- SENSEX: +₹399 (15:00) and +₹1,303 (15:05 and later), on 1–2 campaigns.

**EN210 — cooperation.**
- With legacy brakes, every combination equals the base exactly.
- With headroom (A ₹8,000, 50%), every combination equals the headroom-only cell: −₹2,684 independent, wallet −₹3,993, DD +₹875, but no halt (the base halts).
- The cost, tranche and floor components never act, so whether the parts cooperate **cannot be measured on this parent.**

## What to keep, what to drop, what to do next

1. **Keep as development leads:**
   - **earlier, gain-only additions** (0.25R, EN202:0001);
   - **nearer-to-money ATM additions** (EN206:0002).
   Both were found after scoring. Both fail frozen checks and depend on immediate entry fills. Neither is a nominee.
2. **Drop for this parent:** separate tranche stops, aggregate floors, post-add cost cushions, later add cutoffs and add retries. They either never act or cut winners. Their phase-zero labels show why.
3. **Risk policy is separate from prediction.** Headroom sizing makes every book survive but forfeits most of the upside. The halts come from brakes and size, not from the addition rule.
4. **The binding problem is entry timing and sparse winners, not add mechanics.** A one-minute entry delay removes about two thirds of the parent's profit and all of the addition benefit. Before any further sizing or addition work, measure real paper fill latency at the planned contracts.
5. **More evidence is needed:**
   - fresh expiries (forward), or the unseen NIFTY 2020–22 history (acquisition through the breeze skill is the owner's call);
   - more variations on these same 197 sessions cannot produce independent evidence.

Full tables: [ANATOMY20-tables.md](ANATOMY20-tables.md) (every cell, control and reference) and [COMPONENTS20.md](COMPONENTS20.md) (every cell against its comparator, with changed tickets, core and add deltas, and best and worst sessions). Machine-readable: `summary20.json`, `attribution20.json`, `results20.json`. Verification: [VERIFICATION20.md](VERIFICATION20.md).
