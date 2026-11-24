# EN241–EN245: the owner's five learning slots (round 23)

**Status.**
- Designed from the round-22 results ([`../2026-11-24-expiry-en226/LESSONS22.md`](../2026-11-24-expiry-en226/LESSONS22.md)), frozen at `09dce737` and scored once.
- 30 cells, 71 configurations, NIFTY / SENSEX / BOTH: 213 ledgers.
- **Zero development leads.**
- This is development evidence on already-studied history. Nothing is qualified, pushed or deployed.

**Read first.**
- [LESSONS23.md](LESSONS23.md): the plain answer, each family, the 2026 view, and what rounds 20–23 add up to.
- [Y2026-23.md](Y2026-23.md), [YEAR23.md](YEAR23.md), [ANATOMY23-tables.md](ANATOMY23-tables.md), [ANATOMY23-days.md](ANATOMY23-days.md).
- [PLAN23.md](PLAN23.md), [IMPL23.md](IMPL23.md): why each family exists and the declared contract.
- [VERIFICATION23.md](VERIFICATION23.md).

**Families and what they found (NIFTY, adverse).**

| Family | Question | Finding |
|---|---|---|
| EN241 | Trend-gated impulses alone | All six cells positive (+₹1k to +₹18.4k), but each depends on its best two days; 2026 −₹5.9k to +₹1.0k |
| EN242 | Bigger parent size with a cash floor instead of the permanent halt | Wallet ₹1,05,202 vs P21 ₹59,109, at drawdown ₹12,108 vs ₹4,175; 2026 worse (−₹10,980). A capital trade-off |
| EN243 | Parent plus strict trend stream | +₹4.7k; expiries traded 35 → 68; NIFTY 2026 −₹2,902 vs −₹6,250; slightly higher drawdown |
| EN244 | Fade impulses in choppy states | Rejected (−₹17k to −₹31k) |
| EN245 | Combination | The stream does not cooperate with bigger protected size (drawdown ₹17–19k) |

**Files.**
- **Code:** `round23.py`, `plans23.py`, `families23.py`, `run23.py`, `evaluate23.py`, `verify23.py`, `test23.py`; post-score `report23.py`. It reuses the frozen round-22 engine.
- **Receipts:** `parity23.json` (15 archived round-22 records exact), `test23.json`, `phase0-23.json`, `late23.json`, `freeze23.json`, `results23.json`, `ledger-index23.json`, `summary23.json`, `attribution23.json`, `verification23.json`.
- **Ledgers:** in `_local/score23`, hash-indexed, not committed because of their size.
