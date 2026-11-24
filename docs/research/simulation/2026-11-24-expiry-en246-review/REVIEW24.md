# Independent review: rounds 22/23 and the November 24 seconds archive

## Verdict

The developer's financial results and **zero original nominations** reproduce within the declared
minute-candle research model. This is substantial correctly recorded work, not evidence that the
simulator is universally broken. It is also not proof of real executable prices, profitable live trading,
or that no better strategy exists. The reports contain one material overstatement about trend cells,
ambiguous account-balance wording, and causal conclusions stronger than the experiments support.

The most useful new diagnosis is that **the 'persistent trend' state is not directional and need not
still meet its raw trend condition at admission**. It can admit the opposite short impulse while its
old TREND label survives. This matches the frozen implementation; it is a design/interpretation gap,
not a discovered cash-ledger defect. It provides a specific next hypothesis, not a proven repair.

No strategy was newly scored, changed, nominated, pushed or deployed during this review. Production
was not inspected or edited. Its release identity is therefore not independently reverified here.

## What I actually checked

Developer commits reviewed: f3b7d17a (round22 freeze),90d527dd (round22 results),09dce737 (round23
freeze),cf947727 (round23 results/write-up),3371d4b9 (shared documentation staging fix).
Inherited source/receipt freezes pass. This review's baseline HEAD was3371d4b9957c9217116a01dfe17c7cbaf61b98db.

`audit24.py`, run with `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`, completed in623s:

| Check | Independently observed result |
|---|---:|
| Original mechanics programs, without receipt-writing arguments |33+10 tests pass, exit0|
| Round22 indexed / unique local ledgers |762 /747|
| Round23 indexed / unique local ledgers |213 /192|
| All unique ledgers' financial records reconstructed |939|
| Round22 fee events / liquidation marks / continuous wallets |1,328,374 /7,531,936 /1,494|
| Round23 fee events / liquidation marks / continuous wallets |224,762 /1,070,799 /384|
| Fresh complete-record reproductions |6, exact|
| Original evaluation screens re-derived |exact, zero nominations in both rounds|

Each locally indexed file was SHA-checked before reading. Every unique record's original scenarios,
four delay arms and two continuous wallets were checked. I reused the published separately authored
`verify21.day`/`wallet` financial reconstruction, and additionally authored direct event cash, whole-lot
inventory, reservation-bound and year-sum identities. This is disclosed verifier reuse, not a claim
that I wrote a completely separate exchange simulator.

Fresh complete records: REF22:P21|NIFTY,EN227:0003|NIFTY,EN241:0003|NIFTY,EN242:0006|NIFTY,
EN243:0006|NIFTY,EN243:0006|BOTH. Those are reproductions, not new parameter trials.

The developer's57+15 prior parity checks and59 fresh reruns remain their hash-bound receipts; I did
not repeat all72/59. I inspected the separately written signal rechecks and re-ran the original mechanics
tests, including their truncation checks, but did not re-run all632,724 published signal/rule rechecks.
No full runtime suite, full stress panel or physical archive-restoration exercise was performed here.
The missing stress panel remains a real execution-evidence gap. Passing accounting cannot close it.

## Claims that hold and claims needing correction

### Financial improvement exists, qualification does not

All values below are adverse-model, after-fee research results on **already exposed** NIFTY197:

| Book | Independent net | Traded days / winning days | Covered2026 | Continuous net | Marked DD |
|---|---:|---:|---:|---:|---:|
| P21 |58,691.42|35 /14|-6,249.70|59,108.88|4,175.27|
| EN241:0003, b0.55/EARLY |12,307.52|60 /27|-184.12|-1,124.86|4,234.13|
| EN241:0006, b0.60/LEASE |18,427.41|50 /17|-1,343.28|22,533.82|4,735.92|
| EN243:0006, parent + reserved strict stream |63,431.80|68 /30|-2,902.47|61,939.78|4,715.66|
| EN242:0006,5000 cap/22000 floor |105,834.25|35 /16|-10,979.54|105,202.45|12,108.37|

EN243:0006 improves independent net by4,740.38, continuous net by2,830.90, covered2026 by3,347.23
and trades33 more days. Marked DD increases540.39. It also fails neighboring settings, paired tail
removal and activity retention. **'It improved nothing' would be false; 'it qualifies' would also be false.**

Shared BOTH: EN243:0006 continuous net80,793.01 versus P21's71,635.91; covered2026 -838.54 versus
-2,673.32. These are model account paths, not current broker balances.

### Correction: not every trend cell becomes negative without its two best days

The report says every EN241 cell depends on its two best days. In the ordinary meaning of absolute
book profit after deleting its two best profitable days, **EN241:0003 is an exception**:

- Independent net12,307.52; without its two best days **+4,160.36**.
- Its covered2026 loss is only184.12, and 2023–2025 are all positive independently.
- It still does not beat the parent's same-EARLY-exit control (14,445.28).
- Its paired increment without the two best **improvement** days is **-10,502.41**.
- Its continuous legacy wallet halts from2024-02-22, has141 zero-budget sessions, and ends with
  cumulative net **-1,124.86**. Independent-session gains do not survive that controller path.

Thus the absolute-tail assertion needs correction; the zero-qualification verdict does not. All six
EN241 cells' absolute and paired tail measures are recorded separately in `context24.json`.

### Correction: cumulative net is not account balance

The headline105,202 versus59,109 is continuous cumulative profit, not ending account cash:

| NIFTY book | Cumulative net | Spendable cash | Swept vault | Total equity incl. initial30000 |
|---|---:|---:|---:|---:|
| P21 |59,108.88|57,476.54|31,632.34|89,108.88|
| EN242:0006 |105,202.45|77,111.46|58,090.99|135,202.45|

The identities reconcile. This is a wording problem, not missing money. EN242's extra return comes
with almost2.9x marked DD and a worse covered2026; higher permitted daily loss does not create a
better directional forecast. The owner's10000 allowance permits research at that maximum, not a
conclusion that a22000 floor or larger live position is now justified.

### Bound the entry and causality conclusions

- 'No new entries make money' needs the scope **the tested raw-entry families with their fixed exit**.
  The trend-conditioned stream itself is positive; it is a new conditional entry subset.
- Broad impulses lose even before explicit fees, so costs are important but not the sole cause. The
  fixed-template central impulse loses43,016 overall; flipping its side loses15,473. This is not a
  profitable inverse strategy and does not justify reversing all trades in2026.
- 'All seven parent entries lose under all tested rules' is a bounded grid result. It does not prove
  every entry direction was wrong or every possible causal exit must lose. Prior review showed five
  favorable twelve-minute index endpoints and transient positive modeled marks on three campaigns.
- '2026 reversed more' is a descriptive lead, not an established regime detector. A change in future
  path, contract response, entry extension, cost and management can all change option P&L. No new
  price/Greek decomposition here establishes which caused each loss.
- 'Almost every expiry profitable is unreachable' is fair for these tested books. It is not a theorem
  about every possible system. Nor does an ex-post5–20x option establish an advance observable signal.

## A new, concrete state diagnosis

`signals22.router_states` stores TREND/ROTATION/UNCERTAIN, not signed direction. Its transition
requires two raw confirmations and a minimum3-minute dwell. `plans23.trend_events` asks only whether
that state is TREND; it does not require the CUSUM side to match the current10-minute X/F direction.
The state can persist while current ER falls, or while the new impulse points against the older move.

Existing EN243:0006 NIFTY stream campaigns opposing the current10-minute direction:

| Date | ER10 at admission | Existing campaign net |
|---|---:|---:|
|2023-09-21|0.3462|+478.60|
|2024-06-20|0.3281|-901.89|
|2025-10-20|0.1831|-57.81|
|2026-02-24|0.0075|-648.43|
|Total,4 campaigns,1 winner| |-1,129.53|

By contrast five aligned campaigns admitted while only the persisted TREND state survived earned
**+2,072.25**; two of them in2026 earned **+3,549.16**. Requiring the current raw ER condition on
every entry would remove those too. On EN241:0006 the aligned persisted-state group earned2,276.61,
and opposed group lost1,557.70. These are descriptive existing-campaign sums, **not the result of a
new skip rule**: new exclusions change tickets, cash, later entries and continuous state.

This supports directional state with an explicit evidence age and transition policy. It does not support
simply tightening every gate, or assuming that preserving every high-return old trade is predictive.

## Why the earlier work keeps failing

1. **Economic signal versus activity.** Buying more detected motion has mostly bought short-lived
   moves after their useful repricing. Greater activity is valuable only if incremental net payoff is
   positive after spread, delay, fees and opportunity collisions.
2. **Information and clock mismatch.** Minute features and later fills can miss the decisive repricing.
   One-minute stress is not evidence of live one-second failure. Candle-based execution remains a
   model, not a measurement of the real submission/arrival/queue path.
3. **Entry/exit interaction.** The parent's own37 entries yield49,643.30 with its native no-add lease
   management versus14,445.28 with the fixed template. Much of the earlier new-entry testing used
   the weaker fixed template. That was a legitimate isolation control, but not a complete test of each
   entry with each compatible runner. EN241 begins to address it; its LEASE gains remain tail-heavy.
4. **More-active books meet an old permanent brake.** EN241:0003 is independently profitable and
   less tail-dependent, yet its early drawdown stops future participation. Avoiding a halt by weakening
   the brake can increase later profit and losses; this must be separated from entry quality.
5. **Whole-lot/capital/discrete costs.** Higher caps mostly scale old outcomes. A better option per unit
   can be unaffordable per lot; a cheaper option can be costly in spread/fee percentage. No-buy is not
   superior prediction. Explicit transaction costs consume much of small short-horizon edges.
6. **Signal, state and side were conflated.** A TREND label isn't a direction; a correct index endpoint
   isn't a profitable premium path; a profitable trade sample isn't a viable continuous wallet.
7. **Too little new independent evidence.** Hundreds of cells on197 repeatedly studied days produce
   dependent hints, not hundreds of independent experiments. Commit-before-score prevents silent
   code changes, but does not remove the researcher's exposure to the dates and prior outcomes.

## New archive: what it actually contains

Source (read-only): `C:/Users/Urveesh/sentinel-operations/breeze-history-20261029/data/full-seconds-20261124.zip`.
ZIP SHA256 **25bb674de26291816bebacec4be0b19510f76bc331578108cd17bc01626a9508**.

`archive24.py` checks all69 members against68 declared checksums plus the manifest hash, safe paths,
duplicate names, extracted SQLite hash and `PRAGMA integrity_check`. It independently recounts every
listed instrument's timestamp range against coverage, and checks all3,074,195 rows for NULL/invalid
OHLC and negative prices/volume/OI: all such defect counts0. Prior request accounting is reported from
the archive, not independently audited against the downloader's private calls ledger:4800 attempts,
4742 OK,58 empty; no additional API calls were made.

| Session | Option expiry in archive | Instruments | Scope |
|---|---|---:|---|
|NIFTY2026-11-23|Nov23|44: index, future,42 CE/PE series|expiry; requests complete, gaps remain|
|SENSEX2026-11-23|Nov26|44|**non-expiry** F&O evidence|
|NIFTY2026-11-17|Nov17|44|expiry; requests complete, gaps remain|
|SENSEX2026-11-19|Nov19|44|expiry; requests complete, gaps remain|
|NIFTY2026-11-09|Nov9|44 catalogued|partial expiry;40 options have no13:00–15:14 observations|

These are downloaded contract identities, not independently obtained official exchange masters.
No session has a gap-free raw second grid. **That does not mean every entry window is unusable**:
NIFTY Nov17/23 index observations cover all8,040 seconds from13:00 to15:13:59. One NIFTY Nov23
option series has no observations in that window; strike selection must respect such coverage.

Futures availability in that8,040-second window:

| Session | Actual seconds with a future candle | At least one future observation within5s | Within20s |
|---|---:|---:|---:|
|NIFTY Nov23|4,232 (52.6%)|97.0%|100%|
|NIFTY Nov17|4,155 (51.7%)|95.0%|100%|
|SENSEX Nov19|223 (2.8%)|14.9%|41.0%|
|SENSEX Nov23, non-expiry|124 (1.5%)|8.7%|26.6%|

These are last-**observed-candle** age calculations, not claims about actual exchange quote age, no
trade versus provider omission, or executable liquidity. They explain why requiring dense fresh futures
evidence can sharply restrict a second-level SENSEX study. Do not simply loosen live freshness to20s:
test whether the future adds information on the common observed subset, versus an explicit index/
option-only strategy. Never turn missing history into a synthetic future.

The SQLite has OHLC, volume and OI; **no bid/ask book, queue position, order acknowledgement,
exchange arrival or recorder receipt times**. It enables native-second path/latency research under
declared execution assumptions. It cannot by itself validate EN236/237 depth methods or passive fills.
SENSEX Nov23 has three calendar days to the listed expiry and must not be scored as0DTE. Main normal
F&O replay additionally needs actual strategy warm-up, chain/universe and opening capital/state; this
ZIP alone is not a completed whole-system replay.

Only identities, timestamps, checksums and aggregate OHLC validity were inspected. No new-session
price pattern or strategy return was read. This preserves those outcomes from this review's search;
it does not certify that nobody else has studied them. Check prior exposure before a prospective claim.

## Research used and practical implications

- [Heston, Korajczyk & Sadka, Intraday Patterns](https://www.bauer.uh.edu/departments/finance/documents/Heston_Korajczyk_Sadka_paper_UH.pdf)
  documents short-horizon reversal associated with temporary liquidity imbalances and bid/ask bounce
  in US stocks. This motivates separating brief bursts from persistent context; it does not prove an
  Indian0DTE fade is profitable after option costs.
- [Baltussen, Da, Lammers & Martens](https://academicweb.nd.edu/~zda/intramom.pdf) studies hedging demand
  and intraday momentum across futures. Its trading results generally exclude costs, and the paper
  explicitly warns about exploitability after costs. It motivates conditional timing, not buying any jump.
- [OCC/OIC gamma explanation](https://www.optionseducation.org/advancedconcepts/gamma) explains the
  stronger nonlinear response near ATM/expiration. That is pricing sensitivity, not a free directional
  signal or a reason to discard the empirically better original OTM picker.
- [Leung & Zhang, Optimal Trading with a Trailing Stop](https://arxiv.org/abs/1701.03960) treats entry
  and liquidation jointly under model assumptions. It motivates entry/runner interaction tests; it
  does not establish an optimal stop for nonstationary expiring Indian options.
- [Cont, Kukanov & Stoikov](https://arxiv.org/abs/1011.6402) links order-book events and contemporaneous
  price impact. Candles do not supply that event stream; contemporaneous explanation is not future
  alpha after latency. [Kite's full-mode specification](https://kite.trade/docs/connect/v3/websocket/)
  distinguishes timestamped depth from LTP-only packets.
- [Bailey et al., Probability of Backtest Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf)
  explains why repeated strategy selection inflates apparent success. Chronological fits and source
  freezes help, but cannot make these heavily revisited dates new evidence.
- [ICICI's historical-data description](https://www.icicidirect.com/futures-and-options/api/breeze)
  describes second-level LTP history and streaming OHLC. Neither establishes archived ask/bid fills.

These sources motivate mechanisms and evidence standards. None supplies a verified plug-in successor
or supports a guaranteed daily multiplier. No X post, social-media P&L or repository backtest was used
as evidence of a live trading edge.

## Recommendation and remaining work

See FAMILIES_EN246_EN260.md:10 core families/66 variants plus5 optional families/34 variants.
Prioritize directional state, trend maturity and native-second timing, then genuine reversal evidence,
index-appropriate information, option response, management and capital/ticket interactions. The optional
execution family stays conditional on depth. Do not spend five slots on more undirected threshold sweeps.

The missing stress panel and quote-execution fidelity remain open. New families are **unimplemented,
unscored and unqualified**. A next implementation must freeze its question before opening reserved
outcomes, preserve the legacy controls, and produce both useful failures and complete cash/execution
evidence. No decision here changes the operational brake, E03.2, EN55, normal F&O or Production.

Reproduce with the shared venv and `-B`: `audit24.py`, `archive24.py`, `context24.py`, then `check24.py`
in this review folder. They write only this review's receipts/scratch files. Do not use old commands
with `--receipt`, `prepare`, `score` or `report` merely to verify existing frozen studies.
