# Outputs behind PROPOSAL.md (2026-11-29; counts, presence and saved results only)

Run with the system Python from this folder, `python -B <script> <out.json>`.

* `presence625.py` → `presence625.json` (read-only SQLite, no price column):
  * SENSEX option expiries 2024-05-31 to 2025-07-22: 60. A one-minute option panel
    of 41–42 contracts (8,639–8,852 rows, 12:00–15:30) exists on **42**
    (2024-10-04 to 2025-07-22); index minutes 210/210 and front-future minutes
    138–210/210 on all 42. The other 18 hold only one strike pair of one-second rows
    (17 Fridays 2024-05-31 to 2024-09-27) or no same-day panel (2024-11-22).
  * Request 12 priority B: 1,797 SENSEX option jobs on 43 dates; its manifest says
    the newly acquired older SENSEX values are sealed pending research handoff.
  * NIFTY 2019–22: 183 expiries hold option rows, **0** on the expiry day (2–8
    earlier trading days each). `DOWNLOAD_GUIDE.md:300`: "Expiry days are skipped".
  * 63 exposed SENSEX dates, 13:00–14:59 front future: 7,560 of 7,560 minutes
    present, 1,925 at zero volume (**25.5%**).
  * Option OI above zero: NIFTY 2025-06-26, 2026-03-10, 2026-10-27 nearly all rows;
    SENSEX 2025-03-18 and 2026-03-05 none.
* `exposure625.py` → `exposure625.json` (saved study files only): G1 = 17 dates never
  scored by an EN option rule; G2 = 25 (24 SENSEX_TRANSPORT dates of EN136–EN211
  plus 2024-11-14, a NIFTY expiry too). EN166:0004 on the transport dates: 5 trades,
  exit nets −334.14, −18.92, −61.77 (−₹414.83). EN564 roster: 41 UNKNOWN_EXPOSURE,
  1 unlisted. No date in C1.
* `net_t625.py` → `net_t625.json` (EN615 cue rows): SENSEX CROSS at 20 ticks, 57
  dates: chosen net ₹101.1 a date (sd 1,139.7, t 0.67); edge ₹262.4 (sd 953.0, t
  2.08); average of sides −₹161.3 (sd 304.5, t −4.0). At 1 tick net t 1.15; at 40
  ticks −0.22.
* One-second download windows for EN626 phase A, from the plan's `cross-cues.json`
  (121 SENSEX cues on 57 dates): chosen and opposite, T−60 s to T+120 s, merged per
  contract-day: 240 windows on 210 contract-days.
* Literature check (web, 2026-11-29): pinning evidence is weak for weekly and
  liquid index options; no rigorous NIFTY study found. Cross-market studies find
  derivatives can lead the spot index and the more traded market tends to lead.
