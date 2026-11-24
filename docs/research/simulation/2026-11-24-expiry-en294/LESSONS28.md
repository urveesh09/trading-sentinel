# Round28 results and final interpretation

Completed five additional families after round27's lessons:28 cells, plus their controls and
the complete EN292 LEASE_V2 correction. No strategy qualifies or is promoted. All figures below
are studied-history development, NIFTY197 expiries, normalized contracts, modeled fees/fills.

## Modest improvements exist; no large reliable successor

| Version | Adverse net | Ordinary net | 2026 | Marked DD | Without two best expiry days |
|---|---:|---:|---:|---:|---:|
| L, EN275:0005 |34,454.15|29,466.96|4,351.91|2,443.31|-121.25|
| Cost gate, EN287:0004 / EN296:0003 |35,073.96|31,583.75|4,351.91|2,583.38|498.56|
| Paid one-lot add at0.125R, EN298:0001 |36,118.05|28,523.73|5,441.11|2,443.31|-220.87|
| Paid one-lot add at0.5R, EN298:0005 |35,885.68|29,981.24|5,368.06|2,443.31|86.51|
| Cost gate plus half banked at2x, EN297:0005 |25,494.81|21,852.14|4,917.78|2,583.38|2,228.94|

These are separate alternatives, not profits to sum. DD is the continuous marked measure;
independent and continuous totals happen to agree for these rows. Added lots spend additional
paid premium; unchanged historical DD does not imply unchanged future exposure or an equal-risk
forecasting advantage. The UPFRONT_PLUS1 control can be affordability-limited and is not a
perfect equal-deployed-premium counterfactual. Source capital and fees stay within the day cap.

## What each of the five slots taught

**EN294: cost-consistent references.** Adverse-indicative decision anchors (rather than the
legacy ask reference) make27k–31k and do not beat L. Ordinary-fill ranking reverses for zero
chase. This reinforces that observed1% optimality is conditional on the cost/reference model;
it does not establish a universally executable1% rule. Larger cap does not just improve fills.

**EN295: preserve detector memory.** Lowering h3 to h2 replaced49 of the79 strict raw events.
Keeping both independent detectors restores h2's2,264 result to34,270 (2026 +2,917), close to
L34,454, but DD rises to4,560. The earlier attempt had changed *which later signals exist*,
not simply entered the same trades earlier. Seven strict raw events still occur while an
early position is held; retaining a detector does not guarantee access to its trades.

**EN296: missingness is not the cost gate's mechanism here.** PASS and REFUSE fallbacks are
identical at all three horizons. The2-minute gate gains619.81 adverse /2,116.79 ordinary and
keeps2026 unchanged. It removes losers and winners: Jun12 2025 alone loses1,281.87 of profit,
while three removed losing days save2,188.51. Its sample is14 campaigns and six changed dates;
the higher DD and reused sample prevent a successor/qualification claim. Catastrophe remains
negative (-3,992.07), despite being better than L's -6,780.46.

**EN297: tail dependence versus total return is a real trade-off.** Half banking plus the
cost gate has2,229 left without the two largest expiry days and improves2026, but gives up
9,579 of the cost-gated total. Selling all gives up much more. Combining good-looking pieces
does not create a version that dominates return and drawdown. NATIVE/40 identities reproduce
the reference money; duplicated identity cells are not counted as discoveries.

**EN298: one paid added lot can improve the selected stream modestly.** At0.125R it gains1,664
adverse, but loses943 ordinary. At0.5R it gains1,432 adverse and514 ordinary, with the same
historical DD; one-minute delayed net worsens to -2,178 versus L -1,101. Index-progress
confirmation changes nothing: its two values are aliases. SENSEX adverse remains negative.
This is a small capital/management lead, not reliable big-profit evidence or a live change.

## Corrected EN292: ownership is not concurrency

All12 affected cell/control configurations and the matched S60L reference were rerun on
NIFTY/SENSEX/BOTH, separately as LEASE_V2. Reference parity with archived REF26:S60L passes.
No old EARLY source, financial ledger or result was changed or relabeled.

- Correct LEASE integration does not beat P21 reliably. Quota2,500/owned slots has58,549.61
  independent net, but legacy continuous -847.42 with5,123.47 DD. A halt before later gains
  makes the independent total misleading as an account outcome.
- Trend quota7,500/shared slots has53,676.08 continuous net /4,124.93 DD, below P21's59,108.88.
- The engine still holds one campaign globally. Four owned *daily* slots do not make four
  concurrent books. The retrospective trace has four parent raw events while trend is held,
  and seven trend events while parent is held. These counts are not missed-profit estimates;
  those events may also fail affordability/fill gates.

## Why a larger risk allowance is not a new edge

Round27's size experiment reaches163,996 independent-session net at a10,000 initial cap, yet
only31,104 continuous net under the legacy controller. The separately matched PROTECTED path
makes111,865 at12,189 DD across multiple expiries. Daily risk<=10,000 is not a guarantee that
multi-expiry drawdown<=10,000. It is an explicit capital trade-off and remains research only.

Useful next evidence is execution and genuinely new expiries. Preserve L as the frozen control;
if a new forward comparison is authorized later, the small cost gate is a clearer initial
candidate than a large multi-rule combination. Do not increase actual size from these backtests.

## Verification and boundaries

- R28 freeze b12f92a5;9 mechanics/prefix/restart tests;17 complete reference comparisons.
- All137 ledgers:59,700 independently rebuilt fee events;246,668 marks;177,840 daily
  reconstructions; six fresh-process complete daily reruns.
- Acting entry/sell/joint/spread/no-exit stresses and funded-day pending-entry/fill/pending-exit
  restart equality. All137 physical archive files restore byte-identically.
- Separate integer controller/sweep/cash/carry/drawdown audit across **both rounds**:
  1,250 wallet paths /160,238 day boundaries, no allowance/sweep library reuse.
- R28 pre-freeze parity caught a reference-router omission for COST/EARLY controls; repaired
  before the freeze/score, failed log retained. No post-score financial change.
- Twenty family concepts /127 parameter cells across both rounds. Twenty-four primary cells
  lack the necessary eligible quote evidence; they receive no invented financial result.
  Sub-minute evidence has only three exposed dates and one funded new campaign.
- No full runtime test suite or genuinely untouched statistical qualification; no multiple-search
  significance claimed. Financial checks do not independently implement every signal twice.
  All data, costs and portfolio-capacity limitations remain explicit.

Nothing pushed, deployed or promoted. Production, normal F&O and runtime capital settings unchanged.
