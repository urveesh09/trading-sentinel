# Final focused reconsideration (R2): EN564–EN573

**Proposal:** `C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation/2026-11-28-expiry-en564-plan/PROPOSAL-R2.md`
**SHA256:** `2ac0f9f5493690f9a396eea6ffef6365a4c74ddba7f854caa05f5decbd83c7e8`. This is the owner-supplied value. I did not recompute it, because I have no shell. I did not open packet-r2.json, as instructed, so I have not checked that it binds this hash.
**Base HEAD:** b8b523ad.
**Reviewer:** family-verifier, claude-opus-5-5, the same persistent session 6286b6c6-1a92-432c-8e4c-aad5d79a4a77 on the claude2 account. Read, Glob and Grep only.
**Scope:** second and final exchange. This is a planning review only. It is not a validator verdict, and not a PASS for any old or new implementation. The carried families EN554, EN555, EN561, EN562 and EN563 were not reviewed, validated or rescored.

**Read-only note on R1:** the tripwire flag in R1 came from the planner writing to EVIDENCE.md while R1 ran. That is recorded in ISSUES_R2. My R1 made no writes; it had no tool that can write. I cannot tell whether my R1 read of EVIDENCE.md came before or after the planner's addition. That has no bearing on any finding.

## What I checked this round

- **ISSUES_R2.md**, in full.
- **PROPOSAL-R2.md**, read once in full (655 lines).
- **Two planner code claims, checked by grep:**
  - `signals22.router_states` (en226/signals22.py:574-594): raw TREND is `E > b + w` with same-signed index and futures moves, two confirmations and a 3-minute transition gap. With b=.60 and w=.10, the old gate was ER > .70. That confirms the V11 correction.
  - `core40.event_episodes` (en436/core40.py:212-237): directional-change episodes on minute closes between 13:00 and 15:00, with a 20-minute reset and episode thresholds. That confirms V12: EN572 is not a new concept.

My engine knowledge comes from my R1 reads in this session: bar_replay, bars, workflow and engine.Settings/Intent.

## Issue resolution

| ID | Status | Note |
|---|---|---|
| V1 sparse menus | **Resolved as scoped; remedy disagreement recorded** | See the V1 section below. |
| V2 opposite ceiling | Resolved | EN565's opposite arm uses its own fresh close at the return. In EN569, both arms use their own fresh close at the failure clock. Tokens stay frozen. |
| V3 complete bins | Resolved | One coverage mode per index, chosen before money from availability counts only: STRICT, or OBSERVED_PARTIAL (54 of 60 seconds, start within 5 s, end within 2 s, no gap over 5 s), with witnesses kept and no filled seconds. **Preference:** STRICT is locked in once it supports just 3 dates with 10 selection clocks each, which can leave the roster much smaller than the fallback would. That is a power cost, not a bias; both counts stay in the report. **Implementation:** the engine's `Bar` keeps only `leaves` and `last_source_end`. The first-start and gap checks must be computed in the policy from native 1 s bars, with tests. |
| V4 stale range | Resolved | Selection at minute:01. With a 1 s lag, `latest`/`observed` include the bar ending at minute:00. The engine's phase grid supports 13:00:01, and 13:00:01, :11 and so on for EN566. Rolling segments ending at t−1 nest R-S exactly at the minute refreshes. A synthetic identity test is required. |
| V5 1 s executor freshness | Resolved | Disclosed and counted, including skipped safety marks, with no private relaxation. |
| V6 first-break selection | Resolved | Disclosed. No claim that the break arm is an unconfounded predictor. |
| V7 failure horizon | Resolved | Failure must be available strictly before `min(break+120 s, 15:00)`. The anchor is the break clock. A gap ends the episode. One intent per episode. |
| V8 calendar | Resolved | One common 09:30–15:00 calendar for every S study. R-S ignores earlier calls without changing its state. The afternoon arm's cue and intent hash must equal the afternoon-only run. |
| V9 paid cost | Resolved | An opt-in, position-aware bar exit callback plus an S matched-purchase evaluator, with the legacy default and parity kept. The reopening of early profit-taking is scoped to a stall plus a fee-positive condition. |
| V10 gaps | Resolved | Three-way partition. UNDETERMINED_GAP is excluded from both subgroups. |
| V11 gate identity | Resolved (planner correction, verified) | EN568's index-only ER ≥ .60 is new, fixed and unproven. It inherits nothing from EN241 or EN275. |
| V12 event prior | Resolved (verified) | No conceptual novelty is claimed. The only reopening basis is the native 1 s contract. Up-changes buy calls and down-changes buy puts. Clock distributions are reported for all events and for the first six admitted intents. |
| V13 dated units | Resolved | A dated lot, tick and increment table with contract-specific sources, built in batch E, gates any dated-rupee money. |
| V14 sequencing / ceiling | Resolved | Batch E runs independently of old batches A–D. At most 276 eligible dates. The ceiling is 19×276×6 = 31,464 books (my arithmetic agrees). |

## V1: both positions

**Mine (R1):** a universal causal moneyness band inside R-S.

**Planner's (R2):**
- Keep the implementable wallet over the full nearest-observed menu, and forbid any pure direction or time-of-day claim from it.
- Census the actual menus first.
- Predeclare fixed reporting cohorts: near-menu (within two evidenced strike increments) and same-strike for call/put pairs. Report every moneyness and menu stratum.
- Mark a comparison unsupported if its cohort has fewer than 3 dates or 10 episodes.
- Never use facts known only at the return to filter earlier break orders.

**My reconsideration:** this repairs identification for attribution claims without adding a trading gate based only on row-count inference. I accept it. What remains is narrower: the wallet net is a mixed-moneyness *policy* estimand and nothing more.

**Freeze-level condition (C1):** each episode's cohort membership, near or far and same strike, is fixed at the clock its contract was chosen and is shared by every arm of that episode. "Then-known spot" in §3.1a must be pinned to that clock, so membership is causal and identical across arms.

## Per-family verdicts

All verdicts are for the stated stage only, on exposed history, under the S trade-bar proxy. None is a profit, successor or deployment claim.

- **EN564: PROCEED_PILOT.** Batch E:
  - an engine commit with the not-after deadline and the V9 callback scaffolding as needed, plus 27 tests and 24-book parity;
  - an R-S freeze with an independent prefix witness;
  - the Nov17 S/Q diagnostic;
  - exposure, coverage-mode, menu and dated-unit census.
- **EN565: PROCEED_PILOT.** Count first, after E. Money only if the gate passes. Claims follow V1, with C1 applied.
- **EN566: PROCEED_PILOT.** Count first, including the nesting identity test and unique excursion IDs.
- **EN567: PROCEED_PILOT.** Count first, with the three-way partition and a gate per complement.
- **EN568: PROCEED_PILOT.** Count first. The ER ≥ .60 gate is a new, unproven partition; each index is reported separately.
- **EN569: PROCEED_PILOT.** Count first. Both arms use action-clock ceilings; failure horizon as defined.
- **EN570: DATA_BLOCKED** for money. Only the census of distinct routes and common episodes may run. It may reopen only as a pilot restricted to the qualifying dates.
- **EN571: PROCEED_PILOT** after the V9 extensions pass parity and tests. Counting causal action witnesses on funded R-S purchases comes before any paired P&L.
- **EN572: PROCEED_PILOT, narrowed (C2).** The count stage must also measure how many of its 1 s events a minute-close implementation of the same frozen delta would confirm. Predeclare the alias threshold in the freeze. If the events are near-identical, label it ALIAS to EN437 and stop before money.
- **EN573: PROCEED_PILOT.** Count first, per window, under the common calendar, with the hash-parity proof. Window net is a policy result with its moneyness distribution, not a causal time-of-day effect.

**Remaining hard defects:** none found in the revised text. C1 and C2 are freeze-level conditions. The V3 strict-lock rule is a preference.

## Unchecked

- SHA256 not recomputed.
- packet-r2.json not opened.
- No tests, parity, counts or census run by me. The 27 tests, the 24-book parity and the old manifest verify were planner-executed.
- Exposure registers, actual menu breadth, historical index coverage and the dated lot table: all unknown until batch E.
- plans23.trend_events and hooks26.trend_holds not read, beyond the router_states grep.
- `episode_thresholds` in core40 not read.
- Fee rates and formula.

Research only. No financial-success claim.
