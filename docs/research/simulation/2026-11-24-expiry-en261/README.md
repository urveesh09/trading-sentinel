# EN261–EN273: the auditor's round-25 families (Dev only)

**Read first.**
- [PLAN25.md](PLAN25.md): request, evidence, contracts, files and acceptance.
- [IMPL25.md](IMPL25.md): every clarification and deviation fixed before money.
- After the score: [LESSONS25.md](LESSONS25.md) first, then [VERIFICATION25.md](VERIFICATION25.md), [NATIVE25.md](NATIVE25.md), [Y2026-25.md](Y2026-25.md), [ANATOMY25-tables.md](ANATOMY25-tables.md) and [ANATOMY25-days.md](ANATOMY25-days.md).
- Owner's five follow-up slots: [../2026-11-24-expiry-en274/LESSONS26.md](../2026-11-24-expiry-en274/LESSONS26.md).

**Design.** The auditor's proposal: [../2026-11-24-expiry-en261-proposal/FAMILIES_EN261_EN273.md](../2026-11-24-expiry-en261-proposal/FAMILIES_EN261_EN273.md) (`5a40c35f`).

**Scope.**
- 93 parameter cells: 77 primary and 16 conditional. With controls and references they make 388 configurations on their declared bases.
- **NATIVE:** three exposed one-second expiry sessions.
- **MINUTE:** 197 NIFTY and 63 SENSEX expiry afternoons, also exposed.
- Nothing here is a holdout or a qualification.

**Pre-money receipts.**
- `parity25.json`: all-off engine25 equals every archived round-24 reference record exactly (native and minute, LEGACY and PROTECTED), and each family's identity cell equals its base in money and tickets.
- `test25.json`: 29 mechanics tests:
  - producers;
  - warning persistence, recovery, stale reset and emergency guard;
  - boundary ratchet;
  - evidence classes;
  - limit never widening;
  - retries consuming submissions;
  - the one-lot add;
  - cash identity;
  - restart byte equality;
  - no-lookahead by future perturbation on real native and minute tapes.
- `calibration25.json`: counts only.
- `phase0-25.json`: counts only, asserted free of money. It covers activation, changed campaigns, aliases and EN270 eligibility. EN270 is INELIGIBLE: its three fixed components change 0 campaigns on the three native days.
- `freeze25.json`: sources, receipts, registry, effective settings, native and quote data hashes, prior head.

**Commands.** Run with `C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B` in this folder:

```text
make_engine25.py          # regenerates engine25.py from frozen engine24.py (provenance)
test25.py --receipt
run25.py parity
run25.py calibrate
run25.py phase0
run25.py prepare          # then commit the freeze
run25.py score 5          # once; refuses if sources/receipts changed or a started receipt exists
verify25b.py              # frozen verify25.py plus two documented corrections
stress25.py
evaluate25.py
report25.py
```

**Result.** Scored once (`a7669595`) and verified (2,155 ledgers, `verify25b.py`). The one real lesson: don't chase trend and impulse entries (EN266). B loses on history. The exit refinements are inert. See LESSONS25.md.

**Status.** Research files only. No Production, runtime, normal F&O, configuration, broker, provider or recorder action. Nothing pushed or deployed. Ledgers live in `_local/score25`; they are hash-indexed but not committed.
