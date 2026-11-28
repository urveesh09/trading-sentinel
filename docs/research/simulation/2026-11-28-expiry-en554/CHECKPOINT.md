# EN554-EN563 execution checkpoint

Resumable record. Dev: C:/Users/Urveesh/Desktop/trading-sentinel, branch
codex/production-correction-hedge-p0, base HEAD 4e3552be. Production is
read-only and was not touched. No push, deploy, download, export, broker call
or reserved-outcome read. One exposed received-depth expiry (NIFTY
2026-11-17) is the only money lane. No successor or qualification.

## Status

- [x] Foundation, parity, count-only, receipts, money freezes, results.
- [x] Attribution, delivery manifest, determinism replay.
- [ ] family-validator verdicts, in batches A-D (next section). No family is
  validated yet.

## Batches and validation status

Rule change (commits 25d8f608 and 18f005fb, 2026-11-28 14:52): family-tester
works in batches of at most three families per run, runs the validator once
per batch (at most two passes), records the batch here and stops; the
controlling session starts a fresh tester for the next batch. The tester role
stays at effort xhigh. Reason: the single-session run that produced
1a3d0c76..58d17c72 averaged about 400k tokens of context per call (peak about
660k) and used up the owner's 5-hour limit. That run was stopped. All ten
families were already implemented, scored and committed by it; the batches
below only validate them. Nothing is re-implemented or re-scored.

Earlier validator attempts, as reported by the controlling session: one ended
at the 5-hour limit and its resumed run was stopped. Neither returned a
verdict. They are not resumed and do not count toward a batch's two passes.

| Batch | Scope | Commits |
| --- | --- | --- |
| A | shared foundation, parity, counts, freezes, reference, EN555, EN556, EN557 | 1a3d0c76, 58eec6a2, 156a87af, 7ea67061, dd43eaf2, 8b9e6ef4, 0314128b, bd57d251 |
| B | EN558, EN559, EN560 | 3f2143f9, 4e5ab71d, ac183ab4 (their counts and freezes sit in 156a87af and 7ea67061) |
| C | EN561, EN562, EN563 | b0c651b8, 6037ca85, 81302e38 (EN561-EN562 counts and freezes sit in 156a87af and 7ea67061) |
| D (last) | EN554 registration, attribution, delivery manifest | 5943927a, 58d17c72 |

D goes last because EN554's secondary roster depends on the A-C dispositions.

| Item | Validation status |
| --- | --- |
| Shared foundation, parity, reference (batch A) | validation pending (batch A in progress) |
| EN554 | validation pending (batch D) |
| EN555 | validation pending (batch A in progress) |
| EN556 | validation pending (batch A in progress) |
| EN557 | validation pending (batch A in progress) |
| EN558 | validation pending (batch B) |
| EN559 | validation pending (batch B) |
| EN560 | validation pending (batch B) |
| EN561 | validation pending (batch C) |
| EN562 | validation pending (batch C) |
| EN563 | validation pending (batch C) |

Only a PASS or FIXED verdict changes a row.

## Commits (in order)

| Commit | Content |
| --- | --- |
| 1a3d0c76 | foundation freeze: adapter, source/serialization, book, audit, witness, harness, 28 tests, RULES.md (262 bound files) |
| 58eec6a2 | parity receipt |
| 156a87af | count-only receipts EN555-EN562 and second-path count check |
| 81302e38 | EN563 count-only receipt (integration SUPPORT_BLOCKED) |
| 5943927a | EN554 registration only (money DATA_BLOCKED) |
| 7ea67061 | per-family money freezes |
| dd43eaf2 | shared plain-retest reference (12 records) |
| 8b9e6ef4 | EN555 results (+ verify554.py v2) |
| 0314128b | EN556 results |
| bd57d251 | EN557 results (B only; C alias) |
| 3f2143f9 | EN558 results and descriptive decomposition |
| 4e5ab71d | EN559 results |
| ac183ab4 | EN560 results |
| b0c651b8 | EN561 results |
| 6037ca85 | EN562 results and miss classification |
| next commit | attribution.json, deliver554.py, delivery554.json (see git log) |

The EN556 commit also carried the EN557 checkpoint rows (shared checkpoint
file); EN557 result files are only in bd57d251.

## Runtime and repeat commands

C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe (3.11.9; numpy 1.26.4
resolved through the venv .pth to python-engine/winvenv site-packages, bound
in the freezes), OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1, always
-B -W error::RuntimeWarning, from this folder:

    python -m unittest test554          # 28 OK
    python harness554.py                # 17 / 17
    python deliver554.py verify         # manifest, freezes, blobs, coverage
    python deliver554.py replay         # re-runs every score and audit (~4.5 min)

Original stage order: study554.py freeze-foundation (once), parity, count
EN555|EN556|EN557, countcheck554.py, witness EN558..EN561, harness, ledger,
register, freeze-family <F>, score <F>, study554.py verify REF,
verify554.py <EN55x..EN562>, study554.py compare, decompose558.py,
misses562.py, deliver554.py seal.

Ancestor checks (run 2026-11-28, all pass): in 2026-11-28-expiry-en553,
`-m unittest test49` (6), `deliver49.py verify` (10 commits, 5,664 orders),
`witness49.py` (48/48/48 = 144 witnesses); in 2026-11-28-expiry-en516,
`tests46.py` (95); check_agents.py on packet-r2/claude-review-r2 (10
families, proposal hash 5db3913c...). Atlas rebuilt: 315 modules, no change.

Key artifact SHA256 (working bytes, LF): RULES.md ccc3da29..., foundation-
freeze.json bb6fe190..., parity.json 3f75dc6b..., attribution.json
d9c7cf64... delivery554.json binds every result and receipt file by Git blob.

Evidence inputs (read-only, existing): the November 17 packet under
2026-11-18-expiry-en41/_local (path in received43.json) and
~/sentinel-operations/tr01-export-20261118/2026-11-17/{instruments.jsonl,
manifest.json}; SHA256 54f6bcf9..., 2c4fbf47..., 3ea0a7ad... (identical to
the accepted EN553 entry freeze). Dev edits did not touch any ancestor file.

## Parity (PASS)

All 48 rows of the accepted EN527-Q.json (break, retest, retest_bid and
opposites; both arrivals, sizes, both archived fee arms) rebuilt byte for byte
(SHA256 22f095632f38fc46...). Preflight witnesses identical. The ported
confirmed-boundary exit reproduced the archived EN541 EN527 outputs (96
decisions, 96 paired books, 16 whole books). Ancestor audit and new audit
each reconciled 460 orders. Serialized episode fields equal an independent
raw-array reconstruction (26 breaks, 20 returns) and 48+48 archived
break/retest cue and buy rows. Disclosure: the pre-freeze parity smoke printed
raw reclaim and band state counts (13, 24) after RULES.md was written; no
definition changed afterwards.

## Dispositions

| Family | Disposition |
| --- | --- |
| EN554 | registration only; money DATA_BLOCKED |
| EN555 | money-tested (B, C) |
| EN556 | money-tested (one dedup arm; gate passed in both arrivals) |
| EN557 | money-tested (B only); C count-only stop ALIAS_REUSE of A |
| EN558 | money-tested (ATM, ITM1) |
| EN559 | money-tested (C); B reused from EN541, not re-priced |
| EN560 | money-tested (B, C) |
| EN561 | money-tested (B, C) |
| EN562 | harness passed, then money-tested (12 phases) |
| EN563 | count-only collision ledger; integration SUPPORT_BLOCKED |

Budget used: 23 new policies + 1 reference = 24 policies, 288 whole-book
records (limits 24 new, 300). Paired cohorts indexed separately. Study files
about 9MB (limit 100MB).

## Count-only evidence (base fee unless stated)

| Arm | Counts | Gate |
| --- | --- | --- |
| EN555-B reclaim | 26 breaks, 20 returns, 13 reclaim cues; 7 returns never reclaimed, 6 runaways never returned (B misses them); A-to-B lag 1.0-32.0s (13/13 after A's 0.25s arrival, 11/13 after 3s); one-lot support 7 / 3 | ACTIVE |
| EN555-C band | 24 cues, 16 before the return, 6 on episodes without return; lag from break 0.5-77.2s; support 12 / 12; in 16 episodes the first in-band receipt lacked the witness (a first-in-band-only reading would give 10 cues; the rule was fixed before counting) | ACTIVE |
| EN556 | 26 emitted breaks form 5 excursions; 6 funded retests span 3 (4 in one adaptive one-lot book); dedup would remove 3 funded buys in every base book (2 in that adaptive book); restart identical at 5 splits; only generator-emitted breaks are labelled [C5] | ACTIVE |
| EN557-B | 14 of 20 limits tighten; one 3s one-lot support lost | ACTIVE |
| EN557-C | 48/48 admitted intents (8 base+adaptive books) and 40/40 one-lot cue-delay pairs give the same packet or non-fill as the 2s TTL | ALIAS_REUSE:A |
| EN558 | ATM and ITM1 selectable on 20/20 retest episodes; support 16/15 and 17/16; 4 ITM1 one-lot/full aliases, 0 ATM | ACTIVE |
| EN559-C | level looser than the return price on 48/48; 25 of 40 old confirmed triggers lie between return price and level; differs from B on 33, from C0 on 32 | ACTIVE |
| EN560 | B 23 requests (17 reclaimed, 8 exited first); C 8 requests (15 value not damaged) | ACTIVE |
| EN561 | level never reached before a fill; 23/48 post-fill crossings; B and C differ from C0 on 23 | ACTIVE |
| EN562 | harness 17/17; per-cue (account-independent): 1s phases 3 of 20 above the ceiling, 10s phases 2-6; none expired or stale | ACTIVE |

## EN563 collision ledger (count only)

All four base retest books use the sixth shared intent at 13:43:38.351. P21's
only November 17 intent (14:00:01, NIFTY 25500 CE, ceiling 17.45, one lot) is
displaced by the shared six-intent cap alone: no position, no cooldown, room
6,366-9,505 rupees against a 1,181.96 claim; no overlapping claim windows.
P21 standalone (archived) filled at 14:00:01 / 14:00:04 and sold at 14:13.
Twelve more retest cues followed the sixth intent. No combined book or money.
Integration needs two new funded Q dates and a frozen P21 adapter.

## EN554 registration

EN554-REGISTRATION.md/.json. Primary retest+C0 one lot minus first break per
date and arrival. Secondary members: first break, retest_opposite [C2], full,
pure+5, adaptive+5, EN555-B/C, EN557-B, EN558-ATM/ITM1, EN559-C, EN560-B/C,
EN561-B/C. Excluded: EN557-C (alias). EN556 and EN562 are not EN554
secondaries. Eligibility: position 1 = 2026-11-23 (reserved)
RESERVED_AWAIT_OWNER, batch suspended; position 2 = 2026-12-01 not yet
occurred; 0 of 10 eligible. No committed received-quote receipt lists 11-23;
no acquisition or export folder was searched.

## Money results (rupees; base fee; 0.25s / 3s)

Reference plain retest (reused): one lot 1,961.45 / 1,968.08; full 11,023.39
/ 9,607.01. +5: one pure 1,901.45 / 1,908.08, adaptive 1,560.85 / 1,908.08;
full 10,963.39 / 9,547.01 both. Controls (archived): first break one 499.19 /
-289.97, full 6,445.76 / -1,989.39; retest_opposite one -1,933.76 / -996.48,
full -7,796.73 / -5,977.62.

| Arm | one lot | full size | +5/order (one; full) | against reference |
| --- | --- | --- | --- | --- |
| EN555-B | -16.17 / 517.72 | -2,203.62 / 2,123.04 | one pure -76.17 / 487.72, adaptive -63.20 / 487.72; full pure -149.68 / 2,093.04 (1 intent refused), adaptive -2,126.51 / 2,093.04 | below in every base book |
| EN555-C | 1,625.95 / 1,564.62 | 12,117.14 / 14,749.69 | one pure 1,565.95 / 1,504.62, adaptive 1,611.36 / 1,504.62; full 12,057.14 / 14,689.69 both | one lot below, full above |
| EN556 | 1,093.54 / 1,242.72 (5 buys) | 6,444.22 / 7,381.51 | one pure 1,043.54 / 1,192.72, adaptive 975.42 / 1,144.06; full 6,394.22 / 7,331.51 both | below in every base book |
| EN557-B | 1,961.45 / 1,968.08 | 11,333.61 / 8,054.98 | one pure 1,901.45 / 1,908.08, adaptive 1,560.85 / 1,908.08; full 11,273.61 / 8,004.98 both | one lot identical; full +310.22 / -1,552.03 |
| EN558-ATM | 2,296.20 / 2,800.28 | 7,136.43 / 6,682.77 (max 4 lots) | one pure 2,236.20 / 2,740.28, adaptive 2,236.20 / 3,743.72; full 7,076.43 / 6,622.77 both | one lot above (more premium), full below |
| EN558-ITM1 | 1,842.06 / 1,777.17 | 2,913.98 / 3,173.66 (max 2 lots) | one 1,782.06 / 1,717.17 both; full 2,853.98 / 3,113.66 both | below at both sizes |
| EN559-C | 872.60 / 866.24 | 7,535.48 / 6,689.94 | one 812.60 / 806.24 both; full 7,475.48 / 6,629.94 both | below in every base book |
| EN560-B | 1,118.06 / 1,121.33 | 8,121.36 / 7,216.68 | one 1,058.06 / 1,061.33 both; full 8,061.36 / 7,156.68 both | below in every base book |
| EN560-C | 1,815.47 / 1,841.44 | 12,318.79 / 11,537.36 | one 1,755.47 / 1,781.44 both; full 12,258.79 / 11,477.36 both | one lot below, full above |
| EN561-B | 2,042.55 / 2,269.75 | 12,457.13 / 14,005.56 | one pure 1,982.55 / 2,209.75, adaptive 1,641.95 / 2,209.75; full 12,397.13 / 13,945.56 both | above in every base book; one campaign |
| EN561-C | 1,732.88 / 1,830.34 | 10,005.75 / 10,829.08 | one pure 1,672.88 / 1,770.34, adaptive 2,222.50 / 1,721.68; full 9,945.75 / 10,769.08 both | below in 3 of 4 base books |

No unresolved lots in any record. Maximum modeled reserved risk 9,987.20 of
10,000. Largest purchase 15 lots (no ticket or lot clamp). Adaptive totals are
not monotone: changed fee thresholds change paths (EN561-C one lot 0.25s and
EN558-ATM one lot 3s are higher than base). Broker charges are an
unverified proxy.

### Per-family reading

- EN555: reclaim paid more than plain retest on all 7 common one-lot episodes
  at 0.25s (reset cohort common net -540.48 vs 306.87). Band touch was dearer
  on 7 of 10 common episodes at 0.25s (6 at 3s) and netted less on them
  (1,553.17 vs 2,494.61; 1,459.44 vs 1,774.43); its full-size gain is a
  size/path effect. Neither overturns EN30's fresh null.
- EN556: one-lot 0.25s dedup removes winners +641.15 and +560.15 and loser
  -311.98, adds +200.08 and -178.67; 11 cues refused as consumed. It corrects
  independence (six campaigns, three excursions).
- EN557: B never bought one lot cheaper (six identical one-lot buys; reset
  cohort same price on all 17/16 common fills, one losing 3s fill -174.81
  missed). Plain-retest cohort: break ceiling minus decision ask 0.00-3.15
  (median 0.70); decision ask minus VWAP median 0.00 (0.25s) and +0.10 (3s;
  7 of 17 paid above the decision ask, worst 0.25).
- EN558: expression, not edge. Reset-cohort mean one-lot premium about
  2,177 (ATM) and 4,124 (ITM1) vs 953 rupees; whole-book one-lot premium
  deployed about 2.0x and 3.8x; peak reserved risk 1.6-1.8x and about 3x.
  Net per 100 premium, one-lot 0.25s: OTM 28.6, ATM 17.1, ITM1 7.2; full:
  26.5, 16.5, 7.8; all-cue cohort 0.25s / 3s: OTM 8.8 / 5.0, ATM 8.6 / 8.6,
  ITM1 6.5 / 6.7. Crossing costs are small next to the option mid change.
- EN559 paired identical buys against C0: C one -1,067.19 / -1,125.58, full
  -2,877.21 / -2,569.05 (2 losses saved, 2 recoveries cut per book); reused
  EN541 B: one -1,693.24 / -1,514.83, full -6,717.82 / -4,774.80 (3 cut).
  C mainly spares the first winner that B cut. All 16 non-exits of 48 frozen
  purchases never saw an index receipt beyond level C (no missing-quote holds).
- EN560 paired: B one -976.37 / -885.54, full -4,664.52 / -3,791.95 (1 loss
  saved, 2 recoveries cut). C one +214.09 / +207.60, full +1,998.16 /
  +1,842.46 from exactly one purchase per book (the 13:27:49 stopped-out put).
  With EN555-B: one reclaim premise, below plain retest as entry and as exit.
  No unknown or not-applicable deadline states occurred.
- EN561 paired: B one +81.10 / +301.67, full +1,433.74 / +4,398.55; C one
  +677.95 / +937.45, full +3,201.59 / +6,182.61 paid for by cut winners
  (negative deltas -677.94 / -441.15 one, -4,933.75 / -2,283.60 full). Without
  its largest campaign B trails the reference without its largest in all four
  base books; C is then negative in all four. Median hold C about 480s vs
  about 205s. Concentration and duration, not a predictive edge.

### EN562 phases (median / worst across the group's phases; reference in brackets)

| Group | one lot 0.25s ; 3s | full 0.25s ; 3s |
| --- | --- | --- |
| 1s, 2 phases | 1,956.60 / 1,948.47 [1,961.45] ; 1,950.19 / 1,932.31 [1,968.08] | 10,369.85 / 9,826.69 [11,023.39] ; 9,522.47 / 9,437.93 [9,607.01] |
| 10s, 10 phases | 1,906.16 / 1,234.68 [1,961.45] ; 1,370.61 / 1,255.20 [1,968.08] | 9,507.11 / 3,105.79 [11,023.39] ; 4,209.23 / 2,235.28 [9,607.01] |

+5 (median / worst): 1s one pure 1,896.60 / 1,888.47 and 1,890.19 / 1,872.31,
adaptive 1,546.27 / 1,538.14 and 1,890.19 / 1,872.31; 1s full 10,309.85 /
9,766.69 and 9,462.47 / 9,377.93 both. 10s full pure 8,729.24 / 3,055.79 and
4,169.23 / 2,185.28 (4 intents refused at the higher reserve across phases),
adaptive 9,447.11 / 3,055.79 and 4,169.23 / 2,185.28. No phase lost money.
Funded 1s 6; 10s median 6 / 5, fewest 5 / 4. 10s admitted wait median about
5s. Per reference episode, polling misses (ask above the original ceiling at
the check) and arrival non-fills each hit at most one per phase. The 3s full
fall is mostly two winners: 13:08 put (+4,006.74) lost in 7 of 10 phases (4
arrival, 3 above ceiling); 13:35 call (+2,454.70) refused busy in 9 phases
after the account path shifts. No expiry or stale loss on this tape. Exits
stayed event-driven in all arms, which favors the polled arms. No ceiling
raised. Not a live-cadence change.

## Direction diagnostic (signed index points; not money)

- Plain retest six funded: 3-4 of 6 in direction; mean about +4 (60s), +13
  (480s), +9 to +11 (C0 exit).
- All 20 retest cues, one-lot cohort (17 funded): 9 for / 7 against at 60s,
  9/8 at 480s, 9/8 (0.25s) and 7/10 (3s) at the C0 exit; mean +1.5, +3.9,
  +4.3 / +2.2. Close to a coin toss; the six-intent cap takes the first six
  cues, which pointed better on this date (EN30 caution).
- retest_opposite (archived) went against its own side on most entries; at
  equal cue clocks its index move mirrors the retest by construction, so only
  its option money and funded set add information. First break mixed.
- EN555-B cohort 5/2 at 60s but 2/5 at C0 exit (0.25s); EN555-C 7/5, 9/3, 7/5.

## Audit coverage

Every scored row passed the new independent audit and the ancestor audit49:
4,480 order rows (REF 144, EN555 386, EN556 120, EN557 272, EN558 484, EN559
336, EN560 576, EN561 576, EN562 1,586) over 986 books including cohorts;
1,509 exit decisions, route/limit cue rules, 1,920 EN562 schedule cue
dispositions and 60 dedup intents rebuilt on the second path. These checks
were written by the same agent: they are separate paths, not independent
review. `deliver554.py replay` reproduced every receipt byte for byte
(22 commands, all exit 0, about 4m18s).

## Defects and corrections

Before the foundation freeze (no scored output existed):
- harness554: two fixtures contradicted their own prices (1s expiry control
  whose call had already run above the limit; six-cap case whose ask rose one
  second after the arrival window). Expected behaviour unchanged.
- test554: deadline fixture back-dated the cue anchor; only the episode
  context is back-dated now. audit554 adds the ledger folder itself.
- Code review: EN557-C lacked an INACTIVE branch; verify re-derived frozen
  pure-fee exits at the higher fee; the direction horizon of pure rows used the
  adaptive fee. All fixed before any freeze.
After scoring started:
- money554.verify (frozen) looked up every cue's original limit in a table of
  returned episodes only; EN555-C fires on six episodes without a return, so
  verification raised KeyError after EN555-Q.json was written and before any
  audit receipt. Scorer and outputs unaffected; no frozen file edited.
  verify554.py (version 2) takes original limits from the independent break
  detection and verifies EN555-EN562. REF used the frozen verifier.
- Reporting corrections before delivery: EN555-B adaptive one-lot 0.25s is
  -63.20 (not "-76.17 both"); the EN558 guide section and commit message say
  "about 2.3 times the premium at risk"; precisely 2.3x is mean one-lot
  premium in the reset cohort, whole-book premium deployed about 2.0x and
  peak reserved risk 1.6-1.8x.

## Deviations from the frozen proposal

- Cadence arms schedule entry submission only; exits stay event-driven
  (RULES.md section 6).
- Interpretations fixed in RULES.md before counting: EN555-C witness reading;
  EN556 "funded merge" = a funded campaign whose excursion had an earlier
  admitted intent; EN557-C non-fill keeps the TTL reset; EN560 index gap >5s
  or stale index means UNKNOWN; EN561 crossing definition.
- Verification version 2 added after scoring (above).
- Descriptive additions after scoring, from saved fills only:
  EN558-decomposition.json and EN562-misses.json.
- Per-family narrative .md files were not written; dispositions live here and
  in JSON receipts.
- Reference base and adaptive records are stored as hashed reuse pointers.

## Not done and not verified

- No new-date or reserved-date data; whether received depth exists for
  2026-11-23 was not established.
- No actual broker charges, queue position, impact or measured latency.
- No P21 quote adapter or integrated book; no trade-second analogue.
- EN556 and EN562 restart checks cover tracker and scheduler state, not a
  restart in the middle of an open campaign.
- Independent review: see Validator.

## Validator

**No verdict for any family.** Batch A's relay run (session
17ef027c-d6dd-43d5-a016-3f47a6ee531e, claude-opus-5-5, run folder
`%TEMP%\delegate-relay\trading-sentinel-2026-11-28T09-43-19-026Z-1932`,
brief-pass1) started 15:13:19, logged its last event 15:25:39 (53 model calls,
peak context 154k) and left no result.json; no relay process existed at 15:27
and the batch A tester was no longer listed. Cause not established. Without
result.json the requested --autocompact value is unconfirmed. Earlier
validator attempts also ended without a verdict. Batches B-D were not started
and wait for the owner (usage concern).

## Controller checks (2026-11-28; not a validator verdict)

Run by the controlling session after the lost relay:

- test554 28 OK; harness554 17/17; `deliver554.py verify` OK;
  `deliver554.py replay` 22 commands exit 0, committed receipts reproduced
  (15:28:55-15:33:14), tree unchanged. This is the tester's own code, so it
  shows repeatability, not independence.
- `controller_checks/` imports no study module. Run
  `reference_check.py`, `first_quote_check.py` and
  `independent_money_check.py` with `python -I -B`. They read the committed
  ledgers, the accepted EN527-Q.json and the raw November 17 received depth:
  328 whole books (280 here, 48 EN527 reference/controls), 3,610 orders.
  Checked: fill at the recorded packet and best levels in displayed size,
  frozen arrival delay, buy within 2s, lot/tick, no reused displayed level,
  one position, sold by 15:14, cash/net/50% sweep recomputed, buy exposure
  equal to ledger risk, at most six intents, and (over 1,805 buys and 1,805
  sells) no fill passing over an earlier two-sided quote after arrival with at
  least one lot (buys at or below the recorded limit). No discrepancy. The
  highest post-purchase exposure recomputed was 9,974.45. The 280 study books'
  own risk_peak field, which includes pending orders and was read, not
  recomputed, is at most 9,987.20.
  All base-fee headline net figures for the new arms, reference and first-break
  and opposite controls reproduce.
- The checker's first run flagged one buy at 10,049.45. That was a checker
  bug (the +5 stress sell-fee reserve applied to a base arm). The ledger's
  9,974.45 is correct.
- Not covered: whether cues and exits follow the frozen rules using only
  earlier data; fee amounts (taken from ledgers, unverified proxy); count
  gates; EN554 registration; EN563 ledger; stress-arm table values; the
  EN555-C reading (24 cues, about 10 first-in-band-only); verify554.py v2
  strictness; the EN562 event-driven-exit reading.

## Running processes

None.

## Recovery

Each stage refuses to run unless earlier receipts are committed and frozen
hashes match. Receipts are immutable (the writer refuses different content).
Never edit a frozen file or an emitted receipt; add a versioned freeze and
keep the rejected output. Rollback is a later superseding study; no runtime,
broker or capital change exists to roll back.
