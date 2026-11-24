# Round 22 implementation contract (declared before scoring)

Every interpretation of `FAMILIES_EN226_EN240.md` that the text leaves open is fixed here. Decisions are made at a completed bar's close and fill at a later bar. Admissions run 13:00 ≤ minute < 15:00; hard flat is at 15:14 (rule `flat` = 914).

Noise σ_X,i and σ_F,i is the RMS of the 20 one-minute changes strictly before bar i (levels i−21 … i−1), so a move never normalises itself.

## Shared

- **Fixed entry-only template.** Each index takes its own parent rule:
  - NIFTY uses the EARLY rule: stop 35% of premium, target 2×, trail arm 0.4 / keep 0.6, underlying stop 2×ATR10, time exit 12 minutes, native management.
  - SENSEX uses the CROSS rule: 24 minutes with lease renewal, as the parent manages SENSEX.
  - The admission window is widened from 13:00–14:30 to 13:00–15:00. No additions.
  - The SENSEX template drops the parent plan's contract pin (`forced_j14`).
  - The rules are bound from the parent's own plans and saved in `templates22.json`.
- **Pickers.** All pick at the decision bar against the declared cap and the engine's actual room.
  - **ORIGINAL** is data18's picker: premium band, reach, nearest out-of-the-money first, at cap/slots × multiplier.
  - **NEAREST_ATM, COST, RESPONSE and RANDOM** use the full cap. Their universe is ATM ± 4 strikes of the option kind, with a valid quote (participation 20% ≥ one lot) and at least one affordable whole lot at limit = ask × 1.08.
  - **RESPONSE** is a local OLS of the last 20 premium-close changes on index changes:
    - it needs ≥15 non-zero index changes and full rank;
    - projection = 3 × intercept + β × one favourable noise unit;
    - it keeps contracts with projection > round-trip cost per unit, ranked by projected net per full reserve. This is not a Greek.
- **Warm-up.** EN231, EN233, EN234, EN240 and their matched controls buy nothing in the first 60 sessions of each index. Their comparisons therefore cover the same post-warm-up sessions.
- **Delay arms.** For books without additions, the initial-only arm is identical to the joint arm and the add-only arm to zero delay (computed once).

## Families

| Family | Contract |
|---|---|
| EN226 | **Entries:** raw LEASE parent directions with every strategy/time/freshness/window condition of data18.plans, before its pick. Parent rules and sleeves are kept; no adds. **Grid:** cap {1,250, 2,500, 5,000} × picker {ORIGINAL, NEAREST_ATM}. **Comparator:** the old cache (NO_ADD). **Control:** ONE_LOT. EN226:0003 (2,500, ORIGINAL) reproduces NO_ADD's tickets (parity). |
| EN227 | **Signal:** CUSUM on z = change/noise for X and F separately: G± = max(0, G± ± z − k). Accumulators are zero before the 13:00 bar and reset on missing input and after each episode, with a 5-minute refractory. Both same-direction accumulators of X and F must reach h on one bar. Episodes are signal events, independent of whether the engine trades them. **Controls:** OPPOSITE side, RANDOM side, and MOMENTUM (first crossing of the 3-minute normalised move with X/F agreeing). The MOMENTUM threshold matches the cell's episode count over the first 60 sessions. **Comparator:** PARENT_FIXED (raw parent directions under the template). |
| EN228 | **Signal:** armed at 13:00. Inception is the first bar where the X and F closes both cross their own prior-10-minute close range (excluding that bar). Levels and noise are frozen at inception. **Acceptance:** n further completed closes outside both frozen levels, and X within ext × frozen noise of its boundary at admission. A close back inside rejects the episode; it expires after 4 observations; re-arming needs 5 consecutive inside observations. **Controls:** FIRST (buy the inception bar) and DELAY (buy n bars later without the test), both under the same extension cap and inceptions. |
| EN229 | **Signal:** at an armed first crossing, the favourable excursion from the frozen boundary must reach s noise units within 6 minutes. Within 6 minutes after that, X and F must both be back inside their original ranges **and** at least 1 frozen noise unit off their post-crossing extremes. Then m completed opposite moves (X and F) within 3 minutes trigger the opposite option. **Controls:** CONTINUATION (same time, original side), PULLBACK (no "back inside" requirement), RANDOM side. |
| EN230 | **Signal:** directional-change events (reversal of θ × current noise from the running extreme since 13:00 or since the last event). **Gates:** inside the prior 30-minute close range, ER_10 ≤ 0.25, no central EN227 episode in the last 5 bars, midpoint on the favourable side, and the RESPONSE cost gate on one lot of the original 2,500 contract. **Exits:** native safety, plus either the first later midpoint crossing (MID) or the next opposite event (DC), with a 12-minute cap and hard flat. **Controls:** NOCOST and RAW (every event). The older range-midpoint strategy is **not** reimplemented (its code is outside this round). |
| EN231 | **Episodes:** EN227 central ∪ EN228 central; conflicting same-bar sides are dropped and same-side repeats within 5 minutes de-duplicated. **Measures:** ATM ± 2 strikes frozen at the episode, excluding the traded strike pair. LEVEL = (put − call)/(put + call) averaged over W bars; CHANGE = (Δput − Δcall)/Σ\|Δ\| over W minutes. **Rule:** the sign of (value − training median from the first 60 NIFTY sessions) AGREEs or OPPOSEs the trade (positive = call side). **Controls:** UNCENTERED sign, and the E03 parent-episode stratum (own medians from only 10 training episodes). **Comparator:** all union episodes (same warm-up). SENSEX has no OI: NOT_TESTABLE. The "original frozen OI coding" control is not reimplemented. |
| EN232 | **Entries:** central EN227. **Grid:** cap {2,500, 5,000} × ranking {NEAREST_ATM, COST (round-trip cost / ask, one lot), RESPONSE}. **Comparator:** the same-cap ORIGINAL picker. **Controls:** ONE_LOT, RANDOM affordable contract. NO_TRADE is cash. |
| EN233 | **Candidates:** union episodes; both sides; the original 2,500 contract; eight features (3- and 10-minute X move/noise, ER_10, 3-minute F move/noise, moneyness in steps, minutes to hard flat, round-trip cost/premium, 3-minute premium response). **Labels:** single-plan engine replays at adverse fills: net / own reserve, exiting at the horizon or earlier at safety/hard flat. **Fit:** expanding window, refit every 10 sessions; ridge on standardized features (penalty λ); quantile 0.10 with scikit-learn `QuantileRegressor`, alpha 0.001 × λ, highs solver. **Admission:** mean − 0.25 × max(0, −q10) > 0; the higher side wins, ties to the lower strike. **Controls:** MEAN_ONLY, SIGN_ONLY, and UNCOND (training mean of episode-side labels > 0). **Comparator:** FIXED (every episode-side candidate at horizon H). Fewer than 20 training rows means no model and cash. |
| EN234 | **Entries:** union episodes on their own side, original contract. **Exit:** native safety; then, at each completed holding observation, stay only while the predicted value of holding H more minutes versus selling now exceeds the margin (0, or one sell-order fee in R units). Cap 20 minutes, hard flat. **Model:** ridge (λ 10) on the eight features plus core net/R and age. Training states come from the safety-only 20-minute path, valued with executable sells at the next bar; each position's states weigh 1 in total. Missing features mean sell. **Comparator:** the template exit on the same entries. **Controls:** UNCOND (training mean), P21 entry stratum, and fixed 3/6/12-minute exits. |
| EN235 | **Book:** P21 entries, exits and gain-only add triggers. **Context:** E = min over X/F of max(0, d × W-minute move) / W-minute path; add cap = min(2,500, 2,500 × E^p). An add sized to zero lots consumes its stage (ADD_ZERO22); missing context means no add on that bar. **Controls:** MATCHED (a fixed cap of 2,500 × mean E^p) and RANDOM (E drawn deterministically from the training distribution). Both are calibrated on only **5 NIFTY and 4 SENSEX** parent add moments in the training window (thin). |
| EN238 | **Streams:** P21 unchanged, plus a central EN227 stream with no adds, in one wallet. Before the release time the new stream uses at most one campaign slot, and its initial cap is the room minus the reserved commitment. The parent has priority on the same bar. **Control:** UNRESERVED (release 0). Isolated wallets are reported only as summed independent books (different capital). |
| EN239 | **States:** TREND when ER_10 > b + w with same-signed 10-minute X/F moves; ROTATION when ER_10 < b − w with no central EN227 episode on the bar; otherwise UNCERTAIN. A change needs 2 contiguous confirmations and 3 minutes since the last transition; missing input blocks entries. **Routing:** TREND takes central EN227 episodes, ROTATION takes EN230 θ2 MID gated events, UNCERTAIN takes nothing. **Comparator:** the unfiltered union. **Controls:** each specialist alone, a 50/50 mixture (initial cap 1,250), and the router without hysteresis. |
| EN240 | **Grid:** central EN227 entries × contract {ORIGINAL, RESPONSE @ 2,500} × adds {P21 flat, EN235 W3/p1} × exit {template, EN234 H3/margin 0, closing the whole campaign}. All 8 cells use the warm-up. The add cutoff for these entries is 14:55. **Comparator:** the all-off cell, and EN227-only for that cell. **Check:** each component must add paired and continuous value. |
| EN236 / EN237 | NOT_TESTABLE: no recorded packets on scored sessions, so no money cells. |

## Screens

See `evaluate22.py`. The new entry screen:
- **Support:** ENTRY ≥30 funded campaigns over ≥20 sessions and ≥2 years; MANAGEMENT ≥10 changed states over ≥10 sessions and ≥2 years; ALLOCATION ≥20 changed campaigns over ≥2 years.
- **Money:**
  - paired increment > 0 and continuous adverse net > 0;
  - drawdown **and** worst-decile mean no worse;
  - last-40 and 2026 increments ≥ 0;
  - increment without the best two days > 0.
- **Robustness:** ≥2/3 of neighbours positive; ≥90% of independent campaigns kept in the continuous book; resolved.
- **Family checks:** the family's matched controls.

Delay and catastrophe arms are reported as robustness, not gates. The round-21 screen is recomputed verbatim as a legacy view.

- **Statuses:** NOT_TESTABLE, SUPPORT_LIMITED (learned cells on SENSEX: 3 test sessions), REFERENCE_ALIAS / PATH_ALIAS, INCONCLUSIVE, CAPITAL_RISK_TRADEOFF, FAIL, DEVELOPMENT_LEAD.
- **Shortlist:** at most 2 distinct families.

All history is exposed. Nothing here is out-of-sample, qualified or deployable.
