# Round 22 plan: EN226–EN240 (entry, contract, payoff and management families)

**Dev research only.**
- Source: the auditor's design `FAMILIES_EN226_EN240.md` and review `REVIEW22.md` (commit `b57a1c7f`).
- Parent study: round 21, frozen at `0e5ae036`, results at `fe8db9f3`.
- Nothing touches Production, runtime, normal F&O, the broker, Telegram, providers, recorder exports, forward registration or capital.

## Problem

Round 21 managed the same 37 funded NIFTY campaigns from many angles.

The parent issues no direction on 149 of 197 NIFTY expiries. All seven funded 2026 NIFTY campaigns lost.

This round asks four separate questions, each before the next:
1. Does a new observable price event exist?
2. Can an affordable option express it?
3. Is buying now better than waiting or holding cash?
4. Does later evidence justify holding, adding or selling?

## Scope

- 15 proposed families, 97 configurations plus controls.
- **85 money cells** in 13 families.
- **EN236 and EN237 (12 configurations) are NOT_TESTABLE.** They need recorded quote packets on scored sessions, and none exist (`packets21.json`).
- Cohorts:
  - NIFTY (197 sessions);
  - SENSEX (63);
  - BOTH: one chronological account, 260 sessions.

## Files and contracts

| File | Role |
|---|---|
| `round22.py` | Path setup. |
| `families22.py` | Registry and effective settings. |
| `signals22.py` | Causal signals and pickers. |
| `plans22.py` | Admission streams. |
| `models22.py` | Learned components. |
| `engine22.py` | Hooked copy of `engine21`; every new key OFF by default. |
| `run22.py` | Parity, calibration, freeze and score. |
| `phase22.py` | Counts only. |
| `evaluate22.py` | Screens. |
| `verify22.py` | Independent reconstruction and rule rechecks. |
| `test22.py` | Mechanics tests. |

The money contract is round 21's, unchanged:
- ₹30,000 opening cash;
- the day commitment is at most ₹10,000 and at most one third of spendable cash;
- legacy controller and 50% sweep;
- at most 2 campaigns and 6 buys a day;
- ordinary, adverse and catastrophe fills;
- delay arms: joint +1, sell +1, initial-only and add-only.

## Acceptance before the score

1. `parity22.json`: engine22 with every round-22 key OFF equals the archived round-21 records exactly:
   - 14 round-21 configurations × 3 cohorts;
   - the keys-off references;
   - EN187 against round 18;
   - a money-free check that the raw-signal generator plus the original picker reproduce data18's contract, limit and meta on every cached plan.
2. `test22.json`: mechanics tests pass. These are synthetic and real-tape tests covering:
   - causality, including truncation (no lookahead);
   - signal definitions, pickers and exit policies;
   - streams, addition sizing and model mechanics;
   - restart and cash identity.
3. `calibration22.json`: money-free calibration on the first 60 sessions of each index:
   - momentum control thresholds;
   - OI medians;
   - context weights at the parent's addition moments.
4. `phase0-22.json` / `PHASE0-22.md`: activation counts with no money field. Labels are fixed before scoring.
5. `freeze22.json` committed before the single score.

## After the score

- `verify22.py`: every unique ledger rebuilt (fees, marks, wallets), round-21 and round-22 rule rechecks using separately written signal code, fresh-process reruns, and screens re-derived.
- `report22.py`: anatomy (where each cell won and lost), 2026 shown separately, and a year-by-year view.

## Rollout and rollback

- **Rollout:** none. At most two distinct mechanisms may become development leads for a separately frozen prospective study.
- **Rollback:** delete this folder. No earlier study, receipt or operational book is touched.

## Second stage: the owner's five slots (EN241–EN245)

The owner granted five more family slots, to be designed **after** this score from what it teaches. They will be:
- registered in their own folder;
- frozen before their own single score;
- reported as development evidence on exposed history.

They do not change anything registered here.
