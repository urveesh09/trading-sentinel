# R1 findings and their resolution in PROPOSAL-R2.md

Review R1 (`CLAUDE_REVIEW_R1.md`) bound `PROPOSAL.md`, SHA256
`3d012d8baa51b5b2e7992f8791674ee4a3eb8fbda9a301dba7a03804cb448bfa`. It gave
PROCEED_PILOT to EN574–EN582 and REVISE to EN583. R1 read the derivation script
and results as they stood at review time (results SHA256 `64fcfac8…`). The
script was extended afterwards. The figures R1 checked are unchanged in the
rerun. The new sections are added.

| ID | Finding | Planner response | Evidence | Resolution in R2 |
|---|---|---|---|---|
| H1 | Strike could use a later-appearing series | Accepted. Tested: no effect on D0 | `multi_strike_choice`: both multi-strike dates have 21/21 pairs eligible by 09:15:59 and K unchanged; the witness hash is unchanged. Register: every single-strike date passes (52/52/63) | §4.2 eligibility rule; script updated |
| H2 | Minute stamp convention untested | Accepted. Tested before any other change | `E_minute_stamp_convention`: [s, s+60) matches 15,720/15,720 on OHLC, [s−60, s) 0.31% | EN574 blocking tests, plus a T1 option-bar gate. Calibration on D0 (`E_option_stamp_calibration`) is 77.1% vs 12.0% within one tick, so a near-100% gate would be unattainable. Gate: ≥60% and ≥3× |
| H3 | An adopted S-final could rescue a failed S1 | Accepted | Logic check | EN583 trigger (ii) requires S1 itself (net, C-with and necessity, base and NBLP); §6 and EN577 changed |
| H4 | A quoted percentile was not regenerated | Accepted | `cue_percentile_in_date_pool…` = 0.071 to 0.406 | Computed by the script. The new strike and option-stamp figures are also scripted |
| H5 | Mixed snapshot could expose a minute close early | Accepted | Engine builds `end = start + native_seconds` | EN574 requires per-token width and a blocking visibility test |
| M1 | Print bounce flatters S1's money | Accepted, with a correction to both sides' premise | `F_entry_price_gaps`: S1 next-print gap −0.126 (.25s) / −0.247 (3s) ₹/unit; every-second day-leg entries +0.009 / +0.010. **The :01 grid that R1's necessity null sampled is special** (+0.170 / +0.189; seconds :06–:59 +0.003 / +0.004), so it would have inflated S1's percentile. Against every second, the S1 edge is ₹9–17 a 65-unit campaign. The stress leaves 0.12 / 0.20 ₹/unit of it. A gap measured from the decision print mixes an elevated print with any real fill edge | NBLP (opt-in engine rule) on arms and nulls; EN576, the EN583 triggers, (b) and (d) must hold under it; the necessity null samples every eligible second; carry moves to :06; EN581 enters at t_a+6; the gap-neutral figure is a reported label (it can over-correct), not a gate |
| M2 | "Matched null" ambiguous | Accepted | — | EN577 (A) is the necessity null for triggers and (d); (B) is reported and labels the claim |
| M3 | Coarse pullback matching | Accepted | Decile T_pb +0.353 ATR vs quintile +0.364; median cue-minus-bin move +0.33 → −0.05 pts | Decile secondary and distribution report; T_pb stays primary |
| M4 | Pullback priors not cited | Accepted | EN89 failed (−₹3,531 / −₹3,297); EN249 alias; EN283 did not fix entries | Cited in EN575/EN577 with the difference |
| M5 | D from U against the cash open | Accepted | — | T1 (after EN575 freeze) and SX (after EN582 freeze) agreement report and index-minute-D sensitivity; never C1 early |
| M6 | C1 seal is procedural | Accepted | — | Copy-only snapshots with committed hashes, validator grep, engine-only loads in EN583 |
| M7 | Carry "held to 15:00" would drift | Accepted | `_exit` measures hold from the fill | Clock exit through the filled callback; hold ≥ 5,400s |
| M8 | Overstatements | Accepted | — | "Concentrates", not "explains"; refused cues described as uninformative |
| M9 | Money proxy assumes 65 units | Accepted | — | Pre-C1 joint estimate uses T1's dated-lot mix; stated in §7 |
| P1 | State SIGN_ONLY's reach | Accepted | — | Stated in EN575 |
| P2 | Merge old EN581 into EN574 | Accepted; the slot takes the reviewer's aligned-entry hypothesis, moved to t_a+6 because of the :01 effect | D0 180s excess +2.00 vs 480s +4.96 from the same reference | EN574 (D) probe origin; new EN581 aligned entry, not adoptable |
| P3 | Reference offset | Accepted | — | Noted in §4.5 |
| P4 | Interleave is not regime-independent | Accepted | — | Noted in §4.1 |

The reviewer's second idea, a U-free direction check with D taken from the index
minute close, is folded into the M5 sensitivity, not given a slot.

Other R2 changes from the planner's own recheck: the "FALSIFIED" family list now
covers EN576–EN583; the D0 cohort row no longer names the old EN581; the batch
table is I(574, 575), J(576, 577, 581), K(578, 579, 580), L(582), M(583); the
replay ceiling is recomputed to about 95,000; null sampling is made exactly
reproducible; and §6 states that adoption deltas use base scenarios.
