# Inheritance after round 36 (EN366–EN380)

## Start here

1. Read AGENTS.md and the four root guides. Assess Production only from Production; make changes only in Dev.
2. Then read in this folder: LESSONS36, VERIFICATION36, IMPL36 (Amendments A and 36b) and EVAL36.
3. Then go back through the predecessor chain: `../2026-11-25-expiry-en359/INHERITANCE_UPDATE34_35.md` → LESSONS34/35 → the round 29–33 handovers → EN01. Follow the files, not chat summaries.

## What is now known

- **The forecasts don't pay.** At 2–12 minutes the eight causal features, cross-strike residuals and shock-state inputs carry no after-cost information on the 197/63 minute expiries.
  - EN367: the index-move forecast equals the zero forecast.
  - The old velocity forecast is worse than zero.
  - Every model's predicted top quintile loses under both fill models.
- **V0 (EN368:0004) is the frozen benchmark,** a five-outcome path-payoff model with an empirical cushion.
  - It correctly abstains almost always: 4 campaigns on 3 NIFTY dates, none on SENSEX or native days.
  - Its small positive result dies with a one-minute entry delay.
- **Costs dominate.** About ₹49 per one-lot round trip. Only sparse, large-move entries (B's trend lease, L) cover fees.
- **Execution is not the bottleneck** (EN372): latency loses about 1 event in 6, while about 14 a day have no affordable contract.
- **Held-state heads.** The continuation head has support, but its value exit hurts B badly. The checkpoint and add heads lack support: a campaign gives at most one state.
- **Sizing is leverage.** Kelly and AUTHORIZED10 only scale the same 2–4 V0 dates.

## Architecture and commands

- **Ancestry.** `round36.py` imports the immutable round-35/34 chain, and engine34 is unedited.
- **Hooks.** `hooks36.py` is default-off and installed over the round-34 hook module.
  - `policy36` on a plan → `decide36` (flat, inherited safety, low-bid net stop, target/tail, horizon).
  - `r36.manage` → the EN375–EN378 plugins.
  - `r36.bundle` → the EN380 quotas.
- **Labels.** `labels36.py` runs each action through the real engine as a one-lot campaign. Label runs use the 5,000 cap so every pooled contract can fill.
- **Data and forecasts.**
  - `dataset36` / `heldstate36`: the dated action and held-state datasets.
  - `forecast36` / `specs36`: chronological fits, 50 fit / 10 calibration dates, the cushion and native-day windows.
  - `sources36`: plan maps from the frozen forecasts, plus discrete fractional Kelly.
- **Harness.** `run36.py` runs parity, counts, prepare, score and `rescore_to`. `verify36(b)` is the independent checker. The rest: stress36, diagnostics36b, archive36, evaluate36 and report36. Commands are in VERIFICATION36.
- **Storage.** Large artifacts live in `_local` (labels, dataset, forecasts, held states, score, stress, zip), hash-bound in `freeze36.json` and `ledger-index36.json`. Superseded v1 artifacts and the failed attempt are kept unread.

## Pitfalls added this round

1. **Test the real scoring path.** Run the actual worker for every case kind, not just `score_one`. This was round 29's lesson, and I missed it again.
2. **Label policies must not inherit an engine cap** that silently makes some contracts unfillable. The independent verifier caught this one.
3. **When a proposal family's settings omit a policy key,** the registry must add it explicitly. Otherwise context rows silently fall back to inherited exits (EN376–EN378 ~V0).
4. **Order of guards matters.** A support-failure rule must run before an action rule (the EN376 zero-remainder rule).
5. **Head windows must include native test days.** Otherwise native plugins silently get no model.
6. **Don't edit source while a hash-guarded job runs.** Don't run fresh-process checks while memory-hungry stress jobs are running (the inherited 900 MB guard).
7. **Smoke output counts only.** That rule held this round.

## State

Nothing qualifies. There is no forward or live candidate from this round. If a prospective study is ever authorised, the only defensible design is B or L as the source, with V0 shadowed as an abstention filter. New data (forward expiries, recorder quotes) is needed; more variations on these tapes are exhausted.
