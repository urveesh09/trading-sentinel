# EN594-EN603: why expiry days are quiet, and what more entries would cost

Developer and tester: the controlling Claude session, at the owner's request.
**No independent validator ran** (owner waived it); checks below are by the
same author. Dev research only: nothing pushed or deployed, no runtime,
engine or Production change. All dates are exposed development data.

## Answer

1. **Silence starts in the signal rule.** On NIFTY, E03.2 has no 13:00-15:00
   signal on 53 of 76 dates. Every signal with option data had an eligible
   contract, even under the old Rs 2,500 limit. Contract choice and money are
   not what keeps it quiet ([EN594](EN594.md), [EN600](EN600.md)).
2. **The rule is narrow by construction.** Efficiency fails 94% of afternoon
   minutes. Minutes with the required pullback pass efficiency 1.7% of the time
   against 8.5% without one ([EN595](EN595.md)).
3. **Whether a setup exists often depends on where the minutes are cut.**
   Moving the minute boundaries by 10-50 s gives 27 setups where the normal
   grid shows 7. 16 of the 27 appear at only one of six offsets. Polling faster
   finds nothing new ([EN597](EN597.md)).
4. **More hours find more setups, not yet a dependable edge**
   ([EN598](EN598.md)).
5. **Remembering a strong trend does not help** ([EN599](EN599.md)).
6. **SENSEX P21's quiet is written into its rule**: a Rs 1,250 one-lot limit
   inside the signal ([EN596](EN596.md)).
7. **"Add entries without touching existing trades" is not achieved by
   priority alone** ([EN603](EN603.md)).

## Families

| Family | Disposition | Main number |
|---|---|---|
| EN594 whole-day map | Done, counts | NIFTY: 23 dates signal in window, 40 only outside, 13 never |
| EN595 conditions | Done, counts | Dropping efficiency would put a signal on all 53 silent dates |
| EN596 fidelity | Done, counts | NIFTY P21 reconstructs exactly where rebuildable; SENSEX cap; cache hazard |
| EN597 clocks | Done, counts, 13 dates | 1 s, 10 s, 60 s polls identical; 27 against 7 setups across offsets |
| EN598 retimed rule | **Priced** (morning). After 15:00 not priced: 1 signal | Morning +Rs 8,273.92 (A), +Rs 1,994.76 (B); -Rs 4,836.05 (B) without two best dates |
| EN599 staged trend | **Priced** (3-minute). 1-minute adds nothing | -Rs 235.04 (A), -Rs 3,096.13 (B) |
| EN600 expression | NOT_OPENED | 0 signals that another strike would rescue |
| EN601 paid coverage | Done from frozen books | Neither route pays dependably |
| EN602 late fallback | NOT_OPENED | No route passes; the 15:00-15:03 slot holds 1 NIFTY and 1 SENSEX date |
| EN603 preservation | Synthetic only | A fallback displaces the parent buy in 6 of 9 cases |

A is one tick of slippage with a 0.25 s arrival. B also forbids buying below
the signal's price. Money is one lot, minute trade bars with modeled fees, and
an independent Rs 30,000 / Rs 10,000 wallet per date.

## The morning result, plainly

* Positive in all 16 fee and fill settings, 47 trades. It meets the
  "development lead" rule fixed before pricing.
* The profit is **12 trades from 2026 between 12:00 and 13:00** (2026 option
  data starts at 12:00). Four of them make Rs 11,356.75.
* On **2024-2025**, where the true morning could be tested, it lost: -Rs
  1,707.52 (A), -Rs 6,936.46 (B). The 12:00-13:00 hour of those years lost too.
* Without its two best dates, B is -Rs 4,836.05, so it fails the fallback gate.
* **Use it as a hypothesis for fresh dates** (12:00-13:00), not as a rule. The
  2026 profit was found by looking at a split after pricing.

## SENSEX: a finding to handle carefully

Without the Rs 1,250 limit, CROSS would signal on 57 of 63 dates instead of 6.
It is tempting and it is **not** evidence of profit. The limit is part of the frozen variant of EN166, 1 of 80,
which lost Rs 14,722.22 over 56 NIFTY trades;
its SENSEX gain came from 6 trades noticed after all 80 were scored. It also
means P21's SENSEX history rests on 6 signal dates. Nothing SENSEX was priced
here.

## What preserving existing trades requires

Taking the parent first when both signal together keeps the parent's
*signals*, not its *purchases*. A fallback can block a later parent buy through
its loss, its held, pending or unsellable position, or the six-order limit. The
only guarantee found is reserving the parent's whole allowance until it can no
longer enter, which leaves a fallback nothing before 15:00. A pre-15:00
fallback therefore needs an owner decision: a separately funded allowance, or
accepting that a later parent trade can sometimes be missed.

## What not to do next

* Do not lower the efficiency level to get more trades. Removing it turns a
  rare setup into about 22 signal minutes a day, and loosening this rule has
  not shown it was costing money.
* Do not remove the SENSEX limit from these counts.
* Do not add offsets to catch more setups; the offsets are views of the same
  prices, and none was priced.

## Possible next questions (owner's choice; nothing is started)

1. **Is the pattern real, or an artefact of minute boundaries?** A setup that
   survives most offsets would be a different, sturdier rule. This is the most
   informative open question from this round.
2. Register 12:00-13:00 as a **forward** observation with no money.
3. Decide what "do not hurt existing trades" means for the wallet.
4. Check older research that loads dates one at a time for the cache hazard.

Morning tests on 2026 or SENSEX need an option **chain** from before 12:00. The
local archives hold only one or two contracts a day then (one NIFTY date has a
partial chain), so getting it needs separate authorization.

## Checks

| Check | Result |
|---|---|
| My predicates against Production's `signal`, 52,125 minutes | 0 mismatches |
| Replay harness against EN584's retained E03.2 books | 1,216 books, 800 orders identical |
| Money rules frozen and committed before any new price | `0d1713d9` |
| Second reconstruction from raw rows, no engine code | 3,648 books, 2,848 orders, 0 mismatches (includes EN584's reference and its Rs 3,750.05); a planted one-paisa change is caught |
| Reruns into a new folder | 14 byte-identical: 12 outputs, the table and the second reconstruction (not rerun: the memory-dependent cache probe and the later coverage check) |
| Tests | 14 study, 47 engine, 8 EN584, all pass; engine and EN584 files unchanged |

**A correction I got wrong first:** after pricing EN598 I saw 1-second rows
before 12:00 and treated 2026 mornings as testable. The committed parity check
showed they hold only one or two contracts a day; nothing was priced
([EN598](EN598.md#coverage-check)).

**Mistakes found and fixed before any result used them:**

* My first shared table had other dates' signals on 9 dates (the cache hazard);
  rejected, then guarded.
* A test found that my validity check ignored sub-minute offsets; fixing it
  left the table byte-identical.
* A first synthetic wallet case never made the fallback lose; every case now
  fails the script unless it behaves as stated.

**Limits:** same-author checks; one lot on minute bars, no depth or queue;
EN597 covers 13 dates; 53 NIFTY dates have P21 saved output only; the EN306
overlap check compares order times only; older research was not audited for
the cache hazard. No market value of a sealed or reserved date was read; the
[checkpoint](CHECKPOINT.md#boundaries-kept) lists a row-count query and two
old result files that touched such dates without one.

## Where things are

| Proposal's name | File |
|---|---|
| INACTIVITY | [EN594.md](EN594.md) |
| PREDICATES | [EN595.md](EN595.md) |
| SOURCE_IDENTITY | [EN596.md](EN596.md) |
| ENTRY_CASES | [counts](EN598-599-counts.json), [results](EN598-599-results.json) |
| PAID_COVERAGE | [EN601.md](EN601.md) |
| COLLISIONS | [EN603.md](EN603.md) |
| Verification and local archive index | [verification.json](verification.json) |
| Commands and state | [CHECKPOINT.md](CHECKPOINT.md) |
