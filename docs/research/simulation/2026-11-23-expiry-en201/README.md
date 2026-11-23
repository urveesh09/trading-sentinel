# EN201–EN210: addition and risk families — complete

**Status.** The owner-authorized round of ten families is implemented, scored once and verified.
- Size: 79 proposed variations plus 2 pre-registered EN207:r1 geometry cells = 81 cells; 236 configurations with matched controls.
- **Zero development nominees.** Nothing is qualified, activated, pushed or deployed. All history was already studied.

**Read first.**
- [LESSONS20.md](LESSONS20.md): where each family won and lost, and what to keep or drop.
- [PHASE0-20.md](PHASE0-20.md): the outcome-blind activation check that showed, before any money was read, which mechanisms cannot act on this parent.

**Headlines (NIFTY, modeled, after fees, adverse fills).**
- **Adding earlier, on gain alone, is the best addition rule found.**
  - EN202:0001 (0.25R) makes +₹9,048 over no adds, against +₹3,316 for the round-18 lead.
  - Its continuous wallet is +₹9,248 higher, with lower drawdown.
  - Breakout or progress confirmation costs money at every arm.
  - It still fails: its wallet halts in Apr 2026, 2026 is negative, and one minute of entry delay erases it.
- **ATM additions** (EN206:0002) make +₹7,299, but with a higher drawdown: CAPITAL_RISK_TRADEOFF.
- **Headroom sizing** (EN201) removes every continuous-wallet halt: the upfront book goes from −₹4,468 to +₹62,899. It shrinks size before the big winners, though, so wider brakes or constant size earn more per rupee of drawdown.
- **Separate tranche stops** (−₹3,516) and **aggregate floors** (−₹2,206) cut winners.
- **The cost cushion, later cutoffs, retries and the EN210 components never act**, because the parent rarely creates a large earned profit:
  - 12 of 37 campaigns ever reach 0.5R;
  - 2 reach 1R before the +100% target.

**Files.**
- Registration: [IMPL20.md](IMPL20.md), [PLAN20.md](PLAN20.md), `freeze20.json` (commit `edfa8cb6`).
- Code: `families20.py`, `risk20.py`, `engine20.py` (hooked copy of the corrected engine18), `run20.py`, `phase20.py`, `evaluate20.py`, `verify20.py`, `stress20.py`, `test20.py`.
- Post-score helpers: `report20.py`, `archive20.py`, `stage_docs20.py`.
- Results: `results20.json` (screens), `summary20.json`, `attribution20.json`, [ANATOMY20.md](ANATOMY20.md), [ANATOMY20-tables.md](ANATOMY20-tables.md), [COMPONENTS20.md](COMPONENTS20.md).
- Evidence: `parity20.json`, `test20.json`, `phase0-20.json`, `verification20.json`, `stress20.json`, `archive20.json` (with `ledgers20.zip` and `stress20.zip`), `archive-probe20.json`. See [VERIFICATION20.md](VERIFICATION20.md).

Status file: [STATUS20.md](STATUS20.md).
