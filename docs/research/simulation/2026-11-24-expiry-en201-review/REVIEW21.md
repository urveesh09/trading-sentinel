# Independent review of the EN201 to EN210 results

Reviewed Dev HEAD `1a41937c` against freeze `edfa8cb6`. The numerical core of
the developer's report checks out under its normalized bar-execution model.
No cash, fee, inventory or sampled replay discrepancy was found. The main
findings need narrower interpretation; none establishes a qualified successor.

## What was independently checked

- The frozen source, registry, effective settings and prerequisite receipts
  still match their hashes. The score's start receipt identifies the freeze.
- All 33 focused mechanics tests pass again.
- All 294 unique score files, covering 708 indexed records, were rechecked
  using the declared independent financial reconstruction: 62,912 fee events,
  308,133 marks and 588 continuous wallet paths. Day allowances were also
  reconstructed with a separate paise implementation in this review.
- Ten complete records were freshly replayed: BASE, NO_ADD, early gain-only,
  ATM additions and a headroom controller on NIFTY and SENSEX. Every record
  matches exactly. The developer's broader 64-record receipt was inspected;
  this review does not claim to have rerun all 64 itself.
- Every unique archived stress file was financially checked: 585 files,
  representing 1,098 indexed stress cases, with 28,702 fee events and 126,083
  marks. All 879 score/stress archive files were restored into separate
  review directories and their original hashes matched.
- The evaluator's frozen checks and zero nominations reproduce. Its monetary
  contrasts were separately summed in integer paise for the four main leads/
  failures. This is an internal-contract audit, not validation of real fills.

Receipts: `audit21.json`, `stress-audit21.json`, `delay-summary21.json`;
scripts `review21.py` and `stress_review21.py`. Existing study files were
read only. Original caches/archives/receipts and all failed strategies remain.

## The positive lead did improve

|NIFTY independent adverse sessions|Addition increment vs no-add|Increment without its best two improvement days|
|---|---:|---:|
|Previous EN187:0012 staged rule|3,315.52|1,725.28|
|EN202:0001, 0.25R gain-only|9,048.12|1,836.49|
|EN206:0002, ATM additions at the old arm|7,298.97|3,106.23|

EN202's continuous adverse net is **59,108.88**, not 9,248. Its **increment**
over its no-add control is 9,247.79. Marked drawdown falls from 4,574.58 to
4,175.27, but it still halts on April 28, 2026. Its independent full-book
2026 result is **−6,249.70**, of which the additional purchases contribute
−1,496.26. The promising historical increment has not become a robust policy.

ATM additions have a different trade-off: continuous adverse net 58,509.45,
marked DD 5,014.33 and 2026 full-book loss −7,088.76. Their incremental gain
remains positive under the published joint one-minute delay. The report did
not claim they pass all screens; they do not.

The tranche-stop loss −3,516.23 and floor loss −2,205.76 also reconcile.
Those observations are sparse; they show what these exact rules did on this
parent, not that all partial exits or profit floors must be harmful.

## Four important interpretation corrections

### One-minute delay is not a measured live-latency diagnosis

The scorer's `entry_delay=1` applies to **initial purchases and additions**.
It also changes the entry price, fill eligibility, lot quantity, actual
holding clock and later opportunities. It is not a controlled measurement
of one order being slow or a forecast of a one-second delay's effect.

I separated these effects in a fixed diagnostic, without editing the frozen
engine or searching parameters. All figures below are independently funded
NIFTY sessions under the same adverse model; they are not live fills.

|Policy and one-bar delay location|Full net|Increment vs no-add under the same delay|
|---|---:|---:|
|Early gain-only, initial purchases only|22,797.13|5,601.95|
|Early gain-only, additions only|51,870.36|2,227.06|
|Early gain-only, both|17,119.27|−75.91|
|ATM additions, initial purchases only|22,217.87|5,022.69|
|ATM additions, additions only|53,321.59|3,678.29|
|ATM additions, both|19,267.19|2,072.01|

The joint stresses reproduce the published records exactly. Both isolated
delays weaken the gains, but **their interaction destroys the early gain-only
benefit**. We must measure/condition the execution path before attributing
everything to live speed. There is no evidence here that merely speeding
up the machine creates an edge.

### No formal halt is not the same as remaining operationally active

HEADROOM counts a halt only when the numeric daily allowance is zero. A
positive allowance may still buy no whole lot. On NIFTY, EN201:0001/0002
have zero formal halts but only 17 continuous campaigns, 28 unaffordable
entry-attempt skips across 20 signal days, and zero trades in the last
20 sessions. That is not evidence of healthy continuing opportunity capture.
Other headroom settings do remain more active; the audit preserves them all.

Future studies must report budget-zero halts, lot-affordability blockage,
missing quotes and absence of signals separately. Never improve a survival
score just by shrinking below a tradable lot.

### Smaller risk does not imply negative incremental profit by construction

The verification prose says EN201's paired independent check is negative
"by construction". That is not mathematically true: shrinking losing trades
can improve P&L. The actual comparisons are mostly negative on these data,
and their different opening allowance makes them capital-allocation contrasts,
not entry alpha. Keep the reported numbers; narrow the explanation.

Similarly, ATM's realized modeled gain does not prove it buys "more delta per
rupee". Neither that ratio nor true Greeks were measured in this study.
Contract price, quantity, moneyness and fill assumptions all change. Publish
those measurements before asserting the mechanism.

### Many proposed cells were never meaningful tests of their mechanism

The phase-zero labels correctly expose this. Thirty-one cells have the
base's identical complete paths. Across the three cohorts the 243 candidate
checks contain 225 INCONCLUSIVE outcomes, 13 FAIL, 3 BASE_ALIAS and 2
CAPITAL_RISK_TRADEOFF. This is not 81 independently supported strategy defeats.

The parent has 37 NIFTY campaigns, split into 24 EARLY and 13 LATE; SENSEX
has six. EARLY uses a 12-minute holding rule and a +100% target. A net 1R
profit arm often requires more than a gross doubling once fees/reserves are
included, so the target can exit first. My previous high-arm protection and
cutoff proposals were a poor match for this parent. Their lack of activation
is a design limitation, not a hidden proof that their concepts cannot work.

The two extra EN207:r1 cells and their reason are present in the source
freeze; they were not added after scoring. Their outcomes remain limited.

## Why there is still no accepted successor

1. The good increment is real within the model, but 2026 losses and delay
   sensitivity remain. No signal reliably identifies the rare huge winner
   ahead of time on fresh evidence.
2. This round repeatedly changes management of the same 37 admissions. It
   does not test ten new independent entry engines or a complete direct
   Production E03.2-versus-successor comparison.
3. Faster premium-loss exits remove temporary dips that later recover;
   tighter profit floors can cut the right tail paying for the losing trades.
4. Lifetime risk controls can stop the book or make it economically inactive
   before later winners. More capital changes those paths, not forecast skill.
5. The frozen UPFRONT gate demands higher independent profit as well as
   continuous survival/DD improvement. It can reject a useful conservative
   allocation. That is a declared objective choice. Changing it alone would
   not fix EN202's recent losses or joint-delay failure, and must not rewrite
   old verdicts.
6. Every session has been examined repeatedly. A good result here is a
   development lead, not independent evidence. More permutations are not
   more independent observations.

Keep early gain-only and ATM additions as descriptive leads. Do not promote
them or increase live size. Test their interaction, execution and capital
paths with the proposed new families. Explicitly distinguish statistical
support, modeled improvement, capital frontier and forward qualification.

## Scope and research grounding

All old limits remain: normalized 65/20 lots, minute-bar liquidity proxies,
unverified dated specifications/fees, no exchange queue position, and sparse
SENSEX support. Paper orders can assess software timing but cannot establish
that a real resting order would fill. Historical availability of an unseen
year must be verified before presenting it as an available holdout.

[Kite's streaming documentation](https://kite.trade/docs/connect/v3/websocket/)
supports recording quotes/depth and relevant timestamps, not a guarantee of
fills or exchange priority. [Backtest-overfitting research](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf)
explains why many searches on reused samples require special care. Neither
source establishes an Indian expiry strategy's profitability.

No Production, runtime, normal F&O, broker/Telegram, provider/download,
configuration, push, deployment or forward registration was changed.
