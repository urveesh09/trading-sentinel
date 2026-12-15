# CQ01: the short check's measured confidence (2026-12-15)

Owner, Dec 15: the check should be short. It should say how confident the system is, the target, the stop, the
range, and why when it is not confident. It must stay fast.

## Data and method (read-only)
- **Data:** NIFTY front-month future, 1-minute candles, Mar 2019 – Nov 2026 (`breeze-history.sqlite`, read-only). SENSEX front future 2024–26 for comparison.
- **Definitions:** the watch's own. 5-minute bars, Wilder ATR 14 over the contract's own bars, EMA 21/50 of 5-minute closes.
- **Decision points:** every 5-minute close 09:45–15:00 (NIFTY: 120,227 points; SENSEX: 30,585).
- **What is measured:** for levels L ATR up and down, the first 1-minute bar reaching each (`cq_study.py`) within the next 60 minutes or to 15:30. Target first / stop first / neither; a tie in one minute goes to the stop. Calls and puts are mirrored and pooled.
- **Frozen table:** `cq_table.py` → `python-engine/partner_check_short.py` `ODDS`: stop 0.25–3 ATR × target 0.25–6 ATR × window bucket (under 30 / 30–39 / 40–49 / 50–60 min), all years pooled.

## Results
- **Calibration holds.** Fitted on 2019–22 and compared with held-out 2023–26, every cell differed by 1.6 in 100 on average (95% within 3.4, max 4.0).
- **The plan's own cell** (stop 1 ATR, target 1.8×): target first 0.299, stop first 0.569, neither 0.132. Of those reached, the target came first 34 in 100. By year 2019–2026: 35.3, 35.2, 34.9, 34.1, 34.5, 34.6, 33.3, 33.5.
- **Conditions add little** (stop 1 / target 1.75, 60-min windows):

| Condition | Effect on target-first share (in 100) |
|---|---|
| 5-min EMA trend with vs against | 35.2 vs 33.7; flips in 2022 and 2026 |
| Time of day | moves only "neither" |
| Expiry day | none |
| Past the opening range against the trade | −2.4 |
| A run over 2 ATR in 15 min | +3.3 (5% of points) |

  The table therefore uses only the distances and the time left. The check never claims a direction (HL01: 49–52%).
- **SENSEX:** 3–7 in 100 more than NIFTY, drifting 4–5 in 100 over 2024–26 (1/1.75 cell: 39.9, 38.3, 36.2). So SENSEX gets no confidence ("not measured"), the same as the HL01 range line.

## The label
- **Break-even share:** loss / (loss + gain), using this option's stop loss with charges and its gain at the target net of charges.
- **Labels:** GOOD when the measured share is at least 3 in 100 above break-even, LOW when at least 3 below, FAIR between (the table's own error is about 2).
- **Usual result:** at the plan's 1.8× target most checks will read FAIR or LOW. That is the honest result: with costs, no edge at these levels.

## Forward score
- Each short check keeps its numbers in the message context (`confidence`).
- The owner's evening HL01 scorecard (`partner_market_lines.score_confidence`) counts what came first on the stored 5-minute future bars, against the share it said. Judge it over 30+ checks.
