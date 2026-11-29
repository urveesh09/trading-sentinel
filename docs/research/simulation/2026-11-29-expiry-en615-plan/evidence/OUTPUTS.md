# Outputs behind PROPOSAL.md (2026-11-29; counts, presence and already-scored books only)

* `direction_vs_cost.py` (saved prompt-fill books, PROMPT lane): SENSEX CROSS 1 tick
  chosen 8,029 / opposite -17,003, edge 117.0/trade, t(date diff) 1.91 (2025 1.54, 2026 1.28),
  fee 52.4, premium 2,424 per trade; 20 ticks t 2.04. NIFTY E03.2 -1,911 / -2,280, t 0.07;
  NIFTY P21 -1,934 / -187, t -0.38; SENSEX E03.2 -2,957 / -1,914, t -0.19.
* CROSS cue counts with the SENSEX settings (noise 0, two premium rises), no price limit:
  SENSEX 63 sessions, 121 cues, 57 dates, median mark 121.55; NIFTY 76, 133, 67, 37.2
  (2024 10, 2025 39, 2026 84). Cue list: `cross-cues.json`.
* `quote_and_second_presence.py`: one-second option rows in [T, T+6) NIFTY 21/133, SENSEX
  11/121. Quote snapshots in [T, T+60): 5 of 8 SENSEX and 9 of 10 NIFTY cues on quote dates,
  first one 25-59 s after. No price field was read.
* `lattice_count.py`: cues/dates. SENSEX lattice 238/60; without futures 306/61; without
  premium 337/60; half-step placebo 333/62; 12:00-13:00 167/57. NIFTY 191/68; 223/73;
  256/74; 266/74; 140/63.
* `lab_dates.py`: NIFTY expiries with >=190 index and futures minutes 12:00-15:15:
  2019 28/28, 2020 53/53, 2021 51/51, 2022 51/51.
