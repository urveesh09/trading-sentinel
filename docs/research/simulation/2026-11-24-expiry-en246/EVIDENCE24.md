# Evidence and interpretation contract

## What was implemented

EN246–EN260 define100 primary cells and366 controls/references. The candle score supports92
primary cells across14 families. EN259's8 cells require actual execution/queue evidence; the
existing Nov17 export supports a separately frozen intention-level depth diagnostic,not a full
entry-style portfolio comparison. Unsupported is never reported as a zero-profit strategy.

The engine is a versioned,isolated research copy. Old references reproduce21 archived complete
records exactly,including matched wallet and delay arms. This checks backward compatibility;it
does not prove market realism. Runtime E03.2,normal F&O and Production were not changed.

## Distinct cohorts

- Old197 NIFTY and63 SENSEX sessions are already exposed development history. Native EN246
  has a minute-exact path. Other minute-compatible families are explicitly coarse analogues.
  A good analogue is a hypothesis,not evidence that the genuine second-level strategy works.
- Nov17 NIFTY is the native development expiry. Nov19 SENSEX andNov23 NIFTY first receive one
  central EN247 W10/age300 question against preselected references,then all cells become exposed
  development. Unverified prior external exposure prevents a pristine-holdout claim. Three sessions
  cannot qualify a successor. A separate chronological3-session account is not a full2026 backtest.
- Nov9 NIFTY is partial. Nov23 SENSEX is not an expiry. Neither is silently mixed into expiry results.
- The Nov17 recorder has bid/ask evidence and a matching dated65-share NIFTY lot. Candle history
  does not acquire bid/ask fidelity from sharing a date with this recorder. Other historical runs
  retain normalized contract/fee assumptions;fully dated master/cost fidelity remains unavailable.

## Clocks and fills

The source candle is treated as starting at c;information is available c+2s because receipt/label
uncertainty adds an extra interval. Earliest execution is a genuinely observed candle starting at
least one second after the decision. Age-tagged as-of features are not executable observations.
All new native hold/confirmation windows use elapsed seconds/minutes,never a seconds row count
as a minute count. Completed-minute context is separate from native5s entry timing. Native ER
context was retained as a control after an availability-only pre-money check found it inactive.

The candle fill model uses inherited spread/adverse assumptions and20% volume participation. That
fraction is not evidence of exchange liquidity. Delayed,capacity,spread,outage and no-exit arms are
model stresses,not reconstruction of a broker's actual fills. Unknown queue position and order
acknowledgements cannot be recovered from OHLC or displayed depth. The depth supplement's original
timing bug is preserved and invalidated in DEPTH_ERRATA24.md;only its versioned correction is usable.

## Money and inference

All results are modeled paper rupees after modeled charges. Initial wallet30000;aggregate daily
premium-plus-fee commitment at most10000,subject to cash/reserves. Permission to lose10000 is a
ceiling,not an instruction to allocate it every day. Filled premium remains committed for the day;
sale proceeds/unrealized gains do not replenish admission headroom. Exits remain active during
entry halts. Legacy and protected22000/0.25 controllers are matched but separate experiments.
The precise fee reserve is full buy fees plus one fixed sale fee per lot. Variable sale charges are
deducted from,and cannot exceed,sale proceeds. See WALLET_AUDIT_NOTES24.md for the independent proof
and preserved supplemental-checker correction;the10000 limit concerns worst possible loss capital.

Independent-session net,continuous-trading net,withdrawn vault,cash and total equity are different
quantities. A profitable sum of independently reset days can still halt in a continuous wallet.
Unresolved inventory is valued conservatively at zero premium,not sold at a fictitious price.

Single-seed random-side/thinning controls and descriptive comparisons do not establish statistical
significance. No search-adjusted confidence claim is made. The source-freeze prevents changing
rules after this score,but repeated exposure to the old cohort is not erased by a new freeze.
The NATIVE E03.2 reference retains its declared one-lot/2500-day-cap contract;new research books
can use more lots under the10000 ceiling. Its raw return is not a spend-matched forecast comparison.
Use within-family information controls and the same-ceiling P21/NO_ADD references for attribution.
At most two minute-development leads may be retained under the frozen screen;native qualification
is prohibited at this sample size. Do not promote a cell because it is the largest table entry.

## Verification scope

Mechanics/prefix perturbation and restart checks test declared contracts. The separate checker
reconstructs raw-event cash,fees,inventory,marks and wallet progression and checks selected local
signal predicates. It is not an independently implemented15-family signal generator or exchange
simulator. Fresh-process equality establishes reproducibility,not economic edge. Local archives
are checked by member-byte hashes;physical restoration into a second directory is a separate check.

No provider acquisition,broker order,Telegram send,new Production export,push or deployment is
part of this study. The only new input used is the supplied immutable archive plus the previously
authorized local recorder export. Existing unrelated working edits are preserved.
