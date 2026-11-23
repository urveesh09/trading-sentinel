# EN171–EN185: what was built, what paid, and what remains unproved

Implemented all ten requested families and the five additional authorized families: **125 fixed variations**, plus matched controls, references and retrospective nulls. The main registration contains 80 cells; the extra registration contains 45. Both were committed before their financial review. The extra design was frozen before inspecting the main financial results. All held history was already studied. These are development screens, not new evidence of future profitability.

**No variant meets every frozen screen. No forward registration, live strategy, capital limit or Production code was changed.** There are worthwhile mechanical lessons and one large but concentrated historical improvement. Tests prove the implementation contracts, not profitability.

## The most useful results

All amounts below include the normalized fee/fill model and use the **adverse-fill scenario**. Continuous results are one chronological ₹30,000 wallet with unchanged loss brakes and a 50% profit sweep. Independent-session results fund each session separately; they are explicitly distinguished throughout the archives.

|Comparison|Parent continuous net|Variant continuous net|What changes the conclusion|
|---|---:|---:|---|
|EN180:0003 NIFTY: existing shared entries, earned holding lease|₹14,271.75|₹22,689.30|Only three changed parents, all in 2024; removing its best improvement leaves **−₹48.66** versus the parent|
|EN180:0003 SENSEX: existing crossing entries, same lease|₹4,158.03|₹6,022.51|Four changed parents; paired gain after removing its best improvement is ₹698.68, but the recent-period check fails|
|EN183:0006 SENSEX: refresh the strike anchor|₹4,158.03|₹5,404.66|18 trades in total, 15 changed parents; worse drawdown and entry-delay result; paired gain without its best improvement is **−₹148.26**|
|EN185:0003 restricted two-index wallet versus the same NIFTY T book alone|₹12,614.86|₹16,659.17|Only six added SENSEX parents; the calendar is incomplete, so this is a restricted-universe portfolio result|

These are descriptive highest-wallet cells, **not selected or qualified winners**. Choosing the best displayed cell after viewing 125 variations creates selection bias. Nomination files remain empty. The independent gate audit reconstructs that decision from the ledgers.

## Why the large NIFTY improvement is real inside the model, but insufficient

EN180:0003 changes management, not entry direction or capital. When a position earns permission to continue, it replaces the fixed cash-out with a bounded lease, checks fresh price/net progress at renewal and retains its safety floor and hard flat time. The three changed NIFTY days explain the entire independent gain:

|Date|Matched parent net|Lease net|Difference|
|---|---:|---:|---:|
|2024-03-28|₹658.75|₹9,124.96|+₹8,466.21|
|2024-05-09|₹1,198.81|₹232.17|−₹966.64|
|2024-06-27|₹1,008.50|₹1,926.48|+₹917.98|

On March 28 the same normalized one-lot put is bought at ₹7.70. The parent sells at ₹18.60; the lease sells at ₹149.10. That is **19.36 times the entry premium**, before considering the book denominator; it is not a 19-fold wallet return. Net modeled profit is ₹9,124.96 after charges. It is a historical bar-proxy sale, not a confirmed exchange fill.

The system therefore can capture a very large option move in this replay. The unanswered question is whether this exit permission adds value frequently enough. Its +₹8,417.55 aggregate improvement becomes −₹48.66 after removing March 28. The lease does not improve NIFTY's 2026 entries: this version still loses ₹2,849.10 on independently funded 2026 sessions. A visually impressive total is not enough to establish reliability.

On SENSEX it changes four days: +₹1,042.03, +₹1,165.80, −₹205.61 and −₹137.74. Both negative changes are later than the two gains. The recent-period failure is relevant, not a technicality.

**Fill sensitivity is material.** SENSEX's ordinary lease wallet earns ₹4,901.79, below its ₹6,022.51 adverse wallet. The archived October 9, 2025 trace explains the difference: the lower ordinary entry reaches the native gross-doubling target before earning the net-risk lease, closes for ₹982.43, and never enters the lease. The higher adverse entry misses that earlier target, later arms the lease and closes for ₹2,291.93. The existing fee-inclusive arm and gross target have different thresholds; a small fill change can switch the entire management path. `scenario-branch-audit16.json` retains both original traces. No extra configuration was tuned to remove this discontinuity. Adverse fills are one stress scenario, **not a mathematical worst-case bound**, and this sensitivity weakens any promotion claim.

## What every family taught

|Family / variations|Question answered|Result and useful lesson|
|---|---|---|
|EN171 / 8|Can progress renew the native tail's permission to hold?|Every primary NIFTY variation is worse than its already tail-managed parent: paired changes range from −₹3,299.56 to −₹1,038.65. Conditional renewal is not automatically an improvement when the parent already captures the tail. Its value in EN180 depends on the different banker entry/exit stream.|
|EN172 / 8|Can option giveback plus futures damage protect profits?|Zero to five changed parents; no positive paired improvement. The best-wallet cell is exactly unchanged. Extra conditions often cannot act before existing exits. This is limited activity, not proof that futures damage never matters.|
|EN173 / 8|Does waiting for acceptance/retest remove false crossings?|Six to seven changed parents and every variation worse: −₹4,158.03 to −₹3,118.14. Delaying this sparse SENSEX crossing signal removes profitable opportunities as well as failures.|
|EN174 / 8|Can the strike be chosen by the current move's net payoff proxy?|Only one or two changed parents; all worse than the original selector. Cross-sectional sensitivity is a noisy local observation, not an executable forecast. Do not replace the current strike choice on this evidence.|
|EN175 / 8|Can a rejected entry get one fresh, capped retry?|At most two changed parents. Best NIFTY gain is ₹90.92; without its best improvement it is −₹0.14. SENSEX is unchanged. Retries can improve availability, but did not reveal an entry edge.|
|EN176 / 8|Should late entries share one budget with an early banker?|Every variation adds the same ₹152.05 independently over its own early-only comparator; removing the best added day gives −₹1,046.76. Recent performance and drawdown fail. The larger wallet is mostly the profitable early book, not proof of late-entry value.|
|EN177 / 8|Can efficiency/state choose between banking and continuation?|Six to eleven changed parents. Best NIFTY gain ₹232.90 becomes −₹658.48 without its best improvement. A state model needs incremental evidence beyond the fixed tail rule; responsiveness alone does not supply it.|
|EN178 / 8|Does a poor option response to a favorable futures move reveal failure?|At most two changed parents. Best NIFTY gain ₹249.77 remains ₹123.26 without its best improvement and reduces marked drawdown, but two interventions are insufficient. SENSEX is unchanged. Preserve this as a narrow damage diagnostic, not a proven replacement.|
|EN179 / 8|Can bounded marketable exit orders improve executable proceeds?|Financially **inconclusive**: 802 recorder chunks verify, but only one recorded expiry is available against the required ten. The execution kernel has deterministic depth-consumption/restart/lot tests. No profitable fill history was invented.|
|EN180 / 8|Do the fixed components help together, rather than in isolation?|The lease-only mask produces the large gains above. Adding the retry changes no result. The allocation/contract component loses ₹8,909.88 independently on NIFTY on its own and makes the combined version worse. The all-components mask fails. Keep the ablation, not the story that more components must be smarter.|
|EN181 / 9|Would simply giving modest native winners more time work?|All primary variations worse: −₹3,126.98 to −₹240.04. More time without strong incremental justification lets small winners decay or give back. This isolates why a fixed extension is not equivalent to successful tail capture.|
|EN182 / 8|Should the profitable early banker streams adopt a conditional tail?|All primary variations worse: −₹6,591.31 to −₹4,531.51 independently versus their matched one-lot native exits. The highest-wallet cell is only +₹145.40, versus +₹5,108.34 for its matched parent. Successful banking exits should not be replaced wholesale by longer holds.|
|EN183 / 8|Does refreshing/rearming the strike anchor help SENSEX opportunities?|Best cell adds ₹1,246.63 and trades 18 times, versus six for CROSS. Drawdown rises from ₹820.66 to ₹1,283.29; its best improvement supplies more than its total gain. A refreshed universe improves opportunity coverage, but has not established a safer entry edge.|
|EN184 / 12|Can a realized winner fund a small replacement without increasing the day cap?|Most funded replacements are absent or unhelpful. NIFTY's highest-wallet cell adds only ₹0.38 independently and its wallet loses ₹909.70. Best SENSEX gain ₹522.33 comes from one replacement. There is no evidence for repeatedly recycling profit into new risk.|
|EN185 / 8|Does one real wallet across both covered calendars diversify the banker?|Best cell adds the six CROSS SENSEX parents; ordinary and adverse wallets stay positive without a halt, with unchanged marked adverse drawdown versus T alone. Only the support gate fails. There are no overlapping covered dates, so the priority axis is inert. Missing historical SENSEX sessions prevent a full-market diversification claim.|

Nominal variations, repeated controls, aliases and scenarios do not create independent expiry samples. The detailed support counts distinguish changed parents from activated management states. A family labelled INCONCLUSIVE can still contain evidence that its tested variation is economically worse; the label is not a suggestion to promote it.

## Correctness findings and their scope

1. **Elapsed time was made explicit.** Signals use completed observations; an order consumes the next available open under the declared model. Missing minutes consume holding time. Cooldowns and cutoff rejection use wall-clock minutes. Old row-clock references remain separately recorded. Clock changes must not be called strategy improvements.
2. **Canonical cache identity was corrected before financial inspection.** A late-only control's identity must retain its late-admission permission. The original 42 completed records were preserved, the source was re-frozen and the same checkpointed run resumed. Regression and fresh alias audits test actual policy equivalence.
3. **A strict-clock wrapper defect was isolated and corrected separately.** A diagnostic native split runner could incorrectly receive the ordinary time stop after banking its first lot. Registered `manage16.py` preserves the native runner branch. The audit checks all 1,104 non-reference main records and finds zero partial-runner events; their economics and nominations are unchanged. Six diagnostic N/B1 reference records are corrected in a separately hashed archive. The raw main archive and old source remain intact. This defect was introduced in this research wrapper; it is not evidence of a Production/native-engine bug or an explanation of all previous failed studies.
4. **Report-only label and Markdown corrections are explicit.** The extra report inherited an old title/table filename and unescaped cohort separators. `publish_final16.py` corrects presentation and checks table widths; frozen score sources and financial archives are unchanged.
5. **Normalized results remain normalized.** Verified dated per-contract lot/tick/charge schedules are unavailable in these source arrays. The declared 65/20 lots and cost model do not establish historically executable broker returns. Minute open/volume and adverse-price assumptions are proxies; depth snapshots do not prove a paper order's queue fill.

## What to do with this round

Preserve the lease-only comparison as a specific prospective hypothesis: the same entries, risk and contract, fixed cash-out versus earned continuation. Do not combine it with the losing contract/allocation change. Compare net cash, worst marked equity, giveback, entry latency and missed/unfilled exits on genuinely later sessions, without retuning after each result.

Preserve EN178's failure diagnostic and EN183's anchor refresh as unqualified observations. EN185 is a useful, restartable shared-wallet research contract, not evidence that all missing SENSEX history would diversify losses. More old-grid permutations do not repair those evidence gaps.

The next useful evidence is matched forward execution and complete dated contract/session coverage. EN179 additionally needs eligible recorded exit episodes across enough distinct expiries. No data download, Production export or live deployment was performed in this task.

## Evidence map

- Main grid: [ANATOMY15](../2026-11-23-expiry-en171/ANATOMY15.md), [every ledger cell](../2026-11-23-expiry-en171/ANATOMY15-tables.md), [matched components](../2026-11-23-expiry-en171/COMPONENTS15.md).
- Extra grid: [ANATOMY16](ANATOMY16.md), [every ledger cell](ANATOMY16-tables.md), [matched components](COMPONENTS16.md).
- Exact money/events: `ledgers15.json.gz` and `ledgers16.json.gz`, with per-record indexes and checksums. Independent financial/classification/alias receipts are separate from the primary scorers.
- Source registrations: main commits `b3e3746f`, `5e1e6a63`; extra commit `c3755060`. Final result commit is recorded in the delivery and local postcommit receipt, avoiding a self-referential document hash.
