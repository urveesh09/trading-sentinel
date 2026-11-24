# Round 25 plan: EN261–EN273 (the auditor's proposal), Dev only

**Request (owner, 24 Nov 2026).** "Develop go on, and I give you five slots more in case you learn something while developing this go on and use them and try to get me something that will at least make our efforts worth it. Please learn from this and go and implement correctly."

So: implement and score the auditor's ten primary families and three conditional ones (`../2026-11-24-expiry-en261-proposal/FAMILIES_EN261_EN273.md`, commit `5a40c35f`). Then use five owner slots (EN274–EN278) in a separately frozen round 26, designed from what round 25 teaches.

**Scope.** Offline research in Dev only:
- no Production, runtime, normal F&O, configuration, broker, Telegram or provider change;
- no recorder export, no downloads;
- nothing pushed or deployed;
- other agents' unstaged edits are untouched.

## Problem

Round 24 found B = EN251:0002, an index-only trend stream with a 5 s source-age cap. It made +₹1,750.36 on three native-second expiries, mostly from one SENSEX trade whose result depended on a 5 s entry delay through the entry-anchored profit lock.

The proposal asks ten questions about that coupling, plus three conditional ones:
- execution fidelity;
- lock anchoring;
- soft-breach warnings;
- thesis damage;
- evidence-renewed leases;
- entry limits;
- futures evidence classes;
- order retries;
- the routing-state fix inside the strict EN243 portfolio;
- composition;
- cash floors, common-premium exits and one paid addition (the conditional three).

## Evidence available (and not)

| Cohort | Content | Status |
|---|---|---|
| NATIVE | NIFTY 2026-11-17, SENSEX 2026-11-19, NIFTY 2026-11-23: 1-second OHLCV of every listed strike, index and future (round 24's immutable SQLite, sha `e28375e0…`) | Exposed development. Three sessions cannot qualify anything |
| QUOTE | TR01 recorder depth for 2026-11-17 only (round 24's audited cache) | EN261 HYBRID/QUOTE arms on Nov 17 only; other days QUOTE_UNAVAILABLE |
| MINUTE | 197 NIFTY and 63 SENSEX expiry afternoons (2023–2026), all strikes, minute bars | Exposed development; the only cohort with statistical power |

Minute analogues are run where the predicate survives at minute resolution, on declared legacy entry streams:
- NO_ADD (P21 entries without additions);
- TREND_LEASE60 (EN241:0006);
- B_MINUTE (B's index-only trend stream evaluated on completed minutes, a labelled analogue rather than B itself).

EN269 is minute-exact on EN243:0006. Sub-minute rules (EN263, EN264's 5 s persistence, EN267, EN268, EN272 at 30 s) are NATIVE only. They are never interpolated into minute history.

## Contracts (fixed for every arm)

- **Money.** ₹30,000 start; at most ₹10,000 of daily risk capital and at most one third of cash; 50% sweep; legacy permanent halt at ₹4,000 in the primary arm; PROTECTED 22,000/0.25 as a matched diagnostic.
- **Orders.** At most 2 campaigns and 6 submissions; whole lots; reservations at the limit price plus fees.
- **Safety order.** Flat boundary, then hard initial premium and structure stops, then soft profit protection, then lease, then additions, then new entries.
- **Exit records.** Exit producers are recorded separately: INITIAL_PREMIUM, INITIAL_STRUCTURE, PEAK_RETENTION, ENTRY_LOCK and LEASE_FLOOR. Hard exits are never delayed.
- **Native clocks.** Round 24's native clock is unchanged: decisions at c+2, arrival ≥ decision+1 s, 5 s management polls. A soft-breach WARNING switches that campaign to 1 s polls. Confirmation needs elapsed time and a fresh observation; a missing or stale reading resets it.
- **Noise.**
  - Option σ is 1.4826 × MAD of 5 s premium changes over the preceding 300 s, with at least 40 valid pairs and a 0.05 floor.
  - Index σ60 is the inherited RMS of 20 completed one-minute changes.
  - Futures σW is the inherited 5 s RMS × √(W/5); that scaling is an assumption.
  - A missing noise estimate disables only that adaptive action.
- **Identity.** With every round-25 key OFF, engine25 must reproduce round-24 archived records exactly. Each family's "reproduces B" cell must equal B's money and tickets.

## Files

| File | Role |
|---|---|
| `round25.py` | Imports; previous round = `../2026-11-24-expiry-en246` |
| `families25.py` | Registry, cells, controls, bases, availability, settings |
| `exit25.py` | Producer-tracked ladder wrapper (EN262/263/264/271/272), lease renewal (EN265) |
| `entry25.py` | Entry limit (EN266), futures evidence classes (EN267), retry semantics (EN268), state stream (EN269), one paid add (EN273) |
| `quote25.py` | EN261 quote trigger and depth fill on Nov 17 |
| `engine25.py` | Generated from engine24 with inert hooks |
| `run25.py` | Parity, phase zero, freeze, single score |
| `test25.py` | Mechanics and causality tests |
| `verify25.py` | Independent reconstruction and rule rechecks |
| `stress25.py` | Fixed execution stress panel |
| `evaluate25.py`, `report25.py` | Screens, controls, attribution, anatomy, 2026 view |

## Acceptance before money

1. Parity:
   - all-off engine25 equals the archived round-24 records for B, EN251:0008, REF24 P21 / NO_ADD / TREND_LEASE60 / STREAM60 and EN246:0002 (native and minute, LEGACY and PROTECTED);
   - each family's identity cell equals B.
2. Tests pass:
   - producers;
   - warning persistence, reset and stale handling;
   - emergency guard;
   - boundary ratchet;
   - lease checkpoint;
   - limit formula;
   - evidence classes;
   - retry counters;
   - add safety;
   - no-lookahead by truncation on real tapes;
   - cash identity;
   - restart byte equality.
3. Phase zero is counts only, asserted free of money: activation, aliases, changed campaigns and the EN270 eligibility floor.
4. Freeze: commit sources, receipts and registry, then score once. A failed run is retained and any correction is versioned.

## After money

- Independent reconstruction (cash, fees, marks, wallets) and independent rule rechecks.
- Fresh-process reruns.
- Stress panel.
- Day-level paired bootstrap and a sign-flip family-max null on the minute cohorts.
- Anatomy, 2026 view and lessons.

Higher-return, higher-drawdown results are labelled RISK_TRADEOFF. Tests are not profitability, and nothing qualifies from exposed history.

## Rollout and rollback

Research files only, with no migration and no configuration impact. Rollback is deleting this folder. Shared docs get only this task's prefixed section.

## Remaining after round 25

Design, freeze and score round 26 (EN274–EN278), then report to the owner.
