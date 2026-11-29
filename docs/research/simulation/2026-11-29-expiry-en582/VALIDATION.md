# EN582 direction stage: validator record

family-validator, claude-opus-5-5, medium effort, separate claude2 relay session
`cf7c0313-e826-4cbc-8a4c-e90a9e14b70c`, one pass, 37 turns, exit 0, at HEAD
`7bb90b81`. The relay result is `validator582-run/result.json` in the tester's
session scratchpad, which is not durable. The report below is verbatim.

**Tester checks afterwards:** HEAD and the uncommitted diff are unchanged, and no
study or engine file changed. The validator's eight rerun outputs are
byte-identical to the tester's files (seven committed, plus the local Day-0 stamp
calibration). A search of its script for the sealed cohort's name, the copied
sealed date and the prospective flag found nothing.

**Follow-up:** its first cosmetic note is fixed in `SENSEX.md` (the rough range
ends at +0.26). That is wording only; no receipt or rule changed, so no gate or
validator pass was rerun. Its second note is about a label count in the
planner's amendment, which is left unchanged.

---

# Verdict: PASS

The EN582 direction stage does what the frozen plan says, and every gate-deciding number reproduces. The result is SIGN_ONLY under both tie readings, so it is not SENSEX_PASS. I found no defect that needs a fix or a re-score. PASS means the work matches its plan; it says nothing about profit or deployment.

**Files changed in the repo:** none. My script `v582.py` and the rerun outputs are in `S/_local/validator/` (git-ignored). Nothing was committed or pushed.

## Checks run

| Check | Result |
|---|---|
| Engine, EN574/575 and EN582 tests | 42, 31 and 8, all OK |
| All 8 tester runs (stamp d0/sx, score d0/count/stamp/score, recompute d0/sx) | All 8 outputs byte-identical to the tester's files. Seven are committed; the Day-0 stamp calibration is local |
| Second calculation | 0 mismatches on D0 and SX |
| Freeze | Hash matches the brief. The scorer rechecked every frozen file and the runtime, including the four governing documents. No frozen script changed after `ea4179e2` |
| Engine and EN574 folder | Unchanged since `5c9e247f`, so I did not rerun the parity gates |
| Seal | The new scripts contain no archive path, C1 date, prospective flag or network call. They select only SX and D0 |

**Causality:** U(t-1) is used at clock t, and setups use data up to t-1. The reference close is the first minute bar ending at or after the cue. Later prices enter only the outcome.

## Independent recomputation

My code imports no study or engine code and reads raw rows from the 63 hash-checked SX snapshots. The plan is ambiguous about which dates draw a placebo shift, so I followed the frozen rule: dates with a cue.

| | IEEE (mine = reported) | Exact paise (mine = reported) |
|---|---|---|
| T | +0.0472 | +0.0487 |
| Placebo p | .3609 | .3559 |
| T without top two | -0.0031 | -0.0014 |
| T_pb | +0.0582 | +0.0609 |
| t; positive dates | 0.45; 30/57 | 0.47; 30/57 |
| 2025 T / T_pb | -0.062 / -0.047 | -0.062 / -0.047 |
| 2026 T / T_pb | +0.102 / +0.111 | +0.104 / +0.115 |

- **Per date:** every T value matches exactly and every T_pb value to 2e-16. All probes and strikes match under both readings.
- **Counts and stamps:** 1,204 / 876 / 412, cue dates 19 + 38, and both stamp tests all match.
- **Secondaries:** every row in the SENSEX.md table matches, including those `recompute582.py` skips. Exact paise changes 6 returns on 6 dates.
- **Parity and plain moves:** 7,207 minute ends, median 3.75, median absolute 15.34, agreement 400/412, T +0.027 signed by the index. Plain moves are 52.9% positive with mean -0.63.
- **D0 and T1:** T, t, without-two, T_pb, positive dates and the T1 side values match their receipts. D0's .0068 is the documented 5,000-draw value; this batch's 10,000-draw run gives .0056.

## Your five challenges

1. **Order and gates:** correct.
   - Commit and file times run: stamp (a) 09:03, freeze commit 09:12:43, count 09:13, stamp (b) 09:14, gate commit 09:14:25, score 09:15. Timestamps support this order but cannot prove nothing was computed unrecorded.
   - The complete-minute definition, pooling, 1e-9 tolerance and 300-minute end floor follow G1 and B2. B1 was not engaged.
   - All 935 incomplete minutes also match under the start reading. They are not gated.
2. **Stamp (b) window:** sound. It was inherited from EN575 and fixed before the test ran. I tried no other window.
3. **Count and verdict rule:** neither departs from A1. G4 keeps IEEE primary, both counts are 57, and G2 closes the line on an arithmetic disagreement.
4. **SENSEX specifics:** none is wrong.
   - The smallest setup ATR at any probe is 7.6 points, so the 0.05 minimum buffer never binds.
   - The chosen strike is within 49.8 points of the open.
   - All 63 dates carry lot 20 and a 5-paise tick. The paid population matches using the declared fee proxy; I did not check the lot or fees against an outside source.
5. **Wording:** no material overstatement or understatement.
   - "Counts against a Day-0-size effect" is fair: +0.453 is about 3.9 standard errors above the result, and A1's pass odds were 75-96%.
   - The T1 side split is quoted correctly and is labelled not a rule.
   - The closure wording follows G2. G7 is not triggered because EN576 never opened.
   - 2025-10-16 does stop early: its last option row is 09:44:01.

## Cosmetic notes (not defects, not changed)

- SENSEX.md gives the upper end of its rough range as +0.25. Unrounded it is +0.2551, so +0.26. The +0.25 comes from using SE "about 0.10", and no conclusion changes.
- A1 says 1,440 one-second minute labels. The data hold 1,445 because some dates have an extra label. The 510 complete minutes agree.

## Not checked

- C1, reserved or unknown-exposure dates, and T1 raw data (I compared T1 with its receipt only).
- Any order, fill or money, because none exists in this batch.
- The engine parity gates and the one-off planted-error check (`planted.py`).
- Vendor data correctness beyond the snapshot hashes.

## Open questions for the owner

1. Do you accept closure of the S1 line for this round? A1 already requires it. Any later S1 pricing needs a new registration, and C1 remains unspent.
2. Should the G6 sealed-date safeguard be built now, as standalone work? It is not built, and the frozen `sessions574.py build` can still copy a C1 date.
