# Review R1 of AMENDMENT-A1.md: findings and resolutions

All findings are accepted except one stated preference. The planner checked H1
with a count-only query (minute labels and row counts of one-second index rows
in the EN564 sealed SENSEX copies; no price column), M5's copied-date label by
reading that manifest's exposure field, and M1/M2 by reimplementing the odds in
`gate_power_r2.py`, which matches the reviewer's hand figures to within about a
point.

| ID | Finding | Planner check | Resolution in revision 2 |
|---|---|---|---|
| H1 | SENSEX stamp test (a) probably unattainable; its failure closed the line | Confirmed: 510 of 1,440 minutes complete, 501 on three dates; 5 dates have 1–4 | Reviewer's repair adopted (complete minutes, 300 floor, 99.9% and at most 5% end reading). Any stamp failure blocks and returns to the planner; it does not close the line (G1, G2) |
| H2 | EN582 money could run before EN576 | Confirmed from G2 and G7 wording | Money stage needs SENSEX_PASS and a supported, unfalsified EN576, with its own freeze (G2) |
| M1 | Odds table used a t cutoff, not the registered placebo | Confirmed: 57-date odds at .205 are 37% / 31%, not 52% / 25% | Table replaced with the placebo-scaled stand-in; joint pass 8–10% (section 3) |
| M2 | A 2026-only effect was missing; the 2025 notice would often stay silent | Confirmed: 66% / 47% pass | Row added; G3.2 disclosure is now unconditional |
| M2 preference | Also require 2025 SX T > 0 for EN583 | 2025 T > 0 about 50% with no effect; blocks a persistent half-size effect 13–26% | **Not adopted**: too noisy to decide. The owner sees the split and decides |
| M3 | SENSEX and C1 are different regimes | Confirmed: 58 of 63 against 9 of 52 from 2025-09-01 | Claim that a weak effect had a smaller chance on C1 is removed; section 1 states the gate is a recent-regime screen |
| M4 | Money arithmetic unspecified | Confirmed | IEEE primary for money; exact-paise S1 .25 s net must be > 0 for trigger (ii) (G4) |
| M5 | Safeguard too late and too narrow | Confirmed: EN564 copy of 2024-01-11 is labelled EXPOSED | Guard in `allow_session` and `evidence.py`, all paths tested, before batch J (G6) |
| M6 | Reopening after a failed gate could forget the failure | Agreed | New registration must state SENSEX and T1 results and treat those dates as seen (G2) |
| Section 1 | Calendar exposure understated; EN467 missing; "none opens earlier" | EN467 checked in the EN registry; older SX pricing is cited as the reviewer's report | Reworded; EN467 cited |
| Clerical | packet: EN577 pricing text and EN583 `PROPOSAL.md`, against R2 condition C5 | Confirmed | Fixed in `packet-a1r2.json` |
