# Round 23 lessons: EN241–EN245, the owner's five learning slots

**Result:**
- Designed from the round-22 results, frozen at `09dce737` and scored once.
- 30 cells, 71 configurations, 213 ledgers.
- **Zero development leads.**

Because the designs used round-22 results on the same 2023–2026 history, every number here is development evidence, not confirmation.

NIFTY figures are modelled, after fees, adverse fills, independent sessions unless marked. "Wallet" is the continuous cumulative net.

## The plain answer

**Two of the five ideas did something real. Neither makes every expiry profitable, and neither fixes NIFTY 2026.**

| Book (NIFTY) | Net | Expiries traded (won) | 2026 net (traded / won) | Continuous wallet | Marked drawdown |
|---|---:|---|---:|---:|---:|
| P21, the reference | 58,691 | 35 (14) | −6,250 (7 / 0) | 59,109 | 4,175 |
| **EN243:0006** P21 + strict trend stream, parent slot reserved to 14:30 | 63,432 | **68 (30)** | **−2,902** (15 / 3) | 61,940 | 4,716 |
| **EN242:0006** P21 at ₹5,000 cap with a ₹22,000 cash floor | **105,834** | 35 (16) | −10,980 (7 / 0) | **105,202** | **12,108** |
| EN241:0006 trend-gated impulses alone, lease runner | 18,427 | 50 (17) | −1,343 (15 / 4) | 22,534 | 4,736 |

On the shared NIFTY+SENSEX account:

| Book | Wallet | Drawdown | 2026 |
|---|---:|---:|---:|
| P21 | 71,636 | 4,387 | −2,673 |
| EN243:0006 | 80,793 | 4,716 | **−839** |
| EN242:0006 | 136,415 | 9,362 | −5,119 |

## Family by family

**EN241 — trend-gated impulses on their own.**
- All six cells are positive (+₹1,061 to +₹18,427), unlike every round-22 entry family. They take far fewer trades (56–105 campaigns) than the ungated impulse (318, −₹43,016).
- The gain is concentrated:
  - every cell is negative without its best two days;
  - the lease-runner cells are mostly 28 Mar 2024 (+₹30,748 in EN241:0006);
  - the template-exit cells are more even. EN241:0003 makes 2023 +1.1k, 2024 +6.1k, 2025 +5.2k, 2026 −0.2k, on 73 campaigns.
- Against the parent's own entries under the same exit (+₹14,445), only the two lease-runner cells at gates 0.55 and 0.60 are ahead (+₹2.7k / +₹4.0k).
- **2026 surprise:** the *opposite* side of the strict trend impulses with the lease runner made +₹14.2k in 2026 (15 campaigns, 7 wins), while the trend side lost. 2026 trends reversed more often. That is one year and 15 trades, a lead to watch rather than a rule.

**EN242 — the parent at larger size, without the permanent halt.**
- Size scales the parent's winners:
  - ₹3,750 cap: +₹78k to +₹83k independent;
  - ₹5,000 cap: +₹103k to +₹109k independent;
  - P21: +₹58.7k.
- With the legacy controller the continuous book still halts early. The ₹5,000 legacy book halted from 18 Jan 2024, missing 28 Mar 2024, and ends at −₹543.
- A cash floor removes the halt:
  - ₹22,000 floor: ₹1,05,202 at ₹5,000, ₹81,984 at ₹3,750;
  - ₹24,000 floor (binds early and shrinks size): ₹57,016 at ₹5,000.
- **The price is drawdown and 2026:**
  - drawdown ₹9,407–12,108, against P21's ₹4,175;
  - 2026 is −₹7.8k to −₹11k, because the same seven 2026 trades are bought bigger.
- This is a capital-risk trade-off, not a better strategy.

**EN243 — parent plus the trend stream in one account.**
- At the looser gates (0.50 / 0.55) the stream still costs the parent money: −₹0.8k to −₹7.5k paired.
- At the strictest gate (0.60) it adds +₹4.5k to +₹4.7k. It also roughly doubles the expiries traded (35 → 68) and halves the NIFTY 2026 loss.
- It fails the screen on:
  - drawdown (₹4,716 vs ₹4,175);
  - neighbours (the 0.55 cells are negative);
  - the without-best-two-days test (−₹5.6k);
  - continuous-book retention.
- Reserving the parent's slot until 14:30 barely changes the result (+₹0.3k).

**EN244 — fading impulses in choppy states. Rejected.**
- NIFTY −₹17k to −₹31k. The continuation side at the same moments is no better.
- Choppy-state impulses lose in both directions after costs.

**EN245 — the combination.**
- The trend stream on top of the larger protected size does **not** cooperate:
  - drawdown jumps to ₹16.6k–19.3k;
  - the continuous wallet falls from ₹78,800 (size only) to ₹35,741 (EARLY stream) or ₹17,283 (LEASE stream).
- The PROTECTED floor shrinks later trades after the stream's losses, so the parent's winners are bought smaller.
- The component check fails: size alone is better than size plus stream.

## What we learned overall (rounds 20–23)

1. **The edge is the parent's own rare entries plus its runner exit.** Everything else either scales it (size, adds) or dilutes it (more trades).
2. **More trades does not mean more profitable expiries.**
   - New signals raise expiries traded from 35 to 100–190, but most win only 25–30% of campaigns after costs.
   - Only the strict trend gate keeps a positive book while adding trades.
3. **NIFTY 2026 losses are entries.**
   - All seven parent campaigns lose under every exit, size and controller tested.
   - The trend stream halves the 2026 loss but does not turn it positive.
   - SENSEX 2026 is positive for the parent and for most size and stream variants.
4. **The legacy permanent halt is binding for any larger or busier book.** Replacing it with a cash floor trades halts for drawdown. That is a capital decision for the owner, not a research result.

## Honest status

Nothing here is qualified or deployable.

The two useful leads can only be confirmed on **unseen** expiries (a forward paper run or new recorder data):
- the strict trend stream added to P21 (EN243:0006);
- a cash-floor controller in place of the permanent halt (EN242).
