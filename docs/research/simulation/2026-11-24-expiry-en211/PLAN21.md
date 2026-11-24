# Round 21 plan: EN211–EN225

## Problem

The owner authorized the other agent's ten proposed families, EN211–EN220 (69 variations), plus five slots of my own, EN221–EN225. The parent is EN202:0001, the round-20 lead: early gain-only additions.

The owner's goal is an expiry book that profits on almost every expiry, with 2026 shown separately.

**Before this round, the exposed anatomy shows the obstacle** (NIFTY, no additions, adverse fills):
- the parent trades only 37 of 197 expiries;
- all 7 of its 2026 campaigns lost;
- one trade (28 Mar 2024, +₹36,641) carries most of the history;
- under a one-bar entry delay, that trade and the 27 Jun 2024 winner disappear, because the price ran past the 8% limit before the delayed fill.

## Files and contracts

The folder is `docs/research/simulation/2026-11-24-expiry-en211/`.

- **`engine21.py`** is a hooked copy of round-20 `engine20.py`. Every new key is OFF by default.
- **`families21.py`** holds the registry and effective settings.
- **`risk21.py`** adds the PROTECTED controller.
- **`run21.py`** adds the contract: the round-20 score plus initial-only and add-only delay arms, the PROTECTED day-boundary state and the BOTH cohort.
- **Screens and verification:** `evaluate21.py` (frozen screens), `verify21.py` (reconstruction plus rule rechecks), `stress21.py`.
- **Pre-score receipts:** `phase21.py` (counts-only phase zero), `packets21.py` (packet census), `regime21.py` (EN225 market census), `test21.py` (mechanics).
- **Untouched:** earlier studies, Production, runtime, configuration, broker and data downloads.

## Acceptance before money

1. `test21.py` passes.
2. Parity is exact:
   - round-20 configurations on engine21 equal the archived round-20 ledgers;
   - P21 and its new-keys-off aliases equal the archived EN202:0001, REF20:BASE, NO_ADD and UPFRONT records;
   - native E03.2 equals the archived round-18 EN186:0001 record;
   - the split-delay arms equal the other agent's independently wrapped delay records.
3. Phase zero (counts only, asserted money-free) labels every cell and records duplicates and affordability.
4. The packet census decides EN211 and EN219.
5. Source, registry, effective settings, data bindings and receipts are frozen in Git (`freeze21.json`) before the single score.

## Acceptance after the score

- **Verification:** every unique ledger file is rebuilt (paise cash, fees, marks, wallets including the PROTECTED floor), every round-21 rule is rechecked from the tape, and the registered sample is rerun fresh.
- **Stress panel:** passes.
- **Archives:** restore with exact hashes.
- **Anatomy:** where each cell won and lost, and by how much, including 2026 and the BOTH account.

## Rollout and rollback

This round is research only. Rollback is a Git revert of the folder, and no runtime migration exists. Nothing is promoted: a development pass would only nominate a hypothesis for a separately registered fresh-evidence study.
