# Teacher Execution

[Teacher Execution research and decisions](RESEARCH.md) covers the six-day replay, experimental stops and next tests. Update it after each research round.

Design and delivery plan · 18 December 2026 · Dev only · proposed

**Resume from [STATUS.md](STATUS.md)** (what is built and proven) **and [NEXT_PHASE.md](NEXT_PHASE.md)** (paper trading, then confirmed orders, and the Sentinel parts to reuse).

Teacher Execution is a separate Sentinel wing for following a teacher's option calls in a designated account. Its first deliverable is a read-only demonstration that each message produces the right interpretation or a clear reason to wait. Paper trading, confirmed orders and unattended execution are separate milestones.

## What we learned

A desktop review of Zero Hero Premium showed a broadcast channel. The sample included five NIFTY call-option instructions, fixed premiums and ranges, two to four targets, “fresh” and “again” wording, and one apparent stop without a label. Some posts omitted expiry. Numeric updates arrived in bursts, sometimes for an older call while another call was active. A reply could refer back to a different strike than the most recent entry.

The sample establishes message shapes only. We have no measured delivery latency, complete history, verified fills or evidence of performance. Export was reported unavailable. Desktop visibility does not establish API access, an individual author's identity or permission to process the feed. If only one author is eligible and Telegram identifies only the channel, hold the call.

| Observed pattern | Proposed handling |
|---|---|
| Buy fresh, strike, CE, @ premium, targets, SL | Extract a new candidate. Require a unique expiry and an approved sizing rule. |
| FROM low//high, several targets | Preserve both bounds and every target in order. Never chase above the range. |
| Buy again | Link to the previous call. Hold until re-entry rules and prior exposure are resolved. |
| Bare number after targets | Mark stop ambiguous. Never infer protection from line position alone. |
| Numeric reply or emoji update | Record as commentary if linked. Never trigger an order or count it as a fill. |
| Overlapping calls | Prefer the reply link, then a unique explicit contract match. Hold ambiguous references. |

Edits, deletions, cancellations, stop changes and explicit exits need tests before support. Their wording and frequency remain unverified.

## Where AI fits

Use deterministic parsing for the known formats. Normalize casing, spacing, separators and trailing plus signs while retaining qualifiers. Reject conflicting numbers. A parser can return a candidate or request review. It has no broker credentials or authority to execute.

AI could interpret unfamiliar phrasing and suggest which call a follow-up concerns. Keep it disabled for channel content unless an applicable exception is established. Telegram restricts AI uses including deployment and describes exceptions involving continued, informed consent from all relevant users in that specific context. Develop with invented fixtures. If permitted later, validate AI suggestions against the source fields and require review for ambiguous instructions. Measure added coverage and errors against the rules baseline. [Telegram content terms](https://telegram.org/tos/content-licensing)

## Proposed flow

```mermaid
flowchart TD
    A[Authorized channel event] --> B[Check source, age, ID and revision]
    B --> C[Parse fields and link to call]
    C --> D{Message type}
    D -->|Commentary or duplicate| E[No order]
    D -->|Unclear| F[Hold for review]
    D -->|Entry| G[Validate contract, quote, size and limits]
    G -->|Failed| F
    G -->|Passed| H{Mode}
    H -->|Observe| I[Show interpretation]
    H -->|Paper| J[Simulate orders and fills]
    H -->|Confirm| K[Approve exact order and revalidate]
    H -->|Automatic| L[Submit bounded entry once]
    K -->|Valid| L
    L --> M[Reconcile fills and protect filled quantity]
    M --> N[Monitor broker stop and live quotes]
    D -->|Linked change or exit| O[Validate against call and mode]
    O --> P[Route to same mode and position]
    N --> Q[Coordinate exit and reconcile remaining quantity]
    P -->|Live exit| Q
    J --> R[Report outcome and costs]
    Q --> R
```

## Boundaries and contracts

Built so far: `python-engine/teacher_parser.py` and `python-engine/teacher_observer.py`. These are flat modules, the repo's convention, so the code atlas indexes them. See the phase 2 slice below. The later phases need dedicated settings, a durable event and order ledger, account identity, mode and kill switch. Keep the existing [partner watch](../../python-engine/partner_watch.py) and [broker sync](../../python-engine/partner_broker_sync.py) read-only. Review [F&O execution](../../python-engine/fno_executor.py) and [exit reconciliation](../../python-engine/fno_orchestrator.py) for reusable logic. Never fall back to the owner's session. Block a contract if manual or other strategy exposure cannot be separated.

- **Event** carries channel ID, message ID, revision, reply ID, event type, source time and receipt time. Persist minimum permitted metadata. Reconnects must recover gaps and suppress stale entries. [Telegram updates](https://core.telegram.org/api/updates)
- **Call** carries stable call ID, intent, underlying, strike, CE/PE, expiry and its source, entry bounds, ordered targets, explicit stop, missing fields and review reason. Parse only the new body of a reply. A revision changes the same call. Deletion alone gives no instruction to liquidate.
- **Order intent** binds account, mode, call, action, quantity, price bounds and policy version to a durable unique key before submission. Reconcile uncertain responses before retry. Acknowledgement alone cannot establish a fill. [Kite orders](https://kite.trade/docs/connect/v3/orders/)
- **Position** tracks broker IDs, cumulative fills, protected and remaining quantity, actual average prices, fees and reconciliation status. Protect each partial fill promptly. On rejection of protection, halt entries, alert and invoke the preapproved recovery policy. A stop-limit can remain unfilled. Monitor it through resolution.
- **Exit** serializes target, stop and teacher instructions for each position. Check broker holdings before touching protection, resolve competing orders and recheck remaining quantity before selling. If evidence is unavailable, freeze new actions and alert with the current protection status. Confirm flat and clear residual orders before closing the record.

## Decisions to settle in paper mode

| Question | Proposed starting point |
|---|---|
| Which source and account? | One authorized channel and one named account. Verify whether channel identity alone is sufficient. |
| Which contract and size? | Begin with NIFTY long options, one simulated lot using current instrument metadata. Hold missing expiry until an explicit convention is approved. |
| What does ±10 mean? | Compare exact first target with a separately defined early exit. For an invented entry of ₹80 and target ₹90, a ₹10 early trigger equals entry. Confirm premium points versus percent, chosen target, direction and acceptable slippage separately. |
| Multiple targets? | One lot exits at one selected target. Define whole-lot allocations and remaining stops before splitting. |
| When to skip? | Decide maximum signal age, quote age, spread, entry tolerance, pending timeout, re-entry, concurrent exposure and daily loss limits before enabling orders. |
| Who can change a trade? | Define precedence for teacher exits, stop changes, manual intervention, disconnects and end-of-day closure. Keep existing protection during review. |

## Delivery and acceptance

1. **Prove access.** Verify permitted use and live delivery with an authorized Telegram client or a bot admitted by the channel administrator. Check source identity, replies, edits, reconnects and delay against observable events. A partner's membership alone does not add the existing bot. If access fails, continue with synthetic fixtures and record the blocker. [Telegram bot FAQ](https://core.telegram.org/bots/faq)
2. **Observe only.** Build the parser and call ledger with no order capability. Replay invented cases for every row above, two overlapping strikes, repeated delivery, edits, stale messages and restart. Require correct fields or explicit holds, zero duplicate actions and zero entries from commentary. Compare against independently reviewed calls and report counts, misses, false entries and latency.
3. **Paper trade.** Use timestamped executable quotes after receipt and processing delay. Model missed entries, partial fills, spread, costs, and unfilled stops. Mark uncertain price ordering unresolved. Report every call including skips, latency, slippage and net results. Agree on evaluation period and thresholds before judging readiness.
4. **Confirm each order.** After separate account authorization and broker readiness checks, bind single-use confirmation to the precise account, contract, size, stop, target and expiry time. Revalidate on approval. First exercise rejected orders, lost acknowledgements, partial fills, restarts, stop versus target races and manual closes with a fake broker. Require no duplicate entry, oversell or silent loss of protection.
5. **Automatic mode.** Require explicit activation, approved limits and successful recovery rehearsal. Restrict automation to validated formats. Reconcile positions on startup before admitting new calls. Page the operator for unresolved discrepancies.

Roll out each implementation through Dev tests and GitHub promotion with execution disabled by default. To roll back, block new entries, reconcile pending buys and fills, maintain protection and supervision for open positions, then disable the worker once exposure and outstanding orders are resolved. Retain the ledger for recovery.

## Phase 2 slice: observe-only parser and ledger (built in Dev, 18 December 2026)

**Problem.** Turn each channel event into a correct interpretation or an explicit reason to wait, with no ability to trade.

**Files.** `python-engine/teacher_parser.py` (pure rules, `PARSER_VERSION teacher-parser-1`), `python-engine/teacher_observer.py` (SQLite ledger and replay CLI), `python-engine/tests/test_teacher_execution.py`. Nothing else imports them. They import only the standard library, which a test enforces.

**Parser contract.** A complete entry needs all of the following, and nothing else in the post may be unrecognized:

- BUY
- one contract (underlying, strike on the underlying's step, CE/PE)
- one explicit expiry date on or after the trading day
- an entry price or two-sided range, introduced by `@`, AT, FROM or placed directly after the contract
- strictly increasing targets above the entry
- exactly one stop labelled SL or stop loss, below the entry

Styling is normalized before reading: bold Unicode, emoji, markdown, dashes, ₹ and case. An unknown word, symbol or script, a stray number, ABOVE/NEAR/CMP pricing, a "+" on the price or stop, two contracts or a bare number after the targets is held with a named reason. The other kinds are UPDATE, NOISE, EXIT, STOP_CHANGE, CANCEL, UNCLEAR and REENTRY. BUY combined with exit, cancel, wait or trail wording is `mixed_instruction`.

**Ledger contract.**

- **Source.** Only the configured channel is stored. Other channels are dropped with nothing written. Post text is stored only when `store_text` is set, otherwise a SHA-256.
- **Idempotency.** `(channel, message, kind, revision)` is unique. A redelivery is a no-op. The same key with different text is a CONFLICT and is logged in `te_anomalies`.
- **Entry gates.** Stale after 30 s, clock skew over 5 s, outside 09:15–15:30 IST, an underlying other than NIFTY, a non-allowlisted author when an allowlist is set, a second open call on the same contract, a reply to an existing call, a re-entry and an entry created by an edit all hold.
- **Links.** Follow-ups link by reply, through reply chains, then by a unique explicit contract on the same trading day. A conflict, an ambiguous match or no link is recorded. Updates and noise are always NO_ACTION.
- **Edits and deletes.** An edit that changes a call bumps its revision and holds it. An older revision is ignored. A deletion marks the call `SOURCE_DELETED` and never exits. The trader ends the call if it is not bought yet (TE_DELETE_CANCELS).
- **Output.** One `OBSERVE_ENTRY` row per admitted call revision. Each event is one transaction, so a crash leaves no partial state.

**Acceptance (met with invented fixtures, 109 tests).** Every pattern row above is covered. Two overlapping strikes route correctly. A redelivery creates no second action. Commentary creates no call. A restart mid-stream followed by a full replay reproduces the single-pass ledger exactly. The replay scores labelled JSONL (`expected_decision`) and exits non-zero on any false entry.

**Not proven.** Real-post coverage, because no real post has been replayed. Expiry weekday and holiday validity, lot size and instrument existence, which belong to phase 3 against the instrument master. Live delivery and latency, which belong to phase 1. Exits, stop changes and re-entries are recognized and linked, but are only ever held.

**Rollout and rollback.** No runtime wiring, configuration, migration or deployment. Roll back by deleting the three files. Promote only through GitHub.

## Owner settings and test listener (18 December 2026, Dev)

The owner's three real samples showed three things:

- Every post omits the expiry.
- One full call omits "Buy".
- One is a SENSEX call.

Settings were adjusted for testing. They are policy fields in `TeacherPolicy` and can be switched back:

- `expiry_rule="nearest"`. The call is stored with `expiry_rule` and no date. The actual expiry is resolved against the instrument master at order time, which is phase 3 work.
- `allow_implicit_buy=True`. A post with no BUY counts as an entry only when it has a contract, a price introduced by `@`, FROM or AT, targets and a labelled SL, with no exit, cancel, trail or wait word.
- Enabled underlyings are `NIFTY` and `SENSEX`.

Under these settings, all three real samples read exactly and are admitted. Their invented look-alikes are tested.

`python-engine/teacher_telegram.py` is a Bot API listener for one test chat. It uses its own `TEACHER_BOT_TOKEN`, separate from the partner bot's getUpdates consumer. It handles posts, edits and channel posts, stores the offset in `te_state` and replies to each post with its reading (`--no-reply` to log only, `--any-time` to skip the entry window). It never orders. Bots do not receive deletions. The teacher's channel itself still needs an admitted bot or a user-account client, which is phase 1.

## Partner-account reader (owner's choice, 18 December 2026, Dev)

Nobody can add a bot to the teacher's group, so the owner chose a user-account client for both testing and the real group. `python-engine/teacher_userclient.py` uses Telethon 1.46.0 (`requirements-teacher.txt`, kept out of the engine image) and logs in as the partner.

- **Commands.** `login` (the partner types phone and code in a terminal), `chats --search NAME` (prints only matching chats) and `run --chat-id ID [--any-time] [--notify owner|none]`.
- **What it reads.** Only that chat: new posts, edits and deletions (channels and supergroups). On every start it re-reads the last 30 messages for gap recovery. These are silent and stale, so they are never admitted.
- **Where readings go.** To the console and to the owner's existing Sentinel bot chat. The notifier uses `sendMessage` only and never `getUpdates`.
- **What it never does.** The source contains no call that sends, forwards, reads, reacts, edits or deletes, which a test enforces.
- **Settings and login file.** `TEACHER_TG_API_ID` and `TEACHER_TG_API_HASH` come from `python-engine/.env`. The login file `python-engine/data/teacher_partner.session` grants full access to the account and is git-ignored (`*.session`). The partner can end it from Telegram > Settings > Devices.

The bot listener (`teacher_telegram.py`) is kept as an optional fallback, and its `describe` and `read_setting` are shared.

## Calibration on 30 real posts (18 December 2026, Dev)

The owner saved 30 real Zero Hero Premium calls to `Desktop\texts.txt`. They are not copied into the repo. The tests use invented look-alikes.

The first pass read every number correctly but held the posts for three causes. Each was fixed strictly:

- **The channel's label.** `#ZEROHERO` and `#zero #hero` were unknown words. They are now filler.
- **A stop written as a bare number** alone on the last line after rising targets ("Target 90,105+\n65"). It is now read as the stop (`stop_unlabeled`, `accept_unlabeled_stop=True`). Anywhere else it stays `stop_ambiguous_unlabeled`.
- **"Buy again".** It is now an ordinary call (`allow_reentry=True`), still held by `duplicate_contract_open` while a same-contract call is open that day.

Finding: the tip-card tag `#DD_MON` is the expiry. 15 and 22 Dec 2026 are Tuesdays (NIFTY), and 17 Dec 2026 is a Thursday (SENSEX). It is read as an explicit expiry.

Result: 30/30 complete and admitted, with the contract, price or range, targets, stop and expiry checked against the text. In the owner's live test in the Teacher group, junk was ignored, incomplete calls and a stop change were held, and a restart re-read the history as duplicates.

**One week of the real channel (14–18 Dec 2026).** The channel is "𝐙𝐞𝐫𝐨 𝐇𝐞𝐫𝐨 𝐏𝐫𝐞𝐦𝐢𝐮𝐦", `-1002614416699`. Its name is in styled Unicode, so `chats` now matches with NFKC and casefold. Command: `history --days 7`, with a scratch ledger. The report is written outside the repo.

- **Volume.** 713 messages: 39 calls, 628 price ticks ("95😞"), 33 promotions and greetings, and 13 others.
- **Calls.** 38 of 39 were read exactly. The other, "Target 110127+" (a missing comma), was read as a target of 1,10,127. It is now held by `target_implausible`: a target above 10× the entry, or an entry above ₹3,000, is held.
- **Re-run.** 38 admitted, all exact. 14 held: 11 `duplicate_contract_open` (later calls on an option called earlier that day), the typo, "Keep buying near 80" and "ALL TARGET DONE". 0 wrong entries and 0 missed calls (no tick contains a trade word).
- **Edits.** Nearly every call is edited later. History shows only the final text, so live observation must establish what the edits change.
- **Same-shape calls.** Twice a call was posted with identical price, targets and SL on a different strike a few minutes apart (26050 CE then 26000 CE @95). A live price check before ordering (phase 3) must catch this.
- **Notifications.** The live reader now notifies the owner only of buys and holds.

**The group in use.** It is set only by `run --chat-id`. The test group is "Teacher" (`-5305933996`), and `--any-time` is on for testing. For the real channel: `chats --search zero`, then `run --chat-id <that id>` without `--any-time`.

## Handover

Planning baseline is Dev `d73bca8b`. Phase 2, the settings, both readers and the 30-post calibration are built in Dev but not committed, pushed or deployed (135 tests). Telethon is installed in Dev `winvenv` only. There is no AI anywhere at runtime, which Telegram API terms 1.5 also rule out. Verification: `winvenv\Scripts\python.exe -m pytest tests/test_teacher_execution.py`, 109 passed. The atlas was regenerated. Next, in order:

1. Label 30–50 real posts as JSONL, replay them and keep false entries at zero. Expect the strict vocabulary to hold some real calls until labelled words are added, each with a test.
2. Settle the owner decisions table.
3. Prove access (phase 1).
4. Run phase 3 paper mode against instrument and quote data.
