# EN299–EN313: the audit agent's fifteen families, implemented (Dev only)

**Read first.**
1. [IMPL29.md](IMPL29.md): every clarification and deviation fixed before money, plus the pre-freeze exposure disclosure.
2. The proposal: [FAMILIES29](../2026-11-24-expiry-en299-proposal/FAMILIES29.md), [PROTOCOL29](../2026-11-24-expiry-en299-proposal/PROTOCOL29.md) and [FINDINGS29](../2026-11-24-expiry-en299-proposal/FINDINGS29.md) (`629a6d4b`).
3. After the score: LESSONS29.md, VERIFICATION29.md, RESULTS29.md, YEAR29.md, ANATOMY29.md and STAGES29.md.

**Scope.**
- 95 primary cells (the proposal's IDs), named controls and 15 archived references.
- Cohorts: 197 NIFTY and 63 SENSEX minute expiry afternoons, plus the chronological BOTH account for EN299/EN300.
- All of it is exposed history; nothing here is a holdout or a qualification.

**Pre-money receipts.**

| Receipt | What it holds |
|---|---|
| `parity29.json` | 36 archived reference ledgers reproduced byte for byte through engine29; 26 identity checks money-exact |
| `test29.json` | Mechanics tests (below) |
| `calibration29.json` | Counts-only activity rates for the random controls |
| `phase0-29.json` | Counts only, asserted free of money |
| `freeze29.json` | The executable freeze |

The tests cover:
- engine29 with no round-29 key equals engine27 on complete records;
- no lookahead under future-tape perturbation, for every family;
- restart equality at every state transition;
- concurrency (at most two live campaigns, one per stream) and depth consumed once per bar and contract;
- the cumulative quota and the single shared account;
- the retained-signal TTL and frozen limit;
- scout cap, lease and promotion;
- EN87's open-interest series reproduced exactly on every day;
- the bank, hold and satellite rules, and the sunk-cost diagnostic;
- the planned-size gate at one lot matching the archived gate;
- the send check, structurally inert at zero delay;
- V2 sizing;
- controller identity at α = 1 and floor monotonicity;
- a gap through the stop, missing bids and exit priority.

**Commands.** Run with `C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B` in this folder:

```text
make_engine29.py        # regenerates engine29.py from frozen engine27.py (provenance)
run29.py parity
test29.py --receipt
run29.py calibrate
run29.py counts
run29.py prepare        # then commit the freeze
run29.py score          # once
verify29.py
stress29.py
evaluate29.py
report29.py
```

**Result.** Scored once from freeze 29b (`ffb598a5`, 345 ledgers) and verified. No reliable successor. The best rows add ₹1–2k to L from a handful of campaigns. The key finding: the cost-gate + paid-add combination keeps its 2026 gain in the continuous account only under the protected cash floor; the legacy brake halts it on 2 Mar 2026. See LESSONS29.md.

**Status.** Research files only. No Production, runtime, normal F&O, configuration, broker, provider or recorder action. Nothing is pushed or deployed. Ledgers live in `_local/score29` (hash-indexed, not committed).
