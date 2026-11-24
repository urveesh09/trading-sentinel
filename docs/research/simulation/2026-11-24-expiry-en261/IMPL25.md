# Effective contract before money (round 25)

**Registry.**
- The auditor's grids give 93 parameter cells: 77 primary and 16 conditional.
- Run on their declared bases, they make 388 configurations including controls and references: 190 native-runnable, 208 minute-runnable.
- The cells themselves are not changed.

Everything below was fixed before any financial result was read. Where the proposal could not be implemented literally, the difference is stated.

## Corrections to the proposal's description

1. **The NIFTY LATE base hold is 8 minutes, not 24.** The inherited lease template has `hold=8` on NIFTY and `hold=24` on SENSEX. Both use a 3-minute progress window and 8-minute renewals. EN265 keeps each index's inherited base hold.
2. **Native management polls every 5 s.** A soft-breach WARNING, a pending damage confirmation, or a premium-only timer switches that campaign to 1 s polls. Without this, the 2 s and 5 s persistences would be the same rule.

## Family by family

| Family | Implementation |
|---|---|
| EN261 | **Quote data exists only for NIFTY 2026-11-17**, so HYBRID/QUOTE cells run there only; on other days they are QUOTE_UNAVAILABLE and never treated as zero. CANDLE cells run on all three native days.<br>**Arrival** adds 0/1/5 s to round 24's native order delay.<br>**Decision book:** the latest packet received ≤ decision time, at most 2 s old, exchange age ≤ 2 s.<br>**Fill book:** the first packet received within 2 s after arrival, exchange age ≤ 2 s.<br>**Walk and debit:** five levels, whole lots, buys only at levels inside the limit. Taken quantity is debited per packet and side.<br>**Price model:** ordinary = walk VWAP; adverse = ±0.05; catastrophe = ±max(0.05, 1%).<br>**Bounds:** only the fresh-snapshot replenishment bound is run. One-shot marketable orders consume one packet each, so the pessimistic bound is not material and is not claimed.<br>**Control:** ONE_LOT. |
| EN262 | The ladder runs with its lock disabled. The lock is re-armed at the inherited event (peak ≥ 1.5 × fill) at anchor × (1+uplift). The anchor is the fill, or the decision ask proxy frozen when the intent is created.<br>**FILL/10% reproduces B exactly** (identity parity, native and minute).<br>**LOCK_OFF** keeps every other level. |
| EN263 | **Breach and confirmation:** a soft breach (ENTRY_LOCK or PEAK_RETENTION, with the bid above the initial stop and structure intact) starts a WARNING. It confirms when the bid stays ≤ floor − buffer × σ_option for the persistence, on a fresh observation. Recovery above the floor clears it; a missing reading resets it.<br>**Emergency guard:** the bid at or below max(initial stop, floor − 2σ) exits immediately.<br>**Missing σ** means the inherited immediate exit.<br>**0/0 reproduces B.**<br>**FIXED_DELAY** exits after the persistence with no recovery cancel.<br>**Native only.** |
| EN264 | **Boundary:**<br>• at the fill, the previous 60 s of observed index lows (calls) or highs (puts);<br>• a candidate ratchets after 30 s of accepted observations;<br>• noise is the inherited RMS of 20 completed minutes, frozen at each accepted boundary.<br>**LOSS part:** an unarmed, losing campaign exits on confirmed damage.<br>**SOFT part:** a soft breach exits on confirmed damage, otherwise after 10 s, unless it recovers. The EN263 emergency guard also applies (declared).<br>**Controls:** LOSS_ONLY, SOFT_PROFIT_ONLY, STRUCTURE_ONLY, PREMIUM_ONLY (unarmed and core net ≤ −0.25 R0 for the persistence) and FIXED_WAIT10.<br>**Minute analogue:** only LOSS_ONLY and PREMIUM_ONLY at persistence 0. The boundary is the previous completed bar and acceptance is one completed bar. The 10 s soft wait has no minute representation. |
| EN265 | **Checkpoint:** every renewal length L minutes, renew only if:<br>• the underlying moved in direction by more than hurdle × σ since the previous checkpoint (index for B; futures for the P21 and trend bases);<br>• campaign net is ≥ its value at the previous checkpoint.<br>The lease start is the first checkpoint reference.<br>**Missing evidence** ends the lease.<br>**Kept:** the 40-minute cap and flat boundary.<br>**Controls:** UNCONDITIONAL, JOINT (original proof) and FIXED (no renewal), each at L = 2/4/8. JOINT_8 reproduces B. |
| EN266 | **Limit:** min(P0 × (1+cap), P0 + max(0.05, 0.01 × P0) + k × σ_option), rounded down to the tick and never above the original 8% limit.<br>**Minute σ** is the 1.4826 × MAD of 20 one-minute changes (analogue).<br>**Missing σ** means the cap-only limit.<br>**FIXED_LOT** sizes at the original limit and reserves at the new one. |
| EN267 | **Master stream:** B's events, built once.<br>**Classification:**<br>• endpoints within the 5 s source-age cap;<br>• at least 80% of the twelve 5 s decision bins in the last 60 s holding a new futures observation. Counts-only correction before money: the per-second reading left 18 of 23 master events UNAVAILABLE (Breeze futures candles exist only in traded seconds: NIFTY about 50–70% of seconds, SENSEX 3–5%), so the family would have been inert. The per-second reading is kept as the COVERAGE_1S control;<br>• σ_W = inherited 5 s futures RMS × √(W/5).<br>**Controls:**<br>• VETO_UNAVAILABLE (NEUTRAL passes, UNAVAILABLE vetoed);<br>• REQUIRE_AGREE;<br>• RANDOM_VETO, at the matching INDEX_ONLY cell's veto share, calibrated on counts only;<br>• B8 (EN251:0008), the independently generated futures stream, as a reference. |
| EN268 | **Every 268 configuration counts filled campaigns:** a rejected intent frees its campaign slot but keeps its submission.<br>**Retries:**<br>• allowed within the life (5/15/30 s) and before the entry end;<br>• only while B's trend episode still has the same direction and the index is fresh;<br>• each retry is a new submission, with at most 6 a day.<br>**WITHIN_CAP** reprices to min(original limit, ask × 1.08).<br>**FIXED_WAIT** keeps one order live for the life with no new submission.<br>**Not modelled:** a partially filled order's remainder is not kept live, and acknowledgement races are not modelled (candle fills are terminal). |
| EN269 | EN243:0006's stream events are kept where `signals24.state246` (EN246's state policy on the same router/CUSUM base) agrees. Parent plans are unchanged.<br>**OLD_STATE reproduces EN243:0006.**<br>**STREAM_ONLY** drops the parent.<br>The native bridge maps minute plans as round 24 did. |
| EN270 | Scored only if each fixed central component changes at least 5 campaigns across the three native expiries (phase zero). Otherwise it is INELIGIBLE, with integration covered by tests. |
| EN271 | An additional cash floor on top of the inherited ladder; the price lock stays. It arms at the lock event: retain × positive peak fee-inclusive campaign net.<br>**ONLY_AFTER_DAMAGE** uses EN264 central (1.0σ, 5 s natively; 0 on minute). |
| EN272 | **Basket:** at the fill, up to four near-ATM call/put pairs within ±2 strikes, excluding the traded strike; at least 2 pairs.<br>**Scales:** σ_V and σ_D are frozen at entry from the pre-entry 300 s at 5 s steps (native) or 20 minutes (minute analogue, W = 60 only).<br>**Exit:** V ≤ −thr × σ_V while d × D ≥ 0.<br>**Controls:** DIRECTIONAL_ONLY and COMMON_ONLY. RANDOM_TIME is a seeded uniform age of 1–24 minutes, **not** time-matched. |
| EN273 | **The add:**<br>• one whole lot on the parent's strike, reserve ≤ ₹2,500, once per campaign, before the inherited add cutoff;<br>• only when campaign net ≥ arm × R0, no order pending, no warning, and the quote fresh;<br>• INDEX_PROGRESS also needs positive 3-minute index progress.<br>**Exits:** the added lot has its own initial-stop tranche exit (ADD_STOP25). Any campaign exit sells all lots. The parent's R0, lock and lease are untouched.<br>**Control:** UPFRONT_PLUS1. The matched-total-premium control is not implemented. |

## Cohorts, controllers and statistics

**Cohorts.**
- NATIVE: three single-day books and the combined chronological account (LEGACY and PROTECTED). All exposed development; descriptive only.
- MINUTE: NIFTY 197, SENSEX 63 and BOTH 260, LEGACY and PROTECTED.

**Statistics.** Post-score, labelled descriptive:
- day-level paired bootstrap (5,000 draws);
- a sign-flip family-maximum null (2,000 draws, the same day signs across cells).

This replaces the proposal's 100-seed selection rerun.

**Stress panel.** `stress25.py`, fixed before the score:
- native entry delays +1/2/5/10/15/30/60 s and sell delays +1/2/5/10 s;
- participation 0.1 and 0.05; extra spread 0.5/1/2;
- fill markups of 1/2/4/8%;
- minute +1/+2 bar entry, +1 bar sell, participation 0.1, spread 1.

It runs for the central cell of each family.

**Screen.** A DEVELOPMENT_LEAD on a minute cohort needs all of:
- support of at least 20 changed campaigns on at least 20 expiries;
- paired > 0 and a continuous wallet above the base;
- drawdown and worst decile no worse;
- 2026 paired ≥ 0;
- positive without its best two days;
- both delay arms and the bad-fill arm positive.

A positive paired result with a worse drawdown is RISK_TRADEOFF. No lead is a qualification.
