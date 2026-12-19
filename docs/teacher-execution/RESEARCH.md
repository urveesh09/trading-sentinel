# Teacher Execution | Research handover

Updated 19 December 2026. For strategy discussions read this first. [RESUME](RESUME.md) and [STATUS](STATUS.md) cover the operating system and broker audits. The last verified Dev code is 3bb333ed. The scheduled reader and trader were running. The last startup log showed paper mode, ₹15,000. No authorization to switch modes, change live settings or push follows from this research.

**Latest update** — [Round 6](#round-6--cutting-the-deep-drops-and-split-exits--19-december-2026): why the deep drops happen. G-safe (no second lot right after a loss, plus a give-back stop) keeps G's profit and cuts losing days by about 30%. Split exits do not save money. Round 5 covers the 11 unseen days and the OI second lot.

## Owner decisions and open question

- Retain the one-lot rule, two simultaneous slots including waiting calls, no daily trade count cap, existing ₹5,000 realized loss lock, entry checks, expiry rules, teacher exits, recovery and square-off. The daily lock blocks new risk after realized losses. Open losses can carry the day below that level.
- The owner does not want to reject most calls because the initial stop is far away. The prior ₹750 estimated risk screen is a benchmark only. Avoid turning it on.
- Test the owner's proposal to raise the stop when 80% of the way from the actual entry to the first target, lock 70% of that distance and increase protection on further gains. Also test dynamic locks, and earlier exits when the trade deteriorates, including option-chain open interest (OI). Never widen a stop. Discuss results before implementation.
- After each research round append the date, question, code and evidence locations, exact variants, assumptions, full results including failures, owner decisions and next checks here. Keep observation, paper behavior and hypothetical changes separate.

## Baseline and evidence

[Six-day review](../research/simulation/teacher-review-20261218/ANALYSIS.md) · [Call ledger](../research/simulation/teacher-review-20261218/calls.csv). Simulation directories are private and ignored by Git. Links require this PC. Preserve those folders. Never commit channel text, session files, raw ticks or credentials.

Dec 10, 14–18 IST. Each day starts flat with ₹15,000. Dec 11 excluded for recorder downtime. 912 posts, 60 usable calls, 54 edited. Earlier wording unknown. 45/60 bids reached 80% of the distance from the lower quoted entry to T1 before the teacher stop by 15:15. Ten were already there. From actual fills, 24/34 reached 80%, 15 after our exit. This is opportunity measured in hindsight. Targets are insufficient evidence of profit.

Current rules returned −₹2,128.54 after ₹1,960.79 costs at posting +1s. Dec 16–18 alone earned ₹902.19. 19 skips above band, six stops before entry, one expiry cutoff. Five initial stops cost ₹4,253.30. 22 early lock exits lost ₹341.41 combined. The ₹750 screen with 80% sale earned ₹400.67 on only nine trades, eight SENSEX. See prior report for 15 arms and message timing tests.

## Current plan and checks

Use a fresh Dev research folder, archived quotes and isolated temporary ledgers. Reuse the observer, resolver, trader and paper broker. Validate all six baseline days, fees, whole-lot depth and no open trades. Compare identical entry rules, target trails, risk exits and OI variants at posting +1s, +3s and final edit +1s. Distinguish the value of OI from price alone. Check trigger slippage and response to timing. No runtime rollout, migration or rollback required. Any later rollout needs a separate decision and paper validation.


## Round 2 | 19 Dec 2026 | Owner's 80/70 proposal

**Decision status.** The owner asked to test and discuss. The running trader is unchanged. The ₹750 filter was omitted from every variant. The last environment check read paper, ₹15,000, two configured owner accounts and default TradeRules. No live-market proof. No new implementation commit, migration, push, deployment or service restart.

### What to compare on the next live paper days

Keep the current book as the control. If separately authorized, shadow the continuous 80/70 rule and the same rule with a price and OI exit. The latter is the most interesting hypothesis from these six days. Keep it isolated from execution. Do not infer approval to change real mode, deploy or alter the current runner.

1. Let E be the actual fill, D = first target minus E. Use the existing adjusted initial stop and retain all ordinary safety checks. Disable the early +3/+1 lock for this candidate.
2. Once a displayed one-lot bid reaches E + 0.8D, trail at the highest observed bid minus 0.1D, rounded down to the option tick. A jump past 80% can lock more than 70%. Never lower the stop. At E = 100 and T1 = 120, bids of 116, 120, 125 imply stops of 114, 118, 123. In this simulation the last traded price triggers an exit and the bid is the modeled proceeds. Broker stop changes may lag or be refused.
3. Before the trail activates, if the bid is at or below E − D, check open interest. Do this on each quote while both conditions can apply. For the same underlying and expiry, take five strikes centered on the called strike (two each side, NIFTY 50-point or SENSEX 100-point spacing). Divide summed put OI by summed call OI. Exit a CE if this ratio is lower than three minutes ago, a PE if higher. The standard stop and expiry checks take precedence. This sign is a hypothesis. OI alone does not reveal which side opened a position.
4. Historical snapshots were sampled every five seconds from earlier packets only. Require all ten leg packets no older than 30 seconds at both snapshots and positive CE and PE totals. Flat ratio or unavailable data causes no OI exit. Never loosen or cancel the existing protection on that basis. Recent packets can contain unchanged OI. One contract-day lacked full coverage (Dec 16 NIFTY 25100 PE, no fill). All 14 first adverse crossings in the +1s distance/OI arm had data.
5. The running teacher_kite.decode_quote returns LTP, bid and ask only. The live trader has no such OI chain. A future paper test needs causal strike subscriptions, three minutes of history, data-quality logging and timestamps for decision, order acknowledgment and fills. Record each original and edit, with actual receipt times. Compare at least 30 new trades over multiple expiries as a review checkpoint. Report by day and index, same entries, skipped calls, stop slippage, time held, net, worst loss and drawdown. Freeze the rules before new observations.

### What the data showed

Independent days with fresh ₹15,000, one lot, displayed ask on entry and bid at trigger with sufficient depth. These are modeled results after costs. The exact 34 control entries including prices were retained in the main distance/OI scenario. Of 24 continuous-trail wins, profits totaled ₹10,808.51. Ten initial stops lost ₹13,121.34. Capturing upside worked better than taking 80% immediately, but did not solve downside.

| Variant | Wins / 34 | Post +1s | Post +3s | Final edit +1s | Exit stress |
|---|---:|---:|---:|---:|---:|
| Current | 15 | −2,128.54 | +647.59 | −739.98 | −3,238.79 |
| Sell at 80%, no early lock | 24 | −3,420.47 | −3,586.46 | −4,840.60 | −3,847.72 |
| Continuous 80/70 | 24 | −2,312.83 | −2,264.48 | −4,885.51 | −4,127.33 |
| Dynamic cost lock plus 80/70 | 22 | −1,353.18 | −1,125.18 | −3,202.00 | −2,655.93 |
| Halfway to initial stop plus adverse OI | 22 | +57.59 | +48.04 | −2,203.92 | −1,127.16 |
| Loss of D alone | 18 | −2,063.39 | −3,433.54 | −3,181.06 | −3,296.89 |
| Loss of D plus adverse OI | 22 | +1,014.48 | +31.81 | −551.36 | −654.52 |
| Loss of D plus opposite OI | 19 | −1,521.68 | −2,557.97 | −3,236.20 | −2,525.18 |

The last three variants also use 80/70. Dynamic means a cost-covering stop once gain covers both half D and twice estimated costs. Exit stress keeps entries and triggers fixed, then uses a one-lot bid at least one second later, holding fees constant. It is a sensitivity estimate. A 1 ms timestamp guard and fixed fees differ slightly from Round 1. Message delays change the set of trades. Never select a delay in hindsight.

The distance/OI exit changed nine results versus continuous trailing. It reduced seven losses and turned two winners into losses. On Dec 15 message 38390 the loss fell from ₹3,685.16 to ₹1,168.01. On Dec 18 message 38751 a ₹421.93 gain became a ₹703.65 loss. Daily net for Dec 10, 14, 15, 16, 17, 18 was −250.94, +1,266.96, −2,465.02, −1,015.59, +1,957.97, +1,521.10. Removing the best day leaves −₹943.49. Worst closed intraday drawdown rose from ₹1,355.53 on the current rules to ₹3,260.09. The same sample was used to form and evaluate these ideas. There is no robust live edge established here.

### Evidence and exact continuation

- [Trail and OI report](../research/simulation/teacher-trail-20261218/ANALYSIS.md) · [Trade ledger](../research/simulation/teacher-trail-20261218/trades.csv) · [Daily totals](../research/simulation/teacher-trail-20261218/daily.csv)
- [Target distance report](../research/simulation/teacher-distance-20261218/ANALYSIS.md) · [Trade ledger](../research/simulation/teacher-distance-20261218/trades.csv) · [Daily totals](../research/simulation/teacher-distance-20261218/daily.csv)
- Both folders under Dev docs/research/simulation have configuration.json, frozen inputs, oi.py, run.py, driver.py, audit.py, report.py, armDD.json, summary.json and validated REPORT.md. Inspect the files locally. For distance/OI use arm distanceOI and timing post1. Original paper control is base. Source quote archive is docs/research/fno/2026-11-16-sn301/_local/archive. The 48 actual input files matched across the two runs. A locked, disposable SQLite shared-memory file in a nested scratch folder was not copied. No input or ledger from that temporary database was used.
- Verification on Python 3.11.9 used python-engine/winvenv/Scripts/python.exe with driver.py, audit.py and report.py in the run folders, then the sentinel-trading-simulation helper report and verify. Both passed. The second summarizer initially named the wrong arms and was corrected before verification. All 18 baseline day/timing paths matched prior entries, exits, stop changes and net in both runs. Fees, wallet, full-lot fills, monotone stops and zero outstanding positions checked. Dec 14 had a 15.4s quote gap in some longer holds. No interpolation.
- For a new experiment, initialize a fresh sibling run using the simulation skill, copy only the sealed input files, preserve the folder depth, freeze configuration and runner, then run the driver, audit, report and evidence checks there. Do not overwrite prior results. The Python harness adapts the real Dev trade logic inside isolated test processes. It never needs a broker login, a bot token or live database for replay. Update this note and link the new evidence.


## Round 3 | Exit research | 19 December 2026

The owner agrees to the A/B/C comparison. A is current, B continuous 80/70, C continuous 80/70 with the distance/OI adverse exit. The immediate task is offline exit research. The owner wants winning trades to have more room when indicators agree, with an entry +2 point minimum once protected. The requested floor is a stop level. Gaps, fees and slippage can still produce losses. Existing stops must never move down. No change to the scheduled paper trader or real settings in this research.

Plan before scoring: compare fixed and cost-aware +2 protection, wider trails on favorable three-minute put/call OI, price momentum via EMA, and combined signals. Check an unconditional wider trail as a control. Separate the original six sessions from Dec 7–9 as an earlier, previously unused comparison. Measure post-exit bid paths without feeding them back into decisions. Verify prior A/B/C trades and costs, whole-lot depth, monotone protection and end-of-day wallet. Existing Dev tests and paper engine run offline with temporary ledgers. No deployment or migration.

### Frozen comparison design

[Round 3 folder](../research/simulation/teacher-exits-20261218/configuration.json). Dec 7–9 contributed 389 additional messages and 33,170,621 archived ticks. The run uses 13 rule sets, three timing assumptions and nine independent sessions, all IST. Same one-lot entries, ₹15k fresh starts and account controls. All new rules retain C’s downside exit. A, B and C remain identical to Round 2 for comparison.

- Let E be actual entry and D = first target minus E. From a peak bid gain of 80% of D, standard C trails the peak minus 10% of D. New rules have a floor of E + 2 or, for cost-aware variants, the greater of 2 and modeled round-trip cost per unit rounded up plus a tick. Only arm once the bid peak is above that floor. Sell if price has already crossed the proposed raise. No active stop is ever lowered. The initial protective stop remains until a profitable stop can be set.
- Room means using a 35% D gap instead of 10% D when the signal is present, subject to the existing stop and protected floor. Test unconditional, favorable OI, opposite OI, upward bid momentum and both favorable OI and momentum. Momentum means the 9-period EMA is above the 21-period EMA and the last bid sample is above the slower EMA. Use completed five-second buckets, require 21 samples, reset after a gap over ten seconds. Opposite OI reverses the profit signal only.
- Also test earlier floor activation after half the target distance and adequate cost coverage, alone and with favorable OI. The second-target variant holds the protected floor until T2 when one exists. Entry caps, teacher stops and the daily lock are unchanged. The 80% milestone may be impossible to protect at +2 for tiny targets. An order price is never a promise of a net gain.


### Findings from the initial 351 replays

All amounts in INR after modeled charges, each day independently flat with ₹15,000. The 1,301 posts yielded 90 usable calls with 83 edits across nine sessions. Earlier statements about B and C's 34 fills concern only the original six days. C had 52 entries across nine days. On Dec 7 it was still in the same contract for a repeat that A could take. Do not compare results as if all ledgers always have identical entries.

| Arm | Original 6 | Earlier 3 | All 9 | Post +3s | Edit +1s | Exit stress |
|---|---:|---:|---:|---:|---:|---:|
| A | −2,128.54 | +2,570.92 | +442.38 | +3,016.00 | −2,112.97 | −1,166.62 |
| B | −2,312.83 | −638.33 | −2,951.16 | −3,590.88 | −9,550.81 | −5,473.91 |
| C | +1,014.48 | +2,605.44 | +3,619.92 | +71.05 | −2,177.37 | +1,275.17 |
| C, wider on favorable OI | +120.42 | +1,966.43 | +2,086.85 | −1,230.72 | −3,270.01 | +283.60 |
| C, wider on EMA | −368.89 | +1,577.18 | +1,208.29 | −1,883.46 | −3,465.87 | −480.46 |
| Earlier fee floor | +542.13 | +1,588.31 | +2,130.44 | +1,509.45 | −2,517.95 | +334.94 |

There were 35 profitable C trailing exits. Within the next 15 minutes, 28 had a one-lot bid at least five points higher and every one also showed a bid below its sale bid. Median best change was +12, median worst −15. Only 15/35 were higher at five minutes, 19/35 at fifteen. This is hindsight, not an achievable sell-at-peak strategy. The OI extension improved 5 results by ₹440.65 combined and reduced 21 by ₹1,973.72. EMA improved 6 and reduced 27. Keep OI as a downside hypothesis. No demonstrated benefit from loosening profitable trades on these signals.

The +2 and fee-aware floors at 80% produced the same net as C in all timing scenarios. Earlier activation cut worst intraday realized drawdown from ₹3,260.09 to ₹2,009.92 at the cost of ₹1,489.48 in aggregate +1s net. Three early floor exits were losses after costs and slippage. The owner’s floor means a minimum requested stop after activation, never guaranteed proceeds. For example trade 38086 had entry ₹144.75, SL ₹146.75, sale ₹145.20 and −₹40.32 net. At +1s Dec 8 alone earned ₹2,500.90 for C. C without it earned ₹1,119.02. The three earlier sessions only added ₹34.52 versus A, and at +3s A leads across all nine. No live green light.

[Interactive comparison](../research/simulation/teacher-exits-20261218/compare.html) · [Methods](../research/simulation/teacher-exits-20261218/ANALYSIS.md) · [Trade data](../research/simulation/teacher-exits-20261218/trades.csv). A follow-up uses the same dates to test pauses of five or fifteen minutes in the ratchet after activation, keeping the chosen floor active. This follow-up is exploratory.


### Timing follow-up and handover

[Timed exits comparison](../research/simulation/teacher-timed-20261218/compare.html) · [Methods](../research/simulation/teacher-timed-20261218/ANALYSIS.md) · [Trade ledger](../research/simulation/teacher-timed-20261218/trades.csv). All 189 replays completed. With the cost floor active after 80%, pausing the ratchet for five minutes returned −₹2,295.76 and fifteen minutes returned −₹4,167.18. Holding at least the 70% stop for fifteen minutes returned −₹1,547.68 despite 35 winners. Limiting a five-minute pause to favorable OI returned +₹1,219.77. C still led at +1s. The timed rules resume trailing from the bid observed on resumption, ignoring peaks during the pause. These variants were designed after viewing the paths.

**Recommendation for discussion.** Retain A/B/C as the agreed paper comparison. For C, a minimum of the higher of two points and fees rounded up plus one tick once protected is compatible with the main replay. Keep the existing tighter stop if it is already higher. Do not automatically widen profitable trails on OI or EMA. Compare speed and actual original messages on new sessions. A future test could study a separate confirmed re-entry after a profitable stop without changing the original stop or silently increasing the owner's exposure. Nothing here authorizes additional entries. A/B/C parallel paper operation has not been installed. Current paper A is unchanged. No implementation commit, environment change, migration, push, deployment or restart.

Reproduction on this PC: Dev 3bb333ed, Python 3.11.9 from python-engine/winvenv/Scripts. Both sibling folders contain configuration.json, sealed inputs, run.py, driver.py, audit.py, report.py and template.html. Reuse the sealed data in a fresh sibling run. The first run used acquire.py for Dec 7–9 and copied earlier frozen data for Dec 10, 14–18. The timed run also uses an archived prior.json per day for C parity. Use the current skill helper to seal before replay, then report and verify after generating the ledgers and HTML. All 54 original A/B/C control paths and all 27 C timing controls matched. The first batch stopped on the final Dec 18 T2 edit case because its verification code expected a quote-driven exit. resume.py verified the sealed runner and finished that one case using the 15:15 clock and the last full bid received 99 ms earlier. Use finished18.json in the initial run. Both evidence checks passed and all dashboard rule and timing selections ran in a Node rendering check. Dec 7 and 14 reconnects, gaps up to 16.88 seconds and unknown original versions limit confidence. Keep raw and derived private data local. Continue appending here after experiments.


## Round 4 | Fewer skipped calls, re-entry and target exits | 19 December 2026

**Request.** The owner asked to keep C and D, add E and F with a confirmed re-entry, apply the minimum protected stop (entry + the greater of 2 points or costs per unit + tick, never lowered, indicators never override the original stop), and explore why nine days earned only about ₹3,600 when the partner earns following the teacher. No unnecessary skipping of teacher calls. Research only: the scheduled paper trader, settings and real mode are unchanged. No commit, push or deployment.

**Evidence.** [Analysis](../research/simulation/teacher-entry-20261219/ANALYSIS.md) · [Interactive comparison](../research/simulation/teacher-entry-20261219/compare.html) · [Trades](../research/simulation/teacher-entry-20261219/trades.csv) · [Teacher scorecard](../research/simulation/teacher-entry-20261219/scorecard.csv). This folder is private (local .gitignore). It has the same nine sessions and the 63 sealed inputs, hash-identical to Round 3, plus index LTP per second from the hashed archive. The Dev 3bb333ed trader ran in the test harness. There were 23 rules × 3 timings × 9 days, in three batches: batch 1 frozen before scoring, batches 2 and 3 designed after seeing earlier results. All days were already seen in earlier rounds, so every result is in-sample. Audit: A, C and D reproduce Round 3 exactly (81 of 81 paths). Fills are at displayed full-lot prices, fees and wallet reconcile and stops never fall. The skill helper's report and verify passed.

**Why the profit is small.** At the teacher's own prices, with no spread, costs or limits, the 88 entered calls score +₹43,264 when each counts its highest target touched. Selling at T1 instead gives −₹7,766, and a stop one target behind gives −₹8,208. 30 calls never reached T1 and lost the full stop, which averages ₹1,413 against ₹669 to T1. Our positive results come from cutting losers early (adverse OI) and protecting near T1. The simulation is not under-counting. Separately, the current entry rule skipped 27 of 90 calls because the first ask was above the band, and all 27 came back into the band within an hour.

| Rule | +1s | +3s | Edit +1s | Wins / fills | Drawdown |
|---|---:|---:|---:|---:|---:|
| C | 3,620 | 71 | −2,177 | 35/52 | 3,260 |
| D | 2,130 | 1,509 | −2,518 | 36/53 | 2,010 |
| E · C + strict re-entry | 3,297 | −1,477 | −3,734 | 46/81 | 3,260 |
| F · C + simple re-entry | 3,032 | −1,902 | −4,876 | 47/83 | 3,260 |
| CW · C + wait for the band | 3,879 | 1,128 | 1,858 | 50/75 | 3,857 |
| CH · C + buy if half the move is left | 4,057 | 1,181 | 1,633 | 52/76 | 3,331 |
| HWO · current without early lock + wait + downside OI | 4,610 | 1,902 | −679 | 45/75 | 4,062 |

**Findings.**
- Re-entry lost money in every version (29–44 re-entries, −₹323 to −₹4,563). Do not add it.
- Holding for T2/T3 lost: one target behind −₹2,244, C then holding under each target ₹3,003. With waiting entries these were −₹5,124 and ₹2,890.
- Waiting for the band (CW) or the half-move chase (CH) instead of skipping is the most useful change. It mostly protects the +3s and edited-text cases. It works only with C-style exits: A + wait lost ₹6,544.
- Firing the OI exit at half the loss was worse.
- Removing the best day leaves C ₹1,119, CW ₹639 and CH ₹954. Every candidate has 4 losing days out of 9. The differences are within noise for nine seen days.

**Recommendation for discussion.** Keep C as the exit, with the owner's minimum stop. Replace the skip-above-band entry with CW or CH in the paper comparison: they take the teacher's calls instead of cancelling them. Keep D as the lower-drawdown variant. Do not add re-entry or hold for T2/T3. Record original message text and receipt times live, because 83 of 90 calls were edited. Implementing CW or CH needs a separate decision, tests and a paper period. Nothing was changed in the trader.


## Round 5 | A second lot and 11 unseen days | 19 December 2026

**Request.** The owner prefers CH over CW: CW buys while the price may still be falling. The owner asked for more past days, and for a second lot (1–2 lots) only when signals such as favourable OI or index confirmation mark the call as strong. The owner suggested D as the base for this. Research only: the trader, settings and real mode are unchanged. No commit, push or deployment.

**Evidence.** [Analysis](../research/simulation/teacher-lots-20261219/ANALYSIS.md) · [Interactive comparison](../research/simulation/teacher-lots-20261219/compare.html) · [Trades](../research/simulation/teacher-lots-20261219/trades.csv). The folder is private (local .gitignore).
- **Sessions.** 20 in total: 11 never used before (Nov 17, 18, 20, 25, 26, 27, 30, Dec 1–4), built from the hashed recorder archive and the saved export, plus the 9 earlier ones. Two named strikes were not recorded.
- **Two-lot prices.** 5-level depth gives the average price for 2 lots.
- **Design.** 37 rules × 3 timings, frozen and sealed before the unseen days were scored.
- **Checks.** 108 of 108 control paths match Rounds 3 and 4. The skill helper's report and verify passed.

| Rule | Unseen 11: +1s / +3s / edit | Earlier 9: +1s / +3s / edit | All 20 +1s | Worst day | Drawdown |
|---|---|---|---:|---:|---:|
| A current | −2,108 / 1,935 / −567 | 442 / 3,016 / −2,113 | −1,666 | −3,288 | 3,916 |
| C | −2,227 / −1,765 / 2,650 | 3,620 / 71 / −2,177 | 1,393 | −2,465 | 3,260 |
| D | −3,108 / −1,228 / 1,196 | 2,130 / 1,509 / −2,518 | −978 | −1,437 | 2,432 |
| CH | 3,599 / 3,933 / 2,612 | 4,057 / 1,181 / 1,633 | 7,656 | −2,191 | 3,331 |
| CH + 2nd lot on favourable OI | 6,900 / 8,204 / 3,026 | 11,118 / 8,945 / 7,540 | 18,018 | −3,438 | 5,176 |
| CH + 2 lots whenever possible | 6,397 / 6,811 / 2,377 | 11,684 / 7,279 / 4,281 | 18,081 | −3,280 | 5,439 |
| D (CH entry) + 2nd lot on OI | −1,474 / 2,771 / 2,494 | 6,377 / 8,135 / 1,606 | 4,903 | −3,669 | 4,401 |

**Findings.**
- **Favourable OI is the only signal that picks better trades for a second lot.** It held on both sets of days for CH: per lot +₹101 vs −₹28 on the unseen days, and +₹160 vs −₹108 on the earlier ones.
- **Other signals.** Index confirmation in the last minute works backwards, because the option has usually already moved. Momentum, "the day is up" and T1 room did not help.
- **Profit sits in a few strong days.** CH's unseen-day profit is one day (Nov 17). Without the best day the unseen 11 are about flat, for CH at 1 lot (−₹73) and for CH with the OI lot (+₹81). Over all 20 days without the best day: CH +₹3,984, CH with the OI lot +₹11,199. Median days are small losses for every rule.
- **The second lot raises the risk.** The worst day grew from −₹2,191 to −₹3,438 and drawdown from ₹3,331 to ₹5,176.
- **D is not a better base.** Its floor cuts winners more than it cuts losses.

**Recommendation for discussion.** Use CH with the owner's minimum stop as the main paper candidate. Run "CH + 2nd lot on favourable OI" alongside it in paper, and keep the ₹5,000 daily lock. Drop C, D and CW as live candidates; keep them only as references. Twenty sessions, with profit concentrated in a few days, are still a small sample: compare on new paper days before any real-money change. The trader has no 5-level depth or OI chain today, so a second lot needs implementation and tests first. Next exit idea: with two lots, sell one on the trail and let the second run to T2 on the minimum stop. That needs partial-sell support in the harness. Nothing was implemented.


## Round 6 | Cutting the deep drops, and split exits | 19 December 2026

**Request.** The owner settled on CH and G (CH + a second lot on favourable OI). The owner asked whether the split exit saves money without hurting profit, why the deep drops happen, and how to reduce losses without hurting profit. Research only: no trader, settings, commit, push or deployment change.

**Evidence.** [Analysis](../research/simulation/teacher-risk-20261219/ANALYSIS.md) · [Interactive comparison](../research/simulation/teacher-risk-20261219/compare.html). Private folder.
- **Data.** Same 20 sessions as Round 5, all now seen, so everything here is in-sample.
- **Design.** Batch 1: 16 rules × 3 timings, frozen before scoring. Batch 2: one combination, chosen after batch 1.
- **Checks.** 120 of 120 base paths match Round 5. Fills, fees and wallet reconcile. Stops never fall: each lot of a split keeps its own stop. The helper's report and verify passed (REPORT_v2 after a text correction).

**Why the drops.** They come from 2–3 losers in a row on choppy days (Nov 30, Dec 1, Dec 15, Dec 16). A loss exit costs about ₹570 per lot, a teacher stop ₹800–1,000 per lot. The second lot doubles that.

| G variant, all 20 days | +1s | +3s | Edit | Worst day | Deepest drop | Losing days total |
|---|---:|---:|---:|---:|---:|---:|
| G as is | 18,018 | 17,149 | 10,566 | −3,438 | 5,176 | −15,627 |
| G-safe: no 2nd lot right after a loss + stop for the day after giving back half of ₹1,500+ | 18,278 | 15,297 | 12,707 | −2,469 | 3,754 | −10,934 |
| Split: lot 2 on the floor until T2 | 19,859 | 16,917 | 5,706 | −3,240 | 5,176 | −16,837 |
| Split: lot 2 on a wider trail | 12,797 | 11,736 | 2,434 | −3,504 | 5,176 | −18,026 |

**Findings.**
- **G-safe keeps the profit** (₹46,282 across the three timings, against ₹45,733) and cuts losing days by about 30%.
- **What hurt.** A ₹3,000 day limit, a hard stop at 1.5 × T1 distance, a no-progress exit and a 2-lot risk cap all cost profit without cutting losses. A 30-minute pause after two losses collapsed on edited text.
- **Split exits** chase more profit; they do not save money, and the results depend on timing.
- **CH at 1 lot.** No change clearly helped.

**Recommendation for discussion.** Paper-test CH and G-safe side by side. Leave split exits out for now. G-safe needs the second-lot sizing (OI chain, 5-level depth) plus two small book rules: no second lot right after a loss, and a give-back stop. All of that needs implementation, tests and paper days first. Nothing was implemented.

### Round 6 follow-up | G-safe-Smart

**Request.** The owner asked to replace G-safe's give-back stop with a check that still takes calls showing a clear chance of profit.

**Evidence.** Same folder, batch 3: [Analysis](../research/simulation/teacher-risk-20261219/ANALYSIS.md#g-safe-smart-batch-3). Across the 20 days, favourable OI with the index not already moved our way in the last minute earned +₹224 per lot with 80% winners (40 trades). Six variants were frozen before scoring; all are in-sample. The G-safe control reproduces batch 2 exactly. REPORT_v3 passed verify.

**Result.** The best variant checks once at the buy moment: favourable OI and the index not already run, otherwise skip the call. Over 20 days: +₹19,374 / +₹16,249 / +₹12,382 against G-safe's +₹18,278 / +₹15,297 / +₹12,707. The worst day (−₹2,469) and deepest drop (₹3,754) are unchanged, with 9 losing days instead of 10. The gain rests on only 5 extra trades on 2 days, so treat it as a tie with a slight edge. Waiting for OI to turn favourable netted about ₹0 on 14 extra trades. One lot only after the point earned less. Nothing was implemented; the owner will decide.


### Round 6 follow-up | G-safe-Smarter

**Correction.** G-safe-Smart never meant one trade after the give-back point: it checks every later call and skips the ones that fail. The point was reached on 4 of 20 days.

**Evidence.** Batch 4 (5 variants plus the 2 controls, frozen, in-sample): [Analysis](../research/simulation/teacher-risk-20261219/ANALYSIS.md#g-safe-smarter-batch-4). Both controls reproduce exactly; REPORT_v4 passed verify.

**Result.** The best variant after the point checks each call once for favourable OI only, and skips the ones that fail: +₹19,780 / +₹16,958 / +₹12,879, against G-safe's +₹18,278 / +₹15,297 / +₹12,707. The worst day (−₹2,469) and deepest drop (₹3,754) are unchanged. It rests on 11 extra trades on 3 days, 8 of them winners. Adding the index condition, one lot only, a stop at the next loss, or a faster loss exit added nothing or lost. Nothing was implemented.
