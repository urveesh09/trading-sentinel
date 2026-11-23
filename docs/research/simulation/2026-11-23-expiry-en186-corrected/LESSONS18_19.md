# EN186–EN200: what the larger risk allowance actually bought

Implemented and completed in Dev: fifteen families, **196 registered variations**
(188 primary plus eight pre-financial-review EN196 cap permutations).
Both frozen registrations produce **zero development nominees**. This does
**not** mean every version loses money. It means none passes all its registered
capital, comparison, recency, execution and evidence checks. Nothing is
qualified, activated, pushed or deployed by this work.

All figures below are modeled rupees after the bound fee assumptions, on
already-exposed history. Initial spendable wallet ₹30,000; no borrowing or
short options. Continuous net includes both retained cash and the segregated
profit vault; it is not the ending trading-wallet balance. Never add NIFTY and
SENSEX independent books together as a portfolio result.

## The useful improvement: measured additions, not maximum initial size

These are **descriptive, highest-wallet examples selected after scoring**,
not selected candidates or untouched tests.

|NIFTY comparison|Continuous adverse net|Marked drawdown|Increment in independent sessions|
|---|---:|---:|---:|
|EN187:0012, staged additions|54,105.20|4,416.97|+3,315.52 vs matched no-add|
|Its matched NO_ADD control|49,861.09|4,574.58|—|
|EN196:0005, small scout/gain-limited adds|22,823.34|1,959.03|+683.92 vs matched no-add|
|Its matched NO_ADD control|22,139.42|1,959.03|—|
|EN195:0008, fixed ₹10,000 cap and four-times-wider brakes|112,508.33|13,256.40|0 vs same per-day policy/legacy controller|

EN187:0012 starts with up to ₹2,500, permits a first add after the original
core's net gain reaches 0.5R, and requires rising option prices plus a new
index/futures breakout. Each add is separately paid, capped at ₹2,500, and
shares the same day commitment. It has 37 original campaigns and nine added
tranches. The added tranches contribute **₹3,315.52**, while original cores
contribute ₹49,643.30 across independently funded sessions. Maximum actual
daily commitment is ₹5,938.28, not ₹10,000 automatically on every entry.

The incremental gain survives removing its best improvement day (₹2,510.74)
and its two best improvement days (₹1,725.28). This particular incremental
gain does not come from the famous March 28, 2024 runner. Its year-by-year
increment is +₹785.46 / +₹2,323.27 / +₹1,016.70 / **−₹809.91** for 2023–26.
The full independently funded strategy loses ₹5,563.35 in 2026. Its
continuous adverse book halts on June 2, 2026 and misses 22 later sessions.
Only nine sessions change, below the frozen ten-session management floor.
EN187:0011 on NIFTY does reach ten changed management states and makes
₹53,566.92 continuously, but still fails the halt, recency and static-size
checks. We did not lower the floor or promote either version.

The simpler TIME_ADD control for EN187:0012, which keeps the gain threshold
but removes the additional directional proof, makes **₹54,381.40**
continuously: ₹276.20 more. A stronger breakout confirmation did not earn its
complexity here. This is a concrete lesson against adding filters merely
because they sound intelligent. The LATE_ADD control makes ₹51,829.50;
delaying otherwise-identical additions loses some of their historical value.

The UPFRONT control uses up to ₹7,500 initially. It has a much larger
independently funded result (₹159,851.86), but its continuous wallet loses
₹4,468.26 and stops. Staging risk helps survival compared with this upfront
alternative. It still fails the frozen static-size gate because that gate
also requires beating the independently funded upfront result. That is an
honest gate failure, not proof that the smaller staged version is useless.
The gate is not rewritten after seeing this distinction.

## Yes, the simulation captures the 20-times premium move

On March 28, 2024, EN187:0012 buys **four normalized lots at ₹7.70** and
sells them at the modeled ₹149.10 flat-time fill. Net: **₹36,641.45**;
full daily purchase/fee commitment: **₹2,290.02**. The large-risk EN195:0008
version buys seventeen lots and models **₹155,879.57** on that same day,
with ₹9,655.88 committed. These are paid positions, not multiplication of
the entire wallet by the option's price ratio. Actual historical multi-lot
liquidity at these prices is unverified.

That large-risk version's continuous net is only ₹112,508.33 across the
whole history; independently funded net is ₹209,837.70, of which the March
28 trade contributes ₹155,879.57. It loses **₹18,800.62 in 2026**, and its
marked continuous drawdown is **₹13,256.40**, 44.2% of the initial wallet.
That drawdown spans sessions and does not violate the ₹10,000 daily bound.
The normal-fill continuous net is ₹127,508.76. Its wider brakes keep it
alive where the legacy controller stops, but do not improve its entries.

More initial size is the reason for that particular huge winner. The staged
version does not add on that day. Additions require completed observations,
an executable chase-limited price, whole-lot affordability and the original
time cutoff. Knowing after the session that ₹7.70 became ₹149.10 cannot
justify overriding those rules at the time of entry.

## The actual dynamic risk contract

Default daily allowance is the minimum of **₹10,000 × legacy drawdown scale**
and **one third of opening spendable cash**, fixed at the start of the day.
Legacy scaling is 1 / 0.5 / 0.25 / halt at ₹1,500 / ₹3,000 / ₹4,000 drawdown.
Individual families use smaller initial allocations and permit later paid
tranches only on their observable conditions. Neither an unrealized winner
nor a promised stop releases purchase commitment. All campaigns, wings,
pending buys and exit-fee reserves share the same allowance.

This is deliberately stronger than merely limiting end-of-day net loss:
filled purchase premium and buy fees cannot be recycled into more turnover
after a sale. Fixed sell-order fees and rounding are escrowed; variable sell
fees come from actual proceeds under the bound fee-rate assumptions. Every
cash event is independently checked in integer paise. It is a mathematical
simulation contract, not a broker-enforced guarantee for a future deployment.

An allowance can shrink as the spendable wallet declines. The 50% new-high
profit sweep goes into a separate vault; it cannot fund another trade. An
unresolved exit is written off separately and blocks later admissions.
Exits continue while new entries are blocked. Only EN195 explicitly varies
the lifetime brakes/cash ceiling; no runtime risk setting was changed.

The key mismatch is now measured: a ₹4,000 lifetime entry halt is easy to hit
when one campaign may commit nearly ₹10,000. Wider brakes let the book reach
later winners but also tolerate substantially more loss. That is a risk
decision, not a prediction improvement. Keeping the existing brakes in the
matched controls exposed this trade-off rather than hiding it with resets.

## What each family taught

Every primary/control cell is in [the full anatomy tables](ANATOMY18-tables.md).
Every matched component contrast is in [COMPONENTS18.md](COMPONENTS18.md).
The figures here are highest-wallet descriptions; the full tables retain
bad cells and secondary cohorts.

|Family|Question|Result and useful lesson|
|---|---|---|
|EN186|More capital with explicit lot/campaign caps|Capital scaling, not new alpha. Best NIFTY wallet example ₹45,713.22, marked DD ₹4,144.89; paired independent gain ₹31,014.28. Fails relative DD, ordinary/adverse halt and recency requirements.|
|EN187|Add only after the original position earns permission|The clearest incremental lead, detailed above. Extra breakout proof is not better than the simpler gain-conditioned control. Sparse support and latest-year weakness remain.|
|EN188|Bank part and manage the remaining lots|Some independent improvements, but the best NIFTY continuous example is −₹2,489.16. SENSEX's best example is +₹23,241.89 on few trades. Selling all is a required comparator; a runner is not automatically better.|
|EN189|Use coherent net-gain thresholds for bank/lease decisions|Only 0–5 changed activated states across primary cells. Best NIFTY continuous example −₹542.91; SENSEX +₹22,359.49. Cleaner accounting semantics did not establish a new management edge.|
|EN190|Change contract while separating quantity/spend|The highest-wallet NIFTY example uses the ORIGINAL contract, so its paired contract gain is zero. Other choices alter up to 30 funded campaigns but fail the screens. Previous nearer-contract findings cannot be generalized to every capital level.|
|EN191|Trim on confirmed price damage plus cash giveback|At most five changed management states. No NIFTY change in the highest-wallet example. SENSEX has a small positive component, insufficient to establish a general rule.|
|EN192|Separate banker core and tail wing in one ledger|Sharing budget and capacity works. Some cells are explicitly CAPITAL_RISK_TRADEOFF. Best NIFTY wallet is −₹1,034.62 despite positive independent incremental P&L. A wing must beat putting the same money into the core.|
|EN193|Replace a banked winner with a small fresh tail|At most one activated replacement state. Most money remains the original core. Profit-limited whole-lot replacement is often unaffordable; there is no evidence that the empty replacement pathway predicts tails.|
|EN194|Allocate more to observable strong states|Actual funded paths change, but payoff is not reliably improved versus fixed-high allocation. Delayed-state and shuffled-state controls are retained. A strong-looking market reading is not calibrated confidence.|
|EN195|Align lifetime survival rules with larger risk|Wider brakes have large capital-path effects, but no independent-session alpha: paired per-day outcomes equal by design. Best NIFTY example takes ₹13,256.40 marked DD and loses ₹18,800.62 in 2026. Secondary combined-index path is not a complete portfolio qualification.|
|EN196|Small scout; gain limits permission to add|Original best NIFTY example adds ₹683.92 from only two changed states. Fractions at or below 1 usually cannot fund another same-priced lot. Larger fractions improve activation, but larger per-add caps do not beat matched small caps.|
|EN197|Tighten realized/marked day admission guards|Ten of twelve primary cell/index checks have no changed funded path; at most one changes. A second-campaign admission guard cannot repair a losing first entry or protect a position already open.|
|EN198|Limit requested size using prior recorded volume|All twelve primary cell/index comparisons have identical funded paths. Those constraints do not bind these normalized minute volumes. This is not proof that real displayed liquidity supports the size.|
|EN199|Save allowance for a later campaign|Shrinks early risk, but gives up more independent profit than it recovers. Best NIFTY continuous example +₹22,263.84, paired independent loss **−₹42,505.37**. Earmarking time alone does not forecast the better opportunity.|
|EN200|Use a nearer contract for the earned addition|Most gain-limited variants cannot add a whole lot. At most two changed states; highest-wallet example adds nothing and is identical to its own same-contract control. Contract adaptation cannot help before a paid tranche exists.|

### Eight additional EN196 permutations

These were source-frozen at `8a652c5d` **before primary financial review**,
motivated by lot arithmetic and the rigid ₹2,500 per-add cap. They are eight
more variants within EN196, not a sixteenth family or a post-result retune.
Caps ₹5,000/₹10,000 × gain fractions 2/4 × first arms 0.5R/1R. All share
the unchanged day limit and ₹1,250 initial scout.

The best NIFTY supplemental wallet example, EN196X:0003, makes ₹24,285.35
with ₹1,959.03 marked DD. Its gain versus no add is ₹2,145.93 over eight
states; removing the two best improvement days leaves ₹626.25. It still
makes **₹457.11 less** than its same-settings small-cap control and fails
the static-size/support gates. The ₹10,000-cap analogue has the same
funded paths. The cap itself was not the missing edge. SENSEX improvements
are sparse and include losing extra purchases. Full positive/negative
contrasts: [ANATOMY19.md](../2026-11-23-expiry-en196-capacity/ANATOMY19.md).

## Execution sensitivity is still material

The main full grid includes ordinary/adverse/catastrophe independent sessions,
ordinary/adverse continuous wallets, and one-minute entry/exit delays.
The registered 250-key panel adds nine stress cases (2,250 ledgers).
Every supplemental cell and named control on both primary indices has all
nine extra stresses (576 ledgers). These panels are independently funded
session stresses, not a second complete chronological-wallet grid.

For EN187:0012 NIFTY, independent adverse net falls from ₹52,958.82 to
₹18,384.06 with one-minute entry delay and ₹15,000.64 with two minutes.
The two-minute paired addition benefit is only ₹449.08. The catastrophe
fill scenario loses **₹7,609.31**. For EN195:0008, catastrophe fills lose
₹29,304.67. More size has not removed sensitivity to execution assumptions.

One-minute later exits sometimes improve results because they also lengthen
the hold. This is not evidence that slower execution is safer. ±tick
perturbations can also change whole-lot quantities and triggered paths;
do not expect monotonic P&L. Capacity stresses leave the highlighted examples
unchanged at 1/5/10% recorded bar volume. Minute volume cannot establish
the executable bid/ask queue available to our order.

## Corrections, evidence and what remains unknown

The first version17 adapter wrongly accepted thin-bar closes for new
management/proof readings, and could treat an unknown cash-progress anchor
as zero. I found this by source inspection **before reading candidate P&L**,
stopped its exact workers and preserved all **583 invalid draft records**,
cache and logs. Corrected18 was separately frozen and rescored from scratch;
no invalid result contributes here. Exact scope and archive are linked from
[IMPL18.md](IMPL18.md). The invalid evidence is not deleted.

A later documentation audit found that NO_ADD/UPFRONT controls retain a
`split=True` flag on some late LEASE entries, despite the earlier prose
saying their flags were nonsplit. Inspection of 2,442 control groups found
702 such flags. All route through LEASE safety with a disabled native split
target, never create a native runner, and return the whole open position on
the lease exit. The flag is dormant; monetary paths are unchanged. This
presentation correction is recorded without modifying frozen code or rules.

The dataset is 197 NIFTY and 63 primary SENSEX sessions, with 24 SENSEX
transport sessions scored separately. EN195's 260-date union is a restricted,
nonoverlapping-date research path, not all available market opportunities.
All sessions have been studied. Lot sizes are normalized to 65/20;
dated lot/tick/freeze/fee specifications and true multi-lot depth/fills are
unavailable. Completed minute bars cannot validate subsecond decision speed
or our place in an exchange queue. Nothing here is a new broker fill or
a live performance audit.

## What I would keep, and what I would test next

1. Keep the shared paise cash ledger, immutable original-risk/add clocks,
   reservation and retry mechanics. These are verified infrastructure gains;
   they do not make a market forecast correct.
2. Keep staged additions as a specific **development lead**, and compare
   the simple original-core gain permission against the extra breakout proof.
   The latter currently adds complexity without return. No forward candidate
   is registered from these results because the frozen screens nominate none.
3. Treat total-day allowance and lifetime drawdown policy as separate choices.
   A future fixed-risk survival study should vary starting trade size and
   lifetime loss tolerance together, report retained wallet plus vault and
   latest-year loss, and never reset away losses. Do not enable four-times
   wider brakes merely because its biggest historical total is attractive.
4. Make one-lot arithmetic a preflight constraint. A one-lot position with
   gain fraction ≤1 cannot fund an equal/more-expensive whole added lot.
   Design additions/replacements around executable quantity, not a nominal
   percentage ladder that is usually dormant. See [LOT_QUANTUM18.md](LOT_QUANTUM18.md).
5. Before any live-size proposal, verify dated contract/fee/volume units and
   replay actual depth at the intended contracts and quantities, with adverse
   fills and measured latency. A price multiple on a chart is insufficient.
   Fresh expiries must assess the frozen rule; more variations on this same
   history cannot manufacture independent evidence.

These are recommendations for a next registered study, not unimplemented
requirements of this completed family run. There is no pending strategy
implementation, scoring or audit in this round.

## Research grounding

An expiry buyer needs the move's direction, size and timing to beat premium
decay and trading friction; observing a large high/low afterward is not a
forecast. The option-buyer time-decay mechanism is described in
[Zerodha's Theta chapter](https://zerodha.com/varsity/chapter/theta/).
It explains a cost, not an expiry trading edge. Repeated strategy selection
on exposed history also creates selection bias; see the authors' primary
paper [The Probability of Backtest Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).
Our frozen screens are descriptive safeguards, not calibrated significance
or a substitute for new data. Dated specifications require exchange
evidence such as [NSE contract information](https://www.nseindia.com/products-services/equity-derivatives-contract-information);
today's specification is not proof of a historical contract's lot size.

Verification commands, counts, source commits, portable evidence and limits:
[VERIFICATION18_19.md](VERIFICATION18_19.md).
