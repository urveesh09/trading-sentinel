# EN279–EN293 — round27 implemented and scored, Dev only

Read [LESSONS27.md](LESSONS27.md), [RESULTS27.md](RESULTS27.md), [ANATOMY27.md](ANATOMY27.md),
[COMPONENTS27.md](COMPONENTS27.md), [YEAR27.md](YEAR27.md) and [NATIVE27.md](NATIVE27.md).
Machine receipts: freeze27.json, phase0-27.json, ledger-index27.json, verification27.json,
stress27.json, input-audit27.json, archive27.json. Ledgers and physical restore remain local.
For future quote-mechanics callers use `quote_execution27b.intent`: it also refuses an IOC
whose first fresh evidence arrives beyond the modeled two-second window. Its four new boundary
checks and27 repeated policy checks pass; no historical financial row used this helper.

**Important:** EN292's old488-ledger set contains an EARLY-profile experiment. Its proposed
LEASE-profile contract is corrected in the next round as LEASE_V2; do not call the old EN292
money the EN275/P21 combination. All affected cells, controls and the LEASE reference are rerun.
No old source or result is edited. There is no promoted successor or live capital change.

Reproduction uses `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`:

```text
python -B test27.py                # reviews mechanics without overwriting the archived receipt
python -B run27.py parity          # full archived reference reproduction
python -B run27.py counts          # refuses after freeze; existing receipt retained
python -B run27.py score           # refuses a second score; archive is the evidence
python -B verify27c.py             # corrected verifier; original frozen checker untouched
python -B report27.py
python -B native_report27.py
```

Freeze c35a893d. All historical dates exposed. Quote-only financial scopes unavailable; native
seconds are candles, not order books. Synthetic checks do not prove passive fills. No acquisition,
Production change, normal F&O change, push or deployment. See IMPLEMENTATION27.md for assumptions.
