# Round 23 implementation contract (declared before scoring)

## Shared mechanics

- **Engine and signals.** These are the frozen round-22 engine (`engine22.run`) and signals (`signals22`). `plans23.planmap` supplies the plan map. Every round-22 kind passes through unchanged (proved by the EN239:0008 replicate).
- **TREND stream.**
  - Entries are central EN227 CUSUM episodes (h 3, k 0.25), taken only on bars where the EN239 persistent state machine is in TREND.
  - TREND means ER_10 > b + 0.10 with same-signed 10-minute index and futures moves, two contiguous raw confirmations, and 3 minutes since the last transition.
  - The contract is chosen by the original picker at 2,500 on the decision bar.
- **Exits.**
  - **EARLY** is the round-22 fixed template.
  - **LEASE** is the parent's NIFTY LATE rule, bound from its own plans, with:
    - the admission window widened to 13:00–15:00;
    - `slots` set to 1, so the picker sizes exactly as under EARLY;
    - lease management (3/8 JOINT renewal, floors, 40-minute cap) as the parent applies it.
  - On SENSEX the template is already lease-managed, so LEASE equals EARLY there (aliases).
- **FADE stream.** Central EN227 episodes on bars with ER_10 ≤ cmax, buying the **opposite** option. The CONTINUATION control buys the episode side; RANDOM is a deterministic coin.

## Families

- **EN242 (scaled parent P21).** Initial cap 3,750 or 5,000; additions unchanged (add cap 2,500).
  - **LEGACY** is the permanent halt at ₹4,000 drawdown.
  - **PROTECTED F0** is the round-21 controller: allowance ≤ cash − max(F0, F0 + 0.25 × (peak cash − 30,000)), with no permanent halt.
- **EN243 / EN245 streams.**
  - P21 (priority, with its additions) and the TREND stream (no additions) share one wallet under the engine22 stream rules.
  - **SLOT1430:** before 14:30 the trend stream uses at most one campaign and leaves 2,500 of commitment.
  - In EN245 the 3,750 cap applies to both streams (one settings cap).
- **Comparators and family checks.**
  - **Comparators:** EN241 and EN244 compare against PARENT_FIXED (the parent's own entries under the same template); EN242, EN243 and EN245 compare against P21.
  - **Family checks (`evaluate23.py`):**
    - EN241: OPPOSITE / RANDOM / UNGATED;
    - EN242: PROTECTED continuous net beats LEGACY at the same cap, and beats its NO_ADD control;
    - EN243: reserved beats first arrival;
    - EN244: CONTINUATION / RANDOM;
    - EN245: every switched-on component adds paired and continuous value.
- **Support.** ENTRY (EN241, EN244): ≥30 campaigns over ≥20 sessions and ≥2 years. ALLOCATION (others): ≥20 changed sessions over ≥2 years.

## Screens and disclosure

The screens are round 22's verbatim (`evaluate22.flags`): paired, continuous, drawdown and worst decile, last 40, 2026, without the best 2, neighbours, active, resolved. At most two families are shortlisted.

**Disclosure.** The gate value (0.55) and the exits come from round-22 results on this history. The grid tests neighbours around them, but it cannot make the history unseen.
