# Instructions for the successor expiry research agent

## Mission and boundaries

The owner wants an automated, fast, causal expiry trader that captures valuable opportunities while limiting losses. A research family is a coherent question with several finite variations and matched controls, not one attempt, an unlimited optimization or a promise to discover profit. Learn why each component works or fails; retain failures and inactive cells. The owner values precision and completeness over a quick encouraging answer.

Research capital authorization is a ₹30,000 starting wallet with a maximum ₹10,000 aggregate daily loss authorization, fully paid long options, no borrowing, margin, top-ups or funding from another division. The ceiling is not a required bet, an initial order size or evidence of forecasting confidence. Reserve the full premium and charges rather than a hypothetical exact stop fill. The existing protected policy can authorize less than ₹10,000; do not silently remove it to spend more.

Work in `C:/Users/Urveesh/Desktop/trading-sentinel` only. Production is `C:/Users/Urveesh/Desktop/Production_Trading-sentinel`. Read both applicable AGENTS instructions and the four current guides: [SYSTEM_GUIDE](../../../SYSTEM_GUIDE.md), [SYSTEM_CODE_ATLAS](../../../SYSTEM_CODE_ATLAS.md), [NEXT_AGENT_PLAN](../../../NEXT_AGENT_PLAN.md), [HANDOVER_CHECKLIST](../../../HANDOVER_CHECKLIST.md). Changes flow through GitHub; never edit Production, copy research settings there, restart services or call a broker as part of a simulation. Normal F&O, Penny, partner messaging and existing main/shadow registrations remain outside this assignment.

Use the installed `C:/Users/Urveesh/.codex/skills/sentinel-trading-simulation/SKILL.md`. For a new download use the applicable `expiry-download` / `breeze-history-download` skill and its exact restrictions; historical authorization of a different request is not today's quota. Never inspect credentials in output. A research task does not authorize Telegram messages or orders. Production exports and forward deployment require the user's applicable instruction; no export or new acquisition is needed to read this handover.

Do not push the branch automatically. There are other agents' unpublished commits and large archives. Preserve dirty files, the index and other agents' documentation tails. Record Git status and SHA first. Do not reset, clean, switch branches, pull or overwrite shared work to make a run convenient. The user may ask this reviewing agent to audit your output before any promotion.

## What exists and what the latest result means

The core book is still **E03.2** in the historical runtime discussion; this handover does not verify its current deployment. It is not the same strategy as the research parent **L**. EN55 is a separate learned E03.2 forward candidate with passive-fill uncertainty. EN87 is an OI-gated E03-derived lead. P21 is the staged-additions reference. L is the no-chase trend stream, EN275:0005. Do not use these names interchangeably or claim to beat E03.2 by comparing against an artificially weak one-lot control.

The latest round has 95 primary cells and 345 financial ledgers. Its mechanics and selected monetary claims are supported by this turn's [targeted review](REVIEW29.md). No qualified successor emerged. Some historical changes clearly improve particular measurements; they remain thin, selected on exposed history and execution-sensitive.

| Mechanism | Evidence worth retaining | Qualification |
|---|---|---|
| No chase for the trend stream | L improves its old 8% chase comparator | Tight limits alter which trades exist; the same limit hurts P21 |
| Cost gate C | Small improvement to L, removing some weak entries | Local forecast-strength filter, not proof of fair-value mispricing; removes a winner too |
| Paid add A at 0.5R0 | Modestly increases the two useful 2026 winners | Additional paid exposure; compare upfront size, common risk and both controllers |
| EN304 stall / EN305 hold-value exits | Improve a few already-profitable campaigns and some delayed arms | Two to four cases; sample concentration remains severe |
| Protected cash floor | Avoids legacy halts in some ordinary accounts | Changes capital policy; not an entry edge or a guarantee of survival/profit |
| Cross-stream concurrency | Lets a blocked large winner trade in a fresh-session simulation | The legacy chronological wallet can halt before that date; needs a matched-controller test |

For L, NIFTY 2026 net is ₹4,351.91 adverse and ₹1,994.49 ordinary. There are 43 sessions, four adverse funded dates and eight ordinary funded dates. All-history adverse support is 20 campaigns on **18 dates**, not 20 expiry days. The 2026 opportunities retained by L are dominated by March 2 and September 1. Exit improvements do not discover new winners. A ₹10,000 loss allowance does not make all ₹30,000 earn the winning option's return.

## Definitions to preserve exactly

| Name | Exact source identity | Main meaning |
|---|---|---|
| L | EN275:0005; `REF29:L` | h3 CUSUM, trend gate 0.60, 1% initial limit, native LEASE |
| C | EN287:0004; `REF29:COST` | Two-minute local option-response gate, 1.5 one-lot round-trip-cost hurdle |
| A50 | EN298:0005; `REF29:A50` | One paid same-contract lot at 0.5 original R0 |
| P21 | `REF29:P` | Archived staged-additions reference with its own entry/management path |
| C+A protected | EN313:0008 | C and A50 under PROTECTED; small development lead |
| Stall | EN304:0004 | Bank all after a doubled option stalls on a four-minute reading, twice confirmed |
| Hold value | EN305:0001 | H=2, uncertainty=0, incremental future liquidation value; buy fee is sunk |
| LEASE_V2 | EN292 corrected round-28 arms | Correct portfolio L lifecycle; old EARLY outputs remain preserved |

Descriptions are navigation, not implementations. Copy effective frozen settings through the registry and prove parity. Original R0 is the initial premium plus reserve, never reset by an add. Whole lots only. Failed price admission, capacity blockage, missing data and no signal are different outcomes.

**Fresh sessions** reset a hypothetical ₹30,000 each expiry. **Continuous** runs one chronological cash/vault/controller path. Never sell a fresh-session sum as a funded account. **Marked drawdown** includes declared liquidation marks; it differs from closed-cash drawdown. **Gross option multiple** is not a wallet multiple. **A signal** is not an order intent, fill, campaign or funded date.

Ordinary, adverse and catastrophic fills are model assumptions. A worse padded buy price can cross a 1% limit, reject a loser and improve net. Report shared versus exclusive fills before making an execution claim. A candle volume-capacity rule is not displayed depth. A historical trade after a resting order's arrival is necessary evidence in some models, never proof of our exchange queue fill. Paper orders do not join the exchange queue either.

## Research engine map

Start with [IMPL29](../2026-11-25-expiry-en299/IMPL29.md). The round-29 folder is a standalone, offline research extension:

- `round29.py`: imports immutable round27/28 and their ancestry. Its module-path imports are intentional; name collisions have caused verifier defects before.
- `families29.py`: stable IDs, finite axes, controls, references, effective settings, cohort eligibility and signatures.
- `signals29.py`: causal plan generation. Re-evaluate source signals from data; do not feed archived decisions as new candidate signals.
- `hooks29.py`: new behavior; absent settings must leave ancestors inert.
- `make_engine29.py` / `engine29.py`: asserted, counted hook changes on the frozen ancestor, rather than an unreviewed copy with hidden changes.
- `run29.py`: exact-reference parity, counts-only calibration and activation, source freeze, one-time score, continuous wallets and delay arms.
- `verify29.py`: separate finance, inventory, marks, depth proxies, wallet controller and rule checks. EN307's OI reading is reused, not fully independently reimplemented.
- `stress29.py`: primary-cell/control stress sampling, restarts and archive restore. The prior panel is not every stress for every cell.
- `evaluate29.py` / `report29.py`: descriptive screening, changed-campaign anatomy and reports. Statistical screens do not make exposed data fresh.

Imports ultimately reach earlier engines, the data adapters and frozen policy functions. Do not rewrite that hierarchy wholesale to simplify a new family. Build `round30`, `families30`, `signals30`, `hooks30`, an asserted engine extension, and separate output/cache paths. No family has been implemented by this handover.

The stable interpreter used here is `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`. Use explicit UTF-8 and LF for byte-hashed artifacts. The PowerShell console may use cp1252; do not confuse an output encoding exception with a strategy failure. Avoid printing huge single-line JSON; inspect keys, counts and selected fields.

## Data and portability

The common minute cohort is 197 NIFTY / 63 SENSEX expiry afternoons, already used repeatedly. Underlying, futures and option bars need their own clocks, warmup, availability and gaps. Existing bindings in the freeze ancestry are the authority. Hash the database or immutable snapshot actually opened, and include session exclusions. Do not repair a missing series by future-filling or theoretical options.

Known local evidence includes the previously processed `full-seconds-20261124.zip`, with November 17/19/23 sessions and a partial November 9 session; see the round-24 review inventory for the exact series, not the zip's name alone. The read-only extracted SQLite used by these studies is `../2026-11-24-expiry-en246-review/_local/candles-1second.sqlite`. Prior recorded hash: `e28375e0cccbfc6bf575f059e046e2a6fb8f8a4aaaf70754c383d809f25718aa`. Verify before use; this turn did not re-open that archive. Partial November 9 is not a complete expiry lifecycle sample.

The existing exported recorder data is outside Git at `C:/Users/Urveesh/sentinel-operations/tr01-export-20261118`; only November 17 was a qualifying exported expiry for the prior depth work. It has no L signal in the latest study. Do not call another day's depth evidence of an unobserved L fill. A new signal may have events there, but one day still cannot validate expected returns.

Minute research uses normalized NIFTY 65 / SENSEX 20 lots and declared research fees. Historical cashout examples are not proof that those lots, fees or contract dates were broker-tradable in the year quoted. EN321 explicitly separates dated-contract feasibility from normalized signal economics.

Large ledgers live under ignored `_local` directories and hash-indexed archives. A Git clone alone can therefore be incomplete. Before starting, verify every required indexed file exists; report missing archives instead of regenerating evidence and pretending it is the old run. Keep public manifests and portable relative paths alongside any original absolute binding.

## What went wrong and must not recur

1. Most experiments alter the same sparse parent entries. Exits cannot create winners on days with no entry, and bigger size scales weak entries too.
2. Fat-tail books depend on rare large days. Protecting every small gain can destroy the few winners that fund losses; holding every loser longer is not the remedy.
3. Repeated search on the same dates selects lucky settings. A pre-score commit prevents tuning inside that run but does not erase hundreds of earlier searches. Retrospective walk-forward remains development evidence.
4. Some thresholds cannot bind, whole-lot rules alias, or a one-lot half is impossible. Count activation and establish geometry before money; never tune from the ensuing P&L.
5. The permanent legacy brake can make apparent later profits unfundable. Show continuous ordinary/adverse/catastrophic paths and first halt dates, not just fresh sums or one favorable fill model.
6. Components fight for campaign slots, cash, quota and data capacity. Separate identities and shared depth; no free independent hidden wallet or uncharged added premium.
7. Minute delays, asynchronous closes and assumed resting fills can dominate tiny alpha. Faster execution matters only after a causal signal and an executable price exist; it cannot predict an unseen future move.
8. Past research defects were real and versioned. In particular: quote-availability corrections in round18; prefix/cache validity in earlier rounds; quote arrival-time defect in round24; EARLY/LEASE control mismatch in round27/28; ordinary continuity qualification in proposal29; EN300 path coverage and pre-freeze money exposure in round29. Read their exact correction documents via HISTORY, not a chat recollection.
9. A verifier can share a defect with the engine. Reproduce cash and predicates independently; parity proves reproduction, not economic truth. Counted passing assertions are not an independent profitable strategy.
10. Never ask the owner to approve a vague next action when authorized Dev work can be made concrete. Conversely, a documentation proposal does not silently authorize deployment, exports, new broker calls or changing a frozen forward test.

## What to stop recycling without new evidence

No new standalone family for ≤3-minute queued signals, uncertain-cue memory, unfilled no-chase satellites, fee cushions that never bind, fractional headroom or OI veto thresholds. Do not repeat a failed family under a new name. A genuinely different input, event clock or comparator can justify a revisit, but document the change and list exact aliases before scoring.

Retain C, paid A, no-chase L, the EN304/305 exit hypotheses and protected-controller accounting as controls. Preserve the early successful OI result as an observation in its original context; later scout-veto failure does not mathematically disprove every OI use, but it removes a reason to spend another slot tuning the same veto.

## Next action and reviewer handoff

The next ten finite families are in [FAMILIES30](FAMILIES30.md), with 66 primary cells and explicit unsupported scopes. Four change entry generation, one checks executable quote timing, one tests exit interactions, one separates controller/concurrency, one audits dated contract affordability, and two test fixed integrations. This is a research plan, not a forecast of success.

Before developing, read the assigned family's old relatives from HISTORY, verify current files and archive availability, then follow [DEVELOPMENT](DEVELOPMENT.md). Freeze a written plan, actual implementation deviations, effective settings and source/data hashes. Ask the reviewing agent for an audit only after presenting concrete source, tests, receipts, all cells and failures. No live promotion follows automatically from an attractive historical row.
