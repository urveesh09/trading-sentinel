# Amendment A1: SENSEX direction before any S1 pricing

Planner decision after EN575 was SIGN_ONLY: **continue, with one family next.**
Run EN582's SENSEX direction stage alone. Price no S1 order unless it passes the
frozen four-part rule under both tie readings. The sealed NIFTY cohort stays
unopened.

Read in this order:

1. [REVIEW_RESOLUTION.md](REVIEW_RESOLUTION.md): final verdicts, conditions B1
   and B2, tester sequencing.
2. [AMENDMENT-A1-R2.md](AMENDMENT-A1-R2.md): the governing amendment to
   [PROPOSAL-R2.md](../2026-11-28-expiry-en574-plan/PROPOSAL-R2.md).
3. [ISSUES_A1.md](ISSUES_A1.md), [CLAUDE_REVIEW_R1.md](CLAUDE_REVIEW_R1.md) and
   [CLAUDE_REVIEW_R2.md](CLAUDE_REVIEW_R2.md).

`AMENDMENT-A1.md` is the reviewed first version and is kept unchanged.

## Planning arithmetic

Run from this folder with
`C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`; each script needs a
new output file.

| Script | Output | Reads |
|---|---|---|
| `gate_power.py` | `gate-power.json` (first version; t cutoff) | Day-0 and T1 per-date values, cohort dates |
| `gate_power_r2.py` | `gate-power-r2.json` (governing odds) | the same, plus observed placebo percentiles |

Neither reads a SENSEX or sealed price or outcome. Separate planner checks read
only minute and second timestamps of SENSEX index rows: 510 of 1,440 minutes
with one-second rows are complete.

## Status

Planning only. No engine, policy, runtime, setting, migration, acquisition,
Production, push or deployment change. No successor and no profit claim.
