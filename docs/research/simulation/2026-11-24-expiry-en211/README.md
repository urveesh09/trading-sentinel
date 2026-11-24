# EN211–EN225: execution, addition, banking and capital families — complete

**Status.**
- Scope: the other agent's ten families (EN211–EN220) plus my five (EN221–EN225).
- Implemented, frozen at `0e5ae036`, scored once and verified.
- 65 money cells, 202 configurations, 4 cohorts.
- **Zero development nominees.** Nothing is qualified, activated, pushed or deployed. All history was already studied.

**Read first.**
- [LESSONS21.md](LESSONS21.md): the plain answer, the 2026 view, and every family's wins and losses.
- [ANATOMY21.md](ANATOMY21.md), with [ANATOMY21-days.md](ANATOMY21-days.md), [ANATOMY21-tables.md](ANATOMY21-tables.md) and [YEAR21.md](YEAR21.md).
- [PHASE0-21.md](PHASE0-21.md): counts-only activation before any money. No cell was inert this time.
- [VERIFICATION21.md](VERIFICATION21.md): parity, 42 tests, full reconstruction with rule rechecks, stress panel, archives.

**Headlines (NIFTY, modelled, after fees, adverse fills).**
- **Every-expiry profit is not achievable with this parent.** It trades on 18% of expiries. All 7 NIFTY 2026 campaigns lost (P21 −₹6,250 in 2026), and no rule makes 2026 positive. SENSEX 2026 was positive (+₹3,576).
- **Earlier gain-only adds remain the only consistent historical improvement**, and they make 2026 worse:
  - 0.125R: +₹9,997 over no adds;
  - futures 0.5-noise permission: +₹14,125.
- **ATM adds are mostly an affordability artefact.** 19 of 35 attempts could not buy one lot at the ₹2,500 cap.
- **The delay fragility is one runaway winner against an 8% limit.**
  - A 25% initial limit keeps it under delay (+₹24,835), but costs ₹14,859 at zero delay.
  - Rescuing missed orders recovers little (at most +₹2,036).
- **Cut winners:** banking (−₹6–9k), earned floors (−₹13–16k), tail horizons (−₹2.2k) and target changes (−₹7–8.5k).
- **Protected-cash floors** remove halts but raise drawdown.
- **One NIFTY+SENSEX account** smooths capital: the 0.25R ATM cell reaches ₹73,387 with no halt. It does not fix 2026.
- **2026 afternoons** have wider ranges and more ≥0.5% days, but not cleaner trends. The parent's 2026 signals were right 70% of the time at 12 minutes, yet lost on average.
- **EN211 / EN219 are UNAVAILABLE**: no recorded packets on scored sessions.

**Files.**
- Registration: `IMPL21.md`, `PLAN21.md`, `freeze21.json`.
- Code: `families21.py`, `risk21.py`, `engine21.py` (hooked copy of round-20 engine20), `run21.py`, `phase21.py`, `packets21.py`, `regime21.py`, `evaluate21.py`, `verify21.py`, `stress21.py`, `test21.py`.
- Post-score helpers: `report21.py`, `archive21.py`, `stage_docs21.py`.
- Results: `results21.json`, `summary21.json`, `attribution21.json`, `regime21.json`.
- Evidence:
  - `parity21.json`, `test21.json`, `phase0-21.json`, `packets21.json`;
  - `verification21.json`, `stress21.json`;
  - `archive21.json` (with `ledgers21.zip` and `stress21.zip`), `archive-probe21.json`.

Status file: [STATUS21.md](STATUS21.md).
