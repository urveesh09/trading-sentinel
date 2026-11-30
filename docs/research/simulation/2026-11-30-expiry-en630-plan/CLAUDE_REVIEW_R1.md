# Independent review: EN630–EN635

- **Document:** `docs/research/simulation/2026-11-30-expiry-en630-plan/PROPOSAL.md`
- **Document SHA256:** `a0b85d2ac2ff706cac7448bc4145d31f80d78fb4d854d6afbfd9f457d2787813` (as supplied and in `packet.json`; not recomputed, I cannot hash)
- **Base:** `29b14aa7`, uncommitted planning folder. **Date:** 2026-11-30
- **Reviewer:** Claude Code family-verifier, claude-opus-5-5 (high), session `22877bdf-e053-48a7-a0e9-922e1b6834d3`
- **How performed:** Read, Glob and Grep only. No code run, no file written, no SQLite opened.
- **Scope:** all six families, one round, no rebuttal. C1–C14 are BLOCKER at the stage they name; A1–A6 are advice.
- **Artifacts read:** proposal, packet, all `evidence/`; EN618/619 reports, METHOD619, `cues618.py`; `results618.json` and `results619.json` (headline nets, by grep); `results615.json` CROSS block; EN615 `score615.py`, EN616, METHOD617 (L2), EN615.md (horizon part); `promptfill.py`, `cross_open.py`, `money606.py`; `expiry_replay` `bar_replay.py`, `bars.py`; EN615 and EN625 plans, reviews, resolutions; `EN_LESSONS`, `EN_REGISTRY`, handover; download skill text and scripts (installed copy); `expiry-targets/20261124/PLAN.md`; file lists of the quote days and the TR01 export.
- **Unchecked:** hash; bootstrap figures; raw books; `a-results.json` rows; SQLite counts (read from the saved JSON); whether TR01 records both indices; ITM quotes; 2024–25 lots.

## 1. Numbers

| Claim | Result |
|---|---|
| Session-2 headlines | **Agree** with the files: −950,508; 435,693 / −68,366; −2,913,841; −378,294; −2,055,961; −1,701,050; +1,070,625 paise |
| 15-minute +₹12,468, sd 2,451, t 0.67 | **Agree.** Rebuilt from `results615.json` 20-tick totals: 1,823,149 − 576,307 = 1,246,842 paise; 218.7/2,451·√57 = 0.67 |
| 3-minute −₹15,692, t −2.45, 61% worse | **Agree.** −992,915 − 576,307 = −1,569,222 paise; 1 − 0.386 = 0.614 |
| 8 and 30 minutes, 15:12 | **Agree**: +1,961, −18,124, +11,761 |
| 770 dates | **Agree.** ((1.645 + 0.842)·2,451/218.7)² ≈ 777 |
| Edge +11, +149, +206 by hold | **Agree** (1,068.8; 14,947; 20,609 paise). The table also has +102 at 30 minutes and +48 at 15:12, not quoted |
| NIFTY 30-minute +274 (t 1.12), +313 (t 0.84), +173 (t 1.06) | **Agree**, but E03.2 is −₹53 and P21 −₹2,359 without two best dates (omitted) |
| Activity 121/57, 18/12, 7/6 | **Agree** with `exits630.json` |
| ITM 119 of 121 | **Agrees** with `itm630.json`. It counts only the chosen ITM contract; the opposite leg was not counted |
| Seconds counts | **Agree** with `seconds630.json` |
| EN630 power | **Agree**: date effect about 60 × 121/57 ≈ 127; t ≈ 1.74; about 41% at .025, 30% at .0125; half effect 14% and 8% |
| EN635 "two false CONTINUE" | 9 × 0.25 = 2.25. **Agrees** if arms are independent, which they are not |
| 21 expiries of each index | **Agrees**: 22 Tuesdays and 22 Thursdays from 2026-12-01 to 2027-04-30, less holidays |

**Fade stand-in.** `fade630.py` is not a fair RECROSS stand-in. EN619's RECROSS uses every minute crossing from 09:15 with no futures test; the script sees only earlier L2 **cues** from 13:01. It labels 101 of 229 (44%) as re-cross, where EN619 found 149 of 186. The "not re-cross" group (−0.216) therefore holds many true re-crosses, so the fair class mean is unknown, not −0.055. "Not supported" is fair. "Do **not** reverse" and "proven" are too strong. The rejection still stands, because the sign flips by year.

## 2. Binding conditions

**C1 BLOCKER (EN630): equal risk.** EN_LESSONS says a contract choice on the same entries must be compared at equal risk. One ITM lot costs more than one ATM lot and has more delta, so a real edge gives d > 0 mechanically. The plan's "more direction per rupee" is not what its PASS tests. Add to the stage 2 PASS:
> "and the date-mean of (ITM net ÷ ITM premium) − (cue net ÷ cue premium) is above zero on the paired cues. Both contracts' mean premium and reserved amount are reported. d in rupees alone is never called efficiency."

**C2 BLOCKER (EN630): contract, opposite and D.** `money606.entry` buys the cue's strike, so ITM needs events rewritten with the new strike. `score615.score_list` cannot be reused unchanged, because its `moneyness` and null assertions expect the cue's own contract. "The other right at the mirrored strike" is ambiguous. Replace the opposite and D sentences with:
> "ITM events are the cue events with strike K−100 (up) or K+100 (down), same side and right, bought through the PROMPT lane under a name starting CROSS; a test asserts the bought strike and right. The opposite is the mirrored ITM option: PE at K+100 for an up cue, CE at K−100 for a down cue. A cue without both ITM rows is excluded and counted. D uses the 10 SENSEX days of EN616's list only (ITM and cue-strike quotes at the same minute, both sides at least one lot), as the difference of full spreads in ticks, added to each side; under 5 such days D = 10. Quote values from other days are not opened."

**C3 BLOCKER (alpha and LEAD_ONLY).** The budget adds up: .05 + .025 + .025, or .05 + .025 + .0125 + .0125, is .10. But the common text makes a (h)/(i)/(j) pass LEAD_ONLY only if the primary is REJECTED, while EN630 says "PASS alone → LEAD_ONLY". Replace with:
> "(h), (i) and (j) are candidates only if EN625's primary PASSES. If it is NOT_CONFIRMED or REJECTED, any pass of (h), (i) or (j) is LEAD_ONLY. α is fixed in EN625's freeze before opening: (i) is .025 unless EN623 has a PASS recorded by then and (j) opens under C7, in which case both are .0125. Unused α is not moved."

**C4 BLOCKER (EN631): the existing engine cannot do this as written.** `BarTape` needs exactly one index stream in the native interval; EN626's rows are one-second options with no SENSEX one-second index. The parity format needs 09:15 strike seconds too. `simulate` also buys at a bar's **open** and cannot buy at EN626's entry, the **high** of the first bar from T+3. Replace the implementation line with:
> "EN631 uses its own scorer: entry is EN626's k = 3 price and fee; the position is a `FilledBarPosition` and the exit test is `bar_replay._exit`'s rule restated. It must reproduce EN615's isolated exits at minute width on at least 20 cues before any one-second row is read. E-MIN: the first minute check uses the first minute bar that starts after the entry second, stated and counted, because the usual bar starting at T is excluded. E-SEC: every one-second close with positive volume, sale at the next positive-volume one-second open, M ticks on the sale. A missing second is not filled."

A separate implementation must rebuild all figures.

**C5 BLOCKER (EN631): quick exits and the band.** Early profit taking is on the do-not-repeat list (EN_LESSONS:154). Q1 is that premise at second width; Q2 is a time exit. Two rules feed one arm "S-E". Replace the Q paragraph with:
> "Q1 and Q2 are reported. The only quick-exit arm that can enter S-E is Q1; Q2 is description. Q1 enters only if paired E-SEC difference > 0 overall, in 2025, in 2026, without the two best dates, and EN634's 3-minute paired total is not negative; a forward arm is observation, never a pass. The fidelity band is |mean E-SEC − E-MIN| and is reported as a limit on minute-bar figures. It is never added to or subtracted from EN625's figures, and never excuses a missed condition."

The 3-minute exposed total is −₹15,692 (t −2.45), so S-E will probably stay closed. Insight 2 shows only 3 minutes worse; nothing under 3 minutes has been measured.

**C6 BLOCKER (EN632).** E-SEC, the k = 3 book and the +480 s window need sentence 2′. Add:
> "Prompt book and limit book use the same cues and one-lot money, M on sales, no entry mark for either. A cue unfilled in the limit book counts as zero. The paired date t is reported. The screen also requires limit total minus prompt total > 0 on the filled cues alone, so that skipping losing cues cannot pass it. Without 2′, or on DATA_MISMATCH, EN632 is NOT_OPENED."

The screen "limit total ≥ prompt total" is satisfied by a book that simply trades less when the prompt book loses, so it can pass with no skill.

**C7 BLOCKER (EN633): contradicts EN623 and needs a real opening.** EN623's C16 makes 8 minutes primary and 30 minutes **reported only**, with decision minutes 13:00–14:39. "30 minutes if both passed" reopens a closed horizon. EN623's PASS is relative and C16 says it need not be positive, so (j) would spend α on a likely loser. Replace with:
> "Horizon 8 minutes only. Decision minutes 13:00–14:39. (j) opens only if EN623 PASSES **and** its SENSEX lowest-tercile absolute return in 2026 is above zero after fees; otherwise (j) is NOT_OPENED and (i) keeps .025. Terciles and half-hour cells are EN623's frozen ones, by committed hash. The straddle is two isolated one-lot purchases in one ₹30,000 account with combined reserve at most ₹10,000; both legs must fill or the date has no straddle, counted. The 15:14 last sale is kept. A date with no cheap minute has no trade."

**C8 BLOCKER (EN634).** It reads the 42 dates for description, so it must be in EN625's freeze, and the 99-date view mixes selection dates with new ones. With date sd ₹2,451, "15-minute total > 0" is a coin flip under no effect. Replace **Decisions** with:
> "EN634 is in EN625's freeze before the marker. The 99-date view is labelled 57 selected + 42 new and cannot activate anything. The S-C activation rule is an observation switch that passes about half the time under no effect; activation is reported as such and never as evidence."

**C9 BLOCKER (EN635): what can be frozen when.** EN635 registers in session 3, but S-D and S-E rules are frozen in session 4, and S-F and N-F need EN623's terciles from session 5. Replace with:
> "Session 3 commit: the rules of S-A, S-B, S-C, N-A and N-B, written out in full. S-D, S-E, S-F and N-F are added in the commit that freezes EN632, EN631 or EN623. Each arm counts only expiries after its own commit. Their received-quote rules are written out in that commit: S-D fills when the received ask is at or below L − 1 tick within T+1 to T+30 s; S-E uses received bids. N-A/N-B cues are produced by the saved E03.2 code from that day's downloaded rows; the commit includes a test that the same rows on at least 20 exposed NIFTY dates reproduce the saved E03.2 clocks."

**C10 BLOCKER (EN635): arms that cannot reach the gate.** C13 needs 20 expiries **and** 30 pairs. E03.2 NIFTY made 37 cues on 23 of 76 dates (0.49 an expiry), about 10 pairs in 21 expiries. Straddle arms make at most one an afternoon. "Without the two best dates" over about 6 dates says nothing. Replace the judging bullet's first line with:
> "Per index and arm: CONTINUE needs both 20 expiries and 30 pairs (a straddle is one pair). Where they are not reached by 2027-04-30 the arm is INSUFFICIENT; it is reported, cannot CONTINUE, and is not judged on the fewer dates. N-A, N-B, S-F and N-F are expected INSUFFICIENT and this is stated now."

**C11 BLOCKER (EN635): rescue through many arms.** N-B (E03.2 at 30 minutes) was picked from a hindsight horizon table on exposed rows, and EN615 calls choosing a horizon hindsight. E03.2 is a closed default candidate. Replace the arm-status sentences with:
> "S-B to S-E are CONTROL_ONLY unless EN625's primary is PASS. S-F and N-F are independent of CROSS and follow C7. If the primary is NOT_CONFIRMED they may be observed, not CONTINUED. NIFTY CROSS13 (EN618) and N-B are CONTROL_ONLY and cannot CONTINUE. N-A is the reference. The expected number of false CONTINUE is stated per activated arm, not for all nine. An arm's result is never used to change another family's verdict."

EN628's NIFTY CROSS13 control must also be listed among EN635's arms.

**C12 BLOCKER (sentences).**
- **2′ fallback.** Sentence 2 says "for EN626 only", so without 2′ EN631 and EN632 are not authorised at all. Replace "If 2′ is not sent, EN631 is limited to the first two minutes after a cue" with:
> "If 2′ is not sent, EN631 and EN632 are NOT_OPENED and EN626 uses the old sentence 2."
- **3′** authorises EN631 on one-second rows of the partly exposed 2024–25 dates, but the plan gives EN631 no phase B. Replace with:
> "3′. I authorise the same one-second download, from 60 seconds before to up to 120 seconds after each cue, for the chosen and opposite contracts of EN625's frozen cues, at most 200 requests, for EN626 phase B only."
- **1′ and 4′** cover what their families read. 1′ is right to name (h), (i), (j) and EN634 and to keep "partly exposed". 4′ stays, with C9's later arms added by their commits, and no new data.

**C13 BLOCKER (download).** One request holds at most 1,000 rows. T−60 to T+900 is 961 rows, and 242 unmerged windows fit 260, so a window must **never** be merged with another into one request. Merging, as `windows625.py` does, would pass 1,000 and drop the oldest rows silently. In the skill I searched, the code paths I saw request one-minute and daily bars and I found no one-second path (`download.py:90` also formats the from-date to the minute). Earlier one-second runs used study scripts over the skill's guards. Add before any request:
> "One request per contract window, no merging, at most 961 rows; a returned row count of 1,000 is a truncation and the window is refetched once in two halves. If the installed skill cannot request one-second rows through its own guarded path, phase A is DATA_BLOCKED and no ad-hoc script is written without the owner's word. A `known_issues` check precedes the first call."

**C14 BLOCKER (loader).** EN634, (i) and (j) need EN625's new loader (EN625-plan C1). It must return a `BarTape`-compatible object, because `isolated` and `horizon_sale` take only a tape. Its parity set must include at least 20 exposed dates for EN615's CROSS cues **and** for the ITM contract, the horizon sales and a straddle pair on those dates. The shared engine's `allow_session` is not relaxed.

## 3. Code traces

- **Prompt fill.** `PF.score` widens the 8% ceiling by ticks − 1 and fills at the decision open with `delay=0`. ITM works through that path with rewritten events (C2).
- **EN626 lengthened window.** 961 rows fit one request (C13). The 961-row window was already used by the 20261124 acquisition.
- **EN631.** Not possible on the engine unmodified (C4).
- **EN634 on the older loader.** The horizon code is reusable in principle (C14).

## 4. Repeats

- **EN630:** EN421–440, EN558 and the EN_LESSONS expression rule. The source with an edge is the difference, and C1 is what makes it effective. EN422, EN423 and EN440 tested ITM on SENSEX (strongest lane lost, or about ₹1–2 thousand on 5–6 trades).
- **EN631:** EN571, EN562, EN314–365, EN340. A measurement, not a new mechanism. Q1 repeats a do-not-repeat premise (C5).
- **EN632:** EN557 and EN41–85. The fill test by trade-through with missed cues counted is different, and low prior.
- **EN633:** EN17/51/52/59, EN36, EN428. The only new part is EN623's frozen state.
- **EN634:** EN615's horizon table on other dates. No new mechanism.
- **EN635:** EN628/EN624-B plus arms.

## 5. Rescue paths

Closed: NIFTY CROSS via N-B or the forward judge (C11), EN625's verdict via (i)/(j)/EN634 (C3, C8), a description read as a pass (C5, C8), the fidelity band (C5), activation on noise (C8, C10), many arms (C10, C11). Nothing here may be used to raise a NOT_CONFIRMED EN625.

## 6. Exposure, authorisation and order

Planning counts query only the 139 exposed dates and print no price. I saw no sealed or reserved query. Moving EN628 to session 3 does not conflict with EN624 or the EN625 plan: EN624-B required registration before any counted expiry, and an EN625 verdict is known before review. What conflicts is C9 and C11, not the move. The one-opening rule and sentence 1′ (with the list hash) are right.

## 7. Number of families

Six is right. EN634 and EN635 are near-administrative: one rides EN625's opening and the other amends EN628. EN633 is conditional and likely unopened. I see no clearly stronger missing family. NIFTY has one genuine unread angle, option-chain flow and OI known by bar end (handover lead F), that the section 8 table does not mention; it needs a direction test, so it is a hypothesis, not a substitute. One-second NIFTY index seconds exist on 41 exposed dates (`seconds630.json`); insight 3 and the section 8 row should say "SENSEX" where they speak of seconds.

## Per-family disposition

- **EN630 — PROCEED_PILOT.** C1, C2, C3, C14.
- **EN631 — PROCEED_PILOT.** C4, C5, C12, C13.
- **EN632 — PROCEED_PILOT.** C6, C12, C13. Screening only.
- **EN633 — PROCEED_PILOT.** C7, C3, C14. Conditional on EN623.
- **EN634 — PROCEED_PILOT.** C8, C14. Description.
- **EN635 — PROCEED_PILOT.** C9, C10, C11, C12. Observation only.

## Whole-plan checks

Shared ₹30,000 / ₹10,000 account and no ticket cap are kept. EN625 stays the only confirmatory test, the order is right, and the session loads fit. No profit is claimed and none is qualified; nothing here is deployment authority.

## ADVICE

- **A1** Replace "do **not** reverse" with "are not shown to reverse" in section 2 and insight 4, and drop "proven".
- **A2** Report the omitted 30-minute figures beside insight 5 and call them differences, not edges.
- **A3** Say the 3-minute exit is one of five horizons read on exposed rows.
- **A4** Mention the 15-minute and 30-minute edges with the same caution.
- **A5** State that S-C's activation is a coin flip under no effect.
- **A6** The 4-of-11 and ₹76 figures rest on unvalidated EN615 rows.

## Rebuttals and final disposition

One round. Conditions bind as worded; declining one makes that family REVISE.
