# EN554-EN563 execution checkpoint

Resumable record. Dev: C:/Users/Urveesh/Desktop/trading-sentinel, branch
codex/production-correction-hedge-p0, base HEAD 4e3552be. Production is
read-only. No push, deploy, download, export, broker call or reserved read.

## Runtime and commands

C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe (3.11.9, numpy 1.26.4
resolved through the venv .pth to python-engine/winvenv site-packages), with
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1, from this study folder:

    python -B -W error::RuntimeWarning -m unittest test554
    python -B -W error::RuntimeWarning study554.py freeze-foundation   (once)
    python -B -W error::RuntimeWarning study554.py parity
    python -B -W error::RuntimeWarning study554.py count EN555|EN556|EN557
    python -B -W error::RuntimeWarning study554.py witness EN558|...|EN561
    python -B -W error::RuntimeWarning study554.py harness | ledger | register
    python -B -W error::RuntimeWarning study554.py freeze-family <F>
    python -B -W error::RuntimeWarning study554.py score <F>
    python -B -W error::RuntimeWarning study554.py verify <F>
    python -B -W error::RuntimeWarning study554.py compare

Evidence inputs (read-only, existing): the November 17 packet under
2026-11-18-expiry-en41/_local (path from received43.json) and
~/sentinel-operations/tr01-export-20261118/2026-11-17/{instruments.jsonl,
manifest.json}. Hashes are in foundation-freeze.json settings.

## Status

- [x] Revalidated HEAD 4e3552be, branch and 273 pre-existing dirty paths
      against the owner's snapshot (all identical at start).
- [x] Planner claims re-run: tests46 95 OK, test49 6 OK, deliver49 verify
      (10 families, 5,664 order rows), witness49 144 retest witnesses,
      packet checks for R1 and R2.
- [x] New adapter, serialization, dispatcher, audit, witness, harness and
      tests written (27 new tests pass). Pre-freeze parity smoke: 48 EN527
      rows byte-identical. The independent reconstruction printed raw reclaim
      and band state counts (13, 24) during that smoke, after RULES.md was
      fixed; no definition changed afterwards.
- [x] Foundation freeze committed: 1a3d0c76 (262 bound files).
- [x] Parity PASS (parity.json, committed next): 48 EN527 rows byte
      identical (sha256 22f09563...), preflight identical, EN541 exit port
      96 decisions / 96 paired / 16 whole books identical, 460 orders on
      both audits, independent source reconstruction (26 breaks, 20
      returns) and 48+48 archived cue/buy parity; test49 6, tests46 95,
      deliver49 verify 5,664 rows, witness49 144 witnesses.
- [x] Parity commit 58eec6a2.
- [x] Count-only receipts, witnesses and harness (shared count-only commit).
      countcheck554.py rebuilt them through the second path: 13/24 EN555
      cue clocks, 26 EN556 labels, 20 EN557 limits, 20+20 EN558 route cues,
      240 EN559-561 decisions (no sale priced), 240 EN562 phase rows.

## Count-only dispositions (November 17, base fee unless stated)

| Arm | Counts | Disposition |
| --- | --- | --- |
| EN555-B reclaim | 26 breaks, 20 returns, 13 reclaim cues; 7 returns never reclaimed, 6 runaways never returned; A-to-B lag 1.0-32.0s (13/13 after A's 0.25s arrival, 11/13 after 3s); one-lot support 7 / 3 | ACTIVE |
| EN555-C band touch | 24 cues, 16 before the return, 6 on episodes with no return; lag from break 0.5-77.2s; support 12 / 12; in 16 episodes the first in-band receipt lacked the witness (the stricter first-in-band-only reading would give 10 cues) | ACTIVE |
| EN556 dedup | 26 emitted breaks form 5 excursions; 6 funded retests cover 3; dedup removes 3 funded buys in every base book; restart identical at 5 splits | ACTIVE |
| EN557-B tight limit | 14 of 20 limits tighten; one 3s one-lot support lost | ACTIVE |
| EN557-C first packet | 48/48 admitted intents (8 books) and 40/40 one-lot cue-delay pairs identical to the 2s TTL result | ALIAS_REUSE:A, no money |
| EN558-ATM / ITM1 | selectable on 20/20 retest episodes; support 16/15 and 17/16; ITM1 has 4 episodes where full size equals one lot | ACTIVE |
| EN559-C | level looser than return price on 48/48 purchases; 25 of 40 old confirmed triggers lie between return price and level; differs from B on 33 and from C0 on 32 | ACTIVE |
| EN560-B / C | 48 purchases: B 23 requests (17 reclaimed, 8 exited first); C 8 requests (15 value not damaged) | ACTIVE |
| EN561-B / C | level never reached before a fill; 23/48 post-fill crossings; B and C each differ from C0 on 23 | ACTIVE |
| EN562 12 phases | harness 17/17; account-independent: 1s phases 3 above ceiling of 20, 10s phases 2-6 above ceiling, none expired or stale | ACTIVE |
| EN563 | see EN563-ledger.json (separate receipt commit) | integration SUPPORT_BLOCKED |
| EN554 | see EN554-registration.json (separate receipt commit) | money DATA_BLOCKED |

- [x] EN563 receipt commit 81302e38; EN554 registration commit 5943927a.
      Count-only commit 156a87af.
- [x] Family money freezes (family-freeze-*.json): REF + 23 new policies,
      288 planned records (limits 24 new / 300). EN557-C and EN563 have no
      money freeze.
- [x] Shared reference commit dd43eaf2 (REF-Q.json; 144 audited orders).
- [ ] Scores and verification per family (one results commit each).

## Verifier correction (after scoring started)

money554.verify (inside the family freezes) looked up every cue's original
limit in a table holding only episodes that returned. EN555-C fires on six
episodes without a return, so verification raised KeyError after EN555-Q.json
was written and before any audit receipt. Scorer and outputs are unaffected.
Frozen files were not edited. verify554.py (version 2) takes original limits
from the independent break detection; otherwise it runs the same checks. It
verifies EN555 onward. REF-audit.json was produced by the frozen verifier.

## Money results (rupees, one exposed expiry; base / pure+5 / adaptive+5 in the Q files)

Plain retest reference (base): one lot 1,961.45 / 1,968.08 (0.25s / 3s);
full 11,023.39 / 9,607.01. First break (archived): one 499.19 / -289.97;
full 6,445.76 / -1,989.39. retest_opposite (archived): one -1,933.76 /
-996.48; full -7,796.73 / -5,977.62.

| Arm | one 0.25s / 3s | full 0.25s / 3s | pure+5 and adaptive+5 | notes |
| --- | --- | --- | --- | --- |
| EN555-B reclaim | -16.17 / 517.72 | -2,203.62 / 2,123.04 | one -76.17 / 487.72 both; full pure -149.68 / 2,093.04 (1 intent refused at higher reserve), adaptive -2,126.51 / 2,093.04 | below reference in every base book; on common one-lot episodes dearer on 7/7 at 0.25s; direction positive at C0 exit on only 2/7 at 0.25s |
| EN555-C band touch | 1,625.95 / 1,564.62 | 12,117.14 / 14,749.69 | one 1,565.95 / 1,504.62 pure, 1,611.36 / 1,504.62 adaptive; full 12,057.14 / 14,689.69 both | below reference at one lot, above at full size (size/path effect, not price); common one-lot episodes mostly dearer and lower net than A |
| EN556 dedup | 1,093.54 / 1,242.72 (5 buys) | 6,444.22 / 7,381.51 (5 buys) | one pure 1,043.54 / 1,192.72; adaptive 975.42 / 1,144.06 | below reference in every base book (-867.91 / -725.36 one lot; -4,579.17 / -2,225.50 full). 11 cues refused as consumed. One-lot 0.25s removes winners +641.15 and +560.15 and loser -311.98, adds +200.08 and -178.67. Corrects independence: six archived campaigns came from three excursions |
| EN557-B tight limit | 1,961.45 / 1,968.08 | 11,333.61 / 8,054.98 | one pure 1,901.45 / 1,908.08; adaptive 1,560.85 / 1,908.08; full pure 11,273.61 / 8,004.98 | never cheaper at one lot: all six admitted buys identical; reset cohort pays the same price on all 17 / 16 common fills and misses one losing 3s fill (-174.81). Full-size differences are sizing (+310.22 at 0.25s) and one added 3s non-fill that removes +1,920.72 (net -1,552.03) |
| EN557-C | no money | | | ALIAS_REUSE of A: first post-arrival packet equals the 2s TTL result |

| EN558-ATM | 2,296.20 / 2,800.28 | 7,136.43 / 6,682.77 (max 4 lots) | one pure 2,236.20 / 2,740.28; adaptive 2,236.20 / 3,743.72 | one lot above reference but about 2.3x the premium risk per lot (peak 3,680-4,090 vs 2,245-2,252); full size under equal room below reference by 3,886.96 / 2,924.24 |
| EN558-ITM1 | 1,842.06 / 1,777.17 | 2,913.98 / 3,173.66 (max 2 lots) | one pure 1,782.06 / 1,717.17; adaptive 1,782.06 / 1,717.17 | below reference at one lot and full |

| EN559-C adverse boundary | 872.60 / 866.24 | 7,535.48 / 6,689.94 | one 812.60 / 806.24 both; full 7,475.48 / 6,629.94 both | whole books below C0 reference by 1,088.85 / 1,101.84 (one) and 3,487.91 / 2,917.07 (full) |

| EN560-B deadline | 1,118.06 / 1,121.33 | 8,121.36 / 7,216.68 | one 1,058.06 / 1,061.33 both; full 8,061.36 / 7,156.68 both | below reference in every base book |
| EN560-C deadline if damaged | 1,815.47 / 1,841.44 | 12,318.79 / 11,537.36 | one 1,755.47 / 1,781.44 both; full 12,258.79 / 11,477.36 both | whole book below at one lot (-145.98 / -126.64), above at full (+1,295.40 / +1,930.35) |

| EN561-B range target | 2,042.55 / 2,269.75 | 12,457.13 / 14,005.56 | one pure 1,982.55 / 2,209.75; adaptive 1,641.95 / 2,209.75; full 12,397.13 / 13,945.56 both | above reference in every base book on identical buys (+81.10 / +301.67 one; +1,433.74 / +4,398.55 full), but one campaign: without its largest it is below the reference without its largest in all four base books |
| EN561-C no target | 1,732.88 / 1,830.34 | 10,005.75 / 10,829.08 | one pure 1,672.88 / 1,770.34; adaptive 2,222.50 / 1,721.68; full 9,945.75 / 10,769.08 both | identical buys above C0, whole book below reference in 3 of 4 (longer holds displace later entries); without largest campaign negative in every base book; median hold about 480s vs 205s |

EN562 phases (median / worst net across the group's phases, base fee, 0.25s ; 3s;
reference in brackets; never a best phase):

| Group | one lot | full size |
| --- | --- | --- |
| 1s (2 phases) | 1,956.60 / 1,948.47 [1,961.45] ; 1,950.19 / 1,932.31 [1,968.08] | 10,369.85 / 9,826.69 [11,023.39] ; 9,522.47 / 9,437.93 [9,607.01] |
| 10s (10 phases) | 1,906.16 / 1,234.68 [1,961.45] ; 1,370.61 / 1,255.20 [1,968.08] | 9,507.11 / 3,105.79 [11,023.39] ; 4,209.23 / 2,235.28 [9,607.01] |

Pure and adaptive +5 (median / worst): 1s one 1,896.60 / 1,888.47 and
1,890.19 / 1,872.31 pure, 1,546.27 / 1,538.14 and 1,890.19 / 1,872.31
adaptive; 10s full pure 8,729.24 / 3,055.79 and 4,169.23 / 2,185.28 (four
pure intents refused at the higher reserve across phases), adaptive
9,447.11 / 3,055.79 and 4,169.23 / 2,185.28. No phase lost money. Funded:
1s 6; 10s median 6 (0.25s) / 5 (3s), fewest 5 / 4. Per reference episode
(EN562-misses.json): 10s admitted wait median about 5s; misses from polling
(above the original ceiling at check) and from arrival non-fills each hit at
most one reference episode per phase. The 3s full-size fall is mostly two
reference winners: the 13:08 put (+4,006.74) is lost in 7 of 10 phases (4
arrival non-fills, 3 above ceiling) and the 13:35 call (+2,454.70) is refused
as busy in 9 phases after the account path shifts. No expiry or stale-at-check
losses occurred on this tape. Exits stayed event-driven in all arms (an
optimism for polled arms). No ceiling was raised. Not a live-cadence change.

EN561 paired identical buys (delta against C0, 0.25s / 3s): B one lot
+81.10 / +301.67 (1 winner extended, 1 recovery cut), full +1,433.74 /
+4,398.55; C one +677.95 / +937.45, full +3,201.59 / +6,182.61, financed by
cut winners (negative deltas -677.94 / -441.15 one, -4,933.75 / -2,283.60
full). No target had been reached before any fill. Duration and
concentration, not a new predictive edge. The adaptive +5 one-lot 0.25s C
book is higher than its base book because fee-sensitive stops changed paths;
that is not a better price assumption.

EN560 paired identical buys (delta against C0, 0.25s / 3s): B one lot
-976.37 / -885.54, full -4,664.52 / -3,791.95 (1 loss saved, 2 recoveries
cut). C one +214.09 / +207.60, full +1,998.16 / +1,842.46: it changes exactly
one purchase per book, the 13:27:49 put that C0 stopped out. That is one
trade of one date. Read with EN555-B: the reclaim premise was below plain
retest both as an entry (EN555-B) and as an exit (EN560-B); they are one
premise, not two confirmations. No unknown or not-applicable deadline states
occurred on November 17.

EN559 paired identical buys (base fee, delta against C0, 0.25s / 3s): C one
lot -1,067.19 / -1,125.58, full -2,877.21 / -2,569.05 (2 losses saved, 2
recoveries cut, 2 unchanged per book); reused EN541 B: one -1,693.24 /
-1,514.83, full -6,717.82 / -4,774.80 (3 cut). C mainly spares the first
campaign's winner that B cut; both cut the 48900 and 49380 recoveries. No
missing-quote holds: all 16 non-exits of 48 frozen purchases never saw an
index receipt beyond level C during the hold. Post-hoc, one-date.

EN558 decomposition (EN558-decomposition.json, added after scoring,
descriptive): net per 100 premium deployed, one-lot 0.25s whole book: OTM
28.6, ATM 17.1, ITM1 7.2; full 0.25s: 26.5, 16.5, 7.8. One-lot reset cohort
over all cues (0.25s / 3s): OTM 8.8 / 5.0, ATM 8.6 / 8.6, ITM1 6.5 / 6.7.
Entry plus exit crossing costs are small next to the option mid change. Route
gains are expression and premium, not demonstrated edge. Headroom at retest
is wider on ATM and ITM1; 4 ITM1 episodes have one-lot/full aliases.

EN557 price report (plain retest cohort, one lot, 17 fills): break ceiling
minus decision ask 0.00-3.15, median 0.70; decision ask minus VWAP median
0.00 at 0.25s (never paid above the decision ask) and +0.10 at 3s (7 of 17
paid above it, worst 0.25).
- [ ] Attribution, delivery manifest, validator.

## Pre-freeze fixture corrections (no scored output existed)

- harness554: two fixtures contradicted their own prices (a 1s expiry
  control whose call had already run above the limit; a six-cap case whose
  ask rose one second after the arrival window). Expected behaviour is
  unchanged; fixtures fixed.
- test554: the not-applicable deadline fixture back-dated the cue anchor and
  was refused by the anchor reset rule; only the episode context is now
  back-dated. audit554 now adds the ledger folder to sys.path itself.

## Running processes

None.

## Recovery

Each stage refuses to run unless the previous receipts are committed and
frozen hashes match. Receipts are immutable (write refuses different
content). Never edit a frozen file or an emitted receipt; add a versioned
freeze and keep the rejected output.
