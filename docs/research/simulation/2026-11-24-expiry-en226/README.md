# EN226–EN240: entry, contract, payoff and management families (round 22)

**Status.**
- The auditor's 15 families (`../2026-11-24-expiry-en226-review/FAMILIES_EN226_EN240.md`) are implemented.
- Frozen at `f3b7d17a` and scored once (results at `90d527dd`).
- 85 money cells, 254 configurations, NIFTY / SENSEX / BOTH: 762 ledgers.
- **Zero development leads.** EN236 / EN237 are NOT_TESTABLE (no quote packets on scored sessions).
- Nothing is qualified, pushed or deployed. All history was already studied.

**Read first.**
- [LESSONS22.md](LESSONS22.md): the plain answer, every family's wins and losses, and the 2026 view.
- [Y2026-22.md](Y2026-22.md): every cell's 2026 net, campaigns and winners, by index and for the shared account.
- [ANATOMY22-tables.md](ANATOMY22-tables.md), [ANATOMY22-days.md](ANATOMY22-days.md), [YEAR22.md](YEAR22.md): per-cell tables, where each cell won and lost against its comparator, and year by year.
- [PHASE0-22.md](PHASE0-22.md): counts-only activation before any money.
- [VERIFICATION22.md](VERIFICATION22.md): parity, tests, calibration, reconstruction, reruns.
- [PLAN22.md](PLAN22.md), [IMPL22.md](IMPL22.md): plan and the declared implementation contract.

**Headlines (NIFTY, adverse, after fees).**
- **New entry signals lose.**
  - Impulse onset: −₹43k on 318 campaigns. The opposite side on the same bars loses less (−₹15k), so one-minute impulses fade at expiry.
  - Accepted breakouts: −₹12k to −₹62k.
  - Reversals: too rare to test.
  - Swings: −₹8.5k at best.
- **Contract re-ranking and nearest-ATM picks are worse than the original premium-band pick.**
- **Learned payoff models choose cash; the learned hold model equals its unconditional mean; context-sized adds subtract.**
- **The only positives:**
  - impulses gated by a persistent trend state: +₹14.2k on 67 campaigns, flat in 2026;
  - a larger parent cap (₹5,000: +₹99k independent), which scales the same winners and losers and is halted by the legacy controller before its winner.
- **2026:**
  - every parent-based NIFTY book loses (P21 −₹6,250, 0 of 7 winners);
  - the best new cells make +₹1–2.6k in 2026 but lose overall;
  - SENSEX 2026 is better (P21 +₹3,576).

**Files.**
- **Code:** `round22.py`, `families22.py`, `signals22.py`, `plans22.py`, `models22.py`, `engine22.py` (hooked copy of `engine21`), `run22.py`, `phase22.py`, `evaluate22.py`, `verify22.py`, `test22.py`.
- **Post-score helpers:** `report22.py`, `verify22b.py` (corrected hold recheck), `archive22.py`, `stage_docs22.py`.
- **Receipts:**
  - pre-score: `parity22.json`, `test22.json`, `calibration22.json`, `phase0-22.json`, `templates22.json`, `freeze22.json`;
  - post-score: `results22.json`, `ledger-index22.json`, `models22.json`, `summary22.json`, `attribution22.json`, `verification22.json`.
- **Ledgers:** 748 unique files, 443 MB. They are in `_local/score22`, hash-indexed in `ledger-index22.json`. They are not committed because of their size; fresh reruns reproduce them byte for byte.

The owner's five learning slots built from this round are in [`../2026-11-24-expiry-en241`](../2026-11-24-expiry-en241/README.md).
