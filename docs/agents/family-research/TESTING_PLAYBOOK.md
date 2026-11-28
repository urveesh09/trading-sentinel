# Family testing playbook

Read [current state](CURRENT_STATE.md), [inheritance](INHERITANCE.md) and the exact
current proposal and amendments. Open `sentinel-trading-simulation` from the host
skill inventory, including its module-routing and evidence/reporting references.
Use `docs/RESEARCH_TESTING_METHOD.md` for exposure and freeze rules. A production
behavior claim requires verified deployment evidence. Research implementation
runs in Dev with frozen inputs and no broker/network execution.

## Token budget (read first; correctness rules below still apply)

The EN554-EN563 round spent a 5-hour limit on ten families scored on one exposed
date, and wrote about 5,000 new lines of per-round scripts. Work this way instead:

1. **Power gate before code.** From the proposal and the data inventory, count
   independent exposed expiry dates and expected trades per arm. If an arm has
   fewer than the proposal's declared minimum (default: 3 dates and 10 trades),
   do not build a money harness. Run the count-only gate, record
   UNDERPOWERED/DATA_BLOCKED with the counts, and move on. Single-date money
   results are diagnostics, never family verdicts.
2. **Reuse the shared engine.** Start with the [offline expiry replay engine](../../research/simulation/expiry_replay/README.md)
   for compatible one-campaign studies. Supply dated evidence, clock settings and
   a small policy module. Use actual Sentinel received depth for quote execution
   or a separately labeled Breeze trade-bar proxy for 1s, 10s or minute testing.
   If a contract is unsupported (adds, concurrent campaigns, carry), extend the
   engine with an opt-in module and tests (separate `engine:` commit, parity
   re-run) instead of writing a per-family engine. Pinned predecessor code is
   only for exact archival controls. Read only the relevant functions.
3. **Read narrowly at start.** Read the governing proposal, its resolution,
   the predecessor CHECKPOINT's resume section and this playbook. Read
   CURRENT_STATE, INHERITANCE and the root guides by grep for the
   families in scope, not end to end.
4. **Quiet commands.** Write results to JSON files and print one-line
   summaries (`| tail -20`). Never print full replays, diffs of generated
   artifacts, or long test logs. Run targeted tests while developing and the
   full gate once per batch.
5. **Batch discipline.** At most three families per run (see VALIDATOR.md).
   Shared freeze and parity commits go in the first batch. Guide updates are
   one or two lines per commit, written with the verified doc-prefix helper.

## Before money

- Use Git history, predecessor delivery manifests and checkpoints to identify
  the exact compared source, dependencies, settings, nearest earlier policy and
  outcome exposure. Use existing immutable archive members by content hash.
  Search summaries before opening ledgers. Inventory reserved inputs by metadata
  and do not treat inspected dates as fresh.
- Separate feasibility and activation from economics. Verify genuine M completed
  minutes, S completed trade seconds and Q actual received depth independently.
  Check calendar, contract/token mapping, warmup, observed menu, cadence and
  liquidation tail. Check underlying/exchange/receipt/completion/decision/arrival/
  fill clocks separately. Unknown timestamps, quotes, tariff and volume units
  stay unknown. Never produce hypothetical quotes from trade bars.
- Trace configuration downstream to source, expression, quantity, shared cash,
  entry/add reservations, labels, exits and stress lanes. Preserve source
  semantics and exact legacy controls. Test lanes at actual dispatcher entry
  points with at least a funded purchase/sale, capacity or limit nonfill and no
  supported exit. Test lookahead with identical-prefix trials and checks on
  same/older packets, gaps, unchanged liquidity, whole lots and deadlines.
- Record a Dev plan slice, counts-only acceptance and irreversible input/source
  hashes before money. Use explicit tolerances, measured baseline parity and
  achieved code identities. Freeze modeling support and attainable-power
  assumptions before learning. Keep exploratory results named and separate
  from any independent holdout. Re-freeze a demonstrated defect and preserve
  the old invalid run if scoring already started.

## Reconcile and deliver

- Keep the score as a ledger of observations/decisions/orders/fills and risk
  changes. Pending reserves, actual premium, fees, gross realized losses and
  available own cash must reconcile after each transition. Use one account for
  a combined book. Until sale confirmation, count open exposure in full.
  Check actual later executable cash, no phantom settlement and no reused
  snapshot capacity. Distinguish close cash, partials, fees, unresolved exposure,
  sweep, retained wallet and unpriced risk.
- Rerun the predecessor verifier for changed dependencies. Reconstruct the
  written policy on representative prefixes through another path. Recalculate
  money from retained executions without trusting summary caches. Compare
  whole books and identical entries separately. Report changed funded dates,
  refused and exclusive fills, worst day, concentration, cross-expiry support
  and sensitivity to execution, even when the headline is favorable.
- One local results commit per tested family where possible; shared foundation
  and freeze commits may span families. Stage exact study paths and guide
  updates, preserve unrelated unstaged tails, regenerate the code atlas when
  declarations change, and immediately verify the commit and guide consistency.
  Use the verified doc-prefix helper recorded in the previous checkpoint if
  present. Never blindly stage every file. Bind result commits and file/member
  hashes in a final manifest. Store raw large inputs once in the ignored local
  evidence layout with their receipts.
- Refresh the active plan and checkpoint before compaction. Include Dev branch,
  active freeze and result hashes, input paths, verification commands/runtime,
  running sessions and recovery steps, supported/parked stages and remaining
  independent work. Use the prior [EN501–515 delivery](../../research/simulation/2026-11-27-expiry-en501/CHECKPOINT.md)
  as an example of the signed lineage, not as a universal threshold policy.
- If only a mechanics pilot is supported, describe exactly which claims it
  answers. A blocked model has no cash score. A successful fixture, a stronger
  assumption-bound P&L and a prospective qualification are different results.
  Report commit, push and deployment status and limitations in the final answer.
