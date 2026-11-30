# EN636–EN641 tester plan slice (Dev, 2026-11-30)

Governing: [PROPOSAL.md](../2026-11-30-expiry-en636-plan/PROPOSAL.md) (SHA256 checked against
`packet.json`), then [AMENDMENT.md](../2026-11-30-expiry-en636-plan/AMENDMENT.md). Not independently
reviewed (owner's choice). Run 1 of 4: **NIFTY only**. No D1, O1 or R1 sentence was given.

## Problem

Between 15:00 and 15:30 an expiring NIFTY option's price follows the live index, but its payoff is
fixed by the settlement value, an average over that half-hour. Do options trade below that
settlement-implied value by more than costs (EN638)? What does random last-half-hour buying give
(EN636, the luck control)? Can the settlement value be estimated well enough to ask (EN637, a gate)?

## Files and contracts

| File | Job |
|---|---|
| `expiry_replay/` (engine commit `engine: late calendar and cash settlement`) | opt-in cash settlement, late calendar, exercise costs, one position, audit |
| `common636.py` | paths, the 83-date roster re-checked against the seals, mark ticks |
| `verify636.py` / `.json` | stamp, daily-close and deep-in-the-money checks (A1) |
| `est636.py` | EN637 estimator, fair value (Bachelier), fit and gate; pure functions |
| `build636.py` | one sealed snapshot and manifest per kept date (settlement value, dated tariff and lot) |
| `policy638.py`, `study638.json` | EN638 entry rule as a bar policy; arms: marks 1×/2×/4×, prompt lane, ₹75/₹300 |
| `tickets636.py` | every fillable ticket per date through the engine; EN636 draws; EN638 control (a) |
| `check636.py` | separate rebuild from raw rows, no engine |
| `freeze636.json` | rules, thresholds, seeds, roster, hashes, committed before any score |

Money: ₹30,000 own cash, shared ₹10,000 loss allowance (full premium and fees reserved), one lot,
buying only, no ₹1,250/₹2,500 ticket, TRADE_BAR_PROXY lane only. Sealed dates stay closed
(`protection.py`); only the planner's exposed roster is read.

## Acceptance checks

1. Engine: old tests and parity unchanged; new tests; default books byte-identical (done, in the
   engine commit message and CHECKPOINT).
2. Data: stamps and settlement value verified; failing dates listed and dropped (A1).
3. EN637: fit on the 16 kept 2024 dates only; the gate is scored on 2025–26 once.
4. Freeze: EN636, EN637, EN638, EN639 rules, thresholds, seeds, roster, input and code hashes are in
   one commit before any evaluation-date figure.
5. Scoring: EN637 gate; EN638 only if it passes; EN636 always. A separate rebuild from raw rows for
   each scored family agrees with the engine on every trade (paisa) and every table figure.
6. One results commit per scored family, docs verified right after each commit.

## Rollout and rollback

Dev only, local commits on `codex/production-correction-hedge-p0`: not pushed, not deployed, no
runtime, setting, migration or Production change. Rollback = `git revert` of the family commits;
the engine extension is opt-in and nothing else imports it.

## Remaining after run 1

Run 2 (needs R1): EN639 scored on EN638's trades, EN640, EN641 registration **before 2026-12-08**.
Run 3 (needs D1, optionally O1): SENSEX EN637, EN638, EN636. Run 4: SENSEX EN639, EN640 and the
report. Validator: not run in run 1 (owner's instruction); run it before anything is called validated.
