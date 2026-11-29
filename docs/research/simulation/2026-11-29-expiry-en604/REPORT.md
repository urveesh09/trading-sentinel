# EN604–EN614: final report

**No new strategy qualifies.** One finding on activity holds up: SENSEX CROSS
is quiet mainly because of a ₹1,250 limit inside its signal. The trades added by
removing it make money only if you can buy below the price seen at the signal.

All dates had already been seen by earlier research. Expiry afternoons only,
13:00–15:00 signals. One lot, fixed exits (35% stop, +50% target, 480 s), ₹30,000
cash and a ₹10,000 shared daily allowance. Every money total is a sum of
**separate one-day books**, not one account. Amounts are rupees after modeled
fees. "Normal" buys at the next minute's open plus one tick; "strict" also never
buys below the price known at the signal. Fills come from trade bars, not quotes.

## Every family

| Family | Question | Final status |
|---|---|---|
| [EN604](EN604.md) | Is the research cache safe where we reuse it? | Bounded pass **after correction**: the first date-order test could not fail |
| [EN605](EN605.md) | Are there causal off-grid setups? | Counts accepted; every cue now checked from truncated raw rows |
| [EN606](EN606.md) | Do two-phase entries pay on NIFTY? | **Rejected** |
| [EN607](EN607.md) | Why does requiring two phases differ? | Done; mostly the waiting ([cases](ENTRY_CASES.md)) |
| [EN608](EN608.md) | SENSEX CROSS without the ₹1,250 limit | **Not qualified** |
| [EN609](EN609.md) | Is its side better than the opposite? | Yes on these dates, not enough to pay ([detail](CROSS_ATTRIBUTION.md)) |
| [EN610](EN610.md) | Register afternoon observation | Registered, **0 observations**, no intake program |
| [EN611](EN611.md) | Do E03-only extras complement P21? | **Same thing as the E03 book**; extras depend on two dates |
| [EN612](EN612.md) | Parent plus auxiliary in one wallet | **Not opened**: no auxiliary passed |
| [EN613](EN613.md) | Do extra profits rebuild capital? | **Not opened**: needs EN612 |
| [EN614](EN614.md) | Skip CROSS when the opposite option also rises | Main form changed 1 cue (not priced); stricter form **rejected** |

## Money (normal / strict)

| Book | Trades, funded dates | Normal | Strict |
|---|---|---|---|
| NIFTY one phase, 10 dates | 15, 7 | -1,264.36 | -2,229.13 |
| NIFTY two phases, 10 dates | 4, 3 | -2,743.11 | -3,346.96 |
| SENSEX with the ₹1,250 limit, 63 dates | 5, 4 | 2,109.54 | 1,625.97 |
| **SENSEX without it** | 89, 50 | **9,537.92** | **-4,941.22** |
| SENSEX opposite side | 85, 53 | -13,698.96 | -23,652.43 |
| SENSEX with the EN614 veto | 83, 48 | 6,587.75 | -7,194.11 |

## What was learned

1. **Activity:** the limit cuts SENSEX cues from 121 on 57 dates to 7 on 6 (of
   63). Removing it only adds cues; the old 5 trades are unchanged.
2. **The added trades:** 84 of them make +7,428.38 normal and **-6,567.19
   strict**, losing even before fees (-2,168). The whole book is positive in all
   8 normal-fill settings and negative in all 8 strict ones. The unanswered
   question is what price could really be bought.
3. **Side:** the chosen option beats the opposite one in every group and under
   both fills. That is a lead about direction on exposed data. It is not a
   strategy and gives no reason to flip sides.
4. **NIFTY phases:** requiring a second phase lost 1,478.75 more (normal).
   1,356.88 of that came from waiting, on three trades. Within the same day,
   episodes that get a second vote look ordinary (too few to prove it).
5. **P21 plus E03:** all 25 P21 cues are among E03's 37, so this fallback is
   just E03. Its extra entries lose without their two best dates.
6. **Opposite-premium veto:** it removed trades that made money on net.

## What this session checked, and what it fixed

A different session built and scored these families. This session added the
checks below. They are one author's checks, with **no external validator**.

| Check | Result |
|---|---|
| Money rebuilt from raw rows by separate standard-library code ([receipt](recompute604.json)) | 4,832 books, 9,920 orders, 1,296 summary fields: **0 mismatches**; one-paisa change caught |
| CROSS uses no later data ([receipt](check-cross.json)) | 369 raw cuts, 1,476 comparisons: 0 mismatches; 121/121 cues vanish without their own minute |
| CROSS equals the original rule with only the limit removed | 121/121 cues and contracts |
| NIFTY phase cues from truncated raw rows ([receipt](EN605-cue-prefix.json)) | 39/39, and 39/39 vanish without their newest bar |
| Phase episodes, second implementation ([votes](PHASE_ASOF.json)) | 39/39 cues; 55 votes all published and fresh |
| Tests | 52 engine, 13 study, 5 EN614 and 11 new tests pass |
| Checkpoint integrity before starting | 51 files, both money freezes and 136 local ledgers unchanged |

The 4,832 books include 896 EN614 books that are reused copies of CROSS, not new
trials.

Fixed or corrected here:

* **EN604's ten date-order comparisons were vacuous.** All witness dates were
  silent. Replaced and passed.
* EN605's fixed prefix checks mostly expected no cue and missed 5 of 39.
* Registered work that had not been done: the EN607 label diagnostic, the EN608
  common-entry comparison, EN609's split by the old limit, per-vote records and
  a nested-cache test. All done; no verdict changed.
* My own `PHASE_ASOF` receipt first described a per-bar coverage minimum that
  does not exist. A bar needs only one source row. The votes now record it:
  index bars hold at least 56 one-second rows, futures bars as few as 23.

Earlier-session notes that still apply: the original money verifier crashed on
two attribute names and was run through a documented wrapper
(`verify604_v2.py`); 4 of its 16 fresh-process reruns compared empty books.

## Not done, on purpose or for lack of data

* Native P21 management with an added auxiliary (paid adds) was not built: no
  auxiliary qualified.
* No 1-second or quote-depth money lane: no complete option chain at that
  resolution for these dates, and no SENSEX quote study was authorized.
* No broker fee attestation, volume-unit check, queue or latency measurement.
* No reserved or sealed date was priced. No download, export, live book, push
  or deployment. Runtime code, settings and Production are unchanged.

## Decisions for the owner

1. **SENSEX buy price (recommended next).** At each of the 121 frozen cue times,
   what did a real ask and its quantity look like? This needs synchronized
   SENSEX quote data that is already held or separately authorized. If it is not
   available, the right answer is "data blocked", not another filter. Fix the
   test before looking: the same cues, no new filter.
2. **Forward observation.** EN610 is only a record. Counting new expiry dates
   needs an intake program frozen first and authorized data.
3. **Independent validator.** Not run in this session. Run it before relying on
   any of this for a runtime decision.
4. **Older cache users** remain unaudited ([impact list](CACHE_IMPACT.md)).

Do not, from these results: remove the ₹1,250 limit in anything live, flip the
side, select 2025, wait for a second phase, or search new thresholds on these
dates.

## Files

Rules: [plan](PLAN.md), [afternoon amendment](AMENDMENT_A1.md),
[EN614 plan](EN614-plan.md). Evidence: [entry cases](ENTRY_CASES.md),
[phase votes](PHASE_ASOF.json), [cache](CACHE_IMPACT.md),
[CROSS attribution](CROSS_ATTRIBUTION.md), collisions ([EN612](EN612.md)),
cash paths ([EN613](EN613.md)), [manifest](DELIVERY_MANIFEST.json),
[checkpoint](CHECKPOINT.md). The earlier stop record and its handovers stay as
written: [developer](INHERITANCE_EN604_614.md), [planner](PLANNER_HANDOFF.md),
[manifest at the stop](CHECKPOINT_MANIFEST.json).
