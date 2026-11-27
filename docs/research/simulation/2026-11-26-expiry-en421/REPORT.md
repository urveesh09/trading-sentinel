# EN421–EN435 expiry research results

No policy qualified as B's successor. Higher-delta options opened up more affordable actions, and the loss-based ledger preserved the modeled daily downside bound. The strongest positive alternatives relied on too few dates, lost under a fill stress, or carried materially larger drawdown.

This run used 197 NIFTY expiries from January 2023 through October 2026 and 63 SENSEX expiries from July 2025 through October 2026, all previously exposed. EN425 and EN426 used the strict 151-session NIFTY morning cohort from February 2023 through December 2025. The existing morning evidence supplied zero eligible SENSEX sessions. Figures are modeled after fees in rupees, using observed archived OHLC, normalized lots and tariffs, synthetic spreads, and later-bar execution.

## Continuous protected wallet

| Book | Index | Ordinary net | Adverse net | Funded dates, ordinary / adverse | Marked drawdown, ordinary / adverse |
|---|---|---:|---:|---:|---:|
| Exact inherited B | NIFTY | ₹36,885.32 | ₹41,108.13 | See archived B receipts | ₹4,889.75 / ₹2,583.38 |
| EN422 original OTM, equal ₹10,000 ticket with fitted quantity, B events and no adds | NIFTY | ₹91,890.60 | ₹125,287.02 | 32 / 27 | ₹19,750.31 / ₹17,697.27 |
| EN422 one-lot ITM, B premium exit, B events | NIFTY | ₹21,334.92 | ₹5,602.10 | 30 / 26 | ₹5,108.85 / ₹6,853.25 |
| Exact inherited B | SENSEX | −₹1,569.77 | −₹3,478.73 | See archived B receipts | ₹2,661.70 / ₹3,535.62 |
| EN422 one-lot ITM, B premium exit, active pre-cost-gate trend events | SENSEX | ₹5,914.91 | ₹4,637.14 | 14 / 13 | ₹3,952.55 / ₹3,885.96 |
| EN423 one-lot ITM, 0.5R net target and 35% premium invalidation, legacy turnover | SENSEX | ₹1,401.83 | ₹768.74 | 6 / 5 | ₹1,590.35 / ₹1,272.05 |
| Same EN423 policy, FIFO loss controller | SENSEX | ₹1,671.71 | ₹153.73 | 6 / 5 | ₹1,590.35 / ₹1,272.05 |

The NIFTY equal-cap control held the same entry source and bought more of the original eligible contracts. Ordinary net fell to **₹326.15** after deleting the two best dates, with marked drawdown about four times B's. Its independently restarted catastrophe arm lost ₹14,622.60. The core NIFTY one-lot matrix did not match B's complete policy, and the exact B source arm retained its archived economic entry events. The larger set used all persistent trend impulses before the cheap-option gate.

The SENSEX ITM result added four positive dates and five negative dates versus its matched one-lot OTM ordinary wallet. Removing its top two dates produced **−₹1,716.01 ordinary and −₹2,978.23 adverse**. An independent one-minute delayed-entry arm lost **₹846.39**, and the catastrophic price arm lost ₹988.04. The full sample's matched OTM comparison funded seven fewer campaigns in the ordinary path.

SENSEX's first-passage model selected 33 overlapping action candidates across six earlier-calibrated test dates, producing a larger action-level diagnostic than the wallet could realize. The funded legacy wallet lost **₹1,338.88 ordinary and ₹525.64 adverse** after removing its top two dates. FIFO reduced the adverse result from ₹768.74 to ₹153.73. The actual funded fills and exits matched their bound action labels 46 times in the legacy wallet and 48 times in the FIFO wallet across the two mandates and fill arms.

## All families

| Family | Status | Result |
|---|---|---|
| [EN421](family-results/EN421.json) | Capital proof and replay | Whole-campaign and FIFO risk release added zero campaigns across the matched B and active-source comparisons. One SENSEX two-slot active ordinary path changed, giving up ₹216.26, with no net campaign increase. |
| [EN422](family-results/EN422.json) | Replayed | Six contract/exit cells in two source contexts, plus the equal-cap OTM size control. NIFTY's one-lot high-delta lane did not repair the wider entry population. SENSEX's strongest ITM lane lost with modest latency and top-date removal. |
| [EN423](family-results/EN423.json) | Limited wallet replay | One SENSEX cell cleared the earlier-only action screen. Wallet results stayed too concentrated. Other cells stopped at action economics. |
| [EN424](family-results/EN424.json) | Replayed | All six primary cells had a negative continuous wallet under at least one fill model in each index. The strongest NIFTY ordinary primary case was ₹1,661.02 with an adverse result of −₹2,775.96. |
| [EN425](family-results/EN425.json) | Partial coverage | Corrected morning binding exposed actual funding. Three NIFTY primary cells funded and lost under both fills. The 30-minute failed-drive cell recorded zero historical funded actions. SENSEX stayed at feasibility. |
| [EN426](family-results/EN426.json) | Partial coverage | The best ordinary NIFTY primary was ₹18,594.25, with −₹2,047.21 adverse. Two dates accounted for more than its ordinary net. |
| [EN427](family-results/EN427.json) | Replayed | The index-only failed-push NIFTY case made ₹4,649.77 ordinary and ₹2,858.14 adverse on two and one funded dates. The positive SENSEX case used one date. |
| [EN428](family-results/EN428.json) | Action diagnostics | The NIFTY ATM variance prototype selected six positive-predicted actions before the economic gate. Their net was −₹6,568.00 ordinary and −₹2,648.66 adverse. The pair gate did not open. |
| [EN429](family-results/EN429.json) | Blocked by data | The sealed minute panels contain zero next-expiry contracts. |
| [EN430](family-results/EN430.json) | Action diagnostics | The six discrete shock models were fitted on earlier dates. Every primary cell selected zero actions at the joint positive-net threshold. |
| [EN431](family-results/EN431.json) | Blocked by support | The planned source-triggered sample fell short of the earlier-date/action requirements. No path model qualified to fit. |
| [EN432](family-results/EN432.json) | Blocked by data | The received futures and option depth sequences needed for executable flow were absent. |
| [EN433](family-results/EN433.json) | Blocked by data | The panel lacks dated constituent weights and synchronized component evidence. |
| [EN434](family-results/EN434.json) | Blocked by data | The panel lacks authenticated first receipts, version history and pre-event consensus. |
| [EN435](family-results/EN435.json) | B fallback | Zero earlier-only parent admissions. The six registered cases reduce to exact B or the referenced EN421 B release fallback. A new integrated policy and cross-index funding remain untested. |

## Capital and execution findings

EN421 distinguishes paid turnover, gross lot losses, retained campaign exposure, pending buy risk, exit reserve, cash available after reserves, and quarantined intraday profit. Its independent proof checked **19,515 transitions in 1,200 randomized journals**. It simulated zero-value open options after each transition, pending liabilities, partial buys/sells, confirmed cancellation, out-of-order and duplicate confirmations, and checkpoint/restart. Whole-campaign release holds original all-in exposure and the campaign's fixed exit cushion until flat. FIFO release retains the realised loss of each closed losing lot. The historical replay reserves a conservative buy-fee cushion per pending lot, with each actual modeled order charged once. The two protected mandates and the historical B comparator are separate. The published bound is conditional on normalized charges, same-segment credits, and the at-most-one charged sell per exited lot research model.

The two implementation defects matter for interpretation. The first EN425 adapter inherited an afternoon gate. An explicit opening/midday clock binding restored its registered candidates. The first funded EN423 attempt identified an inherited B exit overlay that could override custom index, structural or first-passage decisions. The revised dispatcher isolates those exit domains. Earlier result indexes and raw books are retained, and the current receipts use corrected lanes. The B premium controls continue to use the original exit path.

## Verification and scope

- Exact complete B and L records matched for both indices through the original dispatcher. Four archived EN400 morning controls were checked and retained. All 260 minute tapes matched the prior frozen hashes.
- Independently reconstructed **93,414 execution prices and whole-lot quantities**, **550,326 low/close mark pairs**, and **281,546 daily replay records** over **2,106 paths** and **182 accepted books**. The archive restore decoded 648 files. [Verification and archive index](verification.json)
- Checked 260 model-label files, 590,844 directional outcome arms, 36,794 pair outcome arms and 1,162 earlier-data fit vintages. This check independently verifies recorded execution prices and calibration chronology. Full independent signal reconstruction, model refits and every economic selection decision remain outside it.
- The run covers all 76 registered outcomes at the stated stage. Some named older-source and model ablations remain open, including exact older EN13/32/44/14/30 event remapping, the earlier EN403 specification on the new labels, separate shuffled shock controls, and all prospective tests. The matched contract/exit controls, fixed adverse fill arms, capacity and spread stresses already run have separate receipts. No authenticated historical tariffs or quote sequences were reconstructed. The two continuous capital mandates are bounded research wallets rather than broker accounts.
- New research artifacts and family commits live in Dev. Production, normal F&O source, live settings and databases were outside the change. Push and deployment did not occur.

[Checkpoint and reproducible commands](CHECKPOINT.md)
