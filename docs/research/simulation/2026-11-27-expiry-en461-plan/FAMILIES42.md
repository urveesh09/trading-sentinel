# EN461–EN475: sixty primary variants

These are bounded hypotheses, not a promise of fifteen successful strategies. They build on the actual findings in [REVIEW42](REVIEW42.md). All previous dates remain exposed. Each family has four primary variants; fixed controls and mandatory end-to-end stages are separately labeled. No cross-family Cartesian expansion.

## Shared starting point

Reference hypotheses are the archived **CTL450_DIRECT_20** and **CTL450_DIRECT_40**, denoted D20/D40, with exact saved historical predictions, explicit no-take-profit episode-damage exits, one ITM1 lot and causal order limits. They had no admitted NIFTY book; NIFTY can supply matched research diagnostics but is not a funded-policy success. Keep exact B/L independently. Never silently replace complete B with a one-lot B-clock expression.

Freeze the direct-net feature, chronology and execution contracts before modifications. Correctly label a forecast safety cushion separately from expected after-cost net. Avoid adding the spread twice to a fill-to-fill target. Running cash arithmetic is unchanged. Default new models stay small; no neural architecture search. M means minute candles with synthetic spread/capacity, S genuine seconds bars without queue evidence, Q received quotes/depth/trades with clock evidence.

Two output stages are mandatory where supported: **mechanism isolation**, holding the registered earlier-generated entry intentions fixed, and **end-to-end replay**, relabeling/refitting using only earlier dates with the new contract. Their totals cannot be substituted for one another. An old parent failing admission does not block an offline counterfactual; it still blocks prospective use unless the complete new policy independently qualifies.

### EN461 — Liquidation with time to execute

**Four variants:** D20/D40 × **one/two-minute liquidation reserve** in the M lane. This is a deadline repair hypothesis, not a new forecast.

Treat 15:14 as the last permitted sale arrival in this research mandate. Derive the latest sale-intent clock from the known reserve and execution convention, not by subtracting from a loosely named `flat` variable. Ensure admissions, pending order cancellation and mandatory liquidation use the same clock contract. A sale still needs later executable evidence; exhausted retries remain unresolved at full-loss treatment.

**Controls:** exact old decision-at-15:14 policy; same earlier entry intentions with only deadline changed; full refit/recalibration under new exits; sale-delay and missing-first-bid stresses. Include a fixture that fails under the old boundary and sells under the corrected reserve, plus another with no bid that remains unresolved.

**Pass/lesson:** establish whether the reported SENSEX stress failure is chiefly a scheduling boundary or a wider exit/liquidity problem. Record the profit surrendered by earlier selling. No assertion that the change guarantees an exit or preserves the old net.

### EN462 — Calibration that does not judge its own fitted offset

**Four variants:** D20/D40 × **split offset/gate / prequential offset/gate**.

Use at least thirty earlier fit dates and fifteen later calibration dates. In split mode, estimate the scalar forecast offset on the first five calibration dates and assess the economic gate on the remaining ten. In prequential mode, start with those five and update the offset only after each following date's labels have fully matured; score each of the next ten dates with the offset available before it. The model coefficients stay fixed inside that block.

**Controls:** the old same-ten-date offset/gate method; zero offset; correctly trading time/contract baseline; unchanged support floors. Run every comparison on a common outer calendar. A later start caused by extra calibration is not superior economics.

**Pass/lesson:** determine whether the SENSEX lead depends on in-calibration optimism or survives genuinely earlier-produced calibration forecasts. This may reject the lead. Do not weaken support after rejection. Fewer usable outer dates are a limitation, not permission to reuse future dates.

### EN463 — Update beliefs during a session

**Four variants:** **constant latent drift / mean-reverting latent drift** × observation half-life **five/fifteen minutes**.

Filter completed index returns causally into a posterior signed drift and uncertainty using a small linear state-space filter. Constant-drift uses random-walk latent drift; mean-reverting-drift uses an AR(1) latent state. Process/observation variances and the AR coefficient are fitted on earlier fit dates only and frozen each session; the half-life is the named observation-weighting experiment. Add the posterior mean/variance and one-step innovation to the direct-net feature set. Do not convert an assumed Gaussian index path into fictional option fills; labels remain actual historical option outcomes.

**Controls:** unchanged D20/D40, simple EWMA drift with matching half-life, zero drift, and the old state/policy-selector results. Primary horizon is forty minutes; twenty is the fixed transfer control. The source clocks and one-lot expression stay fixed.

**Pass/lesson:** ask whether newly arriving evidence changes paid rankings more usefully than a static representation. This is different from picking the recent winning strategy or resetting a drawdown halt. Require benefit over EWMA, not just over zero information. Failure retires this state-space representation on the current inputs.

### EN464 — Explicit physical direction and option-side asymmetry

**Four variants:** features **side identity only / side plus unfolded market returns** × estimation **shared interactions / partially pooled side heads**.

Add a call/put indicator to the otherwise side-normalized direct-net features. The unfolded version also retains raw signed index/futures changes, so a rising call and a falling put need not be treated as mirror images. Shared interactions include side×lagged return and side×time-to-flat. Partially pooled side heads shrink coefficients/intercepts toward the global ridge head using a fixed penalty ratio declared before scoring.

Primary horizon is forty minutes; D20 is a fixed transfer control. Train both sides on the same earlier dates, with equal date weights. No hard-coded put bonus, call ban or larger put size. Keep a mirrored-feature synthetic test to expose whether the model can distinguish physically different scenarios.

**Controls:** exact old feature symmetry, extra-feature-count noise control, separate unshrunk side heads, and chronology-preserving side-label shuffle. Report side-specific errors and economics before any aggregate.

**Pass/lesson:** determine whether the old representation suppressed useful asymmetry. The historical put profit motivates the question; it does not answer it. If only retrospective put exclusion helps, this family has not found a successor.

### EN465 — Actually test the previously blocked contract menu

**Four variants:** horizon **twenty/forty minutes** × selection **maximum expected rupees / expected rupees per predicted downside**.

On the same central event clocks evaluate observed, affordable ATM/ITM1/ITM2 contracts, one lot each. Use a direct-net model fitted to contract-specific labels and explicit moneyness/reserve/cost features. Downside is the expected magnitude of the worst fit-date quintile, shrunk to the earlier contract mean; a zero/unsupported estimate does not create infinite desirability. No short legs.

Do not require the old ordered hurdle parent to qualify first. Replay the offline mechanism using its own supported forecasts and a fixed gate-off diagnostic, then apply the complete new policy's earlier-date admission. A diagnostic cannot be nominated by bypassing that gate.

**Controls:** fixed ITM1, fixed ATM/ITM2, old deterministic friction router, identical-clock/matched-risk comparisons. Record unavailable and full-premium-unaffordable contracts rather than silently choosing a cheaper strike.

**Pass/lesson:** establish whether contract expression materially changes the paid opportunity. More fundable actions, or larger rupee exposure, alone do not pass. Retire the menu if its advantage disappears against the best fixed contract chosen from earlier dates only.

### EN466 — Competing risks: gain, damage or expiry before either

**Four variants:** targets **3C/6C net gain** × duration model **constant conditional hazard / age-varying conditional hazard**.

Here C is frozen one-lot decision-time round-trip friction, used only to define a target, not charged again to an after-fill net label. Fit separate discrete-time probabilities of reaching target, the existing episode-damage stop, or the mandatory deadline first. Use nonoverlapping age bins 0–5, 5–10, 10–20, 20–40 minutes with explicit censoring. A constant model shares the age coefficient; the age-varying model adds only elapsed time interactions. Convert probabilities to rupees using earlier conditional gain/loss/timeout amounts, with shrinkage and no assumption that the target fills exactly.

Primary source is the fixed D40 event universe. Use independently generated dense labels for fitting, then assess reachable states and actual sequential trades separately. Required targets and mandatory stops remain explicit at every review; no high/low order is inferred from a candle.

**Controls:** direct-net D40, old class-probability×constant-payoff model, fixed twenty/forty-minute exits, unconditional target/stop frequencies and one-factor time-only hazards.

**Pass/lesson:** test whether timing of competing events carries economic information beyond an average payoff. A high target-hit probability with larger expected losses is a failure. If the same heads only duplicate existing predictions or lack reachable support, stop this duration-model line.

### EN467 — Continuous information versus a completed price jump

**Four variants:** shock threshold **four/six lagged volatility units** × post-shock hypothesis **continuation/reversal**.

Identify a completed one-minute return beyond the threshold using volatility estimated strictly before the return. The signal is available only at its completion. Start a single fifteen-minute episode, with no overlapping re-trigger until it expires. At the next decision buy the direction indicated by the registered continuation/reversal hypothesis, using the same ITM expression and paid twenty-minute outcome policy. Exclude no event merely because a future reversal occurs.

Separately preserve a continuous-return innovation series with identified shocks capped for feature estimation; never erase the actual market price jump or repair the tape. This is a hypothesis about the remaining post-event move, not advance knowledge of a jump.

**Controls:** same-clock random/reversed side, ordinary persistent-trend source, volatility-matched non-jump clocks, signal available one bar later. The academic distinction between continuous and discontinuous increments is motivation [S2], not a claim that minute bars identify a perfect diffusion.

**Pass/lesson:** require after-cost remaining movement, not contemporaneous direction accuracy. If neither side beats controls, stop using generic shocks as an entry source. No broad parameter sweep around four/six is implied.

### EN468 — Constituent and sector innovations

**Four variants:** information **weighted component residual / sector-dispersion residual** × lag **one/five minutes**.

Requires point-in-time index membership/weights or a separately registered fixed basket, synchronized stock/index bars and observed publication timing. Residualize component or sector returns against the contemporaneous broad market using earlier coefficients. Predict the subsequent index/option opportunity from lagged residual innovations, not merely an 80% same-direction breadth count.

Use a regularized direct-net head with the old time/cost/state inputs as controls. Primary expression is one ITM lot with a twenty-minute horizon; no stock trade or margin. A fixed basket is not called the dated official index. Corporate actions, inactive stocks and missing bars get explicit coverage verdicts.

**Controls:** index-only prediction, simple breadth, old EN15/74 coverage, time-shifted residuals, and the same basket contemporaneous return. Train on all eligible earlier dates only when matching historical option labels exist; index-only extra training is separately labeled transfer.

**Pass/lesson:** this needs information absent from aggregate index candles. ETF predictability research [S2/S3] does not imply options profitability. Missing dated stock data blocks it before coding a model or spending four monetary runs.

### EN469 — Execution prices derived from value, not a universal chase percentage

**Four variants:** price ceiling **fixed 1% / expected-net-value ceiling** × placement **immediate marketable / one fresh-quote review**.

Requires received Q evidence. Use the same frozen D20/D40 forecast timestamps and quotes available after those decisions. A value ceiling is the highest price for which the earlier forecast still covers actual entry cost, a declared exit-cost estimate and a fixed positive rupee cushion. It is capped by full-loss allowance and cash; no extrapolation from a future premium. Select D40 as primary, D20 as a fixed control.

The review variant waits for exactly one subsequent fresh quote, then crosses available ask depth only if value remains positive or cancels. It never assumes a resting order joined the queue. Count partials, fees and unfilled runaways; a cheap fill on a falling option is not automatically good execution.

**Controls:** exact fixed-cap policy, marketable immediate entry, old patient-bid results, common versus exclusive fills and measured latency stresses. Reusing one depth packet across orders is prohibited.

**Pass/lesson:** quantify whether a value-based price actually changes economically attainable trades, rather than benefiting from a favorable modeled fill population. Two recorded dates remain feasibility/case evidence, not a calibration sample or a winner.

### EN470 — Timestamped information shocks, not chart storytelling

**Four variants:** event source **official scheduled macro release / material constituent release** × entry logic **numerical surprise / first observed market response**.

Requires actual content and receipt timestamps, release versions, independently archived expectations for surprise, and a dated mapping from constituent to basket. If expectations are missing, the surprise lane is unavailable; do not use the eventual market move as the surprise. The response lane waits for a completed registered one-minute response and can only buy later. No language model is asked after the fact which article caused the winning candle.

Use one episode per event and a fixed twenty-minute ITM policy; freeze event eligibility before joining prices. Opposite-side events and no-event periods are matched by time/volatility. Unscheduled news is not silently assigned its earliest website timestamp if the system received it later.

**Controls:** price-only reaction, calendar-event indicator without content, delayed receipt, matched unrelated releases. Report event count and independent dates before financial work; a single RBI-on-expiry occurrence is insufficient.

**Pass/lesson:** determine whether genuinely new causal information reaches us before price has paid it away. Data absence or prompt delivery failure is not a failed trading hypothesis. No acquisition is authorized by this proposal.

### EN471 — Cross-index innovations rather than agreement

**Four variants:** predictor **common-factor residual / relative-sector residual** × horizon **twenty/forty minutes**.

Requires same-date synchronized NIFTY/SENSEX observations; the sector lane additionally requires the EN468 basket evidence. Fit the historical response of one index to the other's return on earlier dates. The residual is what happened beyond that normal relation. Predict a local option outcome only from lagged, actually available innovations; no claim of a tradable one-second lead from minute close labels.

Start with one bought local option, existing ITM contract rules and fixed limits. Futures information may enter only when the actual contract is liquid and fresh; absence is not agreement. Different expiry calendars do not imply overlapping historical tapes.

**Controls:** local-index-only, raw agreement, old EN33 simple lead, reversed lead direction and stale-mask-only model. Same-date samples must be matched across predictors and targets.

**Pass/lesson:** isolate incremental cross-market information from ordinary beta and asynchronous observations. If it only reproduces the previously too-small lead or lacks matched data, retire it or mark unavailable rather than rename it a successful regime signal.

### EN472 — Transfer the policy across real sampling resolutions

**Four variants:** received decision resolution **one/five seconds** × management polling **five/ten seconds** on the same archived dates.

This is a replay-fidelity and policy-timing family, not four independent alpha sources. Use actual S/Q records only, preserve M-candle controls on the same dates and reproduce the old decision first. The policy must accumulate evidence causally; sampling more frequently does not authorize reading a completed minute early. Never manufacture one-second candles by interpolation.

Where Q is missing, S permits trade-bar path diagnostics but not depth/queue claims. Record exchange timestamp, receipt timestamp, decision and order arrival separately. No actual receipt clock means no claim about subsecond feasibility. Exit targets, stop ties and deadline reserves have the same meaning across resolutions.

**Controls:** coarse M execution, native S execution, genuine Q consumption where available, a fixed-price replay fixture with known ordering. Measure trigger discovery, attainable entry, stop crossing, sale and cash differences separately.

**Pass/lesson:** answer whether coarse replay suppresses or invents value in a fixed policy. A native-date gain cannot be generalized to the 197-date panel. Insufficient native dates mean INCONCLUSIVE, not four losses or four wins.

### EN473 — Test fee-efficient size on a source that actually trades

**Four variants:** initial lots **one/two** × all-in initial premium cap **₹5,000/₹10,000**, inside the actual daily allowance and free cash.

Use fixed D40 intentions; D20 is a named matched control. Unlike EN458, a failed ordered-hurdle parent does not prevent offline financial evaluation. Buy the same contract; if the registered lots do not fit, refuse rather than substitute a cheaper strike. One initial order and the actually permitted exit orders pay their real fees. No additions or recycling profits into more downside.

**Controls:** exact one-lot parent, same quantity on B, equal-exposure gross/net comparisons, fees modeled per order versus an explicitly incorrect per-lot fixture. Forecasts do not become more confident because the wallet can afford more.

**Pass/lesson:** distinguish fixed-fee amortization from leverage and changed availability. Any increased total profit is reported with drawdown, worst day, best-date concentration and normalized exposure. This family cannot turn size alone into a qualified successor.

### EN474 — A prospective falsification study, not another old-data tournament

**Four registered observation lanes:** D20/D40 × **minute execution proxy / received-quote execution model**.

This is an evidence family, not four new strategies. Freeze at most two candidate policies (one per horizon) before any new eligible date. Persist every forecast, side, reservation, intended order, abstention and data-quality verdict when observed. Keep B as an independent control. The Q lane models later depth consumption; paper fills are not exchange-confirmed fills. Missing data count as missing and do not become profitable no-trade sessions.

Use the agreed own-cash mandate for each separately labeled research book; do not add independent-wallet results into a shared return. Predeclare eligibility, minimum independent funded dates, primary net-versus-cost endpoint and a sample-size calculation for an economically meaningful effect. Review mechanics and coverage early; do not change the strategy after each loss.

**Controls:** pre-recorded forecast hashes versus later downloaded replay, original versus deadline-safe policy, identical observable entry populations. Forward dates once scored are never reused as fresh validation for revised variants.

**Pass/lesson:** establish whether either narrow lead persists at all under honest timing. It may reject both. No Production paper book, recorder/export change or provider job is started by this proposal; implementation authority is separate.

### EN475 — Final modular successor challenge

**Four variants:** **B alone / eligible direct-net source alone / B plus source FIFO / B plus source value ranking**.

Choose at most one auxiliary using an earlier-only frozen rule; tie-break toward the simpler twenty-minute source. It may be an eligible improved descendant, but the full lineage and selection search belong inside each prior fold. No retrospective fusion of the best 2026 curves. One true shared wallet, one daily full-loss bound and explicit confirmed-principal accounting govern combined policies.

**Controls:** exact historical B, B with identical new mechanics, separate-policy paths, matched cash-floor controls and deliberately overlapping intent fixtures. Report the historical subset with actual simultaneous offers. If there is none, ranker-versus-FIFO is unexercised, regardless of the total return.

**Pass/lesson:** a broad successor must improve the relevant benchmark after costs and risk, with independently useful dates and later fresh confirmation. A smaller standalone auxiliary is judged against its own positive-net mandate and marginal contribution, not required to beat the entire B book by itself. If none qualifies, preserve B and stop the exhausted branch; do not nominate the least bad cell to satisfy a deliverable.
