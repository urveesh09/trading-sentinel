# Round 21 registration: exactly what is scored

**Parent P21 = EN202:0001:**
- LEASE admissions, initial cap 2,500;
- gain-only additions at 0.25R, then 0.5R, of immutable original-core fee-inclusive net;
- at most two adds of up to 2,500 each, same contract;
- shared 10,000 day ceiling, capped at one third of spendable cash;
- 50% sweep and legacy drawdown steps.

Every round-21 key defaults OFF.

**References:**
- P21;
- NO_ADD (P21 without adds);
- LEAD18 (EN187:0012, the round-18 staged lead);
- NATIVE (EN186:0001, native E03.2 with one lot and a 2,500 day ceiling, on the round-18 cash contract);
- UPFRONT (7,500 initial, no adds), a published capital contrast and not a gate.

**Cohorts:**
- NIFTY (197 expiries, 2023–Oct 2026) and SENSEX (63, Jul 2025–Oct 2026) are primary;
- SENSEX_TRANSPORT (24) is secondary;
- BOTH (260) is one chronological account across both indices (EN222, descriptive).

**Each record holds:**
- independent ordinary, adverse and catastrophe sessions;
- continuous ordinary and adverse wallets;
- adverse delay arms: joint +1, initial-only +1, add-only +1, sell +1.

## Families

| Family | Cells | Mechanism (key) | Comparator | Controls |
|---|---:|---|---|---|
| EN211 quote-timestamp execution | 0 | **UNAVAILABLE**: `packets21.json`. Packets exist for 2026-11-16 and 2026-11-17 only (one NIFTY expiry, no SENSEX expiry); neither date is in the minute book, which ends 2026-10-27 | — | — |
| EN212 earlier arm × added contract | 6 | first arm {0.125, 0.25, 0.5}R × {SAME, ATM}, gain-only | SAME cells vs NO_ADD; ATM vs same-arm SAME | NO_ADD, LEAD18 |
| EN213 rescue of a rejected initial order | 6 | window {1, 2} bars × fresh chase {4, 8, 12}% (`rescue21`) | ABANDON (= P21) | ABANDON, KEEP_LIMIT (original limit) |
| EN214 add stop on a broken thesis | 8 | tranche loss {10, 25}% of its reserve × {FUTURES, JOINT} × reads {1, 2} (`thesis21`) | NO_STOP (= P21) | NO_STOP, PREMIUM_ONLY (round-20 tranche stop), WHOLE (exit campaign) |
| EN215 EARLY banking with a runner | 8 | net arm {0.25, 0.5}R × bank {1/3, 1/2} × confirmations {1, 2} (`bank21`), no adds | UNCHANGED (= NO_ADD) | UNCHANGED, BANK_ALL, KEEP_ALL |
| EN216 tranches' own horizon | 4 | extra {3, 6} min × proof {NET, JOINT} (`tail21`) | WITH_CORE (= P21) | WITH_CORE, UNCONDITIONAL, NO_ADD |
| EN217 unit of add permission | 9 | NET_R {0.125, 0.25, 0.5}; PREMIUM {15, 30, 45}%; FUTURES {0.5, 1, 1.5} noise (`unit21`) | NO_ADD | NO_ADD, P21 |
| EN218 protected cash floor | 6 | F0 {24,000, 26,000} × ratchet {0, 25, 50}% (`risk21`) | LEGACY (= P21) | LEGACY, HEADROOM_MATCHED (A = 30,000 − F0, use 1) |
| EN219 quote-event entries | 0 | **UNAVAILABLE** (same census as EN211) | — | — |
| EN220 fixed interaction | 8 | arm {0.25, 0.5} × {SAME, ATM} × {LEGACY, PROTECTED 24,000/25%} | NO_ADD under the same controller | NO_ADD; single-component-off cells |
| EN221 earned floor (mine) | 4 | arm {0.15, 0.25}R × floor {0, 0.10}R of campaign net (`floor21`) | NO_FLOOR (= P21) | NO_FLOOR |
| EN222 one account (mine) | — | BOTH cohort for every configuration (descriptive capital path) | — | — |
| EN223 initial limit tolerance (mine) | 3 | initial chase {12, 16, 25}% of decision ask, sized at that limit (`chase21`) | BASE_LIMIT (= P21) | BASE_LIMIT |
| EN224 EARLY target (mine) | 3 | EARLY premium target {+75, +150, +200}% versus the parent's +100% (`target21`) | BASE_TARGET (= P21) | BASE_TARGET |
| EN225 2026 regime (mine) | — | market census by index and year (`regime21.py`), descriptive | — | — |

The grid has 65 cells and 202 configurations (86 distinct effective settings).

## Exact rules (all causal: decisions on completed bars, fills at a later executable open)

**EN213 rescue.**
- Trigger: one rescue per rejected initial order. The decision may fall at the rejection bar or, with a 2-bar window, at the next bar.
- It ends at once on any of:
  - a missing contract quote;
  - leaving the parent's entry window;
  - six submissions used;
  - an index or futures reversal against the signal since the original decision bar;
  - the window ending without confirmation.
- Confirmation: the last completed minute moved in the signal direction on both the index and futures. A pause may wait inside the window.
- Price and size: the limit is the fresh ask × (1 + chase); KEEP_LIMIT uses the original limit. Size uses the initial cap at the new limit.
- Accounting: it consumes a submission and the same campaign slot. Its fill pays the same initial delay arm. R and the clock start at the actual fill.

**EN214 thesis stop.**
- Reference, frozen at the add's decision bar: futures and index levels, plus the RMS of the 20 completed one-minute changes before it. Without full history the tranche can never be stopped.
- Trigger, for k consecutive minutes:
  - the tranche's own fee-inclusive net is at or below −x of its reserve;
  - AND the signed futures move from the reference is at or below −1 noise unit;
  - JOINT: AND the index likewise.
- Action: sell only that tranche. A parent exit widens the sale to everything. No re-buy.

**EN215 banking (NIFTY EARLY sleeve only).**
- The parent's native exits keep precedence.
- At the first bar where fee-inclusive campaign net reaches the arm, test the central three-minute JOINT proof: futures move of at least sigma, and own net up versus three minutes earlier.
- Failure banks everything. With confirmations = 2, both consecutive reads must pass.
- After confirmation, SPLIT sells min(lots − 1, ⌈lots × fraction⌉); a one-lot position banks everything.
- After the actual partial fill, the runner holds on the central 3/8 JOINT lease. Its floor is min(0.25R, 0.5 × net at banking), with a 40-minute cap; native safety and hard flat apply.
- KEEP_ALL starts the same lease without selling. BANK_ALL sells everything at the arm.

**EN216 tail.**
- Trigger: the core's native exit is TARGET or TIME.
- Each open add tranche is retained only if its own fee-inclusive net is positive and higher than three completed minutes earlier. JOINT also needs three-minute index and futures progress; UNCONDITIONAL retains every tranche.
- The core and the unretained tranches sell now.
- A retained tranche is sold on the first of: the deadline (exit decision + extra minutes), a failed proof, its own native safety, or hard flat.
- No purchase follows.

**EN217 units.**
- Every unit requires a positive original-core fee-inclusive net. Stage k requires k × the level.
- PREMIUM: anchor bid over entry − 1 ≥ k × level.
- FUTURES: the signed move from the core fill bar's futures open ≥ k × level × noise, where noise is the 20-change RMS at the core decision bar. Missing noise means no adds.

**EN218 PROTECTED controller.**
- At each day boundary: C = spendable cash after the sweep; Cpeak = the highest C so far.
- F = max(F, F0 + ratchet × max(0, Cpeak − 30,000)).
- D = min(10,000, C/3, C − F).
- No legacy steps, resets or refills apply.

**EN221 earned floor.**
- On fresh bids, campaign net ≥ arm × R arms the floor. A later net below floor × R exits everything.

**EN223 chase.** The initial limit is down(decision ask × (1 + chase)), and size is fit at that limit. It can only lower lots.

**EN224 target.** It replaces the EARLY rule's target multiple; LATE and SENSEX are untouched.

## Frozen screens and nomination

These are in `evaluate21.py`:
- support:
  - 10 management states on 10 sessions over 2 years;
  - EN218: 20 campaigns over 2 years;
  - EN213: measured on the initial-only delay arm;
- positive wallets;
- no budget-zero halt;
- economic activity: the wallet keeps at least 90% of the independent campaigns;
- resolved inventory;
- paired, wallet and drawdown comparisons;
- the last 40 sessions;
- **2026 paired ≥ 0**;
- joint delay;
- catastrophe fills;
- full book and paired results without the best two days;
- neighbours;
- the family checks listed in the module.

Cells equal to P21, LEAD18 or NO_ADD are REFERENCE_ALIAS and are never nominated. At most two unique-path nominees are allowed. A pass is development only: all history is exposed.
