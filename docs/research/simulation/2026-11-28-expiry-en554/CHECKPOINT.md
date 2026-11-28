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
- [ ] Scores and verification per family (one results commit each).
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
