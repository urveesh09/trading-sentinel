# Why the expiry research has not qualified a replacement

November21,2026. Dev research at parent e47c73a0. This investigates the frozen
historical studies; it does not audit a newly observed live Production session.
The underlying tapes use current-policy normalized lot sizes/costs. Rupees are
model outputs, not historical broker cash or a promise of executable fills.

## Finding1 — the “never one hero” premise is false in the replay

The ordinary-fill native E03.2 record for March28,2024 contains:

| Event | Lots | Price | Fee |
|---|---:|---:|---:|
| Buy22450 put |4|7.60|24.49|
| Sell TARGET_BASE |2|18.85|28.31|
| Sell HERO_TARGET |2|87.65|45.48|

Premium1976.00, cash proceeds13845.00, total fees98.28, net11770.72.
Gross cashout is7.0066 times premium, net profit5.9568 times premium. The second
sale is11.53 times the entry price. Adverse replay still earns11582.53.
These are different notions of “times”; none means the whole30000 wallet grew7x.
SENSEX native replay on November13,2025 also cashes out3.2913 times premium,
net5254.77 ordinary or5118.97 adverse. It is incorrect to say no large winner
has ever been recognized by this testing engine.

Four literal March28 references were replayed fresh and match archived parent
cashflows exactly. In a continuous ordinary wallet E03.2 takes zero on that
day: scale0, already halted. EN55 earns678.23 at quarter size, rather than its
independent-day10323.61. S and T have no signal on that date, with scale1.
Their entries end14:30; the native hero signal is after14:30. Resetting money
each expiry and tracking a continuous book answer different questions.

## Finding2 — the latest main comparison optimizes a different payoff

S/T use sell-all at+100% premium and a12-minute clock, split=False. They
deliberately bank around2x rather than preserve a large tail. Neither has a
3x cashout in the studied NIFTY sample; native E03.2 has one5x+ cashout.
That is a chosen policy tradeoff, not evidence that the simulator cannot
represent a hero. Native E03.2 uses partial banking/runner and an8-minute
initial clock. Native reference can buy4 lots; new studies cap3. They are
labelled different references, not falsely identical position sizes.

Forced rising-price positive controls, using the same engine and both long
calls and long puts, bank at2.1841x with the banker rule and13.8756x with a
longer high-target control. Selector/signals are deliberately forced: this
tests mechanics, not forecasting. Both produce positive reconciled P&L.

## Finding3 — “none succeeds” hid several different verdicts

Round13 has162 nominal candidate cells:120 minute-supported and42 source-gated.
Of120 scored NIFTY cells:

-119 have positive adverse continuous-wallet P&L.
-16 improve independent same-day net relative to their own base.
-27 have exactly unchanged economic trades relative to base.
-28 pass the changed-decision/activity support check.
-0 pass all frozen requirements; all120 fail improvement in at least3 years.
-92 fail support,107 recent support/benefit and105 delayed-entry improvement.

Thus the old headline means “no adequately supported replacement,” not “120
loss-making strategies.” Exit improvements of603.34 and993.42 each come from
one day. More permutations of the same episodes do not add independent evidence.

A real study-design problem remains: a pure risk taper at drawdown0 produces
the same reset-day entries as its base. Requiring positive independent-day
alpha/three positive years cannot qualify that arm even when it improves a
wallet risk path. Single-component EN155 cells cannot strictly beat their own
identical component control. Prior scores/gates remain unchanged. New work
must separately test entry alpha, exit economics and risk-path objectives,
and must never relabel an after-the-fact gate relaxation as a historical pass.

## Finding4 — one genuine new component defect

Inherited lab.directions caches by `(id(tape), rule fields)` without retaining
or weakly owning the tape. provisional13 creates disposable prefix tapes.
Python reuses object IDs: a new tape can retrieve a prior tape's signal array.
The bounded66-prefix reproduction observed54 ID reuses and54 stale results,
including wrong-length arrays and IndexError. A first causal-prefix check
failed; failure logs and the earlier51-reuse reproduction are preserved.

prefix14.py isolates/evicts the inherited base/put-override memoization for
each ephemeral prefix, including exception cleanup. It leaves every frozen
source untouched. All66 corrected prefixes match full-history causal prefixes;
12 further retained real prefixes reproduce raw features and both entry rules.
Seven targeted tests pass, including forced stale caches and both hero controls.

Impact is scoped: EN147/150 were source-gated, not financially scored. Old full
minute tapes are retained for the whole score, so this particular ID-lifetime
failure does not invalidate their587 ledgers. This is not proof that every
older research script using discarded objects is safe: inventory those callers
before reusing them. Production code was not changed or asserted equivalent.
The earlier40 tests checked prefix arrays but did not exercise many disposable
prefix signal evaluations. They were insufficient for that component.

## Finding5 — losses exist, but the measured caps are working

Ordinary independent NIFTY figures:

| Book | Trades | Winning net | Losing net | Fees included | Net | Worst day |
|---|---:|---:|---:|---:|---:|---:|
| E03.2 native |66|29512.68|−15237.48|3482.80|14275.20|−1281.39|
| EN55 native |68|25010.64|−11845.94|3771.04|13164.70|−854.30|
| S banker |25|20840.96|−7569.84|1321.38|13271.12|−1463.85|
| T banker |37|25820.09|−10136.20|1944.11|15683.89|−1463.85|

Winning/losing sums are after fees; do not subtract the fee column again.
E03.2's18 STOP parents total−10810.30; S's8 total−6738.51. Costs matter but
do not explain everything: S has positive gross14592.50 and net13271.12.
The problem is accumulating wrong trades and occasional giveback, not an
unlimited-loss option position. Native adverse worst day−1339.86; S/T−1016.10.
All cited reset-day losses remain inside2500. Full-premium/fees cap is the
catastrophic risk contract; a35% requested stop is not a guaranteed fill price.

S on April7,2026 goes from an ordinary modeled held-close peak+521.53 to−957.62.
Other saved peaks become real winners if the trend continues, which is why
blind earlier profit-taking cut too many winners. A single scalar tight stop
cannot guarantee both no giveback and uncapped upside. Nothing here establishes
that losses can be eliminated or that larger stakes solve the forecasting gap.

## Finding6 — opportunities are present, with a longer horizon

An explicitly hindsight-only envelope examines each archived strike, one
affordable lot under2500 premium/fee reserve, ordinary next-bar-open price
proxies with sufficient modeled volume. Entry13:00–14:59, exit no later than
15:14, at least one bar later. No missing rows are filled.

| Cohort | Sessions with a3x opportunity |5x|10x|
|---|---:|---:|---:|
| NIFTY197 |161|110|50|
| SENSEX63 |55|41|21|

This validates potential in the archived universe, not a realizable predictor.
The max-rupee opportunity has median hold46 minutes NIFTY,67 SENSEX.37/197 and
10/63 max-rupee entries begin after14:30. These medians describe the selected
max-rupee trade, not every3x opportunity or the hold a real policy should use.

On the SAME native E03.2 one-buy NIFTY entries, a retrospective close mark
reaches3x within8 minutes on4 parents, within12 on6, within60 on13, and before
the15:14 cutoff on17. S's corresponding counts are1,3,8,9. These hypothetical
holds include paths AFTER the actual stop/exit: they are not profits or proof
that removing stops wins. They identify an objective/horizon mismatch worth
testing with a bounded tail risk. Multi-buy parents are excluded from this
comparison to avoid using a later blended cost as an earlier entry price.

## What the sources do and do not support

OIC explains that near-expiry near-ATM options have high gamma while time-value
decay accelerates. Large sensitivity is not an entry forecast. Published
options-market execution research explains why spreads and selection into fills
matter; it does not supply our Indian execution costs. Aggregate OI does not
identify which side is informed: each opening buy has an opening seller.
Backtest-selection research warns that repeated grids on exposed sessions can
select noise. See SOURCES.md for direct primary links and scoped applications.

## Verification and limits

audit14.py independently reconstructs focused reference/selected-parent cash
arithmetic, exit cohorts and peak marks. mechanics14.py checks1973 reference
fee events with Decimal arithmetic,4 fresh March28 policies,12 raw-feature/
two-rule prefix cuts and4 forced payoff controls. Existing freeze13 source/
data bindings remain valid. verify14.py checks all new result identities.

Historical minute fills use opening-price spread proxies and20% of the eventual
bar volume. That volume is not known at the opening tick. This is a declared
bar-liquidity approximation, not strict tick-level execution. Stops observe
completed closes, not every intrabar low. One-extra-bar stress is about60seconds,
not measured live latency. Quote depth, queue fills and exact intrabar order
remain unproven. No test passing justifies claiming a bug-free live system.

Conclusion: a real prefix-cache defect and a qualification-design mismatch
were found. Neither explains away the completed minute results. Actual hero
capture exists in reset-day native replay; halts, late-entry/OI gates, sell-all
targets and short holding horizons explain why it is absent in other books.
The next families target these mechanisms explicitly, with no increased capital
or weakened historic verdict. See FAMILIES_EN161_EN170.md.
