# EN630–EN635 planning evidence

All scripts read already-saved results or count rows on the 139 exposed expiry
afternoons. No price was read from the history database, no sealed or reserved date
was queried, nothing was downloaded. Run each with the Dev venv or system Python from
this folder: `python <script> <out.json>`.

| Script | Reads | Output | Headline |
|---|---|---|---|
| `exits630.py` | `../../2026-11-29-expiry-en615/results615.json` (saved cue rows) | `exits630.json` | SENSEX CROSS at 20 ticks: 15-min minus standard +₹12,468 / 121 cues, date sd ₹2,451, t 0.67, 45.6% of dates better, −₹6,786 without two best; 3-min −₹15,692, t −2.45, both years negative |
| `fade630.py` | `../../2026-11-29-expiry-en615/a-results.json` (saved EN617 L2 rows, 2019–20) | `fade630.json` | afternoon re-crosses: 101 cues, 70 dates, mean −0.055, t −0.50 (2019 +0.10, 2020 −0.13); all L2 −0.122 t −1.22 |
| `itm630.py` | history DB, presence (`count(*)`) at 121 committed SENSEX cues | `itm630.json` | one-strike ITM contract present at decision and signal minutes for 119 of 121 cues |
| `seconds630.py` | history DB, row/contract counts on the 139 exposed dates, 13:00–15:00 | `seconds630.json` | 1 s options: 2–3 contracts on 75/76 NIFTY and 62/63 SENSEX dates, one NIFTY date with 42; 1 s index full on 41 NIFTY, 3 SENSEX (+5 partial) |

Session-2 headline numbers were read from `../../2026-11-30-expiry-en618/results618.json`
and `results619.json` (books named in PROPOSAL.md section 1).
